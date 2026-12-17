"""Two-source WAV preparation for the local VoiceStudio voice-clone workflow.

Only the two paths passed to :func:`prepare_two_samples` are read. The
preparation is deliberately conservative: PCM16 samples are downmixed to mono,
long leading/trailing near-silence is trimmed while keeping a safety pad, and
linear peak normalization is capped at +6 dB. If the combined reference would
exceed the engine's short-reference budget, an equally sized speech-active
window is selected from each source so both contribute. Breaths and internal
pauses are retained. The original files are never modified.
"""
from __future__ import annotations

from array import array
from dataclasses import asdict, dataclass
import hashlib
import math
import os
from pathlib import Path
import sys
import wave


MAX_SAMPLE_BYTES = 128 * 1024 * 1024
MAX_SAMPLE_SECONDS = 300.0
MIN_ACTIVE_SECONDS = 2.0
TRIM_EDGE_AFTER_SECONDS = 0.50
EDGE_PAD_SECONDS = 0.12
SILENCE_THRESHOLD_DBFS = -55.0
TARGET_PEAK_DBFS = -3.0
MAX_GAIN_DB = 6.0
JOIN_SILENCE_SECONDS = 0.22
JOIN_FADE_MS = 5.0


class AudioPreparationError(ValueError):
    """Raised when an input sample is unsafe or incompatible to combine."""


@dataclass
class PreparedSample:
    path: Path
    samples: array
    sample_rate: int
    sha256: str
    original_duration_seconds: float
    prepared_duration_seconds: float
    selected_start_seconds: float
    cropped_seconds: float
    original_peak_dbfs: float
    prepared_peak_dbfs: float
    rms_dbfs: float
    gain_db: float
    trimmed_leading_seconds: float
    trimmed_trailing_seconds: float
    clipped_sample_count: int
    repaired_click_count: int
    long_internal_silences_seconds: list[float]
    median_pitch_hz: float | None
    warnings: list[str]


@dataclass(frozen=True)
class PreparedReference:
    path: Path
    sample_sha256: tuple[str, str]
    sample_count: int
    sample_rate: int
    duration_seconds: float
    samples: tuple[dict, dict]
    similarity_check: dict
    warnings: tuple[str, ...]

    def manifest(self) -> dict:
        """Private-data-safe summary; source paths and audio are not persisted."""
        return {
            "sample_count": self.sample_count,
            "sample_sha256": list(self.sample_sha256),
            "sample_rate": self.sample_rate,
            "reference_duration_seconds": round(self.duration_seconds, 3),
            "sample_reports": [dict(item) for item in self.samples],
            "similarity_check": dict(self.similarity_check),
            "warnings": list(self.warnings),
        }


def _dbfs(amplitude: float) -> float:
    if amplitude <= 0:
        return -120.0
    return 20.0 * math.log10(amplitude / 32768.0)


def _peak(samples: array) -> int:
    return max((abs(value) for value in samples), default=0)


def _rms(samples: array) -> float:
    if not samples:
        return 0.0
    square_sum = sum(value * value for value in samples)
    return math.sqrt(square_sum / len(samples))


def _window_silence(samples: array, sample_rate: int) -> tuple[list[bool], int]:
    window_frames = max(1, int(sample_rate * 0.02))
    threshold = 32768.0 * (10.0 ** (SILENCE_THRESHOLD_DBFS / 20.0))
    flags: list[bool] = []
    for start in range(0, len(samples), window_frames):
        section = samples[start : start + window_frames]
        if not section:
            continue
        level = math.sqrt(sum(value * value for value in section) / len(section))
        flags.append(level < threshold)
    return flags, window_frames


def _silence_runs(flags: list[bool], window_frames: int, sample_rate: int) -> list[tuple[int, int]]:
    runs: list[tuple[int, int]] = []
    start: int | None = None
    for index, silent in enumerate(flags + [False]):
        if silent and start is None:
            start = index
        elif not silent and start is not None:
            runs.append((start * window_frames, min(index * window_frames, window_frames * len(flags))))
            start = None
    return runs


def _trim_edges(samples: array, sample_rate: int) -> tuple[array, float, float, list[float]]:
    flags, window_frames = _window_silence(samples, sample_rate)
    active = [index for index, silent in enumerate(flags) if not silent]
    if not active:
        raise AudioPreparationError("The WAV contains only near-silence; provide a clean speech recording.")

    first_active = active[0] * window_frames
    last_active_exclusive = min(len(samples), (active[-1] + 1) * window_frames)
    pad = int(sample_rate * EDGE_PAD_SECONDS)
    start = 0
    end = len(samples)
    if first_active / sample_rate > TRIM_EDGE_AFTER_SECONDS:
        start = max(0, first_active - pad)
    if (len(samples) - last_active_exclusive) / sample_rate > TRIM_EDGE_AFTER_SECONDS:
        end = min(len(samples), last_active_exclusive + pad)

    leading = start / sample_rate
    trailing = (len(samples) - end) / sample_rate
    trimmed = samples[start:end]

    # Internal pauses are intentionally retained. Long low-level runs are
    # reported for review rather than cut, protecting breathing and prosody.
    internal: list[float] = []
    for begin, finish in _silence_runs(flags, window_frames, sample_rate):
        overlaps_start = begin < start
        overlaps_end = finish > end
        duration = max(0, finish - begin) / sample_rate
        if duration >= 1.0 and not overlaps_start and not overlaps_end:
            internal.append(round(duration, 3))
    return trimmed, leading, trailing, internal


def _downmix_to_mono(raw: bytes, channels: int) -> array:
    values = array("h")
    values.frombytes(raw)
    if sys.byteorder != "little":
        values.byteswap()
    if channels == 1:
        return values
    mono = array("h")
    for index in range(0, len(values), channels):
        # Average L/R rather than selecting a channel; integer truncation is
        # below one PCM16 LSB and avoids extra resampling or filtering.
        mono.append(int(sum(values[index : index + channels]) / channels))
    return mono


def _best_speech_window(samples: array, sample_rate: int, max_frames: int) -> int:
    """Choose a fixed-length segment with the most active speech windows."""
    if max_frames >= len(samples):
        return 0
    block = max(1, int(sample_rate * 0.02))
    threshold = 32768.0 * (10.0 ** (-45.0 / 20.0))
    activity: list[int] = []
    for start in range(0, len(samples), block):
        section = samples[start : start + block]
        rms = math.sqrt(sum(value * value for value in section) / max(1, len(section)))
        activity.append(1 if rms >= threshold else 0)
    block_count = max(1, max_frames // block)
    if block_count >= len(activity):
        return 0
    current = sum(activity[:block_count])
    best_score = current
    best_index = 0
    for index in range(1, len(activity) - block_count + 1):
        current += activity[index + block_count - 1] - activity[index - 1]
        if current > best_score:
            best_score, best_index = current, index
    return min(best_index * block, len(samples) - max_frames)


def _median_pitch_hz(samples: array, sample_rate: int) -> float | None:
    """Coarse autocorrelation pitch sanity check, not speaker identification."""
    frame_len = max(1, int(sample_rate * 0.04))
    if len(samples) < frame_len:
        return None
    available = len(samples) - frame_len
    hop = max(frame_len // 2, available // 36 if available else frame_len)
    starts = list(range(0, available + 1, hop))[:40]
    min_lag = max(2, int(sample_rate / 400.0))
    max_lag = min(int(sample_rate / 60.0), frame_len // 2)
    estimates: list[float] = []

    for start in starts:
        frame = samples[start : start + frame_len]
        if not frame:
            continue
        mean = sum(frame) / len(frame)
        centered = [value - mean for value in frame]
        energy = sum(value * value for value in centered) / len(centered)
        if energy < (32768.0 * 10.0 ** (-45.0 / 20.0)) ** 2:
            continue
        best_corr = 0.0
        best_lag = 0
        for lag in range(min_lag, max_lag + 1):
            left = centered[:-lag]
            right = centered[lag:]
            left_energy = sum(value * value for value in left)
            right_energy = sum(value * value for value in right)
            if left_energy <= 0 or right_energy <= 0:
                continue
            dot = sum(a * b for a, b in zip(left, right))
            corr = dot / math.sqrt(left_energy * right_energy)
            if corr > best_corr:
                best_corr, best_lag = corr, lag
        if best_corr >= 0.35 and best_lag:
            estimates.append(sample_rate / best_lag)

    if not estimates:
        return None
    estimates.sort()
    middle = len(estimates) // 2
    median = estimates[middle] if len(estimates) % 2 else (estimates[middle - 1] + estimates[middle]) / 2
    return round(median, 1)


def _repair_isolated_clicks(samples: array) -> tuple[array, int]:
    """Interpolate only a one-sample spike whose neighboring samples agree."""
    if len(samples) < 3:
        return array("h", samples), 0
    cleaned = array("h", samples)
    repaired = 0
    for index in range(1, len(samples) - 1):
        left, current, right = samples[index - 1], samples[index], samples[index + 1]
        if abs(left - right) <= 1800 and min(abs(current - left), abs(current - right)) >= 14000:
            cleaned[index] = int(round((left + right) / 2))
            repaired += 1
    return cleaned, repaired


def _fade_join_edges(samples: array, sample_rate: int) -> None:
    count = min(max(1, int(sample_rate * JOIN_FADE_MS / 1000.0)), len(samples) // 8)
    if count < 2:
        return
    for index in range(count):
        scale = (index + 1) / count
        samples[index] = int(round(samples[index] * scale))
        samples[-index - 1] = int(round(samples[-index - 1] * scale))


def _prepare_one(path: str | os.PathLike[str], max_duration_seconds: float) -> PreparedSample:
    source = Path(path).expanduser().resolve()
    if source.suffix.lower() != ".wav":
        raise AudioPreparationError(f"Expected a WAV file, got {source.name!r}.")
    try:
        file_size = source.stat().st_size
    except OSError as exc:
        raise AudioPreparationError(f"Cannot read sample {source}: {exc}") from exc
    if file_size <= 44:
        raise AudioPreparationError(f"{source.name} is empty or too small to be a valid WAV.")
    if file_size > MAX_SAMPLE_BYTES:
        raise AudioPreparationError(
            f"{source.name} is larger than {MAX_SAMPLE_BYTES // (1024 * 1024)} MiB; trim or export a smaller PCM16 WAV."
        )

    try:
        raw_file = source.read_bytes()
        import io
        with wave.open(io.BytesIO(raw_file), "rb") as reader:
            channels = reader.getnchannels()
            sample_rate = reader.getframerate()
            sample_width = reader.getsampwidth()
            frame_count = reader.getnframes()
            compression = reader.getcomptype()
            if compression != "NONE":
                raise AudioPreparationError(f"{source.name} must be uncompressed PCM WAV.")
            if channels not in (1, 2):
                raise AudioPreparationError(f"{source.name} must be mono or stereo (found {channels} channels).")
            if sample_width != 2:
                raise AudioPreparationError(
                    f"{source.name} must be 16-bit PCM WAV (found {sample_width * 8}-bit); export as PCM16."
                )
            if not 8000 <= sample_rate <= 96000:
                raise AudioPreparationError(f"{source.name} has an unsupported sample rate: {sample_rate} Hz.")
            if frame_count <= 0:
                raise AudioPreparationError(f"{source.name} has no audio frames.")
            duration = frame_count / sample_rate
            if duration > MAX_SAMPLE_SECONDS:
                raise AudioPreparationError(
                    f"{source.name} is longer than {MAX_SAMPLE_SECONDS:g} seconds; trim it before setup."
                )
            raw = reader.readframes(frame_count)
            expected = frame_count * channels * sample_width
            if len(raw) != expected:
                raise AudioPreparationError(f"{source.name} is truncated (expected {expected} audio bytes).")
    except AudioPreparationError:
        raise
    except (OSError, EOFError, wave.Error) as exc:
        raise AudioPreparationError(f"Could not decode {source.name} as standard PCM WAV: {exc}") from exc

    interleaved = array("h")
    interleaved.frombytes(raw)
    if sys.byteorder != "little":
        interleaved.byteswap()
    clipped_count = sum(1 for value in interleaved if abs(value) >= 32760)
    clipped_ratio = clipped_count / max(1, len(interleaved))
    if clipped_ratio > 0.001:
        raise AudioPreparationError(
            f"{source.name} has substantial clipping ({clipped_ratio:.2%} of samples near full scale); "
            "record/export a clean sample rather than trying to repair clipped speech."
        )

    mono = _downmix_to_mono(raw, channels)
    original_peak = _peak(mono)
    if original_peak == 0:
        raise AudioPreparationError(f"{source.name} contains digital silence only.")
    samples, leading, trailing, long_silences = _trim_edges(mono, sample_rate)
    selected_start = leading
    cropped = 0.0
    max_frames = max(1, int(max_duration_seconds * sample_rate))
    if len(samples) > max_frames:
        crop_start = _best_speech_window(samples, sample_rate, max_frames)
        selected_start += crop_start / sample_rate
        cropped = (len(samples) - max_frames) / sample_rate
        samples = samples[crop_start : crop_start + max_frames]
    active_duration = len(samples) / sample_rate
    if active_duration < MIN_ACTIVE_SECONDS:
        raise AudioPreparationError(
            f"{source.name} has less than {MIN_ACTIVE_SECONDS:g} seconds of usable speech after edge-silence trimming."
        )
    samples, repaired_clicks = _repair_isolated_clicks(samples)

    before_peak = _peak(samples)
    if before_peak == 0:
        raise AudioPreparationError(f"{source.name} contains no usable signal after trimming.")
    target = int(32767 * (10.0 ** (TARGET_PEAK_DBFS / 20.0)))
    gain = min(target / before_peak, 10.0 ** (MAX_GAIN_DB / 20.0))
    normalized = array("h", (max(-32767, min(32767, int(round(value * gain)))) for value in samples))
    _fade_join_edges(normalized, sample_rate)

    warnings: list[str] = []
    if repaired_clicks:
        warnings.append(f"Interpolated {repaired_clicks} isolated one-sample click spike(s); broader glitches are not filtered.")
    if clipped_count:
        warnings.append(f"{clipped_count} near-full-scale source samples; no destructive repair was attempted.")
    if leading or trailing:
        warnings.append(
            f"Trimmed {leading:.2f}s leading and {trailing:.2f}s trailing near-silence; internal pauses and breaths were retained."
        )
    if duration < 5:
        warnings.append("Shorter than VoiceStudio's commonly recommended reference length; a longer clean sample may improve cloning.")
    if cropped:
        warnings.append(
            f"Selected a {active_duration:.2f}s speech-active window from this sample for balanced two-sample conditioning; "
            f"{cropped:.2f}s of source audio was outside the selected window."
        )
    if _dbfs(_peak(normalized)) < -8:
        warnings.append("Peak stayed below -8 dBFS because gain is limited to +6 dB; check microphone level/noise floor.")
    if long_silences:
        warnings.append(
            "Long internal near-silence was detected and retained: "
            + ", ".join(f"{seconds:.1f}s" for seconds in long_silences)
            + "."
        )

    return PreparedSample(
        path=source,
        samples=normalized,
        sample_rate=sample_rate,
        sha256=hashlib.sha256(raw_file).hexdigest(),
        original_duration_seconds=duration,
        prepared_duration_seconds=len(normalized) / sample_rate,
        selected_start_seconds=round(selected_start, 3),
        cropped_seconds=round(cropped, 3),
        original_peak_dbfs=_dbfs(original_peak),
        prepared_peak_dbfs=_dbfs(_peak(normalized)),
        rms_dbfs=_dbfs(_rms(normalized)),
        gain_db=round(20.0 * math.log10(gain), 2),
        trimmed_leading_seconds=round(leading, 3),
        trimmed_trailing_seconds=round(trailing, 3),
        clipped_sample_count=clipped_count,
        repaired_click_count=repaired_clicks,
        long_internal_silences_seconds=long_silences,
        median_pitch_hz=_median_pitch_hz(normalized, sample_rate),
        warnings=warnings,
    )


def prepare_two_samples(
    sample_1: str | os.PathLike[str],
    sample_2: str | os.PathLike[str],
    destination: str | os.PathLike[str],
    *,
    max_total_seconds: float = 15.0,
) -> PreparedReference:
    """Prepare exactly two user-provided WAVs as one VoiceStudio reference.

    VoiceStudio's supported ``POST /profiles`` API accepts one ``ref_audio``
    file. This routine preserves both supplied speech samples in a single
    mono PCM16 WAV with a short silent boundary. It rejects identical inputs,
    incompatible rates, and unsafe audio instead of silently substituting a
    different voice or a default preset.
    """
    if not math.isfinite(max_total_seconds) or max_total_seconds < (2 * MIN_ACTIVE_SECONDS + JOIN_SILENCE_SECONDS):
        raise AudioPreparationError("Reference duration budget must allow at least two seconds of speech per sample plus the join.")
    per_sample_limit = (max_total_seconds - JOIN_SILENCE_SECONDS) / 2.0
    first_path = Path(sample_1).expanduser().resolve()
    second_path = Path(sample_2).expanduser().resolve()
    if first_path == second_path:
        raise AudioPreparationError("The two reference paths must point to different files.")

    first = _prepare_one(first_path, per_sample_limit)
    second = _prepare_one(second_path, per_sample_limit)
    if first.sha256 == second.sha256 or (
        first.sample_rate == second.sample_rate and first.samples == second.samples
    ):
        raise AudioPreparationError("The two reference WAVs contain byte-identical or signal-identical audio; provide two distinct recordings.")
    if first.sample_rate != second.sample_rate:
        raise AudioPreparationError(
            f"Sample rates differ ({first.sample_rate} vs {second.sample_rate} Hz). "
            "Export both reference samples as PCM16 WAV at the same sample rate; no low-quality resampling is applied."
        )

    destination_path = Path(destination).expanduser().resolve()
    destination_path.parent.mkdir(parents=True, exist_ok=True)
    silence_frames = int(first.sample_rate * JOIN_SILENCE_SECONDS)
    zeros = array("h", [0]) * silence_frames
    try:
        with wave.open(str(destination_path), "wb") as writer:
            writer.setnchannels(1)
            writer.setsampwidth(2)
            writer.setframerate(first.sample_rate)
            writer.writeframes(first.samples.tobytes())
            writer.writeframes(zeros.tobytes())
            writer.writeframes(second.samples.tobytes())
    except (OSError, wave.Error) as exc:
        try:
            destination_path.unlink(missing_ok=True)
        except OSError:
            pass
        raise AudioPreparationError(f"Could not create combined reference WAV: {exc}") from exc

    pitch_a, pitch_b = first.median_pitch_hz, second.median_pitch_hz
    pitch_ratio = None
    if pitch_a and pitch_b:
        pitch_ratio = round(max(pitch_a, pitch_b) / min(pitch_a, pitch_b), 3)
    similarity = {
        "method": "format, level, and coarse median-F0 sanity checks",
        "median_pitch_sample_1_hz": pitch_a,
        "median_pitch_sample_2_hz": pitch_b,
        "median_pitch_ratio": pitch_ratio,
        "is_speaker_identity_verified": False,
    }
    warnings = list(first.warnings) + list(second.warnings)
    if pitch_ratio is not None and pitch_ratio > 1.8:
        warnings.append(
            "The samples' coarse median pitch estimates differ by more than 1.8x. "
            "This is not proof of different speakers; listen to both files before creating the profile."
        )
    if abs(first.rms_dbfs - second.rms_dbfs) > 12:
        warnings.append(
            "The normalized samples still differ in RMS level by more than 12 dB; inspect them for noise or recording-level mismatch."
        )

    reports = tuple(
        {
            "sample": f"sample_{index}",
            "sha256": sample.sha256,
            "original_duration_seconds": round(sample.original_duration_seconds, 3),
            "prepared_duration_seconds": round(sample.prepared_duration_seconds, 3),
            "selected_start_seconds": sample.selected_start_seconds,
            "cropped_seconds": sample.cropped_seconds,
            "original_peak_dbfs": round(sample.original_peak_dbfs, 2),
            "prepared_peak_dbfs": round(sample.prepared_peak_dbfs, 2),
            "rms_dbfs": round(sample.rms_dbfs, 2),
            "normalization_gain_db": sample.gain_db,
            "trimmed_leading_seconds": sample.trimmed_leading_seconds,
            "trimmed_trailing_seconds": sample.trimmed_trailing_seconds,
            "clipped_sample_count": sample.clipped_sample_count,
            "repaired_click_count": sample.repaired_click_count,
            "long_internal_silences_seconds": list(sample.long_internal_silences_seconds),
            "median_pitch_hz": sample.median_pitch_hz,
            "warnings": list(sample.warnings),
        }
        for index, sample in enumerate((first, second), start=1)
    )
    duration = (len(first.samples) + silence_frames + len(second.samples)) / first.sample_rate
    return PreparedReference(
        path=destination_path,
        sample_sha256=(first.sha256, second.sha256),
        sample_count=2,
        sample_rate=first.sample_rate,
        duration_seconds=duration,
        samples=(reports[0], reports[1]),
        similarity_check=similarity,
        warnings=tuple(warnings),
    )
