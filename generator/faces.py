"""The five dial designs. Every face returns a dict consumed by build.py.

Conventions
- `dial` is everything printed/applied on the dial except the 3 o'clock marker.
- `idx3` is the 3 o'clock marker; it is hidden when the date window is shown.
- Always-on uses the same dial (+ the 3 o'clock marker) and the same hour/minute hands.
- Outer tracks run to the very edge of the 466 px screen (r = 233).
- Applied parts carry gradients + a drop shadow, lit from the upper left; the dial is a radial
  black (slightly lifted centre, pure black edge) so the shadows read.
"""
from common import *
import hands as H

BRAND = 'RADIAN'


def minute_ticks(r1, r2, w=1.6, col=T['ink'], skip_hours=False, r1_5=None, w5=None, col5=None):
    s = ''
    for m in range(60):
        if m % 5 == 0:
            if skip_hours:
                continue
            s += radial_line(r1_5 or r1, r2, m * 6, w5 or w, col5 or col)
        else:
            s += radial_line(r1, r2, m * 6, w, col)
    return s


def applied_baton(r_in, r_out, deg, w, inset_px=2.4):
    return rot_group(deg, f'<rect x="{f(C - w/2)}" y="{f(C - r_out)}" width="{f(w)}" height="{f(r_out - r_in)}" fill="url(#gFrame)"/>'
                          f'<rect x="{f(C - w/2 + inset_px)}" y="{f(C - r_out + inset_px)}" width="{f(w - 2*inset_px)}" '
                          f'height="{f(r_out - r_in - 2*inset_px)}" fill="url(#gLume)" stroke="{T["hairline"]}" stroke-width="0.9"/>')


def applied_dot(r, deg, rad):
    x, y = pol(r, deg)
    return (dot(x, y, rad, 'url(#gDotFrame)')
            + f'<circle cx="{f(x)}" cy="{f(y)}" r="{f(rad - 2.8)}" fill="url(#gDotLume)" stroke="{T["hairline"]}" stroke-width="0.9"/>')


def applied_triangle(r_base, r_apex, half):
    pts = [(C - half, C - r_base), (C + half, C - r_base), (C, C - r_apex)]
    inner = [(C - half + 5, C - r_base + 2.5), (C + half - 5, C - r_base + 2.5), (C, C - r_apex - 5.2)]
    return poly(pts, 'url(#gFrame)') + poly(inner, 'url(#gLume)', stroke=T['hairline'], sw=0.9)


_BV = {}


def brand(r_logo, r_name, scale=1.0, name_size=15, spacing=3.2):
    """Logo + name (returned), and the two single variants (kept in _BV): the mark alone or the
    name alone, each about 40-45% larger and centred where the pair was."""
    mid = (r_logo + r_name) / 2
    _BV['logo'] = raised(pi_logo(C, C - mid, scale * 1.45, col='url(#gLogo)'))
    _BV['name'] = text(C, C - mid, BRAND, int(round((name_size + 1) * 1.45)), 'Barlow', 700, T.get('brand_ink', BRAND_INK['black']),
                       spacing=spacing * 1.4, shadow=False, grad=False)
    return (raised(pi_logo(C, C - r_logo, scale, col='url(#gLogo)'))
            + text(C, C - r_name, BRAND, name_size + 1, 'Barlow', 700, T.get('brand_ink', BRAND_INK['black']), spacing=spacing,
                    shadow=False, grad=False))


def wrap(dial):
    return dial_defs() + dial_bg() + dial


# ====================================================================== 1. Speedmaster-style chronograph
def speedmaster():
    SUB_R, SUB_D = 70, 103
    subs = {'left': (C - SUB_D, C), 'right': (C + SUB_D, C), 'bottom': (C, C + SUB_D)}
    d = ''
    # stepped dial: the 1/5-second track on the outer flange, running to the screen edge
    d += circle(212, T['step'], 1.2)
    trk = circle(224, T['ink'], 0.9)
    for i in range(300):
        deg = i * 1.2
        if i % 25 == 0:
            r1, w = 213, 2.4
        elif i % 5 == 0:
            r1, w = 218, 1.5
        else:
            r1, w = 225, 1.0
        trk += radial_line(r1, 234, deg, w, T['ink'])
    d += printed(trk)
    bat = ''.join(applied_baton(178 if h in (6, 9) else 166, 209, h * 30, 12) for h in range(12) if h != 3)
    # registers: concentric finish, recessed edge, their own scales
    reg = ''
    for key, (cx, cy) in subs.items():
        reg += circle(SUB_R, '#000', 0, cx, cy, fill=T['sub_fill'])
        for r in range(4, SUB_R, 3):
            reg += circle(r, T['sub_rings'], 1.1, cx, cy)
        reg += circle(SUB_R - 13, T['sub_inner'], 0.8, cx, cy)
        # recessed: the register sits under a hole in the main dial. The hole's upper-left lip casts a
        # soft shadow into it; its lower-right wall catches a sliver of light.
        op = 0.85 * T['shadow_op'] + (0.0 if T['shadow_op'] >= 1 else 0.05)
        reg += (f'<defs><clipPath id="hole_{key}"><circle cx="{f(cx)}" cy="{f(cy)}" r="{f(SUB_R)}"/></clipPath>'
                f'<filter id="holeBlur_{key}" x="-20%" y="-20%" width="140%" height="140%">'
                f'<feGaussianBlur stdDeviation="3.6"/></filter></defs>'
                f'<g clip-path="url(#hole_{key})"><circle cx="{f(cx + 4.5)}" cy="{f(cy + 6.5)}" r="{f(SUB_R + 9)}" '
                f'fill="none" stroke="#000" stroke-opacity="{op:.2f}" stroke-width="20" filter="url(#holeBlur_{key})"/></g>')
        # hole edge: dark where the lip overhangs (upper left), lit wall opposite (lower right)
        reg += circle(SUB_R - 0.6, '#000', 1.6, cx, cy).replace('/>', f' stroke-opacity="{0.7 * T["shadow_op"]:.2f}"/>')
        r_ = SUB_R - 1.4
        x0, y0 = pol(r_, 75, cx, cy)
        x1, y1 = pol(r_, 195, cx, cy)
        reg += (f'<path d="M{f(x0)},{f(y0)} A{f(r_)},{f(r_)} 0 0 1 {f(x1)},{f(y1)}" fill="none" '
                f'stroke="{T["sub_edge"]}" stroke-opacity="0.55" stroke-width="1.2" stroke-linecap="round"/>')
    d += reg
    sc = ''
    cx, cy = subs['left']
    for i in range(40):
        long_ = i % 10 == 0
        sc += radial_line(SUB_R - (12 if long_ else (8 if i % 2 == 0 else 5.5)), SUB_R - 2.4, i * 9, 2.0 if long_ else 1.1, T['ink'], 'butt', cx, cy)
    cx, cy = subs['right']          # steps: digital read-out only, decorative tick ring like the weather dial
    for i in range(48):
        long_ = i % 4 == 0
        sc += radial_line(SUB_R - (10 if long_ else 5.5), SUB_R - 2.4, i * 7.5, 1.8 if long_ else 1.0, T['ink'], 'butt', cx, cy)
    cx, cy = subs['bottom']
    for i in range(48):
        long_ = i % 4 == 0
        sc += radial_line(SUB_R - (10 if long_ else 5.5), SUB_R - 2.4, i * 7.5, 1.8 if long_ else 1.0, T['ink'], 'butt', cx, cy)
    d += printed(sc)
    cx, cy = subs['left']
    for v, deg in ((50, 90), (100, 180), (150, 270), (200, 0)):
        d += text(*pol(SUB_R - 21, deg, cx, cy), str(v), 20, 'Barlow Condensed', 600, T['ink'])
    d += text(cx, cy + 25, 'BPM', 13, 'Barlow', 600, T['ink2'], spacing=1.2, grad=False)
    cx, cy = subs['right']
    d += text(cx, cy - 24, 'STEPS', 14, 'Barlow', 600, T['ink2'], spacing=1.4, grad=False)
    d += raised(bat)
    br = brand(129, 95, 1.4)

    idx3 = dial_defs() + raised(applied_baton(178, 209, 90, 12))
    hands = {
        'hour': H.baton(134, 14.5, 12.5, 15, tail=16, lume_from=26, hub_r=9.5),
        'minute': H.baton(214, 12.5, 10.5, 15, tail=16, lume_from=30, hub_r=9.5),
        'second': H.sec_moonwatch(232),
    }
    return dict(slug='lunar69', name='lunar69', appId=1140473,
                dial=wrap(d), brand=dial_defs() + br, brand_logo=dial_defs() + _BV['logo'], brand_name=dial_defs() + _BV['name'], idx3=idx3, date_c=(C + 200, C), hands=hands,
                extras=dict(kind='chrono', subs=subs, sub_r=SUB_R, sub_hand=H.sub_hand(SUB_R - 8)))


# ====================================================================== 2. Explorer-style
def explorer():
    # minute track: fine minute hashes, bold hour bars (as on the original)
    trk = ''
    for m in range(60):
        if m % 5:
            trk += radial_line(222, 234, m * 6, 1.6, T['ink'])
        else:
            trk += rot_group(m * 6, f'<rect x="{f(C - 3)}" y="{f(C - 234)}" width="6" height="19" fill="{T['ink']}"/>')
    d = printed(trk)
    app = applied_triangle(208, 162, 21)
    app += ''.join(applied_baton(164, 208, h * 30, 15) for h in (1, 2, 4, 5, 7, 8, 10, 11))
    d += raised(app)

    def num(sym, deg):
        x, y = pol(184, deg)
        pth = glyph_path(sym, 'Montserrat', 700, 66, x, y)
        # polished outline around the numeral, a dark step, then the lume fill
        return raised(f'<path d="{pth}" fill="none" stroke="url(#gRim)" stroke-width="6" stroke-linejoin="round"/>'
                      f'<path d="{pth}" fill="url(#gLume)" stroke="{T["hairline"]}" stroke-width="1.2" '
                      f'stroke-linejoin="round"/>')
    d += num('6', 180) + num('9', 270)
    br = brand(127, 93, 1.35)
    hands = {
        'hour': H.mercedes(142, 100, 22, shaft_w=10, tip_w=15, hub_r=9.5),
        'minute': H.rolex_minute(214, 13.5, 10.5, 17),
        'second': H.sec_rolex(226, lume_dot=(186, 4.8)),
    }
    return dict(slug='summit53', name='summit53', weekday=True, appId=1140599,
                dial=wrap(d), brand=dial_defs() + br, brand_logo=dial_defs() + _BV['logo'], brand_name=dial_defs() + _BV['name'], idx3=dial_defs() + num('3', 90), date_c=(C + 176, C), date_size=(56, 50, 42), hands=hands, extras=None)


# ====================================================================== 3. Submariner-style (no bezel)
def submariner():
    d = printed(minute_ticks(222, 234, w=1.6, col=T['ink'], r1_5=219, w5=3.0))
    app = applied_triangle(217, 155, 28)
    app += ''.join(applied_dot(192, h * 30, 20) for h in (1, 2, 4, 5, 7, 8, 10, 11))
    app += ''.join(applied_baton(152, 217, h * 30, 18) for h in (6, 9))
    d += raised(app)
    br = brand(117, 83, 1.4)
    hands = {
        'hour': H.mercedes(152, 106, 26, shaft_w=11, tip_w=17, hub_r=10.5),
        'minute': H.baton(222, 16, 14, 20, tail=12, lume_from=32, hub_r=10.5),
        'second': H.sec_rolex(226, lolly=(186, 10)),
    }
    return dict(slug='reef53', name='reef53', weekday=True, appId=1140600,
                dial=wrap(d), brand=dial_defs() + br, brand_logo=dial_defs() + _BV['logo'], brand_name=dial_defs() + _BV['name'], idx3=dial_defs() + raised(applied_baton(152, 217, 90, 18)),
                date_c=(C + 176, C), date_size=(56, 50, 42), hands=hands, extras=None)


# ====================================================================== 4. Datejust-style
def datejust():
    # outer chapter: minute numerals instead of hash marks
    ch = circle(210, T['chapter'], 1.0)
    for m in range(1, 60):
        if m % 5:
            ch += dot(*pol(222, m * 6), 1.3, T['chapter_dot'])
    d = printed(ch)
    for m in range(5, 61, 5):
        d += text(*pol(221.5, m * 6), str(m), 19, 'Barlow Semi Condensed', 600, T['ink1'])

    def facet(deg, w=18, r_in=166, r_out=208, dx=0):
        g = (f'<rect x="{f(C - w/2 + dx)}" y="{f(C - r_out)}" width="{f(w/2)}" height="{f(r_out - r_in)}" fill="url(#gFacetL)"/>'
             f'<rect x="{f(C + dx)}" y="{f(C - r_out)}" width="{f(w/2)}" height="{f(r_out - r_in)}" fill="url(#gFacetR)"/>')
        return rot_group(deg, g)
    app = facet(0, w=13, dx=-9) + facet(0, w=13, dx=9) + ''.join(facet(h * 30) for h in range(1, 12) if h != 3)
    d += raised(app)
    br = brand(137, 103, 1.35)
    hands = {
        'hour': H.baton(136, 12.5, 10.5, 13, tail=12, lume_from=34, faceted=True, hub_r=8),
        'minute': H.baton(214, 10.5, 8.5, 13, tail=12, lume_from=40, faceted=True, hub_r=8),
        'second': H.sec_datejust(226),
    }
    idx3 = dial_defs() + raised(facet(90))
    return dict(slug='midnight45', name='midnight45', weekday=True, appId=1140601,
                dial=wrap(d), brand=dial_defs() + br, brand_logo=dial_defs() + _BV['logo'], brand_name=dial_defs() + _BV['name'], idx3=idx3, date_c=(C + 177, C), date_size=(56, 50, 42), hands=hands, extras=None)


# ====================================================================== 5. Khaki Field-style
def field():
    # outer chapter: railroad minute track with small 5-minute numerals set into it
    trk = ''
    for m in range(60):
        if m % 5:
            trk += radial_line(214, 234, m * 6, 1.4, T['ink'])
    d = printed(trk)
    for m in range(5, 61, 5):
        d += text(*pol(221.5, m * 6), str(m), 20, 'Barlow Semi Condensed', 600, T['ink'], cap=0.70)
    def num(h):
        x, y = pol(173, h * 30)
        # printed field numerals: plain '1', tight double digits, slightly squat figures, low relief
        pth = glyph_path(str(h), "Archivo", 700, 66, x, y, spacing=-3, plain_one=True, yscale=0.88)
        return paint_flat(f'<path d="{pth}" fill="url(#gPaint)"/>')
    for h in range(1, 13):
        if h != 3:
            d += num(h)
    # inner ring: 24-hour numerals (13-24), small, tucked just inside the main hours
    for h in range(1, 13):
        if h != 3:
            d += text(*pol(128, h * 30), str(h + 12), 21, 'Barlow Semi Condensed', 600, T['ink1'], cap=0.70)
    idx15 = dial_defs() + text(*pol(128, 90), '15', 21, 'Barlow Semi Condensed', 600, T['ink1'], cap=0.70)
    br = brand(79, 51, 1.2, name_size=15, spacing=3.0)
    hands = {
        'hour': H.sword_syringe(136, 17, waist=0.34, hub_r=8.5),
        'minute': H.sword_syringe(208, 14, waist=0.36, hub_r=8.5),
        'second': H.sec_field(224),
    }
    idx3 = dial_defs() + num(3)
    return dict(idx15=idx15, slug='infantry42', name='infantry42', weekday=True, appId=1140602,
                dial=wrap(d), brand=dial_defs() + br, brand_logo=dial_defs() + _BV['logo'], brand_name=dial_defs() + _BV['name'], idx3=idx3, date_c=(C + 173, C), date_size=(56, 50, 42), hands=hands, extras=None)


FACES = [speedmaster, explorer, submariner, datejust, field]
