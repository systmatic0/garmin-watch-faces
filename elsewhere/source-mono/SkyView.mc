import Toybox.Graphics;
import Toybox.Lang;

// Draws the sun and moon in black and white. Mirrors draw_sky() in tools/make_art.py.
class SkyView extends Sky {
    private const MIST = 50; // rows from here down are misty at night
    private const CRATERS = [-4, -3, -3, -3, -4, -2, -3, -2, 2, -5, 3, -5, 3, -4, 4, 2, 5, 2, 4, 3, 5, 3, 3, 3, -2, 4, -1, 4, -2, 5, 0, -1];

    function initialize() {
        Sky.initialize();
    }

    function draw(dc) {
        if (moon != null) {
            drawMoon(dc, moon[0], moon[1]);
        }
        if (sun != null) {
            dc.setColor(Graphics.COLOR_BLACK, Graphics.COLOR_TRANSPARENT);
            dc.fillCircle(sun[0], sun[1], 12);
            dc.setColor(Graphics.COLOR_WHITE, Graphics.COLOR_TRANSPARENT);
            dc.fillCircle(sun[0], sun[1], 11);
        }
    }

    private function drawMoon(dc, x, y) {
        for (var i = 0; i < _rows.size(); i++) {
            var a = _rows[i][0];
            var b = _rows[i][1];
            var row = y + i - Dial.MOON_R;
            if (mode == NIGHT) { // the dark side hides the stars, but not the mist; there the lit part only gets an edge
                dc.setColor(Graphics.COLOR_BLACK, Graphics.COLOR_TRANSPARENT);
                if (row < MIST) {
                    var w = (b > -a ? b : -a) + 1;
                    dc.fillRectangle(x - w, row, 2 * w + 1, 1);
                } else if (b > a) {
                    dc.fillRectangle(x + a - 1, row, b - a + 3, 1);
                }
            }
            if (b > a) {
                dc.setColor(Graphics.COLOR_WHITE, Graphics.COLOR_TRANSPARENT);
                dc.fillRectangle(x + a, row, b - a + 1, 1);
                if (mode != NIGHT) {
                    dc.setColor(Graphics.COLOR_BLACK, Graphics.COLOR_TRANSPARENT);
                    dc.drawPoint(x + a, row);
                    dc.drawPoint(x + b, row);
                }
            }
        }
        dc.setColor(Graphics.COLOR_BLACK, Graphics.COLOR_TRANSPARENT);
        for (var i = 0; i < CRATERS.size(); i += 2) {
            var row = _rows[CRATERS[i + 1] + Dial.MOON_R];
            if (CRATERS[i] > row[0] + 1 && CRATERS[i] < row[1] - 1) {
                dc.drawPoint(x + CRATERS[i], y + CRATERS[i + 1]);
            }
        }
    }
}
