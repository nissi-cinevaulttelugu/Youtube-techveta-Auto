"""Voice-fix sample generator (master voice rules enforcement).

For each target line: generate 3 attempts (different seeds, same locked
TechVeta settings: te / speed 0.85 / num_step 24 / guidance 2.0), QA-score
every attempt (clipping, tail-cut, internal dropout gaps, speech level),
keep the best, then post-process: 8ms fades, speech-RMS normalize to
-16 dBFS (gain capped +-6 dB), peak limit to -1 dBFS, 50ms silence pad.
Outputs vo/fixsample/<tag>_try{1,2,3}.wav, <tag>_best.wav, plus
sample_new.wav (bests concatenated) and sample_old.wav (current lines).
Runs via .github/workflows/clone-voice-fix-sample.yml (Actions CPU).
"""
import math, sys, time, wave
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent
REPO = ROOT.parents[2]
sys.path.insert(0, str(REPO / "voice-studio"))

import torch  # noqa: E402
from omnivoice.models.omnivoice import OmniVoice  # noqa: E402
from omnivoice.utils.audio import save_audio  # noqa: E402
from omnivoice.utils.dtype import tts_dtype_name  # noqa: E402

SPEED = 0.85
NUM_STEP = 24
TARGET_RMS_DB = -16.0

# (tag, lang-file, line index 1-based, sample old file)
TARGETS = [
    ("s1_line04", "shorts/vo/s1/script-te.txt", 4, "shorts/vo/s1/line04.wav"),
    ("long_line56", "vo/script-te.txt", 56, "vo/line56.wav"),
    ("long_extra14", "vo/extra-te.txt", 14, "vo/extra14.wav"),
    ("long_line19", "vo/script-te.txt", 19, "vo/line19.wav"),
    ("s3_line05", "shorts/vo/s3/script-te.txt", 5, "shorts/vo/s3/line05.wav"),
    ("control_line01", "vo/script-te.txt", 1, "vo/line01.wav"),
]

# Master-rule variant: English/tech words in Latin script (natural accent),
# Telugu words in Telugu script. try3 uses this text per target.
MIXED = {
    "s1_line04": "Eligible అయిన వెంటనే apply చెయ్యండి.",
    "long_line56": "Next video లో daily plan table ఇస్తాను. Follow చెయ్యండి, TechVeta!",
    "long_extra14": "Gap చిన్నగా ఉంటే daily పది నుండి పదిహేను hours target పెట్టుకోండి.",
    "long_line19": "1000 ని 35 తో భాగిస్తే, రోజుకి 29 hours కావాలి.",
    "s3_line05": "Public live streams, replay కూడా count అవుతాయి.",
    "control_line01": "February 1, 2027 నుండి YouTube monetization rule మారుతోంది.",
}

def frame_db(x, sr):
    fl = max(64, int(sr * 0.02))
    n = len(x) // fl
    frames = x[:n*fl].reshape(n, fl)
    ms = (frames.astype(np.float64) ** 2).mean(axis=1)
    return 10 * np.log10(ms + 1e-12), fl / sr

def analyze(x, sr):
    """x: float array in [-1,1]. Returns dict + penalty score (lower better)."""
    fdb, fsec = frame_db(x, sr)
    noise = np.percentile(fdb, 10)
    thr = max(noise + 10, -48)
    idx = np.where(fdb > thr)[0]
    if len(idx) == 0:
        return {"penalty": 999, "why": "NOSPEECH"}
    first, last = int(idx[0]), int(idx[-1])
    tail_ms = (len(fdb) - 1 - last) * fsec * 1000
    head_ms = first * fsec * 1000
    gaps, run = [], 0
    for i in range(first, last + 1):
        if fdb[i] <= thr: run += 1
        elif run: gaps.append(run * fsec); run = 0
    maxgap = max(gaps) if gaps else 0.0
    clip = int((np.abs(x) >= 0.999).sum())
    sp = fdb[idx]
    rms_db = 10 * math.log10(float((10 ** (sp / 10)).mean()))
    pen = 0.0; why = []
    if clip: pen += 10 + clip; why.append(f"CLIP{clip}")
    if tail_ms < 80: pen += 8; why.append(f"TAILCUT{tail_ms:.0f}ms")
    if head_ms < 20: pen += 2; why.append("HEADHARD")
    if maxgap > 0.6: pen += 6 + maxgap * 4; why.append(f"GAP{maxgap:.2f}")
    elif maxgap > 0.45: pen += 2; why.append(f"gap{maxgap:.2f}")
    pen += abs(rms_db + 16) * 0.3
    return {"penalty": pen, "rms": rms_db, "maxgap": maxgap, "tail_ms": tail_ms,
            "clip": clip, "why": ",".join(why) or "OK"}

def postprocess(x, sr):
    x = x.astype(np.float64).copy()
    # speech RMS normalize (cap +-6 dB to -16 dBFS)
    fdb, _ = frame_db(x, sr)
    thr = max(np.percentile(fdb, 10) + 10, -48)
    sp = fdb[fdb > thr]
    if len(sp):
        cur = 10 * math.log10(float((10 ** (sp / 10)).mean()))
        g = np.clip(TARGET_RMS_DB - cur, -6, 6)
        x *= 10 ** (g / 20)
    # peak limit -1 dBFS
    peak = np.max(np.abs(x)) if len(x) else 0
    if peak > 0.891:
        x *= 0.891 / peak
    # 8ms fades + 50ms pads (prevents clicks / hard cuts at joins)
    f = int(sr * 0.008)
    if len(x) > 2 * f:
        ramp = np.linspace(0, 1, f)
        x[:f] *= ramp; x[-f:] *= ramp[::-1]
    pad = int(sr * 0.05)
    x = np.concatenate([np.zeros(pad), x, np.zeros(pad)])
    return x

def to_float(audios0):
    x = audios0
    if hasattr(x, "detach"):
        x = x.detach().cpu().numpy()
    x = np.asarray(x, dtype=np.float64).reshape(-1)
    if np.max(np.abs(x)) > 2:  # int16 range
        x = x / 32768.0
    return x

def save_wav16(p, x, sr):
    xi = np.clip(np.round(x * 32767), -32768, 32767).astype(np.int16)
    with wave.open(str(p), "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr)
        w.writeframes(xi.tobytes())

def read_wav_float(p):
    with wave.open(str(p)) as w:
        ch, sr, n = w.getnchannels(), w.getframerate(), w.getnframes()
        raw = w.readframes(n)
    x = np.frombuffer(raw, dtype=np.int16).astype(np.float64) / 32768.0
    if ch == 2: x = x[::2]
    return x, sr

def main():
    out_dir = ROOT / "vo" / "fixsample"; out_dir.mkdir(parents=True, exist_ok=True)
    ref_audio = REPO / "assets" / "voice" / "reference-voice.wav"
    ref_text = (REPO / "assets" / "voice" / "reference-voice.txt").read_text(encoding="utf-8").strip()
    print(f"Loading OmniVoice on cpu (dtype={tts_dtype_name('cpu')}) ...", flush=True)
    t0 = time.time()
    model = OmniVoice.from_pretrained(
        "k2-fsa/OmniVoice", device_map="cpu",
        dtype=getattr(torch, tts_dtype_name("cpu")), allow_tokenizer_fallback=True)
    print(f"Model loaded in {time.time()-t0:.0f}s; building clone prompt ...", flush=True)
    prompt = model.create_voice_clone_prompt(ref_audio=str(ref_audio), ref_text=ref_text)
    sr = model.sampling_rate

    report = []
    new_parts, old_parts, mixed_parts = [], [], []
    for ti, (tag, langfile, lineno, oldrel) in enumerate(TARGETS):
        texts = [l.strip() for l in (ROOT / langfile).read_text(encoding="utf-8").splitlines() if l.strip()]
        text = texts[lineno - 1]
        seed_a = 9101 + ti * 100
        attempts = [(text, seed_a, "telugu"), (text, seed_a + 17, "telugu"),
                    (MIXED[tag], seed_a, "mixed")]
        best = None; mixed_x = None
        for ai, (atext, seed, kind) in enumerate(attempts):
            start = time.time()
            audios = model.generate(text=atext, language="te", voice_clone_prompt=prompt, seed=seed,
                                    num_step=NUM_STEP, guidance_scale=2.0, speed=SPEED,
                                    denoise=True, postprocess_output=True)
            x = to_float(audios[0])
            a = analyze(x, sr)
            save_wav16(out_dir / f"{tag}_try{ai+1}.wav", x, sr)
            print(f"{tag} try{ai+1}({kind}) seed={seed}: pen={a['penalty']:.1f} {a['why']} "
                  f"rms={a.get('rms', 0):.1f} gap={a.get('maxgap', 0):.2f} ({time.time()-start:.0f}s)", flush=True)
            if kind == "mixed":
                mixed_x = x
                save_wav16(out_dir / f"{tag}_mixed.wav", postprocess(x, sr), sr)
            if best is None or a["penalty"] < best[0]["penalty"]:
                best = (a, x, ai + 1)
        a, x, anum = best
        y = postprocess(x, sr)
        save_wav16(out_dir / f"{tag}_best.wav", y, sr)
        report.append(f"{tag}: best=try{anum} pen={a['penalty']:.1f} {a['why']} rms={a.get('rms',0):.1f} gap={a.get('maxgap',0):.2f}")
        new_parts.append(y)
        mixed_parts.append(postprocess(mixed_x, sr))
        ox, osr = read_wav_float(ROOT / oldrel)
        old_parts.append(ox)
        print(f"{tag} BEST=try{anum} -> {report[-1]}", flush=True)

    gap = np.zeros(int(sr * 0.35))
    def cat(parts):
        out = []
        for i, p in enumerate(parts):
            if i: out.append(gap)
            out.append(p)
        return np.concatenate(out)
    save_wav16(out_dir / "sample_new.wav", cat(new_parts), sr)
    save_wav16(out_dir / "sample_mixed.wav", cat(mixed_parts), sr)
    # old parts are at original sr (24000 == model sr expected); resample-safe concat at sr
    save_wav16(out_dir / "sample_old.wav", cat(old_parts), sr)
    (out_dir / "report.txt").write_text("\n".join(report) + "\n", encoding="utf-8")
    print("DONE\n" + "\n".join(report), flush=True)

if __name__ == "__main__":
    main()
