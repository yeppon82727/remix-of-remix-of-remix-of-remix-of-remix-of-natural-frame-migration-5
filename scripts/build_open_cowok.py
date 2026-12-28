"""GGS Cowok "We Are Open" feed poster, 2160x2880: one photo fills the poster (moved down by PHOTO_DY, its top edge
continued upward), with the header veil, two logos and gold footer ribbon of build_hasil_potongan_cowok.py, the block
lettering title art under the logos and a one-line dark gold-edged plaque with the opening hours above the footer (top at PLAK_Y).
Usage: build_open_cowok.py OUT PHOTO (env FRAME, FONTS with Poppins-SemiBold.ttf, JUDUL_ART, ART_W, ART_Y, PHOTO_DY,
KICKER small spaced line and JAM big line on the plaque; JAM='' drops the plaque)."""
import os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont, ImageOps

OUT, PHOTO = sys.argv[1:3]
FRAME = os.environ.get('FRAME', 'src/assets/ggs-cowok-libur-latar-foto.png')
FONTS = os.environ.get('FONTS', '/tmp/open/fonts/')
ART = os.environ.get('JUDUL_ART', 'src/assets/ggs-judul-we-are-open-cowok.png')
ART_W, ART_Y = int(os.environ.get('ART_W', 1100)), int(os.environ.get('ART_Y', 490))
PHOTO_DY, PLAK_Y = int(os.environ.get('PHOTO_DY', 200)), int(os.environ.get('PLAK_Y', 2405))
KICKER, JAM = os.environ.get('KICKER', 'J A M   B U K A'), os.environ.get('JAM', '08.00 – 22.00')
W, H, CX = 2160, 2880, 1080
INK, GL, PAPER = (22, 23, 22), (228, 189, 97), (240, 240, 236)
VEIL_Y, VEIL_A = [0, 560, 1000, 1250], [.86, .8, .4, 0]
F = lambda n, s: ImageFont.truetype(FONTS + n + '.ttf', s)

frame = Image.open(FRAME).convert('RGB')
ph = ImageOps.exif_transpose(Image.open(PHOTO)).convert('RGB')
k = max(W / ph.width, (H - PHOTO_DY) / ph.height)
ph = ph.resize((round(ph.width * k), round(ph.height * k)), Image.LANCZOS)
ox = (ph.width - W) // 2; ph = ph.crop((ox, 0, ox + W, H - PHOTO_DY))
ph = ImageEnhance.Contrast(ph).enhance(1.05).filter(ImageFilter.UnsharpMask(2, 50, 2))
img = Image.new('RGB', (W, H), INK)
if PHOTO_DY:                                   # blurred continuation of the photo's top edge, melting into the photo
    img.paste(ph.crop((0, 0, W, 60)).resize((W, PHOTO_DY + 120)).filter(ImageFilter.GaussianBlur(40)), (0, 0))
m = Image.new('L', (1, ph.height), 255)
for y in range(120 if PHOTO_DY else 0): m.putpixel((0, y), round(255 * y / 120))
img.paste(ph, (0, PHOTO_DY), m.resize(ph.size))

ys = np.arange(H, dtype=np.float32)
col = lambda a: Image.fromarray((a * 255).astype(np.uint8)[:, None]).resize((W, H))
img.paste(Image.new('RGB', (W, H), PAPER), (0, 0), col(np.interp(ys, VEIL_Y, VEIL_A)))
img.paste(Image.new('RGB', (W, H), INK), (0, 0), col(np.clip((ys - 2000) / 580, 0, 1) ** 1.4 * .82))

hd = np.asarray(frame.crop((0, 0, W, 570)).convert('L'), dtype=np.float32)      # the two logos, keyed by darkness
img.paste(Image.new('RGB', (W, 570), (8, 8, 8)), (0, 0), Image.fromarray((np.clip((222 - hd) / 170, 0, 1) * 255).astype(np.uint8)))

art = Image.open(ART).convert('RGBA'); art = art.crop(art.getchannel('A').point(lambda v: 255 if v > 40 else 0).getbbox())
art = art.resize((ART_W, round(art.height * ART_W / art.width)), Image.LANCZOS)
img.paste(art, (round(CX - ART_W / 2), ART_Y), art)

d = ImageDraw.Draw(img)
if JAM:                                        # one-line plaque: gold spaced kicker, then the hours
    kf, jf = F('Poppins-SemiBold', 46), F('Poppins-SemiBold', 88)
    kw, jw = d.textlength(KICKER, font=kf), d.textlength(JAM, font=jf)
    x0 = CX - (kw + 50 + jw) / 2
    d.rounded_rectangle((x0 - 80, PLAK_Y, x0 + kw + 50 + jw + 80, PLAK_Y + 150), radius=75, fill=(16, 16, 16), outline=GL, width=5)
    d.text((x0, PLAK_Y + 77), KICKER, font=kf, fill=GL, anchor='lm')
    d.text((x0 + kw + 50, PLAK_Y + 77), JAM, font=jf, fill=PAPER, anchor='lm')

S = 2
rm = Image.new('L', (W * S, H * S), 0)
ImageDraw.Draw(rm).polygon([(p[0] * S, p[1] * S) for p in [(200, 2590), (1960, 2590), (2040, 2900), (120, 2900)]], fill=255)
rm = rm.filter(ImageFilter.GaussianBlur(26 * S)).point(lambda v: 255 if v > 127 else 0).resize((W, H), Image.LANCZOS)
img.paste(frame, (0, 0), rm)
img.save(OUT, optimize=True)
