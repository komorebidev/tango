// Tango sound effects: the ころころ set, made in the browser (no audio files, works offline).
// Respects the 効果音 setting and volume. iPhone may keep them quiet in silent mode.
(function () {
    "use strict";
    let ctx = null;
    let master = null;

    function audio() {
        if (!ctx) {
            const Context = window.AudioContext || window.webkitAudioContext;
            if (!Context) return null;
            ctx = new Context();
            master = ctx.createGain();
            master.connect(ctx.destination);
        }
        if (ctx.state === "suspended") ctx.resume();
        return ctx;
    }

    // iPhone only lets audio start after a tap: wake the audio on the first touch.
    ["pointerdown", "keydown"].forEach(type => {
        window.addEventListener(type, function unlock() {
            const settings = window.TangoSettings ? TangoSettings.all() : { sound: true };
            if (settings.sound) audio();
            window.removeEventListener(type, unlock, true);
        }, true);
    });

    function note(freq, start, dur, vol, to) {
        const c = audio();
        if (!c) return;
        const t = c.currentTime + start;
        const osc = c.createOscillator();
        const gain = c.createGain();
        osc.type = "triangle";
        osc.frequency.setValueAtTime(freq, t);
        if (to) osc.frequency.exponentialRampToValueAtTime(to, t + dur * 0.8);
        gain.gain.setValueAtTime(0.0001, t);
        gain.gain.exponentialRampToValueAtTime(vol, t + 0.008);
        gain.gain.exponentialRampToValueAtTime(0.0001, t + dur);
        osc.connect(gain);
        gain.connect(master);
        osc.start(t);
        osc.stop(t + dur + 0.05);
    }

    // Japanese five-note scale (ド レ ミ ソ ラ).
    const N = { G4: 392, A4: 440, C5: 523.25, D5: 587.33, E5: 659.25, G5: 783.99, A5: 880, C6: 1046.5, D6: 1174.66, E6: 1318.5, G6: 1568 };
    const SOUNDS = {
        correct: () => { note(N.D6, 0, 0.2, 0.25); note(N.G6, 0.07, 0.3, 0.22); },
        wrong: () => { note(N.A4, 0, 0.22, 0.28); note(N.G4, 0.09, 0.3, 0.26); },
        done: () => [N.C5, N.D5, N.E5, N.G5, N.A5, N.C6].forEach((f, i) => note(f, i * 0.07, 0.25, 0.2)),
        hop: () => note(N.E6, 0, 0.14, 0.2, N.A5 * 2)
    };

    function play(name, { force = false, volume = null } = {}) {
        const settings = window.TangoSettings ? TangoSettings.all() : { sound: true, volume: 0.6 };
        if (!force && !settings.sound) return;
        const sound = SOUNDS[name];
        const c = audio();
        if (!sound || !c) return;
        master.gain.value = Math.max(0, Math.min(1, volume ?? settings.volume)) * 0.9;
        try { sound(); } catch (error) {}
    }

    window.TangoSound = { play };
})();
