"""Generate the cloned VO with OmniVoice (bundled in voice-studio/) — v2 natural.

User feedback on v1 (part-wise, speed=1.0, num_step=16, bfloat16): too fast,
words cut/choppy, not human-like. Example style target: the user's reference
Short narration (natural creator pace, smooth sentences).

v2 fixes:
- PER-LINE generation (vo/line01.wav..line25.wav): no internal text chunking,
  so no mid-sentence cuts/crossfade artifacts; line timings become exact.
- speed=0.85 (natural pace ≈ example Short, vs v1 ~167 wpm rush).
- num_step=24 + float32 (workflow env OMNIVOICE_CPU_DTYPE=float32) for clean,
  human-sounding vocals instead of the rushed bfloat16 pass.
- Same clone prompt/settings for every line (language=te, guidance=2.0).

Clone source is ONLY the user's approved sample:
  assets/voice/reference-voice.wav + assets/voice/reference-voice.txt
Target text is vo/script-te.txt — the approved vo/script.txt lines
transliterated to Telugu script (same words/order).

Usage (from repo root, PYTHONPATH must include voice-studio):
  python clone_vo.py test   # line 1 only -> vo/line01.wav + vo/test-line.wav
  python clone_vo.py full   # all 25 lines -> vo/line01.wav..line25.wav
Runs on CPU in GitHub Actions (.github/workflows/clone-monetization-vo.yml).
"""
import shutil, sys, time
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
    mode = sys.argv[1] if len(sys.argv) > 1 else "test"
    assert mode in ("test", "full"), mode
    texts = [l.strip() for l in (ROOT / "vo" / "script-te.txt").read_text(encoding="utf-8").splitlines() if l.strip()]
    assert len(texts) == 25, len(texts)
    ref_audio = REPO / "assets" / "voice" / "reference-voice.wav"
    ref_text = (REPO / "assets" / "voice" / "reference-voice.txt").read_text(encoding="utf-8").strip()

    print(f"Loading OmniVoice on cpu (dtype={tts_dtype_name('cpu')}) ...", flush=True)
    t0 = time.time()
    model = OmniVoice.from_pretrained(
        "k2-fsa/OmniVoice",
        device_map="cpu",
        dtype=getattr(torch, tts_dtype_name("cpu")),
        allow_tokenizer_fallback=True,
    )
    print(f"Model loaded in {time.time()-t0:.0f}s; building clone prompt from {ref_audio} ...", flush=True)
    prompt = model.create_voice_clone_prompt(ref_audio=str(ref_audio), ref_text=ref_text)

    def gen(text, out, seed):
        start = time.time()
        audios = model.generate(
            text=text,
            language="te",
            voice_clone_prompt=prompt,
            seed=seed,
            num_step=NUM_STEP,
            guidance_scale=2.0,
            speed=SPEED,
            denoise=True,
            postprocess_output=True,
        )
        save_audio(str(out), audios[0], model.sampling_rate, bits_per_sample=16)
        print(f"{out.name}: {wav_dur(out):.2f}s audio, generated in {time.time()-start:.0f}s", flush=True)

    gen(texts[0], ROOT / "vo" / "line01.wav", seed=2001)
    shutil.copyfile(ROOT / "vo" / "line01.wav", ROOT / "vo" / "test-line.wav")
    if mode == "full":
        for i in range(1, 25):
            gen(texts[i], ROOT / "vo" / f"line{i+1:02d}.wav", seed=2001 + i)
    print("DONE", flush=True)

if __name__ == "__main__":
    main()
