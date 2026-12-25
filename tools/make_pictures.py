"""The banner's photo and the profile picture, from a real Sentinel-2 scene of the Sebou river near Kenitra, Morocco.

Usage: python3 tools/make_pictures.py FOLDER_WITH_BANDS OUT_FOLDER    (needs numpy, rasterio, pillow)
Scene S2C_T29SQU_20260525 (25 May 2026), 20 m bands. Contains modified Copernicus Sentinel data 2026.
"""
import os
import sys

import numpy as np
import rasterio
from PIL import Image, ImageFilter
from rasterio.windows import Window

BANDS, OUT = sys.argv[1], sys.argv[2]


def band(name, x, y, w, h):
    with rasterio.open(os.path.join(BANDS, f"{name}.tif")) as r:
        return r.read(1, window=Window(x, y, w, h)).astype(float)


def natural(x, y, w, h):
    parts = [np.clip((band(b, x, y, w, h) - lo) / (hi - lo), 0, 1) ** 0.8
             for b, lo, hi in (("B04", .03, .26), ("B03", .04, .22), ("B02", .03, .18))]
    return Image.fromarray((np.dstack(parts) * 255).astype("uint8"))


def water(x, y, w, h, size):
    """The river as a smooth shape: MNDWI above 0.05, enlarged and rounded."""
    g, s = band("B03", x, y, w, h), band("B11", x, y, w, h)
    m = Image.fromarray((np.clip((g - s) / (g + s) * 2 + .5, 0, 1) * 255).astype("uint8")).resize((size, size), Image.BICUBIC)
    m = np.asarray(m.filter(ImageFilter.GaussianBlur(size / 130))).astype(float)
    return np.clip((m - 128) / 10 + .5, 0, 1)


def main():
    os.makedirs(OUT, exist_ok=True)
    natural(0, 90, 1720, 430).save(os.path.join(OUT, "sebou.jpg"), quality=92)
    n, box = 1000, (1082, 394, 210, 210)            # a bend that writes an M
    photo = np.asarray(natural(*box).resize((n, n), Image.LANCZOS)).astype(float)
    a = water(*box, n)[..., None]
    grey = photo.mean(axis=2, keepdims=True)
    land = (photo * .85 + grey * .15) * .74         # the fields a little darker, the river lifted, to read when small
    river = photo * .35 + np.array([150, 240, 216]) * .65
    Image.fromarray(np.clip(land * (1 - a) + river * a, 0, 255).astype("uint8")).save(os.path.join(OUT, "avatar_river.png"))
    flat = np.array([17, 42, 66]) * (1 - a) + np.array([143, 226, 205]) * a
    Image.fromarray(flat.astype("uint8")).save(os.path.join(OUT, "avatar_flat.png"))


if __name__ == "__main__":
    main()
