# Clone test line (step 0 — before full VO)

Zero-mismatch rule: ONE clone test line is approved before the full VO batch.
Clone profile creation (once, from the approved sample) is in `assets/voice/README.md`:

```bash
voicestudio voices clone --name TechVeta --language Telugu \
  --audio assets/voice/reference-voice.wav \
  --ref-text "$(cat assets/voice/reference-voice.txt)"
```

Then generate ONLY this first line (script.txt line 1):

```bash
voicestudio speak --voice TechVeta --language Telugu \
  --text "So guys, nenu Vijay. YouTube monetization process ela pani chesthundho, proper ga Telugu lo chepthanu." \
  -o test-line.wav
```

Send `test-line.wav` back (Drive/workspace). Approval checks: timbre = user's voice,
words exact ("Vijay" name clear), pronunciation clean, energy like the reference Short.
Approved → generate full `vo/script.txt` with the same profile/settings → send WAV(s) →
video is finished from those timings. Any mismatch → re-generate the line only.
