# Style decode: 3 reference reels (decoded 2026-12-04)

> **Newer locked default (2026-12-25):** the user's supplied reference video overrides this
> decode as the day-to-day format — see `reference-video-format.md`. This file remains the
> decode for the PDF Flow-3D explainer mode.

Sources (all 720x1280, 30 fps, Hinglish, creator "ProfessorOfHow"):
| id | topic | length | shot changes (scene detect > 0.3) |
|---|---|---|---|
| DgWketYhvuw | How Hawala works (mechanism explainer) | 87 s | 8 hard cuts in 87 s |
| DD3iRbwvQU_ | Jaipur-Ajmer highway LPG truck blast (incident reconstruction) | 62 s | 5 hard cuts |
| DgeXDZQSe2F | Premanand Maharaj ashram controversy (news + twist) | 67 s | 8 hard cuts |

The headline finding: **very few cuts**. The 3D parts are long continuous camera moves
(6-20 s each): a drone glide over the map that swoops down to the characters, an orbit
around two figures, a push-in on a hand-off. Cuts happen only between 3D world and the
face-cam, or into a real photo/clip card. This is exactly what one Flow generation per
sentence-group gives us.

## 1. The 3D world (what Flow must generate)

Three world types; a reel uses one or two of them.

**A. Map diorama (Hawala, ashram):**
- Floor: dark charcoal matte world map, faint thin grid lines, small white `+` tick marks,
  falls off to pure black at the frame edges (vignette + DOF).
- Regions: thick extruded map tiles with a crisp white outline edge. The focus region is
  a flat saturated colour (saffron orange India, emerald green UAE, cyan-blue UAE in the
  second half, muddy brown India in the ashram reel). Everything else neutral grey.
- Labels: big white extruded block letters lying flat on the tile ("INDIA"), or white text
  on a green signboard plate ("DUBAI"), red script names ("Jaipur").
- Characters: semi-realistic stylised CG figures (game-cinematic, a bit plastic), each in ONE
  bold flat outfit colour (cyan shirt, yellow thobe, royal-blue saree), standing on the map
  like oversized miniature figurines (a person is roughly as tall as a state).
- Props: clean simple miniatures: bank building with a coin icon, stacks of cash bundles, a
  small house, an office desk island on a round platform (ED office).
- Light/lens: soft studio top light, ambient occlusion, very shallow depth of field
  (tilt-shift), slight film softness. Looks like Blender Eevee / Unreal.

**B. Clay town (truck blast):**
- Whole world in matte white/grey clay: highway, rails, petrol pump, low-poly buildings,
  cars. Dark night-ish sky, grass strips are the only natural colour.
- ONE or two hero objects in solid saturated colour (red LPG tanker, blue truck) so the eye
  always finds the subject.
- Big VFX moments are realistic (fireball fills the frame, black smoke), then cut.
- Signboard props for place names (green highway sign "Jaipur-Ajmer Highway").

**C. Close interior set (Hawala doorstep, ashram gate):**
- Small set piece: orange floor, grey wall/door, a gate with a red padlock; the same CG
  characters at medium shot, acting one simple action (handing a bag, matching a note).

## 2. Post layer (added in the edit, NOT generated)

| element | look | when it appears |
|---|---|---|
| Red 3D arrow | chunky glossy red arrow, dark bevel, drop shadow, bobs along its axis | on the word that names the subject ("yeh hai Ramesh", "is hawaladar") - points at the figure |
| Yellow arrow | same shape, yellow | in clay-town worlds (red would vanish on red tanker) |
| Red X | thick red X with white outline | one per "na ..." in a list (na Income Tax, na ED, na bank, na border), on bills/signatures |
| Red ? | huge red 3D question mark | rhetorical question ("record banega hi kahan se?") |
| Neon label | red glowing word over a character | definition of a term ("Hawaladar") |
| Red 3D number | bold red, white stroke ("1 Crore", "1") | a key amount, counts up |
| Map pin | red location pin | establishing a place ("yeh Vrindavan") |
| Arc trail | glowing yellow/cyan arc between two places | money/route moving A->B (best generated IN Flow: "a glowing yellow arc draws itself from Dubai to India") |
| Doc icons | BILL / SIGNATURE paper icons, then crossed | "no bill, no signature" |
| Photo card | real news photo/clip in rounded card, white border, "Source: x" tag; Hindi quote band at bottom | proof beat ("labour ki tarah karwate the kaam") |
| Circle inset | round photo with white ring, bottom-right of hook | hook: shows the real thing behind the 3D |
| Title bar | white text on red bar with white border, emoji under it, "(3D Animation)" sub | hook frame only (first 2-3 s) |
| Watermark | YouTube icon + handle, top-left, small | whole reel after the hook |

## 3. Captions
- Roman Hinglish, sentence chunks of 3-8 words, max 2 lines, centred.
- White semi-bold rounded geometric sans (Poppins/Outfit SemiBold look), ~50 px on 1080 w,
  soft dark shadow, NO box, NO keyword colour, NO word-by-word pop.
- Sit at ~57 % of the height (just below centre) on 3D shots and face-cam; on the split hook
  they sit on the face-cam half.

## 4. Face-cam
- Creator at a desk, black background, black shirt, podcast mic on a boom arm, gaming
  chair; hand gestures, holds a pen. In the truck reel: tight selfie close-up, black bg.
- Used for: hook line, "ab sawaal yeh hai ki..." pivots, the reason that is an opinion.
  3-8 s each, 2-4 times per reel. Hard cut in and out. No transitions.

## 5. Script structure (all three follow it)
1. **Hook 0-3 s** - split: top = the most dramatic 3D shot (or the real viral clip) with the red
   title bar + circle inset; bottom = face-cam saying the shock line.
   *"Hawala ka paisa itni chaalaki se idhar se udhar kiya jaata hai ki Dubai se karodon rupaya
   India pahunch bhi jaayega, lekin khabar kisi ko nahi lagegi."*
2. **Who can't see it** - list with an X per item ("na Income Tax walon ko, na ED ko...").
3. **Follow CTA inside the story** (8-15 s): *"<handle> ko follow karke 3D animation ki madad se
   samjho"* / *"screen pe double tap karke samjho"* over the establishing map shot.
4. **"Dekho, yeh hai ..."** - place on the map + a named everyman (Ramesh) + exact numbers
   (₹1 crore, 5:30 subah, 18 ton). One sentence = one on-screen action.
5. **Mechanism step by step** - "phir... phir... ek to... aur doosra..." each a visible move.
6. **Face-cam pivot** - "Ab sawaal yeh hai ki..." + 2 questions.
7. **Reasons** - "pehli wajah... doosri chaunkaane wali wajah..." each with props + X / ?.
8. **Twist / payoff** - "lekin asli kahani bilkul ulti hai" (ashram) or the human cost (blast).
9. **Close** - one-line takeaway + "Follow for more 3D videos."

Pace ~150-170 words/min, 60-90 s total, every sentence earns a new visual action.

## 6. Audio
- VO dominant, dry, close-mic. Low suspense bed. Pops on arrows/X, whoosh on cuts, money
  rustle, boom for blasts. Nothing loud under speech.
