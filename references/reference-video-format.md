# Reference-video format — LOCKED DEFAULT (decoded 2026-12-25)

Source: user's supplied example `references/reference-video.mp4`
("Youtube settings mistakes shorts #shorts.mp4", Drive id `17k8ZPOoVnsTLVAf8zBuINAHmitNdamrw`,
5,171,018 bytes, md5 `61f1779d3e6b7a63903fa27b96235230`). Contact sheet (1 frame / 3 s):
`references/reference-video-contact-sheet.jpg`. **Future videos follow this format exactly**
unless the user explicitly asks for the PDF Flow-3D format instead (`Flow-3D-Explainer-Process.pdf`).

Measured specs of the example: **61.9 s**, 406x720 @ 30 fps (low-res export — masters are
upscaled to **1080x1920 @ 30 fps**), H.264 yuv420p, AAC stereo 44.1 kHz, integrated loudness
**-13.4 LUFS** (we normalise masters to **-14 LUFS**, TP -1.5, same as before). Narration runs
wall-to-wall (no silence > 0.25 s except the last 0.3 s) over a very quiet bed.

**Ratio (user-supplied per video):** the user gives only topic + ratio. This format grammar
(top-left titles, in-scene character, topic-fit boards/objects, corner badges, cloned VO)
is built at the given canvas — 9:16 `1080x1920` (default/example above), 16:9 `1920x1080`,
1:1 `1080x1080`, 4:5 `1080x1350` @ 30 fps. Stills/boards are generated/rendered at the
target ratio and overlay coordinates scale with the canvas (title zone stays top-left,
character stays in-scene); export and QA use the delivered canvas.

## 1. Script formula (~60 s listicle short, Roman-Telugu + English tech words)

1. **Hook problem (0-7 s)** — worried creator at a desk; two-line title: problem in white,
   verdict/question in red. E.g. `VIEWS RAAVATLEDU / SETTINGS THAPPU?`
2. **Empathy + promise (7-12 s)** — full-body character on the stage set, head-scratch;
   phrase titles `CHALA MANDI ...` then a big number beat (`1`) announcing the count.
3. **Numbered mistakes (3x)** — each mistake = `MISTAKE N` header card → problem visual
   (wrong setting / spam comments / amateur look) → fix visual (correct setting, filter,
   2-step lock) with a thumbs-up character beat. Observed: `MISTAKE 1` audience setting,
   `30 ROJULLO / 24`, `PILLALA KOSAM KAADU`; `MISTAKE 2` Studio → Channel keywords +
   Upload defaults auto-set; `MISTAKE 3 COMMENTS IGNORE`, `SPAM LINK BOTS / AMATEUR LOOK`,
   `COMMENT FILTER / SPAM CLEAN`, `GOOGLE ACCOUNT / 2-STEP ON`.
4. **Consequence warning (one beat)** — `LEKAPOTHE HACKERS TEESTHARU` (hooded figure, moon).
5. **Final check + CTA (last ~5 s)** — `CONTENT BAAGOLEDU / VIEWS RAAVU` → `IPPUDE STUDIO CHECK`
   (creator in studio, phone, thumbs-up) → close-up pointing at camera:
   `SETTING ENTI? / COMMENT CHEYYANDI` (white + yellow) with a YouTube FOLLOW badge.

Rules: one short phrase title per VO phrase (titles change every ~2-4 s); every beat is a
simple visible action/object; exact numbers spelled in the VO where spoken; no invented
stats — verify facts first (same guardrail as the PDF format).

On-screen titles observed (every 3 s, in order): `VIEWS RAAVATLEDU`, `SETTINGS THAPPU?`,
`CHALA MANDI`, `1`, `MISTAKE 1` + SETTINGS card, `COMMENTS AAGIPOTHAI`, `30 ROJULLO`, `24`,
`PILLALA KOSAM KAADU`, `MISTAKE 2`, `STUDIO SETTINGS / CHANNEL KEYWORDS` (laptop scene),
`UPLOAD DEFAULTS / AUTO PRATI VIDEO`, `OKKA SAARI` (+ clock), `MISTAKE 3 / COMMENTS IGNORE`,
`SPAM LINK BOTS / AMATEUR LOOK`, `COMMENT FILTER / SPAM CLEAN`, `GOOGLE ACCOUNT / 2-STEP ON`
(+ padlock), `LEKAPOTHE / HACKERS TEESTHARU`, `CONTENT BAAGOLEDU / VIEWS RAAVU`,
`IPPUDE / STUDIO CHECK`, `SETTING ENTI? / COMMENT CHEYYANDI`.

## 2. The character — exact from the user's reference image (mandatory)

- Face, hair, beard/moustache, skin tone: **exact from `assets/reference-image.png`** (the
  user's supplied image). Pass that image as an ingredient/reference in EVERY still/shot
  where the creator appears; copy it per project to `stills/char_creator.png`.
- **Never take the face from the reference video frames** — the video only locks the
  presentation (poses, sets, costume). If no reference image is available, STOP and ask.
- Signature costume (from the reference video, used for every generated character shot):
  **mustard-yellow crew-neck t-shirt, blue jeans, brown sneakers**. Full-body front + 3/4
  character sheet wearing this costume, face from the reference image.
- **In-scene only — NO split/overlay (user-locked 2026-12-25):** the creator is a character
  INSIDE the scene (stage/desk sets, acting the beat). Never split-screen, picture-in-picture
  or a pasted-on inset of the reference image over the video.
- **Name lock — VIJAY:** the creator's name is **VIJAY**. In VO script and on-screen titles
  he is named exactly "VIJAY" whenever he explains/refers to himself. No other presenter name.
- Poses: one simple gesture per beat — head-scratch (confused), thumbs-up (correct/fix),
  pointing at the object or camera (CTA), hand-on-cheek worried at the desk (hook).
  Full-body, centre-frame on the stage set; no lip-sync needed (VO plays over).

## 3. Sets & shots

- **A. Stage set (main):** teal-blue wall, glowing orange 4-pane window (right background),
  hanging pendant spot, pale grey floor, soft shadow under the character, tiny floating
  dust particles. Cinematic teal + warm-orange light.
- **B. Creator desk (hook + ending):** warm room, desk lamp, laptop, coffee cup (worried
  hook); studio desk with ring light, microphone, acoustic panels, string lights, headphones
  shelf (ending, pointing at camera).
- **C. Object/UI scenes (no character):** plain teal gradient background, ONE hero element
  centre-frame — big 3D number, phone comments card, paper note card, laptop on a wooden
  desk strip along the bottom, wall clock, golden padlock, hooded hacker figure under a
  moon, green bar meter.
- Shots are short (2-5 s per beat), joined by whip/zoom-blur transitions (tilted blurred
  frames between beats) or morphs; slow push-in (zoom 1.0→1.07) on stills is the free-build
  equivalent. Keep the title zone (top ~15%) and the bottom badge corners uncluttered.

## 4. Typography & overlays (post — never baked into AI prompts)

- **Top-left phrase titles, left-aligned, ALL-CAPS condensed bold** (Anton/Bebas/Oswald-like;
  kit `BOLD_FONTS`). White by default with a soft shadow + thin dark stroke. Zone:
  x left edge ≈ 48 px in 1080x1920, block centre y ≈ 120-280 depending on 1-2 lines.
- **Two-line titles carry the colour code:** line 1 white, line 2 accent — **red** problem/
  verdict, **yellow** CTA/emphasis, **green** fix/protected, **cyan** tech/UI term,
  **pink/red** mistake headers. Single-phrase beats stay white.
- **NO bottom word-by-word captions in this format** — the top-left titles replace them.
  In `edit.json`: `"captions": []`, no handle watermark (the title zone is occupied).
- Implementation: overlay type **`toptitle`** with `anchor: "left"`:
  `{"type":"toptitle","lines":[{"text":"VIEWS RAAVATLEDU"},{"text":"SETTINGS THAPPU?","color":[255,43,43]}],"size":64,"x":48,"y":170,"anchor":"left","t0":0,"t1":3.4,"in":"cut"}`
  Colours: red `[255,43,43]`, yellow `[255,196,0]`, green `[43,217,107]`, cyan `[41,182,246]`, pink `[255,64,160]`.
- **In-scene UI text** (phone comments bubbles, paper cards): keep to 2-5 short words.
  Prefer drawing these cards in post (PIL PNGs / `card` overlays) so spelling is exact;
  if baked into a generated still, spell-check the frame and re-roll on any garbled text.
- **Corner badges:** small circular icon badges bottom-left & bottom-right pairs with tiny
  labels (eye/VIEWS, play button, comment, warning triangle, green check, lock, FOLLOW).
  Use PNG icon overlays (`type:"png"`, w ≈ 90-130) or `circle` insets; keep them small and
  in the corners only. FOLLOW badge (YouTube play in a gold-ringed circle + FOLLOW pill)
  appears on the final CTA beat, bottom-right.
- A tiny ✦ sparkle sits bottom-right in some example frames — that is the generator's
  watermark in the sample; our masters ship clean (no watermark, no sparkle).

## 5. Audio

VO (Telugu TTS, one voice, numbers spelled as spoken) + quiet music bed under speech +
soft pop/whoosh on title changes and scene changes. Master **-14 LUFS** true-peak limited,
AAC stereo. (Example measured -13.4 LUFS integrated, TP -3.6 dB.)

**Voice-clone lock (2026-12-25):** the VO is the **user's own cloned voice in every video** —
made in `voice-studio/` from `assets/voice/reference-voice.wav` (user's reference: his
TechVeta Short `youtube.com/shorts/rUOBt0tkWj8`; full spec/status in `assets/voice/README.md`).
Same clone profile, same fast casual Telugu creator energy ("So guys, literally nijam
chepthunna..." style openings, short punchy lines, direct CTA). Stock TTS voices are
emergency fallback only and must be disclosed to the user before a final render.
**Zero-mismatch QA (locked):** one test line approved first; every VO line checked for exact
words/pronunciation (Telugu, English tech terms, numbers), consistent loudness/energy and no
artifacts; failed lines regenerated with the same profile — a mismatched line never ships.
Voice phrases must also sit under their own visual beats/titles (no line-vs-scene mismatch).

## 6. Build recipe (free path works; Flow path optional)

1. Script (~150-170 Roman-Telugu words for ~60 s) with per-beat phrase titles + shot table
   (`shots.md`): beat, VO line, seconds, still, set (A/B/C), pose/object, title lines+colour.
   Topic-fit first: map every beat to the user's supplied library (`assets/` — character,
   cloned voice, motion-graphics boards/EffectCraft renders matched to the beat's meaning
   and filled with this topic's data) before generating anything new; explaining visuals must
   mean exactly what the VO line says.
2. Stills: creator sheet (reference-image face + yellow-tee costume) → stage plate →
   one still per beat (reference image as ingredient wherever the creator appears).
   Spell-check any baked UI text; re-roll failures only.
3. VO parts → concat; timings proportional per line; SFX pop per title, whoosh per scene.
4. `make_edit.py -> edit.json` with `captions: []`, `toptitle` overlays (`anchor:"left"`),
   badge PNG overlays, stills with slow push-ins; `scripts/build_edit.py` full render.
5. QA contact sheet at 1 fps + title frames: face matches reference image in every creator
   shot; titles sit top-left, never over the face; no garbled text; costume identical;
   -14 LUFS; copy final to workspace `videos/<slug>-final.mp4` and update `videos/README.md`.
