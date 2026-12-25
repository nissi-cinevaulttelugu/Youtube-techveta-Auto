"""make_edit.py — LINES per VO line -> edit.json for scripts/build_edit.py (PDF workflow).

Timings come from vo/part1..7.wav durations (generated speech chunks, same order as
script.md lines). Parts are joined in vo.wav with GAP seconds of silence between
parts (the assembly step writes vo.wav with the same GAP). Within a part, line
durations are shared in proportion to Roman line length.
Run: python3 make_edit.py   (from repo root or this folder)
"""
import json, math, re, wave
from pathlib import Path

ROOT = Path(__file__).resolve().parent
GAP = 0.35  # seconds of silence inserted between VO parts in vo.wav

# (roman spoken line, tag, still) — same order as script.md lines 1..22
LINES = [
    ("Assala endhukani janalu andharu AI venaka parugeduthunnaru?", "3D", "stills/s01_hook_3d.jpg"),
    ("Meeru kuda, roju ki okasari ayina AI open chesthunnaru kadha?", "FACE", "stills/face_creator.jpg"),
    ("Ilanti tech topics simple ga artham chesukodaniki follow chesi pettandi.", "FACE", "stills/face_creator.jpg"),
    ("Ravi ane chinna office employee ni chudandi.", "3D", "stills/s04_office_ravi.jpg"),
    ("Office lo andharu AI tho panulu fast ga chesestunnaru, Ravi matram slow ga unnadu.", "3D", "stills/s04_office_ravi.jpg"),
    ('Athaniki okkate bhayam — "Nenu lagg ayipothaneemo!"', "FACE", "stills/face_pivot.jpg"),
    ("Job late ayipothundemo, verevallu munduki veltharaemo, time waste avuthundemo...", "3D", "stills/s07_fear.jpg"),
    ("Numbers chudandi: 2025 lo 88% companies AI ni regular ga vaaduthunnayi.", "CARD", "stills/s04_office_ravi.jpg"),
    ("ChatGPT ni prathi vaaram 800 million people vaaduthunnaru.", "CARD", "stills/s11_phone.jpg"),
    ("Ante AI ippudu future kaadu... daily vadakam ayipoindi.", "FACE", "stills/face_creator.jpg"),
    ("Ravi oka doubt phone lo aduguthadu.", "3D", "stills/s11_phone.jpg"),
    ("Seconds lo answer, oka draft, oka idea ready ayipothundi.", "3D", "stills/s11_phone.jpg"),
    ("Daanini check chesi, thana style lo marchukuni pani complete chesthadu.", "3D", "stills/s04_office_ravi.jpg"),
    ("Time save, pani fast — andhuke andharu AI vaadadaniki try chesthunnaru.", "FACE", "stills/face_creator.jpg"),
    ("Pakkavadu reel, pakkavadu business... meeru inka phone patukune chusthunnara?", "3D", "stills/s15_pakkavadu.jpg"),
    ("Kani ikkade twist undi.", "FACE", "stills/face_pivot.jpg"),
    ("America survey lo 64% people ki AI job teesestundane bhayam undi.", "CARD", "stills/s07_fear.jpg"),
    ("Kani office lo daily AI vaadevallalo ee bhayam 54% matrame, asalu vaadani vallalo 70%.", "CARD", "stills/s19_limits.jpg"),
    ("Daily vaadadam valle AI limits kuda clear ga artham avuthayi.", "3D", "stills/s19_limits.jpg"),
    ("Bhayam tho parigetthakandi, skill ga nerchukondi.", "FACE", "stills/face_creator.jpg"),
    ("Oka chinna doubt tho start cheyyandi — ade mee first step.", "3D", "stills/s11_phone.jpg"),
    ("Ilaage tech ni simple ga nerchukovadaniki follow cheyyandi.", "FACE", "stills/face_creator.jpg"),
]
# script line number -> VO part index (0-based)
PART_OF_LINE = [0, 0, 0, 1, 1, 1, 1, 2, 2, 2, 3, 3, 3, 3, 4, 4, 5, 5, 5, 6, 6, 6]


def wav_dur(p):
    with wave.open(str(p)) as w:
        return w.getnframes() / w.getframerate()


def line_timings():
    part_durs = [wav_dur(ROOT / "vo" / f"part{i}.wav") for i in range(1, 8)]
    starts, t = [], 0.0
    for i, d in enumerate(part_durs):
        starts.append(t)
        t += d + (GAP if i < len(part_durs) - 1 else 0.0)
    total = t
    timings = []
    for part in range(7):
        idx = [i for i, p in enumerate(PART_OF_LINE) if p == part]
        weights = [max(10, len(LINES[i][0])) for i in idx]
        cur = starts[part]
        for i, wt in zip(idx, weights):
            d = part_durs[part] * wt / sum(weights)
            timings.append({"line": i + 1, "text": LINES[i][0], "tag": LINES[i][1],
                            "still": LINES[i][2], "t0": round(cur, 3), "t1": round(cur + d, 3)})
            cur += d
    return timings, total


def chunks(words, max_words=6):
    out, cur = [], []
    for w in words:
        cur.append(w)
        if len(cur) >= max_words:
            out.append(cur); cur = []
    if cur:
        out.append(cur)
    return out


def main():
    timings, total = line_timings()
    L = {x["line"]: x for x in timings}

    # captions: 3-8 word chunks per line, timed within the line by word count
    captions = []
    for x in timings:
        words = x["text"].replace("—", "").replace('"', "").split()
        for c in chunks(words):
            wfrac = len(c) / len(words)
            captions.append({"t0": round(x["_c0"], 3) if "_c0" in x else None, "text": " ".join(c)})
        # assign times sequentially (recompute cleanly below)
    captions = []
    for x in timings:
        words = x["text"].replace("—", "").replace('"', "").split()
        cur = x["t0"]
        for c in chunks(words):
            d = (x["t1"] - x["t0"]) * len(c) / len(words)
            captions.append({"t0": round(cur, 3), "t1": round(cur + d, 3), "text": " ".join(c)})
            cur += d

    def seg(n, a=0.0, b=1.0):
        x = L[n]
        return round(x["t0"] + (x["t1"] - x["t0"]) * a, 3), round(x["t0"] + (x["t1"] - x["t0"]) * b, 3)

    overlays, sfx = [], []

    def ov(o, sfx_file=None, db=-9, at=None):
        overlays.append(o)
        if sfx_file:
            sfx.append({"file": sfx_file, "t": round(at if at is not None else o["t0"], 3), "db": db})

    # Hook title over split (line 1)
    a, b = seg(1)
    ov({"type": "title", "text": "AI Venaka Parugu?", "sub": "Endhukani Andharu?",
        "t0": a, "t1": b, "x": 540, "y": 210, "size": 54, "in": "cut"})
    # Line 5: Ravi label
    a, b = seg(5)
    ov({"type": "label", "text": "Ravi", "style": "white3d", "t0": a, "t1": b, "x": 320, "y": 380, "size": 76},
       "sfx/pop.wav")
    # Line 6: big question on the fear line
    a, b = seg(6)
    ov({"type": "question", "t0": a, "t1": b, "x": 850, "y": 420, "size": 210}, "sfx/impact.wav", -8)
    # Line 7: one red X per fear, popped in thirds
    for i, x in enumerate((250, 540, 830)):
        a, b = seg(7, i / 3, (i + 1) / 3 + 0.06)
        ov({"type": "x", "t0": a, "t1": min(b, L[7]["t1"]), "x": x, "y": 430, "size": 120}, "sfx/pop.wav")
    # Line 8: proof card 88%
    a, b = seg(8)
    ov({"type": "card", "img": "stills/s01_hook_3d.jpg", "w": 520, "source": "Source: McKinsey 2025",
        "quote": "88% companies AI vaaduthunnayi", "t0": a, "t1": b, "x": 540, "y": 540}, "sfx/pop.wav")
    # Line 9: 800M big number
    a, b = seg(9)
    ov({"type": "label", "text": "800M", "style": "red3d", "t0": a, "t1": b, "x": 540, "y": 500, "size": 180},
       "sfx/cash.wav", -10)
    ov({"type": "label", "text": "prathi vaaram users", "style": "neon", "t0": a, "t1": b, "x": 540, "y": 700, "size": 62},
       "sfx/pop.wav")
    # Line 11: arrow down to the phone
    a, b = seg(11)
    ov({"type": "arrow", "t0": a, "t1": b, "x": 540, "y": 720, "size": 140, "angle": 0}, "sfx/pop.wav")
    # Line 12: neon answer label
    a, b = seg(12)
    ov({"type": "label", "text": "Seconds lo Answer", "style": "neon", "t0": a, "t1": b, "x": 540, "y": 400, "size": 64},
       "sfx/pop.wav")
    # Line 13: check + edit label
    a, b = seg(13)
    ov({"type": "label", "text": "Check + Edit", "style": "white3d", "t0": a, "t1": b, "x": 540, "y": 400, "size": 68},
       "sfx/pop.wav")
    # Line 15: pin + business label
    a, b = seg(15)
    ov({"type": "pin", "t0": a, "t1": b, "x": 260, "y": 520, "size": 115}, "sfx/pop.wav")
    ov({"type": "label", "text": "Business", "style": "neon", "t0": a, "t1": b, "x": 790, "y": 520, "size": 66},
       "sfx/pop.wav")
    # Line 16: huge ? on twist
    a, b = seg(16)
    ov({"type": "question", "t0": a, "t1": b, "x": 880, "y": 360, "size": 210}, "sfx/impact.wav", -8)
    # Line 17: 64% job fear
    a, b = seg(17)
    ov({"type": "label", "text": "64%", "style": "red3d", "t0": a, "t1": b, "x": 540, "y": 430, "size": 185},
       "sfx/impact.wav", -8)
    ov({"type": "label", "text": "Job Bhayam - America Survey", "style": "white3d", "t0": a, "t1": b,
        "x": 540, "y": 660, "size": 54}, "sfx/pop.wav")
    # Line 18: 54 vs 70
    a, b = seg(18)
    ov({"type": "label", "text": "54%", "style": "red3d", "t0": a, "t1": b, "x": 290, "y": 400, "size": 135},
       "sfx/cash.wav", -10)
    ov({"type": "label", "text": "70%", "style": "white3d", "t0": a, "t1": b, "x": 790, "y": 400, "size": 135},
       "sfx/pop.wav")
    ov({"type": "label", "text": "Daily users vs Never users", "style": "plain", "t0": a, "t1": b,
        "x": 540, "y": 1420, "size": 48}, "sfx/pop.wav")
    # Line 20: skillgt label
    a, b = seg(20)
    ov({"type": "label", "text": "Skill > Bhayam", "style": "neon", "t0": a, "t1": b, "x": 540, "y": 880, "size": 78},
       "sfx/pop.wav")
    # Line 22: follow title label
    a, b = seg(22)
    ov({"type": "label", "text": "Follow Cheyyandi", "style": "title", "t0": a, "t1": b, "x": 540, "y": 880, "size": 62},
       "sfx/pop.wav")

    shots = []
    for x in timings:
        d = round(x["t1"] - x["t0"], 3)
        if x["line"] in (3, 7, 10, 14, 16, 19):  # last line of each VO part: hold still over the gap
            d = round(d + GAP, 3)
        if x["line"] == 1:
            shots.append({"layout": "split", "top": "clips/hook_top.mp4", "top_in": 0,
                          "bottom": "clips/hook_bottom.mp4", "bottom_in": 0, "dur": d})
        elif x["tag"] == "FACE":
            shots.append({"src": x["still"], "dur": d, "zoom": 1.06, "zoom_to": 1.16})
        else:
            shots.append({"src": x["still"], "dur": d, "zoom": 1.0, "zoom_to": 1.07})
    # whoosh on every shot change (quiet)
    t = 0.0
    for i, x in enumerate(timings[:-1]):
        t = x["t1"]
        if i >= 0:
            sfx.append({"file": "sfx/whoosh.wav", "t": round(t, 3), "db": -18})

    cfg = {
        "out": "final.mp4", "W": 1080, "H": 1920, "fps": 30,
        "caption_y": 0.575, "caption_size": 50, "caption_chars": 34,
        "shots": shots,
        "captions": captions,
        "overlays": overlays,
        "audio": {
            "vo": "vo.wav", "vo_offset": 0,
            "bgm": {"file": "vo/bgm.wav", "start": 0, "db": -27},
            "sfx": sorted(sfx, key=lambda s: s["t"]),
        },
    }
    (ROOT / "edit.json").write_text(json.dumps(cfg, ensure_ascii=False, indent=1), encoding="utf-8")
    (ROOT / "timings.json").write_text(
        json.dumps({"total": round(total, 3), "lines": timings}, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"total {total:.2f}s | lines {len(timings)} | captions {len(captions)} | overlays {len(overlays)} | sfx {len(sfx)}")
    for x in timings:
        print(f'L{x["line"]:02d} [{x["tag"]}] {x["t0"]:6.2f}-{x["t1"]:6.2f}  {x["still"]}')


if __name__ == "__main__":
    main()
