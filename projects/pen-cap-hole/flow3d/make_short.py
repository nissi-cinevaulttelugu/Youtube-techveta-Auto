"""Build spec/timings for the pen-cap-hole Short (9:16, reference format).

VO: 4 user-script dialogues VERBATIM (Telugu script), cloned with the TechVeta
profile (clone_lines.py / Actions), noise-cleaned with the long video's
fix_audio.clean_line + per-line speech-RMS gain match. GAP 0.35 between lines.
Scene durations follow the VO (user rule 12: extend naturally, never speed up).
Shots mirror the supplied script beats; very soft shimmer music bed under the
voice (vo/bed.wav looped from the SFX kit, -32 dB) + element SFX.
No lip-sync (removed at user's explicit instruction).
Run: python3 make_short.py -> pen.json + timings_pen.json
Render: python3 -I ../../../scripts/build_edit.py pen.json
"""
import importlib.util, json, math, subprocess, wave
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO = ROOT.parents[2]
GAP = 0.35
SFX_ROOT = "../../../assets/sfx/sfx-kit/sounds/"
FF = "/tmp/video-bin/ffmpeg"

spec_mod = importlib.util.spec_from_file_location(
    "fix_audio", REPO / "projects/youtube-monetization-process-telugu/flow3d/fix_audio.py")
fix_audio = importlib.util.module_from_spec(spec_mod); spec_mod.loader.exec_module(fix_audio)

W_=[255,255,255]; Y=[255,196,0]; G=[43,217,107]
GREEN_BG=[22,163,74]; AMBER_BG=[245,158,11]; BLUE_BG=[2,132,199]; DARK_FG=[26,26,26]

def pill(text, x, y, bg, fg=None, size=46):
    o = {"type": "pill", "text": text, "x": x, "y": y, "size": size, "bg": bg, "in": "pop"}
    if fg: o["fg"] = fg
    return o

# (title, shots[(src, frac_of_seg, fy)], elements[(frac_delay, spec)], sfx[(frac_off, rel, db)])
SEGS = [
 ([("PEN CAP PAINA",W_),("CHINNA RENDHRAM ENDHUKU?",Y)],
  [("stills/v_s1_pen_show.jpg",0.55,0.42),("stills/macro_cap.jpg",0.45,0.5)],
  [(0.55, pill("EPPUDAINA AALOCHINCHARA?", 540, 1560, AMBER_BG, DARK_FG, size=42))],
  [(0.0,"pops/pop-large-in.wav",-12),(0.55,"tones/tone-ding-mid.wav",-14)]),
 ([("GAALI VELLADANIKI",Y),("EE CHINNA HOLE HELP",W_)],
  [("stills/macro_cap.jpg",0.20,0.5),("stills/v_s2_explain.jpg",0.45,0.42),("stills/cutaway_air.jpg",0.35,0.5)],
  [(0.68, pill("AIR VELLADANIKI HELP", 540, 1560, GREEN_BG, size=44))],
  [(0.0,"whooshes/whoosh-fast-medium.wav",-15),(0.20,"pops/pop-medium-in.wav",-13),(0.65,"whooshes/whoosh-fast-medium.wav",-15),(0.68,"pops/pop-medium-in.wav",-13)]),
 ([("PILLALAKI SAFETY!",Y),("SPECIAL DESIGN ANDHUKE",W_)],
  [("stills/cutaway_air.jpg",0.40,0.45),("stills/v_s3_safety.jpg",0.60,0.42)],
  [(0.52, pill("CHINNA PILLALAKI PROTECTION", 540, 1620, BLUE_BG, size=42))],
  [(0.0,"pops/pop-large-in.wav",-12),(0.40,"whooshes/whoosh-fast-medium.wav",-15),(0.52,"interface/click-button-medium.wav",-14)]),
 ([("ANDHAM KADHU... SAFETY!",G)],
  [("stills/v_s4_smile.jpg",0.50,0.42),("stills/macro_cap.jpg",0.22,0.5),("stills/endcard.jpg",0.28,0.5)],
  [(0.12, pill("FOLLOW CHEYYANDI", 540, 1560, BLUE_BG, size=44))],
  [(0.0,"pops/pop-large-in.wav",-12),(0.12,"pops/pop-medium-in.wav",-13),(0.72,"logo-stings/sting-airy-long.wav",-15),(0.74,"notifications/notification-success-ding-ding.wav",-15)]),
]

def wav_dur(p):
    with wave.open(str(p)) as w:
        return w.getnframes() / w.getframerate()

def speech_gain(p):
    d, sr = fix_audio.read_wav(p)
    win = int(sr * 0.025)
    vals = []
    for i in range(0, len(d) - win, win):
        seg = d[i:i+win]
        v = math.sqrt(sum(x*x for x in seg) / win) / 32768
        if v > 0.016:
            vals.append(v)
    if not vals:
        return 0.0
    srms = math.sqrt(sum(v*v for v in vals) / len(vals))
    peak = max(abs(x) for x in d) / 32768
    gain_db = max(-3.0, min(4.0, -17.5 - 20*math.log10(srms)))
    if peak > 0:
        gain_db = min(gain_db, 20*math.log10(0.99/peak))
    return gain_db

def cleaned_line(i):
    src = ROOT / "vo" / f"line{i:02d}.wav"
    out = ROOT / "vo" / f"line{i:02d}_clean.wav"
    if not src.exists():
        raise SystemExit(f"Missing VO: {src}")
    fix_audio.clean_line(src, out)
    g = speech_gain(out)
    if abs(g) > 0.3:
        tmp = ROOT / "vo" / f"line{i:02d}_g.wav"
        subprocess.run([FF, "-v", "error", "-y", "-i", str(out), "-af", f"volume={g:+.1f}dB", str(tmp)], check=True)
        tmp.replace(out)
    print(f"line{i:02d}: cleaned, gain {g:+.1f} dB, {wav_dur(out):.2f}s")
    return out

def ensure_bed():
    bed = ROOT / "vo" / "bed.wav"
    if bed.exists():
        return bed
    src = REPO / "assets/sfx/sfx-kit/sounds/shimmers/shimmer-long-soft.wav"
    subprocess.run([FF, "-v", "error", "-y", "-stream_loop", "24", "-i", str(src),
                    "-t", "60", "-af", "afade=t=out:st=56:d=4,aresample=48000", "-ac", "2", str(bed)], check=True)
    print("bed regenerated from kit shimmer loop")
    return bed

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
    subprocess.run([FF, "-v", "error", "-y", *ins, "-filter_complex", graph,
                    "-map", "[out]", "-ar", "48000", str(out)], check=True)
    sil.unlink(missing_ok=True)
    return out

def main():
    files = [cleaned_line(i) for i in range(1, 5)]
    ensure_bed()
    vo_out = ROOT / "vo" / "vo_pen.wav"
    assemble(files, vo_out)
    shots, overlays, timings = [], [], []
    sfx = [{"file": "vo/bed.wav", "t": 0.0, "db": -32}]
    cur = 0.0
    for idx, (title, shot_list, elements, sfxs) in enumerate(SEGS):
        d = wav_dur(files[idx])
        seg_dur = d + (GAP if idx < 3 else 0.0)
        for src, frac, fy in shot_list:
            shots.append({"src": src, "dur": round(seg_dur * frac, 3), "zoom": 1.0,
                          "zoom_to": 1.10, "fx": 0.5, "fy": fy})
        overlays.append({"type": "toptitle",
                         "lines": [{"text": t, "color": c} for t, c in title],
                         "t0": round(cur, 3), "t1": round(cur + seg_dur, 3),
                         "x": 42, "y": 104, "size": 52, "anchor": "left", "in": "slide"})
        for fdelay, spec_o in elements:
            o = dict(spec_o)
            o["t0"] = round(cur + fdelay * d, 3); o["t1"] = round(cur + seg_dur, 3)
            overlays.append(o)
        for foff, rel, db in sfxs:
            sfx.append({"file": SFX_ROOT + rel, "t": round(cur + foff * d, 3), "db": db})
        timings.append({"seg": idx + 1, "vo": f"line{idx+1:02d}", "t0": round(cur, 3), "t1": round(cur + d, 3)})
        cur += seg_dur
    cfg = {"out": "pen-cap-hole-render.mp4", "W": 1080, "H": 1920, "fps": 30,
           "captions": [], "shots": shots, "overlays": overlays,
           "audio": {"vo": "vo/vo_pen.wav", "vo_offset": 0,
                     "sfx": sorted(sfx, key=lambda s: s["t"])}}
    (ROOT / "pen.json").write_text(json.dumps(cfg, ensure_ascii=False, indent=1), encoding="utf-8")
    (ROOT / "timings_pen.json").write_text(
        json.dumps({"total": round(cur, 3), "segs": timings}, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"total {cur:.2f}s, {len(shots)} shots -> pen.json")

if __name__ == "__main__":
    main()
