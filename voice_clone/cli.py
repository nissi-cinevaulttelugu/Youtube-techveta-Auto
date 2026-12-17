"""CLI for preparing a two-sample personal voice profile with VoiceStudio."""
from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
import sys
import tempfile

from .audio import AudioPreparationError, prepare_two_samples
from .client import (
    VoiceStudioAPIError,
    VoiceStudioClient,
    VoiceStudioError,
    checked_generate,
    load_profile_manifest,
    save_profile_manifest,
)
from .qc import AudioValidationError, word_error_rate


ROOT = Path(__file__).resolve().parents[1]
DEFAULT_PROFILE_FILE = ROOT / ".voice_clone" / "profile.json"
DEFAULT_OUTPUT_DIR = ROOT / "voice_clone_output"
TEST_LINES = {
    "en": "This is a short preview of my voice.",
    "te": "ఇది నా స్వరంలో చిన్న పరీక్ష.",
}


def _client(args) -> VoiceStudioClient:
    return VoiceStudioClient(
        getattr(args, "base_url", None),
        allow_remote=bool(getattr(args, "allow_remote", False)),
    )


def _fmt_license(value) -> str:
    if isinstance(value, dict):
        for key in ("name", "spdx", "id", "license"):
            if value.get(key):
                return str(value[key])
        return "details in VoiceStudio model catalogue"
    if isinstance(value, str):
        return value
    return "license details unavailable"


def _doctor(args) -> int:
    client = _client(args)
    info = client.inspect(args.engine)
    health = info["health"]
    engine = info["engine"]
    print(f"VoiceStudio health: {health.get('status')} (version {health.get('version', 'unknown')})")
    print(f"Backend device: {health.get('device', 'unknown')}")
    print(f"TTS engine: {info['engine_id']}")
    print(f"Reference cloning: {'yes' if info['supports_cloning'] is True else 'not confirmed'}")
    print(f"Engine available: {'yes' if info['available'] is True else 'no' if info['available'] is False else 'unknown'}")
    if engine.get("routing_status"):
        print(f"Compute routing: {engine['routing_status']} ({engine.get('effective_device', 'device unknown')})")
    if engine.get("reason"):
        print(f"Engine note: {engine['reason']}")
    model = info["model"]
    if not model.get("known"):
        print("Model installation: not reported by the model catalogue")
    else:
        for item in model.get("matching", []):
            size = f" ({item['size_gb']} GiB)" if item.get("size_gb") is not None else ""
            print(
                f"Model {item.get('repo_id') or item.get('label')}: "
                f"{'installed' if item.get('installed') else 'not installed'}{size}; "
                f"license: {_fmt_license(item.get('license_info'))}"
            )
    if info["supports_cloning"] is not True or info["available"] is not True:
        return 2
    if model.get("known") and model.get("installed") is False:
        print("Install only after reviewing the model's size and license in VoiceStudio; this CLI never downloads it automatically.")
        return 2
    print("Ready for a clone setup or speech request.")
    return 0


def _joined_reference_text(args) -> str:
    first = (args.transcript_1 or "").strip()
    second = (args.transcript_2 or "").strip()
    if bool(first) != bool(second):
        raise VoiceStudioError("Provide both --transcript-1 and --transcript-2, or neither, so text stays aligned to both samples.")
    return f"{first}\n{second}" if first and second else ""


def _pronunciation_review(client: VoiceStudioClient, audio_path: Path, expected: str, language: str) -> dict:
    try:
        heard = client.transcribe_file(audio_path, language=language)
    except VoiceStudioError as exc:
        return {"status": "not_checked", "reason": str(exc)}
    wer = word_error_rate(expected, heard)
    if wer is None:
        status = "not_checked"
    elif wer <= 0.25:
        status = "pass"
    else:
        status = "review"
    return {
        "status": status,
        "heard_text": heard,
        "word_error_rate": round(wer, 3) if wer is not None else None,
        "note": "ASR round-trip is advisory and does not replace listening; the ASR can misrecognize Telugu or English.",
    }


def _generate_test(client: VoiceStudioClient, output_dir: Path, profile_id: str, engine_id: str,
                   seed: int, language: str) -> dict:
    output = output_dir / f"voice_clone_test_{language}.wav"
    text = TEST_LINES[language]
    path, qc, attempts = checked_generate(
        client,
        output=output,
        profile_id=profile_id,
        text=text,
        language=language,
        engine_id=engine_id,
        response_format="wav",
        seed=seed,
        speed=1.0,
        retries=1,
    )
    pronunciation = _pronunciation_review(client, path, text, language)
    return {
        "language": language,
        "path": str(path),
        "text": text,
        "attempts": attempts,
        "audio_qc": qc.as_dict(),
        "pronunciation": pronunciation,
    }


def _setup(args) -> int:
    for label, value in (("sample 1", args.sample_1), ("sample 2", args.sample_2)):
        if not Path(value).expanduser().is_file():
            raise AudioPreparationError(f"The required {label} WAV was not found: {value}")
    client = _client(args)
    readiness = client.require_ready(args.engine)
    engine_id = readiness["engine_id"]
    ref_text = _joined_reference_text(args)
    output_dir = Path(args.output_dir).expanduser().resolve()
    output_dir.mkdir(parents=True, exist_ok=True)
    profile_file = Path(args.profile_file).expanduser().resolve()

    with tempfile.TemporaryDirectory(prefix="two-sample-voice-") as temp_dir:
        combined_path = Path(temp_dir) / "two_sample_reference.wav"
        engine_limit = readiness["engine"].get("max_ref_seconds")
        try:
            max_reference_seconds = min(15.0, float(engine_limit)) if engine_limit else 15.0
        except (TypeError, ValueError):
            max_reference_seconds = 15.0
        reference = prepare_two_samples(
            args.sample_1,
            args.sample_2,
            combined_path,
            max_total_seconds=max_reference_seconds,
        )
        if ref_text and any(item.get("cropped_seconds", 0) > 0 for item in reference.samples):
            raise VoiceStudioError(
                "One or both long samples were excerpted, so full-file transcripts would be misaligned. "
                "Pre-trim each WAV to the intended speech passage before supplying transcripts, or omit both transcripts and let VoiceStudio auto-transcribe the combined reference."
            )
        print(f"Validated exactly {reference.sample_count} distinct PCM16 WAV samples.")
        print(f"Combined reference: {reference.duration_seconds:.2f}s, {reference.sample_rate} Hz mono.")
        print(f"Sample similarity sanity check: {json.dumps(reference.similarity_check, ensure_ascii=False)}")
        for warning in reference.warnings:
            print(f"Audio warning: {warning}")
        profile = client.create_profile(
            combined_path,
            name=args.name,
            ref_text=ref_text,
            language="Auto",
            seed=args.seed,
        )
        profile_id = profile["id"]
        saved = client.get_profile(profile_id)
        if saved.get("kind") != "clone" or not saved.get("ref_audio_path"):
            raise VoiceStudioError(
                "VoiceStudio did not persist the uploaded reference as a clone profile; no generation was attempted."
            )

        manifest = {
            "schema_version": 1,
            "profile_id": profile_id,
            "name": args.name.strip(),
            "kind": "clone",
            "engine_id": engine_id,
            "seed": args.seed,
            **reference.manifest(),
            "generation_tests": [],
        }
        saved_path = save_profile_manifest(profile_file, manifest)
        print(f"Saved VoiceStudio clone profile {profile_id} and local profile pointer: {saved_path}")

        failures: list[str] = []
        tests: list[dict] = []
        for language in ("en", "te"):
            try:
                result = _generate_test(client, output_dir, profile_id, engine_id, args.seed, language)
                tests.append(result)
                print(
                    f"{language.upper()} test: valid {result['audio_qc']['format'].upper()} "
                    f"({result['audio_qc']['duration_seconds']:.2f}s), {result['attempts']} attempt(s) -> {result['path']}"
                )
                pronunciation = result["pronunciation"]
                if pronunciation["status"] == "review":
                    print(f"Pronunciation review needed ({language}): ASR WER {pronunciation['word_error_rate']:.1%}; listen to the preview.")
                elif pronunciation["status"] == "not_checked":
                    print(f"Pronunciation was not verified by ASR ({language}): {pronunciation.get('reason', 'no transcript')}.")
                else:
                    print(f"Pronunciation ASR check passed ({language}, WER {pronunciation['word_error_rate']:.1%}); still listen before use.")
                for warning in result["audio_qc"]["warnings"]:
                    print(f"Audio warning ({language}): {warning}")
            except (VoiceStudioError, AudioValidationError, OSError) as exc:
                failures.append(f"{language}: {exc}")
                tests.append({"language": language, "status": "failed", "error": str(exc)})
                print(f"{language.upper()} generation test failed: {exc}", file=sys.stderr)
        manifest["generation_tests"] = tests
        save_profile_manifest(profile_file, manifest)

        if failures:
            print("The voice profile was saved, but one or more generation tests need attention.", file=sys.stderr)
            print("No invalid or corrupted test audio was published.", file=sys.stderr)
            return 3
        print("Both language tests produced validated local preview audio. Listen to both before using the voice in a video.")
    return 0


def _speak(args) -> int:
    client = _client(args)
    if args.text_file:
        try:
            text = Path(args.text_file).expanduser().read_text(encoding="utf-8")
        except (OSError, UnicodeError) as exc:
            raise VoiceStudioError(f"Could not read the UTF-8 script file {args.text_file}: {exc}") from exc
    else:
        text = args.text or ""
    if not text.strip():
        raise VoiceStudioError("Text to speak must not be blank.")
    manifest = load_profile_manifest(args.profile_file)
    profile = client.get_profile(manifest["profile_id"])
    if profile.get("kind") != "clone" or not profile.get("ref_audio_path"):
        raise VoiceStudioError("Saved VoiceStudio clone profile is missing or no longer has its reference audio.")

    engine_id = args.engine or manifest.get("engine_id")
    readiness = client.require_ready(engine_id)
    engine_id = readiness["engine_id"]
    seed = args.seed if args.seed is not None else int(manifest.get("seed", 42))
    extension = ".wav" if args.format == "wav" else ".mp3"
    output = Path(args.output).expanduser() if args.output else DEFAULT_OUTPUT_DIR / f"voiceover{extension}"
    output = output.resolve()
    path, qc, attempts = checked_generate(
        client,
        output=output,
        profile_id=manifest["profile_id"],
        text=text,
        language=args.language,
        engine_id=engine_id,
        response_format=args.format,
        seed=seed,
        speed=args.speed,
        retries=1,
    )
    print(f"Generated validated {qc.format.upper()} voiceover in {attempts} attempt(s): {path}")
    print(f"Duration: {qc.duration_seconds:.2f}s; sample rate: {qc.sample_rate or 'MP3-decoder required'} Hz")
    for warning in qc.warnings:
        print(f"Audio warning: {warning}")
    if args.verify_pronunciation:
        review = _pronunciation_review(client, path, text, args.language)
        if review["status"] == "pass":
            print(f"Pronunciation ASR check passed (WER {review['word_error_rate']:.1%}); listen before publishing.")
        elif review["status"] == "review":
            print(f"Pronunciation needs human review (ASR WER {review['word_error_rate']:.1%}): {review['heard_text']}")
        else:
            print(f"Pronunciation not checked by ASR: {review.get('reason', 'no transcript')}")
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="python3 -m voice_clone",
        description="Create a local VoiceStudio clone from exactly two of your own WAV samples and generate checked speech.",
    )
    parser.add_argument("--base-url", help="VoiceStudio URL (default: VOICESTUDIO_BASE_URL or http://127.0.0.1:3900)")
    parser.add_argument("--allow-remote", action="store_true", help="Explicitly allow a remote HTTPS VoiceStudio endpoint; credentials are required.")
    commands = parser.add_subparsers(dest="command", required=True)

    doctor = commands.add_parser("doctor", help="check backend health, clone support, and model installation")
    doctor.add_argument("--engine", default="omnivoice", help="VoiceStudio TTS engine id (default: omnivoice)")
    doctor.set_defaults(func=_doctor)

    setup = commands.add_parser("setup", help="create one saved clone profile from exactly two WAV samples and test English + Telugu")
    setup.add_argument("--name", required=True, help="Voice profile name")
    setup.add_argument("--sample-1", default="voice_sample_1.wav", help="first provided PCM16 WAV (default: voice_sample_1.wav)")
    setup.add_argument("--sample-2", default="voice_sample_2.wav", help="second provided PCM16 WAV (default: voice_sample_2.wav)")
    setup.add_argument("--transcript-1", help="optional exact transcript for sample 1")
    setup.add_argument("--transcript-2", help="optional exact transcript for sample 2")
    setup.add_argument("--engine", default="omnivoice", help="VoiceStudio TTS engine id (default: omnivoice)")
    setup.add_argument("--seed", type=int, default=42, help="stable generation seed (default: 42)")
    setup.add_argument("--profile-file", default=str(DEFAULT_PROFILE_FILE), help="local profile-id pointer (audio stays in VoiceStudio)")
    setup.add_argument("--output-dir", default=str(DEFAULT_OUTPUT_DIR), help="directory for English/Telugu preview WAVs")
    setup.set_defaults(func=_setup)

    speak = commands.add_parser("speak", help="generate a complete WAV or MP3 voiceover using the saved clone profile only")
    text_source = speak.add_mutually_exclusive_group(required=True)
    text_source.add_argument("--text", help="short text to synthesize")
    text_source.add_argument("--text-file", help="UTF-8 script file (up to 16,000 characters; long scripts are chunked by VoiceStudio)")
    speak.add_argument("--language", choices=("en", "te"), required=True, help="explicit language: en (English) or te (Telugu)")
    speak.add_argument("--format", choices=("wav", "mp3"), default="wav", help="output format (default: wav)")
    speak.add_argument("--output", help="destination path; extension must match --format")
    speak.add_argument("--profile-file", default=str(DEFAULT_PROFILE_FILE), help="local profile-id pointer")
    speak.add_argument("--engine", help="override the saved TTS engine; must support cloning")
    speak.add_argument("--seed", type=int, help="override the profile's stable generation seed")
    speak.add_argument("--speed", type=float, default=1.0, help="speech speed (VoiceStudio range 0.25–4.0)")
    speak.add_argument("--no-verify-pronunciation", action="store_false", dest="verify_pronunciation", help="skip the optional local VoiceStudio ASR round-trip")
    speak.set_defaults(func=_speak, verify_pronunciation=True)
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        return int(args.func(args))
    except (VoiceStudioError, AudioPreparationError, AudioValidationError) as exc:
        print(f"voice-clone: {exc}", file=sys.stderr)
        return 2
    except KeyboardInterrupt:
        print("voice-clone: cancelled; no unvalidated audio was published", file=sys.stderr)
        return 130


if __name__ == "__main__":
    raise SystemExit(main())
