p='/home/claude/tango/tangoapp/templates/index.html'
s=open(p).read()
def rep(a,b,cnt=1):
    global s
    assert s.count(a)==cnt, (a[:100], s.count(a))
    s=s.replace(a,b)
REF='<symbol id="i-refresh" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M20 12a8 8 0 1 1-2.3-5.7M20 4v5h-5"/></symbol>'
rep('''            <symbol id="i-home"''','            '+REF+'\n            <symbol id="i-home"')
rep('''            <button type="button" class="weak-deck hidden" id="weak-deck" data-weak-deck>''','''            <div class="home-word hidden" id="home-word">
                <a class="home-mascot" id="home-mascot" href="/mascot" aria-label="マスコットを変える"></a>
                <div class="word-bubble" role="group" aria-labelledby="bubble-label">
                    <div class="word-bubble-head">
                        <span class="word-bubble-label" id="bubble-label">この単語、覚えてる？</span>
                        <span class="word-bubble-actions">
                            <button type="button" class="icon-button" id="bubble-speak" aria-label="発音を聞く"><svg class="tg-icon" aria-hidden="true"><use href="#i-speaker"/></svg></button>
                            <button type="button" class="icon-button" id="bubble-next" aria-label="別の単語"><svg class="tg-icon" aria-hidden="true"><use href="#i-refresh"/></svg></button>
                        </span>
                    </div>
                    <div class="word-bubble-main">
                        <span class="word-bubble-word" id="bubble-word" lang="ja"></span>
                        <span class="word-bubble-reading" id="bubble-reading" lang="ja"></span>
                    </div>
                    <div class="word-bubble-meaning" id="bubble-meaning"></div>
                </div>
            </div>
            <button type="button" class="weak-deck hidden" id="weak-deck" data-weak-deck>''')
rep('''            <h2 id="summary-title">おつかれさま！</h2>
            <p id="summary-message"></p>
''','''            <div class="summary-hero" id="summary-hero">
                <div class="summary-mascot" id="summary-mascot" aria-hidden="true"></div>
                <div class="summary-bubble">
                    <h2 id="summary-title">おつかれさま！</h2>
                    <p id="summary-message"></p>
                </div>
            </div>
''')
rep('''        /* ----- Streak, offline, 苦手 deck ----- */''','''        /* ----- Mascot + この単語、覚えてる？ (home) ----- */
        .home-word { display: flex; align-items: flex-end; gap: var(--space-1); margin: 0 0 var(--space-5); }
        .home-mascot { flex: none; display: block; width: 104px; height: 104px; border-radius: var(--radius-lg); }
        .home-mascot:focus-visible { outline: 3px solid var(--focus-ring); outline-offset: 2px; }
        .home-mascot svg, .summary-mascot svg { display: block; width: 100%; height: 100%; }
        .mascot-bob { animation: mascot-bob 2.4s ease-in-out infinite; transform-origin: 50% 90%; }
        .mascot-jump { animation: mascot-jump 1s cubic-bezier(.3,.7,.4,1) 3; transform-origin: 50% 100%; }
        @keyframes mascot-bob { 0%, 100% { transform: translateY(0); } 50% { transform: translateY(-6px); } }
        @keyframes mascot-jump { 0%, 100% { transform: translateY(0) scale(1); } 30% { transform: translateY(-14px) scale(.96, 1.04); } 60% { transform: translateY(0) scale(1.05, .95); } }
        .word-bubble {
            position: relative;
            flex: 1;
            min-width: 0;
            margin-bottom: var(--space-4);
            padding: var(--space-3) var(--space-2) var(--space-3) var(--space-4);
            border: 1px solid var(--line);
            border-radius: var(--radius-md);
            background: var(--surface);
            box-shadow: var(--shadow-card);
        }
        .home-mascot:not(.hidden) + .word-bubble::before {
            content: "";
            position: absolute;
            left: -7px;
            bottom: 22px;
            width: 12px;
            height: 12px;
            background: var(--surface);
            border-left: 1px solid var(--line);
            border-bottom: 1px solid var(--line);
            transform: rotate(45deg);
        }
        .word-bubble-head { display: flex; align-items: center; justify-content: space-between; gap: var(--space-2); }
        .word-bubble-label { color: var(--sakura-ink); font-size: 12px; line-height: 16px; font-weight: 700; }
        .word-bubble-actions { display: flex; margin: -8px 0 -8px; }
        .word-bubble-actions .icon-button { width: 40px; height: 40px; }
        .word-bubble-main { display: flex; flex-wrap: wrap; align-items: baseline; gap: 2px var(--space-3); padding-right: var(--space-2); }
        .word-bubble-word { font-family: var(--font-jp); font-size: 30px; line-height: 38px; font-weight: 700; }
        .word-bubble-reading { font-family: var(--font-jp); font-size: 14px; font-weight: 300; letter-spacing: .15em; color: var(--ink-muted); }
        .word-bubble-meaning { padding-right: var(--space-2); font-size: 14px; line-height: 20px; font-weight: 600; }

        /* ----- Streak, offline, 苦手 deck ----- */''')
rep('''        #summary-message {''','''        .summary-hero { display: flex; align-items: center; justify-content: center; gap: var(--space-2); margin-top: var(--space-2); }
        .summary-mascot { flex: none; width: 128px; height: 128px; }
        .summary-bubble {
            position: relative;
            padding: var(--space-3) var(--space-4);
            border: 1px solid var(--line);
            border-radius: var(--radius-md);
            background: var(--surface);
            text-align: left;
            box-shadow: var(--shadow-card);
        }
        .summary-bubble::before {
            content: "";
            position: absolute;
            left: -7px;
            top: 28px;
            width: 12px;
            height: 12px;
            background: var(--surface);
            border-left: 1px solid var(--line);
            border-bottom: 1px solid var(--line);
            transform: rotate(45deg);
        }
        .summary-hero.no-mascot .summary-bubble { border: 0; box-shadow: none; padding: 0; text-align: center; }
        .summary-hero.no-mascot .summary-bubble::before { display: none; }
        .summary .summary-bubble h2 { font-size: 22px; line-height: 28px; margin: 0 0 4px; }
        .summary .summary-hero.no-mascot .summary-bubble h2 { font-size: 28px; line-height: 34px; }
        .summary-bubble #summary-message { font-size: 14px; line-height: 20px; }
        #summary-message {''')
rep('''    <script src="/static/study-log.js"></script>''','''    <script src="/static/study-log.js"></script>
    <script src="/static/mascot.js"></script>''')
rep('''            reviewButton.textContent = `まちがえた${missedFirstRound.length}語を復習`;''','''            renderSummaryMascot(accuracy);
            reviewButton.textContent = `まちがえた${missedFirstRound.length}語を復習`;''')
rep('''        function renderSummaryMissed() {''','''        // The mascot reacts to the score; with マスコット「なし」 the title is shown plainly.
        function renderSummaryMascot(accuracy) {
            const hero = document.getElementById("summary-hero");
            const art = document.getElementById("summary-mascot");
            const id = window.TangoMascot ? TangoMascot.current() : null;
            hero.classList.toggle("no-mascot", !id);
            art.classList.toggle("hidden", !id);
            const title = document.getElementById("summary-title");
            let expr = "encourage";
            if (accuracy >= 80) {
                expr = "cheer";
                title.textContent = "やったね！";
            } else if (accuracy >= 50) {
                expr = "happy";
                title.textContent = "いい調子！";
            } else {
                title.textContent = "つぎは覚えられるよ";
            }
            if (!id) {
                title.textContent = "おつかれさま！";
                art.innerHTML = "";
                return;
            }
            art.innerHTML = TangoMascot.svg(id, expr, 128);
            art.firstElementChild.classList.add(expr === "cheer" ? "mascot-jump" : "mascot-bob");
        }

        // ----- Home: mascot + この単語、覚えてる？ (a random word from My vocabulary on each load) -----
        let mainDeckWords = [];
        let bubbleItem = null;

        function renderHomeMascot() {
            const holder = document.getElementById("home-mascot");
            const id = window.TangoMascot ? TangoMascot.current() : null;
            holder.classList.toggle("hidden", !id);
            holder.innerHTML = id ? TangoMascot.svg(id, "happy", 104) : "";
            if (id) {
                holder.firstElementChild.classList.add("mascot-bob");
                holder.setAttribute("aria-label", `マスコット（${TangoMascot.info(id).name}）を変える`);
            }
        }

        function renderBubbleWord() {
            const box = document.getElementById("home-word");
            const words = mainDeckWords.filter(item => item && item.word);
            if (!words.length) {
                box.classList.add("hidden");
                return;
            }
            let next = words[Math.floor(Math.random() * words.length)];
            if (words.length > 1 && bubbleItem && next.word === bubbleItem.word) {
                next = words[(words.indexOf(next) + 1) % words.length];
            }
            bubbleItem = next;
            document.getElementById("bubble-word").textContent = next.word;
            document.getElementById("bubble-reading").textContent = next.reading || "";
            document.getElementById("bubble-meaning").textContent = next.meaning || "";
            box.classList.remove("hidden");
        }

        async function setupHomeWord() {
            renderHomeMascot();
            if (!mainDeckWords.length) {
                try {
                    mainDeckWords = activeDeckId === "main" && originalDeck.length ? originalDeck : await fetchDeck("main");
                } catch (error) {
                    mainDeckWords = [];
                }
            }
            renderBubbleWord();
        }

        document.getElementById("bubble-next").addEventListener("click", renderBubbleWord);
        document.getElementById("bubble-speak").addEventListener("click", () => {
            if (!bubbleItem) return;
            const reading = String(bubbleItem.reading || "").split(/[、,，/／・]/)[0].trim();
            speak(reading || bubbleItem.word);
        });

        function renderSummaryMissed() {''')
rep('''            const response = await fetch(`/api/vocabulary?deck=${encodeURIComponent(deckId)}`);

            if (!response.ok) {''','''            const response = await fetch(`/api/vocabulary?deck=${encodeURIComponent(deckId)}`);

            if (response.ok && deckId === "main") {
                const words = await response.clone().json().catch(() => null);
                if (Array.isArray(words)) mainDeckWords = words;
            }

            if (!response.ok) {''')
rep('''        renderDeckCards();
        updateHomeStats();
        const startDeck''','''        renderDeckCards();
        updateHomeStats();
        const startDeck''')
rep('''            loadVocabulary();
        }''','''            loadVocabulary().then(setupHomeWord);
        }''')
open(p,'w').write(s); print("ok")
