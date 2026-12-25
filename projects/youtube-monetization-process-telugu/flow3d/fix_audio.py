"""Rebuild the long video's audio track clean (background-noise fix).

User feedback: hiss/rumble behind the cloned voice (room tone reproduced
from the noisy reference prompt). Measured on vo/line*.wav: pause RMS
-38 dBFS, dominated by <300 Hz rumble (79% of pause energy <100 Hz).

Fix (timings/opus untouched — processed lines keep exact sample length and
speech positions, so shots/overlays/SFX stay in sync; video not re-rendered):
  1. highpass 80 Hz x2 (kills rumble/hum; voice fundamental untouched)
  2. afftdn=nr=12:nf=-45 (mild hiss trim under speech)
  3. head/tail hiss regions replaced with digital silence (same positions,
     15 ms ramps): samples before first-loud-60ms and after last-loud+150ms
  4. mix processed VO + SFX from edit.json (kit gains), NO alimiter/dynamic
     loudnorm pumping; final master = measured two-pass LINEAR loudnorm
     to -14.0 LUFS / TP -1.5.
Output: final_clean.mp4 (copy video stream, new audio) if given a video,
else clean_audio.m4a next to this script. Run: python3 fix_audio.py [video.mp4]
"""
import json, math, subprocess, sys, wave
from pathlib import Path

ROOT = Path(__file__).resolve().parent
FF = "/tmp/video-bin/ffmpeg"
SR = 24000

def read_wav(p):
    with wave.open(str(p)) as w:
        n, sr, ch = w.getnframes(), w.getframerate(), w.getnchannels()
        raw = w.readframes(n)
    import struct
    d = list(struct.unpack(f"<{n*ch}h", raw))
    if ch == 2: d = d[0::2]
    return d, sr

def write_wav(p, d, sr):
    import struct
    with wave.open(str(p), "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr)
        w.writeframes(struct.pack(f"<{len(d)}h", *d))

def clean_line(p, out):
    subprocess.run([FF, "-v", "error", "-y", "-i", str(p),
                    "-af", "highpass=f=80,highpass=f=80,afftdn=nr=12:nf=-45",
                    "-ar", str(SR), "-ac", "1", str(out)], check=True)
    d, sr = read_wav(out)
    n = len(d)
    win = int(sr * 0.025)
    # speech-level windows (hiss/breath sit below -37 dBFS); hysteresis walk-back
    levels = []
    for i in range(0, n - win, win):
        seg = d[i:i+win]
        levels.append(math.sqrt(sum(x*x for x in seg) / win) / 32768)
    loud = [i for i, v in enumerate(levels) if v > 0.016]  # -36 dBFS
    if not loud:
        return d, sr
    first = loud[0]
    while first > 0 and levels[first - 1] > 0.008:  # walk back through soft onset/breath
        first -= 1
    last = loud[-1]
    while last < len(levels) - 1 and levels[last + 1] > 0.008:
        last += 1
    head_end = max(0, first * win - int(sr * 0.06))
    tail_start = min(n, (last + 1) * win + int(sr * 0.15))
    ramp = int(sr * 0.015)
    for i in range(head_end):
        d[i] = 0
    for i in range(max(0, head_end - ramp), head_end):
        d[i] = int(d[i] * (i - max(0, head_end - ramp)) / ramp)
    for i in range(tail_start, n):
        d[i] = 0
    for i in range(tail_start, min(n, tail_start + ramp)):
        d[i] = int(d[i] * (1 - (i - tail_start) / ramp))
    write_wav(out, d, sr)
    return d, sr

def main():
    video = sys.argv[1] if len(sys.argv) > 1 else None
    cfg = json.loads((ROOT / "edit.json").read_text())
    dur = sum(float(s["dur"]) for s in cfg["shots"])
    tmp = ROOT / "_audioclean"; tmp.mkdir(exist_ok=True)
    # 1) clean lines (same length/positions as originals)
    cleaned = []
    for i in range(1, 26):
        src = ROOT / "vo" / f"line{i:02d}.wav"
        out = tmp / f"line{i:02d}.wav"
        clean_line(src, out)
        cleaned.append(out)
    # 2) assemble VO with GAP 0.35 (same as make_edit)
    GAP = 0.35
    sil = tmp / "_gap.wav"
    with wave.open(str(sil), "wb") as s:
        s.setnchannels(1); s.setsampwidth(2); s.setframerate(SR)
        s.writeframes(b"\x00\x00" * int(SR * GAP))
    ins = []
    for p in cleaned[:-1]: ins += ["-i", str(p), "-i", str(sil)]
    ins += ["-i", str(cleaned[-1])]
    graph = "".join(f"[{i}:a]aresample=48000[a{i}];" for i in range(len(ins)//2))
    graph += "".join(f"[a{i}]" for i in range(len(ins)//2)) + f"concat=n={len(ins)//2}:v=0:a=1[vo]"
    vo = tmp / "vo_clean.wav"
    subprocess.run([FF, "-v", "error", "-y", *ins, "-filter_complex", graph, "-map", "[vo]", "-ar", "48000", str(vo)], check=True)
    # 2b) static-gain VO to -15 LUFS integrated (kit balance, no dynamic pumping)
    r0 = subprocess.run([FF, "-i", str(vo), "-af", "loudnorm=I=-15:TP=-1.5:LRA=7:print_format=json", "-f", "null", "-"],
                        capture_output=True, text=True)
    m0 = json.loads(r0.stderr[r0.stderr.index("{"):][:r0.stderr.index("}") - r0.stderr.index("{") + 1])
    gain = max(-6.0, min(6.0, -15.0 - float(m0["input_i"])))
    print(f"VO integrated {m0['input_i']} -> static gain {gain:+.1f} dB")
    vo_g = tmp / "vo_gain.wav"
    subprocess.run([FF, "-v", "error", "-y", "-i", str(vo), "-af", f"volume={gain:+.1f}dB", str(vo_g)], check=True)
    vo = vo_g
    # 3) mix VO + SFX (kit gains), no limiter
    sfx = cfg["audio"]["sfx"]
    ins2 = ["-i", str(vo)]
    fc = ["[0:a]aformat=channel_layouts=stereo[vo]"]
    mix = ["[vo]"]
    for k, s in enumerate(sfx):
        fpath = (ROOT / s["file"]).resolve() if not Path(s["file"]).is_absolute() else Path(s["file"])
        ins2 += ["-i", str(fpath)]
        ms = int(s["t"] * 1000)
        fc.append(f"[{k+1}:a]aresample=48000,aformat=channel_layouts=stereo,volume={s.get('db', -8)}dB,adelay={ms}|{ms},apad,atrim=0:{dur}[s{k+1}]")
        mix.append(f"[s{k+1}]")
    fc.append(f"{''.join(mix)}amix=inputs={len(mix)}:normalize=0,atrim=0:{dur}[mix]")
    fcpath = tmp / "_fc.txt"; fcpath.write_text(";\n".join(fc))
    mixwav = tmp / "mix_clean.wav"
    subprocess.run([FF, "-v", "error", "-y", *ins2, "-filter_complex", fcpath.read_text(), "-map", "[mix]", "-ar", "48000", str(mixwav)], check=True)
    # 4) measured loudnorm (pass 1 measure, pass 2 linear apply)
    r = subprocess.run([FF, "-i", str(mixwav), "-af", "loudnorm=I=-14:TP=-1.5:LRA=7:print_format=json", "-f", "null", "-"],
                       capture_output=True, text=True)
    js = r.stderr[r.stderr.index("{"):]
    m = json.loads(js[:js.index("}") + 1])
    print("measured:", m["input_i"], m["input_tp"], m["input_lra"], m["input_thresh"], m["target_offset"])
    ln = (f"loudnorm=I=-14:TP=-1.5:LRA=7:measured_I={m['input_i']}:measured_TP={m['input_tp']}:"
          f"measured_LRA={m['input_lra']}:measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true")
    audio_m4a = tmp / "clean_audio.m4a"
    subprocess.run([FF, "-v", "error", "-y", "-i", str(mixwav), "-af", ln + ",aresample=48000",
                    "-c:a", "aac", "-b:a", "192k", str(audio_m4a)], check=True)
    # verify
    r = subprocess.run([FF, "-i", str(audio_m4a), "-af", "loudnorm=I=-14:TP=-1.5:LRA=7:print_format=summary", "-f", "null", "-"],
                       capture_output=True, text=True)
    for line in r.stderr.splitlines():
        if "Input Integrated" in line or "Input True Peak" in line: print(line.strip())
    if video:
        outv = ROOT / "final_clean.mp4"
        subprocess.run([FF, "-v", "error", "-y", "-i", video, "-i", str(audio_m4a),
                        "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "copy",
                        "-movflags", "+faststart", str(outv)], check=True)
        print("->", outv)
    else:
        print("->", audio_m4a)

if __name__ == "__main__":
    main()
