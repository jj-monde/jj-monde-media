"""@philojanet quote Reels: a moody photo with a bold white quote over it.

  quote_frame(quote, photo=None, size=(1080, 1920))  -> PIL image
      photo: path to one of Janet's photos (cover-cropped and darkened).
      No photo: a dark plum background with soft candle-light bokeh.
  make_reel(img, out_mp4, seconds=8)                  -> slow push-in MP4 (H.264, silent AAC track)
  quote_post(quote, photo=None)                       -> 1080x1350 feed version

Text stays inside the Reel safe area (no closer than ~380 px to the bottom, where Instagram's UI sits).
"""
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageOps
import random, subprocess, os, tempfile

ROBOTO = "/usr/share/fonts/truetype/google-fonts/ofl/roboto/Roboto[wdth,wght].ttf"


def _font(size):
    f = ImageFont.truetype(ROBOTO, size)
    f.set_variation_by_axes([700, 75])  # Roboto Condensed Bold
    return f


def _wrap(d, t, f, mw):
    lines, line = [], ""
    for w in t.split():
        x = (line + " " + w).strip()
        if d.textlength(x, font=f) <= mw: line = x
        else: lines.append(line); line = w
    if line: lines.append(line)
    return lines


def _fallback_bg(size, seed=7):
    W, H = size
    random.seed(seed)
    img = Image.new("RGB", size, (20, 10, 16))
    g = Image.new("L", size, 0)
    ImageDraw.Draw(g).ellipse([-W * 0.3, H * 0.05, W * 1.3, H * 0.75], fill=255)
    g = g.filter(ImageFilter.GaussianBlur(260))
    img = Image.composite(Image.new("RGB", size, (70, 34, 50)), img, g)
    bokeh = Image.new("RGB", size, (0, 0, 0)); bd = ImageDraw.Draw(bokeh)
    for _ in range(26):
        r = random.randint(30, 110); x = random.randint(0, W); y = random.randint(0, int(H * 0.6))
        c = random.choice([(255, 190, 120), (240, 170, 140), (255, 215, 160)])
        k = random.uniform(0.15, 0.45)
        bd.ellipse([x - r, y - r, x + r, y + r], fill=tuple(int(v * k) for v in c))
    bokeh = bokeh.filter(ImageFilter.GaussianBlur(18))
    from PIL import ImageChops
    img = ImageChops.add(img, bokeh)
    noise = Image.effect_noise(size, 14).convert("RGB")
    return Image.blend(img, ImageChops.multiply(img, noise.point(lambda v: 200 + v // 4)), 0.25)


def _photo_bg(path, size):
    W, H = size
    img = ImageOps.exif_transpose(Image.open(path)).convert("RGB")
    img = ImageOps.fit(img, size, Image.LANCZOS, centering=(0.5, 0.4))
    shade = Image.new("L", size, 0); sd = ImageDraw.Draw(shade)
    for y in range(H):  # darker toward the bottom, where the quote sits
        t = max(0, (y - H * 0.35) / (H * 0.65))
        sd.line([(0, y), (W, y)], fill=int(40 + 150 * t))
    return Image.composite(Image.new("RGB", size, (0, 0, 0)), img, shade)


def royal_quote(quote, photo=None, size=(1080, 1920), center_y=0.52, max_size=78, signature="Janet"):
    """Royal French quote card: damask (or a darkened photo), ornate gold frame, ivory Cormorant quote,
    gold script signature."""
    import royal_style as R
    W, H = size
    img = _photo_bg(photo, size) if photo else R.royal_background(size)
    R.ornate_frame(img, 44)
    d = ImageDraw.Draw(img); fs = max_size
    while True:
        f = R.F(R.CORM, fs, 600); mw = int(W * 0.78)
        paras = [_wrap(d, p, f, mw) for p in quote.split("\n")]
        while any(len(p) > 1 and len(p[-1].split()) == 1 for p in paras) and mw > W * 0.55:
            mw -= 30; paras = [_wrap(d, p, f, mw) for p in quote.split("\n")]  # no one-word last lines
        lh = int(fs * 1.18); n = sum(len(p) for p in paras)
        total = n * lh + (len(paras) - 1) * int(fs * 0.35) + 230
        y0 = int(H * center_y - total / 2)
        if (y0 + total <= H - 380 and y0 >= 200) or fs <= 44: break
        fs -= 2
    R.text(img, "\u269C", R.F(R.SYM, 70), y0 - 10, None); y = y0 + 110
    for p in paras:
        for ln in p:
            R.text(img, ln, f, y, R.IVORY); y += lh
        y += int(fs * 0.35)
    R.flourish(img, y + 30, 110)
    if signature: R.text(img, signature, R.F(R.SCRIPT, 84), y + 70, None)
    return img


def wave_quote(quote, photo=None, size=(1080, 1920), signature="Janet"):
    """Modern royal quote card: navy gradient with gold-edged waves (or a darkened photo with the waves
    over its bottom), Times-style serif quote in ivory, italic signature in gold."""
    import wave_style as S
    W, H = size
    if photo:
        img = _photo_bg(photo, size); S.waves(img, 0.84 if H > 1500 else 0.82, True); S.frame(img)
    else:
        img = S.wave_background(size)
    d = ImageDraw.Draw(img); fs = 84 if H > 1500 else 70
    limit = int(H * (0.78 if H > 1500 else 0.76))
    while True:
        f = S.F(S.SERIF, fs); paras = [S.wrap(d, p, f, int(W * 0.78)) for p in quote.split("\n")]
        lh = int(fs * 1.2); n = sum(len(p) for p in paras)
        total = n * lh + (len(paras) - 1) * int(fs * 0.35) + 150
        y0 = int(H * (0.42 if H > 1500 else 0.44) - total / 2)
        if (y0 + total <= limit and y0 >= 160) or fs <= 44: break
        fs -= 2
    y = y0
    for p in paras:
        for ln in p:
            S.text(img, ln, f, y, S.IVORY); y += lh
        y += int(fs * 0.35)
    S.rule(img, y + 24)
    if signature: S.text(img, "\u2014 " + signature, S.F(S.SERIF_I, 50), y + 64, None)
    return img


def quote_frame(quote, photo=None, size=(1080, 1920), center_y=0.6, max_size=72, style="wave"):
    if style == "wave":
        return wave_quote(quote, photo, size)
    if style == "royal":
        return royal_quote(quote, photo, size, 0.5 if size[1] < 1500 else 0.52, 70 if size[1] < 1500 else 90)
    W, H = size
    img = _photo_bg(photo, size) if photo else _fallback_bg(size)
    d = ImageDraw.Draw(img)
    mw = int(W * 0.84); fs = max_size
    while True:
        f = _font(fs); paras = [_wrap(d, p, f, mw) for p in quote.split("\n")]
        n = sum(len(p) for p in paras); lh = int(fs * 1.12)
        total = n * lh + (len(paras) - 1) * int(fs * 0.3)
        y0 = int(H * center_y - total / 2)
        if y0 + total <= H - 380 and y0 >= 140 or fs <= 40: break
        fs -= 2
    shadow = Image.new("L", size, 0); s = ImageDraw.Draw(shadow); y = y0
    lines = []
    for p in paras:
        for ln in p:
            x = (W - d.textlength(ln, font=f)) / 2
            lines.append((x, y, ln)); s.text((x, y + 3), ln, font=f, fill=200); y += lh
        y += int(fs * 0.3)
    shadow = shadow.filter(ImageFilter.GaussianBlur(6))
    img = Image.composite(Image.new("RGB", size, (0, 0, 0)), img, shadow)
    d = ImageDraw.Draw(img)
    for x, y, ln in lines:
        d.text((x, y), ln, font=f, fill=(255, 255, 255))
    return img


def quote_post(quote, photo=None, style="wave"):
    return quote_frame(quote, photo, (1080, 1350), 0.55, 66, style)


def make_reel(img, out_mp4, seconds=8):
    fps = 30; frames = seconds * fps
    with tempfile.TemporaryDirectory() as td:
        src = os.path.join(td, "f.png"); img.resize((2160, 3840), Image.LANCZOS).save(src)
        vf = (f"zoompan=z='1+0.06*on/{frames}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)'"
              f":d={frames}:s=1080x1920:fps={fps},format=yuv420p")
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-loop", "1", "-i", src,
                        "-f", "lavfi", "-i", "anullsrc=r=44100:cl=stereo",
                        "-vf", vf, "-t", str(seconds), "-c:v", "libx264", "-preset", "veryfast",
                        "-crf", "20", "-c:a", "aac", "-b:a", "128k", "-shortest",
                        "-movflags", "+faststart", out_mp4], check=True)
    return out_mp4
