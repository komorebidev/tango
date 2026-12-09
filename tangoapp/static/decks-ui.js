// Home-screen deck management for accounts: the ⋯ menu (rename, colour, 路線モード,
// export, import, delete), "＋ 新しいデッキ", and the import preview with undo.
// Used by index.html only when the server has accounts turned on.
(function () {
    "use strict";

    const COLORS = [
        { id: "sakura", css: "var(--sakura)", label: "さくら" },
        { id: "peach", css: "var(--deck-peach)", label: "ピーチ" },
        { id: "sand", css: "var(--deck-sand)", label: "サンド" },
        { id: "cocoa", css: "var(--deck-cocoa)", label: "ココア" }
    ];
    let hooks = { onOpen() {}, onChanged() {}, onDeleted() {} };

    const A = () => window.TangoAccount;
    const ui = () => window.TangoAccount.ui;
    const esc = text => ui().escapeHtml(text);

    function decks() { return A().decks(); }
    function deckById(id) { return decks().find(deck => deck.id === id); }

    async function api(path, options = {}) {
        const response = await fetch(path, Object.assign({ headers: { "Content-Type": "application/json" } }, options));
        let body = null;
        try { body = await response.json(); } catch (error) { body = null; }
        if (!response.ok) {
            const error = new Error((body && body.error) || `HTTP ${response.status}`);
            error.body = body;
            error.status = response.status;
            throw error;
        }
        return body;
    }

    async function refreshDecks() {
        const list = await api("/api/decks", { method: "GET", headers: {} });
        A().setDecks(list);
        render();
        return list;
    }

    // ----- Home list -----
    function render() {
        const stack = document.getElementById("deck-stack");
        if (!stack) return;
        const list = decks();
        stack.innerHTML = list.map(deck => `
            <div class="deck-item">
                <button type="button" class="tg-deck tg-deck-${esc(deck.color)}" data-deck="${esc(deck.id)}">
                    <div class="tg-deck-head">
                        <h3 class="tg-deck-title">${esc(deck.name)}</h3>
                        <span class="tg-deck-pct" data-role="percent"></span>
                    </div>
                    <div class="tg-deck-foot">
                        <span class="tg-chip" data-role="count">${deck.count ? `${deck.count}語` : "0語"}</span>
                        <span class="tg-deck-arrow" aria-hidden="true"><svg class="tg-icon"><use href="#i-arrow-right"/></svg></span>
                    </div>
                </button>
                <button type="button" class="deck-more${deck.color === "cocoa" ? " on-dark" : ""}" data-deck-more="${esc(deck.id)}" aria-label="${esc(deck.name)}のメニュー">⋯</button>
            </div>`).join("");
        let after = document.getElementById("deck-new-wrap");
        if (!after) {
            after = document.createElement("div");
            after.id = "deck-new-wrap";
            stack.after(after);
        }
        const empty = list.length === 0 || (list.length === 1 && !list[0].count);
        after.innerHTML = `<button type="button" class="deck-new" id="deck-new">＋ 新しいデッキ</button>` +
            (empty ? `<p class="deck-empty-hint">まだ単語がありません。<br><a href="/add-vocabulary" style="color:var(--sakura-ink);font-weight:700">追加</a> から最初の単語を入れてみよう。</p>` : "");
        after.querySelector("#deck-new").addEventListener("click", openNewDeck);
        hooks.onChanged(null);
    }

    function colorPicker(selected) {
        return `<div class="tg-colors" role="radiogroup" aria-label="色">${COLORS.map(color =>
            `<button type="button" class="tg-color" role="radio" aria-label="${color.label}" aria-checked="${color.id === selected}" data-color="${color.id}" style="background:${color.css}"></button>`
        ).join("")}</div>`;
    }

    function wireColors(root) {
        root.querySelectorAll(".tg-color").forEach(button => button.addEventListener("click", () => {
            root.querySelectorAll(".tg-color").forEach(b => b.setAttribute("aria-checked", String(b === button)));
        }));
        return () => (root.querySelector('.tg-color[aria-checked="true"]') || {}).dataset?.color || "sakura";
    }

    // ----- ⋯ menu -----
    function openMenu(deckId) {
        const deck = deckById(deckId);
        if (!deck) return;
        const { element, close } = ui().sheet(`
            <h2>${esc(deck.name)}</h2>
            <p class="tg-sheet-sub">${deck.count || 0}語</p>
            <button type="button" class="tg-menu-row" data-act="rename"><span class="tg-menu-icon">✎</span>名前と色を変える</button>
            <button type="button" class="tg-menu-row" data-act="line" role="switch" aria-checked="${deck.lineMode}"><span class="tg-menu-icon">🚇</span><span>路線モード<small>路線バッジ・路線えらび・次の駅</small></span><span class="tg-switch${deck.lineMode ? " is-on" : ""}" aria-hidden="true"></span></button>
            <button type="button" class="tg-menu-row" data-act="export"><span class="tg-menu-icon">↓</span><span>エクスポート<small>JSONファイルで保存（AIで編集できる）</small></span></button>
            <button type="button" class="tg-menu-row" data-act="import"><span class="tg-menu-icon">↑</span><span>インポート<small>編集したJSONで更新（反映前に確認）</small></span></button>
            <button type="button" class="tg-menu-row is-danger" data-act="delete"><span class="tg-menu-icon">✕</span><span>デッキを削除<small>先にバックアップを自動で保存</small></span></button>`,
        { label: `${deck.name}のメニュー` });
        element.addEventListener("click", async event => {
            const row = event.target.closest("[data-act]");
            if (!row) return;
            const act = row.dataset.act;
            if (act === "line") {
                const next = !deckById(deckId).lineMode;
                row.setAttribute("aria-checked", String(next));
                row.querySelector(".tg-switch").classList.toggle("is-on", next);
                try {
                    await api(`/api/decks/${encodeURIComponent(deckId)}`, { method: "PATCH", body: JSON.stringify({ lineMode: next }) });
                    await refreshDecks();
                    hooks.onChanged(deckId, { lineMode: true });
                } catch (error) { ui().toast("保存できませんでした", error.message); }
                return;
            }
            close();
            if (act === "rename") openRename(deckId);
            if (act === "export") exportDeck(deckId).catch(error => ui().toast("エクスポートできませんでした", error.message));
            if (act === "import") pickFile(file => importIntoDeck(deckId, file));
            if (act === "delete") confirmDelete(deckId);
        });
    }

    function openRename(deckId) {
        const deck = deckById(deckId);
        const { element, close } = ui().sheet(`
            <h2>名前と色</h2>
            <label class="tg-field-label" for="deck-name-input">名前</label>
            <input class="tg-input" id="deck-name-input" maxlength="40" value="${esc(deck.name)}" autocomplete="off">
            <span class="tg-field-label">色</span>${colorPicker(deck.color)}
            <button type="button" class="tg-btn tg-btn-primary tg-btn-block" data-save>保存</button>`);
        const getColor = wireColors(element);
        element.querySelector("[data-save]").addEventListener("click", async () => {
            const name = element.querySelector("#deck-name-input").value.trim();
            if (!name) return;
            try {
                await api(`/api/decks/${encodeURIComponent(deckId)}`, { method: "PATCH", body: JSON.stringify({ name, color: getColor() }) });
                close();
                await refreshDecks();
            } catch (error) { ui().toast("保存できませんでした", error.message); }
        });
    }

    // ----- New deck -----
    function openNewDeck() {
        const used = new Set(decks().map(deck => deck.color));
        const color = (COLORS.find(c => !used.has(c.id)) || COLORS[0]).id;
        const { element, close } = ui().sheet(`
            <h2>新しいデッキ</h2>
            <label class="tg-field-label" for="new-deck-name">名前</label>
            <input class="tg-input" id="new-deck-name" maxlength="40" placeholder="例：N2 文法" autocomplete="off">
            <span class="tg-field-label">色</span>${colorPicker(color)}
            <button type="button" class="tg-btn tg-btn-primary tg-btn-block" data-create>作成</button>
            <button type="button" class="tg-link-btn" data-from-file>JSONファイルから作る</button>`, { label: "新しいデッキ" });
        const getColor = wireColors(element);
        const nameInput = element.querySelector("#new-deck-name");
        element.querySelector("[data-create]").addEventListener("click", () => createDeck(nameInput.value.trim(), getColor(), null, close));
        element.querySelector("[data-from-file]").addEventListener("click", () => pickFile(async file => {
            const words = await parseFile(file);
            if (!words) return;
            const name = nameInput.value.trim() || file.name.replace(/\.json$/i, "");
            createDeck(name, getColor(), words, close);
        }));
    }

    async function createDeck(name, color, words, close) {
        if (!name) { ui().toast("名前を入れてください"); return; }
        try {
            const deck = await api("/api/decks", { method: "POST", body: JSON.stringify({ name, color, words }) });
            close();
            await refreshDecks();
            ui().toast(`「${deck.name}」を作りました`, words ? `${words.length}語` : "");
            if (words) suggestLineMode(deck.id, words);
        } catch (error) {
            if (error.body && error.body.problems) showProblems(error.body);
            else ui().toast("作れませんでした", error.message);
        }
    }

    // ----- Export -----
    async function exportDeck(deckId) {
        const deck = deckById(deckId);
        const response = await fetch(`/api/decks/${encodeURIComponent(deckId)}/export`, { cache: "no-store" });
        if (!response.ok) throw new Error(`HTTP ${response.status}`);
        const text = await response.text();
        const header = response.headers.get("Content-Disposition") || "";
        const match = header.match(/filename\*=UTF-8''([^;]+)/i);
        const filename = match ? decodeURIComponent(match[1]) : `${deck ? deck.name : "deck"}.json`;
        ui().download(filename, text);
        return filename;
    }

    // ----- Import -----
    function pickFile(callback) {
        const input = document.createElement("input");
        input.type = "file";
        input.accept = "application/json,.json";
        input.addEventListener("change", () => { if (input.files[0]) callback(input.files[0]); });
        input.click();
    }

    async function parseFile(file) {
        const text = await file.text();
        try {
            return JSON.parse(text);
        } catch (error) {
            const match = String(error.message).match(/position (\d+)/);
            let where = "";
            if (match) {
                const before = text.slice(0, Number(match[1]));
                where = `${before.split("\n").length}行目あたり`;
            }
            const box = ui().dialog(`<div class="tg-dialog-icon">⚠️</div><h2>JSONとして読めません</h2><p>${where ? esc(where) + "の書き方がおかしいようです。" : "ファイルの書き方がおかしいようです。"}<br>何も変更していません。</p><button type="button" class="tg-btn tg-btn-primary" data-close>閉じる</button>`);
            box.element.querySelector("[data-close]").addEventListener("click", box.close);
            return null;
        }
    }

    function showProblems(body) {
        const list = (body.problems || []).map(problem => `<li>${esc(problem)}</li>`).join("");
        const more = body.more ? `<li>…ほか${body.more}件</li>` : "";
        const { element, close } = ui().dialog(`<div class="tg-dialog-icon">⚠️</div><h2>ファイルに問題があります</h2><p>何も変更していません。直してからもう一度どうぞ。</p><ul class="tg-problems">${list}${more}</ul><button type="button" class="tg-btn tg-btn-primary" data-close>閉じる</button>`);
        element.querySelector("[data-close]").addEventListener("click", close);
    }

    function fieldsSummary(before, after) {
        const parts = [];
        ["reading", "meaning", "example", "translation"].forEach(field => {
            if ((before[field] || "") !== (after[field] || "")) {
                parts.push(before[field] ? `<s>${esc(before[field])}</s> → <em>${esc(after[field] || "（なし）")}</em>` : `${field === "example" ? "例文" : field === "translation" ? "英訳" : field === "meaning" ? "意味" : "読み"}を追加 <em>${esc(after[field])}</em>`);
            }
        });
        return parts.join("<br>") || "その他の項目を変更";
    }

    async function importIntoDeck(deckId, file) {
        const words = await parseFile(file);
        if (!words) return;
        let preview;
        try {
            preview = await api(`/api/decks/${encodeURIComponent(deckId)}/import/preview`, { method: "POST", body: JSON.stringify({ words }) });
        } catch (error) {
            if (error.body && error.body.problems) showProblems(error.body);
            else ui().toast("確認できませんでした", error.message);
            return;
        }
        const deck = deckById(deckId);
        const total = preview.changed.length + preview.added.length;
        const { element, close } = ui().sheet(`
            <h2>インポートの確認</h2>
            <p class="tg-sheet-sub">${esc(file.name)} → ${esc(deck.name)}</p>
            <div class="tg-pills">
                <span class="tg-pill is-changed">${preview.changed.length} 変更</span>
                <span class="tg-pill is-added">${preview.added.length} 追加</span>
                <span class="tg-pill is-missing">${preview.missing.length} ファイルにない</span>
                <span class="tg-pill">${preview.unchanged} そのまま</span>
            </div>
            <div class="tg-import-body">
                ${preview.changed.length ? `<p class="tg-import-sec">変更</p>${preview.changed.map(c => `<div class="tg-import-item"><b lang="ja">${esc(c.after.word)}</b><span>${fieldsSummary(c.before, c.after)}</span></div>`).join("")}` : ""}
                ${preview.added.length ? `<p class="tg-import-sec">追加</p>${preview.added.map(a => `<div class="tg-import-item"><b lang="ja">${esc(a.word)}</b><span>${esc(a.reading)} · ${esc(a.meaning)}</span></div>`).join("")}` : ""}
                ${preview.missing.length ? `<p class="tg-import-sec">ファイルにない（チェックした単語だけ削除）</p>${preview.missing.map(m => `<label class="tg-import-item"><input type="checkbox" data-remove="${esc(m.word)}"><b lang="ja">${esc(m.word)}</b><span>${esc(m.reading)} · ${esc(m.meaning)}</span></label>`).join("")}` : ""}
                ${!total && !preview.missing.length ? `<p class="tg-sheet-sub" style="margin-top:16px">変更はありません。</p>` : ""}
            </div>
            <div class="tg-import-foot">
                <p>反映前の状態を保存します。あとで元に戻せます。</p>
                <button type="button" class="tg-btn tg-btn-primary" style="width:100%;min-height:50px" data-apply>反映する（${total}語）</button>
            </div>`, { tall: true, label: "インポートの確認" });
        const applyButton = element.querySelector("[data-apply]");
        const updateCount = () => {
            const removing = element.querySelectorAll("[data-remove]:checked").length;
            applyButton.textContent = `反映する（${total + removing}語）`;
            applyButton.disabled = total + removing === 0;
        };
        element.addEventListener("change", updateCount);
        updateCount();
        applyButton.addEventListener("click", async () => {
            const remove = [...element.querySelectorAll("[data-remove]:checked")].map(box => box.dataset.remove);
            applyButton.disabled = true;
            try {
                const result = await api(`/api/decks/${encodeURIComponent(deckId)}/import/apply`, { method: "POST", body: JSON.stringify({ words, remove }) });
                close();
                await refreshDecks();
                hooks.onChanged(deckId, { words: true });
                ui().toast(`反映しました（${result.count}語）`, "", { label: "元に戻す", run: () => undoImport(deckId) });
                if (!deck.lineMode) suggestLineMode(deckId, words);
            } catch (error) {
                applyButton.disabled = false;
                ui().toast("反映できませんでした", error.message);
            }
        });
    }

    async function undoImport(deckId) {
        try {
            const result = await api(`/api/decks/${encodeURIComponent(deckId)}/import/undo`, { method: "POST", body: "{}" });
            await refreshDecks();
            hooks.onChanged(deckId, { words: true });
            ui().toast(`元に戻しました（${result.count}語）`);
        } catch (error) { ui().toast("元に戻せませんでした", error.message); }
    }

    // ----- 路線モード suggestion -----
    function suggestLineMode(deckId, words) {
        if (!window.TangoLines || !Array.isArray(words) || words.length < 5) return;
        const stations = words.filter(item => item && TangoLines.stopsFor(item.word).length).length;
        if (stations / words.length < 0.6) return;
        const deck = deckById(deckId);
        if (!deck || deck.lineMode) return;
        const { element, close } = ui().dialog(`
            <div class="tg-dialog-icon">🚇</div>
            <h2>路線モードをオンにする？</h2>
            <p>このデッキの単語は、ほとんどが東京の駅名です。<br>路線バッジや「次の駅」クイズが使えます。</p>
            <button type="button" class="tg-btn tg-btn-primary" data-on>オンにする</button>
            <button type="button" class="tg-btn tg-btn-ghost" data-later>あとで</button>`, { label: "路線モード" });
        element.querySelector("[data-later]").addEventListener("click", close);
        element.querySelector("[data-on]").addEventListener("click", async () => {
            close();
            try {
                await api(`/api/decks/${encodeURIComponent(deckId)}`, { method: "PATCH", body: JSON.stringify({ lineMode: true }) });
                await refreshDecks();
                hooks.onChanged(deckId, { lineMode: true });
            } catch (error) { ui().toast("保存できませんでした", error.message); }
        });
    }

    // ----- Delete -----
    function confirmDelete(deckId) {
        const deck = deckById(deckId);
        const fileName = deck.id === "main" ? "db.json" : `${deck.name}.json`;
        const { element, close } = ui().dialog(`
            <h2>「${esc(deck.name)}」を削除しますか？</h2>
            <p>${deck.count || 0}語が消えます。<br>削除の前に <b>${esc(fileName)}</b> を自動で保存します。</p>
            <button type="button" class="tg-btn tg-btn-danger" data-delete>バックアップして削除</button>
            <button type="button" class="tg-btn tg-btn-ghost" data-cancel>キャンセル</button>`, { label: "デッキの削除" });
        element.querySelector("[data-cancel]").addEventListener("click", close);
        element.querySelector("[data-delete]").addEventListener("click", async event => {
            event.currentTarget.disabled = true;
            try {
                await exportDeck(deckId);  // the backup comes first; if it fails nothing is deleted
                await api(`/api/decks/${encodeURIComponent(deckId)}`, { method: "DELETE" });
                close();
                await refreshDecks();
                hooks.onDeleted(deckId);
                ui().toast(`「${deck.name}」を削除しました`, "バックアップを保存しました");
            } catch (error) {
                close();
                ui().toast("削除できませんでした", error.message);
            }
        });
    }

    window.TangoDecksUI = {
        init(options) { hooks = Object.assign(hooks, options); },
        render,
        refresh: refreshDecks,
        openMenu,
        openNewDeck,
        isLineDeck(deckId) { const deck = deckById(deckId); return Boolean(deck && deck.lineMode); },
        deckName(deckId) { const deck = deckById(deckId); return deck ? deck.name : null; },
        deckCount(deckId) { const deck = deckById(deckId); return deck ? deck.count : null; }
    };
})();
