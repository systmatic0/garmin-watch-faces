import Toybox.Lang;

// Measures of the round AMOLED dials, for the shared code.
module Dial {
    const DEFAULTS = [0, 1, 6, 5, 10]; // scenery and values, in the order of Settings.KEYS
    const CENTER = Screen.SIZE / 2;
    const REACH = Screen.at(128) * Screen.at(128); // where curved text has its full rise
    const TEXT_TOP = Screen.at(135); // curved text is drawn between here and the bottom
    const TEXT_HEIGHT = Screen.SIZE - Screen.at(135);
    const LOOP = 5148; // frames until all movement repeats: a multiple of 6, 13, 18 and 132
    const PATH_LEFT = Screen.at(28); // the way of the sun and moon
    const PATH_WIDTH = Screen.at(204);
    const PATH_BASE = Screen.at(116);
    const PATH_RISE = Screen.at(62);
    const MOON_R = Screen.at(15);
    const MOON_ROUND = 8; // makes the circle look rounder
}
