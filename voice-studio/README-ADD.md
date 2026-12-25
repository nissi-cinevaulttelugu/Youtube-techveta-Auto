# VoiceStudio — added to this repo (2026-12-25)

This folder holds a full copy of the **VoiceStudio** tool the user supplied via Google Drive
(`VoiceStudio-main.zip`, 66,957,884 bytes, Drive md5 `8689a82b347aba3960a687423e3218b7`),
extracted into `voice-studio/` so it lives in GitHub with the rest of the toolkit.

- **Upstream project:** VoiceStudio by Palash Debnath (`github.com/debpalash/VoiceStudio`) —
  "AI voice studio. On your device." Voice cloning, voice design, dubbing, dictation,
  transcription and narration in 646 languages, running locally (Electron desktop app +
  Python backend + CLI/API; iOS/Android apps under `mobile/`).
- **License:** AGPL-3.0 (see `LICENSE` / `LICENSE-NOTICE.md` in this folder — kept intact).
  Free/software terms included; model weights keep their own licenses. If you modify it and
  serve the modified version over a network, AGPL requires offering the full corresponding
  source under the same terms.
- **Files:** 5,437 files, ~85 MB. Skipped during extraction (recoverable from the upstream
  repo / any fresh download): `docs/media/**` (~26 MB of README screenshots/GIFs/video,
  documentation only, not needed to run) and `.github/**` (upstream CI config, inert inside
  a subfolder). `.gitmodules` + the empty `voicestudio-gallery` submodule placeholder from
  the zip are also omitted.
- `.env` files: only upstream `mobile/.env.example` (template, no secrets). No
  `node_modules`/`.venv` — dependencies install on setup, and the upstream `.gitignore` in
  this folder already excludes them from git.

## Run it

See the upstream `README.md` here (§ Get started) and `docs/install/`:

- **From source:** `bun run dev` (installs JS deps and, with a supported local backend, the
  Python deps via `bun run setup:api`, then launches the Electron app).
- **Installer script:** `curl -fsSL https://voicestudio.sh/install | sh` (or straight from
  the repo: `scripts/install.sh`). The app asks before downloading any model; it can run
  on CPU with smaller models.
- **CLI/API:** `cli/`, `examples/`, `docs/speech-platform.md`, MCP docs under `docs/`.

## Mobile-ready sync (2026-12-25)

Re-synced from the user's `VoiceStudio-Android-Mobile-Ready.zip` (Drive id
`1QPv3caq3_jvA8rQ8YXSl_ASLZkodVrI7`, 66,980,341 bytes, md5 `4b3541a39703578e409a781802372b90`):
added `ANDROID-MOBILE-QUICKSTART.md` + upstream `.github/**` (68 files) and the updated
upstream `README.md`; `docs/media/**` screenshots remain skipped as before. NOTE: this zip
is the newer **source** tree (incl. native Android app in `mobile/android/`), not a ready
APK — no `.apk` inside. To get an installable phone app, this repo's root workflow
`.github/workflows/android-apk-manual.yml` (adapted upstream workflow, working-directory
`voice-studio/mobile/android`) builds a debug APK via GitHub Actions: repo **Actions →
Build Android APK → Run workflow** (workflow_dispatch runs from the default branch), then
download the `VoiceStudio-Android-debug-APK` artifact and install it on the Android phone.
On the phone: open the app, download the needed models (Models), then use Voices/cloning
with `../assets/voice/reference-voice.wav`, generate speech, and send the WAV back.

## Why it's here

The channel's videos need Telugu voice-over. VoiceStudio is the user's local voice tool
(cloning / TTS / transcription in many languages) for producing VO without leaving the
machine — alongside the existing `scripts/` edit kit and the locked reference-video format
in `SKILL.md`.

**Voice-clone lock (2026-12-25):** every video's VO is the **user's own voice cloned from
`../assets/voice/reference-voice.wav`** (the user's designated reference sample: his TechVeta
Short `youtube.com/shorts/rUOBt0tkWj8` — see `../assets/voice/README.md` for the spec and
supply status). Create ONE clone profile from that file in VoiceStudio and reuse it for
every video, keeping the same energy/pacing; generated WAVs drop into a project as
`vo/part*.wav` as before. Stock voices are emergency fallback only — disclose to the user
first. Clone only the user's own supplied sample, never a third party's voice.
