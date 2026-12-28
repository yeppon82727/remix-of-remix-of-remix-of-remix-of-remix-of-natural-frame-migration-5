"""Upright (no script lettering) title art for the Beauty promo feed: keeps the DISKON 50% row of an existing
title PNG and sets the line above it in spaced Playfair Display capitals and the line below it as plum capitals in a rose-gold pill, on a soft plum haze.
Usage: build_judul_promo_tegak.py OUT.png SRC_TITLE.png FONTS_DIR/ ; env ATAS, BAWAH (texts; BAWAH='' drops the pill), GARIS=0 (no hairlines beside the top line), BARIS=y0,y1 (rows of the kept line in SRC)."""
import os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
OUT, SRC, FONTS = sys.argv[1:4]
ATAS, BAWAH = os.environ.get('ATAS', 'PROMO HARI INI'), os.environ.get('BAWAH', 'REFLEXY & COLOURING')
y0, y1 = map(int, os.environ.get('BARIS', '400,818').split(','))
IV, RG, PL = (255, 246, 236), (232, 180, 160), (44, 12, 28)
W = 2000
src = Image.open(SRC).convert('RGBA').crop((0, y0, W, y1))
a = np.array(src); al = a[:, :, 3].astype(float); a[:, :, 3] = (np.clip((al - 150) / 90, 0, 1) * 255).astype('uint8')  # ink only, drop the old haze
mid = Image.fromarray(a)

def baris(teks, ukuran, berat, warna, jarak):
    f = ImageFont.truetype(FONTS + 'Playfair.ttf', ukuran); f.set_variation_by_axes([berat])
    lebar = sum(f.getlength(c) for c in teks) + jarak * (len(teks) - 1)
    im = Image.new('RGBA', (round(lebar) + 8, round(ukuran * 1.25)), (0, 0, 0, 0)); d = ImageDraw.Draw(im); x = 4
    for c in teks:
        d.text((x, 0), c, font=f, fill=warna); x += f.getlength(c) + jarak
    return im.crop(im.getbbox())

atas = baris(ATAS, 150, 500, IV, 34); teks_b = baris(BAWAH or 'X', 100, 800, PL, 12)
ph = teks_b.height * 2; bawah = Image.new('RGBA', (teks_b.width + round(ph * 1.2), ph), (0, 0, 0, 0))   # rose-gold pill, plum text: reads on a bright wall
ImageDraw.Draw(bawah).rounded_rectangle((0, 0, bawah.width - 1, ph - 1), ph // 2, fill=RG); bawah.paste(teks_b, ((bawah.width - teks_b.width) // 2, (ph - teks_b.height) // 2), teks_b)
G1, G2, M = 95, 80, 120
H = M + atas.height + G1 + mid.height + (G2 + bawah.height if BAWAH else 0) + M
ink = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(ink)
y = M; ax = (W - atas.width) // 2; ink.paste(atas, (ax, y), atas)
cy = y + atas.height // 2                                             # rose-gold hairlines beside the top line
for xa, xb in () if os.environ.get('GARIS', '1') == '0' else ((ax - 250, ax - 60), (ax + atas.width + 60, ax + atas.width + 250)): d.line((xa, cy, xb, cy), fill=RG, width=6)
y += atas.height + G1; ink.alpha_composite(mid, (0, y))
if BAWAH: ink.paste(bawah, ((W - bawah.width) // 2, y + mid.height + G2), bawah)
kabut = ink.getchannel('A').filter(ImageFilter.GaussianBlur(46)).point(lambda v: min(255, int(v * 1.5)))
bay = ink.getchannel('A').filter(ImageFilter.GaussianBlur(5))
out = Image.new('RGBA', (W, H), PL + (0,)); out.putalpha(kabut.point(lambda v: int(v * .62)))
sh = Image.new('RGBA', (W, H), PL + (0,)); sh.putalpha(bay.point(lambda v: int(v * .7))); out.alpha_composite(sh, (5, 7))
out.alpha_composite(ink); out.save(OUT); print(out.size)
