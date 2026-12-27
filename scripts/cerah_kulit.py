"""Fill light for backlit group photos, so faces do not come out dark against a bright backdrop. Deterministic
(no AI): faces stay exactly as photographed. A soft skin-tone mask gets a screen-style lift that leaves
highlights alone, shaded areas get a smaller lift, and skin is eased a little away from orange-brown.
Run after beauty_light.py (and after perbesar_foto.py: radii follow the image width).
Usage: cerah_kulit.py IN OUT [skin lift, default .8] [shadow lift, default .3]"""
import sys, numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter

def cerah(im, kulit=.8, bayang=.3):
    x = np.asarray(im.convert('RGB'), np.float32) / 255
    w = im.width
    y = x @ np.array([.299, .587, .114], np.float32)
    cb = (x[..., 2] - y) * .564; cr = (x[..., 0] - y) * .713
    # Skin: warm chroma in a band that leaves out saturated reds (curtain, carpet) and near-greys (cloth, flowers).
    band = lambda v, a, b, s: np.clip((v - a) / s, 0, 1) * np.clip((b - v) / s, 0, 1)
    skin = band(cr, .03, .2, .025) * band(-cb, .015, .17, .02) * band(y, .1, .92, .08) * np.clip(1.6 - cr / np.maximum(-cb, .01) * .5, 0, 1)
    skin = gaussian_filter(np.clip(skin * 1.5, 0, 1), w / 500)
    shade = np.clip(1 - gaussian_filter(y, w / 30) / .6, 0, 1)        # large dark areas
    k = (kulit * skin + bayang * shade * (1 - skin))[..., None]
    out = 1 - (1 - x) ** (1 + k)                                         # screen-style lift, highlights kept
    y2 = (out @ np.array([.299, .587, .114], np.float32))[..., None]
    out = y2 + (out - y2) * (1 - .12 * skin[..., None])                  # ease the orange-brown on skin
    out = out * (1 + skin[..., None] * np.array([0, .004, .03], np.float32))  # and a touch cooler
    return Image.fromarray((np.clip(out, 0, 1) * 255).astype(np.uint8)), skin

if __name__ == '__main__':
    a = [float(v) for v in sys.argv[3:5]]
    cerah(Image.open(sys.argv[1]), *a)[0].save(sys.argv[2])
