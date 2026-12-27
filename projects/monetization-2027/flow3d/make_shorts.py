"""Build s1/s2/s3.json for the monetization-2027 Shorts (9:16, ~58s each).

VO: per-short cloned lines (10 base + 7 extra = 17 per Short,
shorts/vo/sX/lineNN.wav + extraNN.wav; seq order in SEQ below), cleaned via
fix_audio.clean_line, joined with GAP. Same format as the long video (slide
titles, topic-fit animated elements + matched SFX, music bed in audio.sfx).
Out: s1.mp4 / s2.mp4 / s3.mp4 (+ timings_sX.json).
Render: python3 -I ../../../scripts/build_edit.py sX.json
"""
import importlib.util, json, subprocess, sys, wave
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO = ROOT.parents[2]
GAP = 0.18  # shorts spec 55-62s; cleaned line tails keep perceived pauses natural
SFX_ROOT = "../../../assets/sfx/sfx-kit/sounds/"

spec = importlib.util.spec_from_file_location(
    "fix_audio", REPO / "projects/monetization-2027/flow3d/fix_audio.py")
fix_audio = importlib.util.module_from_spec(spec); spec.loader.exec_module(fix_audio)

W_=[255,255,255]; Y=[255,196,0]; G=[43,217,107]; C=[41,182,246]; R=[255,43,43]; PK=[255,105,180]; O=[255,140,0]
GREEN_BG=[22,163,74]; AMBER_BG=[245,158,11]; BLUE_BG=[2,132,199]; RED_BG=[220,38,38]; DARK_FG=[26,26,26]

def pill(text, x, y, bg, fg=None, size=46):
    o = {"type": "pill", "text": text, "x": x, "y": y, "size": size, "bg": bg, "in": "pop"}
    if fg: o["fg"] = fg
    return o
def counter(to, label, x, y, suffix="", color=(255,255,255), size=92, count_dur=1.2):
    return {"type": "counter", "to": to, "label": label, "suffix": suffix, "color": list(color),
            "size": size, "x": x, "y": y, "delay": 0.0, "count_dur": count_dur, "in": "fade"}
def bar(pct, label, x, y, color=(43,217,107), w=520, fixed_text=None, count_dur=1.4, size=42):
    o = {"type": "bar", "pct": pct, "label": label, "color": list(color), "w": w, "x": x, "y": y,
         "delay": 0.0, "count_dur": count_dur, "size": size, "in": "fade"}
    if fixed_text is not None:
        o["value_mode"] = "fixed_always"; o["fixed_text"] = fixed_text
    return o

CTA_LAST = [(0.3, pill("FULL PLAN LONG VIDEO LO", 540, 1520, BLUE_BG, size=42)),
            (0.9, {"type": "arrow", "size": 110, "x": 860, "y": 1340, "angle": 25, "in": "pop", "bob": True}),
            (1.5, pill("FOLLOW TECHVETA", 540, 1660, RED_BG, size=46))]

SEQ = {
 "s1": ["line01","line02","extra01","line03","extra02","line04","extra03","line05","extra04",
        "line06","line07","extra05","line08","extra06","line09","extra07","line10"],
 "s2": ["line01","extra01","line02","extra02","line03","line04","extra03","line05","extra04",
        "line06","extra05","line07","line08","extra06","line09","extra07","line10"],
 "s3": ["line01","line02","extra01","line03","extra02","line04","extra03","line05","extra04",
        "line06","extra05","line07","extra06","line08","line09","extra07","line10"],
}

# seg: (still, titles, elements, sfx[(off,file,db)]) — order matches SEQ
SHORTS = {
 "s1": [  # biggest mistake: waiting till Jan 31
  ("stills/v_worried.jpg", [("FEB 1 NUNDI",W_),("RULE MAARUTHUNDI!",R)],
   [(0.3, counter(8000, "WATCH HOURS", 770, 760, color=(255,43,43)))],
   [(0.0, "pops/pop-large-in.wav", -12), (0.3, "data/data-countup-medium.wav", -14)]),
  ("stills/v_shocked.jpg", [("KOTTHA VALLAKI",W_),("8000 HOURS KAVALI!",R)],
   [(0.3, pill("4000 KAADU!", 540, 1560, RED_BG, size=52))],
   [(0.0, "cinematic-hits/cinematic-slam-big.wav", -14), (0.3, "pops/pop-medium-in.wav", -13)]),
  ("stills/v_shocked.jpg", [("DOUBLE TARGET!",W_),("8000 HOURS",R)],
   [(0.3, pill("RETTIMPU TARGET!", 540, 1560, RED_BG, size=48))],
   [(0.0, "notifications/notification-attention-clear.wav", -13), (0.3, "pops/pop-medium-in.wav", -13)]),
  ("boards/board_s_calendar.jpg", [("CHAALA MANDI WAIT...",W_),("ADHE MISTAKE!",O)],
   [(0.3, {"type": "x", "size": 140, "x": 540, "y": 1560, "in": "pop"})],
   [(0.0, "notifications/notification-attention-clear.wav", -13), (0.3, "notifications/notification-error-clear.wav", -12)]),
  ("boards/board_s_calendar.jpg", [("FEB 1 TARVATHA",W_),("KOTTHA RULE EH!",O)],
   [(0.3, pill("NEW RULE APPLIES", 540, 1560, AMBER_BG, DARK_FG, size=44))],
   [(0.0, "whooshes/whoosh-fast-soft.wav", -15), (0.3, "pops/pop-small-in.wav", -13)]),
  ("stills/v_point.jpg", [("VENTANE APPLY",W_),("CHEYYANDI!",G)],
   [(0.3, pill("ELIGIBLE AYINA VENTANE", 540, 1560, GREEN_BG, size=44))],
   [(0.0, "interface/click-button-firm.wav", -13), (0.3, "notifications/notification-success-ding-ding.wav", -13)]),
  ("boards/board_s_earn.jpg", [("TERMS ACCEPT",W_),("MARCHIPOKANDI!",G)],
   [(0.3, pill("TERMS ACCEPT CHEYYANDI", 540, 1560, GREEN_BG, size=42))],
   [(0.0, "interface/click-button-medium.wav", -14), (0.3, "notifications/notification-success-pluck.wav", -14)]),
  ("boards/board_s_earn.jpg", [("REVIEW KI",W_),("~1 MONTH PADUTHUNDI",Y)],
   [(0.3, counter(30, "DAYS REVIEW ~", 770, 1500, suffix=" DAYS", color=(255,196,0)))],
   [(0.2, "data/data-countup-medium.wav", -14)]),
  ("stills/v_worried.jpg", [("VIOLATIONS UNTE",W_),("REJECT AVUTHUNDI!",R)],
   [(0.3, {"type": "x", "size": 130, "x": 420, "y": 1560, "in": "pop"}),
    (0.3, pill("REJECT RISK", 700, 1560, RED_BG, size=44))],
   [(0.0, "notifications/notification-error-soft.wav", -13), (0.3, "notifications/notification-error-clear.wav", -13)]),
  ("stills/v_scratch.jpg", [("PENDING APPLY?",W_),("CLEAR RULE LEDU",O)],
   [(0.3, pill("OFFICIAL GA CLEAR LEDU", 540, 1560, AMBER_BG, DARK_FG, size=42))],
   [(0.0, "whooshes/whoosh-fast-soft.wav", -15), (0.3, "pops/pop-small-in.wav", -13)]),
  ("stills/v_worried.jpg", [("LATE CHEYYAKANDI",W_),("RISK MEEDHE!",R)],
   [(0.3, pill("WAIT = RISK!", 540, 1560, RED_BG, size=54))],
   [(0.0, "notifications/notification-error-soft.wav", -13), (0.3, "notifications/notification-error-clear.wav", -13)]),
  ("stills/v_thumbsup.jpg", [("GAP TELISTE",W_),("PLAN THO FAST!",G)],
   [(0.3, pill("DAILY PLAN FOLLOW", 540, 1560, GREEN_BG, size=46))],
   [(0.0, "data/data-progress-short.wav", -13), (0.3, "pops/pop-medium-in.wav", -13)]),
  ("stills/v_thumbsup.jpg", [("JAN 31 LOPU APPLY",W_),("OLD RULE CHANCE!",G)],
   [(0.3, pill("4000 RULE CHANCE UNDI", 540, 1560, GREEN_BG, size=44))],
   [(0.0, "notifications/notification-success-chime.wav", -13), (0.3, "pops/pop-medium-in.wav", -13)]),
  ("stills/v_thumbsup.jpg", [("GOLDEN OPPORTUNITY",W_),("JAN 31 LOPU!",Y)],
   [(0.3, pill("GOLDEN CHANCE", 540, 1560, AMBER_BG, DARK_FG, size=48))],
   [(0.0, "tones/tone-ding-mid.wav", -14), (0.3, "pops/pop-medium-in.wav", -13)]),
  ("stills/v_point.jpg", [("COMMENT CHEYYANDI",W_),("MEE GAP ENTHA?",Y)],
   [(0.3, pill("MEE HOURS ENNI?", 540, 1560, AMBER_BG, DARK_FG, size=48)),
    (0.9, {"type": "arrow", "size": 110, "x": 860, "y": 1380, "angle": 25, "in": "pop", "bob": True})],
   [(0.0, "pops/pop-medium-in.wav", -13)]),
  ("stills/v_explain.jpg", [("FULL GAP LEKKA",W_),("LONG VIDEO LO!",C)],
   [(0.3, {"type": "arrow", "size": 110, "x": 540, "y": 1400, "angle": 25, "in": "pop", "bob": True}),
    (0.9, pill("LONG VIDEO CHUDANDI", 540, 1580, BLUE_BG, size=44))],
   [(0.0, "whooshes/whoosh-fast-medium.wav", -15), (0.9, "interface/click-button-medium.wav", -14)]),
  ("stills/v_point.jpg", [("FULL PLAN LONG VIDEO LO",W_),("FOLLOW TECHVETA!",Y)], CTA_LAST,
   [(0.0, "whooshes/whoosh-fast-medium.wav", -15), (0.3, "pops/pop-large-in.wav", -12)]),
 ],
 "s2": [  # fastest tip: playlist + end screen
  ("stills/v_point.jpg", [("WATCH HOURS SECRET",W_),("OKKA TIP!",Y)],
   [(0.3, pill("SECRET TIP", 540, 1560, AMBER_BG, DARK_FG, size=52))],
   [(0.0, "pops/pop-large-in.wav", -12), (0.3, "tones/tone-ding-mid.wav", -14)]),
  ("boards/board_s_playlist.jpg", [("PLAYLIST ANTE",W_),("QUEUE LANTIDHI!",Y)],
   [(0.3, pill("VIDEO QUEUE", 540, 1560, AMBER_BG, DARK_FG, size=48))],
   [(0.0, "pops/pop-medium-in.wav", -13), (0.3, "data/data-tick.wav", -15)]),
  ("boards/board_s_playlist.jpg", [("PLAYLIST",W_),("PETTANDI!",C)],
   [(0.3, pill("ONE TOPIC = ONE PLAYLIST", 540, 1560, BLUE_BG, size=40))],
   [(0.0, "interface/click-button-medium.wav", -14), (0.3, "pops/pop-medium-in.wav", -13)]),
  ("stills/v_explain.jpg", [("OKKA CHOTA",W_),("SEARCH EASY!",C)],
   [(0.3, pill("EASY SEARCH", 540, 1560, BLUE_BG, size=48))],
   [(0.0, "data/data-chart-reveal.wav", -13), (0.3, "pops/pop-small-in.wav", -13)]),
  ("boards/board_s_playlist.jpg", [("NEXT VIDEO",W_),("AUTO CLICKS!",C)],
   [(0.3, {"type": "arrow", "size": 110, "x": 540, "y": 1560, "angle": 20, "in": "pop", "bob": True})],
   [(0.0, "whooshes/whoosh-fast-medium.wav", -15), (0.3, "data/data-tick.wav", -15)]),
  ("stills/v_explain.jpg", [("END SCREEN",W_),("PETTANDI!",C)],
   [(0.3, pill("END SCREEN PETTANDI", 540, 1560, BLUE_BG, size=46))],
   [(0.0, "interface/click-tap-firm.wav", -14), (0.3, "pops/pop-medium-in.wav", -13)]),
  ("boards/board_s_playlist.jpg", [("NEXT VIDEO",W_),("DIRECT PLAY!",C)],
   [(0.3, {"type": "arrow", "size": 110, "x": 540, "y": 1500, "angle": 20, "in": "pop", "bob": True}),
    (0.9, pill("DIRECT PLAY", 540, 1640, BLUE_BG, size=44))],
   [(0.0, "whooshes/whoosh-fast-medium.wav", -15), (0.9, "interface/click-button-medium.wav", -14)]),
  ("boards/board_s_playlist.jpg", [("NEXT VIDEO",W_),("SELECT CHEYYANDI",G)],
   [(0.3, pill("USEFUL VIDEO SELECT", 540, 1560, GREEN_BG, size=44))],
   [(0.2, "interface/click-button-soft.wav", -14), (0.3, "notifications/notification-success-pluck.wav", -14)]),
  ("stills/v_point.jpg", [("TITLE CLEAR GA",W_),("KANIPINCHALI!",G)],
   [(0.3, pill("CLEAR TITLE PETTANDI", 540, 1560, GREEN_BG, size=42))],
   [(0.0, "interface/click-button-soft.wav", -14), (0.3, "pops/pop-small-in.wav", -13)]),
  ("stills/v_thumbsup.jpg", [("2–3 VIDEOS CHUSTHE",W_),("TIME PERUGUTHUNDI",G)],
   [(0.3, bar(85, "WATCH TIME", 700, 1500, count_dur=1.5))],
   [(0.0, "data/data-number-land.wav", -12), (0.3, "data/data-countup-long.wav", -14)]),
  ("stills/v_thumbsup.jpg", [("30 MINUTES",W_),("EASY GA!",G)],
   [(0.3, counter(30, "MINUTES / SESSION", 770, 1500, suffix=" MIN"))],
   [(0.3, "data/data-countup-medium.wav", -14)]),
  ("stills/v_shocked.jpg", [("SHORTS THO?",W_),("EE HOURS RAVU!",R)],
   [(0.3, {"type": "x", "size": 140, "x": 420, "y": 1560, "in": "pop"}),
    (0.3, pill("SHORTS = 0 HRS", 700, 1560, RED_BG, size=44))],
   [(0.0, "notifications/notification-error-clear.wav", -12), (0.3, "notifications/notification-error-soft.wav", -13)]),
  ("boards/board_s_playlist.jpg", [("IPPUDE CHEYYANDI",W_),("PLAYLIST CREATE!",Y)],
   [(0.3, pill("OLD VIDEOS KI KUDDA", 540, 1560, AMBER_BG, DARK_FG, size=44))],
   [(0.0, "interface/click-clap-firm.wav", -13), (0.3, "pops/pop-medium-in.wav", -13)]),
  ("boards/board_s_playlist.jpg", [("PLAYLIST PERU",W_),("KEYWORD THO PETTANDI!",Y)],
   [(0.3, pill("SEARCH KEYWORD PERU", 540, 1560, AMBER_BG, DARK_FG, size=42))],
   [(0.0, "data/data-tick.wav", -15), (0.3, "pops/pop-small-in.wav", -13)]),
  ("stills/v_point.jpg", [("COMMENT CHEYYANDI",W_),("PLAYLIST UNDAA?",Y)],
   [(0.3, pill("MEEKU UNDAA?", 540, 1560, AMBER_BG, DARK_FG, size=48)),
    (0.9, {"type": "arrow", "size": 110, "x": 860, "y": 1380, "angle": 25, "in": "pop", "bob": True})],
   [(0.0, "pops/pop-medium-in.wav", -13)]),
  ("stills/v_thumbsup.jpg", [("TRY CHEYYANDI",W_),("TIME PERUGUTHUNDI!",G)],
   [(0.3, pill("TRY CHEYYANDI!", 540, 1560, GREEN_BG, size=48))],
   [(0.0, "notifications/notification-success-ding-ding.wav", -13), (0.3, "pops/pop-medium-in.wav", -13)]),
  ("stills/v_point.jpg", [("FULL PLAN LONG VIDEO LO",W_),("FOLLOW TECHVETA!",Y)], CTA_LAST,
   [(0.0, "whooshes/whoosh-fast-medium.wav", -15), (0.3, "pops/pop-large-in.wav", -12)]),
 ],
 "s3": [  # myth vs truth: Shorts don't count to watch hours
  ("stills/v_scratch.jpg", [("SHORTS CHUSTHE",W_),("4000 HOURS?",PK)],
   [(0.3, {"type": "question", "size": 150, "x": 820, "y": 700, "in": "pop", "bob": True})],
   [(0.0, "pops/pop-medium-in.wav", -13), (0.3, "whooshes/whoosh-fast-soft.wav", -16)]),
  ("stills/v_shocked.jpg", [("LEDU!",W_),("IDHI MYTH!",R)],
   [(0.3, {"type": "x", "size": 150, "x": 540, "y": 1560, "in": "pop"})],
   [(0.0, "cinematic-hits/cinematic-slam-big.wav", -14), (0.3, "notifications/notification-error-clear.wav", -12)]),
  ("boards/board_s_myth.jpg", [("OFFICIAL GA",W_),("COUNT CHEYYARU!",R)],
   [(0.3, pill("OFFICIAL RULE", 540, 1560, RED_BG, size=48))],
   [(0.0, "notifications/notification-attention-clear.wav", -13), (0.3, "pops/pop-small-in.wav", -13)]),
  ("boards/board_s_myth.jpg", [("SHORTS FEED",W_),("COUNT AVVADU!",R)],
   [(0.3, pill("SHORTS FEED = 0 HRS", 540, 1560, RED_BG, size=44))],
   [(0.0, "notifications/notification-error-soft.wav", -13), (0.3, "pops/pop-small-in.wav", -13)]),
  ("stills/v_scratch.jpg", [("VIEWS PERIGINA",W_),("HOURS PENCHAVADHU!",O)],
   [(0.3, pill("HOURS PENCHAVADHU", 540, 1560, AMBER_BG, DARK_FG, size=44))],
   [(0.0, "whooshes/whoosh-fast-soft.wav", -15), (0.3, "notifications/notification-error-soft.wav", -13)]),
  ("boards/board_s_myth.jpg", [("LONG VIDEOS",W_),("COUNT AVUTHAYI!",G)],
   [(0.3, bar(100, "LONG VIDEO HOURS", 700, 1720, fixed_text="COUNTS ✓"))],
   [(0.0, "data/data-chart-reveal.wav", -12), (0.3, "data/data-countup-short.wav", -14)]),
  ("stills/v_explain.jpg", [("REAL HOURS",W_),("LONG VIDEO LONE!",G)],
   [(0.3, bar(100, "REAL WATCH HOURS", 700, 1500, fixed_text="REAL HOURS"))],
   [(0.3, "data/data-countup-short.wav", -14), (1.8, "tones/tone-ding-mid.wav", -15)]),
  ("stills/v_explain.jpg", [("LIVE REPLAY",W_),("KUDA COUNT!",G)],
   [(0.3, pill("PUBLIC LIVE = COUNT", 540, 1560, GREEN_BG, size=44))],
   [(0.0, "notifications/notification-success-chime.wav", -13), (0.3, "pops/pop-medium-in.wav", -13)]),
  ("boards/board_s_myth.jpg", [("LIVE CHAT",W_),("RETENTION PERUGUTHUNDI!",G)],
   [(0.3, pill("CHAT = RETENTION ↑", 540, 1560, GREEN_BG, size=44))],
   [(0.0, "pops/pop-small-in.wav", -13), (0.3, "data/data-tick.wav", -15)]),
  ("stills/v_worried.jpg", [("PRIVATE / DELETED",W_),("COUNT AVVAVU!",O)],
   [(0.3, {"type": "x", "size": 130, "x": 420, "y": 1560, "in": "pop"}),
    (0.3, pill("PRIVATE = NO", 700, 1560, AMBER_BG, DARK_FG, size=44))],
   [(0.0, "notifications/notification-attention-clear.wav", -13), (0.3, "notifications/notification-error-soft.wav", -13)]),
  ("stills/v_worried.jpg", [("UNLISTED KUDDA",W_),("COUNT AVVAVU!",O)],
   [(0.3, pill("UNLISTED = NO", 540, 1560, AMBER_BG, DARK_FG, size=48))],
   [(0.0, "notifications/notification-error-soft.wav", -13), (0.3, "pops/pop-small-in.wav", -13)]),
  ("boards/board_s_myth.jpg", [("SHORTS PATH",W_),("10M VIEWS KAVALI",C)],
   [(0.3, counter(10, "MILLION VIEWS", 770, 1500, suffix="M", color=(41,182,246)))],
   [(0.2, "data/data-countup-medium.wav", -14)]),
  ("boards/board_s_myth.jpg", [("FEB 1 NUNDI",W_),("20M SHORTS VIEWS!",R)],
   [(0.3, counter(20, "MILLION VIEWS", 770, 1720, suffix="M", color=(255,43,43)))],
   [(0.0, "cinematic-hits/cinematic-slam-big.wav", -14), (0.3, "data/data-countup-medium.wav", -14)]),
  ("stills/v_point.jpg", [("LINK IVVANDI",W_),("SHORTS → LONG",C)],
   [(0.3, {"type": "arrow", "size": 110, "x": 540, "y": 1400, "angle": 25, "in": "pop", "bob": True}),
    (0.9, pill("RELATED VIDEO LINK", 540, 1580, BLUE_BG, size=44))],
   [(0.0, "whooshes/whoosh-fast-medium.wav", -15), (0.9, "interface/click-button-medium.wav", -14)]),
  ("stills/v_scratch.jpg", [("RENDU DAARULU",W_),("KALAPAVADHU!",O)],
   [(0.3, pill("KALAPAVADHU!", 540, 1560, AMBER_BG, DARK_FG, size=52))],
   [(0.0, "pops/pop-small-in.wav", -13), (0.3, "notifications/notification-error-soft.wav", -13)]),
  ("stills/v_point.jpg", [("COMMENT CHEYYANDI",W_),("MEE PATH ENTI?",Y)],
   [(0.3, pill("MEE PATH ENTI?", 540, 1560, AMBER_BG, DARK_FG, size=48)),
    (0.9, {"type": "arrow", "size": 110, "x": 860, "y": 1380, "angle": 25, "in": "pop", "bob": True})],
   [(0.0, "pops/pop-medium-in.wav", -13)]),
  ("stills/v_point.jpg", [("FULL PLAN LONG VIDEO LO",W_),("FOLLOW TECHVETA!",Y)], CTA_LAST,
   [(0.0, "whooshes/whoosh-fast-medium.wav", -15), (0.3, "pops/pop-large-in.wav", -12)]),
 ],
}
OUT_NAME = {"s1": "monetization-2027-feb1-mistake-final.mp4",
            "s2": "monetization-2027-playlist-tip-final.mp4",
            "s3": "monetization-2027-shorts-myth-final.mp4"}

def wav_dur(p):
    with wave.open(str(p)) as w:
        return w.getnframes() / w.getframerate()

def clean_lines(name):
    vo_dir = ROOT / "shorts" / "vo" / name
    out = []
    for idx, key in enumerate(SEQ[name], start=1):
        src = vo_dir / f"{key}.wav"; dst = vo_dir / f"clean{idx:02d}.wav"
        if not src.exists():
            raise SystemExit(f"Missing VO: {src}")
        if not dst.exists():
            fix_audio.clean_line(src, dst)
        out.append(dst)
    return out

def assemble(files, out):
    sil = ROOT / "shorts" / "vo" / "_gap.wav"
    with wave.open(str(sil), "wb") as s:
        s.setnchannels(1); s.setsampwidth(2); s.setframerate(24000)
        s.writeframes(b"\x00\x00" * int(24000 * GAP))
    ins = []
    for p in files[:-1]: ins += ["-i", str(p), "-i", str(sil)]
    ins += ["-i", str(files[-1])]
    graph = "".join(f"[{i}:a]aresample=48000[a{i}];" for i in range(len(ins)//2))
    graph += "".join(f"[a{i}]" for i in range(len(ins)//2)) + f"concat=n={len(ins)//2}:v=0:a=1[out]"
    subprocess.run(["/tmp/video-bin/ffmpeg", "-v", "error", "-y", *ins, "-filter_complex", graph,
                    "-map", "[out]", "-ar", "48000", str(out)], check=True)
    sil.unlink(missing_ok=True)
    return out

def ensure_bed(total):
    src = REPO / "assets/sfx/sfx-kit/sounds/shimmers/shimmer-long-soft.wav"
    out = ROOT / "shorts" / "vo" / "bed.wav"
    subprocess.run(["/tmp/video-bin/ffmpeg", "-v", "error", "-y", "-stream_loop", "-1", "-i", str(src),
                    "-t", f"{total:.2f}", "-ar", "48000", str(out)], check=True)
    return out

def main():
    only = sys.argv[1] if len(sys.argv) > 1 else None
    for name, segs in SHORTS.items():
        assert len(segs) == len(SEQ[name]) == 17, (name, len(segs), len(SEQ[name]))
        if only and name != only: continue
        files = clean_lines(name)
        vo_out = ROOT / "shorts" / "vo" / f"vo_{name}.wav"
        assemble(files, vo_out)
        total = sum(wav_dur(f) for f in files) + GAP * (len(files) - 1)
        ensure_bed(total)
        shots, overlays, sfx, timings = [], [], [], []
        cur = 0.0
        for idx, (still, title, elements, sfxs) in enumerate(segs):
            d = wav_dur(files[idx])
            seg_dur = d + (GAP if idx < len(segs) - 1 else 0.0)
            shot = {"src": still, "dur": round(seg_dur, 3), "zoom": 1.0, "zoom_to": 1.10,
                    "fx": 0.38, "fy": 0.42}
            if still.startswith("boards/"):
                shot = {"src": still, "dur": round(seg_dur, 3), "zoom": 1.0, "zoom_to": 1.03}
            shots.append(shot)
            overlays.append({"type": "toptitle",
                             "lines": [{"text": t, "color": c} for t, c in title],
                             "t0": round(cur, 3), "t1": round(cur + seg_dur, 3),
                             "x": 42, "y": 104, "size": 52, "anchor": "left", "in": "slide"})
            for delay, spec_o in elements:
                o = dict(spec_o); o["t0"] = round(cur + delay, 3); o["t1"] = round(cur + seg_dur, 3)
                overlays.append(o)
            for off, rel, db in sfxs:
                sfx.append({"file": SFX_ROOT + rel, "t": round(cur + off, 3), "db": db})
            timings.append({"seg": idx + 1, "vo": SEQ[name][idx], "t0": round(cur, 3), "t1": round(cur + d, 3)})
            cur += seg_dur
        sfx.append({"file": "../../../projects/monetization-2027/flow3d/shorts/vo/bed.wav", "t": 0.0, "db": -32})
        cfg = {"out": OUT_NAME[name], "W": 1080, "H": 1920, "fps": 30,
               "captions": [], "shots": shots, "overlays": overlays,
               "audio": {"vo": f"shorts/vo/vo_{name}.wav", "vo_offset": 0,
                         "sfx": sorted(sfx, key=lambda s: s["t"])}}
        (ROOT / f"{name}.json").write_text(json.dumps(cfg, ensure_ascii=False, indent=1), encoding="utf-8")
        (ROOT / f"timings_{name}.json").write_text(
            json.dumps({"total": round(cur, 3), "segs": timings}, ensure_ascii=False, indent=1), encoding="utf-8")
        print(f"{name}: total {cur:.2f}s -> {OUT_NAME[name]}")

if __name__ == "__main__":
    main()
