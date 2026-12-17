"""Model-free integrity and pronunciation checks for generated audio."""
from __future__ import annotations

from array import array
from dataclasses import asdict, dataclass
import io
import math
import re
import unicodedata
import wave


class AudioValidationError(ValueError):
    """Raised when a generated response is empty, corrupt, or not the requested format."""


@dataclass(frozen=True)
class AudioQC:
    format: str
    duration_seconds: float
    sample_rate: int | None
    channels: int | None
    peak_dbfs: float | None
    rms_dbfs: float | None
    clipped_sample_count: int
    silent_window_percent: float | None
    warnings: tuple[str, ...]

    def as_dict(self) -> dict:
        result = asdict(self)
        result["warnings"] = list(self.warnings)
        return result


def _dbfs(value: float) -> float:
    if value <= 0:
        return -120.0
    return 20.0 * math.log10(value / 32768.0)


def _read_wav(data: bytes) -> AudioQC:
    try:
        with wave.open(io.BytesIO(data), "rb") as reader:
            channels = reader.getnchannels()
            width = reader.getsampwidth()
            rate = reader.getframerate()
            frame_count = reader.getnframes()
            if reader.getcomptype() != "NONE":
                raise AudioValidationError("The generated WAV is not uncompressed PCM.")
            if channels not in (1, 2) or width != 2 or not 8000 <= rate <= 192000:
                raise AudioValidationError(
                    f"Unsupported generated WAV layout: {channels} channel(s), {width * 8}-bit, {rate} Hz."
                )
            if frame_count <= 0:
                raise AudioValidationError("The generated WAV has no audio frames.")
            pcm = reader.readframes(frame_count)
            if len(pcm) != frame_count * channels * width:
                raise AudioValidationError("The generated WAV is truncated.")
    except AudioValidationError:
        raise
    except (OSError, EOFError, wave.Error) as exc:
        raise AudioValidationError(f"The generated WAV header or payload is invalid: {exc}") from exc

    interleaved = array("h")
    interleaved.frombytes(pcm)
    import sys
    if sys.byteorder != "little":
        interleaved.byteswap()
    if not interleaved:
        raise AudioValidationError("The generated WAV is empty.")
    peak = max(abs(value) for value in interleaved)
    rms = math.sqrt(sum(value * value for value in interleaved) / len(interleaved))
    clipped = sum(1 for value in interleaved if abs(value) >= 32760)
    duration = frame_count / rate
    window_frames = max(1, int(rate * 0.1)) * channels
    window_count = 0
    silent_windows = 0
    for start in range(0, len(interleaved), window_frames):
        section = interleaved[start : start + window_frames]
        if not section:
            continue
        level = math.sqrt(sum(value * value for value in section) / len(section))
        window_count += 1
        if level < 32768.0 * 10.0 ** (-55.0 / 20.0):
            silent_windows += 1
    silent_percent = 100.0 * silent_windows / max(1, window_count)
    if duration < 0.15:
        raise AudioValidationError(f"The generated WAV is too short ({duration:.3f}s).")
    if peak == 0 or _dbfs(rms) < -55.0 or silent_percent >= 99.0:
        raise AudioValidationError("The generated WAV is silent or nearly silent.")
    if clipped / len(interleaved) > 0.001:
        raise AudioValidationError("The generated WAV contains substantial clipping.")

    warnings: list[str] = []
    if clipped:
        warnings.append(f"{clipped} samples are near full scale; listen for clipping.")
    if silent_percent > 50:
        warnings.append(f"{silent_percent:.1f}% of 100 ms windows are near-silent; review pauses and tails.")
    if _dbfs(peak) > -0.5:
        warnings.append("Peak level is very close to 0 dBFS; listen for distortion.")
    return AudioQC(
        format="wav",
        duration_seconds=round(duration, 3),
        sample_rate=rate,
        channels=channels,
        peak_dbfs=round(_dbfs(peak), 2),
        rms_dbfs=round(_dbfs(rms), 2),
        clipped_sample_count=clipped,
        silent_window_percent=round(silent_percent, 2),
        warnings=tuple(warnings),
    )


def _find_mp3_frame(data: bytes) -> int | None:
    """Locate a plausible MPEG audio frame after an optional ID3v2 header."""
    start = 0
    if data.startswith(b"ID3") and len(data) >= 10:
        size_bytes = data[6:10]
        if all(value < 0x80 for value in size_bytes):
            tag_size = ((size_bytes[0] << 21) | (size_bytes[1] << 14) | (size_bytes[2] << 7) | size_bytes[3])
            start = min(len(data), 10 + tag_size)
    scan_end = min(len(data) - 4, start + 128 * 1024)
    for offset in range(start, max(start, scan_end)):
        header = int.from_bytes(data[offset : offset + 4], "big")
        if (header >> 21) != 0x7FF:
            continue
        version = (header >> 19) & 0b11
        layer = (header >> 17) & 0b11
        bitrate_index = (header >> 12) & 0b1111
        sample_index = (header >> 10) & 0b11
        if version == 0b01 or layer == 0 or bitrate_index in (0, 0b1111) or sample_index == 0b11:
            continue
        return offset
    return None


def validate_audio(data: bytes, requested_format: str) -> AudioQC:
    """Validate a complete WAV or MP3 response before publishing it to disk."""
    if not data:
        raise AudioValidationError("VoiceStudio returned an empty audio response.")
    if len(data) > 128 * 1024 * 1024:
        raise AudioValidationError("Generated audio is larger than the 128 MiB safety limit.")
    fmt = requested_format.lower()
    if fmt == "wav":
        if not data.startswith(b"RIFF") or data[8:12] != b"WAVE":
            raise AudioValidationError("VoiceStudio did not return a RIFF/WAVE file.")
        return _read_wav(data)
    if fmt == "mp3":
        if len(data) < 1024 or _find_mp3_frame(data) is None:
            raise AudioValidationError("VoiceStudio did not return a decodable-looking MP3 stream.")
        warnings = (
            "MP3 framing was checked; sample-level clipping/silence analysis requires decoding. Preview the file.",
        )
        return AudioQC(
            format="mp3",
            duration_seconds=0.0,
            sample_rate=None,
            channels=None,
            peak_dbfs=None,
            rms_dbfs=None,
            clipped_sample_count=0,
            silent_window_percent=None,
            warnings=warnings,
        )
    raise AudioValidationError("Only WAV and MP3 output formats are supported.")


def _normalise_for_words(text: str) -> list[str]:
    normalized = unicodedata.normalize("NFKC", text).casefold()
    kept: list[str] = []
    for char in normalized:
        category = unicodedata.category(char)
        if char.isspace() or category[0] in {"L", "N", "M"}:
            kept.append(char)
        else:
            kept.append(" ")
    return " ".join("".join(kept).split()).split()


def word_error_rate(expected: str, heard: str) -> float | None:
    """Return token WER; this is an ASR sanity measure, not a pronunciation judge."""
    reference = _normalise_for_words(expected)
    hypothesis = _normalise_for_words(heard)
    if not reference:
        return None
    previous = list(range(len(hypothesis) + 1))
    for row, token in enumerate(reference, start=1):
        current = [row]
        for column, heard_token in enumerate(hypothesis, start=1):
            current.append(
                min(
                    current[column - 1] + 1,
                    previous[column] + 1,
                    previous[column - 1] + (token != heard_token),
                )
            )
        previous = current
    return previous[-1] / len(reference)
