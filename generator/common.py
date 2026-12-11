"""Shared drawing toolkit for the Active 2 watch faces (466 x 466 round AMOLED)."""
import math, os, subprocess, tempfile
from PIL import Image

S = 466          # screen size
C = S / 2        # centre (233)

WHITE = '#F4F3EE'   # printed white

# ---------------------------------------------------------------- colour themes
# Toned for an emissive screen: nothing large is pure white. Print ~85%, modern ivory lume,
# darker steel with a thin bright edge facing the light; pure-ish white only in narrow highlights.
_DARK = dict(
    ink='#DAD8D0', ink1='#C9C7BF', ink2='#85847F',
    # applied steel across its width: thin lit edge, mid steel, dark ridge side, reflected light
    frame=[(0, '#E2E4E6'), (0.12, '#A4A7AC'), (0.47, '#878A8F'), (0.53, '#5A5D62'), (1, '#777B80')],
    lumeg=['#E4E2D6', '#C6C3B5'], lume='#DCDACC',
    paint=['#E2E0D4', '#C9C6B9'],
    dotframe=['#D6D8DA', '#5C5F64'], doglume=['#E6E4D9', '#C3C0B2'],
    facetL=['#D2D4D7', '#A3A6AA'], facetR=['#777A7F', '#51545A'], logo=['#F2F3F4', '#C3C6CA', '#8B8E93', '#B4B7BB'],
    side='#34363A', paint_side='#5E5D57', shadow_op=1.0,
    rim=['#DADCDF', '#A3A6AB', '#6E7176'],
    hand_frame='#6E7176', hand_frame_lit='#A9ACB1', hand_facet='#4C4F54', hairline='#2A2C30', sec='#D2D0C8', sec_facet='#8F9196', pin_ring='#86888C',
    hand_outline='#0A0A0A',
    date_frame=['#D6D8DA', '#A6A9AD', '#5D6065'],
    date_ap=['#000000', '#090909', '#1C1C1C'], date_lip=0.9, date_ink='#DAD8D0', week_ink='#A9B3BF',
    tint=None,
)
THEMES = {
    'black': dict(_DARK, name='Black', bg=['#1F1F1F', '#121212', '#050505', '#000000'],
                  step='#2E2E2E', sub_fill='#0B0B0B', sub_rings='#191919', sub_edge='#9A9A9A', sub_inner='#333333', date_ap=['#151515', '#202020', '#2B2B2B'],
                  chapter='#8E8E8E', chapter_dot='#9C9C9C'),
    'blue': dict(_DARK, name='Blue', tint='#4A78C4', bg=['#2D5596', '#1D3D74', '#0D2147', '#050E21'],
                 step='#0A1A38', sub_fill='#0E274E', sub_rings='#173464', sub_edge='#A9B4C6', sub_inner='#3E5F96', date_ap=['#132C55', '#1B3A6D', '#244882'],
                 chapter='#9FB0CC', chapter_dot='#A9B4C6'),
    'green': dict(_DARK, name='Green', tint='#4C8C62', bg=['#2E5E42', '#1E4632', '#0D2719', '#04100A'],
                  step='#08190F', sub_fill='#0F2F1B', sub_rings='#183F27', sub_edge='#AFC2B4', sub_inner='#3E6E4E', date_ap=['#12301F', '#1A4029', '#224E33'],
                  chapter='#A3BCA9', chapter_dot='#AFC2B4'),
    'white': dict(
        name='White', bg=['#FCFBF8', '#F2F1EC', '#DEDDD7', '#C6C5BE'],
        ink='#2B2B2B', ink1='#333333', ink2='#6E6E6E',
        # silver steel, a touch darker than on the dark dials so it still separates from the white dial
        frame=[(0, '#D2D4D7'), (0.12, '#9C9FA4'), (0.47, '#7F8287'), (0.53, '#56595E'), (1, '#72767B')],
        lumeg=['#F2F0E6', '#DCD9CC'], lume='#E8E6DA',
        paint=['#3A3A3A', '#222222'],
        dotframe=['#CDCFD2', '#55585D'], doglume=['#F2F0E6', '#D9D6C9'],
        facetL=['#D3D6D9', '#999CA0'], facetR=['#5C5F63', '#2F3134'], logo=['#E4E6E8', '#A9ACB1', '#6E7176', '#9A9DA2'],
        side='#1A1B1C', paint_side='#8E8C86', shadow_op=0.45,
        step='#BDBCB6', sub_fill='#DFDED8', sub_rings='#D3D2CC', sub_edge='#2A2A2A', sub_inner='#B5B4AE',
        chapter='#4A4A4A', chapter_dot='#555555',
        rim=['#C8CACD', '#8E9196', '#5A5D62'],
        hand_frame='#5E6166', hand_frame_lit='#9B9EA3', hand_facet='#44474C', hairline='#26282B', sec='#2A2A2A', sec_facet='#4A4A4A', pin_ring='#5A5A5A',
        hand_outline='#0A0A0A',
        date_frame=['#D6D8DA', '#A6A9AD', '#5D6065'],
        date_ap=['#CFCEC8', '#EAE8E2', '#F4F2EC'], date_lip=0.3, date_ink='#262626', week_ink='#56606D', tint=None,
    ),
}
THEME_ORDER = ['black', 'blue', 'green', 'white']
T = dict(THEMES['black'])


def _mix(c, t, k):
    a = [int(c[i:i + 2], 16) for i in (1, 3, 5)]
    b = [int(t[i:i + 2], 16) for i in (1, 3, 5)]
    return '#%02X%02X%02X' % tuple(round(x * (1 - k) + y * k) for x, y in zip(a, b))


BRAND_INK = {'black': '#DCDACC', 'blue': '#141414', 'green': '#141414', 'white': '#141414'}   # RADIAN name paint


def set_theme(name):
    T.clear()
    T.update(THEMES[name])
    T['id'] = name
    T['brand_ink'] = BRAND_INK[name]
    tint = T.get('tint')
    if tint:   # polished steel picks up the colour of the dial around it
        k = 0.16
        T['frame'] = [(o, _mix(c, tint, k)) for o, c in T['frame']]
        for key in ('dotframe', 'facetL', 'facetR', 'logo', 'date_frame', 'rim'):
            T[key] = [_mix(c, tint, k) for c in T[key]]
        for key in ('hand_frame', 'hand_frame_lit', 'hand_facet'):
            T[key] = _mix(T[key], tint, k)
LUME = '#EFEDE3'    # lume fill (very slightly warm)
FRAME = '#BFC1C3'   # polished white-metal frame on applied parts / hands
GREY = '#8C8C8C'    # minor printing
DIM = '#5A5A5A'


# ---------------------------------------------------------------- geometry
def pol(r, deg, cx=C, cy=C):
    """Point at radius r, clock angle deg (0 = 12 o'clock, clockwise)."""
    a = math.radians(deg)
    return cx + r * math.sin(a), cy - r * math.cos(a)


def f(v):
    return f'{v:.2f}'


# ---------------------------------------------------------------- svg helpers
def svg_doc(w, h, body, bg=None):
    b = f'<rect width="{w}" height="{h}" fill="{bg}"/>' if bg else ''
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" '
            f'viewBox="0 0 {w} {h}">{b}{body}</svg>')


def render(svg, path, w, h):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with tempfile.NamedTemporaryFile('w', suffix='.svg', delete=False) as t:
        t.write(svg)
        tmp = t.name
    subprocess.run(['rsvg-convert', '-w', str(w), '-h', str(h), '-o', path, tmp], check=True)
    os.unlink(tmp)
    if '<!--T' in svg:
        im = Image.open(path).convert('RGBA')
        draw_texts(im, svg).save(path)


_TEXTS = []
_FONT_FILES = {'Barlow': 'Barlow', 'Barlow Condensed': 'BarlowCondensed',
               'Barlow Semi Condensed': 'BarlowSemiCondensed', 'Montserrat': 'Montserrat', 'Archivo': 'Archivo'}


def glyph_path(txt, fam, weight, size, cx, cy, spacing=0, plain_one=False, yscale=1.0):
    """Outline text as an SVG path (cap-height centred on cy) so it can be bevelled like metal.
    plain_one: draw '1' as a plain vertical bar (no flag, no foot), with tight side bearings.
    yscale < 1 makes the figures squatter (flatter) without changing the stroke widths much."""
    from fontTools.ttLib import TTFont
    from fontTools.pens.svgPathPen import SVGPathPen
    from fontTools.pens.transformPen import TransformPen
    from fontTools.pens.boundsPen import BoundsPen
    ft = TTFont(os.path.expanduser(f'~/.fonts/{_FONT_FILES[fam]}-{weight}.ttf'))
    try:   # variable-font instances keep overlapping contours; merge them so outlines don't show seams
        from fontTools.ttLib.removeOverlaps import removeOverlaps
        names_needed = [ft.getBestCmap()[ord(c)] for c in txt if ord(c) in ft.getBestCmap()]
        removeOverlaps(ft, glyphNames=names_needed)
    except Exception:
        pass
    gs, cmap = ft.getGlyphSet(), ft.getBestCmap()
    sc = size / ft['head'].unitsPerEm
    cap = getattr(ft['OS/2'], 'sCapHeight', 0) or 0.7 * ft['head'].unitsPerEm

    def bounds(n):
        bp = BoundsPen(gs)
        gs[n].draw(bp)
        return bp.bounds

    # plain '1': stem as wide as the vertical stroke of 'l', side bearings of 'l'
    lb = bounds(cmap[ord('l')]) if plain_one else None
    glyphs = []                     # (kind, name_or_None, advance_units, xmin, xmax)
    for c in txt:
        if c == '1' and plain_one:
            stem = lb[2] - lb[0]
            sb = lb[0] * 0.8
            glyphs.append(('bar', None, stem + 2 * sb, sb, sb + stem))
        else:
            n = cmap[ord(c)]
            b = bounds(n)
            glyphs.append(('g', n, gs[n].width, b[0], b[2]))
    total = sum(g[2] for g in glyphs) * sc + spacing * (len(glyphs) - 1)
    lsb = glyphs[0][3] * sc
    rsb = (glyphs[-1][2] - glyphs[-1][4]) * sc
    x = cx - (total - lsb - rsb) / 2 - lsb
    base = cy + cap * sc * yscale / 2
    pen = SVGPathPen(gs)
    out = ''
    for kind, n, adv, x0, x1 in glyphs:
        if kind == 'bar':
            X0, X1 = x + x0 * sc, x + x1 * sc
            Y0, Y1 = base - cap * sc * yscale, base
            out += f'M{X0:.2f} {Y0:.2f}L{X1:.2f} {Y0:.2f}L{X1:.2f} {Y1:.2f}L{X0:.2f} {Y1:.2f}Z'
        else:
            gs[n].draw(TransformPen(pen, (sc, 0, 0, -sc * yscale, x, base)))
        x += adv * sc + spacing
    return pen.getCommands() + out


def _font(fam, weight, size):
    from PIL import ImageFont
    return ImageFont.truetype(os.path.expanduser(f'~/.fonts/{_FONT_FILES[fam]}-{weight}.ttf'), size)


def text(x, y, s, size, fam='Barlow', weight=600, fill=None, rot=0, anchor='middle',
         stroke=None, sw=0, spacing=0, cap=0.70, shadow=True, grad=True):
    """Queue text (cap-height centred on y). It is drawn after the SVG pass with hinted FreeType
    rendering, so glyph stems snap to the pixel grid and edges stay crisp at 100%."""
    _TEXTS.append(dict(x=x, y=y, s=s, size=size, fam=fam, weight=weight, fill=fill or T['ink'], sop=T['shadow_op'], rot=rot,
                       stroke=stroke, sw=sw, spacing=spacing, shadow=shadow, grad=grad))
    return f'<!--T{len(_TEXTS) - 1}-->'


def _hex(c):
    c = c.lstrip('#')
    return tuple(int(c[i:i + 2], 16) for i in (0, 2, 4)) + (255,)


def draw_texts(im, svg):
    import re
    from PIL import ImageDraw, Image as I
    for m in re.finditer(r'<!--T(\d+)-->', svg):
        t = _TEXTS[int(m.group(1))]
        size = int(round(t['size']))
        fnt = _font(t['fam'], t['weight'], size)
        capb = fnt.getbbox('H', anchor='ls')
        caph = -capb[1]
        sw = int(round(t['sw'] / 2)) if t['stroke'] else 0
        # measure, then draw on a small canvas (lets us rotate / letter-space)
        chars = list(t['s'])
        adv = [fnt.getlength(c) for c in chars]
        width = sum(adv) + t['spacing'] * (len(chars) - 1)
        W, Hh = int(width + 4 * sw + 8), int(size * 1.4 + 4 * sw)
        layer = I.new('RGBA', (W, Hh), (0, 0, 0, 0))
        d = ImageDraw.Draw(layer)
        base = int(round(Hh / 2 + caph / 2))
        cx = (W - width) / 2
        for c, a in zip(chars, adv):
            kw = dict(font=fnt, anchor='ls', fill=_hex(t['fill']) if t['fill'] != 'none' else (0, 0, 0, 0))
            if sw:
                kw.update(stroke_width=sw, stroke_fill=_hex(t['stroke']))
            d.text((round(cx), base), c, **kw)
            cx += a + t['spacing']
        if t['grad']:
            layer = _vgrad(layer)
        if t['shadow']:
            layer = _with_shadow(layer, op=0.95 * t['sop'])
        if t['rot']:
            layer = layer.rotate(-t['rot'], resample=I.BICUBIC, expand=True)
        # place: canvas centre (horizontally) and cap-centre line onto (x, y)
        ox = int(round(t['x'] - layer.size[0] / 2))
        padv = 6 if t['shadow'] else 0
        oy = int(round(t['y'] - layer.size[1] / 2)) if t['rot'] else int(round(t['y'] - (base + padv - caph / 2)))
        im.alpha_composite(layer, (ox, oy)) if ox >= 0 and oy >= 0 else _paste_any(im, layer, ox, oy)
    return im


def _vgrad(layer, top=1.0, bottom=0.80):
    """Shade glyphs from light (top) to slightly darker (bottom) for a domed, applied feel."""
    import numpy as np
    from PIL import Image as I
    a = np.asarray(layer).astype(np.float32)
    ys = np.nonzero(a[:, :, 3].max(axis=1) > 0)[0]
    if len(ys) == 0:
        return layer
    y0, y1 = ys[0], ys[-1] + 1
    ramp = np.ones(a.shape[0], np.float32)
    ramp[y0:y1] = np.linspace(top, bottom, y1 - y0)
    a[:, :, :3] *= ramp[:, None, None]
    return I.fromarray(np.clip(a, 0, 255).astype(np.uint8), 'RGBA')


def _with_shadow(layer, dx=1, dy=2, blur=1.4, op=0.95):
    from PIL import Image as I, ImageFilter
    pad = 6
    W, Hh = layer.size
    out = I.new('RGBA', (W + 2 * pad, Hh + 2 * pad), (0, 0, 0, 0))
    alpha = I.new('L', out.size, 0)
    alpha.paste(layer.getchannel('A'), (pad + dx, pad + dy))
    alpha = alpha.filter(ImageFilter.GaussianBlur(blur)).point(lambda v: int(v * op))
    sh = I.new('RGBA', out.size, (0, 0, 0, 255))
    sh.putalpha(alpha)
    out.alpha_composite(sh)
    out.alpha_composite(layer, (pad, pad))
    return out


def _paste_any(im, layer, ox, oy):
    from PIL import Image as I
    tmp = I.new('RGBA', im.size, (0, 0, 0, 0))
    tmp.paste(layer, (ox, oy), layer)
    im.alpha_composite(tmp)


def radial_line(r1, r2, deg, w, col, cap='butt', cx=C, cy=C):
    x1, y1 = pol(r1, deg, cx, cy)
    x2, y2 = pol(r2, deg, cx, cy)
    return (f'<line x1="{f(x1)}" y1="{f(y1)}" x2="{f(x2)}" y2="{f(y2)}" stroke="{col}" '
            f'stroke-width="{w}" stroke-linecap="{cap}"/>')


def rot_group(deg, body, cx=C, cy=C):
    return f'<g transform="rotate({f(deg)} {f(cx)} {f(cy)})">{body}</g>'


def circle(r, col, w, cx=C, cy=C, fill='none'):
    return f'<circle cx="{f(cx)}" cy="{f(cy)}" r="{f(r)}" fill="{fill}" stroke="{col}" stroke-width="{w}"/>'


def dot(x, y, r, fill):
    return f'<circle cx="{f(x)}" cy="{f(y)}" r="{f(r)}" fill="{fill}"/>'


def screen_clip(body):
    return (f'<defs><clipPath id="scr"><circle cx="{C}" cy="{C}" r="{C}"/></clipPath></defs>'
            f'<g clip-path="url(#scr)">{body}</g>')


# ---------------------------------------------------------------- hands
class Hand:
    """A hand drawn pointing to 12 with its pivot at (0,0).
    `body` is SVG in that local frame. half_w / top / tail give the bounding box."""

    def __init__(self, body, half_w, top, tail):
        self.body, self.hw, self.top, self.tail = body, half_w, top, tail

    def save(self, path):
        pad = 4
        w = int(math.ceil(self.hw * 2 + pad * 2))
        if w % 2 == 0:
            w += 1                      # odd width -> pivot sits on a pixel centre
        h = int(math.ceil(self.top + self.tail + pad * 2))
        px, py = (w - 1) / 2 + 0.5, self.top + pad
        # dark outline around the whole silhouette: keeps hands distinct where they cross markers
        ol = ('<defs><filter id="ol" x="-50%" y="-5%" width="200%" height="110%">'
              '<feMorphology in="SourceAlpha" operator="dilate" radius="1.4" result="d"/>'
              f'<feFlood flood-color="{T["hand_outline"]}"/><feComposite in2="d" operator="in"/>'
              '<feMerge><feMergeNode/><feMergeNode in="SourceGraphic"/></feMerge></filter></defs>')
        svg = svg_doc(w, h, ol + f'<g filter="url(#ol)"><g transform="translate({f(px)} {f(py)})">{self.body}</g></g>')
        render(svg, path, w, h)
        return {'path': path, 'posX': int(round(px - 0.5)), 'posY': int(round(py)), 'w': w, 'h': h}


def poly(pts, fill, stroke=None, sw=0, join='miter'):
    p = ' '.join(f'{f(x)},{f(y)}' for x, y in pts)
    st = f' stroke="{stroke}" stroke-width="{sw}" stroke-linejoin="{join}"' if stroke else ''
    return f'<polygon points="{p}" fill="{fill}"{st}/>'


def silhouette(hand, col='#FFFFFF', edge='#000000', ew=2):
    """AOD version of a hand: flat white silhouette with a thin black outline (Zepp AOD spec)."""
    import re
    b = re.sub(r'fill="(?!none)[^"]*"', f'fill="{col}"', hand.body)
    b = re.sub(r'stroke="(?!none)[^"]*"', f'stroke="{col}"', b)
    outline = (f'<g stroke="{edge}" stroke-width="{ew * 2}" stroke-linejoin="round">'
               f'{re.sub(r"fill=\"(?!none)[^\"]*\"", "fill=\"" + edge + "\"", hand.body)}</g>')
    return Hand(outline + b, hand.hw + ew, hand.top + ew, hand.tail + ew)


# ---------------------------------------------------------------- date window
DATE_W, DATE_H = 48, 40
DATE_FONT = ('Barlow Semi Condensed', 600)
DATE_SIZE = 31

def date_defs():
    a = T['date_ap']
    return (
        '<defs>'
        f'<linearGradient id="dwF" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{T["date_frame"][0]}"/>'
        f'<stop offset="0.45" stop-color="{T["date_frame"][1]}"/><stop offset="1" stop-color="{T["date_frame"][2]}"/></linearGradient>'
        '<linearGradient id="dwB" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#5E6165"/>'
        '<stop offset="1" stop-color="#E9EAEB"/></linearGradient>'
        f'<linearGradient id="dwW" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{a[0]}"/>'
        f'<stop offset="0.38" stop-color="{a[1]}"/><stop offset="1" stop-color="{a[2]}"/></linearGradient>'
        '<filter id="dwS" x="-30%" y="-30%" width="160%" height="170%"><feDropShadow dx="1.2" dy="2.4" '
        f'stdDeviation="1.6" flood-color="#000" flood-opacity="{T["shadow_op"]}"/></filter>'
        '</defs>')


def date_window(cx, cy, div=None):
    """Raised polished frame (lit from above) around a recessed black aperture."""
    x, y = cx - DATE_W / 2, cy - DATE_H / 2
    w, h = DATE_W, DATE_H
    return (date_defs() +
            f'<rect x="{f(x)}" y="{f(y)}" width="{w}" height="{h}" rx="3" fill="url(#dwF)" filter="url(#dwS)"/>'
            # inner bevel (frame falls away into the opening: dark at top, light at bottom)
            f'<rect x="{f(x + 2.4)}" y="{f(y + 2.4)}" width="{f(w - 4.8)}" height="{f(h - 4.8)}" rx="1.8" fill="url(#dwB)"/>'
            # the aperture itself, shadowed under the top lip
            f'<rect x="{f(x + 3.6)}" y="{f(y + 3.6)}" width="{f(w - 7.2)}" height="{f(h - 7.2)}" rx="1.2" fill="url(#dwW)"/>'
            # the dial plate casts a soft shadow onto the discs below it (light from the top left)
            f'<linearGradient id="dpT" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#000" stop-opacity="{T["date_lip"]}"/>'
            '<stop offset="0.35" stop-color="#000" stop-opacity="' + f(T['date_lip'] * 0.45) + '"/><stop offset="1" stop-color="#000" stop-opacity="0"/></linearGradient>'
            f'<linearGradient id="dpL" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#000" stop-opacity="{f(T["date_lip"] * 0.6)}"/>'
            '<stop offset="1" stop-color="#000" stop-opacity="0"/></linearGradient>'
            f'<rect x="{f(x + 3.6)}" y="{f(y + 3.6)}" width="{f(w - 7.2)}" height="8" fill="url(#dpT)"/>'
            f'<rect x="{f(x + 3.6)}" y="{f(y + 3.6)}" width="5" height="{f(h - 7.2)}" fill="url(#dpL)"/>'
            + (_wheels(x, y, w, h, div) if div else ''))


def _wheels(x, y, w, h, arc):
    """Day-date seen through ONE window: the inner day disc and the outer date ring are both
    concentric with the dial. Their join is an arc about the dial centre; the date ring lies on top,
    so its inner edge catches a little light and drops a soft shadow onto the day disc."""
    cx, cy, r = arc
    ax, ay, aw, ah = x + 3.6, y + 3.6, w - 7.2, h - 7.2
    dark = T.get('name') != 'White'
    o = ('<defs><clipPath id="apC"><rect x="%s" y="%s" width="%s" height="%s" rx="1.2"/></clipPath>'
         '<radialGradient id="dsS" gradientUnits="userSpaceOnUse" cx="%s" cy="%s" r="%s">'
         '<stop offset="%s" stop-color="#000" stop-opacity="0"/>'
         '<stop offset="1" stop-color="#000" stop-opacity="%s"/></radialGradient></defs>'
         % (f(ax), f(ay), f(aw), f(ah), f(cx), f(cy), f(r), f((r - 6) / r), 0.55 if dark else 0.28))
    o += '<g clip-path="url(#apC)">'
    # day disc a touch deeper than the date ring
    o += f'<circle cx="{f(cx)}" cy="{f(cy)}" r="{f(r)}" fill="#000" fill-opacity="{0.25 if dark else 0.07}"/>'
    # shadow of the date ring falling inward onto the day disc
    o += f'<circle cx="{f(cx)}" cy="{f(cy)}" r="{f(r)}" fill="url(#dsS)"/>'
    # the date ring's cut edge
    o += f'<circle cx="{f(cx)}" cy="{f(cy)}" r="{f(r + 0.45)}" fill="none" stroke="#000" stroke-opacity="0.7" stroke-width="0.9"/>'
    o += f'<circle cx="{f(cx)}" cy="{f(cy)}" r="{f(r + 1.3)}" fill="none" stroke="#fff" stroke-opacity="{0.16 if dark else 0.6}" stroke-width="0.9"/>'
    return o + '</g>'


def save_date_frame(out, cx, cy, div=None):
    """div: (dial_cx, dial_cy, r) in screen px for a day-date disc join, or None."""
    pad = 6
    w, h = DATE_W + pad * 2, DATE_H + pad * 2
    x0, y0 = int(round(cx - w / 2)), int(round(cy - h / 2))
    arc = (div[0] - x0, div[1] - y0, div[2]) if div else None
    render(svg_doc(w, h, date_window(w / 2, h / 2, arc)), out, w, h)
    return {'x': x0, 'y': y0}


def save_date_days(outdir, col=None):
    """31 images, each the day number centred in a fixed box (IMG_DATE day_is_character)."""
    w, h = DATE_W - 10, DATE_H - 10
    for d in range(1, 32):
        svg = svg_doc(w, h, text(w / 2, h / 2 + 0.5, str(d), DATE_SIZE, DATE_FONT[0], DATE_FONT[1], col or T['date_ink'], cap=0.70,
                                 shadow=False, grad=True))
        render(svg, f'{outdir}/{d}.png', w, h)
    return w, h


# ---------------------------------------------------------------- digit fonts (TEXT_IMG)
def save_digits(outdir, size, fam, weight, col=None, extra=None, pad=0):
    """0-9 (+ optional extra glyphs dict name->char) as equal-width images."""
    import PIL.ImageFont  # noqa: only to sanity-check presence
    col = col or T['ink1']
    cw = int(math.ceil(_font(fam, weight, size).getlength('0'))) + pad * 2
    h = int(round(size * 0.70)) + pad * 2 + 2
    glyphs = {str(i): str(i) for i in range(10)}
    if extra:
        glyphs.update(extra)
    for name, ch in glyphs.items():
        w = cw if len(name) == 1 and name.isdigit() else int(round(size * 0.5)) + pad * 2
        if ch == '°':
            body = circle(size * 0.10, col, size * 0.07, w / 2, h * 0.30)
        elif ch == '-':
            body = f'<rect x="{f(w*0.18)}" y="{f(h/2 - size*0.045)}" width="{f(w*0.64)}" height="{f(size*0.09)}" fill="{col}"/>'
        else:
            body = text(w / 2, h / 2, ch, size, fam, weight, col, shadow=False, grad=False)
        render(svg_doc(w, h, body), f'{outdir}/{name}.png', w, h)
    return cw, h


# ---------------------------------------------------------------- weather icons (Zepp index 0-28)
def _sun(cx, cy, r, sw, col, rays=True):
    s = circle(r, col, sw, cx, cy)
    if rays:
        for i in range(8):
            s += radial_line(r + 3.2, r + 6.8, i * 45, sw, col, 'round', cx, cy)
    return s


def _moon(cx, cy, r, sw, col):
    # crescent: outer arc + inner arc
    x0, y0 = cx + r * 0.25, cy - r
    return (f'<path d="M{f(cx + r*0.35)} {f(cy - r*0.94)} A{f(r)} {f(r)} 0 1 0 {f(cx + r*0.98)} {f(cy + r*0.25)} '
            f'A{f(r*0.78)} {f(r*0.78)} 0 0 1 {f(cx + r*0.35)} {f(cy - r*0.94)} Z" fill="none" stroke="{col}" '
            f'stroke-width="{sw}" stroke-linejoin="round"/>')


def _cloud(cx, cy, s, sw, col, fill='#000'):
    # simple cloud outline built from arcs, width ~ 2.2*s
    d = (f'M{f(cx - s*1.05)} {f(cy + s*0.45)} '
         f'A{f(s*0.42)} {f(s*0.42)} 0 0 1 {f(cx - s*0.80)} {f(cy - s*0.30)} '
         f'A{f(s*0.62)} {f(s*0.62)} 0 0 1 {f(cx + s*0.25)} {f(cy - s*0.55)} '
         f'A{f(s*0.50)} {f(s*0.50)} 0 0 1 {f(cx + s*1.05)} {f(cy + s*0.45)} Z')
    return f'<path d="{d}" fill="{fill}" stroke="{col}" stroke-width="{sw}" stroke-linejoin="round"/>'


def _drops(cx, y, n, sw, col, slant=True, gap=7, length=6):
    s = ''
    x0 = cx - gap * (n - 1) / 2
    for i in range(n):
        x = x0 + i * gap
        dx = -2.2 if slant else 0
        s += f'<line x1="{f(x)}" y1="{f(y)}" x2="{f(x+dx)}" y2="{f(y+length)}" stroke="{col}" stroke-width="{sw}" stroke-linecap="round"/>'
    return s


def _flakes(cx, y, n, col, gap=8, r=1.9):
    x0 = cx - gap * (n - 1) / 2
    return ''.join(
        f'<g stroke="{col}" stroke-width="1.5" stroke-linecap="round">'
        + ''.join(radial_line(0, r + 1.2, a, 1.5, col, 'round', x0 + i * gap, y + 3) for a in (0, 60, 120, 180, 240, 300))
        + '</g>' for i in range(n))


def _hail(cx, y, n, col, gap=7):
    x0 = cx - gap * (n - 1) / 2
    return ''.join(dot(x0 + i * gap, y + 3, 1.9, col) for i in range(n))


def _bolt(cx, y, col):
    return poly([(cx + 1, y), (cx - 4, y + 7), (cx, y + 7), (cx - 2, y + 13), (cx + 5, y + 5), (cx + 1, y + 5)], col)


def _lines(cx, cy, n, w, col, sw, gap=5.5, wavy=False):
    s = ''
    for i in range(n):
        y = cy + (i - (n - 1) / 2) * gap
        off = (i % 2) * 3
        s += f'<line x1="{f(cx - w/2 + off)}" y1="{f(y)}" x2="{f(cx + w/2 - 3 + off)}" y2="{f(y)}" stroke="{col}" stroke-width="{sw}" stroke-linecap="round"/>'
    return s


def weather_icon(i, size=40, col=None):
    col = col or T['ink']
    sw = 2.2
    c = 20   # icons are drawn on a 40-unit grid and scaled to `size`
    cl = lambda y=c - 3, s=8.5: _cloud(c, y, s, sw, col)
    under = c + 6
    icons = {
        0: _sun(c - 6, c - 6, 5, sw, col) + _cloud(c + 2, c + 1, 8.5, sw, col),            # cloudy (partly)
        1: _sun(c - 7, c - 9, 4, 1.8, col) + cl() + _drops(c, under, 3, sw, col),        # shower
        2: _sun(c - 7, c - 9, 4, 1.8, col) + cl() + _flakes(c, under, 3, col),           # snow shower
        3: _sun(c, c, 7, sw, col),                                                      # sunny
        4: _cloud(c, c + 1, 10, sw, col),                                               # overcast
        5: cl() + _drops(c, under, 2, sw, col, gap=8),                                  # light rain
        6: cl() + _flakes(c, under, 2, col, gap=9),                                     # light snow
        7: cl() + _drops(c, under, 3, sw, col),                                         # moderate rain
        8: cl() + _flakes(c, under, 3, col),                                            # moderate snow
        9: cl() + _flakes(c, under, 3, col) + _flakes(c, under + 7, 2, col),            # heavy snow
        10: cl() + _drops(c, under, 4, sw, col, gap=5.5, length=9),                     # heavy rain
        11: _lines(c, c, 4, 26, col, sw, gap=6),                                        # sandstorm
        12: cl() + _drops(c - 4, under, 2, sw, col, gap=8) + _flakes(c + 8, under, 1, col),  # sleet
        13: _lines(c, c, 4, 26, col, sw, gap=6),                                        # fog
        14: _cloud(c, c - 5, 7.5, sw, col) + _lines(c, c + 9, 2, 24, col, sw),          # haze
        15: cl() + _bolt(c, under - 2, col) + _drops(c - 8, under, 1, sw, col) + _drops(c + 9, under, 1, sw, col),
        16: cl() + _flakes(c, under, 3, col) + _flakes(c, under + 7, 3, col),           # snowstorm
        17: _lines(c, c - 3, 3, 24, col, sw) + _hail(c, c + 6, 3, col, gap=8),          # dust
        18: cl() + _drops(c, under, 5, sw, col, gap=4.5, length=10),                    # extraordinary rainstorm
        19: cl() + _drops(c - 4, under, 2, sw, col, gap=8) + _hail(c + 8, under, 1, col),
        20: cl() + _bolt(c - 2, under - 2, col) + _hail(c + 8, under, 1, col) + _hail(c - 10, under, 1, col),
        21: cl() + _drops(c, under, 5, sw, col, gap=4.5, length=10),                    # heavy rainstorm
        22: _lines(c, c, 3, 26, col, sw, gap=7) + _hail(c + 8, c + 12, 2, col, gap=5),  # sand blowing
        23: _lines(c, c, 5, 28, col, sw, gap=5),                                        # strong sandstorm
        24: cl() + _drops(c, under, 4, sw, col, gap=5.5, length=10),                    # rainstorm
        25: _cloud(c, c + 1, 10, sw, col) + text(c, c + 2, '?', 11, 'Barlow', 700, col),  # unknown
        26: _moon(c - 5, c - 6, 5.5, 1.8, col) + _cloud(c + 2, c + 1, 8.5, sw, col),    # cloudy night
        27: _moon(c - 7, c - 9, 4.5, 1.6, col) + cl() + _drops(c, under, 3, sw, col),   # shower night
        28: _moon(c - 2, c, 8, sw, col),                                               # clear night
    }
    k = size / 40
    return svg_doc(size, size, f'<g transform="scale({k})">{icons[i]}</g>')


def save_weather(outdir, size=40):
    for i in range(29):
        render(weather_icon(i, size), f'{outdir}/{i}.png', size, size)


# ---------------------------------------------------------------- edit-mode assets
EDIT_ACCENT = '#E7E3D6'


def edit_frames(outdir, name, w, h):
    """Selected: solid bright outline. Unselected: thin dashed grey outline."""
    render(svg_doc(w, h, f'<rect x="2" y="2" width="{w-4}" height="{h-4}" rx="10" fill="none" '
                         f'stroke="{EDIT_ACCENT}" stroke-width="3.5"/>'), f'{outdir}/{name}_select.png', w, h)
    render(svg_doc(w, h, f'<rect x="1.5" y="1.5" width="{w-3}" height="{h-3}" rx="10" fill="none" '
                         f'stroke="#9A9A9A" stroke-width="2" stroke-dasharray="6 4"/>'), f'{outdir}/{name}_unselect.png', w, h)


def save_edit_assets(outdir, ew, eh):
    os.makedirs(outdir, exist_ok=True)
    edit_frames(outdir, 'date', ew, eh)
    render(svg_doc(110, 34, f'<rect width="110" height="34" rx="17" fill="{EDIT_ACCENT}"/>'), f'{outdir}/tips.png', 110, 34)


# ---------------------------------------------------------------- compositor for previews
def paste(base, path, x, y):
    im = Image.open(path).convert('RGBA')
    base.alpha_composite(im, (int(x), int(y)))


def paste_hand(base, h, cx, cy, deg):
    """Rotate hand image (pivot posX,posY) by deg clockwise and place pivot at (cx, cy)."""
    im = Image.open(h['path']).convert('RGBA')
    w, hh = im.size
    px, py = h['posX'] + 0.5, h['posY']
    big = max(w, hh) * 2 + 4
    canvas = Image.new('RGBA', (big, big), (0, 0, 0, 0))
    ox, oy = big / 2 - px, big / 2 - py
    canvas.alpha_composite(im, (int(round(ox)), int(round(oy))))
    rot = canvas.rotate(-deg, resample=Image.BICUBIC, center=(big / 2, big / 2))
    base.alpha_composite(rot, (int(round(cx - big / 2)), int(round(cy - big / 2))))


def round_mask(im):
    m = Image.new('L', im.size, 0)
    from PIL import ImageDraw
    ImageDraw.Draw(m).ellipse((0, 0, im.size[0] - 1, im.size[1] - 1), fill=255)
    out = Image.new('RGBA', im.size, (0, 0, 0, 0))
    out.paste(im, (0, 0), m)
    return out


# ---------------------------------------------------------------- brand: stylised pi
LOGO_COL = '#E6E6E3'


def pi_logo(cx, cy, scale=1.0, col=LOGO_COL):
    """Stylised π with calligraphic contrast: a swept crossbar that thins to the right, a hooked
    left leg and a straight right leg with a kicked-up foot. ~32 x 26 px at scale 1."""
    d = ('M-16.8,-3.2 C-16,-10.6 -10.4,-12.8 -4,-12.4 L16.6,-13.4 C17.4,-12.2 17.2,-10.8 16.4,-10.2 '
         'L-4,-8.6 C-9.4,-8.6 -13.2,-7.4 -16.8,-3.2 Z '
         'M-8.6,-9.4 L-3.6,-9.8 C-3.8,0 -5.6,7.4 -10.4,12.4 C-11.6,13.5 -14,12.6 -13.2,11 '
         'C-10,5.6 -8.6,-0.4 -8.6,-9.4 Z '
         'M4.4,-10.6 L9.2,-10.9 L9.2,6.4 C9.2,9.4 11.2,10.2 14.4,8.6 C15.1,9.4 15,10.4 14.4,11 '
         'C10.4,14.2 4.4,13.6 4.4,7.2 Z')
    # bold: the outline is stroked in the same silver, thickening every stroke of the glyph
    return (f'<path transform="translate({f(cx)} {f(cy)}) scale({scale})" d="{d}" fill="{col}" stroke="{col}" '
            f'stroke-width="1.7" stroke-linejoin="round"/>')



# ---------------------------------------------------------------- dial relief: background, gradients, shadows
def _bevel(fid, side=(1.3, 2.1), blur=1.1, scale=2.6, shadow=(2.6, 4.2), side_col='#3A3C3F', spec=0.55, shadow_op=0.95):
    sx, sy = side
    hx, hy = shadow
    return (f'<filter id="{fid}" x="-25%" y="-25%" width="160%" height="160%" color-interpolation-filters="sRGB">'
            f'<feGaussianBlur in="SourceAlpha" stdDeviation="{blur}" result="b"/>'
            f'<feSpecularLighting in="b" surfaceScale="{scale}" specularConstant="1.1" specularExponent="22" '
            f'lighting-color="#FFFFFF" result="spec"><feDistantLight azimuth="225" elevation="40"/></feSpecularLighting>'
            f'<feComposite in="spec" in2="SourceAlpha" operator="in" result="specIn"/>'
            f'<feDiffuseLighting in="b" surfaceScale="{scale}" diffuseConstant="1.26" lighting-color="#FFFFFF" '
            f'result="diff"><feDistantLight azimuth="225" elevation="52"/></feDiffuseLighting>'
            f'<feComposite in="SourceGraphic" in2="diff" operator="arithmetic" k1="1" result="lit"/>'
            f'<feComposite in="lit" in2="specIn" operator="arithmetic" k2="1" k3="{spec}" result="lit2"/>'
            f'<feComposite in="lit2" in2="SourceAlpha" operator="in" result="top"/>'
            # side wall: stacked offsets of the silhouette = visible thickness (light from upper left)
            f'<feOffset in="SourceAlpha" dx="{sx/2}" dy="{sy/2}" result="o1"/>'
            f'<feOffset in="SourceAlpha" dx="{sx}" dy="{sy}" result="o2"/>'
            f'<feMerge result="o"><feMergeNode in="o1"/><feMergeNode in="o2"/></feMerge>'
            f'<feFlood flood-color="{side_col}"/><feComposite in2="o" operator="in" result="side"/>'
            f'<feGaussianBlur in="SourceAlpha" stdDeviation="2.2" result="sb"/>'
            f'<feOffset in="sb" dx="{hx}" dy="{hy}" result="so"/>'
            f'<feFlood flood-color="#000" flood-opacity="{shadow_op}"/><feComposite in2="so" operator="in" result="shadow"/>'
            f'<feMerge><feMergeNode in="shadow"/><feMergeNode in="side"/><feMergeNode in="top"/></feMerge></filter>')


def dial_defs():
    g2 = lambda i_, a, b, v=False: (f'<linearGradient id="{i_}" x1="0" y1="0" x2="{0 if v else 1}" y2="{1 if v else 0}">'
                                    f'<stop offset="0" stop-color="{a}"/><stop offset="1" stop-color="{b}"/></linearGradient>')
    r2 = lambda i_, a, b: (f'<radialGradient id="{i_}" cx="0.35" cy="0.3" r="0.8"><stop offset="0" stop-color="{a}"/>'
                           f'<stop offset="1" stop-color="{b}"/></radialGradient>')
    bg, fr = T['bg'], T['frame']
    op = T['shadow_op']
    return (
        '<defs>'
        '<radialGradient id="dialBg" cx="233" cy="233" r="233" gradientUnits="userSpaceOnUse">'
        f'<stop offset="0" stop-color="{bg[0]}"/><stop offset="0.55" stop-color="{bg[1]}"/>'
        f'<stop offset="0.88" stop-color="{bg[2]}"/><stop offset="1" stop-color="{bg[3]}"/></radialGradient>'
        '<linearGradient id="gFrame" x1="0" y1="0" x2="1" y2="0">'
        + ''.join(f'<stop offset="{o}" stop-color="{c}"/>' for o, c in fr) + '</linearGradient>'
        + f'<linearGradient id="gRim" x1="0" y1="0" x2="0.6" y2="1"><stop offset="0" stop-color="{T["rim"][0]}"/>'
          f'<stop offset="0.5" stop-color="{T["rim"][1]}"/><stop offset="1" stop-color="{T["rim"][2]}"/></linearGradient>'
        + g2('gLume', *T['lumeg'], v=True) + g2('gPaint', *T['paint'], v=True)
        + r2('gDotFrame', *T['dotframe']) + r2('gDotLume', *T['doglume'])
        + g2('gFacetL', *T['facetL']) + g2('gFacetR', *T['facetR']) + ('<linearGradient id="gLogo" x1="0" y1="0" x2="0.25" y2="1">'
           f'<stop offset="0" stop-color="{T["logo"][0]}"/><stop offset="0.42" stop-color="{T["logo"][1]}"/>'
           f'<stop offset="0.58" stop-color="{T["logo"][2]}"/><stop offset="1" stop-color="{T["logo"][3]}"/></linearGradient>')
        + _bevel('bevel', side_col=T['side'], shadow_op=0.95 * op)
        + _bevel('bevelLume', side=(0.8, 1.3), blur=0.9, scale=1.8, shadow=(1.6, 2.6), side_col=T['paint_side'],
                 spec=0.35, shadow_op=0.95 * op)
        + _bevel('paintFlat', side=(0.5, 0.8), blur=0.6, scale=0.6, shadow=(1.0, 1.8), side_col=T['paint_side'],
                 spec=0.12, shadow_op=0.8 * op) +
        '<filter id="sh" x="-10%" y="-10%" width="120%" height="120%"><feDropShadow dx="1.4" dy="2.6" '
        f'stdDeviation="1.7" flood-color="#000" flood-opacity="{op}"/></filter>'
        '<filter id="shs" x="-10%" y="-10%" width="120%" height="120%"><feDropShadow dx="0.6" dy="1.2" '
        f'stdDeviation="0.8" flood-color="#000" flood-opacity="{0.9 * op}"/></filter>'
        '</defs>')


def dial_bg():
    return f'<circle cx="{C}" cy="{C}" r="{C}" fill="url(#dialBg)"/>'


def raised(body):
    """Applied metal parts: bevelled top, visible side wall and a cast shadow (light from upper left)."""
    return f'<g filter="url(#bevel)">{body}</g>'


def paint_flat(body):
    """Printed numerals: a hair of paint thickness and a soft shadow, no bevel."""
    return f'<g filter="url(#paintFlat)">{body}</g>'


def lume_paint(body):
    """Thick lume paint: lower relief than applied metal."""
    return f'<g filter="url(#bevelLume)">{body}</g>'


def printed(body):
    return f'<g filter="url(#shs)">{body}</g>'
