# SFX library — sfx-kit

User-supplied (2026-12-25), fixed in GitHub so videos use element-matched sound effects.

- **Source:** `sfx-kit-main.zip` via Drive (id `13xCykt0BdQOe128eYk4t4K7Q33JzoxS9`,
  55,451,776 bytes, md5 `c979948f232865f9f2822895a27cc353`); also upstream dataset
  `huggingface.co/datasets/wyzowl/sfx-kit`.
- **License:** CC0 1.0 — free for any use including commercial, no credit required
  (see `sfx-kit/LICENSE`).
- **Contents:** 327 files in `sfx-kit/` — **320 WAV sounds** (~64 MB) in 28 categories
  under `sounds/`: interface (36), notifications (28), digital (20), writing-and-drawing
  (16), booms-and-bass (15), keyboard (15), logo-stings (14), data (12), foley (12),
  impacts (12), mechanical (12), risers-and-fallers (12), everyday-props (10), pops (9),
  shimmers (9), swishes-and-zips (9), whooshes (9), cinematic-hits (8), shape-changes (8),
  tones (8), money (7), appear-and-vanish (6), reverse-whooshes (6), swipes (6), time (6),
  bounce-spin-zoom (5), celebration (5), phone (5). Plus `sounds.json` metadata for every
  sound (description, use_for / avoid_for, tags, duration, sync point, level), `catalogue.md`,
  `GUIDE.md`, `analysis.json`.

## How videos use it (topic/element-fit SFX)

Pick the sound **per element/beat**, using `sounds.json` (search by `use_for`/`tags`, place
at the entry's `sync.at` point, mix near its listed level under the VO):

- scene change / whip transition → `whooshes`, `swishes-and-zips`, `reverse-whooshes`
- title/number pop-in → `pops`, `appear-and-vanish`, `bounce-spin-zoom`
- data reveal / chart build → `data`, `risers-and-fallers`
- money/earnings beat → `money`
- warning / impact moment → `cinematic-hits`, `impacts`, `booms-and-bass`
- success/approval → `celebration`, `notifications`, `tones`
- typing/UI demo → `keyboard`, `phone`, `interface`

In the edit kit these go in `edit.json` → `audio.sfx` as
`{"file": "assets/sfx/sfx-kit/sounds/<category>/<file>.wav", "t": <sync time>, "db": <level>}`
(paths relative to `edit.json`; copy or reference the library path per project convention).
VO stays dominant (SFX under speech, master **-14 LUFS**, zero-mismatch QA applies to sound
elements too: right sound on the right element, no generic filler repeats).
