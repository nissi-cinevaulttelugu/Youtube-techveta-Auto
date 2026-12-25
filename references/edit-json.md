# edit.json for scripts/build_edit.py

Paths are relative to edit.json (absolute paths allowed, e.g. the SFX library). Times in seconds
on the final timeline. Run `python -I build_edit.py edit.json --preview` for a fast half-res
check, then without `--preview` for the 1080x1920 final. Tested 2026-12-04 (12 s test in ~12 s).

```jsonc
{
  "out": "final.mp4", "W": 1080, "H": 1920, "fps": 30,
  "handle": "aimortal.ig", "handle_from": 2.5, "handle_y": 70,   // top-left watermark after the hook
  "caption_y": 0.575, "caption_size": 50, "caption_chars": 34,
  "shots": [                                   // laid end to end; sum of dur = reel length
    {"layout": "split", "top": "clips/s01.mp4", "top_in": 0, "bottom": "face/f01.mp4", "bottom_in": 0, "dur": 2.6},
    {"src": "face/f01.mp4", "in": 2.6, "dur": 3.0, "zoom": 1.12},          // punch-in on face-cam
    {"src": "clips/s02.mp4", "in": 0.3, "dur": 7.4},                        // Flow clip, skip its first 0.3 s
    {"src": "clips/s03.mp4", "in": 0, "dur": 4.0, "speed": 0.8},           // slow a clip down a bit
    {"src": "stills/photo.jpg", "dur": 3.0, "zoom": 1.0, "zoom_to": 1.08}  // still with slow push
  ],
  "captions": "vo.words.json",               // auto-chunk from words.py output, OR an explicit list:
  // "captions": [{"t0": 0, "t1": 2.4, "text": "...", "y": 0.82}, {"t0": 2.4, "t1": 4, "text": "...", "hide": false}],
  "overlays": [
    {"type": "title", "text": "How Hawala Works?", "sub": "(3D Animation)", "t0": 0, "t1": 2.6, "x": 540, "y": 820, "size": 54, "in": "cut"},
    {"type": "circle", "img": "stills/real.jpg", "d": 250, "t0": 0, "t1": 2.6, "x": 850, "y": 640, "in": "cut"},
    {"type": "arrow", "t0": 6.1, "t1": 8.0, "x": 540, "y": 640, "size": 150, "angle": 0},   // angle 0 = points down; +cw
    {"type": "arrow", "color": [255, 214, 0], ...},                                          // yellow arrow for clay worlds
    {"type": "x", "t0": 4.1, "t1": 6.0, "x": 430, "y": 1150, "size": 90},
    {"type": "question", "t0": ..., "size": 360},
    {"type": "pin", "t0": ..., "x": ..., "y": ..., "size": 130},
    {"type": "label", "text": "Hawaladar", "style": "neon", "size": 96, ...},   // styles: neon | red3d | white3d | plain | title
    {"type": "label", "text": "1 Crore", "style": "red3d", "size": 130, ...},
    {"type": "card", "img": "stills/news.jpg", "w": 620, "source": "Source: tark.india", "quote": "\"लेबर की तरह करवाते थे काम\"", ...},
    {"type": "png", "img": "icons/bill.png", "w": 300, ...},
    // reference-video format: top-left phrase titles (see references/reference-video-format.md)
    {"type": "toptitle", "lines": [{"text": "VIEWS RAAVATLEDU"}, {"text": "SETTINGS THAPPU?", "color": [255,43,43]}],
     "t0": 0, "t1": 3.4, "x": 48, "y": 170, "size": 64, "anchor": "left", "in": "cut"}
  ],
  "audio": {
    "vo": "vo.wav", "vo_offset": 0,
    "bgm": {"file": "D:/editor/CAPCUT/reel bgm/<track>.mp4", "start": 0, "db": -27},   // ducked under VO
    "sfx": [{"file": "D:/editor/CAPCUT/sfx/pop/Pop Up 01.mp3", "t": 6.1, "db": -9}]
  }
}
```

Every overlay: `t0`, `t1`, `x`, `y` (centre, in 1080x1920 space), optional `z` (draw order, captions are 99),
`in` ("pop" default with back-ease, or "cut"), `pop` (s), `out` (fade s), `bob` (true for arrow/pin),
`bob_px`, `angle`. `"anchor": "left"` makes `x` the LEFT EDGE instead of the centre (use for `toptitle`).

`toptitle` (reference-video format): `lines` = list of strings or `{"text": ..., "color": [r,g,b]}`
(white default), `size` ~58-72, stacked ALL-CAPS bold, no bar/background. Colours: red `[255,43,43]`
problem, yellow `[255,196,0]` CTA, green `[43,217,107]` fix, cyan `[41,182,246]` tech term,
pink `[255,64,160]` mistake header. Pair with `"captions": []` and no `handle` — this format has
NO bottom captions. A single-colour phrase can also be a `label` with `"style": "plain"` + `color`,
but prefer `toptitle` + `anchor:"left"` so titles hug the top-left corner exactly like the reference.

Placement rules:
- Arrow tip sits ~40 px above the subject's head, pointing at it; `angle` tilts it (-25..25 reads best).
- Keep overlays out of the caption band (y 1050-1200) unless the caption is hidden.
- X marks under each figure in a list, popped one per spoken "na ...".
- One arrow on screen at a time; move it to the next subject on the word that names them.
