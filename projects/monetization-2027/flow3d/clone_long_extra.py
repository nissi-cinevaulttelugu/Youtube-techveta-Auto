"""Extra VO lines for the monetization-2027 LONG video (48 lines -> ~7 min).

Batch a = extras 01-24 (seeds 8001+i), batch b = extras 25-48 (seeds 8001+i
global). Same TechVeta profile/settings (te, speed 0.85, num_step 24,
guidance 2.0, float32 CPU, PCM16) as every other video.
Texts: vo/extra-te.txt (48 lines, in final-appearance order E01..E48).
Outputs: vo/extra01.wav..extra48.wav (only the batch slice).
Usage: python clone_long_extra.py <mode> <batch>   (batch = a | b)
Runs via .github/workflows/clone-monetization-2027-long-extra-vo.yml.
"""
import sys, time
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO = ROOT.parents[2]
sys.path.insert(0, str(REPO / "voice-studio"))

import torch  # noqa: E402
from omnivoice.models.omnivoice import OmniVoice  # noqa: E402
from omnivoice.utils.audio import save_audio  # noqa: E402
from omnivoice.utils.dtype import tts_dtype_name  # noqa: E402

SPEED = 0.85
NUM_STEP = 24

def wav_dur(p):
    import soundfile as sf
    info = sf.info(str(p))
    return info.frames / info.samplerate

def main():
    mode = sys.argv[1] if len(sys.argv) > 1 else "full"
    batch = sys.argv[2] if len(sys.argv) > 2 else "a"
    assert mode in ("test", "full") and batch in ("a", "b"), (mode, batch)
    texts = [l.strip() for l in (ROOT / "vo" / "extra-te.txt").read_text(encoding="utf-8").splitlines() if l.strip()]
    assert len(texts) == 48, len(texts)
    lo, hi = (0, 24) if batch == "a" else (24, 48)
    ref_audio = REPO / "assets" / "voice" / "reference-voice.wav"
    ref_text = (REPO / "assets" / "voice" / "reference-voice.txt").read_text(encoding="utf-8").strip()
    print(f"Loading OmniVoice on cpu (dtype={tts_dtype_name('cpu')}) ...", flush=True)
    t0 = time.time()
    model = OmniVoice.from_pretrained(
        "k2-fsa/OmniVoice", device_map="cpu",
        dtype=getattr(torch, tts_dtype_name("cpu")), allow_tokenizer_fallback=True)
    print(f"Model loaded in {time.time()-t0:.0f}s; building clone prompt ...", flush=True)
    prompt = model.create_voice_clone_prompt(ref_audio=str(ref_audio), ref_text=ref_text)

    def gen(text, out, seed):
        start = time.time()
        audios = model.generate(text=text, language="te", voice_clone_prompt=prompt, seed=seed,
                                num_step=NUM_STEP, guidance_scale=2.0, speed=SPEED,
                                denoise=True, postprocess_output=True)
        save_audio(str(out), audios[0], model.sampling_rate, bits_per_sample=16)
        print(f"{out.name}: {wav_dur(out):.2f}s, generated in {time.time()-start:.0f}s", flush=True)

    idxs = range(lo, hi) if mode == "full" else range(lo, lo + 1)
    for i in idxs:
        gen(texts[i], ROOT / "vo" / f"extra{i+1:02d}.wav", seed=8001 + i)
    print("DONE", flush=True)

if __name__ == "__main__":
    main()
