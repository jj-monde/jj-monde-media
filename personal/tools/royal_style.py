"""@philojanet royal French style (Dec 2026): midnight royal blue with a gold fleur-de-lis damask,
ivory parchment inner slides, brushed-gold ornate frame with corner flourishes, script headings.

Fonts (personal/fonts/): Pinyon Script (headings), Cinzel (small caps kickers), Cormorant Garamond (body).

  cover_slide(kicker, title, subtitle)        royal blue damask, gold script title
  text_slide(i, n, headline, sub)             ivory parchment, navy script headline
  cta_slide(title, line, foot)                royal blue damask closing slide
  single_post(kicker, title, items, closer, verse=None) -> (img, bottom); bottom must stay < 1190
  royal_background(size)                      the damask background, for quote Reels
  save(slides, folder, slug)
"""
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance, ImageChops
import os

W, H = 1080, 1350
ROYAL = (16, 28, 64); ROYAL_D = (9, 16, 40)
IVORY = (248, 242, 228); PARCH = (241, 232, 211); NAVY_INK = (20, 32, 70)
GOLD = (201, 164, 94); SOFT = (222, 214, 196); MUTED_NAVY = (70, 78, 104)

_HERE = os.path.dirname(os.path.abspath(__file__))
_FD = os.path.join(_HERE, "..", "fonts")
SCRIPT = os.path.join(_FD, "PinyonScript-Regular.ttf")
CINZEL = os.path.join(_FD, "Cinzel[wght].ttf")
CORM = os.path.join(_FD, "CormorantGaramond[wght].ttf")
CORM_I = os.path.join(_FD, "CormorantGaramond-Italic[wght].ttf")
SYM = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
ROMAN = ["I", "II", "III", "IV", "V", "VI", "VII", "VIII", "IX", "X"]
HANDLE = "@PHILOJANET"


def F(path, size, wght=None):
    f = ImageFont.truetype(path, size)
    if wght:
        try: f.set_variation_by_axes([wght])
        except Exception: pass
    return f


def _foil(size):
    stops = [(0, (150, 112, 52)), (0.3, (222, 188, 120)), (0.5, (250, 228, 170)),
             (0.7, (205, 165, 95)), (1, (140, 102, 48))]
    w, h = size
    ramp = Image.new("RGB", (512, 1))
    for i in range(512):
        t = i / 511
        for k in range(len(stops) - 1):
            a, ca = stops[k]; b, cb = stops[k + 1]
            if a <= t <= b:
                u = (t - a) / (b - a)
                ramp.putpixel((i, 0), tuple(int(ca[j] + (cb[j] - ca[j]) * u) for j in range(3))); break
    g = ramp.resize((w + h, 1)).resize((w + h, h))
    out = Image.new("RGB", size)
    for y in range(0, h, 4):  # diagonal sheen
        out.paste(g.crop((int(y * 0.4), y, int(y * 0.4) + w, min(h, y + 4))), (0, y))
    return out.filter(ImageFilter.GaussianBlur(0.8))


_FOILS = {}


def _foil_for(size):
    if size not in _FOILS: _FOILS[size] = _foil(size)
    return _FOILS[size]


def gold(img, mask):
    img.paste(_foil_for(img.size), (0, 0), mask)


def _mask(img):
    return Image.new("L", img.size, 0)


def _tw(d, t, f, tr):
    return sum(d.textlength(c, font=f) for c in t) + tr * (len(t) - 1)


def text(img, t, f, y, col=None, tr=0):
    """Centered; col=None draws in gold foil."""
    w = img.size[0]
    m = _mask(img); md = ImageDraw.Draw(m); x = (w - _tw(md, t, f, tr)) / 2
    for c in t:
        md.text((x, y), c, font=f, fill=255); x += md.textlength(c, font=f) + tr
    if col is None: gold(img, m)
    else: img.paste(Image.new("RGB", img.size, col), (0, 0), m)


def wrap(d, t, f, mw):
    lines, line = [], ""
    for w in t.split():
        x = (line + " " + w).strip()
        if d.textlength(x, font=f) <= mw: line = x
        else: lines.append(line); line = w
    if line: lines.append(line)
    return lines


def block(img, t, f, y, col, mw=820, sp=1.3):
    d = ImageDraw.Draw(img)
    for p in t.split("\n"):
        for ln in wrap(d, p, f, mw):
            text(img, ln, f, y, col); y += int(f.size * sp)
    return y


def damask(size, base, ink, alpha=34, step=150):
    """Tone-on-tone fleur-de-lis lattice."""
    w, h = size
    img = Image.new("RGB", size, base)
    m = Image.new("L", size, 0); md = ImageDraw.Draw(m)
    sym = F(SYM, int(step * 0.42))
    for r in range(-1, h // step + 2):
        for c in range(-1, w // step + 2):
            cx = c * step + (step // 2 if r % 2 else 0); cy = r * step
            md.text((cx, cy), "\u269C", font=sym, fill=alpha * 2, anchor="mm")
            md.polygon([(cx, cy - step // 2 + 8), (cx + step // 2 - 8, cy), (cx, cy + step // 2 - 8),
                        (cx - step // 2 + 8, cy)], outline=alpha)
    img.paste(Image.new("RGB", size, ink), (0, 0), m)
    v = Image.new("L", size, 0)
    ImageDraw.Draw(v).ellipse([-w * 0.25, -h * 0.15, w * 1.25, h * 1.15], fill=255)
    v = v.filter(ImageFilter.GaussianBlur(min(w, h) // 6))
    return Image.composite(img, Image.blend(img, Image.new("RGB", size, (0, 0, 0)), 0.5), v)


def ornate_frame(img, inset=40):
    w, h = img.size
    m = _mask(img); d = ImageDraw.Draw(m)
    a, b = inset, inset + 16
    d.rectangle([a, a, w - a, h - a], outline=255, width=4)
    d.rectangle([b, b, w - b, h - b], outline=255, width=1)
    orn = F(SYM, 64)
    for (cx, cy, rot) in ((a + 6, a + 6, 0), (w - a - 6, a + 6, -90), (w - a - 6, h - a - 6, 180), (a + 6, h - a - 6, 90)):
        t = Image.new("L", (140, 140), 0); td = ImageDraw.Draw(t)
        td.arc([30, 30, 110, 110], 180, 270, fill=255, width=3)        # scroll
        td.arc([44, 44, 96, 96], 180, 300, fill=255, width=2)
        td.ellipse([24, 24, 40, 40], fill=255)                           # corner pearl
        td.text((92, 92), "\u2766", font=F(SYM, 34), fill=255, anchor="mm")
        t = t.rotate(rot)
        m.paste(t, (int(cx - 30), int(cy - 30)) if rot == 0 else
                (int(cx - 110), int(cy - 30)) if rot == -90 else
                (int(cx - 110), int(cy - 110)) if rot == 180 else (int(cx - 30), int(cy - 110)), t)
    # crest at top centre
    d.rectangle([w / 2 - 70, a - 3, w / 2 + 70, a + 3], fill=0)
    d.text((w / 2, a), "\u269C", font=F(SYM, 44), fill=255, anchor="mm")
    gold(img, m)


def flourish(img, y, w=150):
    m = _mask(img); d = ImageDraw.Draw(m); cx = img.size[0] / 2
    d.line([(cx - w - 22, y), (cx - 22, y)], fill=255, width=2)
    d.line([(cx + 22, y), (cx + w + 22, y)], fill=255, width=2)
    d.arc([cx - w - 40, y - 14, cx - w - 12, y + 14], 90, 270, fill=255, width=2)
    d.arc([cx + w + 12, y - 14, cx + w + 40, y + 14], -90, 90, fill=255, width=2)
    d.text((cx, y), "\u269C", font=F(SYM, 30), fill=255, anchor="mm")
    gold(img, m)


def foot(img, col=None):
    text(img, HANDLE, F(CINZEL, 22, 500), img.size[1] - 112, col, 6)


def royal_background(size=(W, H)):
    return damask(size, ROYAL, (60, 80, 140), 40)


def _parchment():
    img = damask((W, H), PARCH, (205, 186, 150), 30)
    glow = Image.new("L", (W, H), 0); ImageDraw.Draw(glow).ellipse([120, 160, W - 120, H - 160], fill=255)
    return Image.composite(Image.new("RGB", (W, H), IVORY), img, glow.filter(ImageFilter.GaussianBlur(120)))


def cover_slide(kicker, title, subtitle):
    img = royal_background(); ornate_frame(img)
    text(img, kicker.upper(), F(CINZEL, 28, 600), 300, SOFT, 8)
    y = block(img, title, F(SCRIPT, 132), 360, None, sp=1.0)
    flourish(img, y + 50)
    block(img, subtitle, F(CORM_I, 48, 500), y + 100, SOFT, mw=760)
    text(img, "\u2014  SWIPE  \u2014", F(CINZEL, 22, 500), 1110, None, 6)
    foot(img); return img


def text_slide(i, n, headline, sub):
    img = _parchment(); ornate_frame(img)
    text(img, f"{ROMAN[i - 1]}  \u00b7  {ROMAN[n - 1]}", F(CINZEL, 24, 600), 150, MUTED_NAVY, 6)
    d = ImageDraw.Draw(img)
    hl = sum(len(wrap(d, p, F(SCRIPT, 110), 840)) for p in headline.split("\n"))
    sl = len(wrap(d, sub, F(CORM, 46, 500), 760))
    total = hl * 115 + 110 + sl * 62
    y = max(290, (H - total) // 2 - 30)
    y = block(img, headline, F(SCRIPT, 110), y, NAVY_INK, mw=840, sp=1.05)
    flourish(img, y + 40, 110)
    block(img, sub, F(CORM, 46, 500), y + 90, MUTED_NAVY, mw=760, sp=1.35)
    foot(img, MUTED_NAVY); return img


def cta_slide(title, line, foot_text):
    img = royal_background(); ornate_frame(img)
    y = block(img, title, F(SCRIPT, 120), 380, None, sp=1.02)
    flourish(img, y + 45)
    y = block(img, line, F(CORM_I, 50, 500), y + 95, IVORY, mw=760)
    if foot_text: block(img, foot_text, F(CORM, 32, 500), y + 40, SOFT, mw=820)
    foot(img); return img


def single_post(kicker, title, items, closer, verse=None, _top=None):
    if _top is None:
        _, b = single_post(kicker, title, items, closer, verse, 150)
        return single_post(kicker, title, items, closer, verse, 150 + max(0, (1170 - b) // 2))
    img = royal_background(); ornate_frame(img)
    text(img, kicker.upper(), F(CINZEL, 26, 600), _top, SOFT, 8)
    y = block(img, title, F(SCRIPT, 104), _top + 48, None, sp=1.0, mw=860)
    if verse:
        y = block(img, verse, F(CORM_I, 38, 500), y + 14, SOFT, mw=800, sp=1.25)
    flourish(img, y + 34, 120); y += 80
    d = ImageDraw.Draw(img)
    for i, h in enumerate(items, 1):
        m = _mask(img); ImageDraw.Draw(m).text((150, y - 2), ROMAN[i - 1], font=F(CINZEL, 40, 600), fill=255); gold(img, m)
        for ln in wrap(d, h, F(CORM, 46, 600), 700):
            d.text((250, y), ln, font=F(CORM, 46, 600), fill=IVORY); y += 54
        y += 26
    y = block(img, closer, F(SCRIPT, 72), y + 8, None, mw=840, sp=1.05)
    foot(img)
    return img, y


def save(slides, folder, slug):
    os.makedirs(folder, exist_ok=True)
    paths = []
    for n, s in enumerate(slides, 1):
        p = os.path.join(folder, f"{slug}-{n:02d}.jpg"); s.save(p, "JPEG", quality=93); paths.append(p)
    return paths
