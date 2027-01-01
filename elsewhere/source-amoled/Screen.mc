import Toybox.Lang;
import Toybox.System;

// Enlarges the 260 grid of tools/make_color_art.py to the width of this screen.
module Screen {
    const SIZE = System.getDeviceSettings().screenWidth;

    // From the grid to screen pixels, rounded to nearest. For positive numbers.
    function at(v) {
        return (v * SIZE + 130) / 260;
    }
}
