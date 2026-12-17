# Personal two-sample voice cloning with VoiceStudio

This repository can create a local VoiceStudio clone profile from **exactly two** user-supplied WAVs and use that saved profile for English or Telugu narration. VoiceStudio itself is a separate application/API; this repository does not bundle its model weights or clone a third-party voice. Review VoiceStudio's AGPL-3.0 terms and the selected model's license in its catalogue before installing or using them.

## Privacy and requirements

- Install and start [VoiceStudio](https://github.com/debpalash/VoiceStudio) on the same computer. The default API endpoint is `http://127.0.0.1:3900`.
- This integration uses Python 3.11+ standard-library modules only; there is no extra pip package to install. VoiceStudio and a clone-capable TTS engine/model must already be installed.
- The CLI checks `/health`, `/engines/tts`, and `/models`. It **does not download a model**. If a model is missing, review its size and license in VoiceStudio and install it there yourself before retrying.
- Voice samples, the local profile pointer, and generated voiceovers are ignored by Git. Keep private recordings out of commits.
- Local loopback use needs no API key by default. Remote use is blocked unless you explicitly add `--allow-remote`; remote connections require HTTPS and `VOICESTUDIO_API_KEY` or `VOICESTUDIO_PIN`.

## Provide exactly two samples

Place the two recordings at the repository root, or pass two paths explicitly:

```text
voice_sample_1.wav
voice_sample_2.wav
```

Requirements: distinct, uncompressed PCM16 WAVs, mono or stereo, 8–96 kHz, at least two seconds of usable speech each. If their sample rates differ, export both at the same rate rather than using low-quality implicit resampling. Clean, dry recordings with natural speech and no background music work best. Exact transcripts are optional; you may supply both to improve reference alignment. If either long recording is excerpted, pre-trim it to the intended passage before supplying transcripts; the CLI refuses full-file transcripts when it detects excerpting. Without supplied transcripts, VoiceStudio attempts local reference transcription.

Run the readiness check first:

```bash
python3 -m voice_clone doctor --engine omnivoice
```

Create the profile and run built-in English and Telugu smoke tests:

```bash
python3 -m voice_clone setup \
  --name "TechVeta Voice" \
  --sample-1 voice_sample_1.wav \
  --sample-2 voice_sample_2.wav
```

Optional transcripts must be supplied for **both** recordings:

```bash
python3 -m voice_clone setup \
  --name "TechVeta Voice" \
  --transcript-1 "Exact words spoken in sample one." \
  --transcript-2 "Exact words spoken in sample two."
```

The VoiceStudio `POST /profiles` API accepts one reference recording. The integration therefore makes one temporary composite WAV from a speech-active excerpt of each supplied file, with a short boundary, and uploads that single file as the profile reference. The total is capped at 15 seconds (or a lower engine limit) so one sample is not silently ignored by engines that select only a reference window. Both sample hashes are saved in `.voice_clone/profile.json`; source paths and audio bytes are not saved there. The combined WAV is deleted when setup ends. VoiceStudio stores the resulting profile and reference audio in its own local data directory.

Preparation is conservative: it downmixes stereo to mono, trims only long near-silence at the edges (keeping a safety pad), caps linear peak gain at +6 dB, interpolates only isolated one-sample click spikes, and uses a tiny fade at the two sample boundaries. Internal pauses and breathing are retained. Severe clipping or incompatible WAVs are rejected instead of being "fixed" with distortion. VoiceStudio receives its supported `preprocess_prompt=true` and `denoise=true` speech options where the selected engine supports them; this does not guarantee that every recording artifact is removed.

A rough median-pitch comparison is an **acoustic sanity check, not speaker identification**. No local biometric model is bundled, so high-fidelity identity cannot be proven from the files or metadata. Listen to the English and Telugu previews and compare them to both references before using the voice publicly.

## Generate audio

The setup smoke tests are saved as `voice_clone_output/voice_clone_test_en.wav` and `voice_clone_output/voice_clone_test_te.wav`. They are valid local previews; optional round-trip ASR is advisory and may be unavailable or imperfect, especially for Telugu.

`--text-file` accepts a UTF-8 script up to 16,000 characters. VoiceStudio's native `/generate` route sentence-chunks long scripts and crossfades the audio, so full video scripts do not hit the OpenAI-compatible `/v1/audio/speech` 4096-character limit.

Use the saved profile for a new approved script:

```bash
python3 -m voice_clone speak \
  --text-file production_packs/episode-01/script.txt \
  --language en \
  --format wav \
  --output production_packs/episode-01/voiceover.wav
```

Telugu and MP3:

```bash
python3 -m voice_clone speak \
  --text "మీ ఆమోదించిన తెలుగు స్క్రిప్ట్ ఇక్కడ ఇవ్వండి." \
  --language te \
  --format mp3 \
  --output voice_clone_output/episode-01.mp3
```

Every speech request sends the saved clone profile ID explicitly; the CLI refuses to fall back to a preset/default voice. VoiceStudio generation is retried once for transient or invalid responses. WAV integrity, duration, silence, and clipping are checked before an atomic save; malformed or corrupted output is never published to the destination path. MP3 framing is checked, but sample-level MP3 analysis requires decoding, so listen to that preview. Optional ASR round-trip reports the heard words and WER as a warning, not proof of correct pronunciation.

## Commands and settings

```bash
python3 -m voice_clone --help
python3 -m voice_clone doctor --engine omnivoice
python3 -m voice_clone setup --help
python3 -m voice_clone speak --help
```

Optional configuration:

- `VOICESTUDIO_BASE_URL` — default `http://127.0.0.1:3900`.
- `VOICESTUDIO_API_KEY` — Bearer key if the backend has one configured.
- `VOICESTUDIO_PIN` — network-share PIN, if needed.
- `--base-url` — one-off URL override.
- `--allow-remote` — explicit opt-in for remote private-audio transfer; remote URL must be HTTPS and authenticated.

The local profile pointer is `.voice_clone/profile.json`. VoiceStudio remains the source of truth for the saved profile and its audio. Deleting the local pointer does not delete the profile in VoiceStudio; delete the profile there if you want to remove it.
