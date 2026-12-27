"""Empty brand frames on a transparent background, to lay over any photo or video: only the header marks and
the contact footer, no photo, no text. Writes five PNGs into argv[1]: ggs-frame-bersama-feed.png (2160x2880,
the two-brand header and footer of COLLAB = src/assets/ggs-beauty-cowok-libur-kolaborasi.png, keyed as in
build_reels_collab.py; the one shown on the page) and, per brand,
ggs-frame-beauty-feed.png / ggs-frame-cowok-feed.png (2160x2880) and ggs-frame-beauty-story.png /
ggs-frame-cowok-story.png (2160x3840, everything inside the centred 3:4 crop, footer continued to the bottom edge).
Beauty: logo, keylined wordmark and scalloped footer exactly as build_hair_beauty.py / build_story_beauty_photo.py
(env BEAUTY_BASE, NAIL_LOGO_FROM). Cowok: the two Barber logos keyed by darkness off COWOK_FRAME
(src/assets/ggs-cowok-libur-latar-foto.png) in black with a white keyline, and that poster's gold footer ribbon."""
import os, sys
OUTDIR = sys.argv[1].rstrip('/') + '/'
HERE = os.path.dirname(os.path.abspath(__file__))
os.environ.setdefault('BEAUTY_BASE', 'src/assets/ggs-beauty-libur-footer-polos.png')
os.environ.setdefault('NAIL_LOGO_FROM', 'src/assets/ggs-beauty-nail-art-jam-buka-tajam-04.png')

# --- Bersama (two brands): header keyed off the collab poster with a white keyline, footer lifted by its own masks
import tempfile
tmp = tempfile.mkdtemp(); os.symlink(os.path.abspath(os.environ.get('COLLAB', 'src/assets/ggs-beauty-cowok-libur-kolaborasi.png')), tmp + '/collab.png')
os.environ['COLLAB_DIR'] = tmp + '/'; ns = {}
exec(open(os.path.join(HERE, 'build_contact_center_collab.py')).read().split('# --- content')[0], ns)
def bersama():
    from PIL import Image, ImageFilter
    import numpy as np
    cb, R0, R1, DISC = ns['base'], 110, 500, (311.5, 317.5, 152)
    hdr = cb.crop((0, R0, 2160, R1)); a = np.asarray(hdr, np.float32)
    alpha = np.maximum(np.clip((a.max(2) - a.min(2) - 45) / 50, 0, 1), np.clip((150 - a.mean(2)) / 70, 0, 1))
    yy, xx = np.mgrid[:a.shape[0], :a.shape[1]]; r2 = (xx - DISC[0]) ** 2 + (yy - (DISC[1] - R0)) ** 2
    alpha[r2 < (DISC[2] + 60) ** 2] = 0; alpha[r2 < DISC[2] ** 2] = 1
    hm = Image.fromarray((alpha * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(.8))
    key = hm.point(lambda v: 255 if v > 40 else 0).filter(ImageFilter.MaxFilter(17)).filter(ImageFilter.GaussianBlur(1.5))
    c = Image.new('RGBA', cb.size, (0, 0, 0, 0))
    white = Image.new('RGBA', hdr.size, (255, 255, 255, 255)); white.putalpha(key)
    ink = hdr.convert('RGBA'); ink.putalpha(hm); white.alpha_composite(ink); c.paste(white, (0, R0))
    foot = cb.convert('RGBA'); foot.putalpha(Image.fromarray(np.maximum(np.asarray(ns['both']), np.asarray(ns['med']))))
    c.alpha_composite(foot)
    return c
bersama().save(OUTDIR + 'ggs-frame-bersama-feed.png', optimize=True)

sys.argv = [sys.argv[0], OUTDIR]
exec(open(os.path.join(HERE, 'build_nail_beauty.py')).read().split('# --- pages')[0])

TOP, SH = 480, 3840
HEADER_DROP = int(os.environ.get('HEADER_DROP', 120))   # same Story header inset as build_story_beauty_photo.py
clear = lambda h: Image.new('RGBA', (W, h), (0, 0, 0, 0))

def put(canvas, layer, pos):
    tmp = clear(canvas.height); tmp.paste(layer, pos); canvas.alpha_composite(tmp)

# --- Beauty
footer = base.convert('RGBA'); footer.putalpha(pm)
def beauty(story):
    c = clear(SH if story else H); hy = TOP + HEADER_DROP if story else 0
    put(c, logo, (LOGO_BOX[0], LOGO_BOX[1] + hy))
    put(c, word_keyline, (WORD_POS[0], WORD_POS[1] + hy))
    put(c, word_big, (WORD_POS[0], WORD_POS[1] + hy))
    put(c, footer, (0, TOP if story else 0))
    if story:
        c.paste(base.crop((0, H - 1, W, H)).resize((W, TOP)).convert('RGBA'), (0, TOP + H))
    return c
beauty(False).save(OUTDIR + 'ggs-frame-beauty-feed.png', optimize=True)
beauty(True).save(OUTDIR + 'ggs-frame-beauty-story.png', optimize=True)

# --- Cowok
frame = Image.open(os.environ.get('COWOK_FRAME', 'src/assets/ggs-cowok-libur-latar-foto.png')).convert('RGB')
HDR = 570
hd = np.asarray(frame.crop((0, 0, W, HDR)).convert('L'), dtype=np.float32)
key = Image.fromarray((np.clip((222 - hd) / 170, 0, 1) * 255).astype(np.uint8))
marks = Image.new('RGBA', (W, HDR), (8, 8, 8, 255)); marks.putalpha(key)
line = key.point(lambda v: 255 if v > 90 else 0).filter(ImageFilter.MaxFilter(17)).filter(ImageFilter.GaussianBlur(1.5))
header = Image.new('RGBA', (W, HDR), (255, 255, 255, 255)); header.putalpha(line); header.alpha_composite(marks)
RIB = [(200, 2590), (1960, 2590), (2040, 2900), (120, 2900)]     # ribbon outline on the poster (as build_before_after_cowok.py)
rm = Image.new('L', (W * 2, H * 2), 0)
ImageDraw.Draw(rm).polygon([(x * 2, y * 2) for x, y in RIB], fill=255)
rm = rm.filter(ImageFilter.GaussianBlur(52)).point(lambda v: 255 if v > 127 else 0).resize((W, H), Image.LANCZOS)
ribbon = frame.convert('RGBA'); ribbon.putalpha(rm)
def cowok(story):
    c = clear(SH if story else H)
    put(c, header, (0, TOP + HEADER_DROP if story else 0))
    put(c, ribbon, (0, TOP if story else 0))
    if story:   # the ribbon keeps its slant below the feed crop; each row is the poster's last row stretched to the wider span
        cols = np.where(np.asarray(rm)[H - 1] > 127)[0]; l0, r0 = int(cols.min()), int(cols.max()) + 1
        row = frame.crop((l0, H - 1, r0, H)); slope = 80 / 310
        for k in range(TOP):
            l, r = max(0, round(l0 - slope * (k + 1))), min(W, round(r0 + slope * (k + 1)))
            c.paste(row.resize((r - l, 1)).convert('RGBA'), (l, TOP + H + k))
    return c
cowok(False).save(OUTDIR + 'ggs-frame-cowok-feed.png', optimize=True)
cowok(True).save(OUTDIR + 'ggs-frame-cowok-story.png', optimize=True)
print(OUTDIR)
