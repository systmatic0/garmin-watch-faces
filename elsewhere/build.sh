#!/bin/bash
# Builds bin/MountainCamp.prg. "./build.sh sim" also opens it in the simulator.
# Both are for the Instinct 2X unless another model is named: "./build.sh sim instinct2".
# "./build.sh store" builds store/Elsewhere.iq, the file to upload to Garmin.
set -e
cd "$(dirname "$0")"
CIQ="$HOME/Library/Application Support/Garmin/ConnectIQ"
[ -f "$CIQ/current-sdk.cfg" ] || { echo "No Connect IQ SDK selected. Install one with Garmin's SDK Manager first."; exit 1; }
MODELS="$(sed -n 's/.*<iq:product id="\([^"]*\)".*/\1/p' manifest.xml)"
DEVICE=instinct2x; RUN=
for arg in "$@"; do
    case "$arg" in
        sim|store) RUN="$arg";;
        *) DEVICE="$arg";;
    esac
done
grep -qx -- "$DEVICE" <<< "$MODELS" || { echo "Unknown model '$DEVICE'. Choose one of:" $MODELS; exit 1; }
[ "$RUN" = store ] && NEEDED="$MODELS" || NEEDED="$DEVICE"
for d in $NEEDED; do
    [ -d "$CIQ/Devices/$d" ] || { echo "Download the '$d' device in SDK Manager first."; exit 1; }
done
SDK="$(cat "$CIQ/current-sdk.cfg")"; SDK="${SDK%/}"
if [ ! -f ../developer_key.der ]; then
    (umask 077; openssl genrsa 4096 2>/dev/null | openssl pkcs8 -topk8 -inform PEM -outform DER -nocrypt -out ../developer_key.der)
fi
if [ "$RUN" = store ]; then
    # Built from a copy in a temporary folder: the file records the paths it was built from.
    HERE="$PWD"; COPY="$(mktemp -d)"; trap 'rm -rf "$COPY"' EXIT
    cp -R source* resources* manifest.xml monkey.jungle "$COPY"; mkdir -p store
    (cd "$COPY" && "$SDK/bin/monkeyc" -e -r -f monkey.jungle -y "$HERE/../developer_key.der" -o Elsewhere.iq -w)
    mv "$COPY/Elsewhere.iq" store/Elsewhere.iq
    echo "Built store/Elsewhere.iq"; exit
fi
mkdir -p bin
"$SDK/bin/monkeyc" -f monkey.jungle -d "$DEVICE" -y ../developer_key.der -o bin/MountainCamp.prg -w
echo "Built bin/MountainCamp.prg for $DEVICE"
if [ "$RUN" = sim ]; then
    "$SDK/bin/connectiq"; sleep 5
    "$SDK/bin/monkeydo" bin/MountainCamp.prg "$DEVICE"
fi
