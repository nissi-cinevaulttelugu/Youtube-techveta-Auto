from __future__ import annotations

from array import array
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import io
import json
import math
from pathlib import Path
import tempfile
import threading
import unittest
import wave

from voice_clone.audio import AudioPreparationError, _repair_isolated_clicks, prepare_two_samples
from voice_clone.client import VoiceStudioAPIError, VoiceStudioClient, VoiceStudioError, checked_generate
from voice_clone.qc import AudioValidationError, validate_audio, word_error_rate


def wav_bytes(*, seconds: float = 0.8, rate: int = 24000, amplitude: int = 10000, frequency: float = 180.0) -> bytes:
    count = int(seconds * rate)
    samples = array("h", (round(amplitude * math.sin(2 * math.pi * frequency * i / rate)) for i in range(count)))
    buffer = io.BytesIO()
    with wave.open(buffer, "wb") as writer:
        writer.setnchannels(1)
        writer.setsampwidth(2)
        writer.setframerate(rate)
        writer.writeframes(samples.tobytes())
    return buffer.getvalue()


def fake_mp3_bytes() -> bytes:
    # MPEG-1 Layer III, 128 kbps, 44.1 kHz; three frame-shaped test packets.
    frame = bytes.fromhex("fffb9000") + bytes(413)
    return frame * 3


def write_pcm16(path: Path, *, seconds: float, frequency: float, leading_silence: float = 0.0,
                trailing_silence: float = 0.0, rate: int = 24000, amplitude: int = 9000) -> None:
    count = int(seconds * rate)
    lead = int(leading_silence * rate)
    tail = int(trailing_silence * rate)
    values = array("h", [0]) * lead
    for index in range(count):
        envelope = min(1.0, (index + 1) / max(1, rate // 10), (count - index) / max(1, rate // 10))
        values.append(round(amplitude * max(0.0, envelope) * math.sin(2 * math.pi * frequency * index / rate)))
    values.extend(array("h", [0]) * tail)
    with wave.open(str(path), "wb") as writer:
        writer.setnchannels(1)
        writer.setsampwidth(2)
        writer.setframerate(rate)
        writer.writeframes(values.tobytes())


class VoiceCloneAudioTests(unittest.TestCase):
    def test_two_distinct_samples_are_combined_and_both_hashes_recorded(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            first = root / "voice_sample_1.wav"
            second = root / "voice_sample_2.wav"
            composite = root / "composite.wav"
            write_pcm16(first, seconds=8.0, frequency=150, leading_silence=0.7, trailing_silence=0.8)
            write_pcm16(second, seconds=8.0, frequency=170, leading_silence=0.6, trailing_silence=0.7)

            prepared = prepare_two_samples(first, second, composite)
            manifest = prepared.manifest()

            self.assertEqual(prepared.sample_count, 2)
            self.assertEqual(len(manifest["sample_sha256"]), 2)
            self.assertNotEqual(*manifest["sample_sha256"])
            self.assertFalse(manifest["similarity_check"]["is_speaker_identity_verified"])
            with wave.open(str(composite), "rb") as reader:
                self.assertEqual(reader.getnchannels(), 1)
                self.assertEqual(reader.getsampwidth(), 2)
                self.assertLessEqual(reader.getnframes() / reader.getframerate(), 15.0)
                self.assertGreater(reader.getnframes(), 0)
            self.assertTrue(any("Trimmed" in warning for warning in prepared.warnings))

    def test_duplicate_and_incompatible_inputs_are_rejected(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            first = root / "a.wav"
            second = root / "b.wav"
            out = root / "out.wav"
            write_pcm16(first, seconds=3.0, frequency=150)
            second.write_bytes(first.read_bytes())
            with self.assertRaisesRegex(AudioPreparationError, "byte-identical"):
                prepare_two_samples(first, second, out)
            with self.assertRaisesRegex(AudioPreparationError, "different files"):
                prepare_two_samples(first, first, out)

            write_pcm16(second, seconds=3.0, frequency=150, rate=16000)
            with self.assertRaisesRegex(AudioPreparationError, "Sample rates differ"):
                prepare_two_samples(first, second, out)

    def test_long_inputs_are_balanced_so_both_fit_reference_budget(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            first = root / "a.wav"
            second = root / "b.wav"
            write_pcm16(first, seconds=12.0, frequency=135)
            write_pcm16(second, seconds=11.0, frequency=185)
            prepared = prepare_two_samples(first, second, root / "out.wav", max_total_seconds=12.0)
            self.assertLessEqual(prepared.duration_seconds, 12.0)
            self.assertTrue(all(item["cropped_seconds"] > 0 for item in prepared.samples))
            self.assertIsNotNone(prepared.similarity_check["median_pitch_sample_1_hz"])
            self.assertIsNotNone(prepared.similarity_check["median_pitch_sample_2_hz"])

    def test_clipped_and_non_pcm16_inputs_are_rejected(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            first = root / "clipped.wav"
            second = root / "plain.wav"
            clipped = array("h", [32767]) * (24000 * 3)
            with wave.open(str(first), "wb") as writer:
                writer.setnchannels(1)
                writer.setsampwidth(2)
                writer.setframerate(24000)
                writer.writeframes(clipped.tobytes())
            write_pcm16(second, seconds=3.0, frequency=150)
            with self.assertRaisesRegex(AudioPreparationError, "clipping"):
                prepare_two_samples(first, second, root / "out.wav")

            bad_width = root / "24bit.wav"
            with wave.open(str(bad_width), "wb") as writer:
                writer.setnchannels(1)
                writer.setsampwidth(3)
                writer.setframerate(24000)
                writer.writeframes(b"\0\0\0" * 24000 * 3)
            with self.assertRaisesRegex(AudioPreparationError, "16-bit PCM"):
                prepare_two_samples(bad_width, second, root / "out.wav")

    def test_isolated_click_spikes_are_interpolated_without_filtering_neighbors(self):
        original = array("h", [100, 120, 30000, 130, 140])
        cleaned, repaired = _repair_isolated_clicks(original)
        self.assertEqual(repaired, 1)
        self.assertEqual(cleaned[2], 125)
        self.assertEqual(original[2], 30000)

    def test_integrity_and_wer_checks(self):
        good = wav_bytes()
        qc = validate_audio(good, "wav")
        self.assertEqual(qc.format, "wav")
        self.assertGreater(qc.duration_seconds, 0.5)
        silence = io.BytesIO()
        with wave.open(silence, "wb") as writer:
            writer.setnchannels(1)
            writer.setsampwidth(2)
            writer.setframerate(24000)
            writer.writeframes(array("h", [0]) * 24000)
        with self.assertRaisesRegex(AudioValidationError, "silent"):
            validate_audio(silence.getvalue(), "wav")
        self.assertAlmostEqual(word_error_rate("Hello, world!", "hello world"), 0.0)
        self.assertGreater(word_error_rate("hello there", "hello"), 0.0)


class _FakeVoiceStudio(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.0"
    speech_count = 0
    speech_audio = wav_bytes()
    fail_first_speech = False
    always_invalid_speech = False
    last_speech_body = b""
    mp3_audio = b""
    mp3_downloads = 0
    drop_chunks = False
    transcription_calls = 0
    profile_uploads = 0
    last_profile_body = b""

    def log_message(self, _format, *args):
        pass

    def _reply(self, status: int, payload: bytes, content_type: str = "application/json"):
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(payload)))
        self.end_headers()
        self.wfile.write(payload)

    def do_GET(self):
        if self.path == "/health":
            self._reply(200, json.dumps({"status": "ok", "version": "test", "device": "cpu"}).encode())
        elif self.path == "/engines/tts":
            self._reply(200, json.dumps({
                "active": "omnivoice",
                "backends": [{"id": "omnivoice", "available": True, "supports_cloning": True, "max_ref_seconds": 15.0}],
            }).encode())
        elif self.path == "/models":
            self._reply(200, json.dumps({"models": [{
                "repo_id": "test/omnivoice", "label": "Test TTS", "role": "TTS",
                "engines": ["omnivoice"], "installed": True, "size_gb": 1.0,
                "license_info": "MIT",
            }]}).encode())
        elif self.path == "/profiles/profile-1":
            self._reply(200, json.dumps({"id": "profile-1", "kind": "clone", "ref_audio_path": "profile-1.wav"}).encode())
        elif self.path == "/audio/abcdef12.mp3":
            type(self).mp3_downloads += 1
            self._reply(200, type(self).mp3_audio, "audio/mpeg")
        else:
            self._reply(404, b'{"detail":"not found"}')

    def do_POST(self):
        length = int(self.headers.get("Content-Length", "0"))
        body = self.rfile.read(length)
        if self.path == "/profiles":
            type(self).profile_uploads += 1
            type(self).last_profile_body = body
            self._reply(200, json.dumps({"id": "profile-1", "kind": "clone", "ref_audio_path": "profile-1.wav"}).encode())
        elif self.path == "/generate":
            type(self).speech_count += 1
            type(self).last_speech_body = body
            if type(self).always_invalid_speech or (type(self).fail_first_speech and type(self).speech_count == 1):
                payload = b"not a wav"
            else:
                payload = type(self).speech_audio
            self.send_response(200)
            self.send_header("Content-Type", "audio/wav")
            self.send_header("Content-Length", str(len(payload)))
            self.send_header("X-Audio-Id", "abcdef12")
            if type(self).drop_chunks:
                self.send_header("X-OmniVoice-Dropped-Chunks", "1")
                self.send_header("X-OmniVoice-Dropped-Text", "some narration was not synthesized")
            self.end_headers()
            self.wfile.write(payload)
        elif self.path == "/v1/audio/transcriptions":
            type(self).transcription_calls += 1
            language = b"name=\"language\"\r\n\r\nen" if b"\r\n\r\nen\r\n" in body else b"te"
            text = "This is a short preview of my voice." if language == b"name=\"language\"\r\n\r\nen" else "ఇది నా స్వరంలో చిన్న పరీక్ష."
            self._reply(200, text.encode("utf-8"), "text/plain; charset=utf-8")
        else:
            self._reply(404, b'{"detail":"not found"}')


class VoiceCloneClientTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        _FakeVoiceStudio.speech_count = 0
        _FakeVoiceStudio.speech_audio = wav_bytes()
        _FakeVoiceStudio.mp3_audio = fake_mp3_bytes()
        _FakeVoiceStudio.mp3_downloads = 0
        _FakeVoiceStudio.drop_chunks = False
        _FakeVoiceStudio.fail_first_speech = False
        _FakeVoiceStudio.transcription_calls = 0
        _FakeVoiceStudio.profile_uploads = 0
        cls.server = ThreadingHTTPServer(("127.0.0.1", 0), _FakeVoiceStudio)
        cls.thread = threading.Thread(target=cls.server.serve_forever, daemon=True)
        cls.thread.start()
        cls.base_url = f"http://127.0.0.1:{cls.server.server_port}"

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()
        cls.thread.join(timeout=2)

    def setUp(self):
        _FakeVoiceStudio.speech_count = 0
        _FakeVoiceStudio.mp3_downloads = 0
        _FakeVoiceStudio.drop_chunks = False
        _FakeVoiceStudio.fail_first_speech = False
        _FakeVoiceStudio.always_invalid_speech = False

    def test_health_engine_model_and_no_auto_download(self):
        client = VoiceStudioClient(self.base_url)
        ready = client.require_ready("omnivoice")
        self.assertEqual(ready["health"]["status"], "ok")
        self.assertTrue(ready["supports_cloning"])
        self.assertTrue(ready["model"]["installed"])

    def test_remote_private_endpoint_is_blocked_without_explicit_tls_opt_in(self):
        with self.assertRaisesRegex(VoiceStudioError, "Remote VoiceStudio is disabled"):
            VoiceStudioClient("http://example.invalid:3900")
        with self.assertRaisesRegex(VoiceStudioError, "HTTPS"):
            VoiceStudioClient(
                "http://example.invalid:3900", allow_remote=True, api_key="test-key"
            )

    def test_generation_retries_invalid_audio_and_publishes_only_valid_result(self):
        client = VoiceStudioClient(self.base_url)
        output = Path(tempfile.mkdtemp()) / "clone.wav"
        _FakeVoiceStudio.fail_first_speech = True
        path, qc, attempts = checked_generate(
            client, output=output, profile_id="profile-1", text="Hello", language="en",
            engine_id="omnivoice", response_format="wav", seed=42, speed=1.0,
        )
        self.assertEqual(attempts, 2)
        self.assertTrue(path.is_file())
        self.assertEqual(qc.format, "wav")
        self.assertEqual(_FakeVoiceStudio.speech_count, 2)
        self.assertFalse(list(output.parent.glob("*.part")))
        separator = bytes((13, 10, 13, 10))
        ending = bytes((13, 10))
        self.assertIn(b'name="profile_id"' + separator + b'profile-1' + ending, _FakeVoiceStudio.last_speech_body)
        self.assertIn(b'name="denoise"' + separator + b'true' + ending, _FakeVoiceStudio.last_speech_body)
        self.assertIn(b'name="max_chunk_chars"' + separator + b'800' + ending, _FakeVoiceStudio.last_speech_body)
        self.assertIn(b'name="crossfade_ms"' + separator + b'50' + ending, _FakeVoiceStudio.last_speech_body)

    def test_long_video_script_uses_native_chunked_generation_not_4096_char_api(self):
        client = VoiceStudioClient(self.base_url)
        long_text = "This is one video script sentence. " * 220
        self.assertGreater(len(long_text), 4096)
        audio = client.generate_speech(
            profile_id="profile-1", text=long_text, language="en", engine_id="omnivoice",
            response_format="wav", seed=42, speed=1.0,
        )
        self.assertEqual(audio, _FakeVoiceStudio.speech_audio)
        self.assertEqual(_FakeVoiceStudio.speech_count, 1)
        self.assertIn(b"This is one video script sentence.", _FakeVoiceStudio.last_speech_body)
        self.assertIn(b'name="max_chunk_chars"', _FakeVoiceStudio.last_speech_body)

    def test_text_file_cli_reads_and_generates_a_complete_long_script(self):
        from voice_clone.cli import main

        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            script = root / "script.txt"
            script.write_text("This is a full video narration sentence. " * 150, encoding="utf-8")
            profile_file = root / "profile.json"
            profile_file.write_text(json.dumps({
                "profile_id": "profile-1",
                "sample_count": 2,
                "sample_sha256": ["a" * 64, "b" * 64],
                "engine_id": "omnivoice",
                "seed": 42,
            }), encoding="utf-8")
            output = root / "narration.wav"
            result = main([
                "--base-url", self.base_url,
                "speak",
                "--text-file", str(script),
                "--language", "en",
                "--format", "wav",
                "--output", str(output),
                "--profile-file", str(profile_file),
                "--no-verify-pronunciation",
            ])
            self.assertEqual(result, 0)
            self.assertTrue(output.is_file())
            self.assertGreater(len(script.read_text(encoding="utf-8")), 4096)
            self.assertIn(b"This is a full video narration sentence.", _FakeVoiceStudio.last_speech_body)

    def test_generation_refuses_voice_studio_reported_dropped_script_chunks(self):
        client = VoiceStudioClient(self.base_url)
        _FakeVoiceStudio.drop_chunks = True
        with self.assertRaisesRegex(VoiceStudioAPIError, "did not render all requested text") as caught:
            client.generate_speech(
                profile_id="profile-1", text="A full script.", language="en", engine_id="omnivoice",
                response_format="wav", seed=42, speed=1.0,
            )
        self.assertEqual(caught.exception.status, 422)

    def test_mp3_generation_fetches_encoded_export_from_voice_studio(self):
        client = VoiceStudioClient(self.base_url)
        audio = client.generate_speech(
            profile_id="profile-1", text="Hello from the full production pack.", language="en",
            engine_id="omnivoice", response_format="mp3", seed=42, speed=1.0,
        )
        self.assertEqual(audio, _FakeVoiceStudio.mp3_audio)
        self.assertEqual(_FakeVoiceStudio.mp3_downloads, 1)
        self.assertEqual(validate_audio(audio, "mp3").format, "mp3")

    def test_two_invalid_generation_attempts_never_publish_output(self):
        client = VoiceStudioClient(self.base_url)
        with tempfile.TemporaryDirectory() as temporary:
            output = Path(temporary) / "bad.wav"
            _FakeVoiceStudio.always_invalid_speech = True
            with self.assertRaisesRegex(VoiceStudioError, "no output file was published"):
                checked_generate(
                    client, output=output, profile_id="profile-1", text="Hello", language="en",
                    engine_id="omnivoice", response_format="wav", seed=42, speed=1.0,
                )
            self.assertEqual(_FakeVoiceStudio.speech_count, 2)
            self.assertFalse(output.exists())
            self.assertFalse(list(output.parent.glob("*.part")))

    def test_full_setup_creates_one_profile_and_tests_both_languages(self):
        from voice_clone.cli import main

        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            sample_1 = root / "voice_sample_1.wav"
            sample_2 = root / "voice_sample_2.wav"
            write_pcm16(sample_1, seconds=5.0, frequency=150)
            write_pcm16(sample_2, seconds=5.0, frequency=170)
            profile_file = root / ".voice_clone" / "profile.json"
            outputs = root / "out"
            result = main([
                "--base-url", self.base_url,
                "setup",
                "--name", "Test Voice",
                "--sample-1", str(sample_1),
                "--sample-2", str(sample_2),
                "--profile-file", str(profile_file),
                "--output-dir", str(outputs),
            ])
            self.assertEqual(result, 0)
            manifest = json.loads(profile_file.read_text(encoding="utf-8"))
            self.assertEqual(manifest["sample_count"], 2)
            self.assertEqual(manifest["kind"], "clone")
            self.assertEqual(manifest["profile_id"], "profile-1")
            self.assertTrue((outputs / "voice_clone_test_en.wav").is_file())
            self.assertTrue((outputs / "voice_clone_test_te.wav").is_file())
            self.assertEqual(_FakeVoiceStudio.profile_uploads, 1)
            self.assertIn(b"two_sample_reference.wav", _FakeVoiceStudio.last_profile_body)
            self.assertEqual(_FakeVoiceStudio.transcription_calls, 2)


if __name__ == "__main__":
    unittest.main()
