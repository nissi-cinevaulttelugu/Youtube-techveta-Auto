# Character swap library

User-supplied tool, "fixed" in the repo (2026-12-25) for the character-replacement
workflow: take an existing video (e.g. a reference Short), replace its main person
with the user's character (`../reference-image.png` likeness, in-scene as VIJAY),
keeping camera, cuts, motion and soundtrack — then lip-sync + cloned VO on top
(see `../lip-sync/`).

## `openjutsu-main/` — OpenJutsu (character & object swap for video)

- Source: OpenJutsu by D3voz, **MIT License** (see `openjutsu-main/LICENSE`).
  Next.js front end over ComfyUI workflows (built on Comfy's `comfy-reshoot`
  reference app, `@comfyorg/sdk`).
- Drive: `openjutsu-android-mobile.zip`, id `1supXFjFJdI-Bqbb8Nljrwu6kkPm9PEeM`,
  10,441,672 bytes, md5 `a276c744f5a5b87bfa236970f95bf003`.
- Contents: 104 files, ~11 MB (incl. `docs/media/openjutsu_demo.mp4` ~9 MB).
  App code (`app/`, `components/`, `lib/`), ComfyUI workflow JSONs
  (`workflows/*.api.json`: simple/advanced motion transfer, object swap,
  from-picture + relight, face/colour post-processing), `ANDROID_MOBILE_SETUP.md`,
  `CUSTOM_NODES_REPORT.md`, `start_openjutsu.bat` (Windows launcher).
- What it does: drop a video + a character photo, press Generate — the main
  person in the video is replaced by the character (or hair/clothes/object
  swapped, removed, background changed, relit). Advanced mode handles 1-4
  people with per-shot role matching. Full mode list in upstream README.
- Needs (NOT in the zip — install on the GPU machine): NVIDIA GPU (tested
  RTX 4060 Ti 16 GB, 64 GB RAM; H3 int8 models stream from RAM), ComfyUI
  0.41.2+ with **MiniMax H3** (video), **SAM 3.1** (tracking), **Qwen3-VL 8B**
  INT8 describer (or 4B/Gemma E2B) in `ComfyUI/models/text_encoders`, FLUX +
  SolarRenderer LoRAs for "from picture", and the custom nodes in the upstream
  README table (`CUSTOM_NODES_REPORT.md` in the tree). Node.js 22.6+ and
  Python (for `comfy-api-proxy`) for the web app itself.
- Android mobile (this zip): website access from Android Chrome — **not an APK**
  and models do NOT run on the phone. Phone = remote control (upload, configure,
  watch progress, download); generation still needs the GPU server.
  `npm run start:mobile` listens on the network and requires
  `OPENJUTSU_PASSWORD` (≥12 chars, in `.env.local` — never commit it) behind an
  HTTPS reverse proxy. Shipped `.env.example` has empty key/password fields;
  `COMFY_API_KEY` empty (verified 2026-12-25, no secrets in the zip).
- Run (GPU machine): install ComfyUI + models + custom nodes per upstream
  README, `npm ci`, copy `.env.example` → `.env.local` (set COMFY_BASE_URL /
  OPENJUTSU_PASSWORD), `npm run build`, then `npm run start` (loopback) or
  `npm run start:mobile` (phone access). Windows: `start_openjutsu.bat`.

## Pipeline fit (character-replace + lip-sync workflow)

1. User gives a source video link/file (e.g. a Short to redo).
2. Character photo = in-scene VIJAY still from `../reference-image.png` likeness.
3. OpenJutsu swap on the GPU machine -> replaced-character video (motion,
   cuts and soundtrack preserved).
4. Dub with the cloned `TechVeta` VO for that script (not a stock voice),
   then lip-sync the character's mouth to the VO (`../lip-sync/`, 302.AI
   Talking Photo) and finish with `scripts/build_edit.py` (titles, elements,
   SFX, -14 LUFS) like every other video.
