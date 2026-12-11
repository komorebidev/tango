p='/home/claude/tango/tangoapp/templates/index.html'; s=open(p).read()
def rep(a,b,cnt=1):
    global s
    assert s.count(a)==cnt,(a[:100],s.count(a)); s=s.replace(a,b)

# ---- sounds ----
rep('''        function logAnswer(item, ok) {
            if (!window.TangoLog || !item) return;''','''        function logAnswer(item, ok) {
            if (window.TangoSound) TangoSound.play(ok ? "correct" : "wrong");
            if (!window.TangoLog || !item) return;''')
rep('''        function finishSession() {
            if (sessionFinished) {
                return;
            }''','''        function finishSession() {
            if (sessionFinished) {
                return;
            }
            if (window.TangoSound) TangoSound.play("done");''')
rep('''            art.classList.add("mascot-hop");
        }
        document.getElementById("home-mascot").addEventListener("click", hopMascot);''','''            art.classList.add("mascot-hop");
            if (window.TangoSound) TangoSound.play("hop");
        }
        document.getElementById("home-mascot").addEventListener("click", hopMascot);''')

# ---- goal ring + season decor (home) ----
rep('''        function renderHomeMascot(expr = "happy") {''','''        function todaysCount() {
            if (!window.TangoLog) return 0;
            const start = new Date();
            start.setHours(0, 0, 0, 0);
            return TangoLog.read().answers.filter(answer => answer[0] >= start.getTime()).length;
        }

        function updateGoalRing() {
            const goal = window.TangoSettings ? TangoSettings.get("goal") : 20;
            const count = todaysCount();
            const done = count >= goal;
            const pct = Math.min(1, count / goal);
            document.getElementById("goal-ring-bar").style.strokeDashoffset = `${326.7 * (1 - pct)}`;
            document.getElementById("home-mascot-wrap").classList.toggle("is-done", done);
            const tag = document.getElementById("goal-tag");
            tag.textContent = done ? "達成！" : `${count} / ${goal}`;
            tag.setAttribute("aria-label", done ? `今日の目標${goal}枚を達成` : `今日の目標 ${goal}枚中${count}枚`);
            return done;
        }

        const SEASON_SHAPES = {
            spring: '<svg viewBox="0 0 20 20"><path d="M10 2 q6 4 4 11 q-4 5 -8 0 q-2 -7 4 -11z" fill="#F2A7B4"/></svg>',
            autumn: '<svg viewBox="0 0 20 20"><path d="M10 1 l2 6 6 -2 -3 6 4 3 -6 1 -1 5 -2 -4 -2 4 -1 -5 -6 -1 4 -3 -3 -6 6 2z" fill="#D9643C"/></svg>',
            winter: '<svg viewBox="0 0 20 20"><g stroke="#9FB3C8" stroke-width="2" stroke-linecap="round"><path d="M10 2v16M3 6l14 8M17 6L3 14"/></g></svg>'
        };

        function renderSeasonDecor() {
            const decor = document.getElementById("season-decor");
            const on = window.TangoMascot && TangoMascot.seasonalOn();
            const shape = on ? SEASON_SHAPES[TangoMascot.season()] : null;
            decor.textContent = "";
            decor.classList.toggle("hidden", !shape);
            if (!shape) return;
            const still = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
            for (let i = 0; i < 9; i++) {
                const bit = document.createElement("span");
                bit.innerHTML = shape;
                bit.style.left = `${5 + Math.random() * 90}%`;
                bit.style.setProperty("--drift", `${Math.round(Math.random() * 60 - 30)}px`);
                bit.style.animationDuration = `${10 + Math.random() * 8}s`;
                bit.style.animationDelay = `${-Math.random() * 16}s`;
                const size = 10 + Math.random() * 8;
                bit.style.width = bit.style.height = `${size}px`;
                if (still) bit.style.top = `${20 + Math.random() * 340}px`;
                decor.appendChild(bit);
            }
        }

        function renderHomeMascot(expr = "happy") {
            if (updateGoalRing() && expr === "happy") expr = "cheer";''')
rep('''        function showHome() {
            setSessionChrome(false);
            updateHomeStats();''','''        function showHome() {
            setSessionChrome(false);
            updateHomeStats();
            renderHomeMascot();
            document.getElementById("season-decor").classList.toggle("hidden", !document.getElementById("season-decor").childElementCount);''')
rep('''        function showLevels() {
            setSessionChrome(false);''','''        function showLevels() {
            setSessionChrome(false);
            document.getElementById("season-decor").classList.add("hidden");
            renderLinePicker();''')

# ---- mini quiz B ----
rep('''            bubbleItem = next;
            // Several spellings''','''            bubbleItem = next;
            renderBubbleQuiz(next, words);
            // Several spellings''')
rep('''        // Shrink instead of cutting off: the word line down to 20px, the meaning down to 12px.''','''        // Mini quiz: three meanings to choose from; the reading and full meaning show after.
        function shortMeaning(text) {
            const first = String(text || "").split(/;\\s*|\\s+\\/\\s+|\\s+—\\s+/)[0].replace(/\\s*[（(][^)）]*[)）]/g, "").trim();
            return first || String(text || "").trim();
        }

        function renderBubbleQuiz(item, words) {
            const box = document.getElementById("home-word");
            const choices = document.getElementById("bubble-choices");
            const result = document.getElementById("bubble-result");
            const right = shortMeaning(item.meaning);
            const others = shuffledCopy(words.filter(other => other.word !== item.word && other.meaning))
                .map(other => shortMeaning(other.meaning))
                .filter((meaning, index, list) => meaning && meaning !== right && list.indexOf(meaning) === index)
                .slice(0, 2);
            choices.textContent = "";
            result.textContent = "";
            result.className = "bubble-result";
            box.classList.remove("is-answered");
            box.classList.toggle("is-quiz", Boolean(right) && others.length === 2);
            if (!box.classList.contains("is-quiz")) return;
            shuffledCopy([right, ...others]).forEach(meaning => {
                const button = document.createElement("button");
                button.type = "button";
                button.className = "bubble-choice";
                button.textContent = meaning;
                button.title = meaning;
                button.addEventListener("click", () => answerBubbleQuiz(item, meaning === right));
                choices.appendChild(button);
            });
        }

        function answerBubbleQuiz(item, ok) {
            const box = document.getElementById("home-word");
            const result = document.getElementById("bubble-result");
            box.classList.remove("is-quiz");
            box.classList.add("is-answered");
            result.textContent = ok ? "正解！" : "ざんねん、正しくはこちら";
            result.className = `bubble-result ${ok ? "is-right" : "is-wrong"}`;
            fitBubbleText();
            if (window.TangoSound) TangoSound.play(ok ? "correct" : "wrong");
            if (window.TangoLog) TangoLog.recordAnswer("main", item, ok, "quiz");
            const id = window.TangoMascot ? TangoMascot.current() : null;
            if (id) {
                renderHomeMascot(ok ? "cheer" : "encourage");
                const art = document.querySelector("#home-mascot svg");
                if (art && ok) art.classList.add("mascot-hop");
            } else {
                updateGoalRing();
            }
            updateHomeStats();
        }

        // Shrink instead of cutting off: the word line down to 20px, the meaning down to 12px.''')

# ---- stations ----
rep('''        function renderPrompt(item) {''','''        // ----- Stations: badges, line strip, line study -----
        function stopsForItem(item) {
            if (!window.TangoLines || !item) return [];
            const deck = item.deck || activeDeckId;
            if (deck !== "stations") return [];
            return TangoLines.stopsFor(item.word);
        }

        function badgeHtml(stop) {
            const [letter, number] = stop.number.split("-");
            return `<span class="line-badge" style="--line-color:${stop.line.color}" role="img" aria-label="${stop.line.name} ${stop.number}"><b>${letter}</b><i>${number}</i></span>`;
        }

        function renderBadges(item, onlyLine) {
            const holder = document.getElementById("line-badges");
            let stops = stopsForItem(item);
            if (onlyLine) stops = stops.filter(stop => stop.line.code === onlyLine.code);
            holder.innerHTML = stops.map(badgeHtml).join("");
            holder.classList.toggle("hidden", stops.length === 0);
        }

        function renderLineStrip(item) {
            const holder = document.getElementById("line-strip");
            const stops = stopsForItem(item).slice(0, 2);
            holder.textContent = "";
            holder.classList.toggle("hidden", stops.length === 0);
            stops.forEach(stop => {
                const list = stop.line.stations;
                const before = list[stop.index - 1];
                const after = list[stop.index + 1];
                const strip = document.createElement("div");
                strip.className = "line-strip";
                strip.style.setProperty("--line-color", stop.line.color);
                strip.innerHTML = '<div class="line-strip-row"><span></span><strong></strong><span></span></div><div class="line-strip-track" aria-hidden="true"></div><div class="line-strip-note"></div>';
                const cells = strip.querySelectorAll(".line-strip-row > *");
                cells[0].textContent = before ? `← ${before[0]}` : "始発";
                cells[1].textContent = String(item.word).split(/[、,，/／]/)[0];
                cells[2].textContent = after ? `${after[0]} →` : "終点";
                strip.querySelector(".line-strip-note").textContent = `${stop.line.name} ${stop.number}`;
                holder.appendChild(strip);
            });
        }

        let selectedLine = null;      // a TangoLines entry, or null for every line
        let selectedLineStyle = "order";
        let lastLineSession = null;

        function lineItems(line) {
            const byWord = new Map(originalDeck.map(item => [String(item.word).split(/[、,，/／]/)[0].trim(), item]));
            return line.stations.map(([name]) => byWord.get(name)).filter(Boolean);
        }

        function renderLinePicker() {
            const picker = document.getElementById("line-picker");
            const isStations = activeDeckId === "stations" && Boolean(window.TangoLines);
            picker.classList.toggle("hidden", !isStations);
            if (!isStations) {
                selectedLine = null;
                applyLineChoice();
                return;
            }
            const grid = document.getElementById("line-grid");
            if (!grid.childElementCount) {
                const all = document.createElement("button");
                all.type = "button";
                all.className = "line-chip";
                all.setAttribute("role", "radio");
                all.innerHTML = '<span class="line-dot">全</span><small>全路線</small>';
                all.addEventListener("click", () => { selectedLine = null; applyLineChoice(); });
                grid.appendChild(all);
                TangoLines.forEach(line => {
                    const chip = document.createElement("button");
                    chip.type = "button";
                    chip.className = "line-chip";
                    chip.setAttribute("role", "radio");
                    chip.dataset.line = line.code;
                    chip.innerHTML = `<span class="line-dot" style="--line-color:${line.color}">${line.code}</span><small>${line.name}</small>`;
                    chip.addEventListener("click", () => { selectedLine = line; applyLineChoice(); });
                    grid.appendChild(chip);
                });
            }
            applyLineChoice();
        }

        function applyLineChoice() {
            document.querySelectorAll(".line-chip").forEach(chip => {
                chip.setAttribute("aria-checked", String((chip.dataset.line || null) === (selectedLine ? selectedLine.code : null)));
            });
            const byLine = Boolean(selectedLine);
            document.getElementById("line-styles").classList.toggle("hidden", !byLine);
            document.getElementById("line-start").classList.toggle("hidden", !byLine);
            document.querySelector(".level-options").classList.toggle("hidden", byLine);
            document.getElementById("level-subheading").classList.toggle("hidden", byLine);
            document.getElementById("mode-options").classList.toggle("hidden", byLine && selectedLineStyle === "next");
            document.querySelectorAll(".line-style").forEach(option => {
                option.setAttribute("aria-checked", String(option.dataset.style === selectedLineStyle));
            });
            if (byLine) {
                const items = lineItems(selectedLine);
                const first = selectedLine.stations[0];
                const last = selectedLine.stations[selectedLine.stations.length - 1];
                document.getElementById("line-style-order").textContent = `${first[0]} ${first[1]} → ${last[0]} ${last[1]}`;
                document.getElementById("line-start").textContent = `${selectedLine.name}をはじめる（${items.length}駅）`;
            }
        }

        document.querySelectorAll(".line-style").forEach(option => {
            option.addEventListener("click", () => {
                selectedLineStyle = option.dataset.style;
                applyLineChoice();
            });
        });

        function startLineSession(spec = { line: selectedLine, style: selectedLineStyle }) {
            const items = lineItems(spec.line);
            if (!items.length) return;
            lastLineSession = spec;
            let deck;
            if (spec.style === "next") {
                deck = [];
                for (let i = 0; i < items.length - 1; i++) {
                    deck.push({ ...items[i + 1], __prev: items[i], __line: spec.line });
                }
            } else {
                deck = spec.style === "shuffle" ? shuffledCopy(items) : items.map(item => ({ ...item, __line: spec.line }));
            }
            startSession(deck.length, deck, spec.style === "next" ? "next" : null);
        }

        document.getElementById("line-start").addEventListener("click", () => startLineSession());

        function renderPrompt(item) {''')
# prompt for next mode + badges
rep('''            wordElement.classList.remove("is-meaning", "is-kana");
            promptSub.classList.add("hidden");
            speakWordButton.classList.remove("hidden");
            if (cardMode === "meaning") {''','''            wordElement.classList.remove("is-meaning", "is-kana");
            promptSub.classList.add("hidden");
            speakWordButton.classList.remove("hidden");
            document.getElementById("line-strip").classList.add("hidden");
            renderBadges(cardMode === "next" ? item.__prev : item, item.__line);
            if (cardMode === "next") {
                wordElement.textContent = String(item.__prev.word).split(/[、,，/／]/)[0];
                wordElement.lang = "ja";
                setWordLength(wordElement.textContent);
                promptSub.textContent = `次の駅は？（${item.__line.name}）`;
                promptSub.classList.remove("hidden");
                speakWordButton.classList.add("hidden");
            } else if (cardMode === "meaning") {''')
rep('''        function modeForCard(item) {
            let mode = sessionMode;''','''        function modeForCard(item) {
            if (item.__prev) return "next";
            let mode = sessionMode;''')
rep('''            const modeSuffix = sessionMode !== "reading" ? ` · ${MODES[cardMode].label}` : "";''','''            const modeLabel = cardMode === "next" ? "次の駅" : MODES[cardMode].label;
            const lineLabel = item.__line ? ` · ${item.__line.name}` : "";
            const modeSuffix = lineLabel + (sessionMode !== "reading" ? ` · ${modeLabel}` : "");''')
rep('''            if (cardMode !== "kanji" || sessionFinished || answerShownAsFeedback || typedResult) return;''','''            if ((cardMode !== "kanji" && cardMode !== "next") || sessionFinished || answerShownAsFeedback || typedResult) return;''')
rep('''            const choosing = cardMode === "kanji";''','''            const choosing = cardMode === "kanji" || cardMode === "next";
            choiceArea.querySelector(".kana-label").textContent = cardMode === "next" ? "次の駅をえらぶ" : "正しい漢字をえらぶ";
            choiceGrid.setAttribute("aria-label", cardMode === "next" ? "次の駅をえらぶ" : "正しい漢字をえらぶ");''')
rep('''            if (cardMode === "kanji" && /^[1-4]$/.test(event.key)) {''','''            if ((cardMode === "kanji" || cardMode === "next") && /^[1-4]$/.test(event.key)) {''')
# choices for next mode: nearby stations on the line
rep('''        function renderChoices(item) {
            const target = Array.from(item.word);''','''        function renderChoices(item) {
            if (cardMode === "next" && item.__line) {
                const names = item.__line.stations.map(([name]) => name);
                const here = names.indexOf(String(item.word).split(/[、,，/／]/)[0]);
                const prevName = String(item.__prev.word).split(/[、,，/／]/)[0];
                const near = names
                    .map((name, index) => ({ name, distance: Math.abs(index - here) }))
                    .filter(entry => entry.distance > 0 && entry.name !== prevName)
                    .sort((a, b) => a.distance - b.distance + (Math.random() - 0.5))
                    .slice(0, 6)
                    .map(entry => originalDeck.find(other => String(other.word).split(/[、,，/／]/)[0] === entry.name) || { word: entry.name });
                return drawChoices(item, shuffledCopy(near).slice(0, 3));
            }
            const target = Array.from(item.word);''')
rep('''            const options = shuffledCopy([item, ...shuffledCopy(others).slice(0, 3)]);
            choiceGrid.textContent = "";''','''            return drawChoices(item, shuffledCopy(others).slice(0, 3));
        }

        function drawChoices(item, distractors) {
            const options = shuffledCopy([item, ...distractors]);
            choiceGrid.textContent = "";''')
# showAnswer: line strip
rep('''            if (cardMode !== "reading") {
                wordElement.textContent = item.word;''','''            renderBadges(item, item.__line);
            renderLineStrip(item);
            if (cardMode !== "reading") {
                wordElement.textContent = item.word;''')
# startSession preset
rep('''        function startSession(size) {
            selectedLevelSize = size;
            currentDeck = getNextSessionWords(size);''','''        function startSession(size, preset = null, forcedMode = null) {
            selectedLevelSize = size;
            if (!preset) lastLineSession = null;
            currentDeck = preset ? [...preset] : getNextSessionWords(size);''')
rep('''            const keys = Object.keys(MODES);
            sessionMode = selectedMode === "random"
                ? keys[Math.floor(Math.random() * keys.length)]
                : selectedMode;''','''            const keys = Object.keys(MODES);
            sessionMode = forcedMode || (selectedMode === "random"
                ? keys[Math.floor(Math.random() * keys.length)]
                : selectedMode);''')
rep('''            renderCard();
            if (selectedMode === "random") {
                revealMode(''','''            renderCard();
            if (selectedMode === "random" && !forcedMode) {
                revealMode(''')
rep('''            if (!sessionFinished || !sessionDeck.length) return;
            // The shuffle bag has already advanced in finishSession(), so the next
            // session prefers unseen words until the current cycle is exhausted.
            startSession(selectedLevelSize);''','''            if (!sessionFinished || !sessionDeck.length) return;
            if (lastLineSession) {
                startLineSession(lastLineSession);
                return;
            }
            // The shuffle bag has already advanced in finishSession(), so the next
            // session prefers unseen words until the current cycle is exhausted.
            startSession(selectedLevelSize);''')
# init season decor
rep('''        renderDeckCards();
        updateHomeStats();
        setupHomeWord();''','''        renderDeckCards();
        updateHomeStats();
        renderSeasonDecor();
        setupHomeWord();''')
open(p,'w').write(s); print("js ok")
