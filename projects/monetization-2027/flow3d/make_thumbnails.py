"""Thumbnails for monetization-2027 package (PIL, from approved stills).

Long (1280x720): A = worried host + 8000 HOURS? + JAN 31 LAST CHANCE pill.
Shorts covers (1080x1920): s1 shocked + WAIT = MISTAKE!, s2 point + PLAYLIST
SECRET!, s3 scratch + SHORTS MYTH?
Outputs into ../../../../videos/ as <slug>-thumbnail.jpg (run at delivery).
"""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageFilter

ROOT = Path(__file__).resolve().parent
REPO = ROOT.parents[2]
VID = REPO / "videos"
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"

def font(s): return ImageFont.truetype(FONT, s)

def holder(still, W, H, subject_right=True):
    im = Image.open(ROOT / "stills" / still).convert("RGB")
    scale = max(W/im.width, H/im.height)
    big = im.resize((round(im.width*scale), round(im.height*scale)), Image.LANCZOS)
    x0 = (big.width-W)//2; y0 = (big.height-H)//2
    return big.crop((x0,y0,x0+W,y0+H))

def shade(im, left=True):
    W,H = im.size
    ov = Image.new("RGB",(W,H),(4,20,26)); m = Image.new("L",(W,H),0)
    d = ImageDraw.Draw(m)
    if left: d.rectangle([0,0,W*0.72,H], fill=200)
    else: d.rectangle([0,0,W,H*0.45], fill=200)
    m = m.filter(ImageFilter.GaussianBlur(90))
    return Image.composite(ov, im, m)

def pill(d, cx, cy, text, size, bg, fg=(255,255,255)):
    f = font(size); bb = d.textbbox((0,0), text, font=f)
    w = bb[2]-bb[0]+70; h = size+44
    d.rounded_rectangle([cx-w//2, cy-h//2, cx+w//2, cy+h//2], radius=h//2, fill=bg)
    d.text((cx,cy-4), text, font=f, fill=fg, anchor="mm")

# ---- LONG A ----
im = shade(holder("v_worried.jpg", 1280, 720))
d = ImageDraw.Draw(im)
d.text((56,80), "FEB 1 NUNDI RULE CHANGE!", font=font(44), fill=(255,196,0))
d.text((52,140), "8000", font=font(190), fill=(255,43,43))
d.text((52,335), "WATCH HOURS?", font=font(84), fill=(255,255,255))
pill(d, 330, 540, "JAN 31 LAST CHANCE!", 48, (220,30,30))
pill(d, 330, 650, "4000 → 8000 DOUBLE!", 40, (20,64,80))
im.save(VID/"youtube-monetization-2027-feb1-watch-hours-thumbnail.jpg", quality=90)

# ---- SHORT covers ----
def short_cover(still, l1, l2, pill_text, out):
    im = shade(holder(still, 1080, 1920), left=False)
    d = ImageDraw.Draw(im)
    d.text((54,120), l1, font=font(72), fill=(255,255,255))
    d.text((50,205), l2, font=font(92), fill=(255,196,0))
    pill(d, 540, 1700, pill_text, 54, (220,30,30))
    im.save(VID/out, quality=90)

short_cover("v_worried.jpg", "WAIT CHEYYADAM", "MISTAKE!", "JAN 31 LAST CHANCE",
            "youtube-monetization-2027-feb1-mistake-thumbnail.jpg")
short_cover("v_point.jpg", "WATCH HOURS", "SECRET TIP!", "PLAYLIST PETTANDI",
            "youtube-monetization-2027-playlist-tip-thumbnail.jpg")
short_cover("v_scratch.jpg", "SHORTS = 4000?", "MYTH!", "NIJAM TELUSUKONDI",
            "youtube-monetization-2027-shorts-myth-thumbnail.jpg")
print("thumbnails done")
