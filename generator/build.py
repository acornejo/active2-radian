import math
"""Generate assets, Zepp OS projects and preview images for all faces."""
import json, os, shutil, sys
from PIL import Image
from common import *
import realism as RL
import common as CM
import textures as TX
import faces as FACES
import hands as H

OUT = '/home/claude/wf/out'
PREV = '/home/claude/wf/previews'
TARGET = 'active-2'
DEVICE_SOURCES = [8913152, 8913153, 8913155, 8913159, 10092800, 10092801, 10092803, 10092807]


def crop_layer(body, path):
    """Render a full-screen layer, trim to content, return top-left."""
    tmp = path + '.full.png'
    render(svg_doc(S, S, body), tmp, S, S)
    im = Image.open(tmp).convert('RGBA')
    bb = im.getbbox()
    os.unlink(tmp)
    x0, y0, x1, y1 = bb
    x0, y0 = max(0, x0 - 1), max(0, y0 - 1)
    x1, y1 = min(S, x1 + 1), min(S, y1 + 1)
    im.crop((x0, y0, x1, y1)).save(path)
    return {'x': x0, 'y': y0, 'path': path}


def compose(face, A, cfg, t=(10, 9, 36), date_on=True, aod=False, day=8, data=None, logo_on=True, logo_style='logo', texture=None, week=False, wday=2):
    base = Image.new('RGBA', (S, S), (0, 0, 0, 255))
    if aod:   # always-on: pure black, hour + minute hands only, black centre disc
        hset = cfg['handsAod']
        hh, mm, _ = t
        paste_hand(base, {'path': f'{A}/hands_aod/hour.png', **hset['hour']}, C, C, ((hh % 12) + mm / 60) * 30)
        paste_hand(base, {'path': f'{A}/hands_aod/minute.png', **hset['minute']}, C, C, mm * 6)
        k = cfg['aodCap']
        paste(base, os.path.join(os.path.dirname(A), 'aod_cap.png'), k['x'], k['y'])
        return round_mask(base)
    paste(base, f'{A}/bg.png', 0, 0)
    if texture:
        paste(base, os.path.join(os.path.dirname(A), 'textures', f'{texture}.png'), 0, 0)
    if logo_on:
        fn = {'logo': 'logo.png', 'logoMark': 'logo_mark.png', 'logoName': 'logo_name.png'}[logo_style]
        paste(base, f'{A}/{fn}', cfg[logo_style]['x'], cfg[logo_style]['y'])
    if aod:
        pass
    elif date_on and week and 'week' in cfg:
        W = cfg['week']
        paste(base, f'{A}/date/frame_week.png', W['frameX'], W['frameY'])
        paste(base, f'{A}/date/wk/{wday}.png', W['x'], W['y'])
        draw_date_text(base, cfg['date'], day)
    elif date_on:
        paste(base, f'{A}/date/frame.png', cfg['date']['frameX'], cfg['date']['frameY'])
        draw_date_text(base, cfg['date'], day)
    else:
        paste(base, f'{A}/idx3.png', cfg['idx3']['x'], cfg['idx3']['y'])
    if 'idx15' in cfg and not (date_on and week):
        paste(base, f'{A}/idx15.png', cfg['idx15']['x'], cfg['idx15']['y'])
    hh, mm, ss = t
    if face['extras'] and not aod:
        K = cfg['chrono']
        data = data or {'bpm': 86, 'steps': 8670, 'wx': 3, 'temp': 22}
        w = K['weather']
        paste(base, f'{A}/weather/{data["wx"]}.png', w['iconX'], w['iconY'])
        def digits_img(s, x, y, width, unit=False, folder='d'):
            ims = [Image.open(f'{A}/sub/{folder}/{"minus" if c == "-" else c}.png') for c in s]
            if unit:
                ims.append(Image.open(f'{A}/sub/{folder}/deg.png'))
            tw = sum(i.size[0] for i in ims)
            cx = x + (width - tw) / 2
            for i in ims:
                base.alpha_composite(i.convert('RGBA'), (int(cx), int(y)))
                cx += i.size[0]
        digits_img(str(data['temp']), w['tempX'], w['tempY'], w['tempW'], unit=True)
        digits_img(str(data['bpm']), K['heart']['textX'], K['heart']['textY'], K['heart']['textW'])
        digits_img(str(data['steps']), K['steps']['textX'], K['steps']['textY'], K['steps']['textW'], folder='dl')
        sh = {'path': f'{A}/sub/hand.png', 'posX': K['subHand']['posX'], 'posY': K['subHand']['posY']}
        hang = min(data['bpm'], K['heart']['max']) / K['heart']['max'] * 360
        if K.get('subShadow'):
            ss_ = K['subShadow']
            paste_hand(base, {'path': f'{A}/sub/hand_shadow.png', 'posX': ss_['posX'], 'posY': ss_['posY']},
                       K['heart']['x'] + ss_['dx'], K['heart']['y'] + ss_['dy'], hang)
        paste_hand(base, sh, K['heart']['x'], K['heart']['y'], hang)
        paste(base, f'{A}/sub/cap.png', K['heart']['capX'], K['heart']['capY'])
    hd = 'hands'
    hset = cfg['handsAod'] if aod else cfg['hands']
    h_deg = ((hh % 12) + mm / 60) * 30
    m_deg = (mm + (0 if aod else ss / 60)) * 6
    if 'shadows' in cfg:
        for k, deg in (('hour', h_deg), ('minute', m_deg), ('second', ss * 6)):
            if aod and k == 'second':
                continue
            sd = cfg['shadows'][k]
            paste_hand(base, {'path': f'{A}/shadows/{k}.png', 'posX': sd['posX'], 'posY': sd['posY']},
                       C + sd['dx'], C + sd['dy'], deg)
    paste_hand(base, {'path': f'{A}/{hd}/hour.png', **hset['hour']}, C, C, h_deg)
    paste_hand(base, {'path': f'{A}/{hd}/minute.png', **hset['minute']}, C, C, m_deg)
    if not aod:
        paste_hand(base, {'path': f'{A}/{hd}/second.png', **hset['second']}, C, C, ss * 6)
        g = os.path.join(os.path.dirname(A), 'glare.png')
        if os.path.exists(g):
            paste(base, g, 0, 0)
    return round_mask(base)


AOD_THEME = {'black': 'black', 'blue': 'black', 'green': 'black', 'white': 'black'}   # always-on: one look for all


DATE_FONT_FILE = os.path.expanduser('~/.fonts/BarlowSemiCondensed-600.ttf')
DATE_TEXT_SIZE = 32


def date_text_box(cx, cy):
    """TEXT widget box for the day number. The watch centres the font's line box vertically
    (align_v CENTER_V); shift the box so the digits' cap height lands on the window centre."""
    from fontTools.ttLib import TTFont
    ft = TTFont(DATE_FONT_FILE)
    upm = ft['head'].unitsPerEm
    sc = CM.DATE_TEXT_SIZE / upm
    asc, desc = ft['hhea'].ascent * sc, -ft['hhea'].descent * sc
    cap = ft['OS/2'].sCapHeight * sc
    w, h = CM.DATE_W - 8, int(round(asc + desc)) + 2
    top = cy - ((h - (asc + desc)) / 2 + asc - cap / 2)
    return {'textX': int(round(cx - w / 2)), 'textY': int(round(top)), 'textW': w, 'textH': h,
            'size': CM.DATE_TEXT_SIZE, 'color': int(T['date_ink'].lstrip('#'), 16),
            '_baseline': top + (h - (asc + desc)) / 2 + asc, '_cx': cx}


def draw_date_text(base, d, day):
    """Preview stand-in for the on-watch TEXT widget (same font, size, colour and centring)."""
    from PIL import ImageDraw, ImageFont
    fnt = ImageFont.truetype(DATE_FONT_FILE, d['size'])
    col = '#%06X' % d['color']
    ImageDraw.Draw(base).text((d['_cx'], d['_baseline']), str(day), font=fnt, fill=col, anchor='ms')


def build_theme(fn, A, theme):
    """Render every themed asset for one colour into A (= assets/<target>/<theme>)."""
    set_theme(theme)
    if theme == 'black' and RL.on(fn()['slug']):
        T.update(RL.BLACK_TEXTURED)
    face = fn()
    os.makedirs(A)
    cfg = {}
    if RL.on(face['slug']):
        marks = face['dial'].replace(dial_bg(), '', 1)
        render(svg_doc(S, S, screen_clip(marks)), f'{A}/_marks.png', S, S)
        RL.compose_dial(theme, f'{A}/_marks.png', f'{A}/bg.png', f'{A}/_tmp.png', face['slug'])
        if theme == 'black':   # bare-dial mask for the texture overlays (same shapes in every colour)
            import numpy as np
            al = np.asarray(Image.open(f'{A}/_marks.png').convert('RGBA'))[..., 3].astype(np.float32) / 255
            np.save(f'{A}/../_bare.npy', 1 - np.clip(al * 1.6, 0, 1))
        os.unlink(f'{A}/_marks.png'); os.unlink(f'{A}/_tmp.png')
    else:
        render(svg_doc(S, S, screen_clip(face['dial']), bg='#000'), f'{A}/bg.png', S, S)
    i3 = crop_layer(face['idx3'], f'{A}/idx3.png')
    cfg['idx3'] = {'x': i3['x'], 'y': i3['y']}
    for key, fname, ck in (('brand', 'logo.png', 'logo'), ('brand_logo', 'logo_mark.png', 'logoMark'),
                           ('brand_name', 'logo_name.png', 'logoName')):
        lg = crop_layer(face[key], f'{A}/{fname}')
        lw, lh = Image.open(f'{A}/{fname}').size
        cfg[ck] = {'x': lg['x'], 'y': lg['y'], 'w': lw, 'h': lh}
    eb = Image.open(f'{A}/bg.png').convert('RGBA')        # edit-screen backdrop source
    paste(eb, f'{A}/idx3.png', i3['x'], i3['y'])
    eb.save(f'{A}/_dial_full.png')

    CM.DATE_W, CM.DATE_H, CM.DATE_TEXT_SIZE = face.get('date_size', (48, 40, 32))
    dcx, dcy = face['date_c']
    fr = save_date_frame(f'{A}/date/frame.png', dcx, dcy)
    cfg['date'] = dict({'frameX': fr['x'], 'frameY': fr['y']}, **date_text_box(dcx, dcy))
    if face.get('weekday'):
        # day-date: the same window extended to the left, weekday (MON..SUN) in a cooler tone
        WK = 58
        dw0 = CM.DATE_W
        CM.DATE_W = dw0 + WK
        rj = math.hypot(dcx - dw0 / 2 + 1 - S / 2, dcy - S / 2)
        fw = save_date_frame(f'{A}/date/frame_week.png', dcx - WK / 2, dcy, div=(S / 2, S / 2, rj))
        CM.DATE_W = dw0
        iw, ih = WK - 12, CM.DATE_H - 14
        os.makedirs(f'{A}/date/wk', exist_ok=True)
        for i, nm in enumerate(['MON', 'TUE', 'WED', 'THU', 'FRI', 'SAT', 'SUN']):
            render(svg_doc(iw, ih, text(iw / 2, ih / 2, nm, 22, 'Barlow Semi Condensed', 600, T['week_ink'],
                                        spacing=0.6, shadow=False, grad=False)), f'{A}/date/wk/{i}.png', iw, ih)
        wcx = dcx - dw0 / 2 - WK / 2 + 1.5
        cfg['week'] = {'frameX': fw['x'], 'frameY': fw['y'], 'x': int(round(wcx - iw / 2)),
                       'y': int(round(dcy - ih / 2)), 'boxX': int(round(dcx - dw0 / 2 - WK)), 'boxW': dw0 + WK}
    if face.get('idx15'):
        i15 = crop_layer(face['idx15'], f'{A}/idx15.png')
        cfg['idx15'] = {'x': i15['x'], 'y': i15['y']}

    cfg['hands'], cfg['handsAod'] = {}, {}
    for k, hand in face['hands'].items():
        r = hand.save(f'{A}/hands/{k}.png')
        cfg['hands'][k] = {'posX': r['posX'], 'posY': r['posY']}
        if RL.on(face['slug']):
            os.makedirs(f'{A}/shadows', exist_ok=True)
            pad = RL.hand_shadow(f'{A}/hands/{k}.png', f'{A}/shadows/{k}.png', k,
                                 0.45 if theme == 'white' else 0.8)
            dx, dy, _ = RL.SHADOW[k]
            cfg.setdefault('shadows', {})[k] = {'posX': r['posX'] + pad, 'posY': r['posY'] + pad, 'dx': dx, 'dy': dy}
        if k != 'second':
            # always-on hands stop at the pivot: drop the tail and the lower half of the hub
            cfg['handsAod'][k] = cfg['hands'][k]
            ha = Image.open(f'{A}/hands/{k}.png').convert('RGBA')
            px = ha.load()
            for yy in range(r['posY'] + 1, ha.size[1]):
                for xx in range(ha.size[0]):
                    px[xx, yy] = (0, 0, 0, 0)
            os.makedirs(f'{A}/hands_aod', exist_ok=True)
            ha.save(f'{A}/hands_aod/{k}.png')

    if face['extras']:
        X = face['extras']
        sh = X['sub_hand'].save(f'{A}/sub/hand.png')
        sub_sh = None
        if RL.on(face['slug']):
            spad = RL.hand_shadow(f'{A}/sub/hand.png', f'{A}/sub/hand_shadow.png', 'hour',
                                  0.45 if theme == 'white' else 0.8)
            sub_sh = {'posX': sh['posX'] + spad, 'posY': sh['posY'] + spad, 'dx': 2, 'dy': 3}
        render(svg_doc(17, 17, dot(8.5, 8.5, 5.2, T['sec']) + circle(3.8, T['pin_ring'], 0.8, 8.5, 8.5)
                       + dot(8.5, 8.5, 1.6, '#3A3A3A')), f'{A}/sub/cap.png', 17, 17)
        cwl, chl = save_digits(f'{A}/sub/dl', 32, 'Barlow Semi Condensed', 600)
        cw, chh = save_digits(f'{A}/sub/d', 25, 'Barlow Semi Condensed', 600, extra={'minus': '-', 'deg': '°'})
        render(svg_doc(cw * 2, chh, f'<rect x="3" y="{chh/2-1}" width="{cw*2-6}" height="2.2" fill="{T["ink1"]}"/>'),
               f'{A}/sub/d/invalid.png', cw * 2, chh)
        save_weather(f'{A}/weather', 60)
        subs = X['subs']
        lx, ly = subs['left']
        rx, ry = subs['right']
        bx, by = subs['bottom']
        tw = 70
        cfg['chrono'] = {
            'subHand': {'posX': sh['posX'], 'posY': sh['posY']},
            'subShadow': sub_sh,
            'heart': {'x': lx, 'y': ly, 'max': 200, 'textX': int(lx - tw / 2), 'textY': int(ly - 18 - chh / 2),
                      'textW': tw, 'capX': int(lx - 8), 'capY': int(ly - 8)},
            'steps': {'x': rx, 'y': ry, 'textX': int(rx - 55), 'textY': int(ry + 8 - chl / 2), 'textW': 110},
            'weather': {'iconX': int(bx - 30), 'iconY': int(by - 52), 'tempX': int(bx - tw / 2), 'tempY': int(by + 13),
                        'tempW': tw},
        }
    return face, cfg


def build_face(fn):
    P = f'{OUT}/{fn().get("slug")}'
    if os.path.exists(P):
        shutil.rmtree(P)
    A = f'{P}/assets/{TARGET}'
    themes, faces_ = {}, {}
    slug0 = fn()['slug']
    if RL.on(slug0):
        os.makedirs(A, exist_ok=True)
        RL.glare(f'{A}/glare.png')
    for th in THEME_ORDER:
        faces_[th], themes[th] = build_theme(fn, f'{A}/{th}', th)
    face = faces_['black']
    slug = face['slug']
    cfg = {'order': THEME_ORDER, 'aodTheme': AOD_THEME, 'themes': themes, 'glare': RL.on(slug0)}
    # always-on centre cap: a 20 px solid black disc with a thin white ring, like a pinion cap
    CAP_R = 12          # image half-size: 10 px disc + 1.5 px ring + antialiasing margin
    render(svg_doc(2 * CAP_R, 2 * CAP_R,
                   f'<circle cx="{CAP_R}" cy="{CAP_R}" r="10.75" fill="#000" stroke="#FFFFFF" stroke-width="1.5"/>'),
           f'{A}/aod_cap.png', 2 * CAP_R, 2 * CAP_R)
    for th in THEME_ORDER:
        themes[th]['aodCap'] = {'x': int(C - CAP_R), 'y': int(C - CAP_R)}
    # day-of-month font: Barlow Semi Condensed SemiBold (SIL OFL), subset to digits
    from fontTools import subset
    os.makedirs(f'{A}/fonts', exist_ok=True)
    opts = subset.Options(); opts.layout_features = []; opts.name_IDs = ['*']; opts.notdef_outline = True
    fsub = subset.load_font(DATE_FONT_FILE, opts)
    sb = subset.Subsetter(opts); sb.populate(text='0123456789'); sb.subset(fsub)
    subset.save_font(fsub, f'{A}/fonts/date.ttf', opts)
    if 'chrono' in themes['black']:
        cfg['chrono'] = True

    # edit groups: date at 3 o'clock, dial colour in the lower centre
    dcx, dcy = face['date_c']
    ew, eh = 84, 66
    ex, ey = min(int(round(dcx - ew / 2)), S - ew - 4), int(round(dcy - eh / 2))
    if face.get('weekday'):
        Wk = themes['black']['week']
        x1 = ex + ew
        ex = Wk['boxX'] - 12
        ew = x1 - ex
    cfg['weekday'] = bool(face.get('weekday'))
    cfg['edit'] = {'x': ex, 'y': ey, 'w': ew, 'h': eh, 'tipsX': min(ew - 110, 340 - ex), 'tipsY': -40}
    cw_, ch_ = 120, 84
    cx_, cy_ = int(C - cw_ / 2), int(C + 60)
    cfg['colourEdit'] = {'x': cx_, 'y': cy_, 'w': cw_, 'h': ch_, 'tipsX': 5, 'tipsY': ch_ + 6}
    save_edit_assets(f'{A}/edit', ew, eh)
    # edit box = union of the three variants, padded
    TB = themes['black']
    bx0 = min(TB[k]['x'] for k in ('logo', 'logoMark', 'logoName')) - 10
    by0 = min(TB[k]['y'] for k in ('logo', 'logoMark', 'logoName')) - 7
    bx1 = max(TB[k]['x'] + TB[k]['w'] for k in ('logo', 'logoMark', 'logoName')) + 10
    by1 = max(TB[k]['y'] + TB[k]['h'] for k in ('logo', 'logoMark', 'logoName')) + 7
    lx_, ly_, lw_, lh_ = int(bx0), int(by0), int(bx1 - bx0), int(by1 - by0)
    cfg['logoEdit'] = {'x': lx_, 'y': ly_, 'w': lw_, 'h': lh_, 'tipsX': int((lw_ - 110) / 2), 'tipsY': -40}
    edit_frames(f'{A}/edit', 'logo', lw_, lh_)
    # textures: one overlay per texture, shared by all colours
    import numpy as np
    bare = np.load(f'{A}/_bare.npy')
    os.unlink(f'{A}/_bare.npy')
    os.makedirs(f'{A}/textures', exist_ok=True)
    for kind, *_ , st in TX.TEXTURES:
        TX.save_overlay(kind, st, bare, f'{A}/textures/{kind}.png')
    # texture sits in the middle, between the logo (tips above it) and the colour (tips below it)
    # fills the gap between the logo and colour boxes, leaving a small margin to each
    tw_ = 120
    tx_ = int(C - tw_ / 2)
    ty_ = ly_ + lh_ + 6
    th_ = cy_ - 6 - ty_
    cfg['textureEdit'] = {'x': tx_, 'y': ty_, 'w': tw_, 'h': th_, 'tipsX': -116, 'tipsY': int(th_ / 2 - 17)}
    cfg['textures'] = [{'id': k, 'en': en, 'sc': sc, 'tc': tc} for k, en, sc, tc, _ in TX.TEXTURES]
    edit_frames(f'{A}/edit', 'texture', tw_, th_)
    edit_frames(f'{A}/edit', 'colour', cw_, ch_)

    def cpose(th, **kw):
        aod = kw.get('aod')
        Ath = f'{A}/{AOD_THEME[th] if aod else th}'
        return compose(face, Ath, themes[AOD_THEME[th] if aod else th], **kw)

    os.makedirs(PREV, exist_ok=True)
    for th in THEME_ORDER:
        on, off = cpose(th, date_on=True), cpose(th, date_on=False)
        tc = themes[th]
        if th == 'black':
            pairs = [('date_on', on), ('date_off', off)]
            if face.get('weekday'):
                pairs.append(('date_week', cpose(th, date_on=True, week=True)))
            for name, im in pairs:
                im.crop((ex, ey, ex + ew, ey + eh)).save(f'{A}/edit/{name}.png')
            # previews without hands in the way: hands at 12:00:00 sit under the logo, so draw dial only
            base0 = Image.open(f'{A}/black/bg.png').convert('RGBA')
            base0.crop((lx_, ly_, lx_ + lw_, ly_ + lh_)).save(f'{A}/edit/logo_off.png')
            # texture swatches: a patch of the black dial, plain or with each texture
            base0.crop((tx_, ty_, tx_ + tw_, ty_ + th_)).save(f'{A}/edit/texture_none.png')
            for kind, *_ in TX.TEXTURES:
                bt = base0.copy()
                paste(bt, f'{A}/textures/{kind}.png', 0, 0)
                bt.crop((tx_, ty_, tx_ + tw_, ty_ + th_)).save(f'{A}/edit/texture_{kind}.png')
            for ck, fname, out in (('logo', 'logo.png', 'logo_on'), ('logoMark', 'logo_mark.png', 'logo_mark'),
                                   ('logoName', 'logo_name.png', 'logo_name')):
                b = base0.copy()
                paste(b, f'{A}/black/{fname}', TB[ck]['x'], TB[ck]['y'])
                b.crop((lx_, ly_, lx_ + lw_, ly_ + lh_)).save(f'{A}/edit/{out}.png')
            on.resize((314, 314), Image.LANCZOS).save(f'{A}/preview.png')
            on.resize((248, 248), Image.LANCZOS).save(f'{A}/icon.png')
        # colour option preview: an opaque swatch in the dial colour with a mini face in it
        bgc = THEMES[th]['bg']
        sw = Image.new('RGBA', (cw_, ch_), (0, 0, 0, 0))
        render(svg_doc(cw_, ch_, f'<defs><radialGradient id="g" cx="0.5" cy="0.5" r="0.75">'
                                 f'<stop offset="0" stop-color="{bgc[0]}"/><stop offset="1" stop-color="{bgc[2]}"/>'
                                 f'</radialGradient></defs><rect x="4" y="4" width="{cw_-8}" height="{ch_-8}" rx="9" '
                                 f'fill="url(#g)" stroke="#BDBDBD" stroke-width="1.5"/>'), f'{A}/edit/_sw.png', cw_, ch_)
        sw = Image.open(f'{A}/edit/_sw.png').convert('RGBA')
        mini = on.resize((ch_ - 14, ch_ - 14), Image.LANCZOS)
        sw.alpha_composite(mini, ((cw_ - mini.size[0]) // 2, 7))
        sw.save(f'{A}/edit/colour_{th}.png')
        os.unlink(f'{A}/edit/_sw.png')
        # edit-mode backdrop: this colour's dial (with 3 o'clock marker), dimmed so the edit boxes stand out
        eb = Image.open(f'{A}/{th}/_dial_full.png').convert('RGB')
        from PIL import ImageEnhance
        ImageEnhance.Brightness(eb).enhance(0.5).save(f'{A}/{th}/edit_bg.png')
        os.unlink(f'{A}/{th}/_dial_full.png')
        on.save(f'{PREV}/{slug}_{th}_date.png')
        if face.get('weekday'):
            cpose(th, date_on=True, week=True).save(f'{PREV}/{slug}_{th}_week.png')
        if th == 'black':
            for st in ('logoMark', 'logoName'):
                cpose(th, date_on=True, logo_style=st).save(f'{PREV}/{slug}_{th}_{st}.png')
            cpose(th, date_on=True, logo_on=False).save(f'{PREV}/{slug}_{th}_nologo.png')
        for kind, *_ in TX.TEXTURES:
            cpose(th, date_on=True, texture=kind).save(f'{PREV}/{slug}_{th}_tex_{kind}.png')
        off.save(f'{PREV}/{slug}_{th}_nodate.png')
        cpose(th, date_on=True, aod=True).save(f'{PREV}/{slug}_{th}_aod.png')

    app = {
        'configVersion': 'v3',
        'app': {'appId': face['appId'], 'appName': face['name'], 'appType': 'watchface',
                'version': {'code': 1, 'name': '1.0.0'}, 'icon': 'icon.png', 'vender': 'radian',
                'cover': ['preview.png'],
                'description': f'RADIAN {face["name"]}'},
        'permissions': [],
        'runtime': {'apiVersion': {'compatible': '1.0.0', 'target': '1.0.1', 'minVersion': '1.0.0'}},
        'targets': {TARGET: {
            'module': {'watchface': {'path': f'watchface/{TARGET}/index', 'main': 1, 'editable': 1,
                                     'lockscreen': 1, 'photoscreen': 0}},
            'platforms': [{'name': 'active-2', 'deviceSource': s} for s in DEVICE_SOURCES],
            'designWidth': 466}},
        'i18n': {'en-US': {'appName': face['name']}, 'zh-CN': {'appName': face['name']},
                 'zh-TW': {'appName': face['name']}},
        'defaultLanguage': 'en-US',
        'debug': False,
    }
    with open(f'{P}/app.json', 'w') as fh:
        json.dump(app, fh, indent=2)
    with open(f'{P}/app.js', 'w') as fh:
        fh.write("App({\n  globalData: {},\n  onCreate() {},\n  onDestroy() {}\n})\n")
    os.makedirs(f'{P}/watchface/{TARGET}')
    js = open('/home/claude/wf/tool/template.js').read()
    def clean(o):
        if isinstance(o, dict):
            return {k: clean(v) for k, v in o.items() if not k.startswith('_')}
        return o
    js = js.replace('__NAME__', face['name']).replace('__CONFIG__', json.dumps(clean(cfg), indent=2))
    with open(f'{P}/watchface/{TARGET}/index.js', 'w') as fh:
        fh.write(js)
    return face, cfg


if __name__ == '__main__':
    which = sys.argv[1:] or None
    for fn in FACES.FACES:
        if which and fn.__name__ not in which:
            continue
        face, cfg = build_face(fn)
        print('built', face['slug'])
