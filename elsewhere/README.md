# Elsewhere

A watch face for the Garmin Instinct 2X: small pixel places under the real sky. So far there are two sceneries, a wild Estonian bog and a winter forest.

![Both sceneries going through one day](docs/day.gif)

The screen is 176 × 176 pixels, black and white only, with a small round window in the corner.

- The sun and moon follow the real sky for your location. The moon comes out after sunset, in its actual phase.
- The hammock swings, the water ripples, the fire burns and the snow falls while the watch is awake. Garmin stops animation after about ten seconds to save battery.
- The round window holds up to three values. They sit side by side when they fit and wrap when they don't.
- Scenery and values are chosen in the watch face settings, on the watch.

## How it is made

The pictures and digits are drawn by a Python script, `tools/make_art.py`. The watch face itself is written in Monkey C, in `source/`. I designed it and built it with Claude Code.

## Build

You need Garmin's [Connect IQ SDK](https://developer.garmin.com/connect-iq/sdk/) with the Instinct 2X device installed.

```
./build.sh        # builds bin/MountainCamp.prg
./build.sh sim    # also opens it in the simulator
./build.sh store  # builds store/Elsewhere.iq, the file for the Connect IQ Store
```

The first build creates a signing key, `developer_key.der`, in the folder above. Keep it private.

To install it, copy the `.prg` file to `GARMIN/APPS` on the watch.

To redraw the pictures (needs Pillow):

```
python3 tools/make_art.py
```
