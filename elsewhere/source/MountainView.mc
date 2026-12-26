import Toybox.Graphics;
import Toybox.Lang;
import Toybox.System;
import Toybox.Time;
import Toybox.Timer;
import Toybox.WatchUi;

// Positions here must match the layout section of tools/make_art.py.
class MountainView extends WatchUi.WatchFace {
    private const SUN_ICON = "J"; // its letter in the icon font
    // Rise in pixels at the edge of the dial, following the edges of the time band.
    private const TIME_CURVE = 14;
    private const FOOTER_CURVE = 20;
    private const ROW_STEP = 18; // between rows in the round window
    private const FOREST = 1; // scenery number
    private const SNOW_TOP = 5;
    private const SNOW_SPAN = 90; // height the snow falls through before starting over; a multiple of 18 and 6 keeps all loops smooth
    private const SWAY = [0, 1, 2, 1];

    private var _metrics;
    private var _sky;
    private var _front = null; // trees and ground, drawn again over the sun and moon
    private var _mode = -1; // day, dusk or night picture now loaded
    private var _scene = null;
    private var _sceneId = -1;
    private var _values = []; // the metrics in the round window
    private var _footer = 0;
    private var _timeFont;
    private var _medFont;
    private var _iconFont;
    private var _lastMinute = -1;
    // Moving parts: every frame stacked in one picture, shown through a box x, y, w, h.
    private const HAMMOCK_BOX = [64, 72, 41, 14];
    private const POOL_LEFT_BOX = [8, 95, 37, 7];
    private const POOL_RIGHT_BOX = [112, 94, 53, 12];
    private const FIRE_BOX = [75, 74, 27, 28];
    private const SWING = [3, 4, 5, 6, 6, 6, 6, 5, 4, 3, 2, 1, 0, 0, 0, 0, 1, 2]; // frame order
    private var _parts = null;
    private var _flakes = null; // x, y, x, y, ... only loaded for the forest
    private var _frame = 0;
    private var _timer = null;
    private var _awake = true;

    function initialize() {
        WatchFace.initialize();
        _metrics = new Metrics();
        _sky = new Sky();
    }

    function onLayout(dc) {
        _timeFont = WatchUi.loadResource(Rez.Fonts.Time);
        _medFont = WatchUi.loadResource(Rez.Fonts.Medium);
        _iconFont = WatchUi.loadResource(Rez.Fonts.Icons);
    }

    // Also runs when returning from the settings menu.
    function onShow() {
        _awake = true; // the user has just come here, so the watch is awake
        loadSettings();
        updateTimer(true);
    }

    function onHide() {
        updateTimer(false);
    }

    // Garmin allows animation only from here until onEnterSleep, about ten seconds.
    function onExitSleep() {
        _awake = true;
        updateTimer(true);
        onTick(); // move at once, not after the first timer step
    }

    function onEnterSleep() {
        _awake = false;
        updateTimer(false);
        WatchUi.requestUpdate();
    }

    private function updateTimer(visible) {
        var run = visible && _awake;
        if (run && _timer == null) {
            _timer = new Timer.Timer();
            _timer.start(method(:onTick), 200, true);
        } else if (!run && _timer != null) {
            _timer.stop();
            _timer = null;
        }
    }

    function onTick() as Void {
        _frame = (_frame + 1) % SNOW_SPAN;
        WatchUi.requestUpdate();
    }

    function loadSettings() {
        _values = [Settings.get(1), Settings.get(2), Settings.get(3)];
        _footer = Settings.get(4);
        var id = Settings.get(0);
        if (id != _sceneId) {
            _sceneId = id;
            _mode = -1;
            _flakes = id == FOREST ? WatchUi.loadResource(Rez.JsonData.Flakes) : null;
        }
        updateSky();
    }

    // Moves the sun and moon, and loads other pictures when the light has changed.
    private function updateSky() {
        var place = _metrics.position();
        _sky.update(Time.now().value(), place[0], place[1]);
        var mode = _sky.mode;
        if (mode == _mode) {
            return;
        }
        _scene = null; // free the old pictures before loading the next
        _front = null;
        _scene = WatchUi.loadResource((_sceneId == FOREST
            ? [Rez.Drawables.Forest0, Rez.Drawables.Forest1, Rez.Drawables.Forest2]
            : [Rez.Drawables.Bog0, Rez.Drawables.Bog1, Rez.Drawables.Bog2])[mode]);
        _front = WatchUi.loadResource((_sceneId == FOREST
            ? [Rez.Drawables.ForestFront0, Rez.Drawables.ForestFront1, Rez.Drawables.ForestFront2]
            : [Rez.Drawables.BogFront0, Rez.Drawables.BogFront1, Rez.Drawables.BogFront2])[mode]);
        _parts = null;
        if (_sceneId == FOREST) {
            _parts = [WatchUi.loadResource([Rez.Drawables.Fire0, Rez.Drawables.Fire1, Rez.Drawables.Fire2][mode])];
        } else {
            _parts = [
                WatchUi.loadResource([Rez.Drawables.Hammock0, Rez.Drawables.Hammock1, Rez.Drawables.Hammock2][mode]),
                WatchUi.loadResource([Rez.Drawables.PoolLeft0, Rez.Drawables.PoolLeft1, Rez.Drawables.PoolLeft2][mode]),
                WatchUi.loadResource([Rez.Drawables.PoolRight0, Rez.Drawables.PoolRight1, Rez.Drawables.PoolRight2][mode])
            ];
        }
        _mode = mode;
    }

    function onUpdate(dc) {
        var clock = System.getClockTime();
        if (clock.min != _lastMinute) {
            _lastMinute = clock.min;
            _metrics.refresh();
            loadSettings();
        }

        dc.clearClip();
        dc.drawBitmap(0, 0, _scene);
        _sky.draw(dc);
        dc.drawBitmap(0, 40, _front);
        drawParts(dc);
        if (_flakes != null) {
            drawSnow(dc);
        }

        dc.setColor(Graphics.COLOR_BLACK, Graphics.COLOR_TRANSPARENT);
        var time = _metrics.formatTime(clock.hour, clock.min, true);
        var width = dc.getTextWidthInPixels(time, _timeFont);
        var pieces = [[90 - width / 2, 118, _timeFont, time]];
        if (_awake) { // while asleep the face is redrawn only once a minute
            var left = 90 - width / 2 + width;
            var sec = clock.sec.format("%02d");
            pieces.add([left, 129, _medFont, sec]);
            dc.setColor(Graphics.COLOR_WHITE, Graphics.COLOR_TRANSPARENT); // clear the shading behind them
            var end = left + dc.getTextWidthInPixels(sec, _medFont) + 1;
            for (var x = left - 2; x < end; x++) {
                dc.fillRectangle(x, 127 - liftAt(x, TIME_CURVE), 1, 15);
            }
            dc.setColor(Graphics.COLOR_BLACK, Graphics.COLOR_TRANSPARENT);
        }
        drawCurved(dc, pieces, TIME_CURVE);

        drawLabels(dc);
        drawFooter(dc);
    }

    private function drawParts(dc) {
        if (_sceneId == FOREST) {
            drawPart(dc, _parts[0], FIRE_BOX, _frame % 6);
        } else {
            var ripple = _frame / 2 % 9;
            drawPart(dc, _parts[0], HAMMOCK_BOX, SWING[_frame % SWING.size()]);
            drawPart(dc, _parts[1], POOL_LEFT_BOX, ripple);
            drawPart(dc, _parts[2], POOL_RIGHT_BOX, ripple);
        }
    }

    private function drawPart(dc, strip, box, k) {
        dc.setClip(box[0], box[1], box[2], box[3]);
        dc.drawBitmap(box[0], box[1] - k * box[3], strip);
        dc.clearClip();
    }

    // White flakes with a dark rim, so they show over the branches.
    private function drawSnow(dc) {
        var count = _flakes.size() / 2;
        for (var i = 0; i < count; i++) {
            var kind = i % 5; // 0-2 dot, 3 square, 4 star
            var y = SNOW_TOP + (_flakes[2 * i + 1] + _frame * (kind < 3 ? 1 : 2)) % SNOW_SPAN;
            var x = _flakes[2 * i] + SWAY[(y / 8 + i) % 4];
            // Not on the ground, outside the dial, or over the fire.
            var off = (x - 88).abs();
            if (y > (off < 48 ? 82 + off / 8 : 88)
                || (x - 87) * (x - 87) + (y - 87) * (y - 87) > 6400
                || off * off + (y - 93) * (y - 93) < 289
                || covers(_sky.sun, x, y) || covers(_sky.moon, x, y)) {
                continue;
            }
            if (_mode == Sky.DAY) { // dark rims would look like rings on a light sky
                dc.setColor(Graphics.COLOR_WHITE, Graphics.COLOR_TRANSPARENT);
                dc.fillRectangle(x, y, kind < 3 ? 2 : 3, kind < 3 ? 2 : 3);
                continue;
            }
            dc.setColor(Graphics.COLOR_BLACK, Graphics.COLOR_TRANSPARENT);
            var size = kind < 3 ? 3 : (kind == 3 ? 4 : 5);
            var corner = kind == 4 ? 2 : 1;
            dc.fillRectangle(x - corner, y - corner, size, size);
            dc.setColor(Graphics.COLOR_WHITE, Graphics.COLOR_TRANSPARENT);
            if (kind < 3) {
                dc.drawPoint(x, y);
            } else if (kind == 3) {
                dc.fillRectangle(x, y, 2, 2);
            } else {
                dc.fillRectangle(x - 1, y, 3, 1);
                dc.fillRectangle(x, y - 1, 1, 3);
            }
        }
    }

    private function covers(body, x, y) {
        return body != null && (x - body[0]) * (x - body[0]) + (y - body[1]) * (y - body[1]) < 200;
    }

    // In the round window: as few rows as the circle has room for, in the order chosen.
    private function drawLabels(dc) {
        var texts = [];
        for (var i = 0; i < _values.size(); i++) {
            if (_values[i] != Metrics.OFF) {
                texts.add(_metrics.text(_values[i]));
            }
        }
        var rows = wrap(dc, texts);
        var y = 25 - (rows.size() - 1) * ROW_STEP / 2;
        for (var i = 0; i < rows.size(); i++) {
            drawPatches(dc, rows[i], y);
            y += ROW_STEP;
        }
    }

    // Groups the texts into rows.
    private function wrap(dc, texts) {
        var n = texts.size();
        if (n == 0) {
            return [];
        }
        var ways = [[texts]];
        if (n == 3) {
            ways.add([[texts[0]], [texts[1], texts[2]]]);
            ways.add([[texts[0], texts[1]], [texts[2]]]);
        }
        for (var i = 0; i < ways.size(); i++) {
            var rows = ways[i];
            var limit = rows.size() == 1 ? 59 : 57;
            var fits = true;
            for (var k = 0; k < rows.size(); k++) {
                fits = fits && rowWidth(dc, rows[k]) <= limit;
            }
            if (fits) {
                return rows;
            }
        }
        var single = [];
        for (var i = 0; i < n; i++) {
            single.add([texts[i]]);
        }
        return single;
    }

    // Each text sits on a patch 7 wider than itself, with 2 between patches.
    private function rowWidth(dc, row) {
        var width = -2;
        for (var i = 0; i < row.size(); i++) {
            width += dc.getTextWidthInPixels(row[i], _medFont) + 9;
        }
        return width;
    }

    // Black on white patches, so it stays readable over any sky.
    private function drawPatches(dc, row, y) {
        var x = 144 - rowWidth(dc, row) / 2;
        for (var i = 0; i < row.size(); i++) {
            var width = dc.getTextWidthInPixels(row[i], _medFont) + 7;
            dc.setColor(Graphics.COLOR_WHITE, Graphics.COLOR_TRANSPARENT);
            dc.fillRoundedRectangle(x, y - 3, width, 17, 4);
            dc.setColor(Graphics.COLOR_BLACK, Graphics.COLOR_TRANSPARENT);
            dc.drawText(x + 4, y, _medFont, row[i], Graphics.TEXT_JUSTIFY_LEFT);
            x += width + 2;
        }
    }

    private function drawFooter(dc) {
        if (_footer == Metrics.OFF) {
            return;
        }
        dc.setColor(Graphics.COLOR_WHITE, Graphics.COLOR_TRANSPARENT);
        var pieces;
        if (_footer == Metrics.SUN) {
            var rise = _metrics.sunrise();
            pieces = [
                [78 - dc.getTextWidthInPixels(rise, _medFont), 154, _medFont, rise],
                [80, 153, _iconFont, SUN_ICON],
                [100, 154, _medFont, _metrics.sunset()]
            ];
        } else {
            var text = _metrics.text(_footer);
            pieces = [[88 - dc.getTextWidthInPixels(text, _medFont) / 2, 154, _medFont, text]];
        }
        drawCurved(dc, pieces, FOOTER_CURVE);
    }

    // Draws [x, y, font, text] pieces bent into a bowl. Neighbouring columns with
    // the same lift share one clipped strip, so this takes only about ten passes.
    private function drawCurved(dc, pieces, curve) {
        var last = pieces[pieces.size() - 1];
        var end = last[0] + dc.getTextWidthInPixels(last[3], last[2]);
        var x = pieces[0][0];
        while (x < end) {
            var lift = liftAt(x, curve);
            var next = x + 1;
            while (next < end && liftAt(next, curve) == lift) {
                next++;
            }
            dc.setClip(x, 100, next - x, 76);
            for (var i = 0; i < pieces.size(); i++) {
                var p = pieces[i];
                dc.drawText(p[0], p[1] - lift, p[2], p[3], Graphics.TEXT_JUSTIFY_LEFT);
            }
            x = next;
        }
        dc.clearClip();
    }

    private function liftAt(x, curve) {
        return (curve * (x - 88) * (x - 88) + 3698) / 7396; // 7396 = 86 squared; rounds to nearest
    }
}
