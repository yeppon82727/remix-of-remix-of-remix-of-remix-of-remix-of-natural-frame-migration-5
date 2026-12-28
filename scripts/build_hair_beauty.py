"""Full-frame GGS Beauty hair feed slides, 2160x2880, in the same frame as the nail-art slides:
the photo fills the canvas, the Beauty logo and keylined wordmark sit on it and the scalloped
contact footer closes it; no veil, title or shadow. Photos are 3:4 PNGs already passed through
scripts/beauty_light.py and scripts/perbesar_foto.py. Environment as build_nail_beauty.py
(BEAUTY_BASE, NAIL_LOGO_FROM). Usage: build_hair_beauty.py OUT.png PHOTO.png
Optional env: CENTER_Y (vertical crop centering 0-1), TEKS="small line|big line[|pill[|detail line]]" with TEKS_Y (top) and TEKS_LEBAR (ink width) (caption_layer); JUDUL_ART with JUDUL_W, JUDUL_Y, JUDUL_GARIS=0 (no keyline); LABEL sticker pill; VEIL_Y/VEIL_A top plum veil; SLOGAN band with SLOGAN_Y, SLOGAN_H; PANAH pointer tags."""
import os, sys
OUTPUT, PHOTO = sys.argv[1], sys.argv[2]
sys.argv = [sys.argv[0], os.path.dirname(OUTPUT) + '/nail-frame/']
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'build_nail_beauty.py')).read().split('# --- pages')[0])
from pertajam_foto import tajam

img = ImageOps.fit(Image.open(PHOTO).convert('RGB'), (W, H), method=Image.Resampling.LANCZOS, centering=(.5, float(os.environ.get('CENTER_Y', .5))))
img = tajam(img, 1.2, 50, 2)
# Optional plum veil over the top (VEIL_Y rows, VEIL_A opacities) so light lettering reads on a bright photo.
if os.environ.get('VEIL_Y'):
    import numpy as np
    vy, va = [list(map(float, os.environ[k].split(','))) for k in ('VEIL_Y', 'VEIL_A')]
    vm = Image.fromarray((np.interp(np.arange(H), vy, va) * 255).astype('uint8')[:, None]).resize((W, H))
    img.paste(Image.new('RGB', (W, H), (44, 12, 28)), (0, 0), vm)
# Optional slogan band (SLOGAN text, top SLOGAN_Y, text size SLOGAN_H): translucent plum pill, rose-gold hairline, ivory Playfair italic.
if os.environ.get('SLOGAN'):
    f = ImageFont.truetype(FONTS + 'PlayfairDisplay-Italic.ttf', int(os.environ.get('SLOGAN_H', 84))); f.set_variation_by_axes([600])
    tw = ImageDraw.Draw(img).textlength(os.environ['SLOGAN'], font=f); bh = round(f.size * 2.1); bw = round(tw + bh * 1.3)
    sy = int(os.environ.get('SLOGAN_Y', 2360)); band = Image.new('RGBA', (bw, bh), (0, 0, 0, 0)); d = ImageDraw.Draw(band)
    d.rounded_rectangle((0, 0, bw - 1, bh - 1), bh // 2, fill=(44, 12, 28, 215), outline=(232, 180, 160), width=4)
    d.text((bw // 2, bh // 2), os.environ['SLOGAN'], font=f, fill=(255, 246, 236), anchor='mm')
    img.paste(band, ((W - bw) // 2, sy), band)
if os.environ.get('TEKS'):
    cap = caption_layer(*os.environ['TEKS'].split('|'), lebar=int(os.environ.get('TEKS_LEBAR', 1080)))
    img.paste(cap, ((W - cap.width) // 2, int(os.environ.get('TEKS_Y', 800))), cap)
# Optional title lettering instead of (or with) the caption: JUDUL_ART=transparent PNG, JUDUL_W wide, top at JUDUL_Y.
if os.environ.get('JUDUL_ART'):
    jw = int(os.environ.get('JUDUL_W', 1500))
    if os.environ.get('JUDUL_GARIS') == '0':   # lettering that already carries its own outline: no extra keyline
        jd = Image.open(os.environ['JUDUL_ART']).convert('RGBA'); jd = jd.resize((jw, round(jd.height * jw / jd.width)), Image.LANCZOS)
    else:
        jd = judul_art_layer(os.environ['JUDUL_ART'], jw)
    img.paste(jd, ((W - jd.width) // 2, int(os.environ.get('JUDUL_Y', 1000))), jd)
# Optional tilted sticker pill (LABEL text, centre LABEL_POS=x,y, LABEL_ROT degrees, LABEL_H text size): plum pill, gold edge, white heavy Nunito.
if os.environ.get('LABEL'):
    S = 2; f = ImageFont.truetype(FONTS + 'Nunito.ttf', int(os.environ.get('LABEL_H', 78)) * S); f.set_variation_by_axes([900])
    x0, y0, x1, y1 = f.getbbox(os.environ['LABEL'])
    ph = round((y1 - y0) * 2.3); pw = x1 - x0 + round(ph * 1.2); E = 9 * S
    pil = Image.new('RGBA', (pw + 2 * E, ph + 2 * E), (0, 0, 0, 0)); d = ImageDraw.Draw(pil)
    d.rounded_rectangle((0, 0, pil.width - 1, pil.height - 1), pil.height // 2, fill=(242, 193, 78))
    d.rounded_rectangle((E, E, E + pw - 1, E + ph - 1), ph // 2, fill=(58, 15, 36))
    d.text((pil.width // 2, pil.height // 2), os.environ['LABEL'], font=f, fill=(255, 255, 255), anchor='mm')
    pil = pil.rotate(float(os.environ.get('LABEL_ROT', -7)), Image.BICUBIC, expand=True)
    pil = pil.resize((pil.width // S, pil.height // S), Image.LANCZOS)
    lx, ly = map(int, os.environ.get('LABEL_POS', '1080,1500').split(','))
    img.paste(pil, (lx - pil.width // 2, ly - pil.height // 2), pil)
# Optional pointer tags: PANAH="text,label centre x,y,arrow tip x,y;..." draws an ivory pill with plum heavy Nunito text
# and a curved ivory arrow (plum edge) from the pill to the tip; PANAH_H is the text size.
if os.environ.get('PANAH'):
    import math
    S = 2; lay = Image.new('RGBA', (W * S, H * S), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    f = ImageFont.truetype(FONTS + 'Nunito.ttf', int(os.environ.get('PANAH_H', 66)) * S); f.set_variation_by_axes([900])
    IV, PL = (255, 246, 236, 255), (58, 15, 36, 255)
    for item in os.environ['PANAH'].split(';'):
        t, lx, ly, ax, ay = item.split(','); lx, ly, ax, ay = [int(v) * S for v in (lx, ly, ax, ay)]
        x0, y0, x1, y1 = f.getbbox(t); ph = round((y1 - y0) * 2.2); pw = x1 - x0 + round(ph * 1.1)
        sx, sy = lx, ly + (ph // 2 if ay > ly else -ph // 2)                      # arrow leaves the pill's near edge
        mx, my = (sx + ax) / 2 + (ay - sy) * .28, (sy + ay) / 2 - (ax - sx) * .28  # bowed control point
        pts = [((1 - u) ** 2 * sx + 2 * u * (1 - u) * mx + u * u * ax, (1 - u) ** 2 * sy + 2 * u * (1 - u) * my + u * u * ay) for u in [i / 40 for i in range(41)]]
        ang = math.atan2(pts[-1][1] - pts[-4][1], pts[-1][0] - pts[-4][0]); L = 62 * S
        head = [(ax, ay)] + [(ax - L * math.cos(ang + k), ay - L * math.sin(ang + k)) for k in (.5, -.5)]
        body = pts[:-3]
        for col, wd, gr in ((PL, 30 * S, 10 * S), (IV, 14 * S, 0)):
            d.line(body, fill=col, width=wd, joint='curve')
            for q in (body[0], body[-1]): d.ellipse((q[0] - wd / 2, q[1] - wd / 2, q[0] + wd / 2, q[1] + wd / 2), fill=col)
            if gr: d.line(head + [head[0], head[1]], fill=col, width=2 * gr, joint='curve')
            d.polygon(head, fill=col)
        d.rounded_rectangle((lx - pw // 2 - 8 * S, ly - ph // 2 - 8 * S, lx + pw // 2 + 8 * S, ly + ph // 2 + 8 * S), ph // 2 + 8 * S, fill=PL)
        d.rounded_rectangle((lx - pw // 2, ly - ph // 2, lx + pw // 2, ly + ph // 2), ph // 2, fill=IV)
        d.text((lx, ly), t, font=f, fill=PL, anchor='mm')
    lay = lay.resize((W, H), Image.LANCZOS); img.paste(lay, (0, 0), lay)
img.paste(logo, LOGO_BOX, logo)
img.paste(word_keyline, WORD_POS, word_keyline)
img.paste(word_big, WORD_POS, word_big)
img.paste(base, (0, 0), pm)
img.save(OUTPUT, optimize=True)
