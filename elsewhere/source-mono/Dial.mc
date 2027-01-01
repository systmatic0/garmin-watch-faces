// Measures of the 176 x 176 black and white dial, for the shared code.
module Dial {
    const DEFAULTS = [0, 1, 2, 12, 10]; // scenery and values, in the order of Settings.KEYS
    const CENTER = 88;
    const REACH = 7396; // 86 squared: where curved text has its full rise
    const TEXT_TOP = 100; // curved text is drawn between here and the bottom
    const TEXT_HEIGHT = 76;
    const LOOP = 90; // frames until all movement repeats
    const PATH_LEFT = 18; // the way of the sun and moon
    const PATH_WIDTH = 84;
    const PATH_BASE = 76;
    const PATH_RISE = 46;
    const MOON_R = 10;
    const MOON_ROUND = 6; // makes the small circle look rounder
}
