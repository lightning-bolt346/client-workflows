"""Clean every person matte in a folder (see clean_matte.py): largest body only, holes filled, soft edge.
usage: clean_matte_dir.py IN_DIR OUT_DIR   (files keep their names)"""
import sys, pathlib
import numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage

src, dst = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2])
dst.mkdir(parents=True, exist_ok=True)
for f in sorted(src.glob("*.png")):
    im = Image.open(f)
    a = np.asarray(im.split()[-1] if im.mode in ("RGBA", "LA") else im.convert("L")).astype(np.float32) / 255
    core = a > 0.5
    lab, n = ndimage.label(core)
    if n:
        sizes = ndimage.sum(core, lab, range(1, n + 1))
        keep = ndimage.binary_dilation(ndimage.binary_fill_holes(lab == int(np.argmax(sizes)) + 1), iterations=3)
        a = a * keep
    Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.0)).save(dst / f.name)
