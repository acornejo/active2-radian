"""Generate assets, Zepp OS projects and preview images for all faces."""
import json, os, shutil, sys
from PIL import Image
from common import *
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


def compose(face, A, cfg, t=(10, 9, 36), date_on=True, aod=False, day=8, data=None, logo_on=True):
    base = Image.new('RGBA', (S, S), (0, 0, 0, 255))
    paste(base, f'{A}/bg_aod.png' if aod else f'{A}/bg.png', 0, 0)
    if logo_on:
        paste(base, f'{A}/logo.png', cfg['logo']['x'], cfg['logo']['y'])
    if aod:
        pass
    elif date_on:
        paste(base, f'{A}/date/frame.png', cfg['date']['frameX'], cfg['date']['frameY'])
        draw_date_text(base, cfg['date'], day)
    else:
        paste(base, f'{A}/idx3.png', cfg['idx3']['x'], cfg['idx3']['y'])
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
        paste_hand(base, sh, K['heart']['x'], K['heart']['y'], min(data['bpm'], K['heart']['max']) / K['heart']['max'] * 360)
        paste(base, f'{A}/sub/cap.png', K['heart']['capX'], K['heart']['capY'])
    hd = 'hands'
    hset = cfg['handsAod'] if aod else cfg['hands']
    h_deg = ((hh % 12) + mm / 60) * 30
    m_deg = (mm + (0 if aod else ss / 60)) * 6
    paste_hand(base, {'path': f'{A}/{hd}/hour.png', **hset['hour']}, C, C, h_deg)
    paste_hand(base, {'path': f'{A}/{hd}/minute.png', **hset['minute']}, C, C, m_deg)
    if not aod:
        paste_hand(base, {'path': f'{A}/{hd}/second.png', **hset['second']}, C, C, ss * 6)
    return round_mask(base)


AOD_THEME = {'black': 'black', 'blue': 'blue', 'green': 'green', 'white': 'black'}   # no full-white always-on


DATE_FONT_FILE = os.path.expanduser('~/.fonts/BarlowSemiCondensed-600.ttf')
DATE_TEXT_SIZE = 32


def date_text_box(cx, cy):
    """TEXT widget box for the day number. The watch centres the font's line box vertically
    (align_v CENTER_V); shift the box so the digits' cap height lands on the window centre."""
    from fontTools.ttLib import TTFont
    ft = TTFont(DATE_FONT_FILE)
    upm = ft['head'].unitsPerEm
    sc = DATE_TEXT_SIZE / upm
    asc, desc = ft['hhea'].ascent * sc, -ft['hhea'].descent * sc
    cap = ft['OS/2'].sCapHeight * sc
    w, h = DATE_W - 8, int(round(asc + desc)) + 2
    top = cy - ((h - (asc + desc)) / 2 + asc - cap / 2)
    return {'textX': int(round(cx - w / 2)), 'textY': int(round(top)), 'textW': w, 'textH': h,
            'size': DATE_TEXT_SIZE, 'color': int(T['date_ink'].lstrip('#'), 16),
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
    face = fn()
    os.makedirs(A)
    cfg = {}
    render(svg_doc(S, S, screen_clip(face['dial']), bg='#000'), f'{A}/bg.png', S, S)
    i3 = crop_layer(face['idx3'], f'{A}/idx3.png')
    cfg['idx3'] = {'x': i3['x'], 'y': i3['y']}
    lg = crop_layer(face['brand'], f'{A}/logo.png')
    lw, lh = Image.open(f'{A}/logo.png').size
    cfg['logo'] = {'x': lg['x'], 'y': lg['y'], 'w': lw, 'h': lh}
    aod = Image.open(f'{A}/bg.png').convert('RGBA')
    paste(aod, f'{A}/idx3.png', i3['x'], i3['y'])
    aod.save(f'{A}/bg_aod.png')

    dcx, dcy = face['date_c']
    fr = save_date_frame(f'{A}/date/frame.png', dcx, dcy)
    cfg['date'] = dict({'frameX': fr['x'], 'frameY': fr['y']}, **date_text_box(dcx, dcy))

    cfg['hands'], cfg['handsAod'] = {}, {}
    for k, hand in face['hands'].items():
        r = hand.save(f'{A}/hands/{k}.png')
        cfg['hands'][k] = {'posX': r['posX'], 'posY': r['posY']}
        if k != 'second':
            cfg['handsAod'][k] = cfg['hands'][k]

    if face['extras']:
        X = face['extras']
        sh = X['sub_hand'].save(f'{A}/sub/hand.png')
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
    for th in THEME_ORDER:
        faces_[th], themes[th] = build_theme(fn, f'{A}/{th}', th)
    face = faces_['black']
    slug = face['slug']
    cfg = {'order': THEME_ORDER, 'aodTheme': AOD_THEME, 'themes': themes}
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
    cfg['edit'] = {'x': ex, 'y': ey, 'w': ew, 'h': eh, 'tipsX': -60, 'tipsY': eh + 6}
    cw_, ch_ = 120, 84
    cx_, cy_ = int(C - cw_ / 2), int(C + 60)
    cfg['colourEdit'] = {'x': cx_, 'y': cy_, 'w': cw_, 'h': ch_, 'tipsX': 5, 'tipsY': -40}
    save_edit_assets(f'{A}/edit', ew, eh)
    L = themes['black']['logo']
    lw_, lh_ = L['w'] + 20, L['h'] + 14
    lx_, ly_ = int(L['x'] + L['w'] / 2 - lw_ / 2), int(L['y'] + L['h'] / 2 - lh_ / 2)
    cfg['logoEdit'] = {'x': lx_, 'y': ly_, 'w': lw_, 'h': lh_, 'tipsX': int((lw_ - 110) / 2), 'tipsY': lh_ + 6}
    edit_frames(f'{A}/edit', 'logo', lw_, lh_)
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
            for name, im in (('date_on', on), ('date_off', off)):
                im.crop((ex, ey, ex + ew, ey + eh)).save(f'{A}/edit/{name}.png')
            # previews without hands in the way: hands at 12:00:00 sit under the logo, so draw dial only
            base0 = Image.open(f'{A}/black/bg.png').convert('RGBA')
            base1 = base0.copy()
            paste(base1, f'{A}/black/logo.png', L['x'], L['y'])
            base0.crop((lx_, ly_, lx_ + lw_, ly_ + lh_)).save(f'{A}/edit/logo_off.png')
            base1.crop((lx_, ly_, lx_ + lw_, ly_ + lh_)).save(f'{A}/edit/logo_on.png')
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
        eb = Image.open(f'{A}/{th}/bg_aod.png').convert('RGB')
        from PIL import ImageEnhance
        ImageEnhance.Brightness(eb).enhance(0.5).save(f'{A}/{th}/edit_bg.png')
        on.save(f'{PREV}/{slug}_{th}_date.png')
        off.save(f'{PREV}/{slug}_{th}_nodate.png')
        cpose(th, date_on=True, aod=True).save(f'{PREV}/{slug}_{th}_aod.png')

    app = {
        'configVersion': 'v3',
        'app': {'appId': face['appId'], 'appName': face['name'], 'appType': 'watchface',
                'version': {'code': 2, 'name': '1.1.0'}, 'icon': 'icon.png', 'vender': 'radian',
                'cover': ['preview.png'],
                'description': f'{face["name"]} - a RADIAN homage watch face for Amazfit Active 2'},
        'permissions': [],
        'runtime': {'apiVersion': {'compatible': '1.0.0', 'target': '1.0.1', 'minVersion': '1.0.0'}},
        'targets': {TARGET: {
            'module': {'watchface': {'path': f'watchface/{TARGET}/index', 'main': 1, 'editable': 1,
                                     'lockscreen': 1, 'photoscreen': 0}},
            'platforms': [{'name': 'active-2', 'deviceSource': s} for s in DEVICE_SOURCES],
            'designWidth': 466}},
        'i18n': {'en-US': {'appName': face['name']}},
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
