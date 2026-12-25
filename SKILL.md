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
  The creator appears from the user's exact reference image, visible on screen, wherever the
  creator is shown. Use whenever the user says "3D animation explainer", "ProfessorOfHow jaisa",
  "Professor of How style", "3D animation ki madad se samjho", "hawala wala video jaisa",
  "map wala 3D explainer", "news ko 3D me samjhao", "Google Flow se 3D explainer", "flow 3d",
  or drops a news topic / incident / "how X works" idea and wants it as an animated 3D explainer -
  even for one step (script, Flow prompts, edit, captions).
---

# flow-3d-explainer

Reverse-engineered from three reels (see `references/style-decode.md` for the full decode,
contact sheets were built at 1 fps and transcribed). The format in one line: **a talking creator
explains a news story or mechanism, and every sentence is acted out by little CG figures on a
3D map or clay diorama, with red arrows telling you where to look.**

Exact-format source: `references/Flow-3D-Explainer-Process.pdf` — the 9-page process guide from
the Hawala build (100.8 s, 16 Flow shots, 0 re-rolls, ~410 Flow credits). Follow that PDF exactly:
shots **4-13 s**, stills free then Frames-mode video, clean clips in `clips/clean/`, VO **-14 LUFS**,
BGM **-27 dB**, 1080x1920 final.

Generator: **Google Flow** (user's choice, 4 Dec 2026). Higgsfield only if they ask.

## Creator reference image — mandatory, exact, visible

- The creator's likeness comes ONLY from the exact reference image the user supplies (repo copy:
  `assets/reference-image.png`; per project copy it to `stills/char_creator.png` and also keep the
  original as the face/hook reference). Never invent a different face, stock person or generic
  avatar for the creator.
- Use it as an ingredient/reference everywhere the creator appears: creator character sheet,
  every shot still with the creator, face-cam frames, and the split-hook bottom/circle inset.
- It must be **visible on screen**: in every `[FACE]` segment and the hook inset the creator is
  clearly seen. Using the image only as a hidden ingredient while the creator is absent or changed
  is a QA failure — fix/re-roll it.
- Match the supplied image exactly — face, hair, beard/moustache, skin tone and outfit as shown —
  unless the user supplies a new reference image or outfit for that project. A new supplied image
  replaces the old one everywhere.
- If no reference image is available for a project, STOP and ask the user for it first. The user
  gives the exact image when asked; do not generate the creator from text alone.
- This is the one exception to the generic-people guardrail below: the creator himself may appear
  from his own reference image. Other real/news people stay generic CG figures or credited cards.

## Why it works (keep these, everything else is negotiable)
1. **Every sentence = one visible action** on the 3D board. Never a static B-roll.
2. **Long continuous camera moves**, almost no cuts in the 3D (8 cuts in 87 s). One Flow generation per sentence-group fits this exactly.
3. **Monochrome world + one saturated subject** (orange India, red tanker) so the eye finds the point instantly.
4. **Red arrow on the word** that names the subject. The edit, not the AI, says where to look.
5. **Face-cam at the pivots** ("Ab sawaal yeh hai...") gives trust and resets attention — creator
   from the exact reference image, visible on screen.
6. **Concrete everyman story**: named person (Ramesh), exact numbers (₹1 crore, 5:30 subah, 18 ton).

## Project layout
`D:/Claude Edit/04_Projects/<slug>/flow3d/`
```
script.md       # final Hinglish script, sentences numbered
shots.md        # VO lines, seconds, still, characters, style lock, camera move, prompt, status, file
stills/         # char_creator.png (from reference image), char_*.png, plate_map.png, s02..s16.png, real photos (credited)
clips/          # s01..s16.mp4 (720p Flow originals)
clips/clean/    # watermark removed — these are used in the edit
face/           # face-cam takes / creator frames (reference image visible)
vo.wav  vo.segs.json  vo.words.json
make_edit.py -> edit.json   # for scripts/build_edit.py
final.mp4
```

## Workflow

### 1. Topic + facts
News/incident: get the facts from real sources (date, place, numbers, quotes) and note the
source of each. No invented numbers. Mechanism topics ("how X works"): verify every step.

### 2. Script (Hinglish, roman, 60-100 s, ~160 wpm)
Follow the 9-beat structure in `style-decode.md` §5: hook (split screen) -> who can't see it
(X list) -> follow-CTA inside the story ("aimortal ko follow karke 3D animation ki madad se samjho")
-> "Dekho, yeh hai..." -> step-by-step mechanism -> face-cam pivot "Ab sawaal yeh hai ki..." ->
reasons with props -> twist/payoff -> one-line close + "Follow for more 3D videos".
Mark each sentence **[3D]**, **[FACE]** or **[CARD]**. Ask the user to approve the script
before spending Flow credits.

### 3. Shot list (`shots.md`)
Group [3D] sentences into shots of **4-13 s** (one camera move each, grammar table in
`references/flow-route.md` §4). Every shot row gets: VO lines it covers, estimated seconds,
the still it starts from, the one action the video adds, world type (map / clay town /
interior), characters with one fixed description pasted word-for-word into every prompt,
start + end framing, and the overlay plan (which word gets the arrow, X, label).
Keep faces out of the 50-65 % height caption band.

### 4. Flow generation (`references/flow-route.md`) — exact PDF order
1. **Creator + character sheets** (free stills): creator sheet first, derived from the exact
   reference image; one sheet per other recurring character (front + 3/4 + back, full body,
   plain dark grey, style lock). Same character = same one-line description, word for word.
2. **World plate** (free still): map/clay town/interior with focus region coloured; short labels
   may be baked in — check spelling, regenerate if wrong.
3. **One still per shot** (free): sheets + plate (+ creator reference image where the creator
   appears) as ingredients — "Keep the exact map from the first image, add {char} from the
   second image...". Iterate here, not on video.
4. **Video** per shot: Frames mode, still = Start frame, Omni 1.2 Flash (best available),
   9:16, 720p, **x1**, length slider = seconds - 3 (max 15 s). Prompt = STYLE LOCK +
   CHARACTERS (exact) + SHOT (one move, start/end framing) + CAMERA + NEGATIVE + AUDIO.
   No arrows/text in the prompt — those are post.
Download 720p originals, match each first frame to its still, rename to `clips/sNN.mp4`,
remove the ✦ watermark into `clips/clean/` (`ffmpeg -vf "delogo=x=568:y=1129:w=64:h=68"`
for 720x1280 clips) and use the clean clips in the edit. QA each clip (face/outfit match
against the sheets/reference image, no melted text, no extra limbs, no cut inside, ends where
the next shot starts); re-roll only failures. Stills are free (Nano Banana 2.1); video costs
credits (~3/s up to 10 s, 11 s = 36, 13 s = 48, Dec 2026 — re-check the picker) — tell the
user the credit cost before a long batch.

### 5. Face-cam + VO
Creator segments use the **exact reference image, visible on screen** — hook split-screen
(bottom face-cam + circle inset) and every `[FACE]` pivot. Alternatives only if the user picks
them: (a) the user records face-cam (black bg, black tee, mic on boom arm, gestures; the full
script in one sitting, VO taken from that take), or (b) the Adi HeyGen avatar (memory
`heygen-avatar-backup`, Adi-1 voice, `milesweb-3d-reel` notes) on a dark background.
VO (PDF Hawala path): TTS one take of the whole script — ElevenLabs v4 (Adi voice), fallback
Runway `generate_speech` eleven_v4 library voice "Aditya" if credits run out. TTS text: Hindi
in Devanagari, English words in Latin, numbers spelled out. Timing: silence detection for
line starts (`vo.segs.json`), then `python -I scripts/words.py vo.wav vo.words.json --roman`
for word times.

### 6. Edit (`make_edit.py -> edit.json -> scripts/build_edit.py`, schema in `references/edit-json.md`)
- `make_edit.py` writes `edit.json` from LINES (start, end, roman caption per VO line ->
  3-8 word caption chunks) and SHOTS (each clip trimmed to its VO window, `speed` 0.8-1.2 to fit).
- Hook = `layout: split` (top 3D/real clip + red title bar + circle inset, bottom creator
  from the reference image) for the first 2-3 s.
- Overlays on word times with an SFX pop on every overlay: arrow on the naming word, X per
  "na ...", neon label on a defined term, red3d number (+ cash-register SFX) on amounts,
  huge red ? (+ impact hit) on a rhetorical question, pin on place names, card for real proof
  (with source tag), whoosh on every shot change.
- Captions: roman-Hinglish, white semi-bold, soft shadow, no box, at ~57 % of height, cut in/out
  cleanly (no fade). Auto-chunk from `vo.words.json` (fix spelling in `_build/captions_auto.json`,
  then pass that list back).
- Audio: SFX and BGM from the user's library ONLY (memory `sound-sources-only-user-library`):
  `D:/editor/CAPCUT/sfx/{pop,Woosh,Money & Cash,Hits}`, BGM from `D:/editor/CAPCUT/reel bgm`
  at **-27 dB**, ducked under the VO; VO loudness-normalised to **-14 LUFS**. Flow clip audio is muted.
- `--preview` first, then the full 1080x1920 render.

### 7. QA (before showing the user)
Contact sheet at 1 fps + check: every sentence has an on-screen action; arrows hit the right
figure; creator/reference image is visible and matches exactly in the hook and every `[FACE]`
appearance; no caption collides with an overlay or face; no AI-garbled text visible;
face/outfit same across shots; no black frames or frozen tails between shots; watermark
removed (`clips/clean/` clips used); VO **-14 LUFS**, BGM inaudible under speech.
Send the final with SendUserFile.

## Guardrails
- Creator appears ONLY from the user's exact reference image, visible on screen — if no image
  is supplied, ask for it first. Never substitute another person/avatar for the creator.
- Other real people (news figures) appear as generic CG figures; real faces only in credited
  photo cards.
- No invented facts, quotes or casualty numbers; tragedies are told plainly, not as entertainment.
- Do not copy the reference creator's handle, intro lines or visuals one-to-one; the user's handle and their own wording.
- Use Google Flow by default. Higgsfield only when asked.
- Tell the user the credit cost before a long batch.
