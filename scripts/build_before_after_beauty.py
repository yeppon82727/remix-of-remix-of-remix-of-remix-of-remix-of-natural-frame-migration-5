"""GGS Beauty before/after photo for a feed slide, 2160x2880: two owner photos fill the canvas and meet on a slanted
white-and-pink cut (both in colour, since the point is the hair colour; the photos start Y0 px down, their top edge
stretched and blurred above). The lettering is one small, slightly tilted white paper card above the heads, never on
the hair: pink Poppins Bold title (JUDUL), then SUB='before|after!' as a black word, a small arrow and a tilted pink
pill with a white heavy italic word. No outlines, handwriting, stars or sparkles. The result has no logo or footer:
pass it as PHOTO to build_hair_beauty.py.
Usage: build_before_after_beauty.py OUT BEFORE AFTER (env FONTS, JUDUL, SUB, JUDUL_X, JUDUL_Y, JUDUL_H, ROT, Y0, OX_BEFORE, OX_AFTER, DY_BEFORE, DY_AFTER, ZOOM_BEFORE, ZOOM_AFTER)."""
import os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont, ImageOps

OUT, BEFORE, AFTER = sys.argv[1:4]
E = os.environ.get
FONTS = E('FONTS', '/tmp/ba/fonts/')
JUDUL = E('JUDUL', 'Hair Color')
W, H = 2160, 2880
WHITE, PINK, PINK_D, PLUM = (255, 255, 255), (238, 58, 140), (190, 24, 100), (58, 15, 36)
XT, XB = 1210, 950                       # the cut runs from (XT, 0) to (XB, H)
JUDUL_X, JUDUL_Y, JUDUL_H, ROT = int(E('JUDUL_X', 1100)), int(E('JUDUL_Y', 680)), int(E('JUDUL_H', 150)), float(E('ROT', 2))   # card centre, title text size, tilt
SUB = E('SUB', 'before|after!').split('|')
INK = (24, 20, 22)
Y0 = int(E('Y0', 150))                    # photos start this far down (their top edge is stretched and blurred above), which frees room for the lettering above the heads
F = lambda name, size: ImageFont.truetype(FONTS + name + '.ttf', size)

def panel(path, width, ox, dy, zoom):
    ph = ImageOps.exif_transpose(Image.open(path)).convert('RGB')
    k = max(width / ph.width, H / ph.height) * zoom
    ph = ph.resize((round(ph.width * k), round(ph.height * k)), Image.LANCZOS)
    ox = max(0, min(ox, ph.width - width)); dy = max(0, min(dy, ph.height - (H - Y0)))
    ph = ph.crop((ox, dy, ox + width, dy + H - Y0))
    full = Image.new('RGB', (width, H))
    full.paste(ph.crop((0, 0, width, 40)).resize((width, Y0 + 100)).filter(ImageFilter.GaussianBlur(30)), (0, 0))
    m = Image.new('L', (1, H - Y0), 255)
    for y in range(100): m.putpixel((0, y), round(255 * y / 100))
    full.paste(ph, (0, Y0), m.resize((width, H - Y0)))
    return full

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
veil = np.interp(ys, [0, 500, 1000], [.38, .3, 0])
img.paste(Image.new('RGB', (W, H), (60, 10, 36)), (0, 0), Image.fromarray((np.clip(veil, 0, 1) * 255).astype(np.uint8)[:, None]).resize((W, H)))

# cut line: white with pink edges
ov = Image.new('RGBA', (W * S, H * S), (0, 0, 0, 0)); od = ImageDraw.Draw(ov)
od.line((XT * S, 0, XB * S, H * S), fill=PINK + (255,), width=26 * S)
od.line((XT * S, 0, XB * S, H * S), fill=WHITE + (255,), width=12 * S)
ov = ov.resize((W, H), Image.LANCZOS); img.paste(ov, (0, 0), ov)

def put(layer, cx, cy): img.paste(layer, (round(cx - layer.width / 2), round(cy - layer.height / 2)), layer)

# lettering: one small, slightly tilted white paper card above the heads, flat Poppins like the owner's reference:
# pink bold title, then a black word, a little arrow and a tilted pink pill with a white heavy italic word.
K = 2
f1 = F('Poppins-Bold', JUDUL_H * K); f2 = F('Poppins-Bold', round(JUDUL_H * .5) * K); f3 = F('Poppins-BlackItalic', round(JUDUL_H * .62) * K)
tmp = ImageDraw.Draw(Image.new('L', (8, 8)))
w1 = tmp.textlength(JUDUL, font=f1); w2 = tmp.textlength(SUB[0], font=f2); w3 = tmp.textlength(SUB[1], font=f3)
aw, gp, ppx, pph = round(JUDUL_H * .42) * K, round(JUDUL_H * .16) * K, round(JUDUL_H * .2) * K, round(JUDUL_H * .86) * K
row2 = w2 + gp + aw + gp + w3 + 2 * ppx
px, py = round(JUDUL_H * .5) * K, round(JUDUL_H * .32) * K
cw = round(max(w1, row2) + 2 * px); r1 = round(JUDUL_H * 1.12) * K; ch = py + r1 + round(JUDUL_H * .12) * K + pph + py
M = 80 * K
card = Image.new('RGBA', (cw + 2 * M, ch + 2 * M), (0, 0, 0, 0)); d = ImageDraw.Draw(card)
d.rounded_rectangle((M, M, M + cw, M + ch), 40 * K, fill=(255, 255, 255, 245))
d.text((M + cw / 2, M + py + r1 / 2), JUDUL, font=f1, fill=PINK, anchor='mm')
x = M + (cw - row2) / 2; y2 = M + py + r1 + round(JUDUL_H * .12) * K + pph / 2
d.text((x, y2), SUB[0], font=f2, fill=INK, anchor='lm'); x += w2 + gp
d.line((x, y2, x + aw * .7, y2), fill=PINK, width=round(JUDUL_H * .07) * K)
d.polygon([(x + aw, y2), (x + aw * .58, y2 - aw * .26), (x + aw * .58, y2 + aw * .26)], fill=PINK); x += aw + gp
pill = Image.new('RGBA', (round(w3 + 2 * ppx) + 40, pph + 40), (0, 0, 0, 0)); pd = ImageDraw.Draw(pill)
pd.rounded_rectangle((20, 20, pill.width - 20, pill.height - 20), 22 * K, fill=PINK)
pd.text((pill.width / 2, pill.height / 2), SUB[1], font=f3, fill=WHITE, anchor='mm')
pill = pill.rotate(-3, Image.BICUBIC, expand=True)
card.paste(pill, (round(x + (w3 + 2 * ppx) / 2 - pill.width / 2), round(y2 - pill.height / 2)), pill)
sh = Image.new('RGBA', card.size, (70, 8, 40, 0)); sh.putalpha(card.getchannel('A').filter(ImageFilter.GaussianBlur(22 * K)).point(lambda v: v * .45))
out = Image.new('RGBA', card.size, (0, 0, 0, 0)); out.paste(sh, (0, 14 * K), sh); out.paste(card, (0, 0), card)
out = out.rotate(ROT, Image.BICUBIC, expand=True).resize((round(out.width / K), round(out.height / K)), Image.LANCZOS) if not ROT else out.rotate(ROT, Image.BICUBIC, expand=True)
out = out.resize((out.width // K, out.height // K), Image.LANCZOS) if ROT else out
put(out, JUDUL_X, JUDUL_Y)
img.save(OUT)
