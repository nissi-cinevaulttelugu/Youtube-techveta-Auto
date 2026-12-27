"""PIL boards for monetization-2027 (long 1920x1080 + shorts 1080x1920).
Dark teal gradient to match studio stills; big bold text, no font errors.
Run: python3 make_boards.py  -> boards/*.jpg
"""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "boards"; OUT.mkdir(exist_ok=True)

def font(size):
    for p in ["/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
              "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"]:
        if Path(p).exists():
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()

W_=(255,255,255); Y=(255,196,0); G=(43,217,107); C=(41,182,246); R=(255,43,43); O=(255,140,0)

def base(w,h):
    im = Image.new("RGB",(w,h),(8,48,58))
    d = ImageDraw.Draw(im)
    for y in range(h):
        t = y/max(h-1,1)
        d.line([(0,y),(w,y)], fill=(int(10-4*t), int(62-32*t), int(74-38*t)))
    glow = Image.new("RGB",(w,h),(0,0,0)); gd = ImageDraw.Draw(glow)
    gd.ellipse([w*0.35,h*0.12,w*0.85,h*0.62], fill=(26,arg:=70,80) if False else (24,66,74))
    glow = glow.filter(ImageFilter.GaussianBlur(min(w,h)//8))
    im = Image.blend(im, Image.composite(glow, im, glow.convert("L")), 0.55)
    # warm floor strip
    d = ImageDraw.Draw(im)
    d.rectangle([0,h*0.9,w,h], fill=(74,50,32))
    d.line([(0,h*0.9),(w,h*0.9)], fill=(120,84,50), width=max(3,h//300))
    return im

def card(d, box, fill=(12,42,52), outline=(255,196,0)):
    d.rounded_rectangle(box, radius=36, fill=fill, outline=outline, width=6)

def txt(d, xy, s, size, color=W_, anchor="mm"):
    d.text(xy, s, font=font(size), fill=color, anchor=anchor)

# ---------------- LONG boards (1920x1080) ----------------
W,H = 1920,1080
# rules compare
im = base(W,H); d = ImageDraw.Draw(im)
card(d,[90,250,1830,980])
txt(d,(960,330),"NOW  vs  FEB 1, 2027",64,Y)
card(d,[150,430,920,900], fill=(10,36,46), outline=C)
txt(d,(535,510),"NOW (Jan 31 varaku)",46,C)
txt(d,(535,600),"1000 SUBS",58,W_); txt(d,(535,680),"4000 WATCH HOURS",52,G)
txt(d,(535,760),"10M SHORTS VIEWS",52,G)
card(d,[1000,430,1770,900], fill=(46,14,14), outline=R)
txt(d,(1385,510),"FEB 1 NUNDI",46,O)
txt(d,(1385,600),"1000 SUBS",58,W_); txt(d,(1385,680),"8000 WATCH HOURS",52,R)
txt(d,(1385,760),"20M SHORTS VIEWS",52,R)
txt(d,(960,945),"Option okkate kavali — rendu kalapavadhu!",40,Y)
im.save(OUT/"board_rules.jpg", quality=90)

# gap formula
im = base(W,H); d = ImageDraw.Draw(im)
card(d,[90,250,1830,980])
txt(d,(960,340),"GAP LEKKA — FORMULA",64,Y)
txt(d,(960,470),"4000  −  MEE CURRENT HOURS  =  GAP",72,W_)
txt(d,(960,580),"PER DAY  =  GAP ÷ 35 DAYS",62,C)
txt(d,(960,710),"Dec 27 → Jan 31  =  35 DAYS MATRA ME",54,G)
txt(d,(960,830),"Earn tab lo mee exact hours chudandi!",46,Y)
im.save(OUT/"board_gap.jpg", quality=90)

# numbers examples
im = base(W,H); d = ImageDraw.Draw(im)
card(d,[90,250,1830,980])
txt(d,(960,330),"EXAMPLES — ROJUKI ENTHA?",60,Y)
for i,(gap,per,col) in enumerate([("GAP 1000 hrs","29 hrs / day",G),("GAP 500 hrs","14 hrs / day",C),("ZERO nundi 4000","114 hrs / day",R)]):
    y = 470 + i*165
    txt(d,(480,y),gap,56,W_); txt(d,(1420,y),per,64,col)
txt(d,(960,945),"Andariki guarantee ledu — plan unte chance undi!",42,O)
im.save(OUT/"board_numbers.jpg", quality=90)

# playlist + end screen
im = base(W,H); d = ImageDraw.Draw(im)
card(d,[90,250,1830,980])
txt(d,(960,330),"PLAYLIST + END SCREEN",62,Y)
card(d,[180,430,900,900], fill=(10,36,46), outline=C)
txt(d,(540,500),"ONE TOPIC = ONE PLAYLIST",44,C)
for i in range(3):
    y=600+i*110
    d.rounded_rectangle([260,y,820,y+80], radius=18, fill=(20,64,80))
    txt(d,(540,y+40),f"VIDEO {i+1}  ▶",44,W_)
card(d,[1020,430,1740,900], fill=(10,36,46), outline=G)
txt(d,(1380,500),"END SCREEN",48,G)
txt(d,(1380,620),"NEXT VIDEO",60,W_)
txt(d,(1380,710),"NEXT VIDEO",60,W_)
txt(d,(1380,800),"End lo click = time ↑",44,Y)
im.save(OUT/"board_playlist.jpg", quality=90)

# live
im = base(W,H); d = ImageDraw.Draw(im)
card(d,[90,250,1830,980])
d.rounded_rectangle([760,290,1160,400], radius=30, fill=(220,30,30))
txt(d,(960,345),"● LIVE",72,W_)
txt(d,(960,480),"WEEKLY LIVE CHEYYANDI",62,Y)
txt(d,(960,580),"Public live watch hours COUNT avuthayi",50,W_)
txt(d,(960,670),"Stream ayyaka REPLAY public ga unchandi",50,G)
txt(d,(960,760),"Questions ki answer = viewers ekkuva sepu",46,C)
im.save(OUT/"board_live.jpg", quality=90)

# analytics
im = base(W,H); d = ImageDraw.Draw(im)
card(d,[90,250,1830,980])
txt(d,(960,330),"STUDIO ANALYTICS",62,Y)
txt(d,(340,470),"CTR (CLICKS)",50,C, anchor="lm")
d.rounded_rectangle([760,430,1500,510], radius=20, fill=(30,50,60))
d.rounded_rectangle([760,430,1250,510], radius=20, fill=C)
txt(d,(340,590),"RETENTION",50,G, anchor="lm")
d.rounded_rectangle([760,550,1500,630], radius=20, fill=(30,50,60))
d.rounded_rectangle([760,550,1650,630], radius=20, fill=G)
txt(d,(960,750),"Clicks rakunte = TITLE / THUMBNAIL marchandi",48,Y)
txt(d,(960,840),"Madhyalo vadeste = START HOOK strong cheyyandi",46,W_)
im.save(OUT/"board_analytics.jpg", quality=90)

# mistakes note
im = base(W,H); d = ImageDraw.Draw(im)
card(d,[420,240,1500,990], fill=(245,240,220), outline=(180,60,40))
txt(d,(960,340),"THAPPULU — CHEYYAKANDI!",58,(200,30,30))
for i,s in enumerate(["✗  SUB4SUB", "✗  WATCH HOURS KONADAM", "✗  OWN VIDEO LOOP"]):
    txt(d,(960,480+i*130),s,60,(60,40,30))
d.rounded_rectangle([700,880,1220,970], radius=16, outline=(200,30,30), width=8)
txt(d,(960,925),"TAPPU!",62,(200,30,30))
im.save(OUT/"board_mistakes.jpg", quality=90)

# apply steps
im = base(W,H); d = ImageDraw.Draw(im)
card(d,[90,250,1830,980])
txt(d,(960,330),"APPLY STEPS — JAN 31 LOPU",60,Y)
steps = ["1. EARN TAB ki vellandi", "2. Kottha TERMS accept cheyyandi", "3. AdSense link check cheyyandi", "4. Review ~1 month paduthundi"]
for i,s in enumerate(steps):
    txt(d,(300,470+i*115),s,52,G if i<3 else C, anchor="lm")
    txt(d,(1720,470+i*115),"✓",60,G, anchor="mm")
txt(d,(960,930),"Eligible ayithe VENTANE apply — wait cheyyakandi!",46,Y)
im.save(OUT/"board_apply.jpg", quality=90)

# ---------------- SHORT boards (1080x1920) ----------------
W,H = 1080,1920
# calendar clash
im = base(W,H); d = ImageDraw.Draw(im)
card(d,[70,700,1010,1500])
txt(d,(540,800),"JAN 31",84,G)
txt(d,(540,900),"LAST CHANCE!",52,G)
txt(d,(540,1030),"4000 HOURS RULE",62,W_)
txt(d,(540,1170),"↓  FEB 1  ↓",64,Y)
txt(d,(540,1290),"8000 HOURS RULE",62,R)
txt(d,(540,1400),"Late = double target!",48,O)
im.save(OUT/"board_s_calendar.jpg", quality=90)

# playlist phone
im = base(W,H); d = ImageDraw.Draw(im)
card(d,[70,650,1010,1600])
txt(d,(540,750),"PLAYLIST",72,Y)
for i in range(3):
    y=860+i*150
    d.rounded_rectangle([150,y,930,y+110], radius=22, fill=(20,64,80))
    txt(d,(540,y+55),f"VIDEO {i+1}  ▶  NEXT",52,W_)
txt(d,(540,1370),"END SCREEN lo NEXT video!",48,G)
txt(d,(540,1470),"Viewer = 2–3 videos → time ↑",44,C)
im.save(OUT/"board_s_playlist.jpg", quality=90)

# myth split
im = base(W,H); d = ImageDraw.Draw(im)
card(d,[70,650,1010,1600])
txt(d,(540,760),"MYTH vs TRUTH",66,Y)
card(d,[120,870,960,1150], fill=(46,14,14), outline=R)
txt(d,(540,960),"SHORTS FEED",56,R)
txt(d,(540,1060),"✗ COUNT AVVADU",56,W_)
card(d,[120,1220,960,1500], fill=(10,40,26), outline=G)
txt(d,(540,1310),"LONG VIDEOS + LIVE",52,G)
txt(d,(540,1400),"✓ COUNT AVUTHAYI",56,W_)
im.save(OUT/"board_s_myth.jpg", quality=90)

# earn phone
im = base(W,H); d = ImageDraw.Draw(im)
card(d,[140,600,940,1650], fill=(255,255,255), outline=Y)
txt(d,(540,700),"YOUTUBE STUDIO",52,(30,30,30))
txt(d,(540,800),"EARN TAB",76,(200,30,30))
d.rounded_rectangle([220,920,860,1000], radius=18, fill=(220,30,30))
txt(d,(540,960),"APPLY NOW",56,W_)
txt(d,(540,1080),"Watch hours:",46,(60,60,60))
txt(d,(540,1160),"____ / 4000",64,(30,30,30))
txt(d,(540,1280),"Subscribers:",46,(60,60,60))
txt(d,(540,1360),"____ / 1000",64,(30,30,30))
txt(d,(540,1500),"Jan 31 lopu apply!",52,G)
im.save(OUT/"board_s_earn.jpg", quality=90)

print("boards done:", sorted(p.name for p in OUT.glob("*.jpg")))
