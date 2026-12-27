"""Re-dresses the finished Beauty and Barber price slides in the Nataru look, prices untouched (they change later in harga_promo.py).
Each finished slide (HARGA_NATARU_IN: <name>.png) keeps its logos and wordmark, price card and the footer ribbons (no paper band, fade or shadow band: the bokeh runs edge to edge, top to bottom); the space around the card becomes the soft
bokeh of the finished Nataru poster (COLLAB_DIR/nataru.png), and the title block becomes the AI-drawn NATARU lettering, a red date pill and
red/gold category tabs. Env for another promo look (Desember Ceria): ART (finished poster whose side bokeh becomes the background,
default COLLAB_DIR/nataru.png), JUDUL (transparent one-line title PNG used instead of the lettering cut from ART), PROMO (pill words after
the brand) and BINGKAI (a paper-frame poster, the collab poster: its header rows replace the input's, so an already
re-dressed slide can be the input; its footer ribbons and Book Now disc are lifted from it through the masks of build_contact_center_collab.py, never keyed from the input) and TERANG (how far the bokeh is washed to cream, default .35), NAIK (px the title block moves up, for two rows of tabs). More tabs than fit one row are drawn in two rows. Usage: build_harga_nataru.py <in.png> <out.png> <beauty|cowok> <tab index> <tab,tab,...>"""
import os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pertajam_foto import tajam
DIR = os.environ.get('COLLAB_DIR', '/tmp/nataru/'); FONTS = DIR + 'fonts/'
W, H, CX = 2160, 2880, 1080
RED, RED_D, GL, INK = (206, 32, 48), (120, 14, 34), (232, 176, 70), (22, 23, 22)
HDR = 495                                                        # rows of the header (logos and wordmark end above it)
LOGO = (310, 317, 156)                                           # Beauty logo disc in the lifted header: centre x, y and radius
RING = 12                                                        # width of the cream ring around the Book Now disc
src, out, brand, cur, tabs = sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4]), sys.argv[5].split(',')
PILL = ('HARGA BEAUTY' if brand == 'beauty' else 'HARGA BARBER') + '  ·  ' + os.environ.get('PROMO', 'PROMO NATARU 14 – 31 DES 2026')
def M(s, w):
    f = ImageFont.truetype(FONTS + 'montserrat.ttf', s); f.set_variation_by_axes([w]); return f

img = Image.open(src).convert('RGB'); a = A0 = np.asarray(img).astype(int)
if os.environ.get('BINGKAI'):
    fr = np.asarray(Image.open(os.environ['BINGKAI']).convert('RGB')).astype(int); a = A0 = a.copy(); a[:HDR] = fr[:HDR]
# the price card: near-white rows of column 300 below the tabs, full width 110..2050, rounded corners
ys = [y for y in range(890, 2500) if (A0[y, 300] >= 245).all()]; cy0, cy1 = ys[0] - 10, ys[-1] + 10
card = Image.new('L', (W, H), 0); ImageDraw.Draw(card).rounded_rectangle((100, cy0, 2060, cy1), radius=70, fill=255)

art = Image.open(os.environ.get('ART', DIR + 'nataru.png')).convert('RGB')             # the finished Nataru poster: its bokeh edges and lettering
side = art.crop((0, 1150, 130, 2050)); bg = Image.new('RGB', (W, H)); bg.paste(side.resize((W // 2, H)), (0, 0)); bg.paste(side.transpose(Image.FLIP_LEFT_RIGHT).resize((W // 2, H)), (W // 2, 0))
bg = bg.filter(ImageFilter.GaussianBlur(60))
bg = Image.blend(bg, Image.new('RGB', (W, H), (252, 238, 236)), float(os.environ.get('TERANG', .35)))
keep = np.zeros((H, W), np.float32)
# header: no paper band and no fade, the bokeh runs to the top edge; logos and wordmark are matted off the flat header paper
# (column 20 is paper in every row): pixels that differ from the paper stay, the rest becomes bokeh times the paper's own shading
top = a[:HDR].astype(np.float32); paper = top[:, 20:21]; al = np.clip((np.abs(top - paper).max(2) - 4) / 14, 0, 1)
yy, xx = np.mgrid[:HDR, :W]; r2 = (xx - LOGO[0]) ** 2 + (yy - LOGO[1]) ** 2; halo = (r2 > LOGO[2] ** 2) & (r2 < (LOGO[2] + 130) ** 2)
top[halo] = np.broadcast_to(paper, top.shape)[halo]; al[halo] = 0          # the logo's grey drop shadow goes with the paper
al[((top >= paper - 2).all(2)) & (r2 > LOGO[2] ** 2)] = 0   # light glows outside the Beauty logo disc go too
al = np.asarray(Image.fromarray((al * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(.7)), np.float32)[:, :, None] / 255
a = a.astype(np.float32); a[:HDR] = al * top + (1 - al) * np.asarray(bg, np.float32)[:HDR] * np.clip(top / paper, 0, 1); keep[:HDR] = 1
# footer: keep only the two ribbons and the Book Now disc, so the bokeh runs to the bottom edge with no grey shadow band above them
FY = 2470; f = a[FY:]; solid = ((f.max(2) - f.min(2) > 30) | (f.max(2) < 90)).astype(np.uint8) * 255
dark = f.max(2) < 70; col = np.where(dark[:, CX])[0]; rows = range(col[0], col[-1] + 1)
half = [max(np.where(~dark[y, CX:])[0][0], np.where(~dark[y, CX::-1])[0][0]) for y in rows]; r = max(half); yc = FY + rows[int(np.argmax(half))]
foot = Image.new('L', (W, H), 0); foot.paste(Image.fromarray(solid).filter(ImageFilter.MinFilter(3)), (0, FY))
ImageDraw.Draw(foot).ellipse((CX - r - RING, yc - r - RING, CX + r + RING, yc + r + RING), fill=255)
foot = np.asarray(foot.filter(ImageFilter.GaussianBlur(1)), np.float32) / 255
if os.environ.get('BINGKAI'):      # exact footer: the collab poster's own ribbons and disc through the masks they were drawn with, not keyed off the input
    import tempfile
    tmp = tempfile.mkdtemp(); os.symlink(os.path.abspath(os.environ['BINGKAI']), tmp + '/collab.png'); ns = {}; env = os.environ.get('COLLAB_DIR')
    os.environ['COLLAB_DIR'] = tmp + '/'; exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'build_contact_center_collab.py')).read().split('# --- content')[0], ns)
    if env: os.environ['COLLAB_DIR'] = env
    foot = np.maximum(np.asarray(ns['both'], np.float32), np.asarray(ns['med'], np.float32)) / 255
    a = a * (1 - foot[:, :, None]) + fr * foot[:, :, None]
keep = np.maximum(np.maximum(keep, foot), np.asarray(card, np.float32) / 255)[:, :, None]
new = Image.fromarray((a * keep + np.asarray(bg, np.float32) * (1 - keep)).astype(np.uint8))
sh = Image.new('L', (W, H), 0); sh.paste(card.filter(ImageFilter.GaussianBlur(30)).point(lambda v: v * .35), (0, 18))
sh = Image.fromarray((np.asarray(sh, np.float32) * (1 - np.asarray(card, np.float32) / 255) * (1 - foot)).astype(np.uint8))
new.paste(Image.new('RGB', (W, H), (90, 20, 35)), (0, 0), sh); d = ImageDraw.Draw(new)

# NATARU lettering cut from the artwork (with its baubles and holly), feathered into the bokeh
th = 226 if cy0 > 900 else 208; LY = (472 if cy0 > 900 else 470) - int(os.environ.get('NAIK', 0))   # below the poster's own header logos, which the crop leaves out
if os.environ.get('JUDUL'):                                      # a ready transparent title: no feathered box around it
    lt = Image.open(os.environ['JUDUL']).convert('RGBA'); lw = round(lt.width * th / lt.height); lt = lt.resize((lw, th), Image.LANCZOS)
    new.paste(lt, (CX - lw // 2, LY), lt)
else:
    lt = art.crop((140, 495, 2020, 1010)); lw = round(lt.width * th / lt.height); lt = tajam(lt.resize((lw, th), Image.LANCZOS), 1.2, 50)
    fm = Image.new('L', lt.size, 0); ImageDraw.Draw(fm).rounded_rectangle((30, 20, lw - 30, th - 20), radius=60, fill=255)
    new.paste(lt, (CX - lw // 2, LY), fm.filter(ImageFilter.GaussianBlur(22)))
d = ImageDraw.Draw(new)
pf = M(38, 800); pw = d.textlength(PILL, font=pf); py = LY + th + 6
d.rounded_rectangle((CX - pw / 2 - 48, py, CX + pw / 2 + 48, py + 64), radius=32, fill=RED_D, outline=GL, width=3)
d.text((CX, py + 32), PILL, font=pf, fill=(255, 255, 255), anchor='mm')
tf = M(42, 700); pad, gap = 34, 14; ws = [d.textlength(t, font=tf) + 2 * pad for t in tabs]
n = len(tabs); two = sum(ws) + gap * (n - 1) > 1960                 # too many tabs for one row: two rows, split in half
rows = [range(0, (n + 1) // 2), range((n + 1) // 2, n)] if two else [range(n)]
ty0 = py + 82; th_ = min(82, (cy0 - 26 - ty0 - 12 * (len(rows) - 1)) // len(rows))
for k, row in enumerate(rows):
    x = CX - (sum(ws[j] for j in row) + gap * (len(row) - 1)) / 2; y0 = ty0 + k * (th_ + 12); y1 = y0 + th_
    for j in row:
        t, w = tabs[j], ws[j]; on = j == cur
        d.rounded_rectangle((x, y0, x + w, y1), radius=41, fill=RED if on else (255, 250, 246), outline=RED if on else GL, width=4)
        d.text((x + w / 2, (y0 + y1) / 2), t, font=tf, fill=(255, 255, 255) if on else RED_D, anchor='mm')
        if on and k == len(rows) - 1: d.polygon([(x + w / 2 - 20, y1 - 1), (x + w / 2 + 20, y1 - 1), (x + w / 2, y1 + 20)], fill=RED)
        x += w + gap
new.save(out, optimize=True)
