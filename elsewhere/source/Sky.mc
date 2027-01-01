import Toybox.Lang;
import Toybox.Math;

// Works out where the sun and moon really are. SkyView draws them. Mirrors heavens() in tools/make_art.py.
class Sky {
    enum { DAY, DUSK, NIGHT }
    private const RAD = 0.017453292519943295d;

    var mode = DAY;
    var sun = null; // [x, y], or null when below the horizon
    var moon = null; // the same; also null while the sun is up or when too thin to see
    protected var _rows = []; // left and right edge of the lit part, for each line of the moon
    protected var _height = 0.0; // of the last body placed, in degrees: after update, the sun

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
        for (var y = -Dial.MOON_R; y <= Dial.MOON_R; y++) {
            var w = Math.sqrt(Dial.MOON_R * Dial.MOON_R + Dial.MOON_ROUND - y * y);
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
        return [Math.round(Dial.PATH_LEFT + Dial.PATH_WIDTH * part).toNumber(), Math.round(Dial.PATH_BASE - Dial.PATH_RISE * Math.sin(Math.PI * part)).toNumber()];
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
}
