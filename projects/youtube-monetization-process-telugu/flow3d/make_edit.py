"""Build edit.json/timings.json for the 16:9 monetization video.

VO parts are vo/part1.wav ... vo/part7.wav, in script.txt line order:
part1=lines1-3, part2=4-6, part3=7-9, part4=10-13, part5=14-18,
part6=19-22, part7=23-25. Parts are joined with GAP silence; inside a
part, line timings are allocated in proportion to text length. The same
GAP is written into vo.wav so picture and sound stay in sync.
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
 ("stills/s01_desk_point.jpg", [("YOUTUBE NUNDI MONEY?",W),("MONETIZATION PROCESS",Y)], 1.05),
 ("stills/s02_stage_neutral.jpg", [("MONETIZATION ANTE?",W)], 1.06),
 ("stills/s04_stage_point.jpg", [("YOUTUBE PARTNER PROGRAM",W)], 1.06),
 ("boards/board_matrix.jpg", [("STEP 1: ELIGIBILITY",W),("RENDU LEVELS",C)], 1.02),
 ("boards/board_matrix.jpg", [("LEVEL 1: EXPANDED",W),("FAN FUNDING ONLY",G)], 1.02),
 ("stills/s03_stage_thumbsup.jpg", [("MEMBERSHIPS + SUPER THANKS",G)], 1.06),
 ("boards/board_matrix.jpg", [("LEVEL 2: AD REVENUE",Y)], 1.02),
 ("stills/s04_stage_point.jpg", [("WATCH HOURS RULE",W)], 1.06),
 ("boards/board_checklist.jpg", [("CONDITIONS / CHECKLIST",W),("PAKKA UNDALI",C)], 1.02),
 ("boards/board_checklist.jpg", [("NO ACTIVE STRIKES",R)], 1.02),
 ("stills/s03_stage_thumbsup.jpg", [("2-STEP VERIFICATION ON",G)], 1.06),
 ("stills/s04_stage_point.jpg", [("ADSENSE ACCOUNT",W)], 1.06),
 ("boards/board_timeline.jpg", [("STEP 2: APPLY PROCESS",W),("STEP BY STEP",C)], 1.02),
 ("stills/s02_stage_neutral.jpg", [("YOUTUBE STUDIO -> EARN",W)], 1.06),
 ("boards/board_timeline.jpg", [("APPLY NOW + BASE TERMS",W)], 1.02),
 ("boards/board_timeline.jpg", [("ADSENSE LINK CHEYYANDI",W)], 1.02),
 ("stills/s04_stage_point.jpg", [("CHANNEL REVIEW",Y)], 1.06),
 ("stills/s02_stage_neutral.jpg", [("DECISION ~1 MONTH",W)], 1.06),
 ("boards/board_numbers.jpg", [("55% LONG-FORM ADS",G)], 1.02),
 ("boards/board_numbers.jpg", [("45% SHORTS • 70% FAN FUNDING",G)], 1.02),
 ("stills/s02_stage_neutral.jpg", [("EARNINGS: 7-12TH",W)], 1.06),
 ("stills/s03_stage_thumbsup.jpg", [("PAYMENT: 21-26TH",G)], 1.06),
 ("stills/s02_stage_neutral.jpg", [("WARNING",R),("REUSED CONTENT",R)], 1.06),
 ("stills/s04_stage_point.jpg", [("UPDATE: FEBRUARY 2027",Y)], 1.06),
 ("stills/s01_desk_point.jpg", [("COMMENT CHEYYANDI",Y)], 1.05),
]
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
SFX_ROOT = "../../../assets/sfx/sfx-kit/sounds/"

def wav_dur(p):
    with wave.open(str(p)) as w:
        return w.getnframes() / w.getframerate()

def assemble_vo(part_paths):
    """Join VO parts with GAP silence -> vo/vo.wav (same timing as line_timings)."""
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
        # v2 per-line VO: exact line durations, GAP of silence after each line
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
        shots.append({"src": x["src"], "dur": d, "zoom": 1.0, "zoom_to": LINES[i][2]})
        title_lines = [{"text": tx, "color": col} for tx, col in LINES[i][1]]
        overlays.append({"type": "toptitle", "lines": title_lines,
                         "t0": x["t0"], "t1": round(x["t0"]+d,3), "x": 56, "y": 150,
                         "size": 62, "anchor": "left", "in": "cut"})
        if n in SFX_AT_LINE:
            rel, db = SFX_AT_LINE[n]
            sfx.append({**sfx_ref(rel), "t": x["t0"], "db": db})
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
