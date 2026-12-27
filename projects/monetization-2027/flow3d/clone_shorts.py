"""Generate cloned VO for the 3 Shorts (monetization-2027) — per-line.

Same TechVeta profile/settings as every other video (language=te,
speed=0.85, num_step=24, guidance=2.0, float32 CPU, PCM16).
Texts: shorts/vo/s{1,2,3}/script-te.txt (10 lines each, Telugu script).
Outputs: shorts/vo/sX/line01.wav..line10.wav (+ test line from s1).
Seeds: s1 7001+i, s2 7101+i, s3 7201+i.
Runs on CPU in GitHub Actions (.github/workflows/clone-monetization-2027-shorts-vo.yml).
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
SEED0 = {"s1": 7001, "s2": 7101, "s3": 7201}

def wav_dur(p):
    import soundfile as sf
    info = sf.info(str(p))
    return info.frames / info.samplerate

def main():
    mode = sys.argv[1] if len(sys.argv) > 1 else "test"
    assert mode in ("test", "full"), mode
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
    print(f"Model loaded in {time.time()-t0:.0f}s; building clone prompt ...", flush=True)
    prompt = model.create_voice_clone_prompt(ref_audio=str(ref_audio), ref_text=ref_text)

    def gen(text, out, seed):
        start = time.time()
        audios = model.generate(
            text=text, language="te", voice_clone_prompt=prompt, seed=seed,
            num_step=NUM_STEP, guidance_scale=2.0, speed=SPEED,
            denoise=True, postprocess_output=True,
        )
        save_audio(str(out), audios[0], model.sampling_rate, bits_per_sample=16)
        print(f"{out}: {wav_dur(out):.2f}s, generated in {time.time()-start:.0f}s", flush=True)

    shorts = ["s1", "s2", "s3"]
    first = True
    for s in shorts:
        vo_dir = ROOT / "shorts" / "vo" / s
        texts = [l.strip() for l in (vo_dir / "script-te.txt").read_text(encoding="utf-8").splitlines() if l.strip()]
        assert len(texts) == 10, (s, len(texts))
        if mode == "full" or first:
            gen(texts[0], vo_dir / "line01.wav", seed=SEED0[s])
            if first:
                shutil.copyfile(vo_dir / "line01.wav", vo_dir / "test-line.wav")
                first = False
        if mode == "full":
            for i in range(1, 10):
                gen(texts[i], vo_dir / f"line{i+1:02d}.wav", seed=SEED0[s] + i)
    print("DONE", flush=True)

if __name__ == "__main__":
    main()
