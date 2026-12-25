"""Build edit.json/timings for the 3 monetization Shorts (9:16, same format as
the long video: slide titles, animated counter/bar/pill elements, matched SFX).

VO strategy (zero-mismatch): body lines are the long video's per-line cloned
recordings reused verbatim (projects/youtube-monetization-process-telugu/
flow3d/vo/lineNN.wav); only the 2 CTA outro lines are newly cloned
(vo/cta1.wav, vo/cta2.wav via clone_cta.py / Actions). Every line gets the
same background-noise clean as the long video (fix_audio.clean_line:
highpass rumble cut + mild afftdn + head/tail hiss silenced, timings same).
Run: python3 make_shorts.py   (needs vo/cta1.wav + vo/cta2.wav present)
Outputs: s1.json, s2.json, s3.json (+ timings_s*.json) in this folder.
Render:  python3 -I ../../../scripts/build_edit.py s1.json   (one at a time)
"""
import importlib.util, json, subprocess, sys, wave
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO = ROOT.parents[2]
GAP = 0.35
MONO_VO = REPO / "projects/youtube-monetization-process-telugu/flow3d/vo"
SFX_ROOT = "../../../assets/sfx/sfx-kit/sounds/"

# reuse the long video's noise-clean (same function, same settings)
spec = importlib.util.spec_from_file_location(
    "fix_audio", REPO / "projects/youtube-monetization-process-telugu/flow3d/fix_audio.py")
fix_audio = importlib.util.module_from_spec(spec); spec.loader.exec_module(fix_audio)

W_ = [255,255,255]; Y=[255,196,0]; G=[43,217,107]; C=[41,182,246]; R=[255,43,43]
GREEN_BG=[22,163,74]; AMBER_BG=[245,158,11]; BLUE_BG=[2,132,199]; RED_BG=[220,38,38]; DARK_FG=[26,26,26]

def pill(text, x, y, bg, fg=None, size=46):
    o = {"type": "pill", "text": text, "x": x, "y": y, "size": size, "bg": bg, "in": "pop"}
    if fg: o["fg"] = fg
    return o
def counter(to, label, x, y, suffix="", color=(255,255,255), size=88, count_dur=1.2):
    return {"type": "counter", "to": to, "label": label, "suffix": suffix, "color": list(color),
            "size": size, "x": x, "y": y, "delay": 0.0, "count_dur": count_dur, "in": "fade"}
def bar(pct, label, x, y, color=(43,217,107), w=480, fixed_text=None, count_dur=1.4, size=40):
    o = {"type": "bar", "pct": pct, "label": label, "color": list(color), "w": w, "x": x, "y": y,
         "delay": 0.0, "count_dur": count_dur, "size": size, "in": "fade"}
    if fixed_text is not None:
        o["value_mode"] = "fixed_always"; o["fixed_text"] = fixed_text
    return o

CTA1 = [(0.3, pill("LINK ANI COMMENT CHEYYANDI", 540, 1560, RED_BG, size=44)),
        (0.9, {"type": "arrow", "size": 110, "x": 880, "y": 1380, "angle": 25, "in": "pop", "bob": True})]
CTA2 = [(0.3, pill("PIN COMMENT LO LINK UNDI", 540, 1560, BLUE_BG, size=44))]

# segment: (still, title lines, vo key, elements[(delay,spec)], sfx keys [(off,rel,db)])
SHORTS = {
 "s1": [
   ("stills/v_desk_point.jpg", [("STEP 1: ELIGIBILITY",W_),("RENDU LEVELS",C)], "line04",
    [(0.6, pill("LEVEL 1 + LEVEL 2", 540, 1620, BLUE_BG, size=44))],
    [(0.0, "pops/pop-large-in.wav", -12), (0.6, "pops/pop-medium-in.wav", -13)]),
   ("stills/v_stage_point.jpg", [("LEVEL 1: EXPANDED",W_),("500 SUBS • 3,000 HRS",G)], "line05",
    [(0.2, counter(500, "SUBSCRIBERS", 770, 760)),
     (1.5, bar(100, "WATCH HOURS", 700, 1060, fixed_text="3,000 HRS")),
     (3.0, counter(3, "MILLION SHORTS VIEWS", 770, 1360, suffix="M"))],
    [(0.0, "data/data-number-land.wav", -12), (0.2, "data/data-countup-medium.wav", -14),
     (1.5, "data/data-countup-short.wav", -14), (3.0, "data/data-countup-medium.wav", -14)]),
   ("stills/face_creator.jpg", [("FAN FUNDING START",G)], "line06",
    [(0.3, pill("MEMBERSHIPS", 540, 1500, GREEN_BG, size=48)),
     (1.1, pill("SUPER THANKS", 540, 1640, AMBER_BG, DARK_FG, size=48))],
    [(0.0, "notifications/notification-success-chime.wav", -13), (0.3, "pops/pop-medium-in.wav", -13),
     (1.1, "notifications/notification-success-ding-ding.wav", -14)]),
   ("stills/v_desk_point.jpg", [("FULL VIDEO KAVALI?",Y)], "cta1", CTA1,
    [(0.0, "whooshes/whoosh-fast-medium.wav", -15), (0.3, "pops/pop-large-in.wav", -12)]),
   ("stills/v_desk_point.jpg", [("FULL VIDEO KAVALI?",Y)], "cta2", CTA2,
    [(0.3, "interface/click-button-medium.wav", -14)]),
 ],
 "s2": [
   ("stills/v_stage_point.jpg", [("AD REVENUE KAVALI?",Y),("1000 SUBS + 4000 HRS",W_)], "line07",
    [(0.2, counter(1000, "SUBSCRIBERS", 770, 760, color=(255,196,0))),
     (1.5, bar(100, "WATCH HOURS", 700, 1060, color=(255,196,0), fixed_text="4,000 HRS")),
     (3.0, counter(10, "MILLION SHORTS VIEWS", 770, 1360, suffix="M", color=(255,196,0)))],
    [(0.0, "cinematic-hits/cinematic-slam-big.wav", -14), (0.2, "data/data-countup-medium.wav", -14),
     (1.5, "data/data-countup-short.wav", -14), (3.0, "data/data-countup-medium.wav", -14)]),
   ("stills/v_stage_point.jpg", [("WATCH HOURS RULE",W_)], "line08",
    [(0.2, bar(100, "LONG-FORM WATCH HOURS", 700, 760, fixed_text="COUNTS")),
     (1.6, {"type": "x", "size": 130, "x": 630, "y": 1100, "in": "pop"}),
     (1.6, pill("SHORTS FEED = 0 HRS", 800, 1100, RED_BG, size=42))],
    [(0.2, "data/data-countup-medium.wav", -14), (1.6, "notifications/notification-error-clear.wav", -13)]),
   ("stills/face_pivot.jpg", [("2-STEP ON CHEYYANDI",G)], "line11",
    [(0.3, pill("2-STEP VERIFICATION ON", 540, 1520, GREEN_BG, size=46))],
    [(0.0, "notifications/notification-success-clear.wav", -13), (0.3, "notifications/notification-success-ding-ding.wav", -13)]),
   ("stills/v_desk_point.jpg", [("FULL VIDEO KAVALI?",Y)], "cta1", CTA1,
    [(0.0, "whooshes/whoosh-fast-medium.wav", -15), (0.3, "pops/pop-large-in.wav", -12)]),
   ("stills/v_desk_point.jpg", [("FULL VIDEO KAVALI?",Y)], "cta2", CTA2,
    [(0.3, "interface/click-button-medium.wav", -14)]),
 ],
 "s3": [
   ("stills/v_stage_point.jpg", [("55% MEEKE!",G),("LONG-FORM ADS SHARE",W_)], "line19",
    [(0.3, bar(55, "MEE SHARE", 700, 900, w=520, count_dur=1.6, size=44))],
    [(0.0, "data/data-number-land.wav", -12), (0.3, "data/data-countup-long.wav", -14), (1.9, "tones/tone-ding-mid.wav", -15)]),
   ("stills/v_stage_point.jpg", [("45% SHORTS POOL",G),("70% FAN FUNDING",Y)], "line20",
    [(0.3, bar(45, "SHORTS CREATOR POOL", 680, 760, color=(255,196,0), w=520, count_dur=1.6, size=38)),
     (1.6, bar(70, "MEMBERSHIPS / SUPER THANKS", 680, 1100, w=520, count_dur=1.6, size=38))],
    [(0.3, "data/data-countup-long.wav", -14), (1.6, "data/data-countup-long.wav", -14), (3.2, "money/money-coin-drop.wav", -15)]),
   ("stills/face_creator.jpg", [("PAYMENT: 21-26TH",G)], "line22",
    [(0.3, pill("21st - 26th PAYMENT", 540, 1500, GREEN_BG, size=48)),
     (1.2, pill("MEE BANK ACCOUNT KI", 540, 1640, BLUE_BG, size=44))],
    [(0.0, "money/money-register.wav", -13), (0.3, "money/money-coin-stack.wav", -14), (1.2, "pops/pop-small-in.wav", -14)]),
   ("stills/v_desk_point.jpg", [("FULL VIDEO KAVALI?",Y)], "cta1", CTA1,
    [(0.0, "whooshes/whoosh-fast-medium.wav", -15), (0.3, "pops/pop-large-in.wav", -12)]),
   ("stills/v_desk_point.jpg", [("FULL VIDEO KAVALI?",Y)], "cta2", CTA2,
    [(0.3, "interface/click-button-medium.wav", -14)]),
 ],
}
OUT_NAME = {"s1": "youtube-monetization-500-subs-final.mp4",
            "s2": "youtube-monetization-1000-subs-final.mp4",
            "s3": "youtube-monetization-earnings-payment-final.mp4"}

def wav_dur(p):
    with wave.open(str(p)) as w:
        return w.getnframes() / w.getframerate()

def cleaned_vo_file(key):
    """Copy+clean a source line (long-video line or CTA) into vo/<key>.wav (cached)."""
    src = (MONO_VO / f"{key}.wav") if key.startswith("line") else (ROOT / "vo" / f"{key}.wav")
    out = ROOT / "vo" / (f"{key}.wav" if key.startswith("line") else f"{key}_clean.wav")
    if not src.exists():
        raise SystemExit(f"Missing VO source: {src}")
    if out.exists():
        return out
    fix_audio.clean_line(src, out)
    return out

def assemble(files, out):
    sil = ROOT / "vo" / "_gap.wav"
    with wave.open(str(sil), "wb") as s:
        s.setnchannels(1); s.setsampwidth(2); s.setframerate(24000)
        s.writeframes(b"\x00\x00" * int(24000 * GAP))
    ins = []
    for p in files[:-1]: ins += ["-i", str(p), "-i", str(sil)]
    ins += ["-i", str(files[-1])]
    graph = "".join(f"[{i}:a]aresample=48000[a{i}];" for i in range(len(ins)//2))
    graph += "".join(f"[a{i}]" for i in range(len(ins)//2)) + f"concat=n={len(ins)//2}:v=0:a=1[out]"
    subprocess.run(["/tmp/video-bin/ffmpeg", "-v", "error", "-y", *ins, "-filter_complex", graph,
                    "-map", "[out]", "-ar", "48000", str(out)], check=True)
    sil.unlink(missing_ok=True)
    return out

def main():
    only = sys.argv[1] if len(sys.argv) > 1 else None
    # clean all needed lines once (long lines + CTA)
    keys = sorted({seg[2] for segs in SHORTS.values() for seg in segs})
    files = {k: cleaned_vo_file(k) for k in keys}
    print("cleaned VO:", ", ".join(keys))
    for name, segs in SHORTS.items():
        if only and name != only: continue
        vo_files = [files[s[2]] for s in segs]
        vo_out = ROOT / "vo" / f"vo_{name}.wav"
        assemble(vo_files, vo_out)
        shots, overlays, sfx, timings = [], [], [], []
        cur = 0.0
        for idx, (still, title, key, elements, sfxs) in enumerate(segs):
            d = wav_dur(files[key])
            seg_dur = d + (GAP if idx < len(segs) - 1 else 0.0)
            shot = {"src": still, "dur": round(seg_dur, 3), "zoom": 1.0, "zoom_to": 1.10,
                    "fx": 0.38, "fy": 0.42}
            shots.append(shot)
            overlays.append({"type": "toptitle",
                             "lines": [{"text": t, "color": c} for t, c in title],
                             "t0": round(cur, 3), "t1": round(cur + seg_dur, 3),
                             "x": 42, "y": 104, "size": 52, "anchor": "left", "in": "slide"})
            for delay, spec_o in elements:
                o = dict(spec_o)
                o["t0"] = round(cur + delay, 3); o["t1"] = round(cur + seg_dur, 3)
                overlays.append(o)
            for off, rel, db in sfxs:
                sfx.append({"file": SFX_ROOT + rel, "t": round(cur + off, 3), "db": db})
            timings.append({"seg": idx + 1, "vo": key, "t0": round(cur, 3), "t1": round(cur + d, 3)})
            cur += seg_dur
        cfg = {"out": OUT_NAME[name], "W": 1080, "H": 1920, "fps": 30,
               "captions": [], "shots": shots, "overlays": overlays,
               "audio": {"vo": f"vo/vo_{name}.wav", "vo_offset": 0,
                         "sfx": sorted(sfx, key=lambda s: s["t"])}}
        (ROOT / f"{name}.json").write_text(json.dumps(cfg, ensure_ascii=False, indent=1), encoding="utf-8")
        (ROOT / f"timings_{name}.json").write_text(
            json.dumps({"total": round(cur, 3), "segs": timings}, ensure_ascii=False, indent=1), encoding="utf-8")
        print(f"{name}: total {cur:.2f}s -> {OUT_NAME[name]}")

if __name__ == "__main__":
    main()
