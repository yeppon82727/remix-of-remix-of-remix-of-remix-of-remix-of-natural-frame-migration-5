"""GGS Cowok haircut-result poster from three owner photos, 2160x2880: one tall main photo on the left and two
close-up tiles stacked on the right, split by gold lines; header (paper veil, two logos keyed off FRAME, kicker and
block-lettering title art) and gold footer ribbon as build_before_after_cowok.py. Photos go through beauty_light.py first.
Usage: build_hasil_potongan_cowok.py OUT MAIN TILE1 TILE2 (env FRAME, FONTS, JUDUL_ART, ART_W, ART_Y, NAMA,
KICKER for an optional small line above the title, MAIN_OX, TILE1 and TILE2 as "cx,cy,zoom"). BINGKAI=0 drops the frame: no logos, veil or footer ribbon, the photos fill the
whole poster and the kicker, title and tagline pill sit over the main photo (ART_Y near 150)."""
import os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont, ImageOps

OUT, MAIN, T1, T2 = sys.argv[1:5]
FRAME = os.environ.get('FRAME', 'src/assets/ggs-cowok-libur-latar-foto.png')
FONTS = os.environ.get('FONTS', '/tmp/taper/fonts/')
ART = os.environ.get('JUDUL_ART', 'src/assets/ggs-judul-taper.png')
BINGKAI = os.environ.get('BINGKAI', '1') != '0'
ART_W, ART_Y = int(os.environ.get('ART_W', 900)), int(os.environ.get('ART_Y', 520 if BINGKAI else 170))
HEAD, KICKER, TAG = os.environ.get('NAMA', 'TAPER'), os.environ.get('KICKER', ''), 'Potong rapi di GGS Barber'
MAIN_OX = int(os.environ.get('MAIN_OX', 190))
TILES = [tuple(float(v) for v in os.environ.get(k, d).split(',')) for k, d in (('TILE1', '.54,.44,1.5'), ('TILE2', '.5,.53,1.2'))]
W, H = 2160, 2880
INK, GOLD, GL, PAPER = (22, 23, 22), (160, 121, 40), (228, 189, 97), (240, 240, 236)
Y0, Y1, XS, LINE = 380, 2580, 1300, 12       # photo band, split between main photo and tiles, gold line width
TY, TM = 880, (880 + 2580) // 2              # top of the tiles, line between them
VEIL_Y, VEIL_A = [0, 560, 840, 1010], [.86, .84, .7, 0]
if not BINGKAI: Y0, Y1, TY, TM, VEIL_A = 0, H, 0, H // 2, [0, 0, 0, 0]
CX = W / 2 if BINGKAI else XS / 2             # centre line of kicker, title and tagline
F = lambda n, s: ImageFont.truetype(FONTS + n + '.ttf', s)
polish = lambda im: ImageEnhance.Color(ImageEnhance.Contrast(im).enhance(1.06)).enhance(1.05).filter(ImageFilter.UnsharpMask(2, 50, 2))

frame = Image.open(FRAME).convert('RGB')
img = Image.new('RGB', (W, H), INK)

def stretch_up(strip, w, h):                 # blurred continuation of a photo's top edge, sits under the veil
    return strip.resize((w, h)).filter(ImageFilter.GaussianBlur(40))
def feather(w, h, n=80):
    m = Image.new('L', (1, h), 255)
    for y in range(n): m.putpixel((0, y), round(255 * y / n))
    return m.resize((w, h))

ph = ImageOps.exif_transpose(Image.open(MAIN)).convert('RGB')
k = max(XS / ph.width, (Y1 - Y0) / ph.height)
ph = ph.resize((round(ph.width * k), round(ph.height * k)), Image.LANCZOS)
ox = max(0, min(MAIN_OX, ph.width - XS)); ph = polish(ph.crop((ox, 0, ox + XS, Y1 - Y0)))
img.paste(stretch_up(ph.crop((0, 0, XS, 60)), XS, Y0 + 80), (0, 0)); img.paste(ph, (0, Y0), feather(XS, Y1 - Y0))

def tile(path, w, h, cx, cy, zoom):
    p = ImageOps.exif_transpose(Image.open(path)).convert('RGB')
    cw = min(p.width, p.height * w / h) / zoom; ch = cw * h / w
    x0 = min(max(cx * p.width - cw / 2, 0), p.width - cw); y0 = min(max(cy * p.height - ch / 2, 0), p.height - ch)
    return polish(p.resize((w, h), Image.LANCZOS, box=(x0, y0, x0 + cw, y0 + ch)))
X2, TW = XS + LINE, W - XS - LINE
a = tile(T1, TW, TM - TY - LINE // 2, *TILES[0]); b = tile(T2, TW, Y1 - TM - LINE // 2, *TILES[1])
img.paste(stretch_up(a.crop((0, 0, TW, 60)), TW, TY + 80), (X2, 0)); img.paste(a, (X2, TY), feather(TW, a.height))
img.paste(b, (X2, TM + LINE // 2))
d = ImageDraw.Draw(img)
d.rectangle((XS, 0, XS + LINE - 1, Y1), fill=GL); d.rectangle((XS, TM - LINE // 2, W, TM + LINE // 2 - 1), fill=GL)

ys = np.arange(H, dtype=np.float32)
veil = Image.fromarray((np.interp(ys, VEIL_Y, VEIL_A) * 255).astype(np.uint8)[:, None]).resize((W, H))
img.paste(Image.new('RGB', (W, H), PAPER), (0, 0), veil)
shade = np.clip((ys - (Y1 - 420)) / 420, 0, 1) ** 1.5 * (.8 if BINGKAI else .45)
img.paste(Image.new('RGB', (W, H), INK), (0, 0), Image.fromarray((shade * 255).astype(np.uint8)[:, None]).resize((W, H)))

hd = np.asarray(frame.crop((0, 0, W, 570)).convert('L'), dtype=np.float32)
if BINGKAI: img.paste(Image.new('RGB', (W, 570), (8, 8, 8)), (0, 0), Image.fromarray((np.clip((222 - hd) / 170, 0, 1) * 255).astype(np.uint8)))

d = ImageDraw.Draw(img)
kf = F('Poppins-SemiBold', 50); kw = d.textlength(KICKER, font=kf)
if KICKER and not BINGKAI: d.rounded_rectangle((CX - kw / 2 - 50, ART_Y - 104, CX + kw / 2 + 50, ART_Y - 12), radius=46, fill=INK)
d.text((CX, ART_Y - 50 - (0 if BINGKAI else 6)), KICKER, font=kf, fill=INK if BINGKAI else GL, anchor='mm')
if os.path.exists(ART):
    art = Image.open(ART).convert('RGBA'); art = art.crop(art.getchannel('A').point(lambda v: 255 if v > 40 else 0).getbbox())
    art = art.resize((ART_W, round(art.height * ART_W / art.width)), Image.LANCZOS)
    img.paste(art, (round(CX - ART_W / 2), ART_Y), art)
else:
    d.text((CX, ART_Y + 150), HEAD, font=F('Poppins-ExtraBoldItalic', 230), fill=INK, anchor='mm')

f = F('Poppins-SemiBold', 60); tw = d.textlength(TAG, font=f)
PY = 2400 if BINGKAI else H - 230
d.rounded_rectangle((CX - tw / 2 - 70, PY, CX + tw / 2 + 70, PY + 128), radius=64, fill=INK, outline=GL, width=5)
d.text((CX, PY + 66), TAG, font=f, fill=PAPER, anchor='mm')

S = 2
rm = Image.new('L', (W * S, H * S), 0)
ImageDraw.Draw(rm).polygon([(p[0] * S, p[1] * S) for p in [(200, 2590), (1960, 2590), (2040, 2900), (120, 2900)]], fill=255)
rm = rm.filter(ImageFilter.GaussianBlur(26 * S)).point(lambda v: 255 if v > 127 else 0).resize((W, H), Image.LANCZOS)
if BINGKAI: img.paste(frame, (0, 0), rm)
img.save(OUT, optimize=True)
