"""Clone the 4 pen-cap-hole VO lines with OmniVoice.

Same approved profile as every shipped video (assets/voice/reference-voice.wav,
language=te, guidance=2.0, speed=0.85, num_step=24, float32 CPU via workflow env).
Dialogue text is the user's supplied script VERBATIM (Telugu script, unchanged).
Usage: python clone_lines.py -> vo/line01..04.wav
Runs in GitHub Actions (.github/workflows/clone-pen-cap-vo.yml).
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

def wav_dur(p):
    import soundfile as sf
    info = sf.info(str(p))
    return info.frames / info.samplerate

def main():
    texts = [l.strip() for l in (ROOT / "vo" / "lines-te.txt").read_text(encoding="utf-8").splitlines() if l.strip()]
    assert len(texts) == 4, len(texts)
    ref_audio = REPO / "assets" / "voice" / "reference-voice.wav"
    ref_text = (REPO / "assets" / "voice" / "reference-voice.txt").read_text(encoding="utf-8").strip()
    print(f"Loading OmniVoice on cpu (dtype={tts_dtype_name('cpu')}) ...", flush=True)
    t0 = time.time()
    model = OmniVoice.from_pretrained(
        "k2-fsa/OmniVoice", device_map="cpu",
        dtype=getattr(torch, tts_dtype_name("cpu")), allow_tokenizer_fallback=True)
    print(f"Model loaded in {time.time()-t0:.0f}s; building clone prompt ...", flush=True)
    prompt = model.create_voice_clone_prompt(ref_audio=str(ref_audio), ref_text=ref_text)
    for i, text in enumerate(texts):
        start = time.time()
        audios = model.generate(text=text, language="te", voice_clone_prompt=prompt,
                                seed=5001 + i, num_step=24, guidance_scale=2.0, speed=0.85,
                                denoise=True, postprocess_output=True)
        out = ROOT / "vo" / f"line{i+1:02d}.wav"
        save_audio(str(out), audios[0], model.sampling_rate, bits_per_sample=16)
        print(f"{out.name}: {wav_dur(out):.2f}s audio, generated in {time.time()-start:.0f}s", flush=True)
    print("DONE", flush=True)

if __name__ == "__main__":
    main()
