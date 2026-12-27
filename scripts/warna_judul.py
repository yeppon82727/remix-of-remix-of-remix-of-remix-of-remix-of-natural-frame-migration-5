"""Recolour chosen letters of a block-lettering title art (white fill, black outline, transparent PNG) to the gold of the
two-line titles. Letters are the big white connected areas, numbered left to right from 1.
Usage: warna_judul.py IN OUT 3,4,5 (env WARNA "r,g,b", default the Fringe/School gold)."""
import os, sys
import numpy as np
from PIL import Image
from scipy import ndimage as nd

SRC, OUT, PICK = sys.argv[1], sys.argv[2], [int(v) for v in sys.argv[3].split(',')]
GOLD = np.array([int(v) for v in os.environ.get('WARNA', '240,190,76').split(',')], dtype=np.float32)
a = np.asarray(Image.open(SRC).convert('RGBA')).astype(np.float32)
lab, n = nd.label((a[..., :3].min(-1) > 200) & (a[..., 3] > 200))
big = [i for i in range(1, n + 1) if (lab == i).sum() > 3000]
big.sort(key=lambda i: np.where(lab == i)[1].mean())
for k in PICK:
    m = nd.binary_dilation(lab == big[k - 1], iterations=4)      # takes the soft edge along with the fill
    a[m, :3] = a[m, :3] * GOLD / 255                             # white turns gold, the black outline stays black
Image.fromarray(a.astype(np.uint8)).save(OUT, optimize=True)
