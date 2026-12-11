p='tangoapp/templates/index.html'
s=open(p).read()
def rep(a,b,cnt=1):
    global s
    assert s.count(a)==cnt, (a[:100], s.count(a))
    s=s.replace(a,b)

# deck names / colors
rep('''        const deckColors = {
            main: "var(--sakura)",''','''        const deckColors = {
            weak: "var(--sakura-ink)",
            main: "var(--sakura)",''')
src_names = s[s.index('        const deckNames = {'):s.index('};', s.index('        const deckNames = {'))+2]
print(src_names)

rep(src_names, '''        const deckNames = {
            weak: "苦手",
            main: "My vocabulary",
            common: "Common",
            school: "School",
            stations: "駅名"
        };''')

# ---- new state + helpers after typedResult decl ----
rep('''        let typedResult = null;
''','''        let typedResult = null;

        // ----- Study modes -----
        const MODES = {
            reading: { label: "読み", desc: "漢字を見て、読みを入力" },
            meaning: { label: "意味から", desc: "英語を見て、日本語を思い出す" },
            kanji: { label: "漢字", desc: "読みを見て、漢字を選ぶ" }
        };
        const MODE_KEY = "tango-study-mode-v1";
        let selectedMode = "reading";
        try { selectedMode = localStorage.getItem(MODE_KEY) || "reading"; } catch (e) {}
        if (selectedMode !== "random" && !MODES[selectedMode]) selectedMode = "reading";
        let sessionMode = "reading";   // the mode this session uses (random resolves to one)
        let cardMode = "reading";      // the current card (falls back to 読み if the card can't do the mode)
        let sessionStartedAt = 0;
        let repeatCounts = new Map();  // short-term repetition: how often each word was re-queued
        const promptSub = document.getElementById("prompt-sub");
        const repeatBadge = document.getElementById("repeat-badge");
        const choiceArea = document.getElementById("choice-area");
        const choiceGrid = document.getElementById("choice-grid");
        const choiceStatus = document.getElementById("choice-status");
        const kanaLabel = document.getElementById("kana-label");

        function renderModeOptions() {
            document.querySelectorAll(".mode-option").forEach(option => {
                option.setAttribute("aria-checked", String(option.dataset.mode === selectedMode));
            });
        }

        document.querySelectorAll(".mode-option").forEach(option => {
            option.addEventListener("click", () => {
                selectedMode = option.dataset.mode;
                try { localStorage.setItem(MODE_KEY, selectedMode); } catch (e) {}
                renderModeOptions();
            });
        });
        renderModeOptions();

        function logAnswer(item, ok) {
            if (!window.TangoLog || !item) return;
            TangoLog.recordAnswer(item.deck || activeDeckId, item, ok, cardMode);
            // A re-queued card answered right no longer needs the end-of-round review.
            if (ok && item.__repeat) {
                missedThisRound = missedThisRound.filter(missed => missed.word !== item.word);
            }
        }

        // Short-term repetition: put a missed card back 3–5 cards later (at most twice per round).
        function queueRepeat(item) {
            const count = repeatCounts.get(item.word) || 0;
            if (count >= 2) return -1;
            const remaining = currentDeck.length - currentIndex - 1;
            const gap = Math.min(remaining, 3 + Math.floor(Math.random() * 3));
            currentDeck.splice(currentIndex + 1 + gap, 0, { ...item, __repeat: true });
            repeatCounts.set(item.word, count + 1);
            return gap;
        }

        function unqueueRepeat(item) {
            for (let i = currentDeck.length - 1; i > currentIndex; i--) {
                if (currentDeck[i].__repeat && currentDeck[i].word === item.word) {
                    currentDeck.splice(i, 1);
                    repeatCounts.set(item.word, Math.max(0, (repeatCounts.get(item.word) || 1) - 1));
                    return;
                }
            }
        }

        function againText(gap) {
            if (gap < 0) return "";
            return gap === 0 ? "次にもう一度" : `${gap}枚後にもう一度`;
        }

        function setWordLength(text) {
            wordElement.style.setProperty("--len", String(Math.max(2, Array.from(text || "").length)));
        }

        function firstReadingOf(item) {
            return String(item && item.reading || "").split(/[、,，/／・]/)[0].trim();
        }

        function choicePool() {
            return originalDeck.filter(entry => entry && entry.word);
        }

        function modeForCard(item) {
            let mode = sessionMode;
            if (mode === "meaning" && !item.meaning) mode = "reading";
            if (mode === "kanji" && (!firstReadingOf(item) || choicePool().length < 2)) mode = "reading";
            return mode;
        }

        function renderPrompt(item) {
            wordElement.classList.remove("is-meaning", "is-kana");
            promptSub.classList.add("hidden");
            speakWordButton.classList.remove("hidden");
            if (cardMode === "meaning") {
                wordElement.textContent = item.meaning;
                wordElement.lang = "en";
                wordElement.classList.add("is-meaning");
                // Hearing the word would give the answer away.
                speakWordButton.classList.add("hidden");
            } else if (cardMode === "kanji") {
                const reading = firstReadingOf(item);
                wordElement.textContent = reading;
                wordElement.lang = "ja";
                wordElement.classList.add("is-kana");
                setWordLength(reading);
                if (item.meaning) {
                    promptSub.textContent = item.meaning;
                    promptSub.classList.remove("hidden");
                }
            } else {
                wordElement.textContent = item.word;
                wordElement.lang = "ja";
                setWordLength(item.word);
            }
            if (!("speechSynthesis" in window)) speakWordButton.classList.add("hidden");
        }

        function shuffledCopy(list) {
            const copy = [...list];
            for (let i = copy.length - 1; i > 0; i--) {
                const j = Math.floor(Math.random() * (i + 1));
                [copy[i], copy[j]] = [copy[j], copy[i]];
            }
            return copy;
        }

        // Kanji mode: the right word plus up to 3 look-alikes from the same deck.
        function renderChoices(item) {
            const target = Array.from(item.word);
            const targetChars = new Set(target);
            const others = choicePool()
                .filter(entry => entry.word !== item.word)
                .map(entry => {
                    const chars = Array.from(entry.word);
                    const shared = chars.filter(ch => targetChars.has(ch)).length;
                    return { entry, score: shared * 2 - Math.abs(chars.length - target.length) + Math.random() * 1.5 };
                })
                .sort((a, b) => b.score - a.score)
                .slice(0, 8)
                .map(scored => scored.entry);
            const options = shuffledCopy([item, ...shuffledCopy(others).slice(0, 3)]);
            choiceGrid.textContent = "";
            choiceGrid.classList.remove("is-done");
            options.forEach((option, index) => {
                const button = document.createElement("button");
                button.type = "button";
                button.className = "choice-button";
                button.lang = "ja";
                button.textContent = option.word;
                button.dataset.word = option.word;
                button.setAttribute("aria-label", `${index + 1}: ${option.word}`);
                button.addEventListener("click", () => chooseOption(option.word));
                choiceGrid.appendChild(button);
            });
            choiceStatus.textContent = "";
            choiceStatus.className = "kana-status";
        }

        function chooseOption(word) {
            if (cardMode !== "kanji" || sessionFinished || answerShownAsFeedback || typedResult) return;
            const item = currentDeck[currentIndex];
            if (!item) return;
            const ok = word === item.word;
            choiceGrid.classList.add("is-done");
            choiceGrid.querySelectorAll(".choice-button").forEach(button => {
                if (button.dataset.word === item.word) button.classList.add("is-correct");
                else if (button.dataset.word === word) button.classList.add("is-wrong");
            });
            if (ok) {
                typedResult = "correct";
                choiceStatus.textContent = "正解！";
                choiceStatus.className = "kana-status is-correct";
                markRemembered();
                return;
            }
            recordMissed(item);
            logAnswer(item, false);
            const gap = queueRepeat(item);
            showAnswer(item, true);
            choiceStatus.textContent = `正しくは「${item.word}」${gap >= 0 ? `　${againText(gap)}` : ""}`;
            choiceStatus.className = "kana-status is-wrong";
        }

        // Random mode: a slot reel spins and lands on the chosen mode.
        const modeReveal = document.getElementById("mode-reveal");
        const modeReelStrip = document.getElementById("mode-reel-strip");

        function revealMode(mode, done) {
            const reduce = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
            const keys = Object.keys(MODES);
            const sequence = [];
            for (let i = 0; i < 7; i++) sequence.push(keys[i % keys.length]);
            sequence.push(mode);
            modeReelStrip.textContent = "";
            sequence.forEach((key, index) => {
                const item = document.createElement("div");
                item.className = "mode-reel-item" + (index === sequence.length - 1 ? " is-final" : "");
                item.textContent = MODES[key].label;
                modeReelStrip.appendChild(item);
            });
            document.getElementById("mode-reveal-name").textContent = `${MODES[mode].label}モード`;
            document.getElementById("mode-reveal-desc").textContent = MODES[mode].desc;

            const offset = `translateY(-${(sequence.length - 1) * 96}px)`;
            modeReelStrip.classList.remove("is-spinning");
            modeReelStrip.style.transform = "translateY(0)";
            modeReveal.classList.remove("hidden", "is-landed", "is-leaving");

            let finished = false;
            const timers = [];
            const finish = () => {
                if (finished) return;
                finished = true;
                timers.forEach(clearTimeout);
                modeReveal.classList.add("is-leaving");
                setTimeout(() => {
                    modeReveal.classList.add("hidden");
                    modeReveal.classList.remove("is-leaving");
                    done();
                }, reduce ? 0 : 300);
            };
            modeReveal.onclick = finish;

            if (reduce) {
                modeReelStrip.style.transform = offset;
                modeReveal.classList.add("is-landed");
                timers.push(setTimeout(finish, 1200));
                return;
            }
            requestAnimationFrame(() => requestAnimationFrame(() => {
                modeReelStrip.classList.add("is-spinning");
                modeReelStrip.style.transform = offset;
            }));
            timers.push(setTimeout(() => modeReveal.classList.add("is-landed"), 1650));
            timers.push(setTimeout(finish, 2800));
        }
''')

# ---- showAnswer: put the word back for other modes ----
rep('''            answerRevealed = true;
            answerShownAsFeedback = asMissedFeedback;
            currentTutorItem = item;''','''            if (cardMode !== "reading") {
                wordElement.textContent = item.word;
                wordElement.lang = "ja";
                wordElement.classList.remove("is-meaning", "is-kana");
                setWordLength(item.word);
                promptSub.classList.add("hidden");
                if ("speechSynthesis" in window) speakWordButton.classList.remove("hidden");
            }

            answerRevealed = true;
            answerShownAsFeedback = asMissedFeedback;
            currentTutorItem = item;''')

# ---- renderCard ----
rep('''            const item = currentDeck[currentIndex];

            wordElement.textContent = item.word;
            wordElement.style.setProperty("--len", String(Math.max(2, Array.from(item.word || "").length)));
            deckChipName.textContent = deckNames[activeDeckId] || "";
            deckChipDot.style.background = deckColors[activeDeckId] || "var(--sakura)";
            hideAnswer();
            resetExampleHintForNewCard();

            answerRevealed = false;
            answerShownAsFeedback = false;
            typedResult = null;
            cardLabel.textContent = "読みを入力してください";
            setActionLabels("unanswered");
            resetKanaAnswer(item);''','''            const item = currentDeck[currentIndex];
            cardMode = modeForCard(item);

            const chipDeck = item.deck && activeDeckId === "weak" ? item.deck : activeDeckId;
            const modeSuffix = sessionMode !== "reading" ? ` · ${MODES[cardMode].label}` : "";
            deckChipName.textContent = (deckNames[chipDeck] || "") + modeSuffix;
            deckChipDot.style.background = deckColors[chipDeck] || "var(--sakura)";
            repeatBadge.classList.toggle("hidden", !item.__repeat);
            hideAnswer();
            renderPrompt(item);
            resetExampleHintForNewCard();

            answerRevealed = false;
            answerShownAsFeedback = false;
            typedResult = null;
            cardLabel.textContent = cardMode === "kanji"
                ? "正しい漢字をえらんでください"
                : "読みを入力してください";
            setActionLabels("unanswered");
            resetKanaAnswer(item);''')

# reveal toggle back restores prompt
rep('''            if (!answerShownAsFeedback) {
                hideAnswer();
                answerRevealed = false;
                cardLabel.textContent = "読みを入力してください";
                setActionLabels("unanswered");
            }''','''            if (!answerShownAsFeedback) {
                hideAnswer();
                renderPrompt(currentDeck[currentIndex]);
                answerRevealed = false;
                cardLabel.textContent = cardMode === "kanji"
                    ? "正しい漢字をえらんでください"
                    : "読みを入力してください";
                setActionLabels("unanswered");
            }''')

# ---- markMissed: log, queue, strip with note ----
rep('''            recordMissed(item);
            const wasRevealed = answerRevealed;

            currentIndex++;
            renderCard();

            // Not seen yet: show it for a moment above the next card (tap for the full answer).
            if (!wasRevealed) {
                showMissedStrip(item);
            }''','''            recordMissed(item);
            logAnswer(item, false);
            const gap = queueRepeat(item);
            const wasRevealed = answerRevealed;

            currentIndex++;
            renderCard();

            // Not seen yet: show it for a moment above the next card (tap for the full answer).
            if (!wasRevealed && !sessionFinished) {
                showMissedStrip(item, gap);
            }''')
rep('''        function showMissedStrip(item) {
            if (sessionFinished || cardArea.classList.contains("hidden")) return;
            missedStripItem = item;''','''        function showMissedStrip(item, gap = -1) {
            if (sessionFinished || cardArea.classList.contains("hidden")) return;
            missedStripItem = item;
            const again = document.getElementById("missed-strip-again");
            again.textContent = againText(gap);
            again.classList.toggle("hidden", gap < 0);''')

# ---- markRemembered ----
rep('''            if (typedResult === "wrong") {
                const item = currentDeck[currentIndex];
                missedThisRound = missedThisRound.filter(missed => missed.word !== item.word);''','''            if (typedResult === "wrong") {
                const item = currentDeck[currentIndex];
                if (window.TangoLog) TangoLog.amendLastAnswer(item.deck || activeDeckId, item.word, true);
                unqueueRepeat(item);
                missedThisRound = missedThisRound.filter(missed => missed.word !== item.word);''')
rep('''            const item = currentDeck[currentIndex];

            if (currentRound === 1) {
                firstRoundRemembered.add(item.word);
            } else {
                correctedWords.add(item.word);
            }

            // Correct answers also reveal the definition and example.''','''            const item = currentDeck[currentIndex];
            logAnswer(item, true);

            const missedEarlier = missedFirstRound.some(missed => missed.word === item.word);
            if (currentRound === 1 && !item.__repeat && !missedEarlier) {
                firstRoundRemembered.add(item.word);
            } else {
                correctedWords.add(item.word);
            }

            // Correct answers also reveal the definition and example.''')

# ---- typed wrong: log + queue ----
rep('''            typedResult = "wrong";
            renderKanaTiles("wrong");
            recordMissed(item);
            showAnswer(item, true);
            showReadingDiff(typed);
            kanaStatus.textContent = `おしい！ 正しくは「${kanaExpected[0]}」`;''','''            typedResult = "wrong";
            renderKanaTiles("wrong");
            recordMissed(item);
            logAnswer(item, false);
            const gap = queueRepeat(item);
            showAnswer(item, true);
            showReadingDiff(typed);
            kanaStatus.textContent = `おしい！ 正しくは「${kanaExpected[0]}」${gap >= 0 ? `　${againText(gap)}` : ""}`;''')

# ---- resetKanaAnswer: modes ----
rep('''        function resetKanaAnswer(item) {
            kanaExpected = readingAlternatives(item);''','''        function resetKanaAnswer(item) {
            const choosing = cardMode === "kanji";
            choiceArea.classList.toggle("hidden", !choosing);
            if (choosing) {
                renderChoices(item);
                if (document.activeElement === kanaInput) kanaInput.blur();
            }
            kanaLabel.textContent = cardMode === "meaning" ? "日本語の読みを入力" : "読みをひらがなで";
            kanaExpected = choosing ? [] : readingAlternatives(item);''')

# ---- startSession: mode + timer + random reveal ----
rep('''            currentIndex = 0;
            currentRound = 1;
            missedThisRound = [];
            missedFirstRound = [];
            firstRoundRemembered = new Set();
            correctedWords = new Set();
            completedRounds = 0;
            answerRevealed = false;
            answerShownAsFeedback = false;
            sessionFinished = false;
            sessionCounted = false;

            levelSection.classList.add("hidden");''','''            currentIndex = 0;
            currentRound = 1;
            missedThisRound = [];
            missedFirstRound = [];
            firstRoundRemembered = new Set();
            correctedWords = new Set();
            repeatCounts = new Map();
            completedRounds = 0;
            answerRevealed = false;
            answerShownAsFeedback = false;
            sessionFinished = false;
            sessionCounted = false;
            sessionStartedAt = Date.now();
            const keys = Object.keys(MODES);
            sessionMode = selectedMode === "random"
                ? keys[Math.floor(Math.random() * keys.length)]
                : selectedMode;

            levelSection.classList.add("hidden");''')
rep('''            cardArea.classList.remove("hidden");

            renderCard();
        }

        async function loadVocabulary(''','''            cardArea.classList.remove("hidden");

            renderCard();
            if (selectedMode === "random") {
                revealMode(sessionMode, () => {
                    sessionStartedAt = Date.now();
                    if (cardMode !== "kanji" && window.matchMedia("(pointer: fine)").matches) {
                        kanaInput.focus({ preventScroll: true });
                    }
                });
            }
        }

        async function fetchDeck(deckId) {
            if (deckId === "weak") {
                const seen = new Set();
                return (window.TangoLog ? TangoLog.strugglingItems() : []).filter(item => {
                    if (seen.has(item.word)) return false;
                    seen.add(item.word);
                    return true;
                });
            }
            const response = await fetch(`/api/vocabulary?deck=${encodeURIComponent(deckId)}`);

            if (!response.ok) {
                let detail = `HTTP ${response.status}`;
                try {
                    const body = await response.json();
                    if (body && body.error) detail = body.error;
                } catch (_) {
                    // Keep the HTTP status when the server does not return JSON.
                }
                throw new Error(`単語を読み込めませんでした（${detail}）。`);
            }
            return response.json();
        }

        async function loadVocabulary(''')
rep('''                const response = await fetch(`/api/vocabulary?deck=${encodeURIComponent(deckId)}`);

                if (!response.ok) {
                    let detail = `HTTP ${response.status}`;
                    try {
                        const body = await response.json();
                        if (body && body.error) detail = body.error;
                    } catch (_) {
                        // Keep the HTTP status when the server does not return JSON.
                    }
                    throw new Error(`単語を読み込めませんでした（${detail}）。`);
                }

                const vocabulary = await response.json();''','''                const vocabulary = await fetchDeck(deckId);''')

# review again resets repeats
rep('''            currentRound++;
            currentDeck = shuffle(missedFirstRound);
            missedThisRound = [];
            currentIndex = 0;
            sessionFinished = false;''','''            currentRound++;
            currentDeck = shuffle(missedFirstRound);
            missedThisRound = [];
            repeatCounts = new Map();
            currentIndex = 0;
            sessionFinished = false;''')
rep('''        function beginReviewRound() {
            currentRound++;''','''        function beginReviewRound() {
            currentRound++;
            repeatCounts = new Map();''')

# ---- finishSession summary ----
start=s.index('''            const total = sessionDeck.length;
            const remembered = firstRoundRemembered.size;''')
end=s.index('''            // Count this completed session once.''')
s=s[:start]+'''            const total = sessionDeck.length;
            const remembered = firstRoundRemembered.size;
            const accuracy = total === 0
                ? 0
                : Math.round((remembered / total) * 100);
            const seconds = Math.max(0, (Date.now() - sessionStartedAt) / 1000);

            document.getElementById("stat-accuracy").textContent = `${accuracy}%`;
            document.getElementById("stat-words").textContent = total;
            document.getElementById("stat-time").textContent =
                `${Math.floor(seconds / 60)}:${String(Math.floor(seconds % 60)).padStart(2, "0")}`;
            document.getElementById("stat-missed").textContent = missedFirstRound.length;

            const ring = document.getElementById("summary-ring-bar");
            const circumference = 2 * Math.PI * 56;
            ring.style.strokeDasharray = `${circumference}`;
            ring.style.strokeDashoffset = `${circumference}`;
            requestAnimationFrame(() => requestAnimationFrame(() => {
                ring.style.strokeDashoffset = `${circumference * (1 - accuracy / 100)}`;
            }));

            document.getElementById("summary-title").textContent = "おつかれさま！";
            document.getElementById("summary-message").textContent =
                missedFirstRound.length === 0
                    ? "すばらしい！1回目で全部正解でした。"
                    : `${total}語中${remembered}語を1回目で正解。間違えた単語も最後には覚えました。`;

            reviewButton.textContent = `まちがえた${missedFirstRound.length}語を復習`;
            reviewButton.classList.toggle("hidden", missedFirstRound.length === 0);

            if (!sessionCounted && window.TangoLog) {
                TangoLog.recordSession(activeDeckId, total, remembered, seconds, sessionMode);
            }
            renderSummaryMissed();
            updateHomeStats();

'''+s[end:]

# summary helpers + home helpers before finishSession
rep('''        function finishSession() {''','''        function renderSummaryMissed() {
            const wrap = document.getElementById("summary-missed-wrap");
            const list = document.getElementById("summary-missed");
            list.textContent = "";
            wrap.classList.toggle("hidden", missedFirstRound.length === 0);
            const weak = window.TangoLog ? TangoLog.strugglingWordSet() : new Set();
            missedFirstRound.forEach(item => {
                const row = document.createElement("button");
                row.type = "button";
                row.className = "summary-missed-row";
                const word = document.createElement("span");
                word.className = "summary-missed-word";
                word.lang = "ja";
                word.textContent = item.word;
                const reading = document.createElement("span");
                reading.className = "summary-missed-reading";
                reading.lang = "ja";
                reading.textContent = item.reading || "";
                const meaning = document.createElement("span");
                meaning.className = "summary-missed-meaning";
                meaning.textContent = item.meaning || "";
                row.append(word, reading, meaning);
                if (weak.has(item.word)) {
                    const tag = document.createElement("span");
                    tag.className = "weak-tag";
                    tag.textContent = "苦手";
                    row.appendChild(tag);
                }
                row.setAttribute("aria-label", `${item.word}の答えを見る`);
                row.addEventListener("click", () => {
                    missedStripItem = item;
                    openMissedDialog();
                });
                list.appendChild(row);
            });
        }

        const weakDeckButton = document.getElementById("weak-deck");

        function updateHomeStats() {
            if (!window.TangoLog) return;
            const streak = TangoLog.streak();
            document.getElementById("streak-line").classList.toggle("hidden", streak.current === 0);
            document.getElementById("streak-count").textContent = streak.current;
            document.getElementById("summary-streak").classList.toggle("hidden", streak.current === 0);
            document.getElementById("summary-streak-count").textContent = streak.current;

            const weakCount = new Set(TangoLog.strugglingItems().map(item => item.word)).size;
            weakDeckButton.classList.toggle("hidden", weakCount === 0);
            document.getElementById("weak-deck-count").textContent = `よく間違える${weakCount}語`;
        }

        function finishSession() {''')
# old stat ids gone: make sure no references
for old in ['stat-corrected','stat-rounds']:
    assert old not in s, old

# showHome refresh
rep('''        function showHome() {
            setSessionChrome(false);''','''        function showHome() {
            setSessionChrome(false);
            updateHomeStats();''')

# global keydown: 1-4 for choices
rep('''            if (event.key === "ArrowLeft") {
                event.preventDefault();
                markMissed();
            } else if (event.key === "ArrowRight") {''','''            if (cardMode === "kanji" && /^[1-4]$/.test(event.key)) {
                const button = choiceGrid.querySelectorAll(".choice-button")[Number(event.key) - 1];
                if (button) {
                    event.preventDefault();
                    button.click();
                }
                return;
            }

            if (event.key === "ArrowLeft") {
                event.preventDefault();
                markMissed();
            } else if (event.key === "ArrowRight") {''')

# init: weak deck, offline, sw, url param
rep('''        renderDeckCards();
        loadVocabulary();''','''        weakDeckButton.addEventListener("click", () => switchVocabularyDeck("weak"));

        function syncOnline() {
            document.body.classList.toggle("is-offline", !navigator.onLine);
        }
        window.addEventListener("online", syncOnline);
        window.addEventListener("offline", syncOnline);
        syncOnline();

        // Offline mode: the service worker keeps the app and the decks on this device.
        if ("serviceWorker" in navigator) {
            navigator.serviceWorker.register("/sw.js").catch(error => {
                console.warn("Service worker registration failed", error);
            });
        }

        renderDeckCards();
        updateHomeStats();
        const startDeck = new URLSearchParams(window.location.search).get("deck");
        if (startDeck && Object.prototype.hasOwnProperty.call(deckNames, startDeck)) {
            history.replaceState(null, "", window.location.pathname);
            switchVocabularyDeck(startDeck);
        } else {
            loadVocabulary();
        }''')
open(p,'w').write(s)
print("js ok")
