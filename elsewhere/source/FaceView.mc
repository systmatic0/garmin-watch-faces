import Toybox.Graphics;
import Toybox.Lang;
import Toybox.System;
import Toybox.Time;
import Toybox.Timer;
import Toybox.WatchUi;

// What every look shares: when to move, what is chosen, and curved text.
// Each look has its own MountainView, SkyView and Dial in source-mono or source-color.
class FaceView extends WatchUi.WatchFace {
    protected var _metrics;
    protected var _sky;
    protected var _mode = -1; // day, dusk or night picture now loaded
    protected var _sceneId = -1;
    protected var _values = []; // the three metrics
    protected var _footer = 0;
    protected var _frame = 0;
    protected var _awake = true;
    private var _lastMinute = -1;
    private var _timer = null;

    function initialize() {
        WatchFace.initialize();
        _metrics = new Metrics();
        _sky = new SkyView();
    }

    // Each look loads its pictures here, after letting go of the old ones.
    protected function loadArt(scene, mode) {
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
        _frame = (_frame + 1) % Dial.LOOP;
        WatchUi.requestUpdate();
    }

    function loadSettings() {
        _values = [Settings.get(1), Settings.get(2), Settings.get(3)];
        _footer = Settings.get(4);
        var id = Settings.get(0);
        if (id != _sceneId) {
            _sceneId = id;
            _mode = -1;
        }
        updateSky();
    }

    // Moves the sun and moon, and loads other pictures when the light has changed.
    private function updateSky() {
        var place = _metrics.position();
        _sky.update(Time.now().value(), place[0], place[1]);
        if (_sky.mode != _mode) {
            loadArt(_sceneId, _sky.mode);
            _mode = _sky.mode;
        }
    }

    protected function refresh(clock) {
        if (clock.min != _lastMinute) {
            _lastMinute = clock.min;
            _metrics.refresh();
            loadSettings();
        }
    }

    // Draws [x, y, font, text] pieces bent into a bowl. Neighbouring columns with
    // the same lift share one clipped strip, so this takes only about ten passes.
    protected function drawCurved(dc, pieces, curve) {
        var last = pieces[pieces.size() - 1];
        var end = last[0] + dc.getTextWidthInPixels(last[3], last[2]);
        var x = pieces[0][0];
        while (x < end) {
            var lift = liftAt(x, curve);
            var next = x + 1;
            while (next < end && liftAt(next, curve) == lift) {
                next++;
            }
            dc.setClip(x, Dial.TEXT_TOP, next - x, Dial.TEXT_HEIGHT);
            for (var i = 0; i < pieces.size(); i++) {
                var p = pieces[i];
                dc.drawText(p[0], p[1] - lift, p[2], p[3], Graphics.TEXT_JUSTIFY_LEFT);
            }
            x = next;
        }
        dc.clearClip();
    }

    protected function liftAt(x, curve) {
        return (curve * (x - Dial.CENTER) * (x - Dial.CENTER) + Dial.REACH / 2) / Dial.REACH; // rounds to nearest
    }
}
