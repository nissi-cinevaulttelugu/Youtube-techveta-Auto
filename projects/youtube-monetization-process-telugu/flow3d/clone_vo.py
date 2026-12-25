"""Generate the cloned VO with OmniVoice (bundled in voice-studio/).

Clone source is ONLY the user's approved sample:
  assets/voice/reference-voice.wav + assets/voice/reference-voice.txt
Target text is vo/script-te.txt — the approved vo/script.txt lines
transliterated to Telugu script so the multilingual clone model
pronounces them correctly (same words, same order, same grouping as
make_edit.py: part1=lines1-3, part2=4-6, part3=7-9, part4=10-13,
part5=14-18, part6=19-22, part7=23-25).

Usage (from repo root, PYTHONPATH must include voice-studio):
  python clone_vo.py test   # line 1 only -> vo/test-line.wav
  python clone_vo.py full   # test line + vo/part1.wav..part7.wav

One clone prompt + identical settings (num_step=16, guidance=2.0,
speed=1.0, language=te) for every line. Runs on CPU in GitHub Actions
(.github/workflows/clone-monetization-vo.yml); outputs are uploaded
as the run artifact and downloaded back into vo/.
"""
import sys, time, wave
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO = ROOT.parents[2]
sys.path.insert(0, str(REPO / "voice-studio"))

import torch  # noqa: E402
from omnivoice.models.omnivoice import OmniVoice  # noqa: E402
from omnivoice.utils.audio import save_audio  # noqa: E402
from omnivoice.utils.dtype import tts_dtype_name  # noqa: E402

PART_OF_LINE = [0,0,0, 1,1,1, 2,2,2, 3,3,3,3, 4,4,4,4,4, 5,5,5,5, 6,6,6]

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
            num_step=16,
            guidance_scale=2.0,
            speed=1.0,
            denoise=True,
            postprocess_output=True,
        )
        save_audio(str(out), audios[0], model.sampling_rate, bits_per_sample=16)
        print(f"{out.name}: {wav_dur(out):.2f}s audio, generated in {time.time()-start:.0f}s", flush=True)

    gen(texts[0], ROOT / "vo" / "test-line.wav", seed=1001)
    if mode == "full":
        for part in range(7):
            part_text = " ".join(texts[i] for i, p in enumerate(PART_OF_LINE) if p == part)
            gen(part_text, ROOT / "vo" / f"part{part+1}.wav", seed=1001 + part)
    print("DONE", flush=True)

if __name__ == "__main__":
    main()
