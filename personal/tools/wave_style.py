"""@philojanet modern royal style with waves (Dec 2026).

Deep royal-blue gradient, layered blue waves with brushed-gold wave lines, ivory slides with the same waves,
a thin gold frame and a small gold fleur-de-lis. Easy-to-read type only:
Times-style serif (Liberation Serif) for headlines, Calibri-style sans (Carlito) for labels and body.

  cover_slide(kicker, title, subtitle)
  text_slide(i, n, headline, sub)
  cta_slide(title, line, foot)
  single_post(kicker, title, items, closer, verse=None) -> (img, bottom); bottom must stay < 1100
  wave_background(size, dark=True)        background for quote Reels
  save(slides, folder, slug)
"""
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import math, os

W, H = 1080, 1350
NAVY_TOP = (28, 48, 104); NAVY_BOT = (10, 18, 46)
IVORY = (250, 246, 238); IVORY_2 = (240, 233, 220)
INK = (18, 30, 72); BODY_INK = (62, 72, 100); SOFT = (214, 220, 236); GOLD = (205, 170, 100)

_FD = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "fonts")
SERIF = os.path.join(_FD, "LiberationSerif-Regular.ttf")
SERIF_I = os.path.join(_FD, "LiberationSerif-Italic.ttf")
SERIF_B = os.path.join(_FD, "LiberationSerif-Bold.ttf")
SANS = os.path.join(_FD, "Carlito-Regular.ttf")
SANS_B = os.path.join(_FD, "Carlito-Bold.ttf")
SANS_I = os.path.join(_FD, "Carlito-Italic.ttf")
SYM = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
HANDLE = "@PHILOJANET"


def F(path, size):
    return ImageFont.truetype(path, size)


# ---------- gold ----------
_FOILS = {}


def _foil(size):
    if size in _FOILS: return _FOILS[size]
    w, h = size
    stops = [(0, (160, 120, 58)), (0.35, (228, 196, 128)), (0.5, (250, 230, 176)), (0.7, (208, 168, 98)), (1, (150, 110, 52))]
    ramp = Image.new("RGB", (512, 1))
    for i in range(512):
        t = i / 511
        for k in range(len(stops) - 1):
            a, ca = stops[k]; b, cb = stops[k + 1]
            if a <= t <= b:
                u = (t - a) / (b - a); ramp.putpixel((i, 0), tuple(int(ca[j] + (cb[j] - ca[j]) * u) for j in range(3))); break
    g = ramp.resize((w + h, 1)).resize((w + h, h)); out = Image.new("RGB", size)
    for y in range(0, h, 4):
        out.paste(g.crop((int(y * 0.4), y, int(y * 0.4) + w, min(h, y + 4))), (0, y))
    _FOILS[size] = out
    return out


def gold(img, mask):
    img.paste(_foil(img.size), (0, 0), mask)


# ---------- waves ----------
def _wave_pts(w, base, amp, length, phase, step=6):
    return [(x, base + amp * math.sin(2 * math.pi * x / length + phase)) for x in range(-step, w + 2 * step, step)]


def waves(img, top_frac=0.78, dark=True, flip=False):
    """Layered wave bands across the bottom (or top when flip=True) with gold crest lines."""
    w, h = img.size
    layers = ([(28, 52, 112), (20, 38, 88), (12, 22, 56)] if dark else [(226, 214, 190), (212, 196, 166), (30, 48, 100)])
    alphas = [150, 190, 235] if dark else [170, 200, 240]
    specs = [(top_frac, 26, w * 0.9, 0.0), (top_frac + 0.05, 30, w * 1.1, 1.6), (top_frac + 0.10, 22, w * 0.75, 3.1)]
    gm = Image.new("L", (w, h), 0); gd = ImageDraw.Draw(gm)
    for (frac, amp, length, ph), col, a in zip(specs, layers, alphas):
        base = h * frac if not flip else h * (1 - frac)
        pts = _wave_pts(w, base, amp, length, ph)
        poly = pts + ([(w + 10, h + 10), (-10, h + 10)] if not flip else [(w + 10, -10), (-10, -10)])
        o = Image.new("RGBA", (w, h), (0, 0, 0, 0)); ImageDraw.Draw(o).polygon(poly, fill=col + (a,))
        img.paste(o, (0, 0), o)
        gd.line(pts, fill=255, width=3 if frac == top_frac else 2, joint="curve")
    # one thin extra gold line floating above
    base = h * (top_frac - 0.035) if not flip else h * (1 - top_frac + 0.035)
    gd.line(_wave_pts(w, base, 18, w * 1.3, 0.8), fill=200, width=1, joint="curve")
    gold(img, gm.filter(ImageFilter.GaussianBlur(0.6)))


def _gradient(size, top, bot):
    w, h = size
    g = Image.new("RGB", (1, 256))
    for i in range(256):
        t = i / 255; g.putpixel((0, i), tuple(int(top[j] + (bot[j] - top[j]) * t) for j in range(3)))
    return g.resize(size)


def frame(img, inset=48):
    w, h = img.size
    m = Image.new("L", (w, h), 0); d = ImageDraw.Draw(m)
    d.rounded_rectangle([inset, inset, w - inset, h - inset], radius=18, outline=255, width=2)
    d.rectangle([w / 2 - 46, inset - 4, w / 2 + 46, inset + 4], fill=0)
    d.text((w / 2, inset), "\u269C", font=F(SYM, 38), fill=255, anchor="mm")
    gold(img, m)


def wave_background(size=(W, H), dark=True, top_frac=None):
    w, h = size
    img = _gradient(size, NAVY_TOP, NAVY_BOT) if dark else _gradient(size, IVORY, IVORY_2)
    tf = top_frac or (0.80 if h < 1500 else 0.82)
    waves(img, tf, dark)
    # a soft echo of the waves at the top-right corner
    o = Image.new("L", size, 0); od = ImageDraw.Draw(o)
    for k, a in enumerate((150, 90)):
        od.line(_wave_pts(w, h * 0.07 + k * 16, 12, w * 0.6, 0.5 + k), fill=a, width=2, joint="curve")
    mask = Image.new("L", size, 0); ImageDraw.Draw(mask).rectangle([int(w * 0.55), 0, w, int(h * 0.15)], fill=255)
    mask = mask.filter(ImageFilter.GaussianBlur(60))
    from PIL import ImageChops
    gold(img, ImageChops.multiply(o, mask))
    frame(img)
    return img


# ---------- text ----------
def _tw(d, t, f, tr):
    return sum(d.textlength(c, font=f) for c in t) + tr * (len(t) - 1)


def text(img, t, f, y, col=None, tr=0):
    w = img.size[0]
    m = Image.new("L", img.size, 0); md = ImageDraw.Draw(m); x = (w - _tw(md, t, f, tr)) / 2
    for c in t:
        md.text((x, y), c, font=f, fill=255); x += md.textlength(c, font=f) + tr
    if col is None: gold(img, m)
    else: img.paste(Image.new("RGB", img.size, col), (0, 0), m)


def wrap(d, t, f, mw):
    words = t.split(); lines, line = [], ""
    for wd in words:
        x = (line + " " + wd).strip()
        if d.textlength(x, font=f) <= mw: line = x
        else: lines.append(line); line = wd
    if line: lines.append(line)
    if len(lines) > 1 and len(lines[-1].split()) == 1 and len(lines[-2].split()) > 2:  # no one-word last line
        prev = lines[-2].split(); lines[-2] = " ".join(prev[:-1]); lines[-1] = prev[-1] + " " + lines[-1]
    return lines


def block(img, t, f, y, col, mw=840, sp=1.25):
    d = ImageDraw.Draw(img)
    for p in t.split("\n"):
        for ln in wrap(d, p, f, mw):
            text(img, ln, f, y, col); y += int(f.size * sp)
    return y


def rule(img, y, w=60):
    m = Image.new("L", img.size, 0); d = ImageDraw.Draw(m); cx = img.size[0] / 2
    pts = [(cx - w + x, y + 5 * math.sin(2 * math.pi * x / (w * 0.67))) for x in range(0, 2 * w + 1, 3)]
    d.line(pts, fill=255, width=3, joint="curve")
    gold(img, m)


def foot(img, col=None):
    text(img, HANDLE, F(SANS_B, 24), img.size[1] - 104, col, 6)


# ---------- slides ----------
def _height(img, t, f, mw, sp):
    d = ImageDraw.Draw(img)
    return sum(len(wrap(d, p, f, mw)) for p in t.split("\n")) * int(f.size * sp)


def cover_slide(kicker, title, subtitle):
    img = wave_background()
    tf, sf = F(SERIF, 104), F(SERIF_I, 46)
    total = 40 + _height(img, title, tf, 860, 1.08) + 70 + _height(img, subtitle, sf, 760, 1.3)
    y = max(220, int(H * 0.42 - total / 2))
    text(img, kicker.upper(), F(SANS_B, 28), y, SOFT, 7)
    y = block(img, title, tf, y + 50, IVORY, 860, 1.08)
    rule(img, y + 28)
    y = block(img, subtitle, sf, y + 70, SOFT, 760, 1.3)
    text(img, "SWIPE  \u203a", F(SANS_B, 24), y + 40, None, 6)
    foot(img, IVORY); return img


def text_slide(i, n, headline, sub):
    img = wave_background(dark=False)
    hf, bf = F(SERIF, 84), F(SANS, 44)
    total = _height(img, headline, hf, 860, 1.12) + 80 + _height(img, sub, bf, 780, 1.35)
    y = max(230, int(H * 0.43 - total / 2))
    text(img, f"{i} / {n}", F(SANS_B, 26), 130, BODY_INK, 4)
    y = block(img, headline, hf, y, INK, 860, 1.12)
    rule(img, y + 26)
    block(img, sub, bf, y + 70, BODY_INK, 780, 1.35)
    foot(img, IVORY); return img


def cta_slide(title, line, foot_text):
    img = wave_background()
    tf, lf = F(SERIF, 92), F(SERIF_I, 46)
    total = _height(img, title, tf, 860, 1.1) + 80 + _height(img, line, lf, 780, 1.3) + 90
    y = max(220, int(H * 0.42 - total / 2))
    y = block(img, title, tf, y, IVORY, 860, 1.1)
    rule(img, y + 26)
    y = block(img, line, lf, y + 70, SOFT, 780, 1.3)
    if foot_text: block(img, foot_text, F(SANS_B, 30), y + 34, None, 840)
    foot(img, IVORY); return img


def single_post(kicker, title, items, closer, verse=None, _top=None):
    if _top is None:
        _, b = single_post(kicker, title, items, closer, verse, 150)
        return single_post(kicker, title, items, closer, verse, 150 + max(0, (1040 - b) // 2))
    img = wave_background()
    text(img, kicker.upper(), F(SANS_B, 26), _top, SOFT, 7)
    y = block(img, title, F(SERIF, 84), _top + 46, IVORY, 880, 1.08)
    if verse: y = block(img, verse, F(SERIF_I, 36), y + 10, SOFT, 820, 1.25)
    rule(img, y + 28); y += 72
    d = ImageDraw.Draw(img)
    for i, h in enumerate(items, 1):
        m = Image.new("L", img.size, 0); ImageDraw.Draw(m).text((150, y), str(i), font=F(SERIF_B, 46), fill=255); gold(img, m)
        for ln in wrap(d, h, F(SANS, 44), 720):
            d.text((220, y + 4), ln, font=F(SANS, 44), fill=IVORY); y += 54
        y += 22
    y = block(img, closer, F(SERIF_I, 52), y + 12, None, 860, 1.2)
    foot(img, IVORY)
    return img, y


def save(slides, folder, slug):
    os.makedirs(folder, exist_ok=True)
    paths = []
    for n, s in enumerate(slides, 1):
        p = os.path.join(folder, f"{slug}-{n:02d}.jpg"); s.save(p, "JPEG", quality=93); paths.append(p)
    return paths
