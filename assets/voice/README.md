# Reference voice — the user's own voice (clone source)

**Rule (locked 2026-12-25):** every video's narration (VO) must be the user's **own cloned
voice**, cloned from the reference file in this folder. No generic/stock TTS voice may ship
as the final VO without telling the user first.

- **Expected file:** `reference-voice.wav` (or `.mp3`) in this folder — the user's clean
  voice sample used as the cloning reference in `voice-studio/` (VoiceStudio).
- **User-designated source (2026-12-25):** the user's TechVeta Short
  `https://youtube.com/shorts/rUOBt0tkWj8` ("Jio Hotstar Subscription every month just 1₹
  Rupees #shorts", 15 s, Telugu). Transcript heard in it: *"So guys, literally nijam
  chepthunna. So Jio Hotstar prati nela oka rupayiki..."* — fast, casual creator energy.
- **Status:** audio file **not yet received**. The sandbox cannot download YouTube audio
  (network restricted), so the user must supply the actual audio file (upload to the
  workspace / Drive, same way as the reference image and reference video).

## What to supply (best clone quality)

1. **Best:** a fresh clean recording — 30-60 seconds, only your voice, no music/SFX/noise,
   phone/room-quiet, normal speaking energy (like the Short). WAV 44.1 kHz mono if possible;
   MP3 is fine too.
2. **Acceptable:** the Short's voice track trimmed music-free (15 s works, clone will be
   weaker than from 30-60 s clean audio; re-supply a longer sample later improves it).

## Voice style to preserve (from the reference Short)

- Telugu-first, Roman/Telugu-script friendly, English tech words mixed in ("subscription",
  "process", "follow").
- Casual creator openings ("So guys, literally nijam chepthunna..."), short punchy lines,
  direct CTA energy ("Follow chesthene DM vasthadhi. Marchipovaddu.").
- Keep the same pace/energy in generated VO; one consistent clone for every video.

## Guardrails

- Clone **only** the user's own supplied voice sample, for the user's own channel videos.
  Never clone a third-party/person-from-a-video voice.
- If the clone fails or sounds wrong, tell the user and show a sample before rendering the
  full video — do not silently fall back to a stock voice.
