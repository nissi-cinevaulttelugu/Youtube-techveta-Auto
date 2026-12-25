# Notes — YouTube Monetization Process (16:9)

## Clone VO (exact voice, generated 2026-12-25)
- Engine: OmniVoice (bundled in `voice-studio/omnivoice`), run in GitHub Actions
  (`.github/workflows/clone-monetization-vo.yml`), run id `51749495207` (full mode).
- Clone source: ONLY the approved sample `assets/voice/reference-voice.wav`
  (+ `reference-voice.txt` transcript). One clone prompt, identical settings for
  every part (language=te, num_step=16, guidance=2.0, speed=1.0, seeds 1001+part).
- Target text: `vo/script-te.txt` (approved `vo/script.txt` transliterated to
  Telugu script for correct pronunciation; same words/order/grouping).
- Files: `vo/test-line.wav` (line 1 audition, 5.48s) + `vo/part1..7.wav`
  (15.08 / 18.36 / 15.72 / 16.60 / 25.72 / 19.96 / 24.64 s, 24 kHz PCM16),
  fetched from data branch `vo/monetization-clone-artifact-51749495207`
  via `.github/workflows/publish-clone-vo.yml`.
- Line 21 wording fixed to the correct 7–12 window (`pannendu`) before generation.

## Edit / QA
- Builder: `make_edit.py` (line timings from VO part durations, 0.35s gaps) +
  `scripts/build_edit.py` (1920x1080, 30 fps, top-left titles, element-matched
  SFX from `assets/sfx/sfx-kit/`). `edit.json`/`timings.json` checked in.
- Final: `final.mp4` — 1920x1080 (16:9), 30 fps, 02:18.6, H.264 + AAC 48 kHz
  stereo, master loudness **-14.0 LUFS / TP -1.4 dBTP** (no clipping), md5
  `d3ac18d497a559c4f49141d9ed5ec671`. Copy in `videos/` (same md5).
- Frame QA: hook desk, matrix/checklist/timeline/numbers boards, warning beat
  spot-checked from the rendered preview — titles readable, boards synced.
- v3.1 noise fix (2026-12-25): audio rebuilt with `fix_audio.py` (rumble-cut
  highpass + head/tail hiss silenced at identical timings, static-gain VO,
  measured loudnorm -14.0 LUFS / TP -1.3). New final md5
  `94bcd96d1f0cb356f2e61dfecf7ed65c`; Drive video replaced (id
  `11xqDTaEyYJzkQj_uwy_27bUARbVA93Zu`). Video stream unchanged.
