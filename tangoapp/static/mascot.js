// Tango mascots: six animal friends drawn as small SVGs (no image files).
// The choice is saved on this device. "random" (default) picks one per day, "none" hides them.
(function () {
    "use strict";

    const KEY = "tango-mascot-v1";
    const INK = "#3A2E31";
    const BLUSH = "#F2A7B4";
    const S = `stroke="${INK}" stroke-width="3.2" stroke-linejoin="round"`;

    function face(cx, cy, expr, { spread = 20, eyeR = 4.5, owl = false, mouthDy = 14 } = {}) {
        const lx = cx - spread;
        const rx = cx + spread;
        let out = "";
        if (owl) {
            [lx, rx].forEach(x => {
                out += `<circle cx="${x}" cy="${cy}" r="${eyeR * 3.2}" fill="#FFFFFF" stroke="${INK}" stroke-width="3"/>`;
            });
        }
        [lx, rx].forEach(x => {
            if (expr === "happy" || expr === "cheer") {
                out += `<path d="M${x - 6} ${cy + 2} Q${x} ${cy - 6} ${x + 6} ${cy + 2}" fill="none" stroke="${INK}" stroke-width="3.2" stroke-linecap="round"/>`;
            } else if (expr === "sleepy") {
                out += `<path d="M${x - 6} ${cy + 1} Q${x} ${cy + 5} ${x + 6} ${cy + 1}" fill="none" stroke="${INK}" stroke-width="3" stroke-linecap="round"/>`;
            } else {
                out += `<circle cx="${x}" cy="${cy}" r="${eyeR}" fill="${INK}"/><circle cx="${x + 1.6}" cy="${cy - 1.8}" r="1.5" fill="#FFFFFF"/>`;
            }
        });
        [lx - 9, rx + 9].forEach(x => {
            out += `<ellipse cx="${x}" cy="${cy + 9}" rx="7" ry="4.5" fill="${BLUSH}" opacity=".8"/>`;
        });
        const my = cy + mouthDy;
        if (expr === "cheer") {
            out += `<path d="M${cx - 7} ${my - 2} Q${cx} ${my + 10} ${cx + 7} ${my - 2} Z" fill="#E0707F" stroke="${INK}" stroke-width="2.6" stroke-linejoin="round"/>`;
        } else if (expr === "happy") {
            out += `<path d="M${cx - 6} ${my - 1} Q${cx - 3} ${my + 4} ${cx} ${my} Q${cx + 3} ${my + 4} ${cx + 6} ${my - 1}" fill="none" stroke="${INK}" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"/>`;
        } else if (expr === "sleepy") {
            out += `<ellipse cx="${cx}" cy="${my + 1}" rx="3" ry="2.4" fill="none" stroke="${INK}" stroke-width="2.4"/>`;
        } else {
            out += `<path d="M${cx - 5} ${my} Q${cx} ${my + 5} ${cx + 5} ${my}" fill="none" stroke="${INK}" stroke-width="2.6" stroke-linecap="round"/>`;
        }
        return out;
    }

    function extras(expr) {
        if (expr === "cheer") {
            return `<path d="M168 30 l3 7 7 3 -7 3 -3 7 -3 -7 -7 -3 7 -3z" fill="#F5C542"/><path d="M32 46 l2 5 5 2 -5 2 -2 5 -2 -5 -5 -2 5 -2z" fill="#F2A7B4"/>`;
        }
        if (expr === "sleepy") {
            return `<text x="162" y="48" font-family="Inter Tight, sans-serif" font-size="20" font-weight="700" fill="#8D7A7F">z</text><text x="176" y="34" font-family="Inter Tight, sans-serif" font-size="14" font-weight="700" fill="#8D7A7F">z</text>`;
        }
        return "";
    }

    const DRAW = {
        bunny: e =>
            `<ellipse cx="78" cy="68" rx="13" ry="34" transform="rotate(-12 78 68)" fill="#FFFAFA" ${S}/>` +
            `<ellipse cx="78" cy="70" rx="6" ry="22" transform="rotate(-12 78 70)" fill="#F7C9D1"/>` +
            `<ellipse cx="122" cy="64" rx="13" ry="34" transform="rotate(14 122 64)" fill="#FFFAFA" ${S}/>` +
            `<ellipse cx="122" cy="68" rx="6" ry="22" transform="rotate(14 122 68)" fill="#F7C9D1"/>` +
            `<path d="M130 36 q8 -8 14 -1 q-2 10 -12 9 q-6 -3 -2 -8z" fill="#E7A0AE" stroke="${INK}" stroke-width="2.2"/>` +
            `<path d="M28 136 C28 84 172 84 172 136 C172 178 28 178 28 136Z" fill="#FFFAFA" ${S}/>` +
            face(100, 132, e) + extras(e),
        tanuki: e =>
            `<circle cx="62" cy="72" r="14" fill="#8A6A55" ${S}/><circle cx="138" cy="72" r="14" fill="#8A6A55" ${S}/>` +
            `<ellipse cx="100" cy="122" rx="66" ry="56" fill="#C29A7C" ${S}/>` +
            `<ellipse cx="100" cy="146" rx="34" ry="24" fill="#F3E3D3"/>` +
            `<ellipse cx="78" cy="116" rx="17" ry="13" fill="#6E5242"/><ellipse cx="122" cy="116" rx="17" ry="13" fill="#6E5242"/>` +
            `<path d="M98 56 q-22 -20 -6 -40 q20 12 6 40z" fill="#9CCB6B" stroke="${INK}" stroke-width="2.6"/><path d="M98 56 q-6 -18 -6 -40" stroke="${INK}" stroke-width="1.8" fill="none"/>` +
            face(100, 116, e, { spread: 22 }).replaceAll(`stroke="${INK}" stroke-width="3.2" stroke-linecap="round"/>`, `stroke="#FFFFFF" stroke-width="3.2" stroke-linecap="round"/>`).replaceAll(`stroke="${INK}" stroke-width="3" stroke-linecap="round"/>`, `stroke="#FFFFFF" stroke-width="3" stroke-linecap="round"/>`) + extras(e),
        shiba: e =>
            `<path d="M50 78 L58 36 L86 62Z" fill="#E7A66B" ${S}/><path d="M150 78 L142 36 L114 62Z" fill="#E7A66B" ${S}/>` +
            `<path d="M58 70 L62 48 L76 62Z" fill="#F7C9D1"/><path d="M142 70 L138 48 L124 62Z" fill="#F7C9D1"/>` +
            `<rect x="38" y="58" width="124" height="112" rx="56" fill="#E7A66B" ${S}/>` +
            `<path d="M58 132 C58 112 142 112 142 132 C142 162 58 162 58 132Z" fill="#FFF6EC"/>` +
            `<ellipse cx="100" cy="128" rx="6" ry="4.5" fill="${INK}"/>` +
            `<ellipse cx="78" cy="96" rx="5" ry="3" fill="#FFF6EC"/><ellipse cx="122" cy="96" rx="5" ry="3" fill="#FFF6EC"/>` +
            face(100, 108, e, { spread: 24, mouthDy: 30 }) + extras(e),
        // Owl: milk-tea brown with a sakura scarf.
        owl: e =>
            `<path d="M52 62 L62 36 L80 56Z" fill="#B8916E" ${S}/><path d="M148 62 L138 36 L120 56Z" fill="#B8916E" ${S}/>` +
            `<ellipse cx="100" cy="114" rx="62" ry="66" fill="#D9B999" ${S}/>` +
            `<ellipse cx="100" cy="138" rx="36" ry="30" fill="#F8EDE1"/>` +
            `<path d="M44 150 Q100 170 156 150 L156 162 Q100 182 44 162Z" fill="#C87985" ${S}/>` +
            face(100, 100, e, { spread: 24, owl: true, mouthDy: 40 }) +
            `<path d="M94 112 L106 112 L100 122Z" fill="#F0A23A" stroke="${INK}" stroke-width="2.2" stroke-linejoin="round"/>` + extras(e),
        hamster: e =>
            `<circle cx="64" cy="66" r="14" fill="#F1CFA6" ${S}/><circle cx="136" cy="66" r="14" fill="#F1CFA6" ${S}/>` +
            `<circle cx="64" cy="66" r="7" fill="#F7C9D1"/><circle cx="136" cy="66" r="7" fill="#F7C9D1"/>` +
            `<ellipse cx="100" cy="120" rx="72" ry="58" fill="#F1CFA6" ${S}/>` +
            `<ellipse cx="100" cy="140" rx="48" ry="34" fill="#FFF8EE"/>` +
            `<circle cx="52" cy="126" r="20" fill="#F6DCBB"/><circle cx="148" cy="126" r="20" fill="#F6DCBB"/>` +
            `<g transform="rotate(-8 100 156)"><rect x="80" y="146" width="40" height="26" rx="5" fill="#FFFFFF" ${S}/><text x="100" y="165" text-anchor="middle" font-family="Noto Sans JP, sans-serif" font-size="14" font-weight="700" fill="${INK}">単</text></g>` +
            `<ellipse cx="80" cy="158" rx="7" ry="5" fill="#F1CFA6" ${S}/><ellipse cx="120" cy="158" rx="7" ry="5" fill="#F1CFA6" ${S}/>` +
            face(100, 110, e, { spread: 20, mouthDy: 13 }) + extras(e),
        neko: e =>
            `<path d="M46 84 L54 38 L88 64Z" fill="#F6F1F2" ${S}/><path d="M154 84 L146 38 L112 64Z" fill="#F6F1F2" ${S}/>` +
            `<path d="M56 74 L59 50 L77 64Z" fill="#F7C9D1"/><path d="M144 74 L141 50 L123 64Z" fill="#F7C9D1"/>` +
            `<ellipse cx="100" cy="118" rx="68" ry="56" fill="#F6F1F2" ${S}/>` +
            `<path d="M80 76 q6 8 0 16 M100 72 v18 M120 76 q-6 8 0 16" stroke="#D9B8C0" stroke-width="3" fill="none" stroke-linecap="round"/>` +
            `<path d="M34 122 h22 M36 132 h20 M144 122 h22 M144 132 h20" stroke="${INK}" stroke-width="2" stroke-linecap="round"/>` +
            face(100, 114, e, { spread: 22 }) + extras(e)
    };

    const LIST = [
        { id: "bunny", name: "もち うさぎ", desc: "まるくて、もちもち。耳にさくらの花びら。" },
        { id: "tanuki", name: "たぬき", desc: "頭に葉っぱ。学んで変わる、の意味。" },
        { id: "shiba", name: "しば", desc: "元気で人なつっこい。連続記録の応援係。" },
        { id: "owl", name: "ふくろう", desc: "ミルクティー色。落ち着いた勉強の相棒。" },
        { id: "hamster", name: "はむすたー", desc: "ほっぺに単語をためこむ。" },
        { id: "neko", name: "ねこ", desc: "まるい白ねこ。ときどきお昼寝。" }
    ];

    function getChoice() {
        try {
            const value = localStorage.getItem(KEY);
            if (value === "none" || value === "random" || DRAW[value]) return value;
        } catch (error) {}
        return "random";
    }

    function setChoice(value) {
        try { localStorage.setItem(KEY, value); } catch (error) {}
    }

    // ランダム: the same mascot all day, a new one tomorrow.
    function todaysRandom() {
        const d = new Date();
        const day = Math.floor(new Date(d.getFullYear(), d.getMonth(), d.getDate()).getTime() / 86400000);
        return LIST[((day * 7) % LIST.length + LIST.length) % LIST.length].id;
    }

    function current() {
        const choice = getChoice();
        if (choice === "none") return null;
        return choice === "random" ? todaysRandom() : choice;
    }

    function info(id) {
        return LIST.find(item => item.id === id) || null;
    }

    function svg(id, expr = "happy", size = 120) {
        const draw = DRAW[id];
        if (!draw) return "";
        return `<svg width="${size}" height="${size}" viewBox="0 0 200 200" aria-hidden="true" focusable="false">${draw(expr)}</svg>`;
    }

    window.TangoMascot = { LIST, getChoice, setChoice, current, info, svg };
})();
