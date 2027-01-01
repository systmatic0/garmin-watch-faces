import Toybox.Activity;
import Toybox.ActivityMonitor;
import Toybox.Application;
import Toybox.Lang;
import Toybox.Position;
import Toybox.SensorHistory;
import Toybox.System;
import Toybox.Time;
import Toybox.Time.Gregorian;
import Toybox.Weather;

// Reads the watch's data and formats it for display.
class Metrics {
    enum {
        OFF, STEPS, BODY_BATTERY, HEART_RATE, BATTERY, DATE,
        CALORIES, DISTANCE, FLOORS, ALTITUDE, SUN, NOTIFICATIONS, INTENSITY
    }
    private const DAYS = ["SUN", "MON", "TUE", "WED", "THU", "FRI", "SAT"];
    private const MONTHS = ["JAN", "FEB", "MAR", "APR", "MAY", "JUN", "JUL", "AUG", "SEP", "OCT", "NOV", "DEC"];

    // Slow-changing values, refreshed once a minute.
    private var _bodyBattery = null;
    private var _sunrise = "--:--";
    private var _sunset = "--:--";
    private var _nextSun = "--:--";
    private var _location = null;

    function initialize() {
    }

    function refresh() {
        _bodyBattery = readBodyBattery();
        updateSun();
    }

    // Latitude and longitude. Without any known location, a guess from the time zone.
    function position() {
        if (_location != null) {
            return _location.toDegrees();
        }
        return [50.0, System.getClockTime().timeZoneOffset / 240.0];
    }

    function sunrise() {
        return _sunrise;
    }

    function sunset() {
        return _sunset;
    }

    function weekday() {
        return DAYS[Gregorian.info(Time.now(), Time.FORMAT_SHORT).day_of_week - 1];
    }

    function dayOfMonth() {
        return Gregorian.info(Time.now(), Time.FORMAT_SHORT).day.toString();
    }

    function longDate() {
        return weekday() + " " + dayOfMonth() + " " + MONTHS[Gregorian.info(Time.now(), Time.FORMAT_SHORT).month - 1];
    }

    function text(metric) {
        var settings = System.getDeviceSettings();
        var day = ActivityMonitor.getInfo();
        switch (metric) {
            case STEPS: return orDashes(day.steps);
            case BODY_BATTERY: return _bodyBattery == null ? "--" : _bodyBattery + "%";
            case HEART_RATE: return orDashes(heartRate());
            case BATTERY: return System.getSystemStats().battery.format("%d") + "%";
            case DATE: return weekday() + " " + dayOfMonth();
            case CALORIES: return orDashes(day.calories);
            case FLOORS: return orDashes(day.floorsClimbed);
            case SUN: return _nextSun;
            case NOTIFICATIONS: return settings.notificationCount.toString();
            case INTENSITY: // this week's, vigorous minutes counted twice as Garmin does
                return day.activeMinutesWeek == null ? "--" : day.activeMinutesWeek.total + "'";
            case DISTANCE:
                if (day.distance == null) {
                    return "--";
                }
                var perUnit = settings.distanceUnits == System.UNIT_STATUTE ? 160934.4 : 100000.0;
                return (day.distance / perUnit).format("%.1f");
            case ALTITUDE:
                var info = Activity.getActivityInfo();
                if (info == null || info.altitude == null) {
                    return "--";
                }
                var scale = settings.elevationUnits == System.UNIT_STATUTE ? 3.28084 : 1.0;
                return (info.altitude * scale).format("%d");
        }
        return "";
    }

    private function orDashes(value) {
        return value == null ? "--" : value.toString();
    }

    // Null when there was no pulse in the last five minutes, e.g. the watch is off the wrist.
    private function heartRate() {
        var info = Activity.getActivityInfo();
        if (info != null && info.currentHeartRate != null) {
            return info.currentHeartRate;
        }
        var samples = ActivityMonitor.getHeartRateHistory(new Time.Duration(300), true);
        var sample = samples.next();
        while (sample != null) {
            if (sample.heartRate != null && sample.heartRate != ActivityMonitor.INVALID_HR_SAMPLE) {
                return sample.heartRate;
            }
            sample = samples.next();
        }
        return null;
    }

    // 0-100, or null when off the wrist: the history would still hold the last worn value.
    private function readBodyBattery() {
        if (heartRate() == null) {
            return null;
        }
        var samples = SensorHistory.getBodyBatteryHistory({
            :period => 10,
            :order => SensorHistory.ORDER_NEWEST_FIRST
        });
        if (samples == null) {
            return null;
        }
        var sample = samples.next();
        while (sample != null) {
            if (sample.data != null) {
                return sample.data.toNumber();
            }
            sample = samples.next();
        }
        return null;
    }

    private function updateSun() {
        _nextSun = "--:--";
        var location = findLocation();
        _location = location;
        if (location == null) {
            return;
        }
        // Noon avoids landing on the wrong calendar day.
        var noon = Time.today().add(new Time.Duration(12 * 3600));
        var rise = Weather.getSunrise(location, noon);
        var set = Weather.getSunset(location, noon);
        _sunrise = formatMoment(rise);
        _sunset = formatMoment(set);

        // For the single-value slots: whichever comes next.
        var now = Time.now();
        if (rise != null && now.lessThan(rise)) {
            _nextSun = _sunrise;
        } else if (set != null && now.lessThan(set)) {
            _nextSun = _sunset;
        } else {
            _nextSun = formatMoment(Weather.getSunrise(location, noon.add(new Time.Duration(86400))));
        }
    }

    // Last GPS fix or phone weather location; remembered so it survives restarts.
    private function findLocation() {
        var location = null;
        var info = Activity.getActivityInfo();
        if (info != null) {
            location = info.currentLocation;
        }
        if (!isValid(location)) {
            var conditions = Weather.getCurrentConditions();
            location = conditions == null ? null : conditions.observationLocationPosition;
        }
        var saved = Application.Storage.getValue("loc") as Lang.Array<Lang.Float> or Null;
        if (isValid(location)) {
            var deg = location.toDegrees();
            var now = [deg[0].toFloat(), deg[1].toFloat()];
            if (saved == null || (saved[0] - now[0]).abs() > 0.05 || (saved[1] - now[1]).abs() > 0.05) {
                Application.Storage.setValue("loc", now);
            }
            return location;
        }
        if (saved == null) {
            return null;
        }
        return new Position.Location({
            :latitude => saved[0],
            :longitude => saved[1],
            :format => :degrees
        });
    }

    // Garmin reports "no fix" as 0,0 or 180,180.
    private function isValid(location) {
        if (location == null) {
            return false;
        }
        var deg = location.toDegrees();
        return deg[0].abs() < 90 && !(deg[0].abs() < 0.001 && deg[1].abs() < 0.001);
    }

    private function formatMoment(moment) {
        if (moment == null) {
            return "--:--"; // e.g. polar day or night
        }
        var t = Gregorian.info(moment, Time.FORMAT_SHORT);
        return formatTime(t.hour, t.min, false);
    }

    function formatTime(hour, min, pad) {
        if (System.getDeviceSettings().is24Hour) {
            return hour.format(pad ? "%02d" : "%d") + ":" + min.format("%02d");
        }
        hour = hour % 12;
        return (hour == 0 ? 12 : hour).toString() + ":" + min.format("%02d");
    }
}
