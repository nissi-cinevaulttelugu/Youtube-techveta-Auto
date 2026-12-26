# Lip sync library

User-supplied tool, "fixed" in the repo (2026-12-25) to help make videos speak: the
creator character in a still photo moves its mouth to the cloned VO (lip sync), so
speaking segments can be real talking-head clips instead of a static zoomed still.

## `302_lipsync-main/` — 302.AI "AI Talking Photo" (lip sync web app)

- Source: 302.AI open-source web app (`302-ai-lip-sync`), **AGPL-3.0** (see
  `302_lipsync-main/LICENSE`).
- Drive: `Copy of 302_lipsync-main.zip`, id `17IrirKIBwCsp0egaBwvOzJhR9YOP6HQ4`,
  21,594,645 bytes, md5 `5e9b44ca0b3455da0d988f43d1ecee89`.
- Contents: 215 files, ~22 MB. Next.js/TypeScript app (`package.json`,
  `pnpm-lock.yaml`, `src/`): upload a frontal portrait + audio (or generate
  speech from text), it synthesizes a video of the photo speaking the audio.
  History/share UI included (see upstream `302_lipsync-main/README.md`).
- Needs: Node.js + pnpm (`pnpm install`, `pnpm dev` / `pnpm build`), Docker
  optional (`Dockerfile`), and a **302.AI API key** in `.env`
  (`NEXT_PUBLIC_302_API_KEY` — shipped empty in `.env.example`/`.env.prod`/
  `.env.test`; the lip-sync generation itself runs on 302.AI's API). The
  online zero-code version is 302.AI's "AI Talking Photo" product.
- No model weights, no `node_modules`, no secrets in the zip (verified
  2026-12-25: API key fields empty, no embedded keys).

## Pipeline fit (how videos use it)

1. Render the topic's cloned VO lines first (same `TechVeta` profile).
2. Feed a creator still (from `../reference-image.png` likeness, in-scene
   character — never split/overlay) + that line's audio into lip sync ->
   talking-head MP4 clip per speaking beat.
3. Drop the clip into the project as a shot (`shots` in `edit.json` via
   `scripts/build_edit.py`, which trims with `in`/`dur` — render lip-sync
   clips at the video's ratio, 9:16 or 16:9, and the kit's cover-crop keeps
   them safe). Static zoompan stills remain fine for non-speaking beats.
