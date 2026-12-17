# Youtube-techveta-Auto

Installed copy of the [youtube-agent-skill](https://github.com/Jakeschincariol/youtube-agent-skill) pack — its eleven original Claude skills and six dependency-free Python tools, plus `/yt-voiceover` and a new `/yt-produce` end-to-end workflow. The original pack is MIT, by [Jake Schincariol](https://opusjake.ai); the added VoiceStudio integration uses its supported local API and does not bundle its code or models.

The original skills work without signup or an API key. The topic-to-video workflow defaults to Telugu-first TechVeta content; its optional voiceover requires local VoiceStudio, the user's two-sample clone profile, and an installed clone-capable model.

Thirteen Claude skills for a YouTube channel, including one topic → production pack: script, edit blueprint, voiceover, and SEO together.

One of them writes your script off 21 hook formulas and scores the hook before you waste a take on
it. One lints the title and the thumbnail as a single pairing, because writing them separately is
why half of your click surface says the same thing twice. One reads your audience-retention export
and tells you the exact second people left and what you were saying when they did. One turns a
transcript into an edit decision list. One finds the Shorts already hiding inside a long video. One
goes and finds what is working in your niche and ranks it by how far each video beat its own
channel, not by how big the channel is.

**Nothing gets published until you do it.** These skills write. You upload.

## Install

Install this repo in Claude Code to get the original skill pack plus the TechVeta production and voiceover flows:

```bash
git clone https://github.com/nissi-cinevaulttelugu/Youtube-techveta-Auto.git
cp -r Youtube-techveta-Auto/skills/yt-* ~/.claude/skills/
```

Or install as a plugin:

```
/plugin marketplace add nissi-cinevaulttelugu/Youtube-techveta-Auto
/plugin install youtube-agent
```

The upstream pack by Jake Schincariol is at [Jakeschincariol/youtube-agent-skill](https://github.com/Jakeschincariol/youtube-agent-skill); this repository keeps its original attribution and adds the topic-to-video workflow.

Project-local instead of global: copy the same folders into your repo's `.claude/skills/`. No Claude
Code at all? Paste any single `SKILL.md` at the top of a chat and it runs as a mode. You lose the six
Python tools, which is most of the point of `/yt-script`, `/yt-retention` and `/yt-edit`, but the
rest works.

Then spend ten minutes on [`templates/voice.md`](templates/voice.md). Copy it to
`~/.claude/youtube/voice.md` and fill it in, or send Claude three of your own videos and say "write
my voice.md from these". Every skill reads that file. It matters more here than anywhere else,
because you have to say the words out loud.

## The thirteen

| command | what it does |
| --- | --- |
| `/yt-script` | One idea into a script. Five hooks off [21 formulas](skills/yt-script/hooks.json), scored, then the spoken script with the retention beats marked. |
| `/yt-package` | Title and thumbnail as one pairing, linted for truncation, duplication and vagueness. |
| `/yt-edit` | A transcript into an edit decision list: dead air, filler cues, retakes, with timecodes. |
| `/yt-comment` | The comment section triaged into four piles, then replies in your voice. Says which one to pin. |
| `/yt-plan` | A week that fits the hours you actually have. One anchor, one cheap one, three Shorts. |
| `/yt-viral` | What is working in your niche, ranked by multiple over each channel's own median. |
| `/yt-retention` | Your retention export read properly: hook leak, the cliffs, the slide, and what to change. |
| `/yt-shorts` | The Shorts already inside a long video, with a new first line written for each. |
| `/yt-seo` | The description, the tags that are worth having, and the three queries this should win. |
| `/yt-chapters` | Chapters from a transcript, validated against YouTube's own rules so they render. |
| `/yt-audit` | The whole channel, ending in ONE fix rather than twenty. |
| `/yt-voiceover` | An approved script into a WAV/MP3 voiceover using your saved two-sample VoiceStudio clone. |
| `/yt-produce` | One topic into a full production pack: script, edit blueprint, clone voiceover, and SEO. |

## One topic → full production pack

Give `/yt-produce` just a topic. It defaults to Telugu-first TechVeta tech content and creates a saved pack with a researched script, hook options, time-coded edit blueprint, title and thumbnail brief, SEO description, chapters, search queries, tags, and a voiceover using the saved personal clone when VoiceStudio is ready. It never publishes. If footage is not provided, the edit deliverable is a blueprint—not a fake rendered video or exact footage EDL. Missing voice prerequisites are reported while the rest of the pack is still completed.

Generated packs are private/local and ignored by Git. Customize defaults by copying [`config/youtube-channel.example.json`](config/youtube-channel.example.json) to `.youtube/channel.json`. Details: [`docs/topic-to-video.md`](docs/topic-to-video.md).

## Personal voice clone (optional, local)

This repository integrates with [VoiceStudio](https://github.com/debpalash/VoiceStudio) to create a saved clone from exactly two of your own WAV samples, then generate English or Telugu narration as WAV or MP3. The API accepts one profile reference file, so the integration combines a speech-active excerpt from each of the two input samples, checks audio integrity, and smoke-tests both languages. It never selects a default voice or publishes audio.

No samples or model weights are bundled. VoiceStudio must be installed and running locally; model download is never automatic. Keep your recordings outside Git. See [`docs/voice-clone.md`](docs/voice-clone.md) for setup, privacy, audio preparation, QC limits, and commands.

```bash
python3 -m voice_clone doctor --engine omnivoice
python3 -m voice_clone setup --name "TechVeta Voice" \
  --sample-1 voice_sample_1.wav --sample-2 voice_sample_2.wav
python3 -m voice_clone speak --text-file /path/to/script.txt \
  --language te --format wav --output voice_clone_output/episode-01.wav
```

## The six original tools

The six original utilities run on a clean Python 3 with no dependencies. The VoiceStudio integration also uses only Python's standard library; the TTS model and VoiceStudio app are separate requirements.

```bash
python3 skills/yt-script/hookscore.py --hook "one line"        # 5-property hook panel
python3 skills/yt-package/title.py --title "..." --thumb "..." # title + thumbnail linter
python3 skills/yt-edit/deadair.py transcript.srt               # edit decision list
python3 skills/yt-chapters/chapters.py transcript.srt          # validated chapters
python3 skills/yt-retention/retention.py retention.csv         # where they left, and why
python3 skills/yt-viral/swipe.py collected.json --min 2.0      # outliers by own-channel multiple
```

## The fine print

The part most packs leave out.

**It does not publish.** The skills create drafts, production plans, and optionally local voiceover files. `/yt-produce` saves an editable pack in `production_packs/`; it does not upload or schedule a video. Review the output, record/capture the planned visuals, then publish it yourself. Anything that claims to run your channel unattended should be read with that distinction in mind.

**`hookscore.py` is a heuristic, not a predictor.** The panel was built and calibrated against 74
real short-form hooks (the first 15 seconds of auto-captions, top-8 and bottom-8 by views across
five channels). It separates deliberately bad hooks from real ones well. It separates a given
creator's hits from their own misses barely at all. A low score is a reason to look again; a high
score is not a promise.

**The formula classifier is about the words, not the result.** When `/yt-viral` says a title used
The Statistic, that is a judgement about the title you can see, not a claim about why the video got
its views.

**`/yt-viral` reads, it does not scrape.** Public listings only. It never logs in as you and never
touches your credentials.

**Tags barely matter** and this pack says so instead of selling you a tag generator.

**Nothing invents a number.** If a skill wants a figure it does not have, it asks you for it or
writes the line without it.

## Licence

MIT. Use it, change it, ship it.
