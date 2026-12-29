"""GGS Beauty before/after photo for a feed slide, 2160x2880: two owner photos fill the canvas and meet on a slanted
white-and-pink cut (both in colour, since the point is the hair colour). The lettering is the lively sticker style the
owner asked for: a big tilted hot-pink Poppins title with a thick white outline, a small white word beside a tilted pink
pill (SUB='before|after!'), sparkles, and hand-drawn marker BEFORE/AFTER words with a swoosh underline above the footer zone. The result has no logo or footer: pass it as PHOTO to build_hair_beauty.py.
Usage: build_before_after_beauty.py OUT BEFORE AFTER (env FONTS, JUDUL='HAIR|COLOR', SUB, OX_BEFORE, OX_AFTER, DY_BEFORE, DY_AFTER, ZOOM_BEFORE, ZOOM_AFTER)."""
import os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont, ImageOps

OUT, BEFORE, AFTER = sys.argv[1:4]
E = os.environ.get
FONTS = E('FONTS', '/tmp/ba/fonts/')
JUDUL = E('JUDUL', 'Hair Color')
SUB = E('SUB', 'before|after!').split('|')
W, H = 2160, 2880
WHITE, PINK, PINK_D, PLUM = (255, 255, 255), (238, 58, 140), (190, 24, 100), (58, 15, 36)
XT, XB = 1210, 950                       # the cut runs from (XT, 0) to (XB, H)
JUDUL_Y, JUDUL_H = int(E('JUDUL_Y', 470)), int(E('JUDUL_H', 330))
LABEL_Y = int(E('LABEL_Y', 2235))
F = lambda name, size: ImageFont.truetype(FONTS + name + '.ttf', size)

def panel(path, width, ox, dy, zoom):
    ph = ImageOps.exif_transpose(Image.open(path)).convert('RGB')
    k = max(width / ph.width, H / ph.height) * zoom
    ph = ph.resize((round(ph.width * k), round(ph.height * k)), Image.LANCZOS)
    ox = max(0, min(ox, ph.width - width)); dy = max(0, min(dy, ph.height - H))
    return ph.crop((ox, dy, ox + width, dy + H))

left = panel(BEFORE, XT, int(E('OX_BEFORE', 300)), int(E('DY_BEFORE', 0)), float(E('ZOOM_BEFORE', 1)))
right = panel(AFTER, W - XB, int(E('OX_AFTER', 160)), int(E('DY_AFTER', 0)), float(E('ZOOM_AFTER', 1)))
right = ImageEnhance.Contrast(right).enhance(1.05)
img = Image.new('RGB', (W, H)); img.paste(left, (0, 0))
S = 2
m = Image.new('L', (W * S, H * S), 0)
ImageDraw.Draw(m).polygon([(XT * S, 0), (W * S, 0), (W * S, H * S), (XB * S, H * S)], fill=255)
m = m.resize((W, H), Image.LANCZOS)
lay = Image.new('RGB', (W, H)); lay.paste(right, (XB, 0)); img.paste(lay, (0, 0), m)

# gentle shade at the very top and bottom only, so the photos stay bright
ys = np.arange(H, dtype=np.float32)
veil = np.interp(ys, [0, 500, 1000], [.38, .3, 0]) + np.interp(ys, [2150, 2600, H], [0, .3, .35])
img.paste(Image.new('RGB', (W, H), (60, 10, 36)), (0, 0), Image.fromarray((np.clip(veil, 0, 1) * 255).astype(np.uint8)[:, None]).resize((W, H)))

# cut line: white with pink edges
ov = Image.new('RGBA', (W * S, H * S), (0, 0, 0, 0)); od = ImageDraw.Draw(ov)
od.line((XT * S, 0, XB * S, H * S), fill=PINK + (255,), width=26 * S)
od.line((XT * S, 0, XB * S, H * S), fill=WHITE + (255,), width=12 * S)
ov = ov.resize((W, H), Image.LANCZOS); img.paste(ov, (0, 0), ov)

def sticker(text, font, fill, edge, stroke, rot=0, pill=None):
    """Text with a thick outline (or white text on a rounded pill), drop shadow, optionally rotated; returns RGBA."""
    x0, y0, x1, y1 = font.getbbox(text, stroke_width=stroke); pad = 60
    px, py = (round(font.size * .32), round(font.size * .16)) if pill else (0, 0)
    L = Image.new('RGBA', (x1 - x0 + 2 * (pad + px), y1 - y0 + 2 * (pad + py)), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    if pill: d.rounded_rectangle((pad, pad, L.width - pad, L.height - pad), round(font.size * .3), fill=pill, outline=WHITE, width=10)
    d.text((pad + px - x0, pad + py - y0), text, font=font, fill=fill, stroke_width=stroke, stroke_fill=edge)
    a = L.getchannel('A'); sh = Image.new('RGBA', L.size, (70, 8, 40, 0)); sh.putalpha(a.filter(ImageFilter.GaussianBlur(14)).point(lambda v: v * .55))
    out = Image.new('RGBA', L.size, (0, 0, 0, 0)); out.paste(sh, (10, 18), sh); out.paste(L, (0, 0), L)
    return out.rotate(rot, Image.BICUBIC, expand=True) if rot else out
def put(layer, cx, cy): img.paste(layer, (round(cx - layer.width / 2), round(cy - layer.height / 2)), layer)
def sparkle(cx, cy, r, col):
    L = Image.new('RGBA', (4 * r, 4 * r), (0, 0, 0, 0)); d = ImageDraw.Draw(L); c = 2 * r; k = r * .22
    pts = lambda rr, kk: [(c, c - rr), (c + kk, c - kk), (c + rr, c), (c + kk, c + kk), (c, c + rr), (c - kk, c + kk), (c - rr, c), (c - kk, c - kk)]
    d.polygon(pts(r + 12, k + 10), fill=WHITE if col != WHITE else PINK); d.polygon(pts(r, k), fill=col)
    put(L, cx, cy)

# title: big tilted pink word with a white sticker outline
size = JUDUL_H
while F('Poppins-ExtraBold', size).getlength(JUDUL) > 1680: size -= 6
t = sticker(JUDUL, F('Poppins-ExtraBold', size), PINK, WHITE, 26, rot=4)
put(t, W / 2 - 30, JUDUL_Y + t.height / 2)
ty = JUDUL_Y + t.height
# second row: small white word and a tilted pink pill
a = sticker(SUB[0], F('Poppins-Black', 130), WHITE, PINK_D, 12, rot=4)
b = sticker(SUB[1], F('Poppins-BlackItalic', 150), WHITE, None, 0, rot=4, pill=PINK)
put(a, 1080, ty - 20); put(b, 1080 + a.width / 2 + b.width / 2 - 70, ty - 62)
sparkle(250, JUDUL_Y + 70, 62, WHITE); sparkle(1930, JUDUL_Y + t.height - 40, 48, PINK); sparkle(370, ty + 20, 34, PINK)

# hand-drawn BEFORE / AFTER with a swoosh underline
def tulis(text, cx, col, edge):
    L = sticker(text, F('CaveatBrush-Regular', 250), col, edge, 14, rot=3); put(L, cx, LABEL_Y + 110)
    sw = Image.new('RGBA', (W * S, 400 * S), (0, 0, 0, 0)); sd = ImageDraw.Draw(sw); hw = L.width * .4; R = 1500
    import math; ang = math.degrees(math.asin(hw / R))
    for wd, c in ((36, edge), (16, col)):
        sd.arc(((cx - R) * S, (300 - 2 * R) * S, (cx + R) * S, 300 * S), 90 - ang, 90 + ang, fill=c, width=wd * S)
    sw = sw.resize((W, 400), Image.LANCZOS); img.paste(sw, (0, LABEL_Y), sw)
tulis('BEFORE', 500, WHITE, PINK_D)
tulis('AFTER', 1640, WHITE, PINK_D)
# arrow badge on the cut
d = ImageDraw.Draw(img); cy = LABEL_Y + 110; cx = round(XT + (XB - XT) * cy / H)
d.ellipse((cx - 100, cy - 100, cx + 100, cy + 100), fill=PINK, outline=WHITE, width=12)
d.line((cx - 44, cy, cx + 30, cy), fill=WHITE, width=16)
d.polygon([(cx + 56, cy), (cx + 12, cy - 40), (cx + 12, cy + 40)], fill=WHITE)
img.save(OUT)
