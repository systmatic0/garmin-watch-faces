import Toybox.Application;
import Toybox.Lang;
import Toybox.WatchUi;

class MountainApp extends Application.AppBase {
    private var _view = null;

    function initialize() {
        AppBase.initialize();
    }

    function getInitialView() {
        _view = new MountainView();
        return [_view];
    }

    // The menu opened on the watch from the watch face's settings.
    function getSettingsView() {
        var menu = new SettingsMenu();
        return [menu, new SettingsDelegate(menu)];
    }

    function onSettingsChanged() {
        if (_view != null) {
            _view.loadSettings();
        }
        WatchUi.requestUpdate();
    }
}
