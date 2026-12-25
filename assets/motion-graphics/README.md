# Motion graphics library

User-supplied tools, "fixed" in the repo (2026-12-25) to help make videos. Both are
extracted source trees (original zips stay in the user's Google Drive; ids/md5 below).

## 1. `youtube-ai-motion-graphics/` — animated explainer boards

- Source: TEIN AI, **MIT License** (see `youtube-ai-motion-graphics/LICENSE`).
  Drive: `YouTube-AI-Motion-Graphics-main.zip`, id `12zJOWZRnAbKSaADpp22GOj04Mh5HVA_X`,
  8,916,471 bytes, md5 `22da97a4adb2528003a835cc206a56b5`.
- Contents: 229 files, ~10.8 MB. `boards/` — animated HTML boards (Venn, Timeline, 2×2
  matrix, slope chart, heatmap, chart focus, ...; GIF previews in `docs/gifs/`),
  `skills/board-sync/` (setup + render-to-video), `prompts/` (07 transcribe → 07b board
  brief → 08 sync workflow), `tools/setup-check.sh`.
- Needs: Python 3.10+, FFmpeg, Chrome. Setup: `bash skills/board-sync/setup.sh`, check:
  `bash tools/setup-check.sh`.
- **Video use:** pick a board per data/diagram beat (compare numbers, timelines, matrices),
  feed it the VO transcript, render/record to an MP4 clip, and drop it into the project as
  a shot (full-screen beat between stage scenes) — same slot as Flow clips in
  `scripts/build_edit.py`.

## 2. `effectcraft/` — EffectCraft motion-graphics studio

- Source: ArtCraft (`getartcraft.com`), **MIT / Apache-2.0 dual** (see
  `effectcraft/LICENSE-MIT` + `LICENSE-APACHE`). Drive: `effectcraft-main.zip`, id
  `1vWz50B5Dh7ax-M0R6JtznPA4jEOLeEkZ`, 19,147,193 bytes, md5 `13d478918ed551d6d6a62e364963e9f7`.
- Contents: 1,856 files, ~47 MB. Pure-Rust compositor: compositions, layers, keyframes,
  308 effects, layer styles, expressions, 3D cameras/lights, render queue (desktop +
  browser). Native macOS/Windows/Linux.
- Run/render: `cargo run --release -p effectcraft` (app; `-- --demo` opens the demo
  project), headless: `cargo run --release -p effectcraft-cli -- render --out intro.mp4`,
  browser build: `cargo xtask web --serve 8765` (see upstream README/docs).
- **Video use:** build channel intro/outro, title cards, transitions, lower-thirds and
  effect shots as compositions, render to MP4, and use them as shots (or, once rendered
  with transparency where needed, as overlays) in the edit kit.

## Pipeline fit

Rendered MP4/WebM clips from either tool go into a project like any other clip:
`shots` entries in `edit.json` via `scripts/build_edit.py` (1080x1920 cover-crop applies —
prefer rendering boards/compositions at 9:16, or crop-safe centre composition for 16:9
boards). Alpha-channel video overlays are not in the kit yet; if a treatment needs one,
flatten/render a PNG sequence or extend the kit then.
