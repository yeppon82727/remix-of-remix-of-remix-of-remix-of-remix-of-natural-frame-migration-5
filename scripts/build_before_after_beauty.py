"""GGS Beauty before/after photo for a feed slide, 2160x2880: two owner photos fill the canvas and meet on a slanted
rose-gold cut (both in colour, since the point is the hair colour), a plum veil at the top carries the 3D title
(ivory first word, rose-gold second word, plum extrusion, upright Playfair) and a spaced small-caps line, and
BEFORE/AFTER pills sit above the footer zone. The result has no logo or footer: pass it as PHOTO to build_hair_beauty.py.
Usage: build_before_after_beauty.py OUT BEFORE AFTER (env FONTS, JUDUL='HAIR|COLOR', SUB, OX_BEFORE, OX_AFTER, DY_BEFORE, DY_AFTER, ZOOM_BEFORE, ZOOM_AFTER)."""
import os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont, ImageOps

OUT, BEFORE, AFTER = sys.argv[1:4]
E = os.environ.get
FONTS = E('FONTS', '/tmp/ba/fonts/')
JUDUL = E('JUDUL', 'HAIR|COLOR').split('|')
SUB = E('SUB', 'BEFORE  &  AFTER')
W, H = 2160, 2880
IVORY, ROSE, ROSE_D, PLUM = (255, 246, 236), (232, 180, 160), (176, 112, 98), (58, 15, 36)
XT, XB = 1210, 950                       # the cut runs from (XT, 0) to (XB, H)
JUDUL_Y, JUDUL_H = int(E('JUDUL_Y', 500)), int(E('JUDUL_H', 250))
LABEL_Y = int(E('LABEL_Y', 2360))
def F(name, size, wght):
    f = ImageFont.truetype(FONTS + name + '.ttf', size); f.set_variation_by_axes([wght]); return f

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

# plum veil at the top (behind logo and title) and a soft one at the bottom (behind the labels)
ys = np.arange(H, dtype=np.float32)
veil = np.interp(ys, [0, 520, 860, 1120], [.82, .78, .5, 0]) + np.interp(ys, [2150, 2600, H], [0, .45, .5])
img.paste(Image.new('RGB', (W, H), (44, 12, 28)), (0, 0), Image.fromarray((np.clip(veil, 0, 1) * 255).astype(np.uint8)[:, None]).resize((W, H)))

# rose-gold cut line with an ivory core
ov = Image.new('RGBA', (W * S, H * S), (0, 0, 0, 0)); od = ImageDraw.Draw(ov)
od.line((XT * S, 0, XB * S, H * S), fill=ROSE + (255,), width=18 * S)
od.line((XT * S, 0, XB * S, H * S), fill=IVORY + (255,), width=6 * S)
ov = ov.resize((W, H), Image.LANCZOS); img.paste(ov, (0, 0), ov)

# 3D title: both words on one line, extruded down-right in plum, soft shadow under it
f = F('PlayfairDisplay', JUDUL_H, 900); d = ImageDraw.Draw(img)
gap = round(JUDUL_H * .3); ws = [d.textlength(t, font=f) for t in JUDUL]; tw = sum(ws) + gap * (len(JUDUL) - 1)
if tw > 1840:
    f = F('PlayfairDisplay', round(JUDUL_H * 1840 / tw), 900); gap = round(f.size * .3)
    ws = [d.textlength(t, font=f) for t in JUDUL]; tw = sum(ws) + gap * (len(JUDUL) - 1)
T = Image.new('RGBA', (W, H), (0, 0, 0, 0)); td = ImageDraw.Draw(T); DEPTH = 16
def words(dx, dy, cols, draw):
    x = (W - tw) / 2
    for t, w_, c in zip(JUDUL, ws, cols):
        draw.text((x + dx, JUDUL_Y + dy), t, font=f, fill=c); x += w_ + gap
sh = Image.new('RGBA', (W, H), (0, 0, 0, 0)); words(DEPTH + 10, DEPTH + 22, [(20, 4, 12, 200)] * 9, ImageDraw.Draw(sh))
img.paste(sh.filter(ImageFilter.GaussianBlur(18)), (0, 0), sh.filter(ImageFilter.GaussianBlur(18)))
for i in range(DEPTH, 0, -1): words(i, i, [ROSE_D + (255,), PLUM + (255,)] * 5, td)
words(0, 0, [IVORY + (255,), ROSE + (255,)] * 5, td)
img.paste(T, (0, 0), T); d = ImageDraw.Draw(img)

# spaced small-caps line under the title with hairlines either side
bot = JUDUL_Y + f.getbbox('H')[3] + DEPTH
if SUB:
    sf = F('Nunito', 54, 800); sw = d.textlength(SUB, font=sf); sy = bot + 78
    d.text((W / 2, sy), SUB, font=sf, fill=IVORY, anchor='mm')
    for sgn in (-1, 1):
        x0 = W / 2 + sgn * (sw / 2 + 40); d.line((x0, sy, x0 + sgn * 220, sy), fill=ROSE, width=5)

# BEFORE / AFTER pills
def pill(text, cx, bg, fg, edge):
    pf = F('Nunito', 84, 900); w_ = d.textlength(text, font=pf); hw, hh = w_ / 2 + 84, 78
    d.rounded_rectangle((cx - hw, LABEL_Y, cx + hw, LABEL_Y + 2 * hh), hh, fill=bg, outline=edge, width=6)
    d.text((cx, LABEL_Y + hh + 2), text, font=pf, fill=fg, anchor='mm')
pill('BEFORE', 500, PLUM, IVORY, ROSE)
pill('AFTER', 1640, ROSE, PLUM, IVORY)
# arrow badge on the cut
cy = LABEL_Y + 78; cx = round(XT + (XB - XT) * cy / H)
d.ellipse((cx - 92, cy - 92, cx + 92, cy + 92), fill=IVORY, outline=ROSE, width=8)
d.line((cx - 42, cy, cx + 30, cy), fill=PLUM, width=14)
d.polygon([(cx + 52, cy), (cx + 12, cy - 36), (cx + 12, cy + 36)], fill=PLUM)
img.save(OUT)
