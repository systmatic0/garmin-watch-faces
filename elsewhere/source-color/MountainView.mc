import Toybox.Graphics;
import Toybox.Lang;
import Toybox.System;
import Toybox.WatchUi;

// The color look. Positions are on the 260 grid of tools/make_color_art.py; larger dials add Dial.EDGE.
class MountainView extends FaceView {
    private const SUN_ICON = "S"; // its letter in the icon font; the others are 'a' plus the metric
    // Rise in pixels at the edge of the dial, following the edges of the time band.
    private const TIME_CURVE = 20;
    private const VALUE_CURVE = 28;
    private const FOREST = 1; // scenery number
    private const FRONT_TOP = 46 + Dial.EDGE;
    private const SNOW_TOP = 4 + Dial.EDGE;
    private const TOP_ROW = 18 + Dial.EDGE;
    private const TIME_ROW = 159 + Dial.EDGE;
    private const VALUE_ROW = 209 + Dial.EDGE;
    private const FOOTER_ROW = 232 + Dial.EDGE;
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
        _flakes = null;
        if (scene == FOREST) {
            _scene = WatchUi.loadResource([Rez.Drawables.Forest0, Rez.Drawables.Forest1, Rez.Drawables.Forest2][mode]);
            _front = WatchUi.loadResource([Rez.Drawables.ForestFront0, Rez.Drawables.ForestFront1, Rez.Drawables.ForestFront2][mode]);
            _parts = [WatchUi.loadResource([Rez.Drawables.Fire0, Rez.Drawables.Fire1, Rez.Drawables.Fire2][mode])];
            _flakes = WatchUi.loadResource(Rez.JsonData.Flakes);
        } else {
            _scene = WatchUi.loadResource([Rez.Drawables.Bog0, Rez.Drawables.Bog1, Rez.Drawables.Bog2][mode]);
            _front = WatchUi.loadResource([Rez.Drawables.BogFront0, Rez.Drawables.BogFront1, Rez.Drawables.BogFront2][mode]);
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
        drawTop(dc);
        drawTime(dc, clock);
        drawValues(dc);
        drawFooter(dc);
    }

    private function drawPart(dc, strip, box, k) {
        var x = box[0] + Dial.EDGE;
        var y = box[1] + Dial.EDGE;
        dc.setClip(x, y, box[2], box[3]);
        dc.drawBitmap(x, y - k * box[3], strip);
        dc.clearClip();
    }

    private function drawSnow(dc) {
        dc.setColor(Graphics.COLOR_WHITE, Graphics.COLOR_TRANSPARENT);
        for (var i = 0; i < _flakes.size() / 2; i++) {
            var kind = i % 5; // 0-2 square, 3-4 star
            var fall = _flakes[2 * i + 1];
            var y = SNOW_TOP + (fall + _frame * (kind < 3 ? 1 : 2)) % SNOW_SPAN;
            var x = _flakes[2 * i] + SWAY[(y / 10 + i) % 4];
            var dx = x - Dial.CENTER;
            var dy = y - Dial.CENTER;
            // Not outside the dial, on the time band, or over the fire, the top value, the sun or the moon.
            if (dx * dx + dy * dy > (Dial.CENTER - 2) * (Dial.CENTER - 2) || y > TIME_ROW - 9 - liftAt(x, TIME_CURVE) || dx * dx + (dy + 2) * (dy + 2) < 676
                || (y > TOP_ROW - 6 && y < TOP_ROW + 22 && dx > -64 && dx < 64)
                || covers(_sky.sun, x, y) || covers(_sky.moon, x, y)) {
                continue;
            }
            if (kind < 3) {
                dc.fillRectangle(x, y, 2, 2);
            } else {
                dc.fillRectangle(x - 1, y, 3, 1);
                dc.fillRectangle(x, y - 1, 1, 3);
            }
        }
    }

    private function covers(body, x, y) {
        return body != null && (x - body[0]) * (x - body[0]) + (y - body[1]) * (y - body[1]) < 361;
    }

    // The third value, at the top of the sky.
    private function drawTop(dc) {
        if (_values[2] == Metrics.OFF) {
            return;
        }
        dc.setColor(_mode == Sky.DAY ? Graphics.COLOR_BLACK : Graphics.COLOR_WHITE, Graphics.COLOR_TRANSPARENT);
        if (_values[2] == Metrics.DATE) {
            dc.drawText(Dial.CENTER + 1, TOP_ROW, _medFont, _metrics.longDate(), Graphics.TEXT_JUSTIFY_CENTER);
            return;
        }
        var icon = iconOf(_values[2]);
        var text = _metrics.text(_values[2]);
        var gap = dc.getTextWidthInPixels(icon, _iconFont) + 5;
        var x = Dial.CENTER + 1 - (gap + dc.getTextWidthInPixels(text, _medFont)) / 2;
        dc.drawText(x, TOP_ROW, _iconFont, icon, Graphics.TEXT_JUSTIFY_LEFT);
        dc.drawText(x + gap, TOP_ROW, _medFont, text, Graphics.TEXT_JUSTIFY_LEFT);
    }

    private function drawTime(dc, clock) {
        var time = _metrics.formatTime(clock.hour, clock.min, true);
        var width = dc.getTextWidthInPixels(time, _timeFont) - 5; // without the gap after the last digit
        var left = Dial.CENTER - width / 2;
        var pieces = [[left, TIME_ROW, _timeFont, time]];
        if (_awake) { // while asleep the face is redrawn only once a minute
            var sec = clock.sec.format("%02d");
            left += width + 5;
            pieces.add([left, TIME_ROW + 21, _medFont, sec]);
            dc.setColor(Graphics.COLOR_WHITE, Graphics.COLOR_TRANSPARENT); // clear the shading behind them
            var end = left + dc.getTextWidthInPixels(sec, _medFont) + 1;
            for (var x = left - 2; x < end; x++) {
                dc.fillRectangle(x, TIME_ROW + 19 - liftAt(x, TIME_CURVE), 1, 19);
            }
        }
        dc.setColor(Graphics.COLOR_BLACK, Graphics.COLOR_TRANSPARENT);
        drawCurved(dc, pieces, TIME_CURVE);
    }

    // The first two values, left and right under the time.
    private function drawValues(dc) {
        if (_values[0] != Metrics.OFF) {
            var text = _metrics.text(_values[0]);
            var x = Dial.CENTER - 10 - dc.getTextWidthInPixels(text, _medFont);
            drawValue(dc, x, x - 4 - dc.getTextWidthInPixels(iconOf(_values[0]), _iconFont), _values[0], text);
        }
        if (_values[1] != Metrics.OFF) {
            var icon = Dial.CENTER + 12;
            drawValue(dc, icon + 4 + dc.getTextWidthInPixels(iconOf(_values[1]), _iconFont), icon, _values[1], _metrics.text(_values[1]));
        }
    }

    private function drawValue(dc, x, iconX, metric, text) {
        dc.setColor(Graphics.COLOR_LT_GRAY, Graphics.COLOR_TRANSPARENT);
        drawCurved(dc, [[iconX, VALUE_ROW + 1, _iconFont, iconOf(metric)]], VALUE_CURVE);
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
            drawCurved(dc, [[Dial.CENTER - 9, FOOTER_ROW + 2, _iconFont, SUN_ICON]], VALUE_CURVE);
            dc.setColor(Graphics.COLOR_WHITE, Graphics.COLOR_TRANSPARENT);
            drawCurved(dc, [
                [Dial.CENTER - 12 - dc.getTextWidthInPixels(rise, _medFont), FOOTER_ROW, _medFont, rise],
                [Dial.CENTER + 15, FOOTER_ROW, _medFont, _metrics.sunset()]
            ], VALUE_CURVE);
            return;
        }
        var text = _metrics.text(_footer);
        dc.setColor(Graphics.COLOR_WHITE, Graphics.COLOR_TRANSPARENT);
        drawCurved(dc, [[Dial.CENTER + 1 - dc.getTextWidthInPixels(text, _medFont) / 2, FOOTER_ROW, _medFont, text]], VALUE_CURVE);
    }
}
