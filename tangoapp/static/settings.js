// Tango settings, saved on this device only.
(function () {
    "use strict";
    const KEY = "tango-settings-v1";
    const DEFAULTS = { sound: true, volume: 0.6, goal: 20, seasonal: true, missedSeconds: 4, newPerDay: 10 };

    // All settings: what was saved on this phone, with defaults for the rest.
    function read() {
        try {
            const saved = JSON.parse(localStorage.getItem(KEY) || "{}");
            return { ...DEFAULTS, ...(saved && typeof saved === "object" ? saved : {}) };
        } catch (error) {
            return { ...DEFAULTS };
        }
    }

    // Change one setting and save it.
    function set(key, value) {
        const settings = read();
        settings[key] = value;
        try { localStorage.setItem(KEY, JSON.stringify(settings)); } catch (error) {}
        return settings;
    }

    window.TangoSettings = { get: key => read()[key], all: read, set, DEFAULTS };
})();
