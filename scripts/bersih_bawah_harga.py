"""Cleans the bottom of a finished Desember Ceria price slide in place of re-dressing it: everything outside the price card from the
card's lower part down is rebuilt as plain bokeh (same recipe as build_harga_nataru.py: ART side strips, blur, TERANG wash), the card's
soft shadow, and the two-brand footer lifted from the collab poster (BINGKAI) through the masks of build_contact_center_collab.py.
Card, header, title and tabs are untouched. Why: the owner saw whitish scraps of an older card and a ragged edge around the Book Now
disc under the card. Usage: ART=<promo poster> BINGKAI=<collab poster> [TERANG=.55] bersih_bawah_harga.py <in.png> <out.png>"""
import os, sys, tempfile
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__))
W, H, CX = 2160, 2880, 1080
MED_R = int(os.environ.get('MED_R', 178))                        # Book Now disc with its cream ring; the poster's dark rim outside it is left behind
src, out = sys.argv[1], sys.argv[2]
a = np.asarray(Image.open(src).convert('RGB')).astype(np.float32)
# card bottom: last near-white row of the centre column above the footer (the scraps never reach the centre)
white = [y for y in range(900, 2470) if (a[y, CX] >= 248).all()]; cy1 = white[-1] + 10
top_w = [y for y in range(880, 2470) if (a[y, 300] >= 245).all()]; cy0 = top_w[0] - 10
card = Image.new('L', (W, H), 0); ImageDraw.Draw(card).rounded_rectangle((100, cy0, 2060, cy1), radius=70, fill=255)
art = Image.open(os.environ['ART']).convert('RGB')
side = art.crop((0, 1150, 130, 2050)); bg = Image.new('RGB', (W, H)); bg.paste(side.resize((W // 2, H)), (0, 0)); bg.paste(side.transpose(Image.FLIP_LEFT_RIGHT).resize((W // 2, H)), (W // 2, 0))
bg = Image.blend(bg.filter(ImageFilter.GaussianBlur(60)), Image.new('RGB', (W, H), (252, 238, 236)), float(os.environ.get('TERANG', .55)))
tmp = tempfile.mkdtemp(); os.symlink(os.path.abspath(os.environ['BINGKAI']), tmp + '/collab.png'); ns = {}
os.environ['COLLAB_DIR'] = tmp + '/'; exec(open(os.path.join(HERE, 'build_contact_center_collab.py')).read().split('# --- content')[0], ns)
med = Image.new('L', (W * 2, H * 2), 0); ImageDraw.Draw(med).ellipse(((CX - MED_R) * 2, (2676 - MED_R) * 2, (CX + MED_R) * 2, (2676 + MED_R) * 2), fill=255)
foot = np.maximum(np.asarray(ns['both'], np.float32), np.asarray(med.resize((W, H), Image.LANCZOS), np.float32)) / 255
fr = np.asarray(Image.open(os.environ['BINGKAI']).convert('RGB'), np.float32)
cardf = np.asarray(card, np.float32) / 255
new = Image.fromarray(np.asarray(bg, np.float32).astype(np.uint8))
sh = Image.new('L', (W, H), 0); sh.paste(card.filter(ImageFilter.GaussianBlur(30)).point(lambda v: v * .35), (0, 18))
sh = Image.fromarray((np.asarray(sh, np.float32) * (1 - cardf) * (1 - foot)).astype(np.uint8))
new.paste(Image.new('RGB', (W, H), (90, 20, 35)), (0, 0), sh)
n = np.asarray(new, np.float32); n = n * (1 - foot[:, :, None]) + fr * foot[:, :, None]
n = a * cardf[:, :, None] + n * (1 - cardf[:, :, None])
Y = cy1 - 110                                                    # rows above this stay exactly as they were
res = a.copy(); t = np.clip((np.arange(H) - Y) / 30, 0, 1)[:, None, None]; res = a * (1 - t) + n * t
if os.environ.get('CEK'):                                        # how well the rebuilt bokeh matches the slide's own, away from card and shadow
    print('bg diff', np.abs(np.asarray(bg, np.float32)[1200:Y, 8:40] - a[1200:Y, 8:40]).mean().round(2), 'card', cy0, cy1)
Image.fromarray(res.round().astype(np.uint8)).save(out, optimize=True)
