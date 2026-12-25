"""flow-3d-explainer: assemble Google Flow clips + face-cam + VO into the finished 9:16 reel.

    python -I build_edit.py edit.json            (paths inside edit.json are relative to edit.json)
    python -I build_edit.py edit.json --preview  (half-res, fast, for QA)

What it does (the "post" half of the style - everything AI video cannot draw reliably):
  1. shots -> 1080x1920 30 fps segments (cover-crop), split-screen hook layout, face-cam punch-ins
  2. one RGBA overlay pass drawn with PIL, frame by frame, piped into ffmpeg:
       roman-Hinglish captions (2 lines, white, soft shadow, ~57% height) OR reference-video
       top-left phrase titles ("toptitle" overlays, ALL-CAPS, per-line colours, no bottom captions)
       glossy red 3D arrows that pop + bob, red X, red ?, map pins, neon / red-3D labels,
       red title bar (hook), photo cards + circle insets with source tag, any PNG icon, handle watermark
  3. audio: VO + low BGM (from the user's library) + SFX hits, loudness-normalised

edit.json schema: see ../references/edit-json.md (and example_edit.json next to this file).
"""
import json, math, os, subprocess, sys, shutil

from PIL import Image, ImageDraw, ImageFilter, ImageFont

FFMPEG = "ffmpeg"
FONT_DIRS = [os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "fonts"),
             os.path.expanduser("~/AppData/Local/Microsoft/Windows/Fonts"), "C:/Windows/Fonts",
             "/usr/share/fonts/truetype/dejavu", "/usr/share/fonts"]
CAP_FONTS = ["Poppins-SemiBold.ttf", "Outfit-SemiBold.ttf", "Inter-SemiBold.ttf", "arialbd.ttf"]
BOLD_FONTS = ["Anton-Regular.ttf", "BebasNeue-Regular.ttf", "Oswald-Bold.ttf", "Archivo-Black.ttf",
              "Poppins-ExtraBold.ttf", "Poppins-Bold.ttf", "Montserrat-ExtraBold.ttf", "Inter-Bold.ttf", "arialbd.ttf",
              "DejaVuSans-Bold.ttf"]
RED = (232, 20, 28)


def font(names, size):
    for d in FONT_DIRS:
        for n in names:
            p = os.path.join(d, n)
            if os.path.exists(p):
                return ImageFont.truetype(p, size)
    return ImageFont.load_default()


def run(cmd):
    subprocess.run(cmd, check=True)


# ---------------------------------------------------------------- shots
def cover(w, h, zoom=1.0):
    return (f"scale={w}*{zoom}:{h}*{zoom}:force_original_aspect_ratio=increase:flags=lanczos,"
            f"crop={w}:{h},setsar=1")


def build_base(cfg, root, work, W, H, fps):
    segs = []
    for i, s in enumerate(cfg["shots"]):
        out = os.path.join(work, f"seg{i:03d}.mp4")
        dur = float(s["dur"])
        if s.get("layout") == "split":
            hh = (H - 8) // 2
            fc = (f"[0:v]trim=start={s.get('top_in', 0)}:duration={dur},setpts=PTS-STARTPTS,{cover(W, hh, s.get('top_zoom', 1))}[t];"
                  f"[1:v]trim=start={s.get('bottom_in', 0)}:duration={dur},setpts=PTS-STARTPTS,{cover(W, hh, s.get('bottom_zoom', 1))}[b];"
                  f"color=white:s={W}x8:r={fps}:d={dur}[bar];[t][bar][b]vstack=3,fps={fps},format=yuv420p[v]")
            ins = ["-i", os.path.join(root, s["top"]), "-i", os.path.join(root, s["bottom"])]
        else:
            src = os.path.join(root, s["src"])
            img = src.lower().endswith((".png", ".jpg", ".jpeg", ".webp"))
            ins = (["-loop", "1", "-t", str(dur)] if img else []) + ["-i", src]
            flip = ",hflip" if s.get("mirror") else ""
            # optional slow push-in on stills / static face-cam: zoom from z0 to z1 across the shot
            z0, z1 = s.get("zoom", 1.0), s.get("zoom_to", s.get("zoom", 1.0))
            if z1 != z0:
                n = max(1, int(dur * fps))
                fx, fy = s.get("fx", 0.5), s.get("fy", 0.5)
                zf = (f"scale={W * 2}:{H * 2}:force_original_aspect_ratio=increase,crop={W * 2}:{H * 2},"
                      f"zoompan=z='{z0}+({z1}-{z0})*on/{n}':x='(iw-iw/zoom)*{fx}':y='(ih-ih/zoom)*{fy}':d=1:s={W}x{H}:fps={fps}")
                fc = f"[0:v]trim=start={s.get('in', 0)}:duration={dur},setpts=PTS-STARTPTS,fps={fps},{zf}{flip},format=yuv420p[v]"
            else:
                fc = f"[0:v]trim=start={s.get('in', 0)}:duration={dur},setpts=PTS-STARTPTS,{cover(W, H, z0)},fps={fps}{flip},format=yuv420p[v]"
            if s.get("speed"):
                fc = fc.replace("setpts=PTS-STARTPTS", f"setpts=(PTS-STARTPTS)/{s['speed']}")
                fc = fc.replace(f"duration={dur}", f"duration={dur * s['speed']}")
        run([FFMPEG, "-v", "error", "-y", *ins, "-filter_complex", fc, "-map", "[v]", "-t", str(dur),
             "-c:v", "libx264", "-crf", "16", "-preset", "veryfast", "-an", out])
        segs.append(out)
    lst = os.path.join(work, "concat.txt")
    open(lst, "w").write("".join(f"file '{p.replace(os.sep, '/')}'\n" for p in segs))
    base = os.path.join(work, "base.mp4")
    run([FFMPEG, "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", base])
    return base, sum(float(s["dur"]) for s in cfg["shots"])


# ---------------------------------------------------------------- overlay sprites
def shadowed(img, blur=10, off=(0, 8), alpha=150):
    pad = blur * 3
    out = Image.new("RGBA", (img.width + pad * 2, img.height + pad * 2), (0, 0, 0, 0))
    sh = Image.new("RGBA", img.size, (0, 0, 0, 0))
    sh.putalpha(img.getchannel("A").point(lambda a: a * alpha // 255))
    out.alpha_composite(sh.filter(ImageFilter.GaussianBlur(blur)) if blur else sh, (pad + off[0], pad + off[1]))
    out.alpha_composite(img, (pad, pad))
    return out


def arrow_sprite(size, color=RED):
    """Chunky glossy 3D arrow pointing DOWN (rotate with angle). Darker bevel + highlight like the refs."""
    s = 4  # supersample
    w, h = int(size * 0.9) * s, int(size * 1.1) * s
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    sw, hh = w * 0.42, h * 0.48
    poly = [(w / 2 - sw / 2, 0), (w / 2 + sw / 2, 0), (w / 2 + sw / 2, hh), (w, hh), (w / 2, h), (0, hh), (w / 2 - sw / 2, hh)]
    dark = tuple(int(c * 0.55) for c in color)
    d.polygon([(x + 0.06 * w, y + 0.05 * h) for x, y in poly], fill=dark + (255,))  # extrusion
    d.polygon(poly, fill=color + (255,))
    hl = [(w / 2 - sw / 2 + 0.05 * w, 0.04 * h), (w / 2 - sw / 2 + 0.16 * w, 0.04 * h), (w / 2 - sw / 2 + 0.16 * w, hh + 0.02 * h),
          (w / 2 - 0.05 * w, h * 0.86), (w * 0.12, hh + 0.04 * h)]
    hl_img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    ImageDraw.Draw(hl_img).polygon(hl, fill=(255, 255, 255, 70))
    im.alpha_composite(hl_img)
    return shadowed(im.resize((w // s, h // s), Image.LANCZOS), 8, (0, 10))


def x_sprite(size, color=RED):
    s = 4
    n = size * s
    im = Image.new("RGBA", (n, n), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    t = int(n * 0.17)
    for (a, b) in [((t, t), (n - t, n - t)), ((n - t, t), (t, n - t))]:
        d.line([a, b], fill=(255, 255, 255, 255), width=int(t * 1.35))
    for (a, b) in [((t, t), (n - t, n - t)), ((n - t, t), (t, n - t))]:
        d.line([a, b], fill=color + (255,), width=t)
    return shadowed(im.resize((size, size), Image.LANCZOS), 6, (0, 6))


def text_sprite(text, size, style="red3d", color=None, max_w=980):
    """styles: red3d (bold red, white stroke, drop extrusion: '1 Crore', '?'),
               neon  (red glow text: 'Hawaladar'), white3d (white bold + dark extrusion: map labels),
               title (white text on solid red bar: hook title), plain (white bold w/ shadow)"""
    f = font(BOLD_FONTS, size)
    col = tuple(color) if color else (RED if style in ("red3d", "neon") else (255, 255, 255))
    d0 = ImageDraw.Draw(Image.new("RGBA", (1, 1)))
    bx = d0.textbbox((0, 0), text, font=f, stroke_width=max(2, size // 14))
    tw, th = bx[2] - bx[0], bx[3] - bx[1]
    pad = size // 2
    im = Image.new("RGBA", (tw + pad * 2, th + pad * 2), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    o = (pad - bx[0], pad - bx[1])
    if style == "title":
        bar = Image.new("RGBA", (tw + size, th + int(size * 0.6)), RED + (255,))
        ImageDraw.Draw(bar).rectangle([0, 0, bar.width - 1, bar.height - 1], outline=(255, 255, 255, 255), width=max(2, size // 18))
        ImageDraw.Draw(bar).text((size // 2 - bx[0], int(size * 0.3) - bx[1]), text, font=f, fill=(255, 255, 255, 255))
        return bar
    if style == "neon":
        glow = Image.new("RGBA", im.size, (0, 0, 0, 0))
        ImageDraw.Draw(glow).text(o, text, font=f, fill=col + (255,), stroke_width=size // 8, stroke_fill=col + (255,))
        im.alpha_composite(glow.filter(ImageFilter.GaussianBlur(size // 5)))
        im.alpha_composite(glow.filter(ImageFilter.GaussianBlur(size // 12)))
        d.text(o, text, font=f, fill=(255, 235, 235, 255), stroke_width=max(2, size // 20), stroke_fill=col + (255,))
        return im
    if style in ("red3d", "white3d"):
        depth = max(3, size // 14)
        ext = tuple(int(c * 0.5) for c in col) if style == "red3d" else (40, 40, 48)
        for k in range(depth, 0, -1):
            d.text((o[0], o[1] + k), text, font=f, fill=ext + (255,), stroke_width=max(2, size // 16), stroke_fill=ext + (255,))
        stroke = (255, 255, 255) if style == "red3d" else (30, 30, 36)
        d.text(o, text, font=f, fill=col + (255,), stroke_width=max(2, size // 16), stroke_fill=stroke + (255,))
        return shadowed(im, 8, (0, 8))
    d.text(o, text, font=f, fill=col + (255,))
    return shadowed(im, 6, (0, 4), 200)


def toptitle_sprite(lines, size=64):
    """Reference-video top-left phrase titles: stacked ALL-CAPS bold lines, each with its
    own colour, NO bar/background, soft shadow + thin dark stroke (e.g. white line over a
    red/yellow/green line). lines = [\"TEXT\", {\"text\": \"...\", \"color\": [r,g,b]}, ...]
    or a single-level list of dicts. Left-aligned inside the sprite."""
    norm = []
    for ln in lines:
        if isinstance(ln, str):
            norm.append((ln, (255, 255, 255)))
        else:
            norm.append((ln["text"], tuple(ln.get("color", [255, 255, 255]))))
    f = font(BOLD_FONTS, size)
    d0 = ImageDraw.Draw(Image.new("RGBA", (1, 1)))
    sw = max(2, size // 22)
    widths, heights = [], []
    for text, _c in norm:
        bx = d0.textbbox((0, 0), text, font=f, stroke_width=sw)
        widths.append(bx[2] - bx[0])
        heights.append(bx[3] - bx[1])
    pad = size // 2
    lh = int(size * 1.12)
    im = Image.new("RGBA", (max(widths) + pad * 2, lh * len(norm) + pad), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    for k, (text, col) in enumerate(norm):
        bx = d0.textbbox((0, 0), text, font=f, stroke_width=sw)
        d.text((pad - bx[0], pad // 2 + k * lh - bx[1]), text, font=f, fill=col + (255,),
               stroke_width=sw, stroke_fill=(0, 0, 0, 200))
    return shadowed(im, 6, (0, 4), 210)


def pin_sprite(size, color=RED):
    s = 4
    w, h = int(size * 0.75) * s, size * s
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    r = w / 2
    d.polygon([(w * 0.1, r * 1.25), (w * 0.9, r * 1.25), (w / 2, h)], fill=tuple(int(c * 0.8) for c in color) + (255,))
    d.ellipse([0, 0, w, w], fill=color + (255,))
    d.ellipse([w * 0.3, w * 0.3, w * 0.7, w * 0.7], fill=(255, 255, 255, 255))
    d.ellipse([w * 0.18, w * 0.1, w * 0.45, w * 0.3], fill=(255, 255, 255, 80))
    return shadowed(im.resize((w // s, h // s), Image.LANCZOS), 6, (0, 8))


def rounded(img, r):
    m = Image.new("L", img.size, 0)
    ImageDraw.Draw(m).rounded_rectangle([0, 0, img.width - 1, img.height - 1], r, fill=255)
    out = img.convert("RGBA")
    out.putalpha(m)
    return out


def card_sprite(path, w, source=None, quote=None, border=6):
    src = Image.open(path).convert("RGBA")
    h = int(src.height * w / src.width)
    src = src.resize((w, h), Image.LANCZOS)
    canvas = Image.new("RGBA", (w + border * 2, h + border * 2), (255, 255, 255, 255))
    canvas.alpha_composite(src, (border, border))
    if quote:  # dark band with bold Hindi/Hinglish quote at the bottom (the 'labour ki tarah' card)
        f = font(["NirmalaB.ttc", "Nirmala.ttc"] + BOLD_FONTS, int(w * 0.085))
        lines = wrap(quote, f, w - 60)
        lh = int(f.size * 1.25)
        band = Image.new("RGBA", (w, lh * len(lines) + 40), (20, 20, 20, 235))
        bd = ImageDraw.Draw(band)
        for k, ln in enumerate(lines):
            tw = bd.textlength(ln, font=f)
            bd.text(((w - tw) / 2, 20 + k * lh), ln, font=f, fill=(255, 255, 255, 255))
        canvas.alpha_composite(band, (border, border + h - band.height))
    if source:
        f = font(CAP_FONTS, 22)
        ImageDraw.Draw(canvas).text((border + 14, border + 10), source, font=f, fill=(255, 255, 255, 230), stroke_width=2, stroke_fill=(0, 0, 0, 160))
    return shadowed(rounded(canvas, 18), 14, (0, 10), 170)


def circle_sprite(path, d, ring=7):
    src = Image.open(path).convert("RGBA")
    k = max(d / src.width, d / src.height)
    src = src.resize((int(src.width * k) + 1, int(src.height * k) + 1), Image.LANCZOS)
    src = src.crop(((src.width - d) // 2, (src.height - d) // 2, (src.width - d) // 2 + d, (src.height - d) // 2 + d))
    out = Image.new("RGBA", (d + ring * 2, d + ring * 2), (0, 0, 0, 0))
    ImageDraw.Draw(out).ellipse([0, 0, out.width - 1, out.height - 1], fill=(255, 255, 255, 255))
    m = Image.new("L", (d, d), 0)
    ImageDraw.Draw(m).ellipse([0, 0, d - 1, d - 1], fill=255)
    src.putalpha(m)
    out.alpha_composite(src, (ring, ring))
    return shadowed(out, 10, (0, 8))


def wrap(text, f, max_w):
    d = ImageDraw.Draw(Image.new("RGBA", (1, 1)))
    lines, cur = [], ""
    for w in text.split():
        t = (cur + " " + w).strip()
        if cur and d.textlength(t, font=f) > max_w:
            lines.append(cur)
            cur = w
        else:
            cur = t
    if cur:
        lines.append(cur)
    return lines


def caption_sprite(text, size=50, max_w=760):
    f = font(CAP_FONTS, size)
    lines = wrap(text, f, max_w)
    lh = int(size * 1.18)
    W = max_w + 80
    im = Image.new("RGBA", (W, lh * len(lines) + 40), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    for k, ln in enumerate(lines):
        tw = d.textlength(ln, font=f)
        d.text(((W - tw) / 2, 16 + k * lh), ln, font=f, fill=(255, 255, 255, 255), stroke_width=2, stroke_fill=(0, 0, 0, 90))
    return shadowed(im, 7, (0, 3), 230)


# ---------------------------------------------------------------- captions from words
def chunk_words(words, max_chars=34, max_gap=0.35, max_dur=2.6):
    caps, cur = [], []
    for w in words:
        t = w["w"].strip()
        if not t:
            continue
        txt = " ".join(x["w"].strip() for x in cur + [w])
        brk = cur and (len(txt) > max_chars * 2 or w["s"] - cur[-1]["e"] > max_gap or w["e"] - cur[0]["s"] > max_dur)
        if brk:
            caps.append(cur)
            cur = []
        cur.append(w)
        if t[-1] in ".?!,":
            if len(" ".join(x["w"].strip() for x in cur)) > 14:
                caps.append(cur)
                cur = []
    if cur:
        caps.append(cur)
    out = []
    for i, c in enumerate(caps):
        t1 = caps[i + 1][0]["s"] if i + 1 < len(caps) else c[-1]["e"] + 0.4
        out.append({"t0": c[0]["s"], "t1": min(t1, c[-1]["e"] + 0.5), "text": " ".join(x["w"].strip() for x in c)})
    return out


# ---------------------------------------------------------------- animation
def ease_back(p):
    c1, c3 = 1.70158, 2.70158
    return 1 + c3 * (p - 1) ** 3 + c1 * (p - 1) ** 2


def anim(o, t):
    """returns (scale, dx, dy, alpha) for overlay o at absolute time t"""
    a = t - o["t0"]
    b = o["t1"] - t
    pop = o.get("pop", 0.22)
    sc = 1.0
    if o.get("in", "pop") == "pop" and a < pop:
        sc = max(0.05, ease_back(a / pop))
    alpha = 1.0
    if a < 0.08 and o.get("in", "pop") != "cut":
        alpha = a / 0.08
    if o.get("in", "pop") != "cut" and b < o.get("out", 0.12):
        alpha = min(alpha, b / o.get("out", 0.12))
    dx = dy = 0.0
    if o.get("in", "pop") == "slide":  # titles slide in from the left with ease-out
        pp = min(1.0, max(0.0, a / o.get("slide_dur", 0.35)))
        e = 1 - (1 - pp) ** 3
        dx -= (1 - e) * o.get("slide_px", 260)
        alpha = min(alpha, max(0.001, e))
    if o.get("bob", o["type"] in ("arrow", "pin")):
        amp = o.get("bob_px", 14)
        ang = math.radians(o.get("angle", 0))
        ph = math.sin(2 * math.pi * 1.6 * a) * amp
        dx, dy = -math.sin(ang) * ph, math.cos(ang) * ph   # bob along the arrow's pointing direction
    return sc, dx, dy, max(0.0, min(1.0, alpha))


def make_sprite(o, root):
    t = o["type"]
    sz = int(o.get("size", 150))
    col = tuple(o["color"]) if "color" in o else RED
    if t == "arrow":
        im = arrow_sprite(sz, col)
    elif t == "x":
        im = x_sprite(sz, col)
    elif t == "question":
        im = text_sprite("?", sz, "red3d")
    elif t == "pin":
        im = pin_sprite(sz, col)
    elif t == "label":
        im = text_sprite(o["text"], sz, o.get("style", "red3d"), o.get("color"))
    elif t == "toptitle":
        im = toptitle_sprite(o["lines"], o.get("size", 64))
    elif t == "title":
        im = text_sprite(o["text"], o.get("size", 56), "title")
        if o.get("sub"):
            sub = text_sprite(o["sub"], int(o.get("size", 56) * 0.5), "plain")
            c = Image.new("RGBA", (max(im.width, sub.width), im.height + sub.height - 40), (0, 0, 0, 0))
            c.alpha_composite(im, ((c.width - im.width) // 2, 0))
            c.alpha_composite(sub, ((c.width - sub.width) // 2, im.height - 40))
            im = c
    elif t == "card":
        im = card_sprite(os.path.join(root, o["img"]), int(o.get("w", 620)), o.get("source"), o.get("quote"))
    elif t == "circle":
        im = circle_sprite(os.path.join(root, o["img"]), int(o.get("d", 260)))
    elif t == "png":
        im = Image.open(os.path.join(root, o["img"])).convert("RGBA")
        if "w" in o:
            im = im.resize((int(o["w"]), int(im.height * o["w"] / im.width)), Image.LANCZOS)
        im = shadowed(im, 8, (0, 8)) if o.get("shadow", True) else im
    elif t == "pill":
        im = pill_sprite(o["text"], int(o.get("size", 54)), tuple(o.get("bg", RED)), tuple(o.get("fg", (255, 255, 255))))
    elif t == "caption":
        im = caption_sprite(o["text"], o.get("size", 50))
    else:
        raise ValueError(f"unknown overlay type {t}")
    if o.get("angle"):
        im = im.rotate(-o["angle"], resample=Image.BICUBIC, expand=True)
    return im


def handle_sprite(text):
    f = font(CAP_FONTS, 30)
    d0 = ImageDraw.Draw(Image.new("RGBA", (1, 1)))
    tw = int(d0.textlength(text, font=f))
    im = Image.new("RGBA", (tw + 60, 46), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 9, 38, 37], 8, fill=RED + (255,))
    d.polygon([(14, 15), (14, 31), (28, 23)], fill=(255, 255, 255, 255))
    d.text((48, 5), text, font=f, fill=(255, 255, 255, 255))
    return shadowed(im, 4, (0, 2), 160)



# ---------------------------------------------------------------- dynamic sprites (v3 motion graphics)
def ease_out(p):
    p = max(0.0, min(1.0, p))
    return 1 - (1 - p) ** 3


def fmt_num(v, decimals=0):
    if decimals:
        return f"{v:,.{decimals}f}"
    return f"{round(v):,}"


def pill_sprite(text, size=54, bg=RED, fg=(255, 255, 255)):
    f = font(BOLD_FONTS, size)
    d0 = ImageDraw.Draw(Image.new("RGBA", (1, 1)))
    bx = d0.textbbox((0, 0), text, font=f, stroke_width=2)
    tw, th = bx[2] - bx[0], bx[3] - bx[1]
    pad_x, pad_y = int(size * 0.7), int(size * 0.42)
    im = Image.new("RGBA", (tw + pad_x * 2, th + pad_y * 2), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([3, 3, im.width - 4, im.height - 4], (im.height) // 2, fill=bg + (255,), outline=(255, 255, 255, 255), width=4)
    d.text((pad_x - bx[0], pad_y - bx[1]), text, font=f, fill=fg + (255,), stroke_width=2, stroke_fill=(0, 0, 0, 90))
    return shadowed(im, 10, (0, 8), 170)


def _panel(im, d, pad=38, fill=(10, 18, 24, 205), r=34):
    d.rounded_rectangle([0, 0, im.width - 1, im.height - 1], r, fill=fill, outline=(255, 255, 255, 70), width=3)


def counter_sprite(o, t):
    """Big number counting up (ease-out) + label below. o: to, suffix, label, color, size, delay, count_dur, panel."""
    a = t - o["t0"] - o.get("delay", 0.0)
    p = ease_out(a / o.get("count_dur", 1.4)) if a > 0 else 0.0
    val = o.get("from", 0) + (o["to"] - o.get("from", 0)) * p
    txt = fmt_num(val, o.get("decimals", 0)) + o.get("suffix", "")
    size = int(o.get("size", 118))
    f = font(BOLD_FONTS, size)
    col = tuple(o.get("color", (255, 255, 255)))
    lab = o.get("label", "")
    lf = font(BOLD_FONTS, int(size * 0.34))
    d0 = ImageDraw.Draw(Image.new("RGBA", (1, 1)))
    bx = d0.textbbox((0, 0), txt, font=f, stroke_width=max(2, size // 16))
    lb = d0.textbbox((0, 0), lab, font=lf, stroke_width=2) if lab else (0, 0, 0, 0)
    tw = max(bx[2] - bx[0], lb[2] - lb[0])
    pad = 44
    th = (bx[3] - bx[1]) + ((lb[3] - lb[1]) + 14 if lab else 0)
    im = Image.new("RGBA", (int(tw) + pad * 2, th + pad * 2), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    if o.get("panel", True):
        _panel(im, d)
    sw = max(2, size // 16)
    for k in range(5, 0, -1):  # extrusion
        d.text((pad - bx[0], pad + k - bx[1]), txt, font=f, fill=tuple(int(c * 0.45) for c in col) + (255,), stroke_width=sw, stroke_fill=tuple(int(c * 0.45) for c in col) + (255,))
    d.text((pad - bx[0], pad - bx[1]), txt, font=f, fill=col + (255,), stroke_width=sw, stroke_fill=(255, 255, 255, 255))
    if lab:
        d.text((pad + (tw - (lb[2] - lb[0])) / 2 - lb[0], pad + (bx[3] - bx[1]) + 12 - lb[1]), lab, font=lf, fill=(255, 255, 255, 255), stroke_width=2, stroke_fill=(0, 0, 0, 160))
    return shadowed(im, 10, (0, 8), 175)


def bar_sprite(o, t):
    """Horizontal progress bar: track + fill animating to pct% (ease-out) + label and %/value text."""
    a = t - o["t0"] - o.get("delay", 0.0)
    p = ease_out(a / o.get("count_dur", 1.5)) if a > 0 else 0.0
    pct = o.get("pct", 100) * p
    w = int(o.get("w", 800)); bh = int(o.get("h", 46))
    lab = o.get("label", "")
    lsize = int(o.get("size", 46))
    lf = font(BOLD_FONTS, lsize)
    vf = font(BOLD_FONTS, int(o.get("vsize", 54)))
    col = tuple(o.get("color", (43, 217, 107)))
    pad = 36
    val_txt = o.get("fixed_text") if (p >= 0.999 and o.get("fixed_text")) else (o.get("fixed_text", "") if p < 1 and o.get("pct_text_mode") == "fixed" else fmt_num(pct, o.get("decimals", 0)) + "%")
    if o.get("value_mode") == "fixed_always":
        val_txt = o.get("fixed_text", "")
    d0 = ImageDraw.Draw(Image.new("RGBA", (1, 1)))
    lw = d0.textlength(lab, font=lf) if lab else 0
    vw = d0.textlength(val_txt, font=vf)
    inner_w = w
    total_w = max(inner_w, int(lw), int(vw)) + pad * 2
    lab_h = int(lsize * 1.35) if lab else 0
    im = Image.new("RGBA", (int(total_w), lab_h + bh + 58 + pad * 2), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    if o.get("panel", True):
        _panel(im, d)
    y = pad
    if lab:
        d.text((pad, y), lab, font=lf, fill=(255, 255, 255, 255), stroke_width=2, stroke_fill=(0, 0, 0, 150))
        y += lab_h
    d.rounded_rectangle([pad, y, pad + inner_w, y + bh], bh // 2, fill=(255, 255, 255, 46), outline=(255, 255, 255, 90), width=2)
    fw = int(inner_w * pct / 100)
    if fw > bh:
        d.rounded_rectangle([pad, y, pad + fw, y + bh], bh // 2, fill=col + (255,))
        hl = Image.new("RGBA", (fw, bh), (0, 0, 0, 0))
        ImageDraw.Draw(hl).rounded_rectangle([0, 0, fw - 1, bh // 2], bh // 2, fill=(255, 255, 255, 70))
        im.alpha_composite(hl, (pad, y))
    d = ImageDraw.Draw(im)
    d.text((max(pad, pad + inner_w - vw), y + bh + 8), val_txt, font=vf, fill=col + (255,), stroke_width=2, stroke_fill=(0, 0, 0, 150))
    return shadowed(im, 10, (0, 8), 175)


def checklist_sprite(o, t):
    """Card with rows ticking in one by one: box pops, green tick draws on, text fades in."""
    items = o["items"]
    size = int(o.get("size", 44))
    f = font(BOLD_FONTS, size)
    w = int(o.get("w", 860))
    row_h = int(o.get("row_h", 92))
    pad = 40
    im = Image.new("RGBA", (w + pad * 2, row_h * len(items) + pad * 2 - 10), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, im.width - 1, im.height - 1], 36, fill=(255, 255, 255, 248), outline=(0, 0, 0, 40), width=3)
    d = ImageDraw.Draw(im)
    bad = set(o.get("x_items", []))
    for i, item in enumerate(items):
        yy = pad + i * row_h
        a = t - o["t0"] - o.get("delay", 0.0) - i * o.get("stagger", 0.55)
        p_in = ease_out(a / 0.3) if a > 0 else 0.0
        alpha = int(70 + 185 * p_in)
        box = int(52 * max(0.05, ease_back(min(1.0, a / 0.28)))) if a > 0 else 52
        bx0, by0 = pad + 6, yy + (row_h - box) // 2
        ok = i not in bad
        d.rounded_rectangle([bx0, by0, bx0 + box, by0 + box], 12, outline=(43, 200, 100, alpha) if ok else (232, 20, 28, alpha), width=6)
        if a > 0.1:
            tp = min(1.0, (a - 0.1) / 0.22)
            if ok:
                pts = [(bx0 + box * 0.18, by0 + box * 0.54), (bx0 + box * 0.42, by0 + box * 0.78 * tp + box * 0.2), (bx0 + box * 0.84, by0 + box * 0.26)]
                d.line(pts, fill=(43, 200, 100, alpha), width=10, joint="curve")
            else:
                ix = box * (0.5 + 0.34 * tp) - box * 0.34 * tp
                d.line([bx0 + box * 0.22, by0 + box * 0.22, bx0 + box * 0.78, by0 + box * 0.78], fill=(232, 20, 28, alpha), width=9)
                d.line([bx0 + box * 0.78, by0 + box * 0.22, bx0 + box * 0.22, by0 + box * 0.78], fill=(232, 20, 28, alpha), width=9)
        col = (24, 32, 40, alpha)
        d.text((pad + 86, yy + (row_h - size) // 2 - 4), item, font=f, fill=col)
    return shadowed(im, 12, (0, 10), 180)


DYNAMIC_TYPES = {"counter", "bar", "checklist"}


def make_dynamic_sprite(o, t):
    if o["type"] == "counter":
        return counter_sprite(o, t)
    if o["type"] == "bar":
        return bar_sprite(o, t)
    return checklist_sprite(o, t)


# ---------------------------------------------------------------- main
def main():
    cfg_path = os.path.abspath(sys.argv[1])
    preview = "--preview" in sys.argv
    root = os.path.dirname(cfg_path)
    cfg = json.load(open(cfg_path, encoding="utf-8"))
    W, H, fps = cfg.get("W", 1080), cfg.get("H", 1920), cfg.get("fps", 30)
    work = os.path.join(root, "_build")
    os.makedirs(work, exist_ok=True)

    base, dur = build_base(cfg, root, work, W, H, fps)
    print(f"base {dur:.2f}s")

    # overlays list (captions included as overlays)
    ovs = [dict(o) for o in cfg.get("overlays", [])]
    caps = cfg.get("captions", [])
    if isinstance(caps, str):  # path to words json -> auto chunk
        caps = chunk_words(json.load(open(os.path.join(root, caps), encoding="utf-8")), cfg.get("caption_chars", 34))
        json.dump(caps, open(os.path.join(work, "captions_auto.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    cy = cfg.get("caption_y", 0.575)
    for c in caps:
        if c.get("hide"):
            continue
        ovs.append({"type": "caption", "t0": c["t0"], "t1": c["t1"], "text": c["text"], "x": W // 2,
                    "y": int(H * c.get("y", cy)), "in": "cut", "z": 99, "size": cfg.get("caption_size", 50)})
    for o in ovs:
        if o["type"] not in DYNAMIC_TYPES:
            o["_img"] = make_sprite(o, root)
    ovs.sort(key=lambda o: o.get("z", 10))
    hd = handle_sprite(cfg["handle"]) if cfg.get("handle") else None

    # overlay pass: python draws RGBA frames, ffmpeg composites on base
    ow, oh = (W // 2, H // 2) if preview else (W, H)
    k = ow / W
    vid = os.path.join(work, "video.mp4")
    p = subprocess.Popen([FFMPEG, "-v", "error", "-y", "-i", base,
                          "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{ow}x{oh}", "-r", str(fps), "-i", "-",
                          "-filter_complex", f"[0:v]tpad=stop_mode=clone:stop_duration=120,scale={ow}:{oh}[b];[b][1:v]overlay=0:0:shortest=1,format=yuv420p[v]",
                          "-map", "[v]", "-c:v", "libx264", "-crf", "17" if not preview else "24", "-preset", "medium" if not preview else "ultrafast", vid],
                         stdin=subprocess.PIPE)
    cache = {}
    blank = Image.new("RGBA", (ow, oh), (0, 0, 0, 0))
    nfr = int(round(dur * fps))
    for fi in range(nfr):
        t = fi / fps
        fr = blank.copy()
        if hd and t >= cfg.get("handle_from", 0):
            fr.alpha_composite(hd if not preview else hd.resize((int(hd.width * k), int(hd.height * k))), (int(36 * k), int(cfg.get("handle_y", 70) * k)))
        for o in ovs:
            if not (o["t0"] <= t < o["t1"]):
                continue
            sc, dx, dy, al = anim(o, t)
            sc *= k
            if o["type"] in DYNAMIC_TYPES:
                im = make_dynamic_sprite(o, t)
                if k != 1:
                    im = im.resize((max(1, int(im.width * k)), max(1, int(im.height * k))), Image.BILINEAR)
                if al < 1:
                    im = im.copy()
                    im.putalpha(im.getchannel("A").point(lambda v, al=al: int(v * al)))
                if o.get("anchor") == "left":
                    x = int((o["x"] + dx) * k)
                else:
                    x = int((o["x"] + dx) * k - im.width / 2)
                y = int((o["y"] + dy) * k - im.height / 2)
                fr.alpha_composite(im, (x, y)) if 0 <= x and 0 <= y and x + im.width <= ow and y + im.height <= oh else fr.paste(im, (x, y), im)
                continue
            key = (id(o), round(sc, 3))
            im = cache.get(key)
            if im is None:
                im = o["_img"] if sc == 1 else o["_img"].resize((max(1, int(o["_img"].width * sc)), max(1, int(o["_img"].height * sc))), Image.BILINEAR)
                if len(cache) > 4000:
                    cache.clear()
                cache[key] = im
            if al < 1:
                im = im.copy()
                im.putalpha(im.getchannel("A").point(lambda v, al=al: int(v * al)))
            if o.get("anchor") == "left":
                x = int((o["x"] + dx) * k)
            else:
                x = int((o["x"] + dx) * k - im.width / 2)
            y = int((o["y"] + dy) * k - im.height / 2)
            fr.alpha_composite(im, (x, y)) if 0 <= x and 0 <= y and x + im.width <= ow and y + im.height <= oh else fr.paste(im, (x, y), im)
        p.stdin.write(fr.tobytes())
        if fi % (fps * 5) == 0:
            print(f"  overlay {t:5.1f}/{dur:.1f}s", flush=True)
    p.stdin.close()
    p.wait()

    # audio
    a = cfg.get("audio", {})
    ins, fc, mix = [], [], []
    n = 0
    if a.get("vo"):
        ins += ["-i", os.path.join(root, a["vo"])]
        off = int(a.get("vo_offset", 0) * 1000)
        fc.append(f"[{n}:a]aresample=48000,aformat=channel_layouts=stereo,adelay={off}|{off},loudnorm=I=-14:TP=-1.5:LRA=7,apad,atrim=0:{dur},asplit=2[vo][sc]")
        mix.append("[vo]")
        n += 1
    if a.get("bgm"):
        b = a["bgm"]
        ins += ["-ss", str(b.get("start", 0)), "-i", b["file"] if os.path.isabs(b["file"]) else os.path.join(root, b["file"])]
        fc.append(f"[{n}:a]aresample=48000,aformat=channel_layouts=stereo,volume={b.get('db', -27)}dB,afade=t=in:d=0.4,"
                  f"afade=t=out:st={max(0, dur - 1.2)}:d=1.2,apad,atrim=0:{dur}[bg0]")
        if a.get("vo"):
            fc.append("[bg0][sc]sidechaincompress=threshold=0.04:ratio=3:attack=20:release=300[bg]")
        else:
            fc.append("[bg0]anull[bg]")
        mix.append("[bg]")
        n += 1
    elif a.get("vo"):
        fc.append("[sc]anullsink")
    for s in a.get("sfx", []):
        ins += ["-i", s["file"] if os.path.isabs(s["file"]) else os.path.join(root, s["file"])]
        ms = int(s["t"] * 1000)
        fc.append(f"[{n}:a]aresample=48000,aformat=channel_layouts=stereo,volume={s.get('db', -8)}dB,adelay={ms}|{ms},apad,atrim=0:{dur}[s{n}]")
        mix.append(f"[s{n}]")
        n += 1
    final = os.path.join(root, cfg.get("out", "final.mp4") if not preview else "preview.mp4")
    if mix:
        fc.append(f"{''.join(mix)}amix=inputs={len(mix)}:normalize=0,atrim=0:{dur},alimiter=limit=0.89[out]")
        fcp = os.path.join(work, "_afc.txt")
        open(fcp, "w").write(";\n".join(fc))
        wav = os.path.join(work, "mix.wav")
        run([FFMPEG, "-v", "error", "-y", *ins, "-filter_complex", open(fcp, encoding="utf-8").read(), "-map", "[out]", "-ar", "48000", wav])
        run([FFMPEG, "-v", "error", "-y", "-i", vid, "-i", wav, "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
             "-shortest", "-movflags", "+faststart", final])
    else:
        shutil.copy2(vid, final)
    print("->", final)


if __name__ == "__main__":
    main()
