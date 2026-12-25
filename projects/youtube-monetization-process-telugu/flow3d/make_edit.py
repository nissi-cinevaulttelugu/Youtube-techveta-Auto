"""Build edit.json/timings.json for the 16:9 monetization video — v3 motion graphics.

VO: per-line files vo/line01.wav..line25.wav (v2 natural clone, speed 0.85) when
present, else legacy vo/part1..7.wav with text-length proportional line timing.
Parts/lines joined with GAP silence; same GAP is in vo.wav so picture/sound sync.

v3 (user feedback: motion graphics/SFX/elements were not working properly):
- toptitle overlays slide in (in:"slide") instead of static cut.
- Topic-fit animated elements per line (kit dynamic types): count-up counters,
  progress bars, ticking checklist, popping pills, bobbing arrows, big X.
- Element-matched SFX from assets/sfx (pops on pill pops, ticks on checklist
  items, count-up sounds on counters, ding on checks, coins on payment,
  slam+error on the warning, whooshes on shot changes).
- Boards regenerated clean (boards/*.jpg, no stray icon artifacts).
Run from anywhere: python3 make_edit.py
"""
import json, subprocess, wave
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO = ROOT.parents[2]
GAP = 0.35
PART_OF_LINE = [0,0,0, 1,1,1, 2,2,2, 3,3,3,3, 4,4,4,4,4, 5,5,5,5, 6,6,6]
# line -> (src, title lines [(text,color)], zoom_to)
W = [255,255,255]; Y=[255,196,0]; G=[43,217,107]; C=[41,182,246]; R=[255,43,43]
LINES = [
 ("stills/s01_desk_point.jpg", [("YOUTUBE NUNDI MONEY?",W),("MONETIZATION PROCESS",Y)], 1.12),
 ("stills/s02_stage_neutral.jpg", [("MONETIZATION ANTE?",W)], 1.12),
 ("stills/s04_stage_point.jpg", [("YOUTUBE PARTNER PROGRAM",W)], 1.12),
 ("boards/board_matrix.jpg", [("STEP 1: ELIGIBILITY",W),("RENDU LEVELS",C)], 1.02),
 ("stills/s03_stage_thumbsup.jpg", [("LEVEL 1: EXPANDED",W),("FAN FUNDING ONLY",G)], 1.12),
 ("stills/s03_stage_thumbsup.jpg", [("MEMBERSHIPS + SUPER THANKS",G)], 1.12),
 ("stills/s04_stage_point.jpg", [("LEVEL 2: AD REVENUE",Y)], 1.12),
 ("stills/s04_stage_point.jpg", [("WATCH HOURS RULE",W)], 1.12),
 ("stills/s02_stage_neutral.jpg", [("CONDITIONS / CHECKLIST",W),("PAKKA UNDALI",C)], 1.12),
 ("stills/s02_stage_neutral.jpg", [("NO ACTIVE STRIKES",R)], 1.12),
 ("stills/s03_stage_thumbsup.jpg", [("2-STEP VERIFICATION ON",G)], 1.12),
 ("stills/s04_stage_point.jpg", [("ADSENSE ACCOUNT",W)], 1.12),
 ("boards/board_timeline.jpg", [("STEP 2: APPLY PROCESS",W),("STEP BY STEP",C)], 1.02),
 ("stills/s02_stage_neutral.jpg", [("YOUTUBE STUDIO -> EARN",W)], 1.12),
 ("boards/board_timeline.jpg", [("APPLY NOW + BASE TERMS",W)], 1.02),
 ("boards/board_timeline.jpg", [("ADSENSE LINK CHEYYANDI",W)], 1.02),
 ("stills/s04_stage_point.jpg", [("CHANNEL REVIEW",Y)], 1.12),
 ("stills/s02_stage_neutral.jpg", [("DECISION ~1 MONTH",W)], 1.12),
 ("stills/s04_stage_point.jpg", [("55% LONG-FORM ADS",G)], 1.12),
 ("stills/s02_stage_neutral.jpg", [("45% SHORTS • 70% FAN FUNDING",G)], 1.12),
 ("stills/s02_stage_neutral.jpg", [("EARNINGS: 7-12TH",W)], 1.12),
 ("stills/s03_stage_thumbsup.jpg", [("PAYMENT: 21-26TH",G)], 1.12),
 ("stills/s02_stage_neutral.jpg", [("WARNING",R),("REUSED CONTENT",R)], 1.12),
 ("stills/s04_stage_point.jpg", [("UPDATE: FEBRUARY 2027",Y)], 1.12),
 ("stills/s01_desk_point.jpg", [("COMMENT CHEYYANDI",Y)], 1.12),
]
GREEN_BG=[22,163,74]; AMBER_BG=[245,158,11]; BLUE_BG=[2,132,199]; RED_BG=[220,38,38]; DARK_FG=[26,26,26]
# Per-line animated elements: (delay_s, overlay dict without t0/t1). x/y are sprite centers (1920x1080).
def pill(text, x, y, bg, fg=None, size=54):
    o = {"type": "pill", "text": text, "x": x, "y": y, "size": size, "bg": bg, "in": "pop"}
    if fg: o["fg"] = fg
    return o
def counter(to, label, x, y, suffix="", color=(255,255,255), size=112, delay=0.0, count_dur=1.3):
    return {"type": "counter", "to": to, "label": label, "suffix": suffix, "color": list(color),
            "size": size, "x": x, "y": y, "delay": delay, "count_dur": count_dur, "in": "fade"}
def bar(pct, label, x, y, color=(43,217,107), w=760, fixed_text=None, delay=0.0, count_dur=1.5, size=46):
    o = {"type": "bar", "pct": pct, "label": label, "color": list(color), "w": w, "x": x, "y": y,
         "delay": delay, "count_dur": count_dur, "size": size, "in": "fade"}
    if fixed_text is not None:
        o["value_mode"] = "fixed_always"; o["fixed_text"] = fixed_text
    return o
ELEMENTS = {
 1: [(0.3, {"type": "question", "size": 175, "x": 1650, "y": 330, "in": "pop", "bob": True}),
     (0.9, {"type": "arrow", "size": 130, "x": 1450, "y": 560, "angle": 30, "in": "pop", "bob": True})],
 2: [(0.4, pill("VIDEO PAINA ADS", 1420, 470, RED_BG)),
     (1.1, pill("REVENUE SHARE", 1420, 600, AMBER_BG, DARK_FG))],
 3: [(0.2, pill("1. ELIGIBILITY", 1420, 330, BLUE_BG)),
     (1.0, pill("2. APPLY", 1420, 465, AMBER_BG, DARK_FG)),
     (1.8, pill("3. EARN", 1420, 600, GREEN_BG))],
 4: [(0.4, pill("LEVEL 1: EXPANDED", 500, 950, GREEN_BG, size=50)),
     (1.3, pill("LEVEL 2: FULL", 1420, 950, AMBER_BG, DARK_FG, size=50))],
 5: [(0.2, counter(500, "SUBSCRIBERS", 1420, 250, size=96, count_dur=1.2)),
     (1.5, bar(100, "WATCH HOURS", 1420, 500, color=(43,217,107), fixed_text="3,000 HRS", delay=0.0, count_dur=1.4)),
     (3.0, counter(3, "MILLION SHORTS VIEWS", 1420, 740, suffix="M", size=96, count_dur=1.2)),
     (4.3, pill("3 UPLOADS / 90 DAYS", 1420, 940, BLUE_BG, size=46))],
 6: [(0.3, pill("MEMBERSHIPS", 1420, 330, GREEN_BG)),
     (1.1, pill("SUPER THANKS", 1420, 465, AMBER_BG, DARK_FG)),
     (1.9, pill("SUPER CHAT", 1420, 600, BLUE_BG))],
 7: [(0.2, counter(1000, "SUBSCRIBERS", 1420, 250, color=(255,196,0), size=96, count_dur=1.2)),
     (1.5, bar(100, "WATCH HOURS", 1420, 500, color=(255,196,0), fixed_text="4,000 HRS", count_dur=1.4)),
     (3.0, counter(10, "MILLION SHORTS VIEWS", 1420, 740, suffix="M", color=(255,196,0), size=96, count_dur=1.2))],
 8: [(0.2, bar(100, "LONG-FORM WATCH HOURS", 1420, 380, color=(43,217,107), fixed_text="COUNT AVUTHAYI", count_dur=1.4)),
     (1.6, {"type": "x", "size": 150, "x": 1290, "y": 700, "in": "pop"}),
     (1.6, pill("SHORTS FEED = 0 HRS", 1520, 700, RED_BG, size=48))],
 9: [(0.2, {"type": "checklist", "items": ["POLICIES FOLLOW AVVALI", "NO ACTIVE STRIKES", "2-STEP VERIFICATION ON", "ADSENSE ACCOUNT LINKED"],
           "x": 1400, "y": 560, "w": 880, "size": 42, "delay": 0.0, "stagger": 0.6, "in": "fade"})],
 10: [(0.3, {"type": "x", "size": 190, "x": 1420, "y": 430, "in": "pop"}),
      (0.9, pill("NO ACTIVE STRIKES", 1420, 700, RED_BG, size=56))],
 11: [(0.3, pill("2-STEP ON CHEYYANDI", 1420, 470, GREEN_BG, size=56))],
 12: [(0.3, pill("ADSENSE ACCOUNT", 1420, 430, BLUE_BG, size=56)),
      (1.1, pill("STUDIO LONE CREATE", 1420, 580, AMBER_BG, DARK_FG, size=50))],
 13: [(0.3, pill("1 APPLY", 330, 950, BLUE_BG, size=44)),
      (0.8, pill("2 REVIEW", 830, 950, AMBER_BG, DARK_FG, size=44)),
      (1.4, pill("3 APPROVE", 1330, 950, GREEN_BG, size=44)),
      (2.0, pill("4 EARN", 1720, 950, RED_BG, size=44))],
 14: [(0.4, pill("STUDIO -> EARN", 1420, 470, BLUE_BG, size=56)),
      (1.1, {"type": "arrow", "size": 120, "x": 1250, "y": 620, "angle": 35, "in": "pop", "bob": True})],
 15: [(0.4, pill("APPLY NOW", 960, 920, GREEN_BG, size=64))],
 16: [(0.4, pill("ADSENSE LINK CHEYYANDI", 960, 920, BLUE_BG, size=58))],
 17: [(0.2, pill("VIDEOS", 1420, 300, BLUE_BG, size=50)),
      (0.9, pill("TITLES", 1420, 430, AMBER_BG, DARK_FG, size=50)),
      (1.6, pill("THUMBNAILS", 1420, 560, GREEN_BG, size=50)),
      (2.3, pill("DESCRIPTION", 1420, 690, RED_BG, size=50))],
 18: [(0.3, counter(30, "DAYS LO DECISION ~", 1420, 430, suffix=" DAYS", count_dur=1.4)),
      (1.9, bar(100, "REVIEW TIME", 1420, 720, color=(41,182,246), fixed_text="~1 MONTH", count_dur=1.4))],
 19: [(0.3, bar(55, "LONG-FORM ADS - MEE SHARE", 1420, 560, color=(43,217,107), w=820, count_dur=1.8, size=50))],
 20: [(0.3, bar(45, "SHORTS CREATOR POOL", 1420, 420, color=(255,196,0), w=820, count_dur=1.8, size=50)),
      (1.6, bar(70, "MEMBERSHIPS / SUPER THANKS", 1420, 710, color=(43,217,107), w=820, count_dur=1.8, size=50))],
 21: [(0.3, pill("EARNINGS: 7th - 12th", 1420, 430, AMBER_BG, DARK_FG, size=54)),
      (1.2, pill("ADSENSE LO KANIPISTHAYI", 1420, 570, BLUE_BG, size=48))],
 22: [(0.3, pill("PAYMENT: 21st - 26th", 1420, 430, GREEN_BG, size=54)),
      (1.2, pill("MEE BANK ACCOUNT KI", 1420, 570, BLUE_BG, size=48))],
 23: [(0.3, {"type": "x", "size": 200, "x": 1420, "y": 400, "in": "pop"}),
      (0.9, pill("REUSED CONTENT = REJECT", 1420, 680, RED_BG, size=54))],
 24: [(0.3, bar(50, "IPPUDA: WATCH HOURS", 1420, 340, color=(41,182,246), fixed_text="4,000 HRS", count_dur=1.4)),
      (1.7, bar(100, "FEB 2027 NUNDI", 1420, 600, color=(255,196,0), fixed_text="8,000 HRS", count_dur=1.4)),
      (3.0, pill("KOTHA APPLICANTS KI", 1420, 800, AMBER_BG, DARK_FG, size=48))],
 25: [(0.4, {"type": "arrow", "size": 130, "x": 1520, "y": 310, "angle": 25, "in": "pop", "bob": True}),
      (0.6, pill("COMMENT CHEYYANDI", 1420, 560, RED_BG, size=54)),
      (1.5, pill("FOLLOW CHEYYANDI", 1420, 690, BLUE_BG, size=54))],
}
SFX_AT_LINE = {
 1: ("pops/pop-large-in.wav", -12),
 4: ("data/data-chart-reveal.wav", -12),
 5: ("data/data-number-land.wav", -12),
 6: ("notifications/notification-success-chime.wav", -13),
 7: ("cinematic-hits/cinematic-slam-big.wav", -14),
 9: ("data/data-tick.wav", -14),
 11: ("notifications/notification-success-clear.wav", -13),
 15: ("interface/click-button-medium.wav", -14),
 16: ("interface/click-button-soft.wav", -14),
 18: ("data/data-progress-short.wav", -13),
 19: ("data/data-number-land.wav", -12),
 20: ("money/money-coins-pour.wav", -14),
 21: ("money/money-card-tap.wav", -14),
 22: ("money/money-register.wav", -13),
 23: ("cinematic-hits/cinematic-slam-big.wav", -12),
 24: ("notifications/notification-attention-clear.wav", -13),
 25: ("pops/pop-large-in.wav", -12),
}
# element-matched SFX: (line, offset_s, file, db) — timed to the element pop/tick/count start
SFX_EXTRA = [
 (1, 0.3, "pops/pop-medium-in.wav", -13), (1, 0.9, "whooshes/whoosh-fast-soft.wav", -16),
 (2, 0.4, "pops/pop-medium-in.wav", -13), (2, 1.1, "pops/pop-small-in.wav", -13),
 (3, 0.2, "pops/pop-medium-in.wav", -13), (3, 1.0, "pops/pop-medium-in.wav", -13), (3, 1.8, "notifications/notification-success-pluck.wav", -14),
 (4, 0.4, "pops/pop-medium-in.wav", -13), (4, 1.3, "pops/pop-medium-in.wav", -13),
 (5, 0.2, "data/data-countup-medium.wav", -14), (5, 1.5, "data/data-countup-short.wav", -14), (5, 3.0, "data/data-countup-medium.wav", -14), (5, 4.3, "pops/pop-small-in.wav", -13),
 (6, 0.3, "pops/pop-medium-in.wav", -13), (6, 1.1, "pops/pop-medium-in.wav", -13), (6, 1.9, "notifications/notification-success-ding-ding.wav", -14),
 (7, 0.2, "data/data-countup-medium.wav", -14), (7, 1.5, "data/data-countup-short.wav", -14), (7, 3.0, "data/data-countup-medium.wav", -14),
 (8, 0.2, "data/data-countup-medium.wav", -14), (8, 1.6, "notifications/notification-error-clear.wav", -13),
 (9, 0.2, "writing-and-drawing/writing-marker-tick.wav", -16), (9, 0.8, "writing-and-drawing/writing-marker-tick.wav", -16),
 (9, 1.4, "writing-and-drawing/writing-marker-tick.wav", -16), (9, 2.0, "writing-and-drawing/writing-marker-tick.wav", -16),
 (9, 2.7, "notifications/notification-success-clear.wav", -14),
 (10, 0.3, "notifications/notification-error-soft.wav", -14), (10, 0.9, "pops/pop-medium-in.wav", -13),
 (11, 0.3, "notifications/notification-success-ding-ding.wav", -13),
 (12, 0.3, "interface/click-button-medium.wav", -14), (12, 1.1, "interface/click-button-soft.wav", -14),
 (13, 0.3, "interface/click-tap-firm.wav", -14), (13, 0.8, "interface/click-tap-firm.wav", -14), (13, 1.4, "interface/click-tap-firm.wav", -14), (13, 2.0, "notifications/notification-success-pluck.wav", -13),
 (14, 0.4, "interface/click-button-firm.wav", -14), (14, 1.1, "whooshes/whoosh-fast-medium.wav", -16),
 (15, 0.4, "interface/click-clap-firm.wav", -13),
 (16, 0.4, "interface/click-button-medium.wav", -14),
 (17, 0.2, "data/data-tick.wav", -15), (17, 0.9, "data/data-tick.wav", -15), (17, 1.6, "data/data-tick.wav", -15), (17, 2.3, "data/data-tick.wav", -15),
 (18, 0.3, "data/data-countup-medium.wav", -14), (18, 1.9, "data/data-progress-short.wav", -14),
 (19, 0.3, "data/data-countup-long.wav", -14), (19, 2.1, "tones/tone-ding-mid.wav", -15),
 (20, 0.3, "data/data-countup-long.wav", -14), (20, 1.6, "data/data-countup-long.wav", -14), (20, 3.4, "money/money-coin-drop.wav", -15),
 (21, 0.3, "money/money-card-tap.wav", -14), (21, 1.2, "pops/pop-small-in.wav", -14),
 (22, 0.3, "money/money-coin-stack.wav", -14), (22, 1.2, "pops/pop-small-in.wav", -14), (22, 2.0, "money/money-coins-pour.wav", -15),
 (23, 0.9, "notifications/notification-error-clear.wav", -12),
 (24, 0.3, "data/data-countup-medium.wav", -14), (24, 1.7, "data/data-countup-medium.wav", -14), (24, 3.0, "pops/pop-medium-in.wav", -13),
 (25, 0.6, "pops/pop-medium-in.wav", -13), (25, 1.5, "notifications/notification-success-pluck.wav", -13),
]
SFX_ROOT = "../../../assets/sfx/sfx-kit/sounds/"

def wav_dur(p):
    with wave.open(str(p)) as w:
        return w.getnframes() / w.getframerate()

def assemble_vo(part_paths):
    """Join VO parts/lines with GAP silence -> vo/vo.wav (same timing as line_timings)."""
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

def main():
    texts = [l.strip() for l in (ROOT / "vo" / "script.txt").read_text(encoding="utf-8").splitlines() if l.strip()]
    assert len(texts) == 25 and len(LINES) == 25 and len(PART_OF_LINE) == 25, (len(texts), len(LINES))
    line_files = [ROOT / "vo" / f"line{i:02d}.wav" for i in range(1, 26)]
    line_mode = all(p.exists() for p in line_files)
    timings = []
    if line_mode:
        # v2/v3 per-line VO: exact line durations, GAP of silence after each line
        assemble_vo(line_files)
        cur = 0.0
        for i, p in enumerate(line_files):
            d = wav_dur(p)
            timings.append({"line": i+1, "text": texts[i], "src": LINES[i][0],
                            "t0": round(cur,3), "t1": round(cur+d,3)})
            cur += d + (GAP if i < 24 else 0.0)
        total = cur
    else:
        parts = [ROOT / "vo" / f"part{i}.wav" for i in range(1, 8)]
        missing = [str(p) for p in parts if not p.exists()]
        if missing:
            raise SystemExit(f"Missing VO parts/lines: {missing}")
        assemble_vo(parts)
        part_durs = [wav_dur(p) for p in parts]
        starts, t = [], 0.0
        for i, d in enumerate(part_durs):
            starts.append(t); t += d + (GAP if i < len(parts) - 1 else 0.0)
        total = t
        for part in range(7):
            idx = [i for i, p in enumerate(PART_OF_LINE) if p == part]
            weights = [max(10, len(texts[i])) for i in idx]
            cur = starts[part]
            for i, wt in zip(idx, weights):
                d = part_durs[part] * wt / sum(weights)
                timings.append({"line": i+1, "text": texts[i], "src": LINES[i][0],
                                "t0": round(cur,3), "t1": round(cur+d,3)})
                cur += d
    L = {x["line"]: x for x in timings}
    shots, overlays, sfx = [], [], []
    def sfx_ref(rel): return {"file": SFX_ROOT + rel}
    for x in timings:
        n = x["line"]; i = n - 1
        is_part_end = PART_OF_LINE[i] != 7 and (i == 24 or PART_OF_LINE[i+1] != PART_OF_LINE[i])
        ext = GAP if (line_mode and i < 24) or (not line_mode and is_part_end) else 0.0
        d = round((x["t1"]-x["t0"]) + ext, 3)
        shot = {"src": x["src"], "dur": d, "zoom": 1.0, "zoom_to": LINES[i][2]}
        if x["src"].startswith("stills/"):
            shot["fx"] = 0.28; shot["fy"] = 0.42  # subject right/down, titles clear the face
        shots.append(shot)
        title_lines = [{"text": tx, "color": col} for tx, col in LINES[i][1]]
        tend = round(x["t0"]+d,3)
        overlays.append({"type": "toptitle", "lines": title_lines,
                         "t0": x["t0"], "t1": tend, "x": 56, "y": 108,
                         "size": 58, "anchor": "left", "in": "slide"})
        # topic-fit animated elements for this line (delays relative to line start)
        for delay, spec in ELEMENTS.get(n, []):
            o = dict(spec)
            o["t0"] = round(x["t0"] + delay, 3); o["t1"] = tend
            # dynamic sprites read their own 'delay' internally for count/tick progress
            overlays.append(o)
        if n in SFX_AT_LINE:
            rel, db = SFX_AT_LINE[n]
            sfx.append({**sfx_ref(rel), "t": x["t0"], "db": db})
    for (ln, off, rel, db) in SFX_EXTRA:
        sfx.append({**sfx_ref(rel), "t": round(L[ln]["t0"] + off, 3), "db": db})
    # quiet whoosh on every other shot change
    for x in timings[:-1]:
        if x["line"] not in SFX_AT_LINE:
            sfx.append({**sfx_ref("whooshes/whoosh-fast-soft.wav"), "t": x["t1"], "db": -19})
    cfg = {
        "out": "final.mp4", "W": 1920, "H": 1080, "fps": 30,
        "captions": [], "shots": shots, "overlays": overlays,
        "audio": {"vo": "vo/vo.wav", "vo_offset": 0, "sfx": sorted(sfx, key=lambda s: s["t"])},
    }
    (ROOT / "edit.json").write_text(json.dumps(cfg, ensure_ascii=False, indent=1), encoding="utf-8")
    (ROOT / "timings.json").write_text(json.dumps({"total": round(total,3), "lines": timings}, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"total {total:.2f}s | lines {len(timings)} | overlays {len(overlays)} | sfx {len(sfx)}")
    for x in timings:
        print(f'L{x["line"]:02d} {x["t0"]:6.2f}-{x["t1"]:6.2f}  {x["src"]}')

if __name__ == "__main__":
    main()
