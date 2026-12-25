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
  creator is shown. TWO production formats: (A) DEFAULT/locked — the user's reference-video
  Shorts format (the "Youtube settings mistakes" example: top-left ALL-CAPS phrase titles,
  stage-set full-body character in a mustard-yellow tee acting every beat, numbered-mistake
  listicle, ~60 s; see references/reference-video-format.md); (B) the PDF Flow-3D explainer
  format below, only when the user explicitly asks for it. Use whenever the user says
  "reference video format", "shorts format lo", that example's style, "3D animation explainer", "ProfessorOfHow jaisa",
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

## DEFAULT FORMAT (locked 2026-12-25): the user's reference-video Shorts format

`references/reference-video-format.md` is the full decode of the user's supplied example
(`references/reference-video.mp4`, "Youtube settings mistakes shorts", 61.9 s) and is now the
**default for every new video**, ahead of the PDF format. In one line: **a ~60 s Roman-Telugu
listicle ("MISTAKE 1/2/3") where every beat is acted by the creator as a full-body character
on a teal stage set (or a single hero object/UI scene), with ALL-CAPS phrase titles at the
top-left synced to the VO — and NO bottom word-by-word captions.** The PDF Flow-3D format
below remains the alternate pipeline, used only when the user explicitly asks for it.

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
- **In-scene only — NO split/overlay (user-locked 2026-12-25):** never place the reference
  image on top of the video — no split-screen, picture-in-picture or circle inset of the
  creator. The creator appears **inside the scene as a character** (stage/desk sets,
  full-body or desk shots generated from the reference image), acting the beat, exactly like
  the reference video. The PDF mode's split-screen hook is superseded by this rule.
- **Name lock — VIJAY:** the creator's name is **VIJAY**. Whenever he explains or refers to
  himself in a video (VO script, on-screen titles, shot lists), use exactly "VIJAY". Never
  rename the presenter/creator or give him an invented everyman name.
- Match the supplied image exactly — face, hair, beard/moustache, skin tone and outfit as shown —
  unless the user supplies a new reference image or outfit for that project. A new supplied image
  replaces the old one everywhere.
- **Reference-video mode costume lock:** face/hair/beard come EXACTLY from the reference image,
  but the generated character wears the reference video's signature costume in every shot —
  **mustard-yellow crew-neck t-shirt, blue jeans, brown sneakers** (full-body sheet: front +
  3/4, same costume). Poses act the beat: head-scratch (confused), thumbs-up (fix/correct),
  pointing at object/camera (CTA), hand-on-cheek worried (hook desk). **Never copy the face
  from the reference-video frames** — the video locks presentation only, never identity.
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

### 0. Mode check (do this first)
Default = **reference-video mode** (`references/reference-video-format.md`): ~60 s listicle,
stage-set/object beats, top-left `toptitle` phrase titles, **no bottom captions**, costume
lock (yellow tee/jeans/sneakers, face exact from the reference image). Use the PDF Flow-3D
mode (§§2-6 below) only when the user explicitly asks for that format / Flow generation.
Everything else (facts-first, reference image, VO -14 LUFS, QA, `videos/` copy) is shared.

**Input contract (user-locked): the user gives ONLY the topic + the video ratio.** Everything
else is generated/fixed by us: script, shots, stills/clips, motion-graphics renders, and VO
in the user's exact cloned voice. The video is built **to the given ratio**: canvas =
9:16 `1080x1920`, 16:9 `1920x1080`, 1:1 `1080x1080`, 4:5 `1080x1350` (30 fps); stills/boards
are generated/rendered at that ratio, title/overlay positions scale with the canvas
(top-left title zone stays top-left), and QA/export use that canvas. If no ratio is given,
default **9:16**. The topic-fit + zero-mismatch rules above apply at every ratio.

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
**Reference-video mode script instead:** ~60 s / ~150-170 Roman-Telugu words — hook problem
(two-line title) → empathy + count promise → `MISTAKE 1/2/3` (header → problem visual →
fix visual) → one consequence-warning beat → final check + comment CTA. Write the per-beat
**phrase title** (1-3 words, ALL-CAPS; line 2 accent colour) next to every line in `script.md`;
the titles are the on-screen text in this mode.

### 3. Shot list (`shots.md`)
Group [3D] sentences into shots of **4-13 s** (one camera move each, grammar table in
`references/flow-route.md` §4). Every shot row gets: VO lines it covers, estimated seconds,
the still it starts from, the one action the video adds, world type (map / clay town /
interior), characters with one fixed description pasted word-for-word into every prompt,
start + end framing, and the overlay plan (which word gets the arrow, X, label).
Keep faces out of the 50-65 % height caption band.
**Reference-video mode shots instead:** 2-5 s beats — set A stage (teal wall, orange 4-pane
window, pendant spot; full-body creator acting one gesture), set B creator desk (hook worry /
ending studio point-at-camera), set C single hero object/UI (big number, phone card, paper
card, laptop, clock, padlock, hooded figure, meter). Row also records title lines + colour
and corner-badge icons. Whip/zoom-blur joins between beats (slow push-in on stills in the
free build is the accepted equivalent).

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
for word times. Local option: **`voice-studio/`** (VoiceStudio, AGPL-3.0 — see
`voice-studio/README-ADD.md`) can generate/clone/transcribe VO locally; output WAVs drop
into a project as `vo/part*.wav` exactly like TTS takes.
**VOICE-CLONE LOCK (2026-12-25): every video's VO is the user's own cloned voice**, cloned in
`voice-studio/` from `assets/voice/reference-voice.wav` (**APPROVED & LOCKED by the user
2026-12-25** — sample received from his TechVeta Short `youtube.com/shorts/rUOBt0tkWj8`,
QA-passed, prepared mono/normalised 14.6 s + transcript in `assets/voice/`; never ask for
a re-record, replace only on a new user-supplied sample; generation commands/status in
`assets/voice/README.md` —
clone profile name `TechVeta`, models run on the user's machine, generated WAVs come back
into the project as `vo/part*.wav`).
**TOPIC-FIT RULE (2026-12-25): for every topic, elements/graphics/explaining visuals are
selected and generated to fit that topic, from everything the user has supplied.** Before
the shot list, map each beat to its source in priority order: (1) creator character from the
exact reference image + costume lock; (2) approved cloned voice for all VO; (3)
`assets/motion-graphics/` elements matched to the beat's meaning (data/numbers → chart &
slope boards, comparison → matrix/versus, sequence → timeline/steps boards, myth-vs-fact,
checklist, recap...) rendered with THIS topic's real data/text, synced to the VO words;
(4) reference-video sets/titles/badges for stage/object beats; (5) newly generated stills
only for beats the library does not cover, in the same locked style. No generic filler
visuals and no reused board showing another topic's data — the explaining visual must mean
exactly what the VO line says (zero-mismatch applies to visuals too). Check `assets/README.md`
before every project; new user files are indexed there and enter this priority pool. Same clone, same energy/pacing for every video.
**ZERO-MISMATCH QA (user-locked): voice must match exactly everywhere — mistakes/errors
must not ship.** ONE clone profile (`TechVeta`) + same engine/settings for every
line/video, never mixed with stock voices; one test line approved by the user before the
full VO batch; every generated line checked (exact words, Telugu/English/number
pronunciation, no swallowed/mumbled words or artifacts, consistent loudness+energy) and
failed lines regenerated with the same profile. Full rules: `assets/voice/README.md`
§ Zero-mismatch voice QA. Generic TTS voices
(ElevenLabs "Adi", Runway "Aditya", stock library voices) are emergency fallback ONLY — if
the clone is unavailable or fails QA, tell the user and get a sample approved before the
final render; never silently ship a stock voice. Clone ONLY the user's own supplied sample.

### 6. Edit (`make_edit.py -> edit.json -> scripts/build_edit.py`, schema in `references/edit-json.md`)
- `make_edit.py` writes `edit.json` from LINES (start, end, roman caption per VO line ->
  3-8 word caption chunks) and SHOTS (each clip trimmed to its VO window, `speed` 0.8-1.2 to fit).
- Hook = in-scene character opening (creator as a character inside the first scene,
  generated from the reference image) for the first 2-3 s. **Never `layout: split` with the
  creator pasted over/under the clip** — user-locked no-split rule; the kit's split layout
  remains only for non-creator clip pairs if ever needed.
- Overlays on word times with an SFX pop on every overlay: arrow on the naming word, X per
  "na ...", neon label on a defined term, red3d number (+ cash-register SFX) on amounts,
  huge red ? (+ impact hit) on a rhetorical question, pin on place names, card for real proof
  (with source tag), whoosh on every shot change.
- Captions: roman-Hinglish, white semi-bold, soft shadow, no box, at ~57 % of height, cut in/out
  cleanly (no fade). Auto-chunk from `vo.words.json` (fix spelling in `_build/captions_auto.json`,
  then pass that list back).
- **Reference-video preset (default):** `"captions": []`, no handle; per-beat `toptitle`
  overlays (`anchor: "left"`, x=48, size ~58-72, `in: "cut"`) — line 1 white, line 2 accent
  (red problem / yellow CTA / green fix / cyan tech / pink mistake); section numbers as big
  `label` red3d/yellow3d; phone/paper UI cards drawn in post (exact spelling) or spell-checked
  baked stills; small circular badge PNGs bottom corners; FOLLOW badge on the CTA beat;
  pop SFX on every title change, whoosh on every scene change. See
  `references/reference-video-format.md` §4 and `references/edit-json.md`.
- Audio: SFX and BGM from the user's library ONLY (memory `sound-sources-only-user-library`):
  `D:/editor/CAPCUT/sfx/{pop,Woosh,Money & Cash,Hits}`, BGM from `D:/editor/CAPCUT/reel bgm`
  at **-27 dB**, ducked under the VO; VO loudness-normalised to **-14 LUFS**. Flow clip audio is muted.
- Motion-graphics library: `assets/motion-graphics/` (YouTube-AI-Motion-Graphics HTML
  boards + EffectCraft studio) — render boards/compositions to MP4 and drop them in as
  shots for data beats, titles, transitions (see `assets/motion-graphics/README.md`).
- SFX library: `assets/sfx/sfx-kit/` (320 CC0 WAVs + `sounds.json` metadata) — choose the
  sound per element/beat by `use_for`/`tags`, place it at its `sync.at` point at its listed
  level (whoosh on transitions, pop on titles, riser/data on reveals, hit/boom on warnings,
  money on earnings...). Right sound on the right element; no generic filler repeats.
- `--preview` first, then the full 1080x1920 render.

### 7. QA (before showing the user)
Contact sheet at 1 fps + check: every sentence has an on-screen action; arrows hit the right
figure; creator/reference image is visible and matches exactly in the hook and every `[FACE]`
appearance; no caption collides with an overlay or face; no AI-garbled text visible;
face/outfit same across shots; no black frames or frozen tails between shots; watermark
removed (`clips/clean/` clips used); VO **-14 LUFS**, BGM inaudible under speech.
Send the final with SendUserFile.
**Reference-video QA adds:** titles top-left, left-aligned, never over the face; NO bottom
captions; creator's face matches the reference image in every creator shot and the yellow-tee
costume is identical across shots; pose matches the beat; UI text spell-checked; badges only
in bottom corners; no generator watermark/sparkle. Then copy the master to the workspace
**`videos/<slug>-final.mp4`** and add a row to `videos/README.md` (every finished video gets
this copy — the user collects ready videos there). Then upload the final to the user's
Drive ratio folders (Shorts for 9:16, Long videos for 16:9 — ids in `videos/README.md`)
together with its SEO file `<slug>-seo.txt`: Shorts SEO = title options, description,
tags/hashtags; Long SEO = title options, description, tags + **chapter timestamps** taken
from the project's `timings.json` line starts — plus a ratio-matched **thumbnail**
(`<slug>-thumbnail.jpg`, 1920x1080 Long / 1080x1920 Shorts, Vijay's face visible with big
title text) made from the project's stills. Video + SEO + thumbnail travel together.
Verify all three files landed in the Drive folder.

## Guardrails
- Creator appears ONLY from the user's exact reference image, visible on screen **inside the
  scene as a character** — never split-screen/PiP/overlay on top of the video — if no image
  is supplied, ask for it first. Never substitute another person/avatar for the creator.
  His name in every video (VO, titles, scripts) is exactly **VIJAY**.
- In reference-video mode the face is still ONLY from the user's reference image — never lift
  the face from `references/reference-video.mp4` frames; that video locks format/costume/poses
  only. And no bottom captions in this mode unless the user explicitly asks for them.
- VO is the user's own cloned voice (`assets/voice/reference-voice.wav` via `voice-studio/`)
  in EVERY video — same clone/profile each time, exact match with zero-mismatch QA (test
  line approved first, every line pronunciation/consistency-checked, failures regenerated —
  a mismatched line never ships). Stock TTS voice only as a disclosed
  emergency fallback. Never clone anyone else's voice.
- Topic-fit: every element/graphic/explaining visual is chosen from the user's supplied
  library (`assets/`) to match the topic and that beat's meaning, and rendered/generated
  with the topic's own data — no generic filler, no stale data from another video.
- User input is **topic + ratio only**; build the whole video to that ratio with the exact
  cloned voice. Ratio missing → default 9:16 (1080x1920), don't block on asking.
- Other real people (news figures) appear as generic CG figures; real faces only in credited
  photo cards.
- No invented facts, quotes or casualty numbers; tragedies are told plainly, not as entertainment.
- Do not copy the reference creator's handle, intro lines or visuals one-to-one; the user's handle and their own wording.
- Use Google Flow by default. Higgsfield only when asked.
- Tell the user the credit cost before a long batch.
