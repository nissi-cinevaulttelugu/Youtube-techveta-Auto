# Reference voice — the user's own voice (clone source)

**Rule (locked 2026-12-25):** every video's narration (VO) must be the user's **own cloned
voice**, cloned from the reference file in this folder. No generic/stock TTS voice may ship
as the final VO without telling the user first.

- **Expected file:** `reference-voice.wav` (or `.mp3`) in this folder — the user's clean
  voice sample used as the cloning reference in `voice-studio/` (VoiceStudio).
- **User-designated source (2026-12-25):** the user's TechVeta Short
  `https://youtube.com/shorts/rUOBt0tkWj8` ("Jio Hotstar Subscription every month just 1₹
  Rupees #shorts", 15 s, Telugu). Transcript heard in it: *"So guys, literally nijam
  chepthunna. So Jio Hotstar prati nela oka rupayiki..."* — fast, casual creator energy.
- **Status: APPROVED & LOCKED (2026-12-25) — this is THE final reference voice.** The user
  explicitly fixed/approved this exact sample ("fix ade, ippudu icchina voice ne approval
  cheyyu"). Do NOT ask for a re-record or a longer sample; the clone for every video is made
  from this file. It is replaced only if the user explicitly supplies a new sample.
  QA measured 2026-12-25: original 15.42 s, peak -15.5 dBFS, **0 clipped samples**, speech
  RMS -29.8 dBFS vs noise floor -50.0 dBFS (**≈20 dB SNR**), 59.7 % speech frames with clean
  natural pauses, no music bed/intro bursts (LRA 2.3 LU) — pass for zero-shot cloning.
  The user uploaded the Short's audio to Drive
  (`Jio Hotstar Subscription..._shorts.m4a`, Drive id `1v8S1YnO-6A_rvntbFDanNwTe9kfcfvDV`,
  250,331 bytes). Measured: 15.42 s, AAC 44.1 kHz stereo, very quiet (integrated
  **-29.3 LUFS**, peak -15.5 dB, clean speech pauses, no music intro/outro).
- **Clone-ready files in this folder:**
  - `reference-voice.wav` — prepared from the original: head/tail trimmed (speech
    0.61-14.87 s), downmixed mono 44.1 kHz, loudness-normalised to ≈ -16 LUFS
    (TP -1.5). 14.6 s. Use THIS file as the cloning reference.
  - `reference-voice-original.m4a` — untouched upload, kept as-is.
  - `reference-voice.txt` — exact transcript of the sample (Telugu script), for the
    `--ref-text` argument of the clone command.

## What to supply (best clone quality)

1. **Best:** a fresh clean recording — 30-60 seconds, only your voice, no music/SFX/noise,
   phone/room-quiet, normal speaking energy (like the Short). WAV 44.1 kHz mono if possible;
   MP3 is fine too.
2. **Acceptable:** the Short's voice track trimmed music-free (15 s works, clone will be
   weaker than from 30-60 s clean audio; re-supply a longer sample later improves it).

## Generate the clone VO (VoiceStudio, on the user's machine)

The clone models download/run locally in the installed VoiceStudio app — generation
cannot run in the agent sandbox (no GPU/model network there). Two commands, once the
app is installed (`voice-studio/README-ADD.md`):

```bash
# 1) Create the ONE reusable clone profile from the prepared sample:
voicestudio voices clone --name TechVeta --language Telugu \
  --audio assets/voice/reference-voice.wav \
  --ref-text "$(cat assets/voice/reference-voice.txt)"

# 2) Per video: speak the approved script lines with that voice:
voicestudio speak --voice TechVeta --language Telugu \
  --text-file <project>/vo/script.txt -o <project>/vo/vo.wav
```

App UI equivalent: Voice cloning → add reference recording (`reference-voice.wav`,
transcript from `reference-voice.txt`) → name it `TechVeta` → generate per line.
Upload the generated WAV(s) back (Drive/workspace); they drop into the project as
`vo/part*.wav` / `vo.wav` and the video is finished with that voice. This approved sample
is final — do not request a re-record; only a new user-supplied sample replaces it.

## Zero-mismatch voice QA (locked 2026-12-25)

User's rule: **voice ekkada miss match avvakoodadhu — mistakes/errors raakoodadhu, exact ga
ravali.** Enforced on every video:

1. **One clone profile only** (`TechVeta`, from the approved `reference-voice.wav`), same
   engine + settings for every line and every video. Never re-create the profile mid-project,
   never mix in stock voices, never change pitch/speed settings between lines.
2. **Test line first:** generate ONE line as a timbre/energy audition; the user approves it
   before the full VO batch is generated.
3. **Per-line QA before edit (listen/check every generated line):** every word of the approved
   script spoken exactly — no swallowed/repeated/mumbled words, no wrong pronunciation of
   Telugu words, English tech terms or numbers, no clicks/metallic/pitch-jump artifacts,
   loudness and energy consistent with the reference and neighbouring lines. Any failed line
   is regenerated with the same profile/settings and re-checked. A mismatched line never
   ships — fix it, don't work around it in the edit.
4. **Text discipline:** the approved `script.txt` is the single source of truth for VO —
   numbers spelled as spoken, English words in Latin, punctuation placed for pauses. No
   ad-libs or wording changes during generation.
5. **Sync:** VO line timings drive the shot/title plan; each VO phrase must sit under its
   own visual beat/title. Wrong line under wrong scene = error → re-time/re-render.
6. **Master check:** listen-through of the final mix, -14 LUFS, no clipping; log any failed
   + regenerated lines in the project notes.

## Voice style to preserve (from the reference Short)

- Telugu-first, Roman/Telugu-script friendly, English tech words mixed in ("subscription",
  "process", "follow").
- Casual creator openings ("So guys, literally nijam chepthunna..."), short punchy lines,
  direct CTA energy ("Follow chesthene DM vasthadhi. Marchipovaddu.").
- Keep the same pace/energy in generated VO; one consistent clone for every video.

## Guardrails

- Clone **only** the user's own supplied voice sample, for the user's own channel videos.
  Never clone a third-party/person-from-a-video voice.
- If the clone fails or sounds wrong, tell the user and show a sample before rendering the
  full video — do not silently fall back to a stock voice.

## Post-clean every generated line (background-noise fix, 2026-12-25)

Cloned lines carry the reference sample's room tone (measured pause RMS
≈ -38 dBFS, mostly <300 Hz rumble). Before mixing, clean every line with
`fix_audio.clean_line` (monetization project): highpass 80 Hz ×2 +
afftdn=nr=12:nf=-45 + head/tail hiss replaced by silence at the SAME
positions (no gating — word onsets/tails untouched, timings unchanged).
Then master with measured two-pass loudnorm to -14.0 LUFS / TP -1.5; never
use a limiter with makeup gain (it raises the noise floor).
