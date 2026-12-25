# Google Flow route: stills, clips, prompts

## 0. Getting into Flow
- PRO account = the **ai.cooldude69** Chrome profile (see memory `google-flow-pro`). Use
  Claude in Chrome: `list_connected_browsers` / `switch_browser` to that profile; the user
  clicks Connect. The other profile only has 50 free credits: never use it.
- Turn OFF the agent "spark" switch so generations run directly.
- Settings chip: Video, **9:16**, model, 720p, Length (= seconds - 3, max 15 s), **x1** output (one gen per shot, the
  user wants single generations, no 4-up batches).
- Model: open the model picker and take the best available video model (Nov 2026: Omni 1.2
  Flash, up to 15 s; Nano Banana stills are free, video ~3 credits/s up to 10 s, 11 s = 36, 13 s = 48; Veo models do 8 s). Re-check the picker each run,
  names change. For stills use the image model in Flow (Nano Banana / Imagen) in 9:16.
- Download: right-click the tile -> Download -> 720p original (lands in Downloads). Move it
  to `<project>/clips/sNN.mp4` straight away and log it in `shots.md`; remove the ✦ watermark into `<project>/clips/clean/` (720x1280: `delogo=x=568:y=1129:w=64:h=68`) — the edit uses the clean clips.

## 1. Order of work (consistency first)
0. **Creator reference image (first, mandatory)** - the user's exact supplied reference image
   (`assets/reference-image.png` in the skill repo; copy it per project to
   `stills/char_creator.png`). Derive the creator's sheet and every creator still/face frame
   from it as an ingredient, and keep the creator **visible** in the hook and `[FACE]`
   segments. If no reference image is supplied, ask the user for it first — never invent
   the creator from text alone.
1. **Character sheets (stills)** - creator first (from the reference image), then one per recurring character: front + 3/4 view, full body,
   neutral pose, on plain dark-grey, in the style lock below. Save as `stills/char_<name>.png`.
   **Reference-video mode:** the creator sheet wears the signature costume — mustard-yellow
   crew-neck t-shirt, blue jeans, brown sneakers — with the face/hair/beard taken EXACTLY from
   the reference image (never from `references/reference-video.mp4` frames). Add a stage plate
   (teal wall, glowing orange 4-pane window, pendant spot, pale floor) per
   `references/reference-video-format.md` §3.
2. **World plates (stills)** - the map board (with focus region coloured), the clay town, or
   the interior set, 9:16, the exact camera you want the shot to START on. Short labels
   ("INDIA", "DUBAI") may be baked in here: image models spell 1-2 short caps words well.
   Check the spelling; regenerate if wrong.
3. **One still per shot (free)** - sheets + plate (+ creator reference image where the creator
   appears) as ingredients, so faces, outfits and labels lock before any video spend.
4. **Shots (video)** - Frames mode from that still (still = Start frame), 9:16, 720p, x1. One
   generation per shot. If a shot must END on a known framing (so the next shot continues), give a
   last frame too.
4. Re-roll only the shots that fail QA (wrong character, melted label, extra limbs, text).

Why stills first: text-only video drifts the look and the faces between shots. A plate
locks colours, labels and the board; the character sheet locks outfits.

## 2. STYLE LOCK (paste at the top of every prompt, still or video)

**Map diorama**
```
STYLE: 3D animated news-explainer, miniature tabletop diorama. A dark charcoal-grey matte world map floor with faint thin white grid lines and small white plus-shaped tick marks, fading to pure black at the frame edges. Countries are thick extruded map tiles with crisp white outline edges in flat saturated matte colours: {FOCUS_REGION} saffron orange, {SECOND_REGION} emerald green, all other land neutral grey. Characters are semi-realistic stylised CG figures with clean game-cinematic shading and slightly plastic skin, each wearing one bold flat outfit colour, standing on the map like oversized miniature figurines. Props are clean simple 3D miniatures. Soft studio top light, ambient occlusion, very shallow depth of field with tilt-shift blur, subtle vignette, Blender Eevee render look. Vertical 9:16.
```
**Clay town**
```
STYLE: 3D animated incident reconstruction, clay-white miniature world. Every road, building, guard rail, car and pole is matte white-grey clay with soft edges; low-poly buildings; dark night-blue sky; thin green grass strips. Only the hero vehicles are solid saturated colour: {HERO_1} bright red, {HERO_2} bright blue. Soft overhead light, ambient occlusion, shallow depth of field, Blender Eevee look. Vertical 9:16.
```
**Interior set**
```
STYLE: 3D animated explainer, small stage set: saffron-orange floor, flat grey wall with a simple wooden door, soft warm key light, ambient occlusion, shallow depth of field. Characters are semi-realistic stylised CG figures with clean game-cinematic shading, one bold flat outfit colour each. Blender Eevee look. Vertical 9:16.
```

**NEGATIVE (every video prompt)**
```
NEGATIVE: captions, subtitles, floating text, UI, arrows, watermark, logo, extra labels, cuts, scene changes, talking to camera, lip-sync, photoreal humans, cartoon/anime style, colour drift, morphing faces, extra limbs.
```
Arrows, X marks, pins, numbers and captions are added in the edit. Keep plates clean of them
so the post overlays pop on the beat.

**AUDIO line (every video prompt)** - `AUDIO: soft room tone and the action's own sound only (footsteps, paper, engine). No voice, no music.`
(the clip audio is muted in the edit anyway; this just stops Flow inventing speech).

## 3. Shot prompt template

```
{STYLE LOCK}
CHARACTERS: {name}: {one-line look from the sheet, e.g. "young man, light cyan shirt, black trousers, white sneakers"}. ...
SHOT ({dur} s, ONE continuous camera move, no cuts): {start framing}. {action 1}. {action 2}. {end framing}.
CAMERA: {move} - slow and smooth, settles at the end.
{NEGATIVE}
{AUDIO}
```

Rules that make the shots usable:
- **One shot = one VO sentence group** (4-13 s). Write the narration it covers above the
  prompt in `shots.md` so the timing is known before generating.
- **One camera move per shot**, chosen from the grammar below. Slow. The refs never whip.
- **One or two actions per shot**, simple and physical (hands over cash, walks to the door,
  a cash stack lifts and flies along an arc). Complex acting melts.
- Describe where the subject sits in frame at the END (e.g. "Ramesh stands in the centre of
  the green UAE tile, lower third of frame") so arrows can be placed and the next shot can
  start there.
- Leave the **middle band (50-65 % of height) free of faces** where possible: captions go there.
- Same character = same one-line description, word for word, in every shot.
- No real people's likeness — except the creator himself, who appears only from his exact
  supplied reference image and must be visible where scripted `[FACE]`. News figures are shown
  as generic stylised CG figures (bald saint in white robes, etc.), real faces only via credited
  photo cards in the edit.

## 4. Camera grammar (decoded from the refs)
| move | prompt words | use |
|---|---|---|
| Drone glide + swoop | "high bird's-eye view of the whole map, the camera glides forward and swoops down to eye level of {char} standing on {region}" | establishing "Dekho, yeh hai..." |
| Map overview drift | "high three-quarter view of the map, slow drift right, a glowing yellow arc draws itself from {A} to {B}" | route / money moves |
| Low orbit | "low angle, the camera slowly orbits a quarter turn around {char1} and {char2}" | dialogue/deal beats |
| Push-in on hands | "medium shot, slow push-in to the hands as {char1} gives {object} to {char2}" | hand-offs, matching a note |
| Rise and reveal | "close on {prop}, the camera rises and pulls back to reveal the whole {place}" | reveal, scale |
| Follow | "the camera tracks behind {vehicle} as it {action}" | incident reconstruction |
| Impact | "the tanker erupts in a huge realistic fireball that fills the frame, thick black smoke" | blast beat (then cut) |

## 5. Worked example (Hawala, shot 3 of the ref, rebuilt for Flow)
Narration: *"Dekho, yeh hai Dubai mein kaam karne wala Ramesh. Ramesh ko Jaipur mein agar apni
maa ke paas ₹1 crore bhejne hain..."* (~6 s)

Still prompt (plate):
```
{MAP STYLE LOCK with FOCUS_REGION=India, SECOND_REGION=UAE}
High three-quarter view of the Arabian Sea region: the UAE tile in emerald green with a white signboard plate lying flat on it that reads "DUBAI", the India tile in saffron orange on the right, empty dark sea between. Vertical 9:16.
```
Video prompt:
```
{MAP STYLE LOCK}
CHARACTERS: Ramesh: young Indian man, light cyan shirt, black trousers, white sneakers, short black hair. Maa: elderly Indian woman, royal-blue saree, walking stick.
SHOT (8 s, ONE continuous camera move, no cuts): starts on the plate framing. The camera glides down to Ramesh standing on the green UAE tile next to the DUBAI sign, then drifts right across the dark sea to the orange India tile where Maa stands near Jaipur, leaning on her stick. Ends with Maa centre frame, upper half, Ramesh small in the top-left background.
CAMERA: slow descending glide then a smooth lateral drift right, settles at the end.
{NEGATIVE}
{AUDIO}
```
Edit layer: red arrow on Ramesh at "yeh hai Ramesh" (bobbing, pointing down), switch arrow to
Maa at "maa", red "Jaipur" label (style red3d, small) by her, pop SFX on each.

## 6. Higgsfield (only if the user asks)
The user picked Flow for this skill. If they ever want MAGI-2 on Higgsfield instead, the same
STYLE LOCK / shot prompts work as they are; follow the Higgsfield Earn campaign rules in memory
(`higgsfield-earn-campaign`). Do not use Higgsfield unless they say so.

## 7. Proven run notes (Hawala reel, 4 Dec 2026)
- **Cost:** Nano Banana 2.1 stills are FREE (0 credits). Omni 1.2 Flash video 720p = 3 credits/s up to 10 s, then more (11 s = 36, 13 s = 48). 16 shots / 129 s cost ~410 credits.
- **Best pipeline:** character sheets → one FREE still per shot with the sheets + map plate as ingredients ("Keep the exact map... add RAMESH from the second image...") → Video, **Frames** mode, still as Start frame. Faces, outfits and labels stayed consistent in all 16 shots; no re-rolls needed.
- **Automation (Claude in Chrome, JS in the page):** prompt box is ProseMirror: focus + `execCommand('insertText')`. Ingredient picker: click `[aria-label="Add ingredients to the prompt box"]`, then `button.asset-item` (match by title text; picker thumbnails use different URLs than the grid), then "Add to prompt" if present. Frames slots: click the element with text "Start"/"End", same picker. Length: set `input[type=range]` value = seconds-3 + input/change events. The **Start generation** button needs a real click (computer tool with its ref); JS `.click()` does nothing. Several generations can run at once.
- **Download:** real right-click on a tile (computer tool), then JS-click `[role=menuitem]` "Download" → "720p". Files land in Downloads with title-based names; match them to shots by comparing their first frame with the stills (MSE).
- **Watermark:** a ✦ sparkle sits at the bottom-right of every image and clip. In 720x1280 clips remove it with `delogo=x=568:y=1129:w=64:h=68`.
- Screenshots of the Flow tab sometimes time out; `read_page`/JS still work. Another session switching Chrome browsers drops this session's tab group: re-`select_browser` and continue.
- ElevenLabs connector can run out of credits (1.7k credits for a 100 s v4 script). Fallback that worked: Runway `generate_speech` eleven_v4 with library voice "Aditya" (KgnO7XaC644NBfmLZmwn), ~10 Runway credits.
