"""Small, dependency-free client for VoiceStudio's documented HTTP API."""
from __future__ import annotations

import ipaddress
import json
import os
from pathlib import Path
import re
import secrets
import time
from urllib.error import HTTPError, URLError
from urllib.parse import quote, urlsplit, urlunsplit
from urllib.request import HTTPRedirectHandler, Request, build_opener


DEFAULT_BASE_URL = "http://127.0.0.1:3900"
MAX_JSON_BYTES = 16 * 1024 * 1024
MAX_AUDIO_BYTES = 128 * 1024 * 1024
MAX_REFERENCE_BYTES = 128 * 1024 * 1024
MAX_GENERATION_CHARS = 16_000
PROFILE_ID_RE = re.compile(r"^[A-Za-z0-9_-]{1,64}$")
AUDIO_ID_RE = re.compile(r"^[0-9a-f]{8}$")


def _multipart_text_fields(fields: list[tuple[str, str]]) -> tuple[bytes, str]:
    """Encode bounded plain-text multipart fields for VoiceStudio's /generate API."""
    boundary = "----VoiceClone" + secrets.token_hex(20)
    chunks: list[bytes] = []
    for key, value in fields:
        if not re.fullmatch(r"[a-z_]+", key):
            raise ValueError("Invalid multipart field name")
        chunks.append(f"--{boundary}\r\n".encode("ascii"))
        chunks.append(f'Content-Disposition: form-data; name="{key}"\r\n\r\n'.encode("ascii"))
        chunks.append(value.encode("utf-8"))
        chunks.append(b"\r\n")
    chunks.append(f"--{boundary}--\r\n".encode("ascii"))
    return b"".join(chunks), boundary


class VoiceStudioError(RuntimeError):
    """User-facing API, network, or readiness failure."""


class VoiceStudioAPIError(VoiceStudioError):
    def __init__(self, status: int, message: str, payload=None):
        super().__init__(f"VoiceStudio HTTP {status}: {message}")
        self.status = status
        self.message = message
        self.payload = payload


class _NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        # Never forward bearer/PIN credentials or personal audio to a redirect target.
        return None


def _is_loopback(host: str | None) -> bool:
    if not host:
        return False
    if host.lower() == "localhost":
        return True
    try:
        return ipaddress.ip_address(host).is_loopback
    except ValueError:
        return False


def _detail_from_body(body: bytes) -> str:
    try:
        payload = json.loads(body.decode("utf-8", "replace"))
    except (ValueError, UnicodeDecodeError):
        return body.decode("utf-8", "replace").strip()[:1000] or "request failed"
    if isinstance(payload, dict):
        detail = payload.get("detail")
        if isinstance(detail, dict):
            detail = detail.get("message") or detail.get("detail") or str(detail)
        if detail is None and isinstance(payload.get("error"), dict):
            detail = payload["error"].get("message")
        if detail is not None:
            return str(detail)[:1000]
    return str(payload)[:1000]


class VoiceStudioClient:
    """HTTP wrapper for health, engine/model discovery, profiles, and speech."""

    def __init__(
        self,
        base_url: str | None = None,
        *,
        api_key: str | None = None,
        pin: str | None = None,
        allow_remote: bool = False,
        timeout_seconds: float = 1800.0,
    ):
        raw = (base_url or os.getenv("VOICESTUDIO_BASE_URL") or DEFAULT_BASE_URL).strip()
        parts = urlsplit(raw)
        if parts.scheme not in {"http", "https"} or not parts.hostname:
            raise VoiceStudioError("VoiceStudio URL must be an absolute http:// or https:// URL.")
        if parts.username or parts.password or parts.query or parts.fragment:
            raise VoiceStudioError("Put no credentials, query parameters, or fragments in the VoiceStudio URL.")
        loopback = _is_loopback(parts.hostname)
        key = api_key if api_key is not None else os.getenv("VOICESTUDIO_API_KEY")
        share_pin = pin if pin is not None else os.getenv("VOICESTUDIO_PIN")
        if not loopback:
            if not allow_remote:
                raise VoiceStudioError(
                    "Remote VoiceStudio is disabled for private voice samples. Pass --allow-remote only after reviewing the destination."
                )
            if parts.scheme != "https":
                raise VoiceStudioError("Remote VoiceStudio connections must use HTTPS to protect voice samples and credentials.")
            if not key and not share_pin:
                raise VoiceStudioError("Remote VoiceStudio requires VOICESTUDIO_API_KEY or VOICESTUDIO_PIN.")
        if not loopback and parts.scheme == "http":
            raise VoiceStudioError("Do not send voice samples to a remote HTTP endpoint; use HTTPS.")

        self.base_url = urlunsplit((parts.scheme, parts.netloc, parts.path.rstrip("/"), "", ""))
        self.api_key = key.strip() if key and key.strip() else None
        self.pin = share_pin.strip() if share_pin and share_pin.strip() else None
        self.timeout_seconds = max(1.0, float(timeout_seconds))
        self._opener = build_opener(_NoRedirect())

    def _url(self, route: str) -> str:
        if not route.startswith("/") or "?" in route or "#" in route:
            raise ValueError("API route must be an absolute path without a query or fragment.")
        return self.base_url + route

    def _headers(self, content_type: str | None = None) -> dict[str, str]:
        headers = {"User-Agent": "Youtube-techveta-Auto-VoiceClone/1.0", "Accept": "application/json, audio/wav, audio/mpeg"}
        if content_type:
            headers["Content-Type"] = content_type
        if self.api_key:
            headers["Authorization"] = f"Bearer {self.api_key}"
        if self.pin:
            headers["X-OmniVoice-Pin"] = self.pin
        return headers

    @staticmethod
    def _read_limited(response, limit: int) -> bytes:
        chunks: list[bytes] = []
        total = 0
        while True:
            chunk = response.read(min(64 * 1024, limit + 1 - total))
            if not chunk:
                break
            total += len(chunk)
            if total > limit:
                raise VoiceStudioError(f"VoiceStudio response exceeds the {limit // (1024 * 1024)} MiB safety limit.")
            chunks.append(chunk)
        return b"".join(chunks)

    def _request(self, method: str, route: str, body: bytes | None = None, *, content_type: str | None = None,
                 response_limit: int = MAX_JSON_BYTES, timeout: float | None = None) -> tuple[bytes, dict[str, str]]:
        request = Request(self._url(route), data=body, headers=self._headers(content_type), method=method)
        try:
            with self._opener.open(request, timeout=timeout or self.timeout_seconds) as response:
                status = response.getcode()
                response_headers = {name.lower(): value for name, value in response.headers.items()}
                payload = self._read_limited(response, response_limit)
        except HTTPError as exc:
            try:
                error_body = exc.read(16 * 1024)
            except OSError:
                error_body = b""
            message = _detail_from_body(error_body)
            raise VoiceStudioAPIError(exc.code, message, error_body) from exc
        except (URLError, TimeoutError, OSError) as exc:
            reason = getattr(exc, "reason", exc)
            raise VoiceStudioError(f"Could not reach VoiceStudio at {self.base_url}: {reason}") from exc
        if status < 200 or status >= 300:
            raise VoiceStudioAPIError(status, f"unexpected HTTP status {status}")
        return payload, response_headers

    def _json(self, method: str, route: str, value: dict | None = None) -> dict:
        body = None if value is None else json.dumps(value, ensure_ascii=False).encode("utf-8")
        raw, _ = self._request(
            method,
            route,
            body,
            content_type="application/json" if body is not None else None,
        )
        try:
            result = json.loads(raw.decode("utf-8"))
        except (ValueError, UnicodeDecodeError) as exc:
            raise VoiceStudioError(f"VoiceStudio returned invalid JSON from {route}.") from exc
        if not isinstance(result, dict):
            raise VoiceStudioError(f"VoiceStudio returned an unexpected response from {route}.")
        return result

    def health(self) -> dict:
        return self._json("GET", "/health")

    def tts_engines(self) -> dict:
        return self._json("GET", "/engines/tts")

    def models(self) -> dict:
        return self._json("GET", "/models")

    def inspect(self, engine_id: str | None = None) -> dict:
        """Check liveness, clone capability, and the selected engine's model state."""
        health = self.health()
        if health.get("status") != "ok":
            state = health.get("label") or health.get("step") or health.get("status") or "unknown"
            raise VoiceStudioError(f"VoiceStudio backend is not ready yet ({state}). Start the app and retry.")

        tts = self.tts_engines()
        selected = engine_id or tts.get("active")
        if not isinstance(selected, str) or not selected:
            raise VoiceStudioError("VoiceStudio did not report an active TTS engine; choose one in the app or pass --engine.")
        backends = tts.get("backends") or []
        engine = next((item for item in backends if isinstance(item, dict) and item.get("id") == selected), None)
        if engine is None:
            known = ", ".join(str(item.get("id")) for item in backends if isinstance(item, dict)) or "none reported"
            raise VoiceStudioError(f"VoiceStudio has no TTS engine {selected!r}. Available: {known}.")

        supports_clone = engine.get("supports_cloning")
        if supports_clone is None:
            capabilities = engine.get("capabilities")
            if isinstance(capabilities, dict):
                supports_clone = capabilities.get("cloning", capabilities.get("supports_cloning"))
                if supports_clone is None and isinstance(capabilities.get("modes"), list):
                    supports_clone = "clone" in capabilities["modes"]
        if supports_clone is False:
            raise VoiceStudioError(f"VoiceStudio engine {selected!r} does not support reference-audio cloning.")

        available = engine.get("available")
        if available is False:
            reason = engine.get("reason") or "the engine reports unavailable"
            raise VoiceStudioError(f"VoiceStudio engine {selected!r} is unavailable: {reason}")
        routing_status = engine.get("routing_status")
        if routing_status == "unavailable":
            reason = engine.get("routing_reason") or "no compatible compute device was reported"
            raise VoiceStudioError(f"VoiceStudio cannot route engine {selected!r} on this device: {reason}")

        model_result: dict = {"known": False, "installed": None, "matching": []}
        model_payload = self.models()
        catalogue = model_payload.get("models") or []
        matching = [
            item for item in catalogue
            if isinstance(item, dict) and selected in (item.get("engines") or [])
            and str(item.get("role", "TTS")).upper() == "TTS"
        ]
        if matching:
            installed = [item for item in matching if item.get("installed") is True]
            model_result = {
                "known": True,
                "installed": bool(installed),
                "matching": [
                    {
                        "repo_id": item.get("repo_id"),
                        "label": item.get("label"),
                        "installed": bool(item.get("installed")),
                        "size_gb": item.get("size_gb"),
                        "license_info": item.get("license_info"),
                        "license_acceptance": item.get("license_acceptance"),
                    }
                    for item in matching
                ],
            }

        return {
            "health": health,
            "engine_id": selected,
            "engine": engine,
            "supports_cloning": supports_clone,
            "available": available,
            "model": model_result,
        }

    def require_ready(self, engine_id: str | None = None) -> dict:
        result = self.inspect(engine_id)
        if result["supports_cloning"] is not True:
            raise VoiceStudioError(
                f"VoiceStudio engine {result['engine_id']!r} does not explicitly report reference-audio cloning support; "
                "refusing to fall back to a preset/default voice."
            )
        if result["available"] is not True:
            status = "not available" if result["available"] is False else "readiness is unknown"
            raise VoiceStudioError(
                f"VoiceStudio engine {result['engine_id']!r} {status}; refusing to generate with an unverified engine."
            )
        model = result["model"]
        if model.get("known") and model.get("installed") is False:
            descriptions = []
            for item in model.get("matching", []):
                size = f", about {item['size_gb']} GiB" if item.get("size_gb") is not None else ""
                licence = item.get("license_info")
                if isinstance(licence, dict):
                    licence = licence.get("name") or licence.get("spdx") or licence.get("id")
                suffix = f", license: {licence}" if licence else ""
                descriptions.append(f"{item.get('repo_id') or item.get('label')}{size}{suffix}")
            detail = "; ".join(descriptions) or "the required TTS model"
            raise VoiceStudioError(
                f"VoiceStudio has no installed clone model for {result['engine_id']!r} ({detail}). "
                "Review its size and license in VoiceStudio, install it there, then rerun this command. "
                "This integration never downloads models without your approval."
            )
        return result

    def create_profile(self, reference_path: str | os.PathLike[str], *, name: str, ref_text: str = "",
                       language: str = "Auto", seed: int = 42) -> dict:
        profile_name = name.strip()
        if not profile_name:
            raise VoiceStudioError("Voice profile name must not be blank.")
        path = Path(reference_path)
        if not path.is_file():
            raise VoiceStudioError("Prepared two-sample reference WAV does not exist.")
        size = path.stat().st_size
        if size > MAX_REFERENCE_BYTES:
            raise VoiceStudioError("Prepared reference WAV exceeds the 128 MiB upload limit.")
        boundary = "----VoiceClone" + secrets.token_hex(20)
        chunks: list[bytes] = []

        def field(key: str, value: str) -> None:
            chunks.append(f"--{boundary}\r\n".encode("ascii"))
            chunks.append(f'Content-Disposition: form-data; name="{key}"\r\n\r\n'.encode("ascii"))
            chunks.append(value.encode("utf-8"))
            chunks.append(b"\r\n")

        field("name", profile_name)
        field("kind", "clone")
        field("ref_text", ref_text)
        field("language", language)
        field("seed", str(seed))
        chunks.append(f"--{boundary}\r\n".encode("ascii"))
        chunks.append(
            b'Content-Disposition: form-data; name="ref_audio"; filename="two_sample_reference.wav"\r\n'
        )
        chunks.append(b"Content-Type: audio/wav\r\n\r\n")
        with path.open("rb") as handle:
            while True:
                block = handle.read(1024 * 1024)
                if not block:
                    break
                chunks.append(block)
        chunks.append(b"\r\n")
        chunks.append(f"--{boundary}--\r\n".encode("ascii"))
        body = b"".join(chunks)
        raw, _ = self._request(
            "POST",
            "/profiles",
            body,
            content_type=f"multipart/form-data; boundary={boundary}",
            response_limit=MAX_JSON_BYTES,
        )
        try:
            result = json.loads(raw.decode("utf-8"))
        except (ValueError, UnicodeDecodeError) as exc:
            raise VoiceStudioError("VoiceStudio returned invalid profile JSON.") from exc
        if not isinstance(result, dict) or not isinstance(result.get("id"), str):
            raise VoiceStudioError("VoiceStudio did not return a saved voice-profile id.")
        return result

    def get_profile(self, profile_id: str) -> dict:
        if not PROFILE_ID_RE.fullmatch(profile_id):
            raise VoiceStudioError("Invalid VoiceStudio profile id.")
        return self._json("GET", f"/profiles/{quote(profile_id, safe='')}")

    def generate_speech(self, *, profile_id: str, text: str, language: str, engine_id: str,
                        response_format: str = "wav", seed: int = 42, speed: float = 1.0) -> bytes:
        """Generate from a saved clone profile using VoiceStudio's long-form /generate API.

        VoiceStudio handles sentence chunking/crossfades server-side, so complete
        video scripts are not truncated at the OpenAI-compatible endpoint's
        4096-character limit. The profile ID is always explicit.
        """
        if not PROFILE_ID_RE.fullmatch(profile_id):
            raise VoiceStudioError("A saved VoiceStudio clone-profile id is required; default voices are never used.")
        if response_format not in {"wav", "mp3"}:
            raise VoiceStudioError("Output format must be wav or mp3.")
        if language not in {"en", "te"}:
            raise VoiceStudioError("Language must be en (English) or te (Telugu).")
        value = text.strip()
        if not value:
            raise VoiceStudioError("Text to speak must not be blank.")
        if len(value) > MAX_GENERATION_CHARS:
            raise VoiceStudioError(
                f"VoiceStudio voiceover is limited to {MAX_GENERATION_CHARS:,} characters per take; split this script at a scene boundary."
            )
        if not 0.25 <= float(speed) <= 4.0:
            raise VoiceStudioError("Speech speed must be between 0.25 and 4.0.")
        if not isinstance(engine_id, str) or not engine_id.strip() or len(engine_id) > 64:
            raise VoiceStudioError("A valid VoiceStudio TTS engine id is required.")

        body, boundary = _multipart_text_fields([
            ("text", value),
            ("language", language),
            ("profile_id", profile_id),
            ("engine", engine_id),
            ("seed", str(int(seed))),
            ("speed", str(float(speed))),
            ("denoise", "true"),
            ("postprocess_output", "true"),
            ("effect_preset", "broadcast"),
            ("wav_bits", "16"),
            ("max_chunk_chars", "800"),
            ("crossfade_ms", "50"),
            ("stream", "false"),
        ])
        wav, headers = self._request(
            "POST",
            "/generate",
            body,
            content_type=f"multipart/form-data; boundary={boundary}",
            response_limit=MAX_AUDIO_BYTES,
        )
        content_type = headers.get("content-type", "").lower()
        if not content_type.startswith("audio/wav") and not content_type.startswith("audio/x-wav"):
            raise VoiceStudioAPIError(502, f"VoiceStudio /generate returned unexpected content type {content_type or 'unknown'}")
        try:
            dropped_chunks = int(headers.get("x-omnivoice-dropped-chunks", "0"))
        except ValueError:
            dropped_chunks = 1
        if dropped_chunks:
            detail = headers.get("x-omnivoice-dropped-text") or f"{dropped_chunks} speech chunk(s) produced no audio"
            raise VoiceStudioAPIError(422, f"VoiceStudio did not render all requested text: {detail}")
        if response_format == "wav":
            return wav

        audio_id = headers.get("x-audio-id", "")
        if not AUDIO_ID_RE.fullmatch(audio_id):
            raise VoiceStudioAPIError(502, "VoiceStudio did not return a valid audio id for MP3 export")
        mp3, mp3_headers = self._request(
            "GET",
            f"/audio/{audio_id}.mp3",
            response_limit=MAX_AUDIO_BYTES,
        )
        if "audio/mpeg" not in mp3_headers.get("content-type", "").lower():
            raise VoiceStudioAPIError(502, "VoiceStudio MP3 export returned an unexpected content type")
        return mp3

    def transcribe_file(self, path: str | os.PathLike[str], *, language: str) -> str:
        """Round-trip ASR for optional pronunciation review; does not change audio."""
        if language not in {"en", "te"}:
            raise VoiceStudioError("Transcription language must be en or te.")
        source = Path(path)
        if not source.is_file():
            raise VoiceStudioError("Audio file to transcribe does not exist.")
        size = source.stat().st_size
        if size > MAX_REFERENCE_BYTES:
            raise VoiceStudioError("Audio file exceeds the 128 MiB transcription upload limit.")
        boundary = "----VoiceClone" + secrets.token_hex(20)
        chunks = [
            f"--{boundary}\r\nContent-Disposition: form-data; name=\"model\"\r\n\r\nwhisper-1\r\n".encode("ascii"),
            f"--{boundary}\r\nContent-Disposition: form-data; name=\"language\"\r\n\r\n{language}\r\n".encode("ascii"),
            f"--{boundary}\r\nContent-Disposition: form-data; name=\"response_format\"\r\n\r\ntext\r\n".encode("ascii"),
            f"--{boundary}\r\nContent-Disposition: form-data; name=\"file\"; filename=\"audio{source.suffix.lower()}\"\r\n".encode("ascii"),
            b"Content-Type: application/octet-stream\r\n\r\n",
        ]
        with source.open("rb") as handle:
            while True:
                block = handle.read(1024 * 1024)
                if not block:
                    break
                chunks.append(block)
        chunks.extend([b"\r\n", f"--{boundary}--\r\n".encode("ascii")])
        raw, _ = self._request(
            "POST",
            "/v1/audio/transcriptions",
            b"".join(chunks),
            content_type=f"multipart/form-data; boundary={boundary}",
            response_limit=4 * 1024 * 1024,
        )
        return raw.decode("utf-8", "replace").strip()


def save_profile_manifest(path: str | os.PathLike[str], profile: dict) -> Path:
    """Atomically save a local pointer to VoiceStudio's persistent profile."""
    destination = Path(path).expanduser().resolve()
    destination.parent.mkdir(parents=True, exist_ok=True)
    temporary = destination.with_name(destination.name + ".part")
    data = json.dumps(profile, ensure_ascii=False, indent=2) + "\n"
    try:
        with temporary.open("w", encoding="utf-8") as handle:
            handle.write(data)
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(temporary, destination)
    except OSError as exc:
        try:
            temporary.unlink(missing_ok=True)
        except OSError:
            pass
        raise VoiceStudioError(f"Could not save local profile pointer: {exc}") from exc
    return destination


def load_profile_manifest(path: str | os.PathLike[str]) -> dict:
    source = Path(path).expanduser()
    try:
        value = json.loads(source.read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        raise VoiceStudioError(f"Could not read local profile pointer {source}: {exc}") from exc
    if not isinstance(value, dict) or not PROFILE_ID_RE.fullmatch(str(value.get("profile_id", ""))):
        raise VoiceStudioError(f"{source} does not contain a valid saved VoiceStudio clone profile.")
    hashes = value.get("sample_sha256")
    if (
        value.get("sample_count") != 2
        or not isinstance(hashes, list)
        or len(hashes) != 2
        or any(not isinstance(item, str) or not re.fullmatch(r"[a-f0-9]{64}", item) for item in hashes)
        or hashes[0] == hashes[1]
    ):
        raise VoiceStudioError("The saved profile pointer is not tied to exactly two distinct reference samples.")
    return value


def checked_generate(client: VoiceStudioClient, *, output: str | os.PathLike[str], profile_id: str, text: str,
                     language: str, engine_id: str, response_format: str, seed: int, speed: float,
                     retries: int = 1):
    """Generate to a temporary file, retry once on transient/invalid output, then atomically publish."""
    from .qc import AudioValidationError, validate_audio

    destination = Path(output).expanduser().resolve()
    expected_suffix = ".wav" if response_format == "wav" else ".mp3"
    if destination.suffix.lower() != expected_suffix:
        raise VoiceStudioError(f"Output path must end in {expected_suffix} for {response_format} format.")
    destination.parent.mkdir(parents=True, exist_ok=True)
    last_error: Exception | None = None
    attempts = max(1, min(2, int(retries) + 1))

    for attempt in range(1, attempts + 1):
        try:
            audio = client.generate_speech(
                profile_id=profile_id,
                text=text,
                language=language,
                engine_id=engine_id,
                response_format=response_format,
                seed=seed,
                speed=speed,
            )
            qc = validate_audio(audio, response_format)
            temporary = destination.with_name(destination.name + f".{secrets.token_hex(5)}.part")
            try:
                with temporary.open("wb") as handle:
                    handle.write(audio)
                    handle.flush()
                    os.fsync(handle.fileno())
                os.replace(temporary, destination)
            finally:
                try:
                    temporary.unlink(missing_ok=True)
                except OSError:
                    pass
            return destination, qc, attempt
        except AudioValidationError as exc:
            last_error = exc
        except VoiceStudioAPIError as exc:
            last_error = exc
            if exc.status < 500 or exc.status in {501, 505}:
                break
        except VoiceStudioError as exc:
            last_error = exc
        except OSError as exc:
            last_error = exc
        if attempt < attempts:
            time.sleep(0.5)

    raise VoiceStudioError(
        f"Generation did not produce validated {response_format.upper()} audio after {attempts} attempt(s); "
        f"no output file was published. Last error: {last_error}"
    ) from last_error
