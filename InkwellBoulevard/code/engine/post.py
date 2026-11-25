# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 Mr Miro
"""Grade applied to every rendered frame (stills and video): the the show's grade targets.

python -I engine/post.py <in.png|dir> <out.jpg|dir> [--strength 1.0]
- vignette: corners ≈0.75 of the centre (test median 0.73)
- lifted, plum-tinted blacks (test p1 L* ≈7, shadows a*+5 b*-5)
- warm highlights (b* +6)
- a touch of contrast + saturation in the mids
Pure numpy, deterministic.
"""
import argparse
import glob
import os

import numpy as np
from PIL import Image


def grade(rgb, strength=1.0):
    x = rgb.astype(np.float32) / 255.0
    h, w = x.shape[:2]
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    nx = (xx / w - 0.5) / 0.5
    ny = (yy / h - 0.5) / 0.5
    r2 = (nx ** 2) * 0.85 + (ny ** 2) * 0.6
    vig = 1.0 - 0.17 * strength * np.clip(r2, 0, 1.6) ** 1.35     # 0.12 gave corners 0.77 (reference 0.73)
    lum = (0.2126 * x[..., 0] + 0.7152 * x[..., 1] + 0.0722 * x[..., 2])[..., None]
    # shadows toward plum-blue, highlights toward warm cream
    sh = np.clip(1 - lum / 0.45, 0, 1) ** 1.3
    hi = np.clip((lum - 0.65) / 0.35, 0, 1)
    x = x + strength * (sh * np.array([-0.02, 0.012, 0.032]) + hi * np.array([0.02, 0.008, -0.03]))
    # mid contrast (gentle S) and saturation
    x = np.clip(x, 0, 1)
    x = x + strength * 0.22 * (x - 0.5) * (1 - np.abs(2 * x - 1))
    l2 = (0.2126 * x[..., 0] + 0.7152 * x[..., 1] + 0.0722 * x[..., 2])[..., None]
    x = l2 + (x - l2) * (1 + 0.36 * strength)
    x = x * vig[..., None]
    # lift blacks toward plum
    lift = np.array([0.1, 0.05, 0.1]) * 0.1 * strength
    x = lift + x * (1 - lift)
    return (np.clip(x, 0, 1) * 255 + 0.5).astype(np.uint8)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("src")
    ap.add_argument("dst")
    ap.add_argument("--strength", type=float, default=1.0)
    a = ap.parse_args()
    if os.path.isdir(a.src):
        os.makedirs(a.dst, exist_ok=True)
        for p in sorted(glob.glob(os.path.join(a.src, "*.png"))):
            out = os.path.join(a.dst, os.path.splitext(os.path.basename(p))[0] + ".png")
            Image.fromarray(grade(np.array(Image.open(p).convert("RGB")), a.strength)).save(out)
    else:
        im = grade(np.array(Image.open(a.src).convert("RGB")), a.strength)
        Image.fromarray(im).save(a.dst, quality=93)
    print(a.dst)


if __name__ == "__main__":
    main()
