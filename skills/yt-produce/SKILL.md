---
name: yt-produce
description: >-
  Turn one YouTube topic into a complete, saved production pack: researched
  script, hook options, time-coded edit blueprint, title/thumbnail, SEO
  description and tags, chapters, and a voiceover from the user's saved
  two-sample VoiceStudio clone. Use as the default when the user only gives a
  topic or asks to prepare everything for a video. Never publish automatically.
---

# yt-produce

One topic in; a complete YouTube production pack out. The user should not have to invoke script, editing, voiceover, and SEO skills one by one.

## One-input rule

Treat the user's topic as the brief. Do not ask a questionnaire. Read `.youtube/channel.json` if it exists; otherwise use [`config/youtube-channel.example.json`](../../config/youtube-channel.example.json): TechVeta, Telugu-first, technology/AI/app tutorials, India, beginner-to-intermediate audience, about seven minutes, with English product names kept intact.

Only stop to ask a question when an answer is genuinely necessary for safety, consent, a consequential personal claim, or a factual claim that cannot be responsibly established. Otherwise make a narrow, reasonable assumption, list it in the pack, and keep going. Do not invent the creator's testing results, personal experience, affiliations, pricing, features, or credentials.

## Deliverable

Create a new, non-overwriting folder `production_packs/<topic-slug>/` (if it already exists, add a short date/time suffix) and save:

- `production_pack.md` — the ready-to-review overview and status
- `script.txt` — **spoken words only**, ready for narration
- `edit_plan.md` — estimated scene-by-scene edit/visual blueprint
- `seo.md` — selected title, thumbnail brief, description, queries, tags, chapters
- `sources.md` — sources, dates checked, and claims they support
- `voiceover.wav` (or `.mp3` only when requested) when VoiceStudio generation succeeds
- otherwise `voiceover_status.md` with the exact blocker and next action

Generated packs are ignored by Git. Do not publish, upload, schedule, or send anything to YouTube or another service.

## Production sequence

### 1. Resolve the angle and research

Turn the topic into a specific promise suitable for one video. Default to a useful explainer/tutorial with a clear viewer payoff. State the audience, language, assumed duration, and promise in the overview.

For claims about current AI models, software, prices, regulations, availability, or breaking news, use the available web/search tools. Prefer official product documentation and original sources; record source URLs and the date checked in `sources.md`. Tie each non-obvious current claim in `production_pack.md` to its source entry. If live research is unavailable, use an evergreen framing, flag the topic as requiring a current fact-check, and do not invent specifics.

List what is known, what is an assumption, and what still needs an on-camera demonstration. Never imply you personally tested a product unless the user supplied that evidence.

### 2. Write the script

Use the method in [`/yt-script`](../yt-script/SKILL.md): develop five hook candidates against the 21 formulas, score them with `python3 skills/yt-script/hookscore.py`, show the top two panels in the overview, and select one for the ready draft. Do not pad the video just to hit a duration.

Write for spoken Telugu by default, not literal translated prose. Keep product names, UI labels, code, and standard technical terms in natural English where that is how Telugu tech creators actually say them. Use the creator voice file `~/.claude/youtube/voice.md` if present; otherwise use a natural, clear TechVeta-style spoken delivery without fabricating biographical details.

Structure: immediate hook; quick promise; one idea per beat; concrete examples or demo instructions; explicit payoff; one short close. Add production directions only to `edit_plan.md`, **not** to `script.txt`, so voice generation never reads bracketed camera or music notes. Give each beat a stable scene ID (`S01`, `S02`, …) and preserve identical spoken lines between the two files. Estimate runtime from spoken words and the channel profile's pace; label it an estimate.

Never fabricate numbers. If the topic needs data that is unavailable, ask for it only if essential; otherwise write around it and flag the gap.

### 3. Build the editing blueprint

This is a topic-only pre-production flow: there is no recorded footage or transcript yet. Write an **estimated edit blueprint**, not a fake exact edit-decision list. For every scene include approximate in/out time, matching narration/scene ID, screen recording or B-roll, text overlays, suggested cuts/zoom/captions, and a note on what asset must be recorded or sourced. Keep on-screen text short and readable. Flag any visuals that need permission or a license.

Use the actual [`/yt-edit`](../yt-edit/SKILL.md) Python tool only if a real timestamped transcript/recording is provided later. Do not claim that the MP4 is cut or rendered when no source footage was supplied. Chapters derived now are estimated; tell the user to realign them after recording.

### 4. Package and SEO

Follow [`/yt-package`](../yt-package/SKILL.md): create ten honest title candidates, run `python3 skills/yt-package/title.py` on them, and show the best three with the lint notes. Choose the strongest ready-to-use title, pair it with a non-duplicative thumbnail concept (three words max on the image), and include a clear framing/expression/contrast brief. Do not imply unperformed tests or guaranteed results.

Follow [`/yt-seo`](../yt-seo/SKILL.md):

- Write a YouTube description whose first two lines state the viewer payoff using real search language.
- Add a useful resource/source section and estimated chapters from the script.
- Provide at most 15 relevant tags; say plainly that tags are secondary and use them for genuine disambiguation only.
- Give three plausible search queries and verify title + first two description lines align with them.
- Include a sensible file/playlist suggestion only when helpful; do not invent links, affiliate disclosures, or a publishing date.

`seo.md` must identify the selected title and thumbnail brief separately from the alternatives.

### 5. Generate the cloned voiceover when available

Use only the saved clone profile in the configured `.voice_clone/profile.json`. Before sending text, run `python3 -m voice_clone doctor --engine <saved-engine>` and verify VoiceStudio reports a healthy backend, available clone-capable engine, and installed model. Never use a preset/default voice, another person's sample, voice conversion, or a remote service as fallback.

If the profile pointer is missing but both `voice_sample_1.wav` and `voice_sample_2.wav` exist, create the profile once (only after the readiness/model check passes):

```bash
python3 -m voice_clone setup --name "TechVeta Voice" \
  --sample-1 voice_sample_1.wav --sample-2 voice_sample_2.wav
```

Reuse the saved profile on future topics. If the two samples are absent or the backend/model is not ready, mark the voiceover blocked and continue the non-audio pack; never substitute another voice or download a model without approval.

Generate the exact `script.txt` with the profile ID and language from the channel settings:

```bash
python3 -m voice_clone speak \
  --text-file production_packs/<topic-slug>/script.txt \
  --language te \
  --format wav \
  --output production_packs/<topic-slug>/voiceover.wav
```

VoiceStudio's native `/generate` route sentence-chunks long scripts and crossfades segments; do not shorten or paraphrase the final script to fit an OpenAI request limit. Listen/compare its output to the two supplied references before treating fidelity as approved. Report the CLI's integrity and optional ASR results honestly. ASR WER is advisory, especially for Telugu; it is not proof of correct pronunciation or identity.

If profile, samples, VoiceStudio, or the model is unavailable, **still finish the script, edit blueprint, and SEO pack**. Mark the voiceover as `BLOCKED` in `voiceover_status.md` with the precise missing requirement. Do not create fake/silent audio, install models, or ask the user to upload samples again if they already exist at the configured paths.

### 6. Final quality gate and response

Before delivery, check:

- `script.txt` contains only narration; no fake facts or production directions.
- Scene IDs and narration match the edit blueprint; time estimates are labelled.
- SEO description/title/chapter promise matches the actual script and facts.
- Current claims have traceable sources, or are flagged for verification.
- If audio exists, it was generated using the saved clone profile and passed file-integrity checks; if not, status clearly names the blocker.
- No file was published, uploaded, or overwritten.

Return the folder path, chosen title, estimated runtime, voiceover status, and the exact missing action (if any). The full pack must remain useful even when audio is blocked. Never say the video is fully edited/rendered unless supplied footage was actually edited and rendered.
