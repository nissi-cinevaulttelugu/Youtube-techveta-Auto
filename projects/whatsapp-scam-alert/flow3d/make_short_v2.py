"""v2 edit for the WhatsApp scam-alert Short: same VO/titles/pills/SFX as v1
(make_short.py), but frontal VIJAY segments become Wav2Lip talking clips
(lipsync_test/seg01.mp4 + lipsync_full/segNN.mp4) and two original-style
graphic inserts are intercut, mirroring the source Short's shot structure:
  seg01 split: talking 3.0s -> gfx_shield_mint (shield/chat/warning graphic)
  seg06 split: talking 5.5s -> gfx_hacker_warning (dark WARNING ALERT graphic)
Shots with dur=0 in SHOTS receive the segment remainder.
Run: python3 make_short_v2.py -> whatsapp2.json (+ timings_whatsapp2.json)
Render: python3 -I ../../../scripts/build_edit.py whatsapp2.json
"""
import importlib.util, json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
spec_mod = importlib.util.spec_from_file_location("make_short", ROOT / "make_short.py")
ms = importlib.util.module_from_spec(spec_mod); spec_mod.loader.exec_module(ms)

GAP = ms.GAP
# (src, seconds or 0=remainder, fy for image shots)
SHOTS = [
 [("lipsync_test/seg01.mp4", 3.0, None), ("stills/gfx_shield_mint.jpg", 0, 0.5)],
 [("lipsync_full/seg02.mp4", 0, None)],
 [("lipsync_full/seg03.mp4", 0, None)],
 [("stills/mock_settings.jpg", 0, 0.55)],
 [("stills/mock_toggle.jpg", 0, 0.55)],
 [("lipsync_full/seg06.mp4", 5.5, None), ("stills/gfx_hacker_warning.jpg", 0, 0.5)],
 [("stills/mock_chat_warn.jpg", 0, 0.55)],
 [("stills/mock_chat_buttons.jpg", 0, 0.55)],
 [("stills/mock_chat_buttons.jpg", 0, 0.55)],
 [("lipsync_full/seg10.mp4", 0, None)],
 [("lipsync_full/seg11.mp4", 0, None)],
 [("lipsync_full/seg12.mp4", 0, None)],
]
assert len(SHOTS) == len(ms.SEGS) == 12

def main():
    files = [ms.cleaned_line(i) for i in range(1, 13)]
    vo_out = ROOT / "vo" / "vo_whatsapp.wav"
    ms.assemble(files, vo_out)
    shots, overlays, sfx, timings = [], [], [], []
    cur = 0.0
    for idx, (v1seg, shot_list) in enumerate(zip(ms.SEGS, SHOTS)):
        _still, title, elements, sfxs, _fy = v1seg
        d = ms.wav_dur(files[idx])
        seg_dur = d + (GAP if idx < 11 else 0.0)
        explicit = sum(s[1] for s in shot_list)
        zeros = [k for k, s in enumerate(shot_list) if s[1] == 0]
        assert len(zeros) == 1 and explicit < seg_dur, (idx, explicit, seg_dur)
        rem = seg_dur - explicit
        for src, secs, fy in shot_list:
            sd = rem if secs == 0 else secs
            if src.endswith(".mp4"):
                shots.append({"src": src, "dur": round(sd, 3), "zoom": 1.0,
                              "zoom_to": 1.0, "in": 0})
            else:
                shots.append({"src": src, "dur": round(sd, 3), "zoom": 1.0,
                              "zoom_to": 1.10, "fx": 0.5, "fy": fy})
        overlays.append({"type": "toptitle",
                         "lines": [{"text": t, "color": c} for t, c in title],
                         "t0": round(cur, 3), "t1": round(cur + seg_dur, 3),
                         "x": 42, "y": 104, "size": 52, "anchor": "left", "in": "slide"})
        for delay, spec_o in elements:
            o = dict(spec_o)
            o["t0"] = round(cur + delay, 3); o["t1"] = round(cur + seg_dur, 3)
            overlays.append(o)
        for off, rel, db in sfxs:
            sfx.append({"file": ms.SFX_ROOT + rel, "t": round(cur + off, 3), "db": db})
        timings.append({"seg": idx + 1, "vo": f"line{idx+1:02d}", "t0": round(cur, 3), "t1": round(cur + d, 3)})
        cur += seg_dur
    cfg = {"out": "whatsapp-scam-alert-render.mp4", "W": 1080, "H": 1920, "fps": 30,
           "captions": [], "shots": shots, "overlays": overlays,
           "audio": {"vo": "vo/vo_whatsapp.wav", "vo_offset": 0,
                     "sfx": sorted(sfx, key=lambda s: s["t"])}}
    (ROOT / "whatsapp2.json").write_text(json.dumps(cfg, ensure_ascii=False, indent=1), encoding="utf-8")
    (ROOT / "timings_whatsapp2.json").write_text(
        json.dumps({"total": round(cur, 3), "segs": timings}, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"v2 total {cur:.2f}s, {len(shots)} shots -> whatsapp2.json")

if __name__ == "__main__":
    main()
