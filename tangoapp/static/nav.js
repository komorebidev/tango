// Tango navigation: makes the app feel like one phone app.
//
// Home (/) is the "shell": it is loaded once and never reloads while you use the app.
// Every other page (記録, 読解, 検索, 追加, 設定, マスコット, a deck's word list) opens in
// a frame on top of Home and stays loaded in the background, so going back to it is
// instant and keeps where you were. The tab bar belongs to Home and never moves.
//
// This one file runs on every page, in one of three modes:
//   shell - Home, opened directly: owns the tab bar, the frames and the animations
//   frame - a page shown inside Home: hides its own tab bar, sends link taps to Home
//   page  - any other page opened directly (e.g. a bookmark of /stats): works as a
//           normal web page, links load normally
//
// Also, on every page: no pinch or double-tap zoom, buttons that shrink while pressed
// (CSS in tango.css), and, in the installed app, a swipe from the left edge to go back
// one step (the same place the ‹ button goes).
(function () {
    "use strict";

    const html = document.documentElement;

    // ----- Which mode -----
    let host = null;
    try {
        if (window.parent !== window && window.parent.TangoNav && window.parent.TangoNav.isShell) host = window.parent.TangoNav;
    } catch (error) { host = null; }
    const mode = host ? "frame" : (window.top === window && location.pathname === "/" ? "shell" : "page");
    html.classList.add("nav-mode-" + mode);

    // ----- Pages and how they relate -----
    // slot: one frame per kind of page. parent: where "back" goes. tab: which tab lights up.
    function slotOf(url) {
        const path = url.pathname.replace(/\/+$/, "") || "/";
        if (path === "/") return "home";
        if (path === "/stats") return "stats";
        if (path === "/reading") return "reading";
        if (path === "/vocabulary-search") return "search";
        if (path === "/add-vocabulary") return "add";
        if (path === "/settings") return "settings";
        if (path === "/mascot") return "mascot";
        if (path.startsWith("/deck/")) return "deck";
        return null;   // login, logout and anything else: a normal full page load
    }
    const PARENT = { settings: "home", deck: "home", mascot: "settings", stats: "home", reading: "home", search: "home", add: "home" };
    const DEPTH = { home: 0, stats: 0, reading: 0, search: 0, add: 0, settings: 1, deck: 1, mascot: 2 };
    const TAB = { home: "/", deck: "/", stats: "/stats", reading: "/reading", search: "/vocabulary-search", add: "/add-vocabulary" };
    const ROOT = { home: "/", stats: "/stats", reading: "/reading", search: "/vocabulary-search", add: "/add-vocabulary", settings: "/settings", mascot: "/mascot" };

    // Saved data each page shows: when it changes elsewhere, the page is loaded again
    // the next time it is shown (so 記録 is up to date after a lesson).
    const LOG = "tango-study-log-v1", SETTINGS = "tango-settings-v1", MASCOT = "tango-mascot-v1";
    const WATCHES = { stats: [LOG, SETTINGS, MASCOT], settings: [SETTINGS, MASCOT], mascot: [SETTINGS, MASCOT], deck: [LOG] };
    // Pages that show words or decks: loaded again after words or decks change.
    const SHOWS_WORDS = new Set(["deck", "add"]);

    function changesWords(method, path) {
        if (method === "GET" || method === "HEAD") return false;
        if (path === "/api/vocabulary/save") return true;
        return path.startsWith("/api/decks") && !path.endsWith("/import/preview");
    }

    const reduceMotion = () => window.matchMedia("(prefers-reduced-motion: reduce)").matches;
    const standalone = () => window.navigator.standalone === true ||
        window.matchMedia("(display-mode: standalone)").matches ||
        localStorage.getItem("tango-edge-swipe") === "1";   // tests turn the swipe on in a normal browser

    // ----- On every page: no zoom -----
    // Double-tap zoom is off through touch-action in tango.css; this stops pinching.
    ["gesturestart", "gesturechange"].forEach(type => document.addEventListener(type, event => event.preventDefault(), { passive: false }));
    document.addEventListener("touchmove", event => { if (event.touches.length > 1) event.preventDefault(); }, { passive: false });
    // iPhone only shows the :active (pressed) style when the page listens for touches.
    document.addEventListener("touchstart", () => {}, { passive: true });

    // ----- Swipe from the left edge to go back -----
    const EDGE = 24, GO = 80;
    function edgeSwipe(onMove, onEnd) {
        let start = null;
        document.addEventListener("touchstart", event => {
            start = null;
            if (event.touches.length !== 1 || !standalone()) return;
            const touch = event.touches[0];
            if (touch.clientX > EDGE) return;
            start = { x: touch.clientX, y: touch.clientY, t: Date.now(), active: false };
        }, { passive: true });
        document.addEventListener("touchmove", event => {
            if (!start) return;
            const touch = event.touches[0];
            const dx = touch.clientX - start.x, dy = touch.clientY - start.y;
            if (!start.active) {
                if (Math.abs(dy) > 24 && Math.abs(dy) > dx) { start = null; onMove(0, 0, false); return; }
                if (dx > 10) start.active = true; else return;
            }
            event.preventDefault();
            onMove(dx, touch.clientY, true);
        }, { passive: false });
        const end = event => {
            if (!start) return;
            const touch = event.changedTouches[0];
            const dx = touch.clientX - start.x;
            const fast = dx > 40 && Date.now() - start.t < 250;
            const go = start.active && event.type === "touchend" && (dx > GO || fast);
            start = null;
            onEnd(go);
        };
        document.addEventListener("touchend", end, { passive: true });
        document.addEventListener("touchcancel", end, { passive: true });
    }

    // The ‹ bubble that follows the finger.
    let edgeEl = null;
    function edgeIndicator(dx, y, show) {
        if (!edgeEl) {
            edgeEl = document.createElement("div");
            edgeEl.className = "nav-edge";
            edgeEl.setAttribute("aria-hidden", "true");
            edgeEl.innerHTML = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"><path d="M15 6l-6 6 6 6"/></svg>';
            document.body.appendChild(edgeEl);
        }
        const p = Math.max(0, Math.min(1, dx / GO));
        edgeEl.style.top = `${y - 22}px`;
        edgeEl.style.transform = `translateX(${-44 + p * 56}px) scale(${0.7 + p * 0.3})`;
        edgeEl.style.opacity = show ? String(0.35 + p * 0.65) : "0";
        edgeEl.classList.toggle("is-ready", p >= 1);
    }

    // The back link a page shows (‹ ホーム, ‹ 設定 …), if any.
    function backLinkIn(doc) {
        const link = doc.querySelector("[data-nav-back], .back-link, .deck-back");
        return link && link.getClientRects().length ? link : null;
    }

    // ===================================================================
    if (mode === "frame") {
        window.TangoNav = {
            isShell: false,
            framed: true,
            go(href, options) { host.go(href, options); },
            back() { host.back(); }
        };
        // Taps on links go to Home's navigation instead of loading inside the frame.
        document.addEventListener("click", event => {
            if (event.defaultPrevented || event.button !== 0 || event.metaKey || event.ctrlKey || event.shiftKey) return;
            const link = event.target.closest && event.target.closest("a[href]");
            if (!link || link.target || link.hasAttribute("download")) return;
            const url = new URL(link.href, location.href);
            if (url.origin !== location.origin || (url.pathname === location.pathname && url.hash)) return;
            event.preventDefault();
            const isBack = link.matches("[data-nav-back], .back-link, .deck-back");
            host.go(url.href, isBack ? { dir: "back" } : {});
        });
        edgeSwipe((dx, y, show) => host.edgeIndicator(dx, y, show), go => { host.edgeIndicator(0, 0, false); if (go) host.back(); });
        return;
    }

    if (mode === "page") {
        window.TangoNav = {
            isShell: false,
            go(href) { location.href = href; },
            back() {
                const link = backLinkIn(document);
                location.href = link ? link.href : "/";
            }
        };
        document.addEventListener("DOMContentLoaded", () => {
            edgeSwipe(edgeIndicator, go => { edgeIndicator(0, 0, false); if (go) window.TangoNav.back(); });
        });
        return;
    }

    // ===================================================================
    // Shell (Home)
    const frames = new Map();     // slot -> { slot, el, url, stale, used, ready }
    let current = "home";
    let stack = null;
    let busy = Promise.resolve();
    let navId = 0;
    let homeTitle = document.title;
    let homeDirty = { words: false, saved: false };
    const MAX_FRAMES = 6;
    const DURATION = 260;

    // Home tells the router what to do when it comes back into view (see index.html).
    let homeHooks = { show() {}, root() {}, back() { return false; }, canGoBack() { return false; } };

    function setTab(slot) {
        const tab = TAB[slot] || null;
        document.querySelectorAll(".tg-tabbar .tg-tab").forEach(link => {
            const on = tab !== null && new URL(link.href).pathname === tab;
            if (on) link.setAttribute("aria-current", "page"); else link.removeAttribute("aria-current");
        });
    }

    function homeParts() {
        return Array.from(document.body.children).filter(el =>
            el !== stack && !el.classList.contains("tg-tabbar") && !el.classList.contains("nav-edge") &&
            !/^(SCRIPT|STYLE|TEMPLATE)$/.test(el.tagName) && !el.classList.contains("tg-toast"));
    }
    function setHomeInert(on) {
        homeParts().forEach(el => { if (on) el.setAttribute("inert", ""); else el.removeAttribute("inert"); });
    }

    function safeAreas() {
        const probe = document.createElement("div");
        probe.style.cssText = "position:fixed;visibility:hidden;pointer-events:none;padding:env(safe-area-inset-top,0px) env(safe-area-inset-right,0px) env(safe-area-inset-bottom,0px) env(safe-area-inset-left,0px)";
        document.body.appendChild(probe);
        const style = getComputedStyle(probe);
        const values = { "--sat": style.paddingTop, "--sar": style.paddingRight, "--sab": style.paddingBottom, "--sal": style.paddingLeft };
        probe.remove();
        return values;
    }
    function passSafeAreas(entry) {
        try {
            const values = safeAreas();
            Object.keys(values).forEach(key => entry.el.contentDocument.documentElement.style.setProperty(key, values[key]));
        } catch (error) {}
    }

    function pathOf(url) { return url.pathname + url.search; }

    // Words or decks changed (saved a word, edited a card, renamed a deck…).
    function wordsChanged(source) {
        frames.forEach(entry => { if (entry !== source && SHOWS_WORDS.has(entry.slot)) entry.stale = true; });
        if (source !== "home") homeDirty.words = true;
    }

    function watchFetch(win, source) {
        const raw = win.fetch;
        if (!raw || raw.__tangoWatched) return;
        const wrapped = function (input, init) {
            const promise = raw.apply(this, arguments);
            try {
                const method = String((init && init.method) || (input && input.method) || "GET").toUpperCase();
                const url = new URL(typeof input === "string" ? input : input.url, win.location.href);
                if (changesWords(method, url.pathname)) promise.then(response => { if (response && response.ok) wordsChanged(source); }, () => {});
            } catch (error) {}
            return promise;
        };
        wrapped.__tangoWatched = true;
        win.fetch = wrapped;
    }

    function onFrameLoad(entry) {
        let doc, win;
        try {
            win = entry.el.contentWindow;
            doc = entry.el.contentDocument;
            void doc.location.pathname;
        } catch (error) {
            // The frame was sent to the sign-in page (another site): sign in with the whole app.
            location.href = entry.url;
            return;
        }
        const here = new URL(doc.location.href);
        if (here.href === "about:blank") return;
        if (slotOf(here) !== entry.slot) {
            // Sent somewhere that isn't this kind of page (sign-in, not invited…): open it properly.
            location.href = here.href;
            return;
        }
        entry.url = pathOf(here);
        passSafeAreas(entry);
        watchFetch(win, entry);
        win.addEventListener("storage", event => {
            const keys = WATCHES[entry.slot];
            if (keys && (event.key === null || keys.includes(event.key))) entry.stale = true;
        });
        if (current === entry.slot) {
            document.title = doc.title || document.title;
            history.replaceState({ slot: entry.slot }, "", entry.url);
        }
        entry.el.title = doc.title || "";
    }

    function makeFrame(slot, path) {
        const el = document.createElement("iframe");
        el.className = "nav-frame";
        el.setAttribute("aria-hidden", "true");
        el.src = path;
        stack.appendChild(el);
        const entry = { slot, el, url: path, stale: false, used: Date.now(), loaded: false };
        entry.ready = new Promise(resolve => {
            el.addEventListener("load", () => {
                onFrameLoad(entry);
                if (!entry.loaded) { entry.loaded = true; resolve(entry); }
            });
        });
        return entry;
    }

    function dropFrame(entry) {
        if (frames.get(entry.slot) === entry) frames.delete(entry.slot);
        entry.el.remove();
    }

    function evict() {
        if (frames.size <= MAX_FRAMES) return;
        const list = Array.from(frames.values()).filter(entry => entry.slot !== current).sort((a, b) => a.used - b.used);
        while (frames.size > MAX_FRAMES && list.length) dropFrame(list.shift());
    }

    const wait = (promise, ms) => Promise.race([promise, new Promise(resolve => setTimeout(resolve, ms))]);

    function animate(el, keyframes, ms) {
        if (!el || !el.animate) return Promise.resolve();
        const animation = el.animate(keyframes, { duration: reduceMotion() ? Math.min(ms, 120) : ms, easing: "cubic-bezier(.2,.8,.2,1)" });
        return animation.finished.catch(() => {});
    }
    function enter(el, dir) {
        if (dir === "push" && !reduceMotion()) return animate(el, [{ transform: "translateX(100%)" }, { transform: "translateX(0)" }], DURATION);
        return animate(el, [{ opacity: 0, transform: dir === "back" ? "none" : "translateY(8px)" }, { opacity: 1, transform: "none" }], 180);
    }
    function leave(el, dir) {
        if (dir === "back" && !reduceMotion()) return animate(el, [{ transform: "translateX(0)" }, { transform: "translateX(100%)" }], DURATION);
        return animate(el, [{ opacity: 1 }, { opacity: 0 }], 160);
    }

    function show(el, on) {
        el.classList.toggle("is-shown", on);
        el.setAttribute("aria-hidden", on ? "false" : "true");
        if (on) el.removeAttribute("inert"); else el.setAttribute("inert", "");
    }
    function activeFrame() { return current === "home" ? null : (frames.get(current) || null); }

    function direction(from, to) {
        if (from === to) return "same";
        let p = PARENT[from];
        while (p) { if (p === to) return "back"; p = PARENT[p]; }
        if ((DEPTH[to] || 0) > (DEPTH[from] || 0)) return "push";
        return "fade";
    }

    async function showHome(url, dir) {
        const leaving = activeFrame();
        current = "home";
        setTab("home");
        stack.classList.remove("is-open");
        setHomeInert(false);
        document.title = homeTitle;
        const dirty = homeDirty;
        homeDirty = { words: false, saved: false };
        homeHooks.show({ deck: url.searchParams.get("deck"), dirty, fromFrame: Boolean(leaving) });
        if (leaving) {
            stack.classList.add("is-leaving");
            await leave(leaving.el, dir === "back" ? "back" : "fade");
            stack.classList.remove("is-leaving");
            if (current === "home") frames.forEach(entry => show(entry.el, false));
        }
    }

    async function showFrame(slot, url, dir, options) {
        const path = pathOf(url);
        let entry = frames.get(slot);
        const previous = activeFrame();
        if (entry && slot === current && entry.url === path && !options.reload && !url.search) {
            try { entry.el.contentWindow.scrollTo({ top: 0, behavior: reduceMotion() ? "auto" : "smooth" }); } catch (error) {}
            return;
        }
        current = slot;
        setTab(slot);
        setHomeInert(true);
        const fresh = !entry || entry.stale || entry.url !== path || url.search || options.reload;
        if (fresh) {
            const old = entry;
            entry = makeFrame(slot, path);
            frames.set(slot, entry);
            // Wait a moment for it to draw, so it slides in ready; never long.
            await wait(entry.ready, 700);
            if (old) setTimeout(() => old.el.remove(), dir === "back" ? 0 : DURATION + 60);
        }
        if (current !== slot) return;      // another tap came in meanwhile
        entry.used = Date.now();
        try { document.title = entry.el.contentDocument.title || document.title; } catch (error) {}
        stack.classList.add("is-open");
        if (dir === "back" && previous && previous !== entry) {
            // The page underneath shows straight away; the one on top slides away.
            show(entry.el, true);
            previous.el.style.zIndex = "2";
            await leave(previous.el, "back");
            previous.el.style.zIndex = "";
            if (current === slot) show(previous.el, false);
        } else {
            entry.el.style.zIndex = "2";
            show(entry.el, true);
            await enter(entry.el, dir);
            entry.el.style.zIndex = "";
            if (current === slot) frames.forEach(other => { if (other !== entry) show(other.el, false); });
        }
        try { entry.el.contentWindow.focus(); } catch (error) {}
        evict();
    }

    function go(href, options = {}) {
        const url = new URL(href, location.href);
        if (url.origin !== location.origin) { location.href = url.href; return; }
        const slot = slotOf(url);
        if (!slot) { location.href = url.href; return; }
        if (document.body.classList.contains("in-session") && slot !== "home") return;
        let dir = options.dir || direction(current, slot);
        if (dir === "same") dir = "fade";
        if (!options.fromHistory) {
            const target = slot === "home" ? "/" : pathOf(url);
            if (target !== location.pathname + location.search) history.pushState({ slot }, "", target);
        }
        // The tab lights up at once, even if an earlier tap is still animating.
        setTab(slot);
        const id = ++navId;
        busy = busy.then(() => {
            if (id !== navId) return;       // a newer tap replaced this one
            if (slot === "home") {
                if (current === "home") { homeHooks.root({ deck: url.searchParams.get("deck") }); return; }
                return showHome(url, dir);
            }
            return showFrame(slot, url, dir, options);
        }).catch(error => { console.warn("navigation", error); location.href = url.href; });
        return busy;
    }

    function back() {
        if (current === "home") { homeHooks.back(); return; }
        const entry = activeFrame();
        let target = null;
        try { const link = backLinkIn(entry.el.contentDocument); if (link) target = link.href; } catch (error) {}
        if (!target) target = ROOT[PARENT[current] || "home"] || "/";
        go(target, { dir: "back" });
    }

    function canGoBack() { return current !== "home" || homeHooks.canGoBack(); }

    // Load the main pages in the background so the first tap on a tab is instant.
    function preload() {
        const queue = ["/stats", "/settings", "/vocabulary-search", "/add-vocabulary", "/reading"];
        const next = () => {
            if (!queue.length) return;
            const path = queue.shift();
            const slot = slotOf(new URL(path, location.href));
            if (frames.has(slot) || document.hidden) { setTimeout(next, 50); return; }
            const entry = makeFrame(slot, path);
            frames.set(slot, entry);
            show(entry.el, false);
            wait(entry.ready, 8000).then(() => setTimeout(next, 300));
        };
        next();
    }

    window.TangoNav = {
        isShell: true,
        go,
        back,
        edgeIndicator,
        setHome(hooks) { homeHooks = Object.assign(homeHooks, hooks); },
        current: () => current,
        frame: slot => { const entry = frames.get(slot); return entry ? entry.el : null; },
        preload
    };

    document.addEventListener("DOMContentLoaded", () => {
        homeTitle = document.title;
        stack = document.createElement("div");
        stack.className = "nav-stack";
        stack.id = "nav-stack";
        const tabbar = document.querySelector(".tg-tabbar");
        document.body.insertBefore(stack, tabbar || null);
        history.replaceState({ slot: "home" }, "", location.pathname + location.search);
        watchFetch(window, "home");

        // Tab bar and any other link on Home.
        document.addEventListener("click", event => {
            if (event.defaultPrevented || event.button !== 0 || event.metaKey || event.ctrlKey || event.shiftKey) return;
            const link = event.target.closest && event.target.closest("a[href]");
            if (!link || link.target || link.hasAttribute("download")) return;
            const url = new URL(link.href, location.href);
            if (url.origin !== location.origin || !slotOf(url)) return;
            event.preventDefault();
            go(url.href);
        });

        window.addEventListener("popstate", event => {
            const url = new URL(location.href);
            const slot = slotOf(url) || "home";
            go(url.href, { fromHistory: true, dir: direction(current, slot) === "push" ? "push" : "back" });
        });

        // Saved data changed by a page in a frame (settings, mascot, a moved card…).
        window.addEventListener("storage", () => { homeDirty.saved = true; });
        // Progress arrived from another device: pages that show it are loaded again.
        window.addEventListener("tango:synced", () => {
            frames.forEach(entry => {
                if (WATCHES[entry.slot]) entry.stale = true;
                try { entry.el.contentWindow.dispatchEvent(new entry.el.contentWindow.CustomEvent("tango:synced")); } catch (error) {}
            });
        });
        window.addEventListener("resize", () => frames.forEach(passSafeAreas));

        edgeSwipe((dx, y, on) => {
            if (!canGoBack()) { edgeIndicator(0, 0, false); return; }
            edgeIndicator(dx, y, on);
        }, go => { edgeIndicator(0, 0, false); if (go && canGoBack()) back(); });
    });
})();
