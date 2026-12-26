# Assets library

Everything here is "fixed" in GitHub so future videos reuse it. Add new user-supplied
files here (or the subfolder that fits) and update this index in the same commit.

**Topic-fit rule:** for each video topic, elements/graphics/explaining visuals are selected
from this library to match the topic and each beat's meaning, then rendered/generated with
that topic's own data/text (see `../SKILL.md` § Voice-clone lock area / TOPIC-FIT RULE).
No generic filler visuals.

| Path | What it is | Used for |
|---|---|---|
| `reference-image.png` | User's exact reference image | Creator face/likeness in every video (exact, visible **inside the scene as a character** — never split/overlay; on-screen name exactly **VIJAY** — see `../SKILL.md`) |
| `character-image.png` | User-supplied character sheet (1213x1297) — front/side/back views, full-body, 5 expressions (Normal/Happy/Surprised/Serious/Thinking), 5 poses (Explaining/Pointing/OK Sign/Thumbs Up/Stop-Hold); character: Presenter, 20s-30s, 5'8", medium build, fair-medium skin, black short hair, trimmed beard, navy blazer + black tee + dark jeans + white sneakers | Additional character image: likeness/expression/gesture source for stills, character swap (`openjutsu/`) and lip-sync (`lip-sync/`) inputs. `reference-image.png` stays the primary exact likeness |
| `voice/` | User's approved reference voice (`reference-voice.wav` + transcript) | Voice clone for EVERY video's VO — see `voice/README.md` |
| `motion-graphics/` | YouTube-AI-Motion-Graphics boards + EffectCraft studio | Animated boards, titles/intros/transitions rendered to clips for edits — see `motion-graphics/README.md` |
| `sfx/sfx-kit/` | SFX Kit — 320 CC0 WAV sound effects + metadata | Element-matched sound effects per beat (transitions, pops, hits, money, warnings...) — see `sfx/README.md` |
| `lip-sync/` | 302.AI AI Talking Photo — lip sync web app (photo + audio -> speaking video) | Talking-head clips: creator still + cloned VO line -> lip-synced shot for `scripts/build_edit.py` — see `lip-sync/README.md` |
| `openjutsu/` | OpenJutsu — character/object swap for video (ComfyUI, MiniMax H3) + Android-mobile web access | Replace a video's main person with the VIJAY character (reference-image likeness), then lip-sync + cloned VO — see `openjutsu/README.md` |
