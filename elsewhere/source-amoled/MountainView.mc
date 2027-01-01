import Toybox.Graphics;
import Toybox.Lang;
import Toybox.System;
import Toybox.WatchUi;

// The AMOLED look. Positions are on the 260 grid of tools/make_color_art.py; Screen.at turns them into screen pixels.
// Asleep it shows only a few things on black, as these screens demand: see drawQuiet.
class MountainView extends FaceView {
    private const SUN_ICON = "S"; // its letter in the icon font; the others are 'a' plus the metric
    // Rise in pixels at the edge of the dial, following the edges of the time band.
    private const TIME_CURVE = Screen.at(20);
    private const VALUE_CURVE = Screen.at(28);
    private const FOREST = 1; // scenery number
    private const FRONT_TOP = 46 * Screen.SIZE / 260; // rounded down, as in tools/make_amoled_art.py
    private const SNOW_TOP = 4;
    private const TOP_ROW = Screen.at(18);
    private const TIME_ROW = Screen.at(159);
    private const VALUE_ROW = Screen.at(209);
    private const FOOTER_ROW = Screen.at(232);
    private const SNOW_SPAN = 132; // height the snow falls through before starting over
    private const SWAY = [0, 1, 2, 1];
    // Moving parts: every frame stacked in one picture, shown through a box x, y, w, h.
    private const HAMMOCK_BOX = [99, 102, 64, 21];
    private const POOL_LEFT_BOX = [8, 137, 65, 11];
    private const POOL_RIGHT_BOX = [172, 136, 67, 16];
    private const FIRE_BOX = [108, 90, 44, 58];
    private const SWING = [4, 5, 6, 7, 8, 8, 7, 6, 5, 4, 3, 2, 1, 0, 0, 1, 2, 3]; // frame order

    private var _scene = null;
    private var _front = null; // trees and ground, drawn again over the sun and moon
    private var _parts = null;
    private var _still = null; // the fire or hammock on black
    private var _flakes = null; // x, y, x, y, ... only loaded for the forest
    private var _timeFont;
    private var _medFont;
    private var _iconFont;

    function initialize() {
        FaceView.initialize();
    }

    function onLayout(dc) {
        _timeFont = WatchUi.loadResource(Rez.Fonts.Time);
        _medFont = WatchUi.loadResource(Rez.Fonts.Medium);
        _iconFont = WatchUi.loadResource(Rez.Fonts.Icons);
    }

    protected function loadArt(scene, mode) {
        _scene = null; // free the old pictures before loading the next
        _front = null;
        _parts = null;
        _still = null;
        _flakes = null;
        if (scene == FOREST) {
            _scene = WatchUi.loadResource([Rez.Drawables.Forest0, Rez.Drawables.Forest1, Rez.Drawables.Forest2][mode]);
            _front = WatchUi.loadResource([Rez.Drawables.ForestFront0, Rez.Drawables.ForestFront1, Rez.Drawables.ForestFront2][mode]);
            _parts = [WatchUi.loadResource([Rez.Drawables.Fire0, Rez.Drawables.Fire1, Rez.Drawables.Fire2][mode])];
            _still = WatchUi.loadResource(Rez.Drawables.ForestStill);
            _flakes = WatchUi.loadResource(Rez.JsonData.Flakes);
        } else {
            _scene = WatchUi.loadResource([Rez.Drawables.Bog0, Rez.Drawables.Bog1, Rez.Drawables.Bog2][mode]);
            _front = WatchUi.loadResource([Rez.Drawables.BogFront0, Rez.Drawables.BogFront1, Rez.Drawables.BogFront2][mode]);
            _still = WatchUi.loadResource(Rez.Drawables.BogStill);
            _parts = [
                WatchUi.loadResource([Rez.Drawables.Hammock0, Rez.Drawables.Hammock1, Rez.Drawables.Hammock2][mode]),
                WatchUi.loadResource([Rez.Drawables.PoolLeft0, Rez.Drawables.PoolLeft1, Rez.Drawables.PoolLeft2][mode]),
                WatchUi.loadResource([Rez.Drawables.PoolRight0, Rez.Drawables.PoolRight1, Rez.Drawables.PoolRight2][mode])
            ];
        }
    }

    function onUpdate(dc) {
        var clock = System.getClockTime();
        refresh(clock);

        dc.clearClip();
        if (isQuiet()) {
            drawQuiet(dc, clock);
            return;
        }
        dc.drawBitmap(0, 0, _scene);
        _sky.draw(dc);
        dc.drawBitmap(0, FRONT_TOP, _front);
        if (_sceneId == FOREST) {
            drawPart(dc, _parts[0], FIRE_BOX, _frame % 6);
            drawSnow(dc);
        } else {
            drawPart(dc, _parts[0], HAMMOCK_BOX, SWING[_frame % SWING.size()]);
            drawPart(dc, _parts[1], POOL_LEFT_BOX, _frame % 13);
            drawPart(dc, _parts[2], POOL_RIGHT_BOX, _frame % 13);
        }
        drawTop(dc, _mode == Sky.DAY ? Graphics.COLOR_BLACK : Graphics.COLOR_WHITE);
        drawTime(dc, clock, Graphics.COLOR_BLACK);
        drawValues(dc);
        drawFooter(dc);
    }

    // Asleep, or shown while the watch is saving power.
    private function isQuiet() {
        return !_awake || (System has :getDisplayMode && System.getDisplayMode() != System.DISPLAY_MODE_HIGH_POWER);
    }

    // The always-on screen. Garmin turns it off if over a tenth of the pixels are lit, or any for over three minutes.
    // So every other line stays black, and the lines swap each minute.
    private function drawQuiet(dc, clock) {
        dc.setColor(Graphics.COLOR_BLACK, Graphics.COLOR_BLACK);
        dc.clear();
        var box = _sceneId == FOREST ? FIRE_BOX : HAMMOCK_BOX;
        dc.drawBitmap(box[0] * Screen.SIZE / 260, box[1] * Screen.SIZE / 260, _still);
        drawTop(dc, Graphics.COLOR_LT_GRAY);
        drawTime(dc, clock, Graphics.COLOR_WHITE);
        dc.setColor(Graphics.COLOR_BLACK, Graphics.COLOR_TRANSPARENT);
        for (var y = clock.min % 2; y < Screen.SIZE; y += 2) {
            dc.fillRectangle(0, y, Screen.SIZE, 1);
        }
    }

    // The box is widened to whole screen pixels, as in tools/make_amoled_art.py.
    private function drawPart(dc, strip, box, k) {
        var x = box[0] * Screen.SIZE / 260;
        var y = box[1] * Screen.SIZE / 260;
        var height = ((box[1] + box[3]) * Screen.SIZE + 259) / 260 - y;
        dc.setClip(x, y, ((box[0] + box[2]) * Screen.SIZE + 259) / 260 - x, height);
        dc.drawBitmap(x, y - k * height, strip);
        dc.clearClip();
    }

    // Worked out on the 260 grid.
    private function drawSnow(dc) {
        dc.setColor(Graphics.COLOR_WHITE, Graphics.COLOR_TRANSPARENT);
        var one = Screen.at(1);
        var two = Screen.at(2);
        for (var i = 0; i < _flakes.size() / 2; i++) {
            var kind = i % 5; // 0-2 square, 3-4 star
            var fall = _flakes[2 * i + 1];
            var row = SNOW_TOP + (fall + _frame * (kind < 3 ? 1 : 2)) % SNOW_SPAN;
            var column = _flakes[2 * i] + SWAY[(row / 10 + i) % 4];
            var dx = column - 130;
            var dy = row - 130;
            var x = Screen.at(column);
            var y = Screen.at(row);
            // Not outside the dial, on the time band, or over the fire, the top value, the sun or the moon.
            if (dx * dx + dy * dy > 16384 || row > 150 - 20 * dx * dx / 16384 || dx * dx + (dy + 2) * (dy + 2) < 676
                || (row > 12 && row < 40 && dx > -64 && dx < 64)
                || covers(_sky.sun, x, y) || covers(_sky.moon, x, y)) {
                continue;
            }
            if (kind < 3) {
                dc.fillRectangle(x, y, two, two);
            } else {
                dc.fillRectangle(x - one, y, 3 * one, one);
                dc.fillRectangle(x, y - one, one, 3 * one);
            }
        }
    }

    private function covers(body, x, y) {
        return body != null && (x - body[0]) * (x - body[0]) + (y - body[1]) * (y - body[1]) < Screen.at(19) * Screen.at(19);
    }

    // The third value, at the top of the sky.
    private function drawTop(dc, color) {
        if (_values[2] == Metrics.OFF) {
            return;
        }
        dc.setColor(color, Graphics.COLOR_TRANSPARENT);
        if (_values[2] == Metrics.DATE) {
            dc.drawText(Dial.CENTER + 1, TOP_ROW, _medFont, _metrics.longDate(), Graphics.TEXT_JUSTIFY_CENTER);
            return;
        }
        var icon = iconOf(_values[2]);
        var text = _metrics.text(_values[2]);
        var gap = dc.getTextWidthInPixels(icon, _iconFont) + Screen.at(5);
        var x = Dial.CENTER + 1 - (gap + dc.getTextWidthInPixels(text, _medFont)) / 2;
        dc.drawText(x, TOP_ROW, _iconFont, icon, Graphics.TEXT_JUSTIFY_LEFT);
        dc.drawText(x + gap, TOP_ROW, _medFont, text, Graphics.TEXT_JUSTIFY_LEFT);
    }

    private function drawTime(dc, clock, color) {
        var time = _metrics.formatTime(clock.hour, clock.min, true);
        var width = dc.getTextWidthInPixels(time, _timeFont) - Screen.at(5); // without the gap after the last digit
        var left = Dial.CENTER - width / 2;
        var pieces = [[left, TIME_ROW, _timeFont, time]];
        if (!isQuiet()) { // while asleep the face is redrawn only once a minute
            pieces.add([left + width + Screen.at(5), TIME_ROW + Screen.at(21), _medFont, clock.sec.format("%02d")]);
        }
        dc.setColor(color, Graphics.COLOR_TRANSPARENT);
        drawCurved(dc, pieces, TIME_CURVE);
    }

    // The first two values, left and right under the time.
    private function drawValues(dc) {
        if (_values[0] != Metrics.OFF) {
            var text = _metrics.text(_values[0]);
            var x = Dial.CENTER - Screen.at(10) - dc.getTextWidthInPixels(text, _medFont);
            drawValue(dc, x, x - Screen.at(4) - dc.getTextWidthInPixels(iconOf(_values[0]), _iconFont), _values[0], text);
        }
        if (_values[1] != Metrics.OFF) {
            var icon = Dial.CENTER + Screen.at(12);
            drawValue(dc, icon + Screen.at(4) + dc.getTextWidthInPixels(iconOf(_values[1]), _iconFont), icon, _values[1], _metrics.text(_values[1]));
        }
    }

    private function drawValue(dc, x, iconX, metric, text) {
        dc.setColor(Graphics.COLOR_LT_GRAY, Graphics.COLOR_TRANSPARENT);
        drawCurved(dc, [[iconX, VALUE_ROW + Screen.at(1), _iconFont, iconOf(metric)]], VALUE_CURVE);
        dc.setColor(Graphics.COLOR_WHITE, Graphics.COLOR_TRANSPARENT);
        drawCurved(dc, [[x, VALUE_ROW, _medFont, text]], VALUE_CURVE);
    }

    // The date needs no icon and has none in the font.
    private function iconOf(metric) {
        return metric == Metrics.DATE ? "" : ('a'.toNumber() + metric).toChar().toString();
    }

    private function drawFooter(dc) {
        if (_footer == Metrics.OFF) {
            return;
        }
        if (_footer == Metrics.SUN) {
            var rise = _metrics.sunrise();
            dc.setColor(Graphics.COLOR_LT_GRAY, Graphics.COLOR_TRANSPARENT);
            drawCurved(dc, [[Dial.CENTER - Screen.at(9), FOOTER_ROW + Screen.at(2), _iconFont, SUN_ICON]], VALUE_CURVE);
            dc.setColor(Graphics.COLOR_WHITE, Graphics.COLOR_TRANSPARENT);
            drawCurved(dc, [
                [Dial.CENTER - Screen.at(12) - dc.getTextWidthInPixels(rise, _medFont), FOOTER_ROW, _medFont, rise],
                [Dial.CENTER + Screen.at(15), FOOTER_ROW, _medFont, _metrics.sunset()]
            ], VALUE_CURVE);
            return;
        }
        var text = _metrics.text(_footer);
        dc.setColor(Graphics.COLOR_WHITE, Graphics.COLOR_TRANSPARENT);
        drawCurved(dc, [[Dial.CENTER + 1 - dc.getTextWidthInPixels(text, _medFont) / 2, FOOTER_ROW, _medFont, text]], VALUE_CURVE);
    }
}
