# Elsewhere

A watch face for the Garmin Instinct 2X, with color versions for fenix, Forerunner, Venu and other round Garmins: small pixel places under the real sky. So far there are two sceneries, a wild Estonian bog and a winter forest.

![Both sceneries going through one day](docs/day.gif)

On the Instinct the screen is 176 × 176 pixels, black and white only, with a small round window in the corner. The color version is 260 × 260 or 280 × 280 pixels, mostly gray, with color only in the fire and the hammock. On AMOLED screens, 360 to 466 pixels, the same drawing gets smooth shades.

- The sun and moon follow the real sky for your location. The moon comes out after sunset, in its actual phase.
- The hammock swings, the water ripples, the fire burns and the snow falls while the watch is awake. Garmin stops animation after about ten seconds to save battery.
- On AMOLED, the always-on screen keeps the time, the top value and the fire or hammock on black. Every other line stays dark and the lines swap each minute, to protect the screen.
- On the black and white Instinct, the round window holds up to three values. They sit side by side when they fit and wrap when they don't.
- Scenery and values are chosen in the watch face settings, on the watch.

## Watches

- Black and white: Instinct 2X, Instinct 2, Instinct 3 Solar (45 and 50 mm), Instinct E (45 mm), Descent G1
- Color, 260 × 260: fenix 6, 6 Pro, 7, 7 Pro, 8 Solar 47 mm and 9 Pro Solar 47 mm, Forerunner 255, 255 Music and 955
- Color, 280 × 280: fenix 6X Pro, 7X, 7X Pro, 8 Solar 51 mm and 9 Pro Solar 51 mm, Enduro, Enduro 3 and 4, Descent Mk2
- AMOLED, round:
  - fenix 8 and 8 Pro, 9 and 9 Pro, E; epix 2 and 2 Pro; MARQ 2 and 3; D2 Air X10, Mach 1, Mach 2 and 2 Pro
  - Forerunner 70, 165, 170, 265, 265S, 570, 965 and 970
  - Venu, Venu D, Venu 2, 2S and 2 Plus, 3 and 3S, 4; vívoactive 5 and 6
  - Instinct 3 AMOLED (45 and 50 mm), Descent G2 and Mk3, Approach S50, S70 and S72

## How it is made

The pictures and digits are drawn by Python scripts, `tools/make_art.py` for black and white, `tools/make_color_art.py` for color and `tools/make_amoled_art.py` for AMOLED. The watch face itself is written in Monkey C. `source/` is shared by all watches; `source-mono/`, `source-color/` and `source-amoled/` hold what each look draws, with their pictures in the `resources-` folders. The color sizes, 260 and 280, have their own pictures and measures; the AMOLED sizes have their own pictures and fonts. `monkey.jungle` says which watch gets which. I designed it and built it with Claude Code.

## Build

You need Garmin's [Connect IQ SDK](https://developer.garmin.com/connect-iq/sdk/) with the devices you build for installed. The store file needs all of them.

```
./build.sh        # builds bin/MountainCamp.prg
./build.sh sim    # also opens it in the simulator
./build.sh sim instinct2  # the same for another model; the names are in manifest.xml
./build.sh store  # builds store/Elsewhere.iq, the file for the Connect IQ Store
```

The first build creates a signing key, `developer_key.der`, in the folder above. Keep it private.

To install it, copy the `.prg` file to `GARMIN/APPS` on the watch.

To redraw the pictures (needs Pillow):

```
python3 tools/make_art.py
python3 tools/make_color_art.py
python3 tools/make_amoled_art.py
```
