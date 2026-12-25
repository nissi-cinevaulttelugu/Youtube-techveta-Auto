"""prep_free_assets.py — free local assets for build_edit.py (NO Google Flow credits).

Creates:
- vo.wav            : vo/part1..7.wav joined with GAP seconds of silence (matches make_edit.GAP)
- stills/face_hook_bottom.png : creator still padded so the face sits low in the split bottom
                      half and the caption band stays clear of the face
- clips/hook_top.mp4 / clips/hook_bottom.mp4 : looped stills for the split hook shot
- vo/bgm.wav        : soft synth pad (the edit ducks it to -27 dB under the VO)
- sfx/{pop,whoosh,cash,impact}.wav : tiny synth SFX
Run: python3 prep_free_assets.py   (needs ffmpeg on PATH or pip package imageio-ffmpeg)
"""
import json, shutil, subprocess, wave
from pathlib import Path

import numpy as np
from PIL import Image

from make_edit import GAP

ROOT = Path(__file__).resolve().parent
SR = 24000


def ffmpeg_exe():
    ff = shutil.which("ffmpeg")
    if ff:
        return ff
    import imageio_ffmpeg
    return imageio_ffmpeg.get_ffmpeg_exe()


def write_wav(path, data):
    pcm = (np.clip(data, -1, 1) * 32767).astype("<i2")
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes(pcm.tobytes())


def main():
    tim = json.loads((ROOT / "timings.json").read_text(encoding="utf-8"))
    total = tim["total"]
    l1_dur = tim["lines"][0]["t1"] - tim["lines"][0]["t0"]

    # --- VO concat with GAP silence between parts ---
    parts, params = [], None
    for i in range(1, 8):
        with wave.open(str(ROOT / "vo" / f"part{i}.wav")) as w:
            params = w.getparams()
            parts.append(w.readframes(w.getnframes()))
    silence = b"\x00\x00" * int(GAP * params.framerate)
    with wave.open(str(ROOT / "vo.wav"), "wb") as out:
        out.setparams(params)
        for i, f in enumerate(parts):
            out.writeframes(f)
            if i < len(parts) - 1:
                out.writeframes(silence)
    print("vo.wav written")

    # --- padded creator still for split-hook bottom (face low, caption band clear) ---
    face = Image.open(ROOT / "stills/face_creator.jpg").convert("RGB")
    face = face.resize((int(face.width * 620 / face.height), 620), Image.LANCZOS)
    bg = face.getpixel((face.width - 5, 5))
    canvas = Image.new("RGB", (900, 800), bg)
    canvas.paste(face, ((900 - face.width) // 2, 180))
    canvas.save(ROOT / "stills/face_hook_bottom.png")
    print("stills/face_hook_bottom.png written")

    # --- loop clips for the split hook ---
    ff = ffmpeg_exe()
    for src, dst in [("stills/s01_hook_3d.jpg", "clips/hook_top.mp4"),
                     ("stills/face_hook_bottom.png", "clips/hook_bottom.mp4")]:
        cmd = [ff, "-y", "-loop", "1", "-framerate", "30", "-i", str(ROOT / src),
               "-t", f"{l1_dur + 0.6:.2f}", "-vf",
               "scale=720:1280:force_original_aspect_ratio=increase,crop=720:1280",
               "-c:v", "libx264", "-preset", "ultrafast", "-pix_fmt", "yuv420p", str(ROOT / dst)]
        subprocess.run(cmd, check=True, capture_output=True)
        print("loop:", dst)

    # --- synth SFX + BGM ---
    sfxdir = ROOT / "sfx"; sfxdir.mkdir(exist_ok=True)
    t = np.arange(int(0.12 * SR)) / SR
    write_wav(sfxdir / "pop.wav", np.sin(2 * np.pi * (900 - 600 * (t / 0.12)) * t) * np.exp(-t * 28) * 0.8)
    t = np.arange(int(0.45 * SR)) / SR
    rng = np.random.default_rng(7)
    sm = np.convolve(rng.standard_normal(len(t)), np.ones(40) / 40, mode="same")
    write_wav(sfxdir / "whoosh.wav", sm * (np.sin(np.pi * t / 0.45) ** 2) * 0.9)
    t = np.arange(int(0.4 * SR)) / SR; cash = np.zeros_like(t)
    for j, f0 in enumerate((1800, 2400, 3100)):
        s = j * 0.09; m = (t >= s) & (t < s + 0.1)
        cash[m] += np.sin(2 * np.pi * f0 * t[m]) * np.exp(-(t[m] - s) * 30) * 0.5
    write_wav(sfxdir / "cash.wav", cash)
    t = np.arange(int(0.6 * SR)) / SR
    write_wav(sfxdir / "impact.wav", np.sin(2 * np.pi * (130 - 90 * (t / 0.6)) * t) * np.exp(-t * 7) * 0.85)

    dur = total + 2
    t = np.arange(int(dur * SR)) / SR
    chords = [[110, 165, 220, 261.6], [87.3, 130.8, 174.6, 220],
              [130.8, 164.8, 196, 261.6], [98, 146.8, 196, 246.9]]
    seg = dur / 4; bgm = np.zeros_like(t)
    for i, ch in enumerate(chords):
        m = (t >= i * seg) & (t < (i + 1) * seg)
        tt = t[m] - i * seg
        fade = np.minimum(1, np.minimum(tt / 1.5, (seg - tt) / 1.5))
        for f in ch:
            bgm[m] += (np.sin(2 * np.pi * f * tt) + 0.4 * np.sin(2 * np.pi * f * 2 * tt)) * fade
    bgm = bgm / (np.max(np.abs(bgm)) + 1e-9) * 0.20
    write_wav(ROOT / "vo/bgm.wav", bgm)
    print("sfx + bgm written")


if __name__ == "__main__":
    main()
