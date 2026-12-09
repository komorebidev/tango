// Interface text for scripts. The page puts the current language's strings in
// <script id="tango-i18n" type="application/json"> (from i18n/<lang>.json); t("key", {n: 3})
// fills {n}; "1 word|{n} words" picks by n. AI hints and explanations are not interface text and stay in Japanese.
(function () {
    let data = { lang: "en", strings: {} };
    try { data = JSON.parse(document.getElementById("tango-i18n").textContent); } catch (error) {}
    window.TANGO_LANG = data.lang;
    window.t = function (key, values) {
        let text = Object.prototype.hasOwnProperty.call(data.strings, key) ? data.strings[key] : key;
        // "one|many": pick by values.n (English plurals; Japanese strings have no "|").
        if (text.includes("|") && values && "n" in values) text = text.split("|")[Number(values.n) === 1 ? 0 : 1];
        if (values) text = text.replace(/\{(\w+)\}/g, (match, name) => (name in values ? String(values[name]) : match));
        return text;
    };
})();
