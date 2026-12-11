"""Hand shapes. All drawn pointing to 12 with the pivot at (0,0); y grows downward."""
from common import Hand, poly, f, T

DARK = '#2B2B2B'


def hub(r, col=None, inner=None):
    col = col or T['hand_frame']
    s = f'<circle cx="0" cy="0" r="{f(r)}" fill="{col}"/>'
    if inner:
        s += f'<circle cx="0" cy="0" r="{f(r * 0.38)}" fill="{inner}"/>'
    return s


def inset(pts, d):
    """Crude polygon inset towards the x=0 axis / inner area (works for our convex, symmetric shapes)."""
    cx = sum(p[0] for p in pts) / len(pts)
    cy = sum(p[1] for p in pts) / len(pts)
    out = []
    for x, y in pts:
        vx, vy = cx - x, cy - y
        n = (vx * vx + vy * vy) ** 0.5 or 1
        out.append((x + vx / n * d, y + vy / n * d))
    return out


# ---------------------------------------------------------------- baton (Speedmaster / Datejust)
def baton(length, w0, w1, tip, tail=14, lume_from=None, frame=None, lume=None, faceted=False, hub_r=None,
          border=3.2):
    """Straight tapering baton with a pointed tip and a lume channel set in a thick polished surround.
    The surround is two-tone along its ridge (lit left half, shaded right half)."""
    frame = frame or T['hand_frame']
    lit = T['hand_frame_lit']
    lume = lume or T['lume']
    pts = [(-w0 / 2, tail), (-w1 / 2, -(length - tip)), (0, -length), (w1 / 2, -(length - tip)), (w0 / 2, tail)]
    body = poly(pts, frame)
    # lit half of the polished surround
    body += poly([(-w0 / 2, tail), (-w1 / 2, -(length - tip)), (0, -length), (0, tail)], lit)
    if faceted:   # darker right half suggests a ridge catching light
        body += poly([(0, tail), (0, -length), (w1 / 2, -(length - tip)), (w0 / 2, tail)], T['hand_facet'])
    if lume_from is not None:
        lf = lume_from
        lw0 = w0 - 2 * border - (w0 - w1) * (lf + tail) / (length + tail)
        lw1 = w1 - 2 * border
        top = length - tip + border * 0.5
        lp = [(-lw0 / 2, -lf), (-lw1 / 2, -top), (0, -(top + tip * 0.4)), (lw1 / 2, -top), (lw0 / 2, -lf)]
        body += poly(lp, lume, stroke=T['hairline'], sw=0.9)
    body += hub(hub_r or max(w0 * 0.75, 6), frame)
    hw = max(w0, w1) / 2 + 1
    return Hand(body, max(hw, hub_r or 7) + 1, length, max(tail, hub_r or 7) + 1)


def needle(length, w, tail, counter='bar', col=None, tip_lume=None, lolly=None, hub_r=5.5, tail_w=None,
           tip_col=None):
    col = col or T['sec']
    """Thin seconds hand. counter: 'bar' | 'disc' | 'diamond' | 'ring'."""
    tw = tail_w or w * 1.6
    tb = {'disc': tail - tw, 'ring': tail - tw, 'diamond': tail * 0.4}.get(counter, 0)
    body = poly([(-w / 2, tb), (-w * 0.38, -length), (w * 0.38, -length), (w / 2, tb)], col)
    hw = 6
    if counter == 'bar':
        body += poly([(-tw / 2, 0), (-tw / 2, tail), (tw / 2, tail), (tw / 2, 0)], col)
    elif counter == 'disc':
        r = tw
        body += f'<circle cx="0" cy="{f(tail - r)}" r="{f(r)}" fill="{col}"/>'
        hw = max(hw, r)
    elif counter == 'ring':
        r = tw
        body += f'<circle cx="0" cy="{f(tail - r)}" r="{f(r - 1.4)}" fill="none" stroke="{col}" stroke-width="2.8"/>'
        body += poly([(-w / 2, 0), (-w / 2, tail - 2 * r + 2), (w / 2, tail - 2 * r + 2), (w / 2, 0)], col)
        hw = max(hw, r)
    elif counter == 'diamond':
        body += poly([(0, tail * 0.25), (-tw, tail * 0.62), (0, tail), (tw, tail * 0.62)], col)
        hw = max(hw, tw)
    if lolly:   # (radius_from_pivot, r) lume disc with frame
        rr, r = lolly
        body += f'<circle cx="0" cy="{f(-rr)}" r="{f(r)}" fill="{col}"/>'
        body += f'<circle cx="0" cy="{f(-rr)}" r="{f(r - 1.8)}" fill="{T['lume']}"/>'
        hw = max(hw, r)
    if tip_lume:   # (length, half-width) arrow tip
        L, a = tip_lume
        body += poly([(0, -length - 2), (-a, -length + L), (a, -length + L)], tip_col or col)
        body += poly([(0, -length + 1.5), (-a + 1.6, -length + L - 1.2), (a - 1.6, -length + L - 1.2)], T['lume']) if not tip_col else ''
        hw = max(hw, a)
    body += hub(hub_r, col)
    return Hand(body, hw + 1, length + 2, tail + 1)


# ---------------------------------------------------------------- Rolex "Mercedes" hour hand
def mercedes(length, ring_at, ring_r, shaft_w=6.5, tip_w=10, frame=None, lume=None, hub_r=8):
    frame = frame or T['hand_frame']
    lume = lume or T['lume']
    R = ring_r
    body = ''
    # shaft from pivot to ring
    body += poly([(-shaft_w / 2, 10), (-shaft_w / 2, -ring_at), (shaft_w / 2, -ring_at), (shaft_w / 2, 10)], frame)
    # pointed tip above the ring (a short lumed spear)
    t0 = ring_at + R - 2
    tip = [(-tip_w / 2, -t0), (-tip_w / 2, -(length - 9)), (0, -length), (tip_w / 2, -(length - 9)), (tip_w / 2, -t0)]
    body += poly(tip, frame)
    body += poly([(-tip_w / 2, -t0), (-tip_w / 2, -(length - 9)), (0, -length), (0, -t0)], T['hand_frame_lit'])
    body += poly([(-tip_w / 2 + 3.2, -(t0 + 2)), (-tip_w / 2 + 3.2, -(length - 9)), (0, -(length - 5.5)),
                  (tip_w / 2 - 3.2, -(length - 9)), (tip_w / 2 - 3.2, -(t0 + 2))], lume, stroke=T['hairline'], sw=0.9)
    # ring with lume and the three-spoke star
    cy = -ring_at
    body += f'<circle cx="0" cy="{f(cy)}" r="{f(R)}" fill="{frame}"/>'
    body += (f'<path d="M0,{f(cy - R)} A{f(R)},{f(R)} 0 0 0 0,{f(cy + R)} Z" fill="{T["hand_frame_lit"]}"/>')
    body += (f'<circle cx="0" cy="{f(cy)}" r="{f(R - 3.4)}" fill="{lume}" stroke="{T["hairline"]}" '
             f'stroke-width="0.9"/>')
    import math
    for a in (180, 60, -60):          # spokes: down to the shaft and two up-and-out
        x = (R - 1) * math.sin(math.radians(a))
        y = -(R - 1) * math.cos(math.radians(a))
        body += (f'<line x1="0" y1="{f(cy)}" x2="{f(x)}" y2="{f(cy + y)}" stroke="{frame}" '
                 f'stroke-width="3.2" stroke-linecap="butt"/>')
    body += f'<circle cx="0" cy="{f(cy)}" r="2.8" fill="{frame}"/>'
    # lume on the shaft
    body += poly([(-shaft_w / 2, 10), (-shaft_w / 2, -ring_at), (0, -ring_at), (0, 10)], T['hand_frame_lit'])
    body += poly([(-shaft_w / 2 + 2.6, -22), (-shaft_w / 2 + 2.6, -(ring_at - R + 1)),
                  (shaft_w / 2 - 2.6, -(ring_at - R + 1)), (shaft_w / 2 - 2.6, -22)], lume,
                 stroke=T['hairline'], sw=0.8) if ring_at - R > 30 else ''
    body += hub(hub_r, frame)
    return Hand(body, max(R, tip_w / 2, hub_r) + 1, length, 11)


def rolex_minute(length, w0=9.5, w1=7.5, tip=14, frame=None, lume=None):
    frame = frame or T['hand_frame']
    lume = lume or T['lume']
    return baton(length, w0, w1, tip, tail=12, lume_from=28, frame=frame, lume=lume, hub_r=8)


# ---------------------------------------------------------------- Hamilton sword/syringe hybrid
def sword_syringe(length, w, frame=None, lume=None, tail=14, waist=0.42, hub_r=7.5):
    """Narrow stem that widens into a long lozenge (sword) and ends in a fine syringe point."""
    frame = frame or T['hand_frame']
    lume = lume or T['lume']
    stem = w * 0.32
    a = length * waist          # where the lozenge starts
    b = length * 0.80           # widest point
    c = length * 0.93           # end of lozenge / start of needle
    pts = [(-stem, tail), (-stem, -a), (-w / 2, -b), (-stem * 0.9, -c), (-1.2, -c - 2), (0, -length),
           (1.2, -c - 2), (stem * 0.9, -c), (w / 2, -b), (stem, -a), (stem, tail)]
    body = poly(pts, frame)
    lp = [(-stem + 1.6, -a - 6), (-w / 2 + 2.3, -b), (-stem * 0.9 + 1.4, -c + 2.5),
          (stem * 0.9 - 1.4, -c + 2.5), (w / 2 - 2.3, -b), (stem - 1.6, -a - 6)]
    body += poly(lp, lume)
    body += hub(hub_r, frame)
    return Hand(body, max(w / 2, hub_r) + 1, length, tail + 1)


# ---------------------------------------------------------------- seconds hands (one per face)
PIN = '#3A3A3A'


def _pin_hub(r, col):
    return (f'<circle cx="0" cy="0" r="{f(r)}" fill="{col}"/>'
            f'<circle cx="0" cy="0" r="{f(r - 1.6)}" fill="none" stroke="{T['pin_ring']}" stroke-width="0.8"/>'
            f'<circle cx="0" cy="0" r="1.7" fill="{PIN}"/>')


def _taper(length, w0, w1, y0=0):
    return poly([(-w0 / 2, y0), (-w1 / 2, -length + 3), (0, -length), (w1 / 2, -length + 3), (w0 / 2, y0)], '')


def sec_moonwatch(length=222, tail=48, col=None):
    """Chronograph-style seconds: hair-fine tapered needle, long slender tail ending in an
    elongated lume lozenge, polished hub with a dark pinion."""
    col = col or T['sec']
    b = poly([(-1.5, 6), (-0.55, -length + 2), (0, -length), (0.55, -length + 2), (1.5, 6)], col)
    b += poly([(-1.6, 0), (-1.2, tail - 22), (1.2, tail - 22), (1.6, 0)], col)
    # lozenge counterweight with lume window
    y0, y1 = tail - 26, tail
    b += f'<path d="M0,{f(y0)} C4.4,{f(y0+6)} 4.4,{f(y1-6)} 0,{f(y1)} C-4.4,{f(y1-6)} -4.4,{f(y0+6)} 0,{f(y0)} Z" fill="{col}"/>'
    b += f'<path d="M0,{f(y0+4)} C2.4,{f(y0+8)} 2.4,{f(y1-8)} 0,{f(y1-4)} C-2.4,{f(y1-8)} -2.4,{f(y0+8)} 0,{f(y0+4)} Z" fill="{T['lume']}" stroke="{T['pin_ring']}" stroke-width="0.5"/>'
    b += _pin_hub(6.2, col)
    return Hand(b, 7, length, tail + 1)


def sec_rolex(length, tail=46, col=None, lume_dot=None, lolly=None):
    """Rolex-style seconds: tapered needle, round counterweight with a turned ring, and either a
    small lume pip (Explorer) or the large framed lollipop (Submariner)."""
    col = col or T['sec']
    b = poly([(-1.7, tail - 10), (-0.7, -length + 2), (0, -length), (0.7, -length + 2), (1.7, tail - 10)], col)
    r = 6.4
    cy = tail - r
    b += f'<circle cx="0" cy="{f(cy)}" r="{f(r)}" fill="{col}"/>'
    b += f'<circle cx="0" cy="{f(cy)}" r="{f(r - 2.2)}" fill="none" stroke="{T['pin_ring']}" stroke-width="1"/>'
    hw = r
    if lume_dot:
        rr, rad = lume_dot
        b += f'<circle cx="0" cy="{f(-rr)}" r="{f(rad)}" fill="{col}"/><circle cx="0" cy="{f(-rr)}" r="{f(rad - 1.4)}" fill="{T['lume']}"/>'
        hw = max(hw, rad)
    if lolly:
        rr, rad = lolly
        b += f'<circle cx="0" cy="{f(-rr)}" r="{f(rad)}" fill="{col}"/>'
        b += f'<circle cx="0" cy="{f(-rr)}" r="{f(rad - 2)}" fill="{T['lume']}"/>'
        b += f'<circle cx="0" cy="{f(-rr)}" r="{f(rad - 2)}" fill="none" stroke="#C9C9C4" stroke-width="0.6"/>'
        hw = max(hw, rad)
    b += _pin_hub(6.0, col)
    return Hand(b, hw + 1, length, tail + 1)


def sec_datejust(length=214, tail=40, col=None):
    """Slim polished needle with a small round counterweight; a darker right half gives the facet."""
    col = col or T['sec']
    b = poly([(-1.5, tail - 8), (-0.5, -length + 2), (0, -length), (0.5, -length + 2), (1.5, tail - 8)], col)
    b += poly([(0, tail - 8), (0, -length), (0.5, -length + 2), (1.5, tail - 8)], T['sec_facet'])
    b += f'<circle cx="0" cy="{f(tail - 5)}" r="5" fill="{col}"/><path d="M0,{f(tail-10)} A5,5 0 0 1 0,{f(tail)} Z" fill="#A7A9AC"/>'
    b += _pin_hub(5.4, col)
    return Hand(b, 6, length, tail + 1)


RED = '#D8352A'


def sec_field(length=208, tail=54, col=None):
    """Field seconds: white needle, red arrow tip with a lume heart, lollipop-ring tail."""
    col = col or T['sec']
    red_from = 40                                   # last 40 px are red
    b = poly([(-1.7, 0), (-1.1, -(length - red_from)), (1.1, -(length - red_from)), (1.7, 0)], col)
    b += poly([(-1.1, -(length - red_from)), (-0.9, -(length - 16)), (0.9, -(length - 16)), (1.1, -(length - red_from))], RED)
    b += poly([(0, -length - 1), (-5.6, -length + 17), (5.6, -length + 17)], RED)
    b += poly([(0, -length + 4.5), (-2.6, -length + 14.5), (2.6, -length + 14.5)], T['lume'])
    r = 8.5
    b += poly([(-1.7, 0), (-1.7, tail - 2 * r + 2), (1.7, tail - 2 * r + 2), (1.7, 0)], col)
    b += f'<circle cx="0" cy="{f(tail - r)}" r="{f(r - 1.5)}" fill="none" stroke="{col}" stroke-width="3"/>'
    b += _pin_hub(5.6, col)
    return Hand(b, r + 1, length + 1, tail + 1)


def sub_hand(length, col=None):
    """Register hand for the chronograph: slim baton with a short tail and polished cap."""
    col = col or T['sec']
    b = poly([(-1.6, 10), (-1.1, -length + 2), (0, -length), (1.1, -length + 2), (1.6, 10)], col)
    return Hand(b, 3, length, 11)
