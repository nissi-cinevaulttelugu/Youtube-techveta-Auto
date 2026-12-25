---
name: flow-3d-explainer
description: >
  Make a finished 9:16 Hinglish "3D animation explainer" reel - the ProfessorOfHow-style format
  decoded from 3 reference reels on 2026-12-04 (How Hawala Works, Jaipur-Ajmer truck blast,
  Premanand Maharaj ashram) - with the 3D generated in GOOGLE FLOW (not Higgsfield). Miniature
  tabletop-diorama world: dark grid world-map with extruded coloured country tiles, clay-white
  towns with one red hero vehicle, semi-realistic CG figurines; long continuous drone/orbit camera
  moves; intercut with the creator's face-cam; red 3D arrows, red X, neon labels, pins, photo
  cards, roman-Hinglish captions added in post by a tested Python edit kit. Covers script formula,
  Flow character sheets + plates + one-generation-per-shot prompts, face-cam, VO, edit, SFX, QA.
  Use whenever the user says "3D animation explainer", "ProfessorOfHow jaisa", "Professor of How
  style", "3D animation ki madad se samjho", "hawala wala video jaisa", "map wala 3D explainer",
  "news ko 3D me samjhao", "Google Flow se 3D explainer", "flow 3d", or drops a news topic /
  incident / "how X works" idea and wants it as an animated 3D explainer - even for one step
  (script, Flow prompts, edit, captions).
---

# flow-3d-explainer

Reverse-engineered from three reels (see `references/style-decode.md` for the full decode,
contact sheets were built at 1 fps and transcribed). The format in one line: **a talking creator
explains a news story or mechanism, and every sentence is acted out by little CG figures on a
3D map or clay diorama, with red arrows telling you where to look.**

Generator: **Google Flow** (user's choice, 4 Dec 2026). Higgsfield only if they ask.

## Why it works (keep these, everything else is negotiable)
1. **Every sentence = one visible action** on the 3D board. Never a static B-roll.
2. **Long continuous camera moves**, almost no cuts in the 3D (8 cuts in 87 s). One Flow generation per sentence-group fits this exactly.
3. **Monochrome world + one saturated subject** (orange India, red tanker) so the eye finds the point instantly.
4. **Red arrow on the word** that names the subject. The edit, not the AI, says where to look.
5. **Face-cam at the pivots** ("Ab sawaal yeh hai...") gives trust and resets attention.
6. **Concrete everyman story**: named person (Ramesh), exact numbers (₹1 crore, 5:30 subah, 18 ton).

## Project layout
`D:/Claude Edit/04_Projects/<slug>/flow3d/`
```
script.md     # final Hinglish script, sentences numbered
shots.md      # shot table: narration, VO window, world, camera move, prompt, Flow status, file
stills/       # char_<name>.png, plate_<nn>.png, real photos for cards (credited)
clips/        # s01.mp4 ... from Flow (720p originals)
face/         # face-cam takes
vo.wav  vo.words.json
edit.json     # for scripts/build_edit.py
final.mp4
```

## Workflow

### 1. Topic + facts
News/incident: get the facts from real sources (date, place, numbers, quotes) and note the
source of each. No invented numbers. Mechanism topics ("how X works"): verify every step.

### 2. Script (Hinglish, roman, 60-90 s, ~160 wpm)
Follow the 9-beat structure in `style-decode.md` §5: hook (split screen) -> who can't see it
(X list) -> follow-CTA inside the story ("aimortal ko follow karke 3D animation ki madad se samjho")
-> "Dekho, yeh hai..." -> step-by-step mechanism -> face-cam pivot "Ab sawaal yeh hai ki..." ->
reasons with props -> twist/payoff -> one-line close + "Follow for more 3D videos".
Mark each sentence **[3D]**, **[FACE]** or **[CARD]**. Ask the user to approve the script
before spending Flow credits.

### 3. Shot list (`shots.md`)
Group [3D] sentences into shots of 6-15 s (one camera move each, grammar table in
`references/flow-route.md` §4). For each: world type (map / clay town / interior), characters,
start + end framing, the overlay plan (which word gets the arrow, X, label).

### 4. Flow generation (`references/flow-route.md`)
Character sheets -> world plates (labels baked in, spelling checked) -> one video generation
per shot from the plate with the STYLE LOCK + NEGATIVE + AUDIO lines. Single output (x1), 9:16.
Download 720p originals into `clips/`. QA each clip (face/outfit match, no melted text, no
extra limbs, ends where the next shot starts); re-roll only failures. Tell the user the credit
cost before a long batch.

### 5. Face-cam + VO
Ask which face-cam: (a) the user records it (black bg, black tee, mic on boom arm, gestures;
VO is the same take), or (b) the Adi HeyGen avatar (memory `heygen-avatar-backup`, Adi-1 voice,
`milesweb-3d-reel` notes) on a dark background. With (a) the audio from the face-cam takes is
the VO for the whole reel (record the full script in one sitting, then cut). Then
`python -I scripts/words.py vo.wav vo.words.json --roman` for timings.

### 6. Edit (`scripts/build_edit.py`, schema in `references/edit-json.md`)
- Lay shots on the VO: face-cam windows from the face-cam take, 3D shots trimmed to their sentence windows (use `speed` 0.8-1.2 to fit).
- Hook = `layout: split` (top 3D/real clip + red title bar + circle inset, bottom face-cam) for the first 2-3 s.
- Overlays on word times: arrow on the naming word, X per "na ...", neon label on a defined term, red3d number on amounts, pin on place names, card for real proof (with source tag).
- Captions: auto from `vo.words.json` (fix spelling in `_build/captions_auto.json`, then pass that list back).
- Audio: SFX and BGM from the user's library ONLY (memory `sound-sources-only-user-library`): `D:/editor/CAPCUT/sfx/{pop,Woosh,Money & Cash,Hits}`, BGM from `D:/editor/CAPCUT/reel bgm` at -26 dB, ducked. Flow clip audio is muted.
- `--preview` first, then the full render.

### 7. QA (before showing the user)
Contact sheet at 1 fps + check: every sentence has an on-screen action; arrows hit the right
figure; no caption collides with an overlay; no AI-garbled text visible; face/outfit same across
shots; no black frames or frozen tails between shots; VO -15 LUFS, BGM inaudible under speech.
Send the final with SendUserFile.

## Guardrails
- Real people (news figures) appear as generic CG figures; real faces only in credited photo cards.
- No invented facts, quotes or casualty numbers; tragedies are told plainly, not as entertainment.
- Do not copy the reference creator's handle, intro lines or visuals one-to-one; the user's handle and their own wording.
