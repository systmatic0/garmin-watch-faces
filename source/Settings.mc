import Toybox.Application;
import Toybox.Lang;
import Toybox.WatchUi;

// Order here is the stored value: keep in step with Metrics.mc and resources/settings.
module Settings {
    const KEYS = ["scene", "top", "ring", "third", "footer"];

    function slotNames() {
        return [Rez.Strings.Slot0, Rez.Strings.Slot1, Rez.Strings.Slot2, Rez.Strings.Slot3, Rez.Strings.Slot4];
    }

    function optionNames(slot) {
        if (slot == 0) {
            return [Rez.Strings.Scene0, Rez.Strings.Scene1];
        }
        return [
            Rez.Strings.Metric0, Rez.Strings.Metric1, Rez.Strings.Metric2, Rez.Strings.Metric3,
            Rez.Strings.Metric4, Rez.Strings.Metric5, Rez.Strings.Metric6, Rez.Strings.Metric7,
            Rez.Strings.Metric8, Rez.Strings.Metric9, Rez.Strings.Metric10, Rez.Strings.Metric11,
            Rez.Strings.Metric12
        ];
    }

    // Picture of a scenery, for the round window beside the menus.
    function sceneIcon(scene) {
        return [Rez.Drawables.LauncherIcon, Rez.Drawables.ForestIcon][scene];
    }

    // Stored choice for a slot, or its default if the stored value is unusable.
    function get(slot) {
        var value = Application.Properties.getValue(KEYS[slot]);
        if (value instanceof Lang.Number && value >= 0 && value < optionNames(slot).size()) {
            return value;
        }
        return [0, 1, 2, 12, 10][slot];
    }

    function set(slot, value) {
        Application.Properties.setValue(KEYS[slot], value);
    }
}

// Top level: one row per slot, showing its current choice.
class SettingsMenu extends WatchUi.Menu2 {
    function initialize() {
        Menu2.initialize({:title => Rez.Strings.MenuTitle, :icon => Settings.sceneIcon(Settings.get(0))});
        var names = Settings.slotNames();
        for (var i = 0; i < names.size(); i++) {
            addItem(new WatchUi.MenuItem(names[i], Settings.optionNames(i)[Settings.get(i)], i, null));
        }
    }
}

class SettingsDelegate extends WatchUi.Menu2InputDelegate {
    private var _menu;

    function initialize(menu) {
        Menu2InputDelegate.initialize();
        _menu = menu;
    }

    function onSelect(item) {
        var slot = item.getId();
        var menu = new WatchUi.Menu2({:title => Settings.slotNames()[slot], :icon => Settings.sceneIcon(Settings.get(0))});
        var options = Settings.optionNames(slot);
        for (var i = 0; i < options.size(); i++) {
            menu.addItem(new WatchUi.MenuItem(options[i], null, i, slot == 0 ? {:icon => Settings.sceneIcon(i)} : null));
        }
        menu.setFocus(Settings.get(slot));
        WatchUi.pushView(menu, new OptionDelegate(slot, item, _menu), WatchUi.SLIDE_LEFT);
    }
}

class OptionDelegate extends WatchUi.Menu2InputDelegate {
    private var _slot;
    private var _parent;
    private var _menu;

    function initialize(slot, parent, menu) {
        Menu2InputDelegate.initialize();
        _slot = slot;
        _parent = parent;
        _menu = menu;
    }

    function onSelect(item) {
        Settings.set(_slot, item.getId());
        _parent.setSubLabel(Settings.optionNames(_slot)[item.getId()]);
        _menu.setIcon(Settings.sceneIcon(Settings.get(0)));
        Application.getApp().onSettingsChanged();
        WatchUi.popView(WatchUi.SLIDE_RIGHT);
    }
}
