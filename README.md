# RADIAN: homage watch faces for Amazfit Active 2

Five unbranded watch faces for the round Amazfit Active 2 (466 × 466). Each folder is a complete Zepp OS watch-face project.

| Folder | Inspired by (internal note, not for store text) | Notes |
|---|---|---|
| `lunar69/` | Omega Speedmaster Professional | No bezel ring. The 1/5-second track sits on a stepped outer flange, and the hour batons and registers are larger. The seconds hand has a lume-lozenge counterweight, in the style of a chronograph seconds hand. The left register shows heart rate (0–200, numerals in the style of the 12-hour counter). The right register shows the step count as a large number with no hand or scale. The bottom register shows the weather icon and current temperature. |
| `summit53/` | Rolex Explorer I | Wide applied 3-6-9 numerals, a triangle at 12, a minute track with bold hour bars, and a Mercedes hour hand |
| `reef53/` | Rolex Submariner | No bezel ring. The dial fills the screen, with larger lume dots, batons and triangle, a lollipop seconds hand and a Mercedes hour hand. |
| `midnight45/` | Rolex Datejust (vintage black dial) | Thick faceted batons with a double baton at 12, an outer chapter of minute numerals (5–60), and faceted stick hands |
| `infantry42/` | Hamilton Khaki Field Mechanical | Big, heavy lume-painted numerals 1–12 and a railroad track with lume triangles. The inner 13–24 ring is replaced by 5-minute counters. The hands are sword/syringe shaped, and the seconds hand has a lollipop tail and a red arrow tip. |

All five faces share these features:
- **Day-date (all faces except lunar69).** The date option at 3 o'clock also offers **Day + date**: the window extends to the left and shows the weekday (MON–SUN) in a cooler tone than the day number. Inside the single opening you see two discs, as on a mechanical day-date: the inner day disc and the outer date ring, meeting along an arc centred on the dial, with the date ring casting a soft shadow onto the day disc. The discs are tinted to match the dial (charcoal, blue or green; ivory on white), and the dial plate casts a soft shadow into the window from the top left. It uses Zepp's weekday widget, so the watch updates it. On infantry42 the inner "15" gives way to the wider window.
- **Dial textures.** In Edit mode, tap the box in the centre of the dial (between the logo and colour boxes) to choose Smooth, Tapisserie, Linen, Waves or Meteorite. Each texture is a single light-and-shadow overlay in `assets/active-2/textures/`, shared by all four dial colours. It is masked around the markings and fades out before the outer track.
- **Languages.** App names and edit-mode labels are provided in English, Simplified Chinese and Traditional Chinese, as Zepp's guidelines require.
- **Dial colours.** Every face comes in black, blue, green and white. Long-press the face, tap **Edit**, then tap the lower centre of the dial to choose a colour. The edit screen shows a dimmed copy of the current dial. Each edit box shows an opaque preview of its option: a swatch in the dial colour with a miniature face, or the date window or plain marker. The face redraws in the new colour after you leave edit mode. The white dial uses dark-framed markers and hands with black printing, like a polar Explorer, and has a white date disc. Each colour has its own image set in `assets/active-2/<colour>/`. In always-on mode the white dial switches to the black version so the screen isn't lit up white all night.
- **Optional date at 3 o'clock.** Long-press the face, tap **Edit**, then tap the 3 o'clock area to switch between **Date** and **No date**. With the date on, a framed black window replaces the 3 o'clock marker, as on the dated versions of the real watches. With the date off, the marker returns. The window is 56 × 50 px with 42 px numerals on summit53, reef53, midnight45 and infantry42, centred where the 3 o'clock marker or numeral sits. lunar69 uses 48 × 40 px, because its small dials leave less room. The day number is live text, drawn by the watch in a bundled font (`assets/active-2/fonts/date.ttf`: Barlow Semi Condensed SemiBold cut down to the digits 0–9, licensed under the SIL Open Font License). The face updates it every minute and whenever it wakes, so there are no pre-rendered digit images.
- **Edge to edge.** The outer tracks run to the last pixel of the screen, and the markers, numerals and hands are sized up to fill the space.
- **Relief.** The dial is a radial black, slightly lifted at the centre and pure black at the edge. Applied markers are rendered as raised parts with a bevelled top, a visible side wall and a cast shadow, lit from the upper left. Lume-painted numerals and triangles get a lower relief. The date window has a raised polished frame around a recessed aperture.
- **Logo on/off.** In Edit mode, tap the π / RADIAN mark to choose **Logo** or **No logo**. The choice also applies in always-on mode.
- **Branding.** The only branding is the stylised π mark with the name RADIAN, placed between 12 o'clock and the centre.
- **Hands.** Hands have darker steel frames and a thin black outline, so they stay distinct when they pass over the bright markers.
- **Crisp numerals.** Numerals are drawn with hinted font rendering so their edges stay sharp at 1:1.
- **Always-on display.** Every face, in every colour, shows the same minimal always-on screen: pure black, the hour and minute hands only (cut off at the pivot, with no tails), and a 20 px black centre cap with a thin white ring, which keeps the always-lit pivot pixels off. There are no markings, branding, date, complications or seconds.

## Install on your watch
1. Install the Zepp OS CLI: `npm i -g @zeppos/zeus-cli`
2. In the Zepp phone app, turn on Developer Mode: Profile → Settings → About, then tap the Zepp logo 7 times.
3. In a face's folder, run `zeus login` once, then `zeus preview`. Scan the QR code from the Zepp app's Developer Mode screen to install the face. `zeus build` produces a `.zab` package instead.
4. Repeat for each folder. Each face has its own Zepp-assigned `appId` (lunar69 1140473, summit53 1140599, reef53 1140600, midnight45 1140601, infantry42 1140602), so they can all be installed at once. Keep these IDs unchanged for every update, and raise `version.code` each time.

You can also use the PNGs in `assets/active-2/` with the web-based Zepp Watchface Maker.

## Files
- `app.json`: targets the Active 2 (round) device sources and uses a 466 design width.
- `watchface/active-2/index.js`: the face code. The layout numbers are in the `CFG` block at the top.
- `assets/active-2/`: the dial (`bg.png`), the always-on dial (`bg_aod.png`), the hands, the date-window images, the 3 o'clock marker, edit-mode images, and the 314 px store preview. The lunar69 folder also has the weather icons and the small digits for its registers.
