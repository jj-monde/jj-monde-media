"""@philojanet personal style (draft, Dec 2026) -- separate from JJ Monde's tartan look.

Warm cream and blush, deep plum type, thin gold rule, Crimson Text headings, DM Sans body,
"@philojanet" at the foot. All images are 1080x1350 RGB JPEGs.

  cover_slide(kicker, title, subtitle)        carousel cover, blush wash
  text_slide(i, n, headline, sub)             one point per slide, alternating cream / blush
  cta_slide(title, line, foot)                closing slide, deep plum
  single_post(kicker, title, items, closer, verse=None)
                                              one-image post; returns (img, bottom) -- bottom must stay < 1190
  save(slides, folder, slug)                  writes <slug>-01.jpg ...
"""
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import os

W, H = 1080, 1350
CREAM = (250, 245, 239); BLUSH = (241, 223, 216); PLUM = (74, 38, 58); PLUM_D = (54, 26, 42)
MUTED = (112, 86, 98); GOLD = (184, 150, 98); ROSE = (176, 120, 122); CREAM_T = (243, 232, 226)

_D = "/usr/share/fonts/truetype/google-fonts/ofl/crimsontext/"
SERIF = _D + "CrimsonText-Regular.ttf"
SERIF_I = _D + "CrimsonText-Italic.ttf"
SANS = "/usr/share/fonts/truetype/google-fonts/ofl/dmsans/DMSans[opsz,wght].ttf"
ROMAN = ["I", "II", "III", "IV", "V", "VI", "VII", "VIII", "IX", "X"]
HANDLE = "@ p h i l o j a n e t"


def F(path, size):
    return ImageFont.truetype(path, size)


def _wash(base, glow, cx=0.5, cy=0.3):
    img = Image.new("RGB", (W, H), base)
    g = Image.new("L", (W, H), 0)
    ImageDraw.Draw(g).ellipse([W * cx - 520, H * cy - 420, W * cx + 520, H * cy + 420], fill=255)
    g = g.filter(ImageFilter.GaussianBlur(220))
    return Image.composite(Image.new("RGB", (W, H), glow), img, g)


def _tw(d, t, f, tr):
    return sum(d.textlength(c, font=f) for c in t) + tr * (len(t) - 1)


def text(img, t, f, y, col, tr=0):
    d = ImageDraw.Draw(img); x = (W - _tw(d, t, f, tr)) / 2
    for c in t:
        d.text((x, y), c, font=f, fill=col); x += d.textlength(c, font=f) + tr


def wrap(d, t, f, mw):
    lines, line = [], ""
    for w in t.split():
        x = (line + " " + w).strip()
        if d.textlength(x, font=f) <= mw: line = x
        else: lines.append(line); line = w
    if line: lines.append(line)
    return lines


def block(img, t, f, y, col, mw=820, sp=1.35):
    d = ImageDraw.Draw(img)
    for p in t.split("\n"):
        for ln in wrap(d, p, f, mw):
            text(img, ln, f, y, col); y += int(f.size * sp)
    return y


def frame(img, col=GOLD):
    ImageDraw.Draw(img).rectangle([44, 44, W - 44, H - 44], outline=col, width=2)


def rule(img, y, col=GOLD, w=70):
    d = ImageDraw.Draw(img)
    d.line([(W / 2 - w, y), (W / 2 + w, y)], fill=col, width=2)
    d.ellipse([W / 2 - 5, y - 5, W / 2 + 5, y + 5], fill=col)


def foot(img, col=ROSE):
    text(img, HANDLE, F(SANS, 22), H - 108, col, 3)


def cover_slide(kicker, title, subtitle):
    img = _wash(CREAM, BLUSH); frame(img)
    text(img, kicker.upper(), F(SANS, 24), 330, ROSE, 7)
    y = block(img, title, F(SERIF, 112), 390, PLUM, sp=1.05)
    rule(img, y + 36)
    block(img, subtitle, F(SERIF_I, 46), y + 80, MUTED, mw=760)
    text(img, "SWIPE  \u2192", F(SANS, 22), 1120, ROSE, 6)
    foot(img); return img


def text_slide(i, n, headline, sub):
    img = _wash(CREAM if i % 2 else BLUSH, (255, 250, 246) if i % 2 else CREAM, 0.5, 0.45); frame(img)
    text(img, f"{i} / {n}", F(SANS, 22), 150, ROSE, 5)
    d = ImageDraw.Draw(img)
    hl = sum(len(wrap(d, p, F(SERIF, 92), 820)) for p in headline.split("\n"))
    sl = len(wrap(d, sub, F(SANS, 38), 760))
    total = hl * 97 + 90 + sl * 57
    y = max(300, (H - total) // 2 - 40)
    y = block(img, headline, F(SERIF, 92), y, PLUM, sp=1.05)
    rule(img, y + 30)
    block(img, sub, F(SANS, 38), y + 80, MUTED, mw=760, sp=1.5)
    foot(img); return img


def cta_slide(title, line, foot_text):
    img = _wash(PLUM_D, PLUM, 0.5, 0.4); frame(img, (150, 118, 80))
    y = block(img, title, F(SERIF, 100), 430, CREAM, sp=1.06)
    rule(img, y + 36)
    y = block(img, line, F(SERIF_I, 46), y + 80, CREAM_T, mw=760)
    if foot_text: block(img, foot_text, F(SANS, 26), y + 40, (214, 186, 150), mw=800)
    foot(img, (214, 186, 150)); return img


def single_post(kicker, title, items, closer, verse=None, _top=None):
    if _top is None:  # first pass measures, second pass centres the content vertically
        _, b = single_post(kicker, title, items, closer, verse, 130)
        return single_post(kicker, title, items, closer, verse, 130 + max(0, (1180 - b) // 2))
    img = _wash(CREAM, BLUSH, 0.5, 0.2); frame(img)
    text(img, kicker.upper(), F(SANS, 24), _top, ROSE, 7)
    y = block(img, title, F(SERIF, 84), _top + 45, PLUM, sp=1.05)
    if verse:
        y = block(img, verse, F(SERIF_I, 36), y + 18, MUTED, mw=800, sp=1.3)
    rule(img, y + 26); y += 70
    d = ImageDraw.Draw(img)
    for i, h in enumerate(items, 1):
        d.text((150, y), ROMAN[i - 1], font=F(SERIF, 48), fill=GOLD)
        lines = wrap(d, h, F(SERIF, 44), 690)
        for ln in lines:
            d.text((250, y + 2), ln, font=F(SERIF, 44), fill=PLUM); y += 52
        y += 30
    y = block(img, closer, F(SERIF_I, 46), y + 10, ROSE, mw=800, sp=1.25)
    foot(img)
    return img, y


def save(slides, folder, slug):
    os.makedirs(folder, exist_ok=True)
    paths = []
    for n, s in enumerate(slides, 1):
        p = os.path.join(folder, f"{slug}-{n:02d}.jpg"); s.save(p, "JPEG", quality=93); paths.append(p)
    return paths
