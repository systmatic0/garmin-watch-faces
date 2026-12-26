import Toybox.Graphics;
import Toybox.Lang;
import Toybox.Math;

// Works out where the sun and moon really are, and draws them. Mirrors heavens() and draw_sky() in tools/make_art.py.
class Sky {
    enum { DAY, DUSK, NIGHT }
    private const RAD = 0.017453292519943295d;
    private const MOON_R = 10;
    private const MIST = 50; // rows from here down are misty at night
    private const CRATERS = [-4, -3, -3, -3, -4, -2, -3, -2, 2, -5, 3, -5, 3, -4, 4, 2, 5, 2, 4, 3, 5, 3, 3, 3, -2, 4, -1, 4, -2, 5, 0, -1];

    var mode = DAY;
    var sun = null; // [x, y], or null when below the horizon
    var moon = null; // the same; also null while the sun is up or when too thin to see
    private var _rows = []; // left and right edge of the lit part, for each line of the moon
    private var _height = 0.0; // of the last body placed, in degrees

    function initialize() {
    }

    // unix time in seconds, position in degrees (east and north positive)
    function update(unix, lat, lon) {
        var d = (unix - 946728000).toDouble() / 86400;
        var g = 357.529d + 0.98560028d * d;
        var sunLon = 280.459d + 0.98564736d * d + 1.915d * s(g) + 0.02d * s(2 * g);
        var m = 134.963d + 13.06499295d * d;
        var f = 93.272d + 13.22935024d * d;
        var mean = 218.316d + 13.17639648d * d;
        var e = mean - sunLon;
        var moonLon = mean + 6.289d * s(m) - 1.274d * s(m - 2 * e) + 0.658d * s(2 * e) - 0.186d * s(g)
            + 0.214d * s(2 * m) - 0.114d * s(2 * f);
        var moonLat = 5.128d * s(f) + 0.281d * s(m + f) - 0.278d * s(f - m) - 0.173d * s(f - 2 * e);

        moon = place(d, lat, lon, moonLon, moonLat, 0.125d);
        sun = place(d, lat, lon, sunLon, 0.0d, -0.833d);
        mode = _height > 3 ? DAY : (_height > -6 ? DUSK : NIGHT);

        var phase = wrap(moonLon - sunLon); // 0 new, 180 full
        var k = c(phase);
        if (sun != null || (1 - k) / 2 <= 0.03) {
            moon = null;
        }
        _rows = [];
        for (var y = -MOON_R; y <= MOON_R; y++) {
            var w = Math.sqrt(MOON_R * MOON_R + 6 - y * y);
            _rows.add(phase < 180 ? [Math.round(w * k).toNumber(), Math.round(w).toNumber()]
                : [-Math.round(w).toNumber(), Math.round(-w * k).toNumber()]);
        }
    }

    // Screen position on an arc from rising (left) to setting (right), or null when down.
    private function place(d, lat, lon, bodyLon, bodyLat, horizon) {
        var ra = Math.atan2(s(bodyLon) * c(23.439d) - s(bodyLat) / c(bodyLat) * s(23.439d), c(bodyLon)) / RAD;
        var sinDec = s(bodyLat) * c(23.439d) + c(bodyLat) * s(23.439d) * s(bodyLon);
        var cosDec = Math.sqrt(1 - sinDec * sinDec);
        var hour = wrap(280.46062d + 360.98564737d * d + lon - ra + 180) - 180;
        _height = Math.asin(s(lat) * sinDec + c(lat) * cosDec * c(hour)) / RAD;
        var k = (s(horizon) - s(lat) * sinDec) / (c(lat) * cosDec);
        var half = k >= 1 ? 0.0d : (k <= -1 ? 180.0d : Math.acos(k) / RAD);
        if (hour.abs() >= half) {
            return null;
        }
        var part = (hour + half) / (2 * half);
        return [Math.round(18 + 84 * part).toNumber(), Math.round(76 - 46 * Math.sin(Math.PI * part)).toNumber()];
    }

    private function wrap(angle) {
        return angle - Math.floor(angle / 360) * 360;
    }

    private function s(angle) {
        return Math.sin(angle * RAD);
    }

    private function c(angle) {
        return Math.cos(angle * RAD);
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
            var row = y + i - MOON_R;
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
            var row = _rows[CRATERS[i + 1] + MOON_R];
            if (CRATERS[i] > row[0] + 1 && CRATERS[i] < row[1] - 1) {
                dc.drawPoint(x + CRATERS[i], y + CRATERS[i + 1]);
            }
        }
    }
}
