"""Build edit.json/timings.json for the 104-line long video (56 base + 48 extra).

Reuses LINES/ELEMENTS/SFX dicts + helpers from make_edit.py (original-line
keyed), interleaved per vo/seq.json. Run: python3 make_long.py
Render: python3 -I ../../../scripts/build_edit.py edit.json
"""
import importlib.util, json, wave
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO = ROOT.parents[2]
GAP = 0.35
SFX_ROOT = "../../../assets/sfx/sfx-kit/sounds/"

spec = importlib.util.spec_from_file_location("make_edit", ROOT / "make_edit.py")
me = importlib.util.module_from_spec(spec); spec.loader.exec_module(me)

W_=[255,255,255]; Y=[255,196,0]; G=[43,217,107]; C=[41,182,246]; R=[255,43,43]; O=[255,140,0]
EXTRA_TITLES = {
 1: [("FEB 1 TARVATHA",W_),("TARGET INKA PEDDHA!",O)],
 2: [("ALERT GA UNDANDI",W_),("CHANCE MISS AVVADDU!",R)],
 3: [("SMART DECISION",W_),("RACE KADHU!",C)],
 4: [("LAST LO",W_),("DAILY PLAN TABLE!",Y)],
 5: [("4000 HOURS ANTE",W_),("240000 MINUTES!",C)],
 6: [("SHORTS PATH",W_),("VERE UNDI!",C)],
 7: [("DOUBLE PLAN",W_),("KAVALI IPPUDE!",O)],
 8: [("SUBS PERIGINA",W_),("HOURS LEKUNTE NO!",R)],
 9: [("TERMS MARCHIPOTHE",W_),("EARNINGS PAUSE!",O)],
 10: [("LEKKA TELIYAKA",W_),("TIME WASTE!",R)],
 11: [("EARN TAB LO",W_),("EXACT HOURS!",G)],
 12: [("2000 UNTE",W_),("GAP 2000 — 57/DAY",Y)],
 13: [("174 VIEWERS",W_),("10 MIN CHUSTHE!",G)],
 14: [("CHINNA GAP",W_),("10–15 HRS TARGET",C)],
 15: [("IPPUDU PLAN",W_),("VEYYANDI!",G)],
 16: [("HOPE THO WAIT",W_),("TIME WASTE!",O)],
 17: [("QUALITY FIRST",W_),("QUANTITY TARVATHA",G)],
 18: [("VALUE UNTE",W_),("FULL GA CHUSTHARU",G)],
 19: [("SEARCH TRAFFIC",W_),("FREE GA VASTUNDI",C)],
 20: [("TITLE LO NUMBER",W_),("CLICK RATE PERUGUTHUNDI",Y)],
 21: [("VIEWER HAPPY",W_),("NEXT VIDEO SECRET",G)],
 22: [("SHORTS = SUBS",W_),("HOURS = LONG!",C)],
 23: [("CHANNEL AUTHORITY",W_),("PLAYLIST THO!",C)],
 24: [("BINGE WATCH",W_),("ORDER GA PETTANDI",C)],
 25: [("LAST 20 SECONDS",W_),("END SCREEN!",Y)],
 26: [("30 MIN SESSION",W_),("EASY GA!",G)],
 27: [("HOME LO MUNDU",W_),("PLAYLIST PETTANDI",Y)],
 28: [("COMMUNITY POST",W_),("LIVE ANNOUNCE!",C)],
 29: [("LIVE = FAST TIME",W_),("PERUGUTHUNDI!",G)],
 30: [("REPLAY TITLE",W_),("SEARCH HELP!",C)],
 31: [("WEEKLY HABIT",W_),("GROWTH FAST!",G)],
 32: [("GUESS THO NO",W_),("ANALYTICS CHUDANDI",C)],
 33: [("CTR PERIGITHE",W_),("REACH PERUGUTHUNDI",C)],
 34: [("RETENTION GRAPH",W_),("DROP POINT TELUSU!",G)],
 35: [("FACE EXPRESSION",W_),("CLEAR GA UNDALI",Y)],
 36: [("FIRST 30 SEC",W_),("SOLUTION HINT!",Y)],
 37: [("SESSION TIME",W_),("PERUGUTHUNDI!",G)],
 38: [("THAPPULU AVOID",W_),("REVIEW EASY!",G)],
 39: [("FAKE SUBS",W_),("TRUST POGOTHUNDI!",R)],
 40: [("BAN RISK",W_),("HOURS KONAKANDI!",R)],
 41: [("LOOP DETECT",W_),("AVUTHUNDI!",R)],
 42: [("RULES FOLLOW",W_),("CHANNEL SAFE!",G)],
 43: [("STRIKES CHECK",W_),("APPLY MUNDHU!",C)],
 44: [("LAST MINUTE",W_),("GLITCH RISK!",O)],
 45: [("ADSENSE ID",W_),("READY GA UNCHANDI",C)],
 46: [("REVIEW TIME LO",W_),("VIDEOS AAPAKANDI",Y)],
 47: [("EARLY APPLY",W_),("SAFEST OPTION!",G)],
 48: [("DECISION EMAIL",W_),("WAIT CHEYYANDI",Y)],
}

def main():
    seq_data = json.loads((ROOT / "vo" / "seq.json").read_text(encoding="utf-8"))
    seq = seq_data["seq"]
    anchor = {int(k): v for k, v in seq_data["anchor"].items()}
    texts = [l.strip() for l in (ROOT / "vo" / "script.txt").read_text(encoding="utf-8").splitlines() if l.strip()]
    assert len(seq) == 104 and len(texts) == 104, (len(seq), len(texts))
    clean_dir = ROOT / "vo" / "clean"; clean_dir.mkdir(exist_ok=True)
    line_files = []
    for fname in seq:
        src = ROOT / "vo" / f"{fname}.wav"; out = clean_dir / f"{fname}.wav"
        if not src.exists():
            raise SystemExit(f"Missing VO line: {src}")
        if not out.exists():
            me.fix_audio.clean_line(src, out)
        line_files.append(out)
    me.assemble_vo(line_files)
    total = sum(me.wav_dur(p) for p in line_files) + GAP * (len(line_files) - 1)
    me.ensure_bed(total)
    timings, shots, overlays, sfx = [], [], [], []
    orig_t0 = {}
    cur = 0.0
    for i, fname in enumerate(seq):
        if fname.startswith("line"):
            orig_num = int(fname[4:])
            src0, titles, zoom_to = me.LINES[orig_num - 1]
        else:
            orig_num = None
            e = int(fname[5:])
            src0, _t, az = me.LINES[anchor[e] - 1]
            titles = EXTRA_TITLES[e]; zoom_to = round(min(az + 0.04, 1.16), 2)
        d = me.wav_dur(line_files[i]); seg = d + (GAP if i < len(seq) - 1 else 0.0)
        src_rel = me.prep_landscape(src0)
        shot = {"src": src_rel, "dur": round(seg, 3), "zoom": 1.0, "zoom_to": zoom_to}
        if src_rel.startswith("stills"):
            shot["fx"] = 0.62; shot["fy"] = 0.42
        shots.append(shot)
        tend = round(cur + seg, 3)
        overlays.append({"type": "toptitle",
                         "lines": [{"text": tx, "color": col} for tx, col in titles],
                         "t0": round(cur, 3), "t1": tend, "x": 56, "y": 108,
                         "size": 58, "anchor": "left", "in": "slide"})
        if orig_num is not None:
            orig_t0[orig_num] = cur
            for delay, spec_o in me.ELEMENTS.get(orig_num, []):
                o = dict(spec_o); o["t0"] = round(cur + delay, 3); o["t1"] = tend
                overlays.append(o)
            if orig_num in me.SFX_AT_LINE:
                rel, db = me.SFX_AT_LINE[orig_num]
                sfx.append({"file": SFX_ROOT + rel, "t": round(cur, 3), "db": db})
        timings.append({"line": i + 1, "vo": fname, "text": texts[i], "src": src0,
                        "t0": round(cur, 3), "t1": round(cur + d, 3)})
        cur += seg
    for (ln, off, rel, db) in me.SFX_EXTRA:
        sfx.append({"file": SFX_ROOT + rel, "t": round(orig_t0[ln] + off, 3), "db": db})
    for x in timings:
        if x["vo"].startswith("line"):
            n = int(x["vo"][4:])
            if n not in me.SFX_AT_LINE and x["line"] < len(timings):
                sfx.append({"file": SFX_ROOT + "whooshes/whoosh-fast-soft.wav", "t": x["t1"], "db": -19})
    sfx.append({"file": "vo/bed.wav", "t": 0.0, "db": -32})
    cfg = {"out": "final.mp4", "W": 1920, "H": 1080, "fps": 30,
           "captions": [], "shots": shots, "overlays": overlays,
           "audio": {"vo": "vo/vo.wav", "vo_offset": 0, "sfx": sorted(sfx, key=lambda s: s["t"])}}
    (ROOT / "edit.json").write_text(json.dumps(cfg, ensure_ascii=False, indent=1), encoding="utf-8")
    (ROOT / "timings.json").write_text(json.dumps({"total": round(total, 3), "lines": timings}, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"total {total:.2f}s ({total/60:.2f} min) | lines {len(timings)} | overlays {len(overlays)} | sfx {len(sfx)}")

if __name__ == "__main__":
    main()
