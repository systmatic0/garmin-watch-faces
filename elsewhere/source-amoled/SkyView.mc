import Toybox.Graphics;
import Toybox.Lang;

// Draws the sun and moon in white and grays.
class SkyView extends Sky {
    private const CRATERS = [-6, -4, 3, 4, -7, 2, 6, 4, 3, -3, 7, 2, 0, 0, 1]; // x, y, radius on the 260 grid

    function initialize() {
        Sky.initialize();
    }

    function draw(dc) {
        dc.setAntiAlias(true);
        if (moon != null) {
            drawMoon(dc, moon[0], moon[1]);
        }
        if (sun != null) {
            if (_height < 6) { // glow near the horizon
                disc(dc, 19, mode == DAY ? Graphics.COLOR_WHITE : Graphics.COLOR_LT_GRAY);
            }
            disc(dc, 15, Graphics.COLOR_DK_GRAY);
            disc(dc, 13, Graphics.COLOR_WHITE);
        }
        dc.setAntiAlias(false);
    }

    private function disc(dc, radius, color) {
        dc.setColor(color, Graphics.COLOR_TRANSPARENT);
        dc.fillCircle(sun[0], sun[1], Screen.at(radius));
    }

    private function drawMoon(dc, x, y) {
        if (mode == NIGHT) { // the dark side hides the stars
            dc.setColor(Graphics.COLOR_BLACK, Graphics.COLOR_TRANSPARENT);
            dc.fillCircle(x, y, Dial.MOON_R);
        }
        dc.setColor(Graphics.COLOR_WHITE, Graphics.COLOR_TRANSPARENT);
        for (var i = 0; i < _rows.size(); i++) {
            var a = _rows[i][0];
            var b = _rows[i][1];
            if (b > a) {
                dc.fillRectangle(x + a, y + i - Dial.MOON_R, b - a + 1, 1);
            }
        }
        dc.setColor(Graphics.COLOR_LT_GRAY, Graphics.COLOR_TRANSPARENT);
        for (var i = 0; i < CRATERS.size(); i += 3) {
            var r = Screen.at(CRATERS[i + 2]);
            var left = Screen.at(CRATERS[i]);
            var top = Screen.at(CRATERS[i + 1]);
            for (var v = -r; v <= r; v++) {
                var row = _rows[top + v + Dial.MOON_R];
                for (var u = -r; u <= r; u++) {
                    var q = left + u;
                    if (u * u + v * v <= r * r && q > row[0] + 1 && q < row[1] - 1) {
                        dc.drawPoint(x + q, y + top + v);
                    }
                }
            }
        }
    }
}
