"""Mock-ups only: candidate dial textures applied as one overlay image on top of the finished dial,
with the markings masked out. Not wired into the build."""
import io, math, os, sys
import numpy as np
from PIL import Image, ImageFilter
sys.path.insert(0, os.path.dirname(__file__))
from common import *
import faces as FACES
import realism as RL

OUT = '/home/claude/wf/texture_mock'
os.makedirs(OUT, exist_ok=True)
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
    a = np.clip(np.abs(shade) * strength, 0, 0.5)
    r = np.hypot(x - C + 0.5, y - C + 0.5)
    a *= np.clip((208 - r) / 8, 0, 1)          # keep the outer chapter ring smooth
    rgba = np.zeros((S, S, 4), np.uint8)
    rgba[..., :3] = np.where(shade[..., None] > 0, 255, 0)
    rgba[..., 3] = (a * 255).astype(np.uint8)
    return rgba


def marking_mask(fn, theme):
    """1 where the dial is bare, 0 on markings (so the texture never sits on top of them)."""
    set_theme(theme)
    if theme == 'black':
        T.update(RL.BLACK_TEXTURED)
    face = fn()
    marks = face['dial'].replace(dial_bg(), '', 1)
    tmp = f'{OUT}/_m.png'
    render(svg_doc(S, S, screen_clip(marks)), tmp, S, S)
    al = np.asarray(Image.open(tmp).convert('RGBA'))[..., 3].astype(np.float32) / 255
    os.unlink(tmp)
    return 1 - np.clip(al * 1.6, 0, 1)


KINDS = [('tapisserie', 0.32), ('linen', 0.4), ('waves', 0.3), ('meteorite', 0.45)]
CELLS = [('reef53', FACES.submariner, 'black'), ('summit53', FACES.explorer, 'blue'),
         ('lunar69', FACES.speedmaster, 'green'), ('midnight45', FACES.datejust, 'white')]

if __name__ == '__main__':
    sizes = {}
    rows = []
    for kind, st in [('none', 0)] + KINDS:
        row = []
        ov_base = overlay(kind, st) if kind != 'none' else None
        for slug, fn, th in CELLS:
            A = f'/home/claude/wf/out/{slug}/assets/active-2/{th}'
            import json, re
            js = open(f'/home/claude/wf/out/{slug}/watchface/active-2/index.js').read()
            K = json.loads(re.search(r'const CFG = (\{.*?\n\})\n', js, re.S).group(1))['themes'][th]
            im = Image.open(f'{A}/bg.png').convert('RGBA')
            im.alpha_composite(Image.open(f'{A}/idx3.png').convert('RGBA'), (K['idx3']['x'], K['idx3']['y']))
            if ov_base is not None:
                m = marking_mask(fn, th)
                ov = ov_base.copy()
                ov[..., 3] = (ov[..., 3] * m).astype(np.uint8)
                o = Image.fromarray(ov, 'RGBA')
                buf = io.BytesIO(); o.save(buf, 'PNG')
                sizes.setdefault(kind, []).append(len(buf.getvalue()) // 1024)
                # hands are already in the preview: rebuild with texture under them by masking hands too
                im = im.copy(); im.alpha_composite(o)
            im.alpha_composite(Image.open(f'{A}/logo.png').convert('RGBA'), (K['logo']['x'], K['logo']['y']))
            row.append(round_mask(im))
        strip = Image.new('RGBA', (len(row) * 476, 476), (27, 27, 27, 255))
        for i, im in enumerate(row):
            strip.alpha_composite(im, (i * 476 + 5, 5))
        strip.save(f'{OUT}/row_{kind}.png')
        # 2x close-up of the black reef53 dial (between 4 and 5 o'clock) to judge the detail
        row[0].crop((250, 250, 400, 400)).resize((300, 300), Image.NEAREST).save(f'{OUT}/zoom_{kind}.png')
        # close-up: 2x crop of the black reef53 dial area near 4 o'clock
        rows.append(kind)
    print(sizes)
