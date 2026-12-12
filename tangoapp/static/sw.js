// Tango offline mode.
// Pages, styles and decks are fetched from the network first (so updates show up
// right away) and saved here; with no connection, or a very slow one, the saved
// copy is used. Fonts and the two CDN scripts rarely change, so they come from
// the saved copy first.
const CACHE = "tango-offline-v8";
const PRECACHE = [
    "/",
    "/stats",
    "/mascot",
    "/settings",
    "/reading",
    "/vocabulary-search",
    "/add-vocabulary",
    "/static/nav.js",
    "/static/mascot.js",
    "/static/settings.js",
    "/static/sound.js",
    "/static/lines.js",
    "/static/tango.css",
    "/static/study-log.js",
    "/static/accounts.js",
    "/static/decks-ui.js",
    "/static/i18n.js",
    "/static/deck-page.js",
    "/static/manifest.json",
    "/static/icons/icon-192.png",
    "/static/icons/apple-touch-icon.png",
    "/favicon.ico"
];
const NETWORK_TIMEOUT_MS = 4000;

self.addEventListener("install", event => {
    event.waitUntil(
        caches.open(CACHE)
            .then(cache => Promise.all(PRECACHE.map(url => cache.add(url).catch(() => null))))
            .then(() => self.skipWaiting())
    );
});

self.addEventListener("activate", event => {
    event.waitUntil(
        caches.keys()
            .then(keys => Promise.all(keys.filter(key => key !== CACHE).map(key => caches.delete(key))))
            .then(() => self.clients.claim())
    );
});

function isCacheableApi(url) {
    // Deck word lists only. AI jobs, saving and search always need the network.
    return url.pathname === "/api/vocabulary";
}

function timeout(ms) {
    return new Promise((_, reject) => setTimeout(() => reject(new Error("timeout")), ms));
}

async function networkFirst(request, event) {
    const cache = await caches.open(CACHE);
    // Start the download and always let it finish: if it is slower than the timeout
    // (for example the first visit after a deploy, while the server wakes up), the saved
    // copy is shown now and the fresh one is saved for the next visit.
    const download = fetch(request).then(response => {
        // A redirect (to the login page) is never saved in place of the page asked for.
        if (response && response.ok && !response.redirected) {
            return cache.put(request, response.clone()).then(() => response, () => response);
        }
        return response;
    });
    if (event) event.waitUntil(download.catch(() => null));
    try {
        return await Promise.race([download, timeout(NETWORK_TIMEOUT_MS)]);
    } catch (error) {
        const cached = await cache.match(request) ||
            (request.mode === "navigate" ? await cache.match(new URL(request.url).pathname) : null) ||
            (request.mode === "navigate" ? await cache.match("/") : null);
        if (cached) return cached;
        return download;
    }
}

async function cacheFirst(request) {
    const cache = await caches.open(CACHE);
    const cached = await cache.match(request);
    if (cached) return cached;
    const response = await fetch(request);
    if (response && (response.ok || response.type === "opaque")) {
        cache.put(request, response.clone());
    }
    return response;
}

self.addEventListener("fetch", event => {
    const request = event.request;
    if (request.method !== "GET") return;
    const url = new URL(request.url);

    if (url.origin === self.location.origin) {
        if (url.pathname.startsWith("/api/") && !isCacheableApi(url)) return;
        if (url.pathname === "/sw.js") return;
        event.respondWith(networkFirst(request, event));
        return;
    }

    if (url.hostname === "fonts.googleapis.com" ||
        url.hostname === "fonts.gstatic.com" ||
        url.hostname === "cdn.jsdelivr.net") {
        event.respondWith(cacheFirst(request));
    }
});
