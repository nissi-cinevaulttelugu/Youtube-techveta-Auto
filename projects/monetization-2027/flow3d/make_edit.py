"""Build edit.json/timings.json for the monetization-2027 long video (16:9).

VO: per-line cloned files vo/line01..56.wav (TechVeta profile, speed 0.85),
noise-cleaned with fix_audio.clean_line, joined with GAP silence (same GAP
in vo.wav). Portrait v_* stills are pre-composed into 1920x1080 landscape
holders (blurred bg extension, subject right) in stills16/. Music bed goes
in audio.sfx (builder requirement). Run: python3 make_edit.py
Render: python3 -I ../../../scripts/build_edit.py edit.json
"""
import importlib.util, json, subprocess, wave
from pathlib import Path
from PIL import Image, ImageFilter

ROOT = Path(__file__).resolve().parent
REPO = ROOT.parents[2]
GAP = 0.35
SFX_ROOT = "../../../assets/sfx/sfx-kit/sounds/"

spec = importlib.util.spec_from_file_location(
    "fix_audio", REPO / "projects/youtube-monetization-process-telugu/flow3d/fix_audio.py")
fix_audio = importlib.util.module_from_spec(spec); spec.loader.exec_module(fix_audio)

W_=[255,255,255]; Y=[255,196,0]; G=[43,217,107]; C=[41,182,246]; R=[255,43,43]; O=[255,140,0]
GREEN_BG=[22,163,74]; AMBER_BG=[245,158,11]; BLUE_BG=[2,132,199]; RED_BG=[220,38,38]; DARK_FG=[26,26,26]

def pill(text, x, y, bg, fg=None, size=52):
    o = {"type": "pill", "text": text, "x": x, "y": y, "size": size, "bg": bg, "in": "pop"}
    if fg: o["fg"] = fg
    return o
def counter(to, label, x, y, suffix="", color=(255,255,255), size=100, delay=0.0, count_dur=1.3):
    return {"type": "counter", "to": to, "label": label, "suffix": suffix, "color": list(color),
            "size": size, "x": x, "y": y, "delay": delay, "count_dur": count_dur, "in": "fade"}
def bar(pct, label, x, y, color=(43,217,107), w=760, fixed_text=None, delay=0.0, count_dur=1.5, size=46):
    o = {"type": "bar", "pct": pct, "label": label, "color": list(color), "w": w, "x": x, "y": y,
         "delay": delay, "count_dur": count_dur, "size": size, "in": "fade"}
    if fixed_text is not None:
        o["value_mode"] = "fixed_always"; o["fixed_text"] = fixed_text
    return o

# line -> (src, title lines [(text,color)], zoom_to)
LINES = [
 ("stills/v_worried.jpg", [("FEB 1, 2027 NUNDI",W_),("8000 WATCH HOURS!",R)], 1.10),
 ("stills/v_worried.jpg", [("KOTTHA VALLAKI",W_),("4000 KAADU... 8000!",R)], 1.12),
 ("stills/v_shocked.jpg", [("1000 SUBSCRIBERS",W_),("COMPULSORY!",Y)], 1.10),
 ("stills/v_scratch.jpg", [("KAANI OKKA TWIST...",W_),("JAN 31 LOPU APPLY!",C)], 1.10),
 ("stills/s04_stage_point.jpg", [("35 DAYS",W_),("GOLDEN CHANCE!",Y)], 1.12),
 ("stills/v_explain.jpg", [("EE VIDEO LO",W_),("GAP LEKKA + DAILY PLAN",Y)], 1.10),
 ("boards/board_rules.jpg", [("IPPUDU RULE",W_),("CURRENT RULE",C)], 1.02),
 ("boards/board_rules.jpg", [("IPPUDU KAVALI",W_),("1000 + 4000 HRS",G)], 1.02),
 ("boards/board_rules.jpg", [("LEDA OPTION",W_),("10M SHORTS VIEWS",G)], 1.03),
 ("stills/v_shocked.jpg", [("FEB 1 NUNDI",W_),("DOUBLE RULE!",O)], 1.12),
 ("boards/board_rules.jpg", [("KOTTHA RULE",W_),("8000 HRS / 20M VIEWS",R)], 1.02),
 ("stills/s02_stage_neutral.jpg", [("SUBSCRIBERS MATHRAM",W_),("1000 EH — MARALEDU",Y)], 1.12),
 ("stills/v_thumbsup.jpg", [("ALREADY YPP?",W_),("STATUS SAFE!",G)], 1.10),
 ("stills/v_explain.jpg", [("KANI GURTHU",W_),("JAN 31 LOPU TERMS ACCEPT",O)], 1.10),
 ("boards/board_gap.jpg", [("GAP LEKKA",W_),("MEE GAP ENTHA?",Y)], 1.02),
 ("boards/board_gap.jpg", [("FORMULA",W_),("4000 − CURRENT HOURS",C)], 1.02),
 ("boards/board_gap.jpg", [("MIGILINA ROJULU",W_),("35 DAYS MATRA ME",Y)], 1.03),
 ("boards/board_numbers.jpg", [("EXAMPLE",W_),("3000 UNTE → GAP 1000",W_)], 1.02),
 ("boards/board_numbers.jpg", [("PER DAY",W_),("29 HOURS / DAY",G)], 1.02),
 ("boards/board_numbers.jpg", [("EXAMPLE 2",W_),("14 HOURS / DAY",C)], 1.03),
 ("stills/v_shocked.jpg", [("ZERO NUNDI?",W_),("114 HRS/DAY — KASHTAM!",R)], 1.12),
 ("stills/v_scratch.jpg", [("NIJAM",W_),("GUARANTEE LEDU",O)], 1.10),
 ("stills/s01_desk_point.jpg", [("PLAN STEP 1",W_),("USEFUL LONG VIDEOS",G)], 1.12),
 ("stills/v_explain.jpg", [("8–20 MINUTES",W_),("LONG VIDEOS CHEYYANDI",G)], 1.10),
 ("stills/s01_desk_point.jpg", [("TOPIC KI",W_),("PROBLEM → SOLUTION",C)], 1.12),
 ("stills/s04_stage_point.jpg", [("TITLE + THUMBNAIL",W_),("SOLUTION KANIPINCHALI",Y)], 1.12),
 ("stills/v_thumbsup.jpg", [("VIEWER UNTATAM",W_),("WATCH TIME PERUGUTHUNDI",G)], 1.10),
 ("stills/v_shocked.jpg", [("GURTHU PETTUKONDI",W_),("SHORTS = 0 HOURS",R)], 1.12),
 ("boards/board_playlist.jpg", [("STEP 2",W_),("PLAYLISTS CREATE CHEYYANDI",C)], 1.02),
 ("boards/board_playlist.jpg", [("OKA TOPIC",W_),("OKKA PLAYLIST LO",C)], 1.02),
 ("boards/board_playlist.jpg", [("END SCREEN",W_),("NEXT VIDEO PETTANDI",C)], 1.03),
 ("boards/board_playlist.jpg", [("2–3 VIDEOS",W_),("TIME PERUGUTHUNDI",G)], 1.03),
 ("stills/v_point.jpg", [("CHANNEL HOME",W_),("PLAYLIST PIN CHEYYANDI",Y)], 1.12),
 ("boards/board_live.jpg", [("STEP 3",W_),("WEEKLY LIVE",C)], 1.02),
 ("boards/board_live.jpg", [("PUBLIC LIVE",W_),("COUNT AVUTHAYI",G)], 1.02),
 ("boards/board_live.jpg", [("REPLAY",W_),("PUBLIC GA UNCHANDI",G)], 1.03),
 ("stills/v_explain.jpg", [("LIVE LO",W_),("QUESTIONS = RETENTION",Y)], 1.10),
 ("boards/board_analytics.jpg", [("STEP 4",W_),("STUDIO ANALYTICS",C)], 1.02),
 ("boards/board_analytics.jpg", [("CTR",W_),("CLICKS CHUDANDI",C)], 1.02),
 ("boards/board_analytics.jpg", [("RETENTION",W_),("EKUVA SEPU CHUSTHARU",G)], 1.03),
 ("boards/board_analytics.jpg", [("CLICKS RAKAPOTHE",W_),("TITLE / THUMBNAIL MARCHANDI",O)], 1.03),
 ("stills/v_point.jpg", [("HOOK STRONG",W_),("START LONE CHEYYANDI",Y)], 1.12),
 ("stills/s01_desk_point.jpg", [("SHORTS → LONG",W_),("RELATED LINK PETTANDI",G)], 1.12),
 ("boards/board_mistakes.jpg", [("MISTAKES",W_),("THAPPULU CHUDDAM",R)], 1.02),
 ("boards/board_mistakes.jpg", [("SUB4SUB",W_),("CHEYYAKANDI!",R)], 1.02),
 ("boards/board_mistakes.jpg", [("HOURS KONADAM",W_),("CHAALA RISK!",R)], 1.03),
 ("boards/board_mistakes.jpg", [("OWN VIDEO LOOP",W_),("PENCHAVADDU!",R)], 1.03),
 ("stills/v_worried.jpg", [("VIOLATIONS",W_),("REJECT AVUTHUNDI",R)], 1.12),
 ("boards/board_apply.jpg", [("APPLY STEPS",W_),("EARN TAB KI VELLANDI",G)], 1.02),
 ("boards/board_apply.jpg", [("WAIT CHEYYAKANDI",W_),("JAN 31 VARAKU KADHU",O)], 1.02),
 ("boards/board_apply.jpg", [("TERMS + ADSENSE",W_),("CHECK CHEYYANDI",C)], 1.03),
 ("boards/board_apply.jpg", [("REVIEW",W_),("~1 MONTH PADUTHUNDI",Y)], 1.03),
 ("stills/v_scratch.jpg", [("PENDING APPLICATIONS?",W_),("OFFICIAL GA CLEAR LEDU",O)], 1.10),
 ("stills/v_thumbsup.jpg", [("SAFE WAY",W_),("EARLY GA APPLY CHEYYANDI",G)], 1.10),
 ("stills/v_point.jpg", [("COMMENT CHEYYANDI",W_),("MEE WATCH HOURS ENNA?",Y)], 1.12),
 ("stills/v_point.jpg", [("NEXT VIDEO",W_),("FOLLOW TECHVETA!",Y)], 1.12),
]

ELEMENTS = {
 1: [(0.3, {"type": "question", "size": 170, "x": 1700, "y": 320, "in": "pop", "bob": True}),
     (0.9, counter(8000, "WATCH HOURS", 1420, 560, color=(255,43,43), size=104))],
 2: [(0.3, pill("4000 → 8000 DOUBLE!", 1420, 430, RED_BG, size=52))],
 3: [(0.3, counter(1000, "SUBSCRIBERS", 1420, 430, color=(255,196,0), size=100))],
 4: [(0.3, pill("TWIST!", 1420, 430, BLUE_BG, size=56)),
     (1.1, pill("JAN 31 LOPU APPLY = OLD RULE", 1420, 600, AMBER_BG, DARK_FG, size=44))],
 5: [(0.3, counter(35, "DAYS LEFT", 1420, 430, color=(255,196,0), size=100, suffix=""))],
 6: [(0.2, {"type": "checklist", "items": ["GAP LEKKA", "DAILY PLAN", "APPLY STEPS"], "x": 1420, "y": 560, "w": 800, "size": 44, "delay": 0.0, "stagger": 0.6, "in": "fade"})],
 10: [(0.3, {"type": "x", "size": 170, "x": 1290, "y": 430, "in": "pop"}),
      (0.3, pill("DOUBLE!", 1560, 430, RED_BG, size=56))],
 13: [(0.3, pill("YPP STATUS SAFE", 1420, 430, GREEN_BG, size=52))],
 18: [(0.3, counter(1000, "GAP HOURS", 1420, 430, size=100))],
 19: [(0.3, counter(29, "HOURS / DAY", 1420, 430, color=(43,217,107), size=100))],
 20: [(0.3, counter(14, "HOURS / DAY", 1420, 430, color=(41,182,246), size=100))],
 21: [(0.3, counter(114, "HOURS / DAY!", 1420, 430, color=(255,43,43), size=104)),
      (1.6, pill("REALITY CHECK", 1420, 650, RED_BG, size=52))],
 24: [(0.3, pill("8–20 MIN VIDEOS", 1420, 430, GREEN_BG, size=52))],
 27: [(0.3, bar(80, "WATCH TIME PERUGUTHUNDI", 1420, 500, count_dur=1.6))],
 28: [(0.3, {"type": "x", "size": 180, "x": 1290, "y": 500, "in": "pop"}),
      (0.3, pill("SHORTS FEED = 0 HRS", 1540, 500, RED_BG, size=46))],
 31: [(0.3, {"type": "arrow", "size": 120, "x": 1420, "y": 430, "angle": 30, "in": "pop", "bob": True}),
      (0.9, pill("NEXT VIDEO CLICK", 1420, 620, BLUE_BG, size=52))],
 34: [(0.3, pill("WEEKLY LIVE", 1420, 430, RED_BG, size=56))],
 38: [(0.3, bar(60, "CTR — CLICKS", 1420, 420, color=(41,182,246), count_dur=1.5)),
      (1.8, bar(85, "RETENTION", 1420, 650, color=(43,217,107), count_dur=1.5))],
 43: [(0.3, {"type": "arrow", "size": 120, "x": 1420, "y": 430, "angle": 25, "in": "pop", "bob": True}),
      (0.9, pill("RELATED VIDEO LINK", 1420, 620, GREEN_BG, size=48))],
 44: [(0.3, {"type": "x", "size": 180, "x": 1420, "y": 430, "in": "pop"})],
 48: [(0.3, pill("REJECT RISK!", 1420, 430, RED_BG, size=56))],
 49: [(0.2, {"type": "checklist", "items": ["EARN TAB", "TERMS ACCEPT", "ADSENSE CHECK"], "x": 1420, "y": 560, "w": 800, "size": 44, "delay": 0.0, "stagger": 0.6, "in": "fade"})],
 52: [(0.3, counter(30, "DAYS REVIEW ~", 1420, 430, suffix=" DAYS", color=(255,196,0), size=96))],
 54: [(0.3, pill("EARLY APPLY = SAFE", 1420, 430, GREEN_BG, size=52))],
 55: [(0.4, {"type": "arrow", "size": 130, "x": 1520, "y": 330, "angle": 25, "in": "pop", "bob": True}),
      (0.6, pill("COMMENT CHEYYANDI", 1420, 560, RED_BG, size=54))],
 56: [(0.4, pill("FOLLOW TECHVETA", 1420, 500, BLUE_BG, size=56))],
}

SFX_AT_LINE = {
 1: ("pops/pop-large-in.wav", -12), 5: ("data/data-number-land.wav", -12),
 10: ("cinematic-hits/cinematic-slam-big.wav", -14), 21: ("notifications/notification-attention-clear.wav", -13),
 28: ("notifications/notification-error-clear.wav", -12), 34: ("notifications/notification-success-chime.wav", -13),
 44: ("cinematic-hits/cinematic-slam-big.wav", -12), 49: ("interface/click-button-medium.wav", -14),
 56: ("pops/pop-large-in.wav", -12),
}
SFX_EXTRA = [
 (1, 0.3, "pops/pop-medium-in.wav", -13), (1, 0.9, "data/data-countup-medium.wav", -14),
 (2, 0.3, "pops/pop-medium-in.wav", -13), (3, 0.3, "data/data-countup-medium.wav", -14),
 (4, 0.3, "pops/pop-medium-in.wav", -13), (4, 1.1, "notifications/notification-success-ding-ding.wav", -14),
 (5, 0.3, "data/data-countup-medium.wav", -14), (6, 0.2, "data/data-tick.wav", -15),
 (6, 0.8, "data/data-tick.wav", -15), (6, 1.4, "data/data-tick.wav", -15),
 (10, 0.3, "notifications/notification-error-clear.wav", -13), (13, 0.3, "notifications/notification-success-clear.wav", -13),
 (18, 0.3, "data/data-countup-medium.wav", -14), (19, 0.3, "data/data-countup-medium.wav", -14),
 (20, 0.3, "data/data-countup-medium.wav", -14), (21, 0.3, "data/data-countup-long.wav", -14),
 (21, 1.6, "notifications/notification-error-soft.wav", -14), (24, 0.3, "pops/pop-medium-in.wav", -13),
 (27, 0.3, "data/data-countup-long.wav", -14), (28, 0.3, "notifications/notification-error-clear.wav", -13),
 (31, 0.3, "whooshes/whoosh-fast-medium.wav", -16), (31, 0.9, "interface/click-button-medium.wav", -14),
 (34, 0.3, "pops/pop-medium-in.wav", -13), (38, 0.3, "data/data-countup-medium.wav", -14),
 (38, 1.8, "data/data-countup-short.wav", -14), (43, 0.3, "whooshes/whoosh-fast-medium.wav", -16),
 (44, 0.3, "notifications/notification-error-clear.wav", -12), (48, 0.3, "notifications/notification-error-soft.wav", -14),
 (49, 0.2, "data/data-tick.wav", -15), (49, 0.8, "data/data-tick.wav", -15), (49, 1.4, "data/data-tick.wav", -15),
 (52, 0.3, "data/data-countup-medium.wav", -14), (54, 0.3, "notifications/notification-success-ding-ding.wav", -13),
 (55, 0.6, "pops/pop-medium-in.wav", -13), (56, 0.4, "notifications/notification-success-pluck.wav", -13),
]

def wav_dur(p):
    with wave.open(str(p)) as w:
        return w.getnframes() / w.getframerate()

def prep_landscape(rel):
    """Portrait stills -> 1920x1080 holder (blurred bg, subject right). Cached."""
    src = ROOT / rel
    if not rel.startswith("stills/v_"):
        return rel
    outdir = ROOT / "stills16"; outdir.mkdir(exist_ok=True)
    out = outdir / src.name
    if out.exists():
        return f"stills16/{src.name}"
    im = Image.open(src).convert("RGB")
    bg = im.resize((1920,1080), Image.LANCZOS)
    # fill-crop background then blur+darken
    scale = max(1920/im.width, 1080/im.height)
    big = im.resize((round(im.width*scale), round(im.height*scale)), Image.LANCZOS)
    x0 = (big.width-1920)//2; y0 = (big.height-1080)//2
    bg = big.crop((x0,y0,x0+1920,y0+1080)).filter(ImageFilter.GaussianBlur(18))
    bg = bg.point(lambda v: int(v*0.55))
    fg_h = 1080
    fg = im.resize((round(im.width*fg_h/im.height), fg_h), Image.LANCZOS)
    bg.paste(fg, (1920-fg.width-40, 0))
    bg.save(out, quality=90)
    return f"stills16/{src.name}"

def assemble_vo(part_paths):
    out = ROOT / "vo" / "vo.wav"
    sil = ROOT / "vo" / "_gap.wav"
    with wave.open(str(sil), "wb") as s:
        s.setnchannels(2); s.setsampwidth(2); s.setframerate(48000)
        s.writeframes(b"\x00\x00\x00\x00" * int(48000 * GAP))
    ins = []
    for p in part_paths[:-1]:
        ins += ["-i", str(p), "-i", str(sil)]
    ins += ["-i", str(part_paths[-1])]
    graph = "".join(f"[{i}:a]aresample=48000,aformat=channel_layouts=stereo[a{i}];" for i in range(len(ins)//2))
    graph += "".join(f"[a{i}]" for i in range(len(ins)//2)) + f"concat=n={len(ins)//2}:v=0:a=1[out]"
    subprocess.run(["/tmp/video-bin/ffmpeg", "-v", "error", "-y", *ins, "-filter_complex", graph,
                    "-map", "[out]", "-ar", "48000", str(out)], check=True)
    sil.unlink(missing_ok=True)
    return out

def ensure_bed(total):
    src = REPO / "assets/sfx/sfx-kit/sounds/shimmers/shimmer-long-soft.wav"
    out = ROOT / "vo" / "bed.wav"
    subprocess.run(["/tmp/video-bin/ffmpeg", "-v", "error", "-y", "-stream_loop", "-1", "-i", str(src),
                    "-t", f"{total:.2f}", "-ar", "48000", str(out)], check=True)
    return out

def main():
    texts = [l.strip() for l in (ROOT / "vo" / "script.txt").read_text(encoding="utf-8").splitlines() if l.strip()]
    assert len(texts) == 56 and len(LINES) == 56, (len(texts), len(LINES))
    clean_dir = ROOT / "vo" / "clean"; clean_dir.mkdir(exist_ok=True)
    line_files = []
    for i in range(1, 57):
        src = ROOT / "vo" / f"line{i:02d}.wav"; out = clean_dir / f"line{i:02d}.wav"
        if not src.exists():
            raise SystemExit(f"Missing VO line: {src}")
        if not out.exists():
            fix_audio.clean_line(src, out)
        line_files.append(out)
    assemble_vo(line_files)
    total = sum(wav_dur(p) for p in line_files) + GAP * 55
    ensure_bed(total)
    timings, shots, overlays, sfx = [], [], [], []
    cur = 0.0
    for i in range(56):
        n = i + 1
        d = wav_dur(line_files[i]); seg = d + (GAP if i < 55 else 0.0)
        src_rel = prep_landscape(LINES[i][0])
        shot = {"src": src_rel, "dur": round(seg, 3), "zoom": 1.0, "zoom_to": LINES[i][2]}
        if src_rel.startswith("stills"):
            shot["fx"] = 0.62; shot["fy"] = 0.42
        shots.append(shot)
        tend = round(cur + seg, 3)
        overlays.append({"type": "toptitle",
                         "lines": [{"text": tx, "color": col} for tx, col in LINES[i][1]],
                         "t0": round(cur, 3), "t1": tend, "x": 56, "y": 108,
                         "size": 58, "anchor": "left", "in": "slide"})
        for delay, spec_o in ELEMENTS.get(n, []):
            o = dict(spec_o); o["t0"] = round(cur + delay, 3); o["t1"] = tend
            overlays.append(o)
        if n in SFX_AT_LINE:
            rel, db = SFX_AT_LINE[n]
            sfx.append({"file": SFX_ROOT + rel, "t": round(cur, 3), "db": db})
        timings.append({"line": n, "text": texts[n-1], "src": LINES[n-1][0],
                        "t0": round(cur, 3), "t1": round(cur + d, 3)})
        cur += seg
    L = {x["line"]: x for x in timings}
    for (ln, off, rel, db) in SFX_EXTRA:
        sfx.append({"file": SFX_ROOT + rel, "t": round(L[ln]["t0"] + off, 3), "db": db})
    for x in timings[:-1]:
        if x["line"] not in SFX_AT_LINE:
            sfx.append({"file": SFX_ROOT + "whooshes/whoosh-fast-soft.wav", "t": x["t1"], "db": -19})
    sfx.append({"file": "vo/bed.wav", "t": 0.0, "db": -32})
    cfg = {"out": "final.mp4", "W": 1920, "H": 1080, "fps": 30,
           "captions": [], "shots": shots, "overlays": overlays,
           "audio": {"vo": "vo/vo.wav", "vo_offset": 0, "sfx": sorted(sfx, key=lambda s: s["t"])}}
    (ROOT / "edit.json").write_text(json.dumps(cfg, ensure_ascii=False, indent=1), encoding="utf-8")
    (ROOT / "timings.json").write_text(json.dumps({"total": round(total, 3), "lines": timings}, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"total {total:.2f}s ({total/60:.2f} min) | shots {len(shots)} | overlays {len(overlays)} | sfx {len(sfx)}")
    for x in timings:
        print(f'L{x["line"]:02d} {x["t0"]:7.2f}-{x["t1"]:7.2f}  {x["src"]}')

if __name__ == "__main__":
    main()
