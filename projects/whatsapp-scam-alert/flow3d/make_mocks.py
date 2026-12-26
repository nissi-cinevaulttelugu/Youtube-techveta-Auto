"""Topic-fit phone-screen element stills (1080x1920) for the scam-alert Short.
Drawn with PIL: WhatsApp Settings (Account highlighted), Scam Alert toggle ON,
unknown-number chat with scam warning banner, chat Continue/Stop choices."""
from PIL import Image, ImageDraw, ImageFont
from pathlib import Path

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "stills"
W, H = 1080, 1920
BG = (13, 20, 26)
GREEN = (37, 211, 102)
TEAL = (0, 128, 105)
DARK = (17, 27, 33)
GREY = (84, 101, 111)
LIGHT_LINE = (230, 230, 230)

def font(size):
    for p in ["/home/user/Youtube-techveta-Auto/assets/fonts/Poppins-SemiBold.ttf",
              "/home/user/Youtube-techveta-Auto/assets/fonts/Poppins-Regular.ttf",
              "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
              "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"]:
        if Path(p).exists():
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()

def base():
    im = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(im)
    # subtle radial glow behind phone
    for r in range(560, 0, -8):
        a = int(26 * (1 - r / 560))
        d.ellipse([W//2-r, 1180-r, W//2+r, 1180+r], fill=tuple(min(255, c+a//2) for c in BG))
    return im, d

def phone(d, x0, y0, x1, y1):
    d.rounded_rectangle([x0-14, y0-14, x1+14, y1+14], 64, fill=(5, 8, 10))
    d.rounded_rectangle([x0, y0, x1, y1], 56, fill=(255, 255, 255))

def header(d, x0, y0, x1, title, sub=None):
    d.rounded_rectangle([x0, y0, x1, y0+150], 56, fill=TEAL)
    d.rectangle([x0, y0+100, x1, y0+150], fill=TEAL)
    d.ellipse([x0+36, y0+34, x0+118, y0+116], fill=(255,255,255))
    d.text((x0+66, y0+72), "W", font=font(44), fill=TEAL, anchor="mm")
    d.text((x0+140, y0+58), title, font=font(42), fill=(255,255,255))
    if sub:
        d.text((x0+140, y0+108), sub, font=font(30), fill=(210, 240, 225))

def row(d, x0, x1, y, label, sub="", highlight=False, icon=""):
    if highlight:
        d.rounded_rectangle([x0+18, y-8, x1-18, y+96], 24, fill=(220, 248, 226))
    d.ellipse([x0+44, y+14, x0+104, y+74], fill=GREEN if highlight else (200, 210, 215))
    if icon:
        d.text(((x0+74), y+44), icon, font=font(34), fill=(255,255,255) if highlight else GREY, anchor="mm")
    d.text((x0+128, y+16), label, font=font(38), fill=(20, 30, 25))
    if sub:
        d.text((x0+128, y+62), sub, font=font(27), fill=GREY)
    d.line([x0+128, y+104, x1-30, y+104], fill=LIGHT_LINE, width=2)

# ---- 1) Settings list, Account highlighted ----
im, d = base(); x0, y0, x1, y1 = 170, 470, 910, 1710
phone(d, x0, y0, x1, y1); header(d, x0, y0, x1, "Settings", "Profile  •  Account  •  Privacy")
rows = [("Chats", "Chat wallpaper, backup, chat lock", "C"),
        ("Notifications", "Message, group and call tones", "N"),
        ("Storage and data", "Manage storage, network usage", "S"),
        ("Account", "Security and email", "A"),
        ("Help", "Help centre, contact us, about", "?")]
y = y0 + 185
for lab, sub, ic in rows:
    row(d, x0, x1, y, lab, sub, highlight=(lab == "Account"), icon=ic)
    y += 118
if True:
    d.rounded_rectangle([x1-320, y0+552, x1-50, y0+617], 32, fill=(220, 38, 38))
    d.text((x1-185, y0+585), "ACCOUNT", font=font(34), fill=(255,255,255), anchor="mm")
im.save(OUT / "mock_settings.jpg", quality=92)
print("mock_settings")

# ---- 2) Scam Alert screen, toggle ON ----
im, d = base(); x0, y0, x1, y1 = 170, 470, 910, 1710
phone(d, x0, y0, x1, y1); header(d, x0, y0, x1, "Scam alert", "Account  ›  Scam alert")
d.text((x0+52, y0+210), "Scam alert", font=font(48), fill=(20, 30, 25))
for i, t in enumerate(["Get a warning when a message", "from an unknown number looks", "like a scam.", "", "WhatsApp checks the message", "pattern and warns you first."]):
    d.text((x0+52, y0+290+i*44), t, font=font(30), fill=GREY)
ty = y0 + 560
d.rounded_rectangle([x0+52, ty, x0+360, ty+210], 36, fill=(234, 246, 238))
d.text((x0+80, ty+104), "Status", font=font(34), fill=(20,30,25), anchor="lm")
# toggle ON (right)
tx0, ty0, tx1, ty1 = x1-280, ty+42, x1-70, ty+168
d.rounded_rectangle([tx0, ty0, tx1, ty1], 63, fill=GREEN)
d.ellipse([tx1-118, ty0+16, tx1-22, ty0+112], fill=(255,255,255))
d.rounded_rectangle([x0+150, ty+280, x1-150, ty+370], 45, fill=GREEN)
d.text(((x0+x1)//2, ty+325), "PROTECTION ON", font=font(40), fill=(255,255,255), anchor="mm")
d.text((x0+52, ty+440), "Unknown scam messages get a", font=font(32), fill=GREY)
d.text((x0+52, ty+484), "warning banner inside the chat.", font=font(32), fill=GREY)
im.save(OUT / "mock_toggle.jpg", quality=92)
print("mock_toggle")

def chat_base():
    im, d = base(); x0, y0, x1, y1 = 170, 470, 910, 1710
    phone(d, x0, y0, x1, y1); header(d, x0, y0, x1, "+91 98765  ••••", "online")
    return im, d, x0, y0, x1, y1

# ---- 3) Chat with scam warning ----
im, d, x0, y0, x1, y1 = chat_base()
by = y0 + 200
d.rounded_rectangle([x0+40, by, x1-230, by+150], 30, fill=(220, 248, 226))
for i, t in enumerate(["Sir, your bank account will be", "blocked today. Verify your OTP now", "to keep it active."]):
    d.text((x0+70, by+26+i*42), t, font=font(30), fill=(20,30,25))
d.text((x1-260, by+104), "10:24 AM", font=font(24), fill=GREY)
wy = by + 190
d.rounded_rectangle([x0+40, wy, x1-40, wy+170], 30, fill=(255, 243, 205), outline=(245, 158, 11), width=3)
# warning triangle
cx, cy, s = x0+110, wy+62, 34
d.polygon([(cx, cy-s), (cx-s, cy+s*0.75), (cx+s, cy+s*0.75)], fill=(245,158,11))
d.text((cx, cy+14), "!", font=font(36), fill=(255,255,255), anchor="mm")
d.text((x0+175, wy+34), "This may be a scam", font=font(33), fill=(146, 64, 14))
d.text((x0+175, wy+92), "Stay careful. Do not share OTP", font=font(28), fill=(120, 90, 40))
d.text((x0+175, wy+128), "or bank details.", font=font(28), fill=(120, 90, 40))
im.save(OUT / "mock_chat_warn.jpg", quality=92)
print("mock_chat_warn")

# ---- 4) Chat Continue / Stop choices ----
im, d, x0, y0, x1, y1 = chat_base()
by = y0 + 200
d.rounded_rectangle([x0+40, by, x1-230, by+110], 30, fill=(220, 248, 226))
d.text((x0+70, by+30), "Hi, nenu meeku telisina person ne.", font=font(32), fill=(20,30,25))
d.text((x1-260, by+68), "10:24 AM", font=font(24), fill=GREY)
sy = y0 + 700
d.rounded_rectangle([x0+70, sy, x1-70, sy+120], 36, fill=GREEN)
d.text(((x0+x1)//2, sy+60), "CONTINUE CHAT", font=font(42), fill=(255,255,255), anchor="mm")
d.rounded_rectangle([x0+70, sy+160, x1-70, sy+280], 36, outline=(220,38,38), width=4)
d.text(((x0+x1)//2, sy+220), "STOP  •  REPORT SCAM", font=font(42), fill=(220,38,38), anchor="mm")
d.text(((x0+x1)//2, sy+340), "Telisina number aithe continue,", font=font(31), fill=GREY, anchor="mm")
d.text(((x0+x1)//2, sy+384), "unknown number aithe stop cheyyandi.", font=font(31), fill=GREY, anchor="mm")
im.save(OUT / "mock_chat_buttons.jpg", quality=92)
print("mock_chat_buttons")

# contact sheets for QA
def sheet(files, out, cols, tw=400):
    ims = []
    for f in files:
        i = Image.open(f).convert("RGB")
        i = i.resize((tw, int(tw*i.height/i.width)))
        ims.append(i)
    rows = (len(ims)+cols-1)//cols
    hh = max(i.height for i in ims)
    S = Image.new("RGB", (cols*tw+10*(cols+1), rows*hh+10*(rows+1)), (30,30,30))
    for k, i in enumerate(ims):
        r, c = divmod(k, cols)
        S.paste(i, (10*(c+1)+c*tw, 10*(r+1)+r*hh))
    S.save(out, quality=88); print(out, S.size)

sheet(sorted(OUT.glob("v_*.jpg")), "/tmp/stills_sheet.jpg", 3)
sheet(sorted(OUT.glob("mock_*.jpg")), "/tmp/mocks_sheet.jpg", 2)
