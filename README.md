# RADIAN: homage watch faces for Amazfit Active 2

Five unbranded watch faces for the round Amazfit Active 2 (466 × 466). Each folder is a complete Zepp OS watch-face project.

| Folder | Homage to | Notes |
|---|---|---|
| `moonwatch/` | Omega Speedmaster Professional | No bezel ring. The 1/5-second track sits on a stepped outer flange, and the hour batons and registers are larger. The seconds hand has a lume-lozenge counterweight, in the style of a chronograph seconds hand. The left register shows heart rate (0–200, numerals in the style of the 12-hour counter). The right register shows the step count as a large number with no hand or scale. The bottom register shows the weather icon and current temperature. |
| `explorer/` | Rolex Explorer I | Wide applied 3-6-9 numerals, a triangle at 12, a minute track with bold hour bars, and a Mercedes hour hand |
| `submariner/` | Rolex Submariner | No bezel ring. The dial fills the screen, with larger lume dots, batons and triangle, a lollipop seconds hand and a Mercedes hour hand. |
| `datejust/` | Rolex Datejust (vintage black dial) | Thick faceted batons with a double baton at 12, an outer chapter of minute numerals (5–60), and faceted stick hands |
| `field/` | Hamilton Khaki Field Mechanical | Big, heavy lume-painted numerals 1–12 and a railroad track with lume triangles. The inner 13–24 ring is replaced by 5-minute counters. The hands are sword/syringe shaped, and the seconds hand has a lollipop tail and a red arrow tip. |

All five faces share these features:
- **Dial colours.** Every face comes in black, blue, green and white. Long-press the face, tap **Edit**, then tap the lower centre of the dial to choose a colour. The edit screen shows a dimmed copy of the current dial. Each edit box shows an opaque preview of its option: a swatch in the dial colour with a miniature face, or the date window or plain marker. The face redraws in the new colour after you leave edit mode. The white dial uses dark-framed markers and hands with black printing, like a polar Explorer, and has a white date disc. Each colour has its own image set in `assets/active-2/<colour>/`. In always-on mode the white dial switches to the black version so the screen isn't lit up white all night.
- **Optional date at 3 o'clock.** Long-press the face, tap **Edit**, then tap the 3 o'clock area to switch between **Date** and **No date**. With the date on, a framed black window replaces the 3 o'clock marker, as on the dated versions of the real watches. With the date off, the marker returns. The window and frame are identical on all five faces. The day number is live text, drawn by the watch in a bundled font (`assets/active-2/fonts/date.ttf`: Barlow Semi Condensed SemiBold cut down to the digits 0–9, licensed under the SIL Open Font License). The face updates it every minute and whenever it wakes, so there are no pre-rendered digit images.
- **Edge to edge.** The outer tracks run to the last pixel of the screen, and the markers, numerals and hands are sized up to fill the space.
- **Relief.** The dial is a radial black, slightly lifted at the centre and pure black at the edge. Applied markers are rendered as raised parts with a bevelled top, a visible side wall and a cast shadow, lit from the upper left. Lume-painted numerals and triangles get a lower relief. The date window has a raised polished frame around a recessed aperture.
- **Logo on/off.** In Edit mode, tap the π / RADIAN mark to choose **Logo** or **No logo**. The choice also applies in always-on mode.
- **Branding.** The only branding is the stylised π mark with the name RADIAN, placed between 12 o'clock and the centre.
- **Hands.** Hands have darker steel frames and a thin black outline, so they stay distinct when they pass over the bright markers.
- **Crisp numerals.** Numerals are drawn with hinted font rendering so their edges stay sharp at 1:1.
- **Always-on display.** Always-on mode shows the same dial, markings and hour/minute hands. It leaves out the seconds hand and all complications (the date, plus the heart-rate, steps and weather readings on the Moonwatch). The 3 o'clock marker always shows in this mode. Note that this lights far more pixels than Zepp's guideline of about 10%, including the faintly grey dial centre, which costs some battery.

## Install on your watch
1. Install the Zepp OS CLI: `npm i -g @zeppos/zeus-cli`
2. In the Zepp phone app, turn on Developer Mode: Profile → Settings → About, then tap the Zepp logo 7 times.
3. In a face's folder, run `zeus login` once, then `zeus preview`. Scan the QR code from the Zepp app's Developer Mode screen to install the face. `zeus build` produces a `.zab` package instead.
4. Repeat for each folder. Each face has its own `appId` (1090001–1090005), so they can all be installed at once.

You can also use the PNGs in `assets/active-2/` with the web-based Zepp Watchface Maker.

## Files
- `app.json`: targets the Active 2 (round) device sources and uses a 466 design width.
- `watchface/active-2/index.js`: the face code. The layout numbers are in the `CFG` block at the top.
- `assets/active-2/`: the dial (`bg.png`), the always-on dial (`bg_aod.png`), the hands, the date-window images, the 3 o'clock marker, edit-mode images, and the 314 px store preview. The Moonwatch folder also has the weather icons and the small digits for its registers.
