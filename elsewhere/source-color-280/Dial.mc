// Measures of the 280 x 280 color dial, for the shared code.
module Dial {
    const DEFAULTS = [0, 1, 6, 5, 10]; // scenery and values, in the order of Settings.KEYS
    const EDGE = 10; // pixels on every side beyond the 260 grid
    const CENTER = 140;
    const REACH = 16384; // 128 squared: where curved text has its full rise
    const TEXT_TOP = 145; // curved text is drawn between here and the bottom
    const TEXT_HEIGHT = 125;
    const LOOP = 5148; // frames until all movement repeats: a multiple of 6, 13, 18 and 132
    const PATH_LEFT = 38; // the way of the sun and moon
    const PATH_WIDTH = 204;
    const PATH_BASE = 126;
    const PATH_RISE = 62;
    const MOON_R = 15;
    const MOON_ROUND = 8; // makes the circle look rounder
}
