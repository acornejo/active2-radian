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
                          f'height="{f(r_out - r_in - 2*inset_px)}" fill="url(#gLume)"/>')


def applied_dot(r, deg, rad):
    x, y = pol(r, deg)
    return dot(x, y, rad, 'url(#gDotFrame)') + dot(x, y, rad - 2.6, 'url(#gDotLume)')


def applied_triangle(r_base, r_apex, half):
    pts = [(C - half, C - r_base), (C + half, C - r_base), (C, C - r_apex)]
    inner = [(C - half + 5, C - r_base + 2.5), (C + half - 5, C - r_base + 2.5), (C, C - r_apex - 5.2)]
    return poly(pts, 'url(#gFrame)') + poly(inner, 'url(#gLume)')


def brand(r_logo, r_name, scale=1.0, name_size=15, spacing=3.2):
    return (raised(pi_logo(C, C - r_logo, scale, col='url(#gLogo)'))
            + text(C, C - r_name, BRAND, name_size + 1, 'Barlow', 700, T['ink1'], spacing=spacing))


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
        reg += circle(SUB_R, T['sub_edge'], 1.1, cx, cy)
        reg += circle(SUB_R - 13, T['sub_inner'], 0.8, cx, cy)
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
        'hour': H.baton(134, 13, 11, 14, tail=16, lume_from=26, hub_r=9.5),
        'minute': H.baton(214, 11, 9, 14, tail=16, lume_from=30, hub_r=9.5),
        'second': H.sec_moonwatch(232),
    }
    return dict(slug='moonwatch', name='Moonwatch', appId=1090001,
                dial=wrap(d), brand=dial_defs() + br, idx3=idx3, date_c=(C + 200, C), hands=hands,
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
        return raised(f'<path d="{pth}" fill="url(#gLume)" stroke="url(#gFrame)" stroke-width="5" '
                      f'stroke-linejoin="round" paint-order="stroke"/>')
    d += num('6', 180) + num('9', 270)
    br = brand(127, 93, 1.35)
    hands = {
        'hour': H.mercedes(142, 100, 21.5, shaft_w=8.5, tip_w=13.5, hub_r=9.5),
        'minute': H.rolex_minute(214, 12, 9, 16),
        'second': H.sec_rolex(226, lume_dot=(186, 4.8)),
    }
    return dict(slug='explorer', name='Explorer', appId=1090002,
                dial=wrap(d), brand=dial_defs() + br, idx3=dial_defs() + num('3', 90), date_c=(C + 186, C), hands=hands, extras=None)


# ====================================================================== 3. Submariner-style (no bezel)
def submariner():
    d = printed(minute_ticks(222, 234, w=1.6, col=T['ink'], r1_5=219, w5=3.0))
    app = applied_triangle(217, 155, 28)
    app += ''.join(applied_dot(192, h * 30, 20) for h in (1, 2, 4, 5, 7, 8, 10, 11))
    app += ''.join(applied_baton(152, 217, h * 30, 18) for h in (6, 9))
    d += raised(app)
    br = brand(117, 83, 1.4)
    hands = {
        'hour': H.mercedes(152, 106, 26, shaft_w=9.5, tip_w=16, hub_r=10.5),
        'minute': H.baton(222, 16, 14, 20, tail=12, lume_from=32, hub_r=10.5),
        'second': H.sec_rolex(226, lolly=(186, 10)),
    }
    return dict(slug='submariner', name='Submariner', appId=1090003,
                dial=wrap(d), brand=dial_defs() + br, idx3=dial_defs() + raised(applied_baton(152, 217, 90, 18)),
                date_c=(C + 186, C), hands=hands, extras=None)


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
        'hour': H.baton(136, 11, 9, 12, tail=12, lume_from=34, faceted=True, hub_r=8),
        'minute': H.baton(214, 9, 7, 12, tail=12, lume_from=40, faceted=True, hub_r=8),
        'second': H.sec_datejust(226),
    }
    idx3 = dial_defs() + raised(facet(90))
    return dict(slug='datejust', name='Datejust', appId=1090004,
                dial=wrap(d), brand=dial_defs() + br, idx3=idx3, date_c=(C + 182, C), hands=hands, extras=None)


# ====================================================================== 5. Khaki Field-style
def field():
    trk = circle(217, T['ink'], 1.4) + minute_ticks(217, 234, w=1.4, col=T['ink'], skip_hours=True)
    d = printed(trk)
    tri = lambda deg: rot_group(deg, poly([(C - 8, C - 234), (C + 8, C - 234), (C, C - 217)], 'url(#gPaint)'))
    d += lume_paint(''.join(tri(h * 30) for h in range(12) if h != 3))
    def num(h):
        x, y = pol(173, h * 30)
        # printed field numerals: plain '1', tight double digits, slightly squat figures, low relief
        pth = glyph_path(str(h), "Archivo", 700, 66, x, y, spacing=-3, plain_one=True, yscale=0.88)
        return paint_flat(f'<path d="{pth}" fill="url(#gPaint)"/>')
    for h in range(1, 13):
        if h != 3:
            d += num(h)
    # inner ring: 5-minute counters replacing the 13-24 military hours - large and easy to read
    for m in range(5, 61, 5):
        d += text(*pol(114, m * 6), str(m), 30, 'Barlow Semi Condensed', 600, T['ink1'], cap=0.70)
    br = brand(79, 51, 1.2, name_size=15, spacing=3.0)
    hands = {
        'hour': H.sword_syringe(136, 17, waist=0.34, hub_r=8.5),
        'minute': H.sword_syringe(208, 14, waist=0.36, hub_r=8.5),
        'second': H.sec_field(224),
    }
    idx3 = dial_defs() + num(3) + lume_paint(tri(90))
    return dict(slug='field', name='Field', appId=1090005,
                dial=wrap(d), brand=dial_defs() + br, idx3=idx3, date_c=(C + 182, C), hands=hands, extras=None)


FACES = [speedmaster, explorer, submariner, datejust, field]
