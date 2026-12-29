"""Sampul Reels 'Lokasi GGS Beauty' 2160x3840 yang aman di feed.
Semua isi penting berada di tengah 3:4 (y 480..3360) karena grid profil Instagram memotong sampul ke 3:4.
Pakai: python3 build_sampul_reels_lokasi.py FRAME.png P600.ttf P700.ttf OUT.png
FRAME = frame akhir video (detik ~13,2, 1080x1920)."""
import sys
from PIL import Image, ImageDraw, ImageFont
frame, f6, f7, out = sys.argv[1:5]
S = 2
W, H = 1080 * S, 1920 * S
src = Image.open(frame).convert("RGB").resize((W, H), Image.LANCZOS)
CUT, UP = 570 * S, 120 * S          # buang tulisan video di atas CUT, geser adegan naik UP
im = Image.new("RGB", (W, H))
scene = src.crop((0, CUT, W, H))
im.paste(scene, (0, CUT - UP))
# langit: gradasi dari warna paling atas ke warna tepi di garis potong
top, bot = src.getpixel((10, 0)), src.getpixel((10, CUT))
d = ImageDraw.Draw(im)
y1 = CUT - UP
for y in range(y1):
    t = y / y1
    d.line([(0, y), (W, y)], fill=tuple(round(a + (b - a) * t) for a, b in zip(top, bot)))
# jalan: isi bagian bawah dengan warna aspal
road = src.getpixel((10, 1850 * S))
d.rectangle([0, H - UP, W, H], fill=road)
ROSE, PLUM = (200, 43, 105), (141, 29, 76)
def font(p, s): return ImageFont.truetype(p, s * S)
def center(txt, f, cx, base, fill):
    d.text((cx, base), txt, font=f, fill=fill, anchor="ms")
center("Lokasi", font(f6, 78), W // 2, 322 * S, ROSE)
center("GGS Beauty", font(f7, 142), W // 2, 440 * S, PLUM)
cx = 822 * S
center("Tepat di sebelah", font(f6, 40), cx, 585 * S, ROSE)
center("Pom Bensin Cimanuk", font(f7, 43), cx, 640 * S, PLUM)
# pil alamat
fp = font(f6, 34); txt = "Jl. Cimanuk, Garut"
tw = d.textlength(txt, font=fp); ph = 66 * S; pw = tw + 64 * S; py = 678 * S
d.rounded_rectangle([cx - pw / 2, py, cx + pw / 2, py + ph], radius=ph // 2, fill=ROSE)
d.text((cx, py + ph / 2 + 1 * S), txt, font=fp, fill=(255, 246, 234), anchor="mm")
im.save(out, optimize=True)
