"""Build spec/timings for the WhatsApp scam-alert Short (9:16, reference format:
slide titles, pills, element SFX). VO = 12 cloned lines (clone_lines.py via
Actions) cleaned with the long video's fix_audio.clean_line (rumble highpass +
afftdn + head/tail hiss silenced), then per-line static gain so speech RMS
matches (no dynamics). GAP 0.35 between lines, same as shipped Shorts.
Run: python3 make_short.py -> whatsapp.json + timings_whatsapp.json
Render: python3 -I ../../../scripts/build_edit.py whatsapp.json
"""
import importlib.util, json, math, struct, subprocess, sys, wave
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO = ROOT.parents[2]
GAP = 0.35
SFX_ROOT = "../../../assets/sfx/sfx-kit/sounds/"
FF = "/tmp/video-bin/ffmpeg"

spec_mod = importlib.util.spec_from_file_location(
    "fix_audio", REPO / "projects/youtube-monetization-process-telugu/flow3d/fix_audio.py")
fix_audio = importlib.util.module_from_spec(spec_mod); spec_mod.loader.exec_module(fix_audio)

W_=[255,255,255]; Y=[255,196,0]; G=[43,217,107]; C=[41,182,246]; R=[255,43,43]
GREEN_BG=[22,163,74]; AMBER_BG=[245,158,11]; BLUE_BG=[2,132,199]; RED_BG=[220,38,38]; DARK_FG=[26,26,26]

def pill(text, x, y, bg, fg=None, size=46):
    o = {"type": "pill", "text": text, "x": x, "y": y, "size": size, "bg": bg, "in": "pop"}
    if fg: o["fg"] = fg
    return o

# (still, title lines, elements[(delay,spec)], sfx[(off,rel,db)], fy)
SEGS = [
 ("stills/v_hook_phone.jpg", [("WHATSAPP SCAM ALERT",W_),("CHINNA SETTING = PROTECTION",Y)],
  [(0.8, pill("SCAM ALERT ON CHEYYANDI", 540, 1560, RED_BG, size=44))],
  [(0.0,"pops/pop-large-in.wav",-12),(0.8,"notifications/notification-alert-clear.wav",-13)], 0.42),
 ("stills/v_update_point_crop.jpg", [("MUNDHU APP UPDATE",W_),("PLAY STORE • APP STORE",C)],
  [(1.2, pill("APP UPDATE CHEYYANDI", 540, 1620, BLUE_BG, size=44))],
  [(0.0,"whooshes/whoosh-fast-medium.wav",-15),(1.2,"interface/click-button-medium.wav",-14)], 0.36),
 ("stills/v_profile_tap.jpg", [("PROFILE LOKI VELLANDI",W_)],
  [(0.6, pill("SETTINGS OPEN CHEYYANDI", 540, 1620, BLUE_BG, size=44))],
  [(0.0,"pops/pop-medium-in.wav",-13),(0.6,"interface/click-button-medium.wav",-14)], 0.42),
 ("stills/mock_settings.jpg", [("ACCOUNT > SCAM ALERT",G)],
  [(1.4, pill("SCAM ALERT KANIPISTUNDI", 540, 1560, GREEN_BG, size=44))],
  [(0.0,"data/data-number-land.wav",-12),(1.4,"pops/pop-large-in.wav",-13)], 0.55),
 ("stills/mock_toggle.jpg", [("SCAM ALERT ENABLE CHEYYANDI",G)],
  [(0.9, pill("PROTECTION ON", 540, 1790, GREEN_BG, size=48))],
  [(0.0,"pops/pop-large-in.wav",-12),(0.5,"interface/click-button-firm.wav",-13),(0.9,"notifications/notification-success-chime.wav",-13)], 0.55),
 ("stills/v_concern_explain.jpg", [("UNKNOWN NUMBER",Y),("WARNING VASTUNDI",W_)],
  [(1.6, pill("SCAM ANUKUNTE ALERT", 540, 1620, AMBER_BG, DARK_FG, size=44))],
  [(0.0,"phone/phone-vibrate-table.wav",-16),(1.6,"notifications/notification-alert-soft.wav",-14)], 0.42),
 ("stills/mock_chat_warn.jpg", [("SCAM MESSAGE WARNING",R)],
  [(0.9, pill("OTP / BANK DETAILS IVVAKANDI", 540, 1600, RED_BG, size=42))],
  [(0.0,"notifications/notification-error-clear.wav",-13),(0.9,"pops/pop-medium-in.wav",-13)], 0.55),
 ("stills/mock_chat_buttons.jpg", [("TELISINA VALLU = CONTINUE",G)],
  [(1.0, pill("CONTINUE CHEYYOCHU", 540, 1790, GREEN_BG, size=46))],
  [(0.0,"notifications/notification-success-clear.wav",-13),(1.0,"interface/click-button-medium.wav",-14)], 0.55),
 ("stills/mock_chat_buttons.jpg", [("LEDU ANUKUNTE = STOP",R)],
  [(0.5, pill("STOP CHEYYOCHU", 540, 1790, RED_BG, size=46))],
  [(0.0,"notifications/notification-alert-clear.wav",-13),(0.5,"interface/click-button-soft.wav",-14)], 0.55),
 ("stills/v_thumbsup.jpg", [("WHATSAPP ALERT CHESTUNDI",G)],
  [(1.2, pill("MEERU SAFE GA UNTARU", 540, 1620, GREEN_BG, size=44))],
  [(0.0,"notifications/notification-success-ding-ding.wav",-13),(1.2,"pops/pop-medium-in.wav",-13)], 0.42),
 ("stills/v_concern_explain.jpg", [("ENABLE CHEYYANDI + SHARE",Y)],
  [(1.8, pill("FRIENDS KI SHARE CHEYYANDI", 540, 1600, BLUE_BG, size=44))],
  [(0.0,"pops/pop-large-in.wav",-12),(1.8,"notifications/notification-success-chime.wav",-14)], 0.42),
 ("stills/v_follow_point.jpg", [("FOLLOW CHEYYANDI",W_)],
  [(0.6, pill("MORE TECH TIPS KOSAM", 540, 1560, BLUE_BG, size=44)),
   (1.4, {"type": "arrow", "size": 110, "x": 795, "y": 1380, "angle": 25, "in": "pop", "bob": True})],
  [(0.0,"whooshes/whoosh-fast-medium.wav",-15),(0.6,"pops/pop-large-in.wav",-12),(1.4,"interface/click-button-medium.wav",-14)], 0.42),
]

def wav_dur(p):
    with wave.open(str(p)) as w:
        return w.getnframes() / w.getframerate()

def speech_gain(p):
    """Static gain aligning speech-window RMS to -17.5 dBFS (peak-safe)."""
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
    files = [cleaned_line(i) for i in range(1, 13)]
    vo_out = ROOT / "vo" / "vo_whatsapp.wav"
    assemble(files, vo_out)
    shots, overlays, sfx, timings = [], [], [], []
    cur = 0.0
    for idx, (still, title, elements, sfxs, fy) in enumerate(SEGS):
        d = wav_dur(files[idx])
        seg_dur = d + (GAP if idx < len(SEGS) - 1 else 0.0)
        shots.append({"src": still, "dur": round(seg_dur, 3), "zoom": 1.0, "zoom_to": 1.10,
                      "fx": 0.5, "fy": fy})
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
        timings.append({"seg": idx + 1, "vo": f"line{idx+1:02d}", "t0": round(cur, 3), "t1": round(cur + d, 3)})
        cur += seg_dur
    cfg = {"out": "whatsapp-scam-alert-render.mp4", "W": 1080, "H": 1920, "fps": 30,
           "captions": [], "shots": shots, "overlays": overlays,
           "audio": {"vo": "vo/vo_whatsapp.wav", "vo_offset": 0,
                     "sfx": sorted(sfx, key=lambda s: s["t"])}}
    (ROOT / "whatsapp.json").write_text(json.dumps(cfg, ensure_ascii=False, indent=1), encoding="utf-8")
    (ROOT / "timings_whatsapp.json").write_text(
        json.dumps({"total": round(cur, 3), "segs": timings}, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"total {cur:.2f}s -> whatsapp.json")
    for t in timings: print(t)

if __name__ == "__main__":
    main()
