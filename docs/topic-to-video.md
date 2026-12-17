# One topic → YouTube production pack

Use the new `/yt-produce` skill when you want to give a topic and receive the complete video-preparation bundle in one pass. It coordinates the existing script, title/thumbnail, editing-plan, SEO, chapters, and VoiceStudio voiceover workflows.

## What you provide

By default, just provide a topic, for example:

```text
/yt-produce 2026లో ఫోన్‌లో ఉపయోగపడే AI tools
```

The default channel profile is Telugu-first TechVeta, practical technology/AI/app content for learners in India, around seven minutes. Update `config/youtube-channel.example.json`, then copy it to `.youtube/channel.json` to customize your language, tone, audience, and duration. `.youtube/channel.json` is intentionally ignored by Git.

## What gets created

A fresh folder under `production_packs/<topic-slug>/` contains:

- `production_pack.md` — assumptions, hook choices, runtime, and completion status
- `script.txt` — spoken narration only, without visual notes
- `edit_plan.md` — scene IDs, estimated timings, visuals, captions, and assets to record
- `seo.md` — title choices and selected title, thumbnail brief, description, chapters, three queries, and a concise tag list
- `sources.md` — live fact sources and date checked; or an explicit fact-check note when live research was unavailable
- `voiceover.wav` or `.mp3` when the saved VoiceStudio clone is ready
- `voiceover_status.md` when voice generation is blocked

The output directory is ignored by Git. Existing packs are not overwritten. Nothing is uploaded or published.

## Voice prerequisites and long scripts

Voiceover creation requires both user-owned reference WAVs, a saved two-sample clone profile at `.voice_clone/profile.json`, and a running VoiceStudio backend with an installed, clone-capable model. First-time setup is described in [voice-clone.md](voice-clone.md). The production flow does not download models or substitute another voice; if one of these prerequisites is missing, it still finishes the script, editing blueprint, and SEO material and reports the blocker.

`voice_clone speak --text-file script.txt` sends long scripts through VoiceStudio's native `/generate` API, which chunks at sentence boundaries and crossfades them. That avoids the OpenAI-compatible `/v1/audio/speech` 4096-character limit. WAV is the default; MP3 is available when requested and VoiceStudio can encode it.

## Scope: edit blueprint vs finished video

A topic alone cannot provide recorded footage. `edit_plan.md` is a pre-production blueprint with estimated timings, not an exact EDL and not a rendered video. If you later provide a recording/transcript, use `/yt-edit` for a real cut list; chapters and timing can then be aligned to the recorded runtime. The user reviews the voiceover and the pack before publishing.
