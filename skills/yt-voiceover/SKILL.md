---
name: yt-voiceover
description: >-
  Turn an approved YouTube script into a WAV or MP3 voiceover using the user's
  own VoiceStudio clone, built only from the two supplied WAV references. Use
  when the user asks to narrate, preview, or export a video script in English
  or Telugu with their saved clone.
---

# yt-voiceover

Make a local voiceover with the user's saved VoiceStudio clone. This is TTS, not voice conversion, and it never publishes or uploads to YouTube.

## Hard constraints

- Use the saved VoiceStudio **clone profile ID** from `.voice_clone/profile.json`; never fall back to a default/preset voice.
- The clone is created from exactly `voice_sample_1.wav` and `voice_sample_2.wav`. Do not find, download, infer, or add any other person's voice sample.
- Keep the speech on the local VoiceStudio backend by default (`127.0.0.1:3900`). A remote backend needs the user's explicit `--allow-remote` choice, HTTPS, and credentials.
- Do not install/download a model automatically. Run `doctor`; if a model is missing, report the model size/license from VoiceStudio and wait for the user to approve its installation in VoiceStudio.
- Use the user's final/approved script, an explicit language (`en` or `te`), the stored engine, and WAV unless the user asks for MP3. Do not rewrite the script or apply unrequested voice conversion.
- Always offer the resulting audio for listening before it is treated as ready to publish. Do not publish it.

## First-time setup

Check for the two user-provided local files. If either is absent, stop and ask the user to add both files; do not substitute anything. Then run:

```bash
python3 -m voice_clone doctor --engine omnivoice
python3 -m voice_clone setup \
  --name "TechVeta Voice" \
  --sample-1 voice_sample_1.wav \
  --sample-2 voice_sample_2.wav
```

The setup validates two distinct PCM16 WAVs, keeps the original files unchanged, checks clipping/silence/rough pitch compatibility, and creates one VoiceStudio profile from the two inputs. VoiceStudio's supported profile API accepts one reference WAV, so the integration locally combines a balanced speech-active window from each input. It then generates English and Telugu test previews and runs an advisory ASR round-trip if available. The profile pointer is stored at `.voice_clone/profile.json`; previews are saved under `voice_clone_output/`.

If setup fails because the backend/model is unavailable, report the exact error. Do not claim a clone was tested. If ASR is unavailable or the ASR text differs, say that pronunciation needs human review; Telugu ASR can be imperfect.

## Generate a voiceover

Use the approved final script verbatim. Ask the user to choose English or Telugu when it is ambiguous. Then run, for example:

```bash
python3 -m voice_clone speak \
  --text-file production_packs/episode-01/script.txt \
  --language en \
  --format wav \
  --output production_packs/episode-01/voiceover.wav
```

Use `--language te` for Telugu, and `--format mp3` with an `.mp3` output path if requested. The CLI retries one transient/invalid generation, validates the output before atomically saving it, and never exposes a partial/corrupted file as the result. It checks pronunciation via VoiceStudio's ASR endpoint by default when possible; the result is advisory, so the user still needs to listen.

## What to report

Return the saved audio path, format, duration, engine/profile ID, attempt count, integrity-check result, and pronunciation-check status. Mention any unresolved warnings honestly. The integration cannot prove speaker identity or guarantee high fidelity from metadata; the user must compare the preview to both of their samples and approve it by listening.
