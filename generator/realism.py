"""Realism pass: dial finishes, recessed edge, crystal glare and hand shadows.

Light comes from the upper left everywhere (same as the marker bevels)."""
import math
import numpy as np
from PIL import Image, ImageFilter
from common import S, C, T, svg_doc, render, dial_defs, dial_bg

REALISM = True
ENABLED_FOR = {'lunar69', 'summit53', 'reef53', 'midnight45', 'infantry42'}

# with the textured finish, black reads better as a deep charcoal (registers lifted to match)
BLACK_TEXTURED = dict(bg=['#3B3B3C', '#2A2A2B', '#141415', '#060606'], step='#454545', sub_fill='#161617',
                      sub_rings='#222223', sub_edge='#A2A2A2', sub_inner='#4A4A4A')


def on(slug):
    return REALISM and slug in ENABLED_FOR
LIGHT = math.radians(315)          # clock angle of the light (upper left)

# per-hand height above the dial -> shadow offset (dx, dy) in px and blur
SHADOW = {'hour': (2, 3, 2.0), 'minute': (3, 4, 2.4), 'second': (4, 6, 2.8)}

FINISH = {   # sunburst strength, brushing strength, grain sigma (0-255)
    'black': (0.15, 0.07, 1.6),
    'blue': (0.20, 0.06, 1.2),
    'green': (0.20, 0.06, 1.2),
    'white': (0.025, 0.012, 1.4),
}


def _grid():
    y, x = np.mgrid[0:S, 0:S].astype(np.float32) + 0.5
    dx, dy = x - C, y - C
    r = np.hypot(dx, dy)
    theta = np.arctan2(dx, -dy)            # clock angle, 0 at 12, clockwise
    return r, theta


def dial_finish(theme, tmp):
    """The dial's base colour with its surface finish (no markings)."""
    saved = T['bg']
    if theme == 'black':      # textured black reads better as a deep charcoal
        T['bg'] = ['#3B3B3C', '#2A2A2B', '#141415', '#060606']
    render(svg_doc(S, S, dial_defs() + dial_bg(), bg='#000'), tmp, S, S)
    T['bg'] = saved
    a = np.asarray(Image.open(tmp).convert('RGB')).astype(np.float32)
    r, th = _grid()
    sun, brush, grain = FINISH[theme]
    rng = np.random.default_rng(7)
    # sunburst: light catches the radial brushing on the side facing it and the side opposite
    f = 1 + sun * np.cos(2 * (th - LIGHT))
    # brushing: fine random radial lines (noise over angle, constant along each radius)
    bins = 5400
    n = rng.normal(0, 1, bins)
    n = np.convolve(n, np.ones(3) / 3, mode='same')
    idx = ((th % (2 * math.pi)) / (2 * math.pi) * bins).astype(int) % bins
    f *= 1 + brush * n[idx] * np.clip(r / 60, 0, 1)       # brushing fades out at the very centre
    a *= f[..., None]
    a += rng.normal(0, grain, a.shape[:2])[..., None]      # grain / lacquer depth
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).convert('RGBA')


EDGE = {'infantry42': (214, 0.3)}   # per-face (start radius, strength); default (200, 0.55).
# infantry42 carries minute numerals in its outer ring, so that band stays readable.


def edge_depth(im, start=200, strength=0.55):
    """The dial sits below the case: darken a band at the edge, a little more on the lit side's
    opposite (bottom right), like a rehaut throwing shadow."""
    a = np.asarray(im).astype(np.float32)
    r, th = _grid()
    t = np.clip((r - start) / (233 - start), 0, 1)
    side = 0.75 + 0.25 * -np.cos(th - LIGHT)               # deeper shadow away from the light
    k = 1 - strength * (t ** 1.7) * side
    a[..., :3] *= k[..., None]
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), 'RGBA')


def compose_dial(theme, markings_png, out_png, tmp, slug=None):
    base = dial_finish(theme, tmp)
    mk = Image.open(markings_png).convert('RGBA')
    # faint grain on paint, lume and metal so they read as materials, not flat fills
    a = np.asarray(mk).astype(np.float32)
    g = np.random.default_rng(11).normal(0, 4.0, a.shape[:2])
    a[..., :3] += (g * (a[..., 3] / 255))[..., None]
    mk = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), 'RGBA')
    base.alpha_composite(mk)
    base = edge_depth(base, *EDGE.get(slug, (200, 0.55)))
    # keep the screen round
    m = Image.new('L', (S, S), 0)
    from PIL import ImageDraw
    ImageDraw.Draw(m).ellipse((0, 0, S - 1, S - 1), fill=255)
    out = Image.new('RGBA', (S, S), (0, 0, 0, 255))
    out.paste(base, (0, 0), m)
    out.convert('RGB').save(out_png)


def glare(out_png, strength=1.0):
    """Faint reflection of a domed crystal: a soft crescent near the upper-left edge plus a broad
    sheen falling off towards the centre. Drawn above the hands."""
    r, th = _grid()
    d_ang = np.angle(np.exp(1j * (th - LIGHT)))
    crescent = np.exp(-((r - 196) / 20) ** 2) * np.exp(-(d_ang / 0.62) ** 2) * 0.085
    sheen = np.clip(1 - np.hypot(*((np.mgrid[0:S, 0:S][::-1] - np.array([150, 120])[:, None, None]) / 260)), 0, 1) ** 2 * 0.035
    alpha = np.clip((crescent + sheen) * strength, 0, 1)
    alpha[r > C] = 0
    a = np.zeros((S, S, 4), np.uint8)
    a[..., :3] = 255
    a[..., 3] = (alpha * 255).astype(np.uint8)
    Image.fromarray(a, 'RGBA').save(out_png)


def hand_shadow(hand_png, out_png, kind, opacity):
    """Blurred dark silhouette of a hand, padded so the blur isn't clipped.
    Returns the extra padding (the pivot moves by it)."""
    _, _, blur = SHADOW[kind]
    pad = int(math.ceil(blur * 3))
    im = Image.open(hand_png).convert('RGBA')
    w, h = im.size
    alpha = Image.new('L', (w + 2 * pad, h + 2 * pad), 0)
    alpha.paste(im.getchannel('A'), (pad, pad))
    alpha = alpha.filter(ImageFilter.GaussianBlur(blur)).point(lambda v: int(v * opacity))
    sh = Image.new('RGBA', alpha.size, (0, 0, 0, 255))
    sh.putalpha(alpha)
    sh.save(out_png)
    return pad
