"""Clean a person matte: keep the largest connected body, drop poster ghosts, feather the edge.
usage: clean_matte.py IN_RGBA_OR_MASK.png OUT_MASK.png"""
import sys
import numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage

im = Image.open(sys.argv[1])
a = np.asarray(im.split()[-1] if im.mode in ("RGBA", "LA") else im.convert("L")).astype(np.float32) / 255
core = a > 0.5
lab, n = ndimage.label(core)
if n:
    sizes = ndimage.sum(core, lab, range(1, n + 1))
    keep = lab == (int(np.argmax(sizes)) + 1)
    keep = ndimage.binary_fill_holes(keep)
    keep = ndimage.binary_dilation(keep, iterations=3)
    a = a * keep
out = Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.2))
out.save(sys.argv[2])
