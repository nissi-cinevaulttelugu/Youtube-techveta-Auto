"""Diagnose cloned VO lines: dropouts, word cuts, clipping, level/F0 consistency.

Pure stdlib (wave + math). Usage:
  python3 diagnose_voice.py <vo_dir> [more dirs...]
Prints per-line flags + summary. Flags:
  CLIP      clipped samples present
  TAILCUT   speech runs to <80ms before file end (word cut risk)
  HEADHARD  speech starts <20ms into file (hard start)
  GAPxx     longest internal silence run (s) between first/last speech
  LEV       speech RMS deviates >3 dB from project median
  F0        median F0 deviates >18% from project median
"""
import math, struct, sys, wave
from pathlib import Path

def read_wav(p):
    with wave.open(str(p)) as w:
        ch, sw, sr, n = w.getnchannels(), w.getsampwidth(), w.getframerate(), w.getnframes()
        raw = w.readframes(n)
    x = struct.unpack("<" + "h" * (len(raw) // 2), raw)
    if ch == 2:
        x = x[::2]
    return list(x), sr

def frame_db(x, sr):
    fl = max(64, int(sr * 0.02))  # 20ms frames
    out = []
    for i in range(0, len(x) - fl + 1, fl):
        seg = x[i:i+fl]
        ms = sum(v * v for v in seg) / fl
        out.append(10 * math.log10(ms / (32768.0 ** 2) + 1e-12))
    return out, fl / sr

def f0_median(x, sr, frames_db, fl):
    # pick 3 loudest frames, autocorr lag search 70-350 Hz
    idx = sorted(range(len(frames_db)), key=lambda i: -frames_db[i])[:3]
    vals = []
    for fi in idx:
        seg = x[fi*fl: fi*fl + sr // 8]  # 125ms, downsampled x3 for speed (sr8 = sr/3)
        if len(seg) < sr // 8:
            continue
        seg = seg[::3]
        sr8 = sr / 3
        mu = sum(seg) / len(seg)
        seg = [v - mu for v in seg]
        lo, hi = int(sr8 / 350), int(sr8 / 70)
        best_lag, best = None, -1e18
        for lag in range(lo, hi):
            s = 0.0
            for j in range(0, len(seg) - lag):
                s += seg[j] * seg[j + lag]
            if s > best:
                best, best_lag = s, lag
        if best_lag:
            vals.append(sr8 / best_lag)
    vals.sort()
    return vals[len(vals) // 2] if vals else 0.0

def analyze(p):
    x, sr = read_wav(p)
    dur = len(x) / sr
    fdb, fsec = frame_db(x, sr)
    fl = int(sr * 0.02)
    srt = sorted(fdb)
    noise = srt[max(0, int(len(srt) * 0.1))]
    thr = max(noise + 10, -48)
    speech = [i for i, d in enumerate(fdb) if d > thr]
    if not speech:
        return {"file": p.name, "dur": dur, "flags": ["NOSPEECH"]}
    first, last = speech[0], speech[-1]
    head_ms = first * fsec * 1000
    tail_ms = (len(fdb) - 1 - last) * fsec * 1000
    # internal gaps
    gaps, run = [], 0
    for i in range(first, last + 1):
        if fdb[i] <= thr:
            run += 1
        else:
            if run: gaps.append(run * fsec)
            run = 0
    maxgap = max(gaps) if gaps else 0.0
    ngaps = sum(1 for g in gaps if g > 0.45)
    sp_db = [fdb[i] for i in speech]
    speech_rms = 10 * math.log10(sum(10 ** (d / 10) for d in sp_db) / len(sp_db))
    clip = sum(1 for v in x if abs(v) >= 32760)
    f0 = f0_median(x, sr, fdb, fl)
    flags = []
    if clip: flags.append(f"CLIP({clip})")
    if tail_ms < 80: flags.append(f"TAILCUT({tail_ms:.0f}ms)")
    if head_ms < 20: flags.append("HEADHARD")
    if maxgap > 0.6: flags.append(f"GAP{maxgap:.2f}s")
    elif ngaps: flags.append(f"gaps>0.45x{ngaps}(max{maxgap:.2f})")
    return {"file": p.name, "dur": dur, "rms": speech_rms, "f0": f0, "flags": flags}

def main():
    dirs = [Path(d) for d in sys.argv[1:]] or [Path("vo")]
    files = []
    for d in dirs:
        files += sorted(d.glob("line*.wav")) + sorted(d.glob("extra*.wav")) if d.name != "vo" else \
            sorted([p for p in d.glob("*.wav") if p.name.startswith(("line", "extra"))])
    rows = [analyze(p) for p in files]
    rmss = sorted(r["rms"] for r in rows if "rms" in r)
    f0s = sorted(r["f0"] for r in rows if r.get("f0"))
    med_rms = rmss[len(rmss) // 2] if rmss else 0
    med_f0 = f0s[len(f0s) // 2] if f0s else 0
    print(f"files={len(rows)} median speechRMS={med_rms:.1f}dB medianF0={med_f0:.0f}Hz")
    bad = 0
    for r in rows:
        extra = []
        if "rms" in r and abs(r["rms"] - med_rms) > 3: extra.append(f"LEV({r['rms']:.1f})")
        if r.get("f0") and med_f0 and abs(r["f0"] - med_f0) / med_f0 > 0.18: extra.append(f"F0({r['f0']:.0f})")
        fl = r["flags"] + extra
        hard = [f for f in fl if f.startswith(("CLIP", "TAILCUT", "GAP"))]
        if fl:
            bad += 1
            print(f"{r['file']:14s} dur={r['dur']:.2f}s rms={r.get('rms', 0):.1f} f0={r.get('f0', 0):.0f}  {' '.join(fl)}{'  <<< HARD' if hard else ''}")
    print(f"flagged {bad}/{len(rows)}")

if __name__ == "__main__":
    main()
