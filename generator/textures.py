"""Dial textures: one light/shadow overlay per texture per face, shared by every dial colour.
Markings are masked out so the texture only shows on bare dial."""
import math
import numpy as np
from PIL import Image, ImageFilter
from common import S, C

y, x = np.mgrid[0:S, 0:S].astype(np.float32)
rng = np.random.default_rng(5)


def smooth1d(n, k):
    return np.convolve(n, np.ones(k) / k, mode='same')


def height(kind):
    if kind == 'tapisserie':            # petite tapisserie: grid of tiny raised pyramids
        p = 7.0
        dx = np.abs(((x + 0.5) % p) - p / 2)
        dy = np.abs(((y + 0.5) % p) - p / 2)
        return np.minimum(p / 2 - dx, p / 2 - dy) / (p / 2)
    if kind == 'linen':                 # fine woven fibres
        cols = smooth1d(rng.normal(0, 1, S * 4), 3)
        rows = smooth1d(rng.normal(0, 1, S * 4), 3)
        warp = np.sin(2 * math.pi * y / 7.0)
        h = (np.where(warp > 0, cols[(x * 2).astype(int) % len(cols)], 0)
             + np.where(warp <= 0, rows[(y * 2).astype(int) % len(rows)], 0))
        h += 0.5 * np.sin(2 * math.pi * x / 3.5) * np.sin(2 * math.pi * y / 3.5)
        return h
    if kind == 'waves':                 # horizontal wave stripes (diver tradition)
        yy = y + 7 * np.sin(2 * math.pi * x / 150)
        return np.sin(2 * math.pi * yy / 13.0)
    if kind == 'meteorite':             # Widmanstatten-like crystal lamellae in irregular grains
        n = 12
        sx, sy = rng.uniform(0, S, n), rng.uniform(0, S, n)
        d = (x[..., None] - sx) ** 2 + (y[..., None] - sy) ** 2
        cell = np.argmin(d, axis=-1)
        rot = rng.uniform(0, math.pi, n)[cell]
        h = np.zeros_like(x)
        for k in range(3):
            a = rot + k * math.pi / 3
            u = x * np.cos(a) + y * np.sin(a)
            sp = rng.uniform(9, 16, n)[cell]
            ph = rng.uniform(0, 1, n)[cell]
            band = ((u / sp + ph) % 1.0)
            h += np.exp(-((band - 0.5) ** 2) / 0.006) * rng.uniform(0.4, 1, n)[cell]
        h += 0.15 * rng.normal(0, 1, x.shape)
        return h
    raise ValueError(kind)


def overlay(kind, strength):
    h = height(kind).astype(np.float32)
    h = np.asarray(Image.fromarray(((h - h.min()) / (np.ptp(h) + 1e-6) * 255).astype(np.uint8))
                   .filter(ImageFilter.GaussianBlur(0.6))).astype(np.float32) / 255
    gy, gx = np.gradient(h)
    shade = -(gx * -0.707 + gy * -0.707) * 6.0        # light from the upper left
    # lit facets get only a faint lift (a texture catches a little light); shaded facets carry the relief
    lit = shade > 0
    a = np.where(lit, np.clip(shade * strength * 0.25, 0, 0.08), np.clip(-shade * strength, 0, 0.38))
    r = np.hypot(x - C + 0.5, y - C + 0.5)
    a *= np.clip((208 - r) / 8, 0, 1)          # keep the outer chapter ring smooth
    rgba = np.zeros((S, S, 4), np.uint8)
    rgba[..., :3] = np.where(lit[..., None], 255, 0)
    rgba[..., 3] = (a * 255).astype(np.uint8)
    return rgba



TEXTURES = [('tapisserie', 'Tapisserie', '格纹', '格紋', 0.32), ('linen', 'Linen', '亚麻纹', '亞麻紋', 0.4),
            ('waves', 'Waves', '波纹', '波紋', 0.3), ('meteorite', 'Meteorite', '陨石纹', '隕石紋', 0.45)]


def save_overlay(kind, strength, bare_mask, out_png):
    """bare_mask: float array, 1 on bare dial, 0 on markings."""
    global rng
    rng = np.random.default_rng(5)          # same pattern on every face
    ov = overlay(kind, strength)
    ov[..., 3] = (ov[..., 3] * bare_mask).astype(np.uint8)
    Image.fromarray(ov, 'RGBA').save(out_png)
