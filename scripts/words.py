"""Word timestamps for a voiceover (faster-whisper, numpy input so the broken PyAV build is never used).

    python -I words.py vo.wav out.words.json [--lang hi]

Writes [{"w": "word", "s": 0.12, "e": 0.40}, ...]. For Hinglish VO keep --lang hi:
whisper then writes Devanagari, so pass --roman to get latin script words (it re-runs with
an English-script prompt). Captions in this style are ROMAN Hinglish ("Dekho, yeh hai Dubai...").
"""
import json, subprocess, sys, wave, os, tempfile
import numpy as np


def load16k(path):
    tmp = os.path.join(tempfile.gettempdir(), "_fx_words16k.wav")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", path, "-ac", "1", "-ar", "16000", tmp], check=True)
    w = wave.open(tmp)
    return np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768


def main():
    a = sys.argv[1:]
    src, out = a[0], a[1]
    lang = a[a.index("--lang") + 1] if "--lang" in a else "hi"
    roman = "--roman" in a
    from faster_whisper import WhisperModel
    m = WhisperModel("small", device="cpu", compute_type="int8")
    kw = dict(language=lang, word_timestamps=True)
    if roman:
        kw["initial_prompt"] = "Hinglish in roman script: Dekho, yeh hai Dubai mein kaam karne wala Ramesh. Phir hawaladar paisa bhejega."
    segs, _ = m.transcribe(load16k(src), **kw)
    words = [{"w": w.word.strip(), "s": round(w.start, 3), "e": round(w.end, 3)} for s in segs for w in s.words]
    json.dump(words, open(out, "w", encoding="utf-8"), ensure_ascii=False, indent=0)
    print(f"{len(words)} words -> {out}")


if __name__ == "__main__":
    main()
