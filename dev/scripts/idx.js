
        const pageHeader = document.getElementById("page-header");
        const visitCounter = document.getElementById("visit-counter");
        const sessionHeader = document.getElementById("session-header");
        const exitSessionButton = document.getElementById("exit-session-button");
        const studySection = document.getElementById("study-section");
        const summarySection = document.getElementById("summary-section");
        const levelSection = document.getElementById("level-section");
        const deckSection = document.getElementById("deck-section");

        function setSessionChrome(sessionActive) {
            pageHeader.classList.toggle("hidden", sessionActive);
            visitCounter.classList.toggle("hidden", sessionActive);
            sessionHeader.classList.toggle("hidden", !sessionActive);
            deckSection.classList.toggle("hidden", sessionActive);
            document.body.classList.toggle("in-session", sessionActive);
        }

        const loading = document.getElementById("loading");
        const errorMessage = document.getElementById("error-message");
        const cardArea = document.getElementById("card-area");
        const flashcard = document.getElementById("flashcard");

        const wordElement = document.getElementById("word");
        const readingElement = document.getElementById("reading");
        const meaningElement = document.getElementById("meaning");
        const exampleElement = document.getElementById("example");
        const exampleJapaneseElement =
            document.getElementById("example-japanese");
        const exampleEnglishElement =
            document.getElementById("example-english");

        // Tutor requests are temporary and are not saved to db.json.
        const tutorControls = document.getElementById("tutor-controls");
        const tutorHelpButton = document.getElementById("tutor-help-button");
        const tutorExplanation = document.getElementById("tutor-explanation");
        const tutorProgress = document.getElementById("tutor-progress");
        const tutorStatus = document.getElementById("tutor-status");
        const tutorExplanationContent = document.getElementById("tutor-explanation-content");
        const tutorRetryButton = document.getElementById("tutor-retry-button");

        // AI example hints are generated on demand and only after the learner clicks.
        const exampleHintButton = document.getElementById("example-hint-button");
        const exampleHintPanel = document.getElementById("example-hint-panel");
        const exampleHintProgress = document.getElementById("example-hint-progress");
        const exampleHintStatus = document.getElementById("example-hint-status");
        const exampleHintSentence = document.getElementById("example-hint-sentence");
        const exampleHintTranslation = document.getElementById("example-hint-translation");
        const exampleHintTranslationButton = document.getElementById("example-hint-translation-button");
        let exampleHintRequestId = 0;
        let lastObservedExampleHintStage = "sending";

        const exampleHintStages = [
            ["sending", "ヒントのリクエストを送信"],
            ["accepted", "サーバーでリクエストを受付"],
            ["inference", "AIが例文を生成中"],
            ["response_received", "AI応答を受信"],
            ["completed", "例文ヒントを表示"]
        ];

        let currentTutorItem = null;
        let tutorRequestId = 0;
        let lastObservedTutorStage = "sending";

        const tutorStages = [
            ["sending", "解説リクエストを送信"],
            ["accepted", "サーバーでリクエストを受付"],
            ["inference", "AI推論を実行中"],
            ["response_received", "AI応答を受信"],
            ["completed", "解説を画面に表示"]
        ];

        // Render common Markdown without relying on external CDN scripts.
        // All model-provided text is HTML-escaped before safe formatting tags are added.
        function escapeTutorHtml(value) {
            return String(value)
                .replace(/&/g, "&amp;")
                .replace(/</g, "&lt;")
                .replace(/>/g, "&gt;")
                .replace(/\"/g, "&quot;")
                .replace(/'/g, "&#39;");
        }

        function renderTutorInline(text) {
            const codeParts = [];
            const codeToken = index => `\uE000${index}\uE001`;
            let safeText = String(text).replace(/`([^`\n]+)`/g, (_match, code) => {
                const index = codeParts.length;
                codeParts.push(`<code>${escapeTutorHtml(code)}</code>`);
                return codeToken(index);
            });

            safeText = escapeTutorHtml(safeText);
            safeText = safeText
                .replace(/\*\*(.+?)\*\*/g, "<strong>$1</strong>")
                .replace(/__(.+?)__/g, "<strong>$1</strong>")
                .replace(/~~(.+?)~~/g, "<del>$1</del>")
                .replace(/(^|[^*])\*([^*\n]+)\*(?!\*)/g, "$1<em>$2</em>");

            // Restore code spans after all other inline formatting so their contents remain literal.
            safeText = safeText.replace(/\uE000(\d+)\uE001/g, (_match, index) => codeParts[Number(index)] || "");
            return safeText;
        }

        function isTutorUnorderedList(line) {
            return /^\s*[-*+]\s+/.test(line);
        }

        function isTutorOrderedList(line) {
            return /^\s*\d+[.)]\s+/.test(line);
        }

        function isTutorRule(line) {
            return /^\s{0,3}(?:(?:\*\s*){3,}|(?:-\s*){3,}|(?:_\s*){3,})$/.test(line);
        }

        function splitTutorTableRow(line) {
            let row = line.trim();
            if (row.startsWith("|")) row = row.slice(1);
            if (row.endsWith("|")) row = row.slice(0, -1);
            return row.split("|").map(cell => cell.trim());
        }

        function renderTutorMarkdownFallback(markdown) {
            let source = String(markdown ?? "").replace(/\r\n?/g, "\n");

            // Some model responses may encode line breaks as literal backslash+n.
            // Convert them only when the response contains no actual line breaks.
            if (!source.includes("\n") && /\\n/.test(source)) {
                source = source.replace(/(?:\\r)?\\n/g, "\n");
            }

            const lines = source.split("\n");
            const blocks = [];
            let paragraph = [];

            const flushParagraph = () => {
                if (paragraph.length) {
                    // Keep single newlines visible instead of collapsing them into one long line.
                    blocks.push(`<p>${paragraph.map(renderTutorInline).join("<br>\n")}</p>`);
                    paragraph = [];
                }
            };

            let i = 0;
            while (i < lines.length) {
                const line = lines[i];
                const trimmed = line.trim();

                if (!trimmed) {
                    flushParagraph();
                    i++;
                    continue;
                }

                // Fenced code block.
                const fence = trimmed.match(/^(```+|~~~+)(.*)$/);
                if (fence) {
                    flushParagraph();
                    const fenceMarker = fence[1].charAt(0);
                    i++;
                    const codeLines = [];
                    while (i < lines.length && !new RegExp(`^\\s*${fenceMarker}{3,}\\s*$`).test(lines[i])) {
                        codeLines.push(lines[i]);
                        i++;
                    }
                    if (i < lines.length) i++;
                    blocks.push(`<pre><code>${escapeTutorHtml(codeLines.join("\n"))}</code></pre>`);
                    continue;
                }

                // ATX headings.
                const heading = trimmed.match(/^(#{1,6})\s+(.+?)\s*#*$/);
                if (heading) {
                    flushParagraph();
                    const level = heading[1].length;
                    blocks.push(`<h${level}>${renderTutorInline(heading[2])}</h${level}>`);
                    i++;
                    continue;
                }

                if (isTutorRule(trimmed)) {
                    flushParagraph();
                    blocks.push("<hr>");
                    i++;
                    continue;
                }

                // GFM-style simple table: a header row followed by a separator row.
                if (trimmed.includes("|") && i + 1 < lines.length && /^\s*\|?\s*:?-{3,}/.test(lines[i + 1].trim())) {
                    flushParagraph();
                    const headers = splitTutorTableRow(line);
                    i += 2; // Skip header and separator.
                    const rows = [];
                    while (i < lines.length && lines[i].trim().includes("|") && lines[i].trim()) {
                        rows.push(splitTutorTableRow(lines[i]));
                        i++;
                    }
                    const headHtml = headers.map(cell => `<th>${renderTutorInline(cell)}</th>`).join("");
                    const bodyHtml = rows.map(row => `<tr>${headers.map((_h, index) => `<td>${renderTutorInline(row[index] || "")}</td>`).join("")}</tr>`).join("");
                    blocks.push(`<table><thead><tr>${headHtml}</tr></thead><tbody>${bodyHtml}</tbody></table>`);
                    continue;
                }

                // Consecutive unordered or ordered list items.
                if (isTutorUnorderedList(line) || isTutorOrderedList(line)) {
                    flushParagraph();
                    const ordered = isTutorOrderedList(line);
                    const items = [];
                    while (i < lines.length && (ordered ? isTutorOrderedList(lines[i]) : isTutorUnorderedList(lines[i]))) {
                        const itemText = lines[i].replace(ordered ? /^\s*\d+[.)]\s+/ : /^\s*[-*+]\s+/, "");
                        items.push(`<li>${renderTutorInline(itemText)}</li>`);
                        i++;
                    }
                    blocks.push(`<${ordered ? "ol" : "ul"}>${items.join("")}</${ordered ? "ol" : "ul"}>`);
                    continue;
                }

                // Blockquotes.
                if (/^\s*>/.test(line)) {
                    flushParagraph();
                    const quoteLines = [];
                    while (i < lines.length && /^\s*>/.test(lines[i])) {
                        quoteLines.push(lines[i].replace(/^\s*>\s?/, ""));
                        i++;
                    }
                    blocks.push(`<blockquote><p>${quoteLines.map(renderTutorInline).join("<br>\n")}</p></blockquote>`);
                    continue;
                }

                // Plain text lines remain separated by visible line breaks.
                paragraph.push(line.trim());
                i++;
            }

            flushParagraph();
            tutorExplanationContent.innerHTML = blocks.join("\n") || "<p>解説が空でした。</p>";
        }

        // Prefer the pinned CDN libraries. The built-in fallback keeps headings,
        // lists, and line breaks readable if either CDN request is blocked.
        function renderTutorMarkdown(markdown) {
            const source = String(markdown ?? "").replace(/\r\n?/g, "\n");

            try {
                if (
                    window.marked && typeof window.marked.parse === "function" &&
                    window.DOMPurify && typeof window.DOMPurify.sanitize === "function"
                ) {
                    const renderedHtml = window.marked.parse(source, {
                        gfm: true,
                        breaks: true
                    });
                    const safeHtml = window.DOMPurify.sanitize(renderedHtml, {
                        USE_PROFILES: { html: true }
                    });
                    tutorExplanationContent.innerHTML = safeHtml || "<p>解説が空でした。</p>";
                    tutorExplanationContent.classList.remove("tutor-content-plain");
                    return;
                }
            } catch (error) {
                console.error("Markdown rendering failed; using the built-in fallback.", error);
            }

            renderTutorMarkdownFallback(source);
        }

        function renderTutorProgress(stage, elapsedSeconds) {
            const isFailed = stage === "failed";
            const shownStage = isFailed ? lastObservedTutorStage : stage;
            const activeIndex = tutorStages.findIndex(([key]) => key === shownStage);
            tutorProgress.replaceChildren();

            tutorStages.forEach(([key, label], index) => {
                const item = document.createElement("li");
                const done = stage === "completed" || (!isFailed && index < activeIndex);
                const active = !isFailed && stage !== "completed" && index === activeIndex;
                item.textContent = `${done ? "✓" : active ? "●" : "○"} ${label}`;
                if (done) item.classList.add("done");
                if (active) item.classList.add("active");
                tutorProgress.appendChild(item);
            });

            if (isFailed) {
                const failure = document.createElement("li");
                failure.className = "failed";
                failure.textContent = "! エラーが発生しました";
                tutorProgress.appendChild(failure);
            }

            tutorStatus.textContent = Number.isFinite(elapsedSeconds)
                ? `サーバーでの経過時間：${elapsedSeconds} 秒`
                : "";
        }

        function renderExampleHintProgress(stage, elapsedSeconds) {
            const failed = stage === "failed";
            const visibleStage = failed ? lastObservedExampleHintStage : stage;
            const activeIndex = exampleHintStages.findIndex(([key]) => key === visibleStage);
            exampleHintProgress.replaceChildren();

            exampleHintStages.forEach(([key, label], index) => {
                const item = document.createElement("li");
                const done = stage === "completed" || (!failed && index < activeIndex);
                const active = !failed && stage !== "completed" && index === activeIndex;
                item.textContent = `${done ? "✓" : active ? "●" : "○"} ${label}`;
                if (done) item.classList.add("done");
                if (active) item.classList.add("active");
                exampleHintProgress.appendChild(item);
            });

            if (failed) {
                const failure = document.createElement("li");
                failure.className = "failed";
                failure.textContent = "! 例文ヒントの生成に失敗しました";
                exampleHintProgress.appendChild(failure);
            }
            exampleHintStatus.textContent = Number.isFinite(elapsedSeconds)
                ? `AI処理の経過時間：${elapsedSeconds} 秒`
                : "";
        }

        function resetExampleHintForNewCard() {
            exampleHintRequestId++;
            exampleHintPanel.classList.add("hidden");
            exampleHintProgress.replaceChildren();
            exampleHintStatus.textContent = "";
            exampleHintSentence.textContent = "";
            exampleHintTranslation.textContent = "";
            exampleHintTranslation.classList.add("hidden");
            exampleHintTranslationButton.classList.add("hidden");
            exampleHintTranslationButton.textContent = "英訳を見る";
            exampleHintButton.disabled = false;
            exampleHintButton.textContent = "AIで例文ヒントを生成";
            lastObservedExampleHintStage = "sending";
        }

        async function loadExampleHint(item) {
            if (!item || sessionFinished) return;

            const requestId = ++exampleHintRequestId;
            lastObservedExampleHintStage = "sending";
            exampleHintPanel.classList.remove("hidden");
            exampleHintProgress.replaceChildren();
            exampleHintSentence.textContent = "";
            exampleHintTranslation.textContent = "";
            exampleHintTranslation.classList.add("hidden");
            exampleHintTranslationButton.classList.add("hidden");
            exampleHintStatus.textContent = "";
            renderExampleHintProgress("sending", 0);
            exampleHintButton.disabled = true;
            exampleHintButton.textContent = "例文ヒントを生成中…";

            try {
                const response = await fetch("/api/vocabulary/hint/start", {
                    method: "POST",
                    headers: { "Content-Type": "application/json" },
                    body: JSON.stringify({
                        word: item.word,
                        reading: item.reading || "",
                        meaning: item.meaning || ""
                    })
                });
                const started = await response.json();
                if (!response.ok) {
                    throw new Error(started.error || `リクエストに失敗しました（HTTP ${response.status}）。`);
                }
                if (requestId !== exampleHintRequestId) return;
                if (!started.job_id || !started.status_url) {
                    throw new Error("進捗確認用の情報がサーバーから返されませんでした。");
                }

                lastObservedExampleHintStage = "accepted";
                renderExampleHintProgress("accepted", 0);

                while (requestId === exampleHintRequestId) {
                    const statusResponse = await fetch(started.status_url, { cache: "no-store" });
                    const status = await statusResponse.json();
                    if (!statusResponse.ok) {
                        throw new Error(status.error || `進捗を取得できませんでした（HTTP ${statusResponse.status}）。`);
                    }
                    if (requestId !== exampleHintRequestId) return;

                    if (status.stage && status.stage !== "failed") {
                        lastObservedExampleHintStage = status.stage;
                    }
                    renderExampleHintProgress(status.stage || lastObservedExampleHintStage, status.elapsed_seconds);

                    if (status.status === "completed") {
                        const result = status.result || {};
                        if (!result.example) {
                            throw new Error("AI応答に例文が含まれていませんでした。");
                        }
                        exampleHintSentence.textContent = result.example;
                        if (result.translation) {
                            exampleHintTranslation.textContent = result.translation;
                            exampleHintTranslationButton.classList.remove("hidden");
                        }
                        renderExampleHintProgress("completed", status.elapsed_seconds);
                        exampleHintButton.textContent = "別の例文を生成";
                        break;
                    }
                    if (status.status === "failed" || status.stage === "failed") {
                        throw new Error(status.error || "AI推論に失敗しました。");
                    }
                    await new Promise(resolve => setTimeout(resolve, 700));
                }
            } catch (error) {
                if (requestId === exampleHintRequestId) {
                    renderExampleHintProgress("failed");
                    exampleHintStatus.textContent = `失敗：${error && error.message ? error.message : "不明なエラー"}`;
                    exampleHintButton.textContent = "再試行";
                }
            } finally {
                if (requestId === exampleHintRequestId) {
                    exampleHintButton.disabled = false;
                }
            }
        }

        exampleHintButton.addEventListener("click", event => {
            event.preventDefault();
            event.stopPropagation();
            if (currentIndex >= 0 && currentIndex < currentDeck.length) {
                loadExampleHint(currentDeck[currentIndex]);
            }
        });

        exampleHintTranslationButton.addEventListener("click", event => {
            event.preventDefault();
            event.stopPropagation();
            const willShow = exampleHintTranslation.classList.contains("hidden");
            exampleHintTranslation.classList.toggle("hidden", !willShow);
            exampleHintTranslationButton.textContent = willShow ? "英訳を隠す" : "英訳を見る";
        });

        function resetTutorForNewCard() {
            tutorRequestId++;
            currentTutorItem = null;
            tutorControls.classList.add("hidden");
            tutorExplanation.classList.add("hidden");
            tutorExplanationContent.textContent = "";
            tutorProgress.replaceChildren();
            tutorStatus.textContent = "";
            tutorRetryButton.classList.add("hidden");
            tutorHelpButton.disabled = false;
            tutorHelpButton.textContent = "AIに解説してもらう";
            lastObservedTutorStage = "sending";
        }

        async function loadTutorExplanation(item) {
            if (!item) return;

            const requestId = ++tutorRequestId;
            currentTutorItem = item;
            lastObservedTutorStage = "sending";
            tutorExplanation.classList.remove("hidden");
            tutorExplanationContent.textContent = "";
            tutorRetryButton.classList.add("hidden");
            renderTutorProgress("sending");
            tutorHelpButton.disabled = true;
            tutorHelpButton.textContent = "解説をリクエスト中…";

            try {
                const response = await fetch("/api/vocabulary/explain", {
                    method: "POST",
                    headers: { "Content-Type": "application/json" },
                    body: JSON.stringify({
                        word: item.word,
                        reading: item.reading || "",
                        meaning: item.meaning || "",
                        example: getExampleJapanese(item),
                        translation: getExampleEnglish(item)
                    })
                });
                const started = await response.json();
                if (!response.ok) {
                    throw new Error(started.error || `リクエストに失敗しました（HTTP ${response.status}）。`);
                }
                if (requestId !== tutorRequestId) return;

                lastObservedTutorStage = "accepted";
                renderTutorProgress("accepted");
                const statusUrl = started.status_url || `/api/vocabulary/explain/${encodeURIComponent(started.job_id)}`;
                if (!started.job_id || !statusUrl) {
                    throw new Error("サーバーから進捗確認用の情報が返されませんでした。");
                }

                while (requestId === tutorRequestId) {
                    const statusResponse = await fetch(statusUrl, { cache: "no-store" });
                    const status = await statusResponse.json();
                    if (!statusResponse.ok) {
                        throw new Error(status.error || `進捗を取得できませんでした（HTTP ${statusResponse.status}）。`);
                    }
                    if (requestId !== tutorRequestId) return;

                    if (status.stage && status.stage !== "failed") {
                        lastObservedTutorStage = status.stage;
                    }
                    renderTutorProgress(status.stage || lastObservedTutorStage, status.elapsed_seconds);

                    if (status.status === "completed") {
                        renderTutorMarkdown(status.explanation || "解説が空でした。もう一度お試しください。");
                        renderTutorProgress("completed", status.elapsed_seconds);
                        tutorHelpButton.textContent = "もう一度解説してもらう";
                        break;
                    }
                    if (status.status === "failed" || status.stage === "failed") {
                        throw new Error(status.error || "AI推論に失敗しました。");
                    }
                    await new Promise(resolve => setTimeout(resolve, 700));
                }
            } catch (error) {
                if (requestId === tutorRequestId) {
                    renderTutorProgress("failed");
                    const detail = error && error.message ? error.message : "不明なエラー";
                    tutorStatus.textContent = `失敗：${detail}`;
                    tutorExplanationContent.textContent = "解説を取得できませんでした。接続状態とサーバーログを確認して再試行してください。";
                    tutorRetryButton.classList.remove("hidden");
                }
            } finally {
                if (requestId === tutorRequestId) {
                    tutorHelpButton.disabled = false;
                    if (tutorHelpButton.textContent === "解説をリクエスト中…") {
                        tutorHelpButton.textContent = "AIに解説してもらう";
                    }
                }
            }
        }

        tutorHelpButton.addEventListener("click", event => {
            event.stopPropagation();
            loadTutorExplanation(currentTutorItem);
        });
        tutorRetryButton.addEventListener("click", event => {
            event.stopPropagation();
            loadTutorExplanation(currentTutorItem);
        });

        const cardLabel = document.getElementById("card-label");
        const roundLabel = document.getElementById("round-label");
        const progressLabel = document.getElementById("progress-label");
        const progressBar = document.getElementById("progress-bar");
        const progressTrack = document.getElementById("progress-track");

        const missedButton = document.getElementById("missed-button");
        const rememberedButton = document.getElementById("remembered-button");
        const reviewButton = document.getElementById("review-button");
        const restartButton = document.getElementById("restart-button");
        const repeatLevelButton = document.getElementById("repeat-level-button");
        const deckStack = document.getElementById("deck-stack");
        const activeDeckLabel = document.getElementById("active-deck-label");

        let originalDeck = [];
        let currentDeck = [];
        let sessionDeck = [];
        let currentIndex = 0;
        let currentRound = 1;

        let shuffleBag = [];
        let nextBagIndex = 0;
        let sessionStartIndex = 0;
        let selectedSessionSize = 20;
        let selectedLevelSize = 20;
        let shuffleCycle = 1;
        let activeDeckId = "main";
        const SHUFFLE_BAG_KEY_PREFIX = "tango-study-shuffle-bag-v1";
        let vocabularyLoadRequestId = 0;
        const deckNames = {
            main: "My vocabulary",
            common: "Common",
            school: "School",
            stations: "駅名"
        };

        function getShuffleBagKey() {
            // Preserve the existing main-deck storage key so its rotation state survives this update.
            return activeDeckId === "main"
                ? SHUFFLE_BAG_KEY_PREFIX
                : `${SHUFFLE_BAG_KEY_PREFIX}:${activeDeckId}`;
        }

        // Deck cards on the home screen show each deck's word count and how far the
        // current rotation has got. Both come from the progress this browser already saves.
        function readSavedDeckProgress(deckId) {
            const key = deckId === "main"
                ? SHUFFLE_BAG_KEY_PREFIX
                : `${SHUFFLE_BAG_KEY_PREFIX}:${deckId}`;
            try {
                const saved = JSON.parse(localStorage.getItem(key) || "null");
                if (saved && Array.isArray(saved.shuffledWords) && saved.shuffledWords.length > 0 &&
                    Number.isInteger(saved.nextIndex)) {
                    return { total: saved.shuffledWords.length, done: saved.nextIndex };
                }
            } catch (_) {
                // Ignore unreadable saved progress; the card just shows no numbers.
            }
            return null;
        }

        function renderDeckCards() {
            deckStack.querySelectorAll("[data-deck]").forEach(card => {
                const deckId = card.dataset.deck;
                const isActive = deckId === activeDeckId;
                const saved = readSavedDeckProgress(deckId);
                const total = isActive && originalDeck.length ? originalDeck.length : saved && saved.total;
                const percentElement = card.querySelector('[data-role="percent"]');
                const countElement = card.querySelector('[data-role="count"]');

                countElement.textContent = total ? `${total}語` : "未学習";

                if (saved && saved.total) {
                    const percent = Math.min(100, Math.round((saved.done / saved.total) * 100));
                    percentElement.textContent = `${percent}%`;
                    percentElement.title = "今の周回で学習済みの割合";
                } else {
                    percentElement.textContent = "";
                }
                card.setAttribute("aria-label", `${deckNames[deckId] || deckId}を開く${total ? `（${total}語）` : ""}`);
            });
        }

        let missedThisRound = [];
        let missedFirstRound = [];
        let firstRoundRemembered = new Set();
        let correctedWords = new Set();
        let completedRounds = 0;
        let answerRevealed = false;
        let answerShownAsFeedback = false;
        let suppressNextCardClick = false;
        let sessionFinished = false;
        let sessionCounted = false;

        function shuffle(array) {
            const result = [...array];

            for (let i = result.length - 1; i > 0; i--) {
                const j = Math.floor(Math.random() * (i + 1));
                [result[i], result[j]] = [result[j], result[i]];
            }

            return result;
        }

        function getVocabularyWords() {
            return originalDeck.map(item => item.word);
        }

        function saveShuffleProgress() {
            try {
                localStorage.setItem(
                    getShuffleBagKey(),
                    JSON.stringify({
                        version: 1,
                        vocabularyWords: getVocabularyWords(),
                        shuffledWords: shuffleBag,
                        nextIndex: nextBagIndex,
                        cycle: shuffleCycle
                    })
                );
            } catch (error) {
                console.warn("学習順序を保存できませんでした：", error);
            }
            renderDeckCards();
        }

        function loadShuffleProgress() {
            const vocabularyWords = getVocabularyWords();
            const vocabularyWordSet = new Set(vocabularyWords);

            try {
                const saved = JSON.parse(
                    localStorage.getItem(getShuffleBagKey()) || "null"
                );

                const validSavedState =
                    saved &&
                    saved.version === 1 &&
                    Array.isArray(saved.vocabularyWords) &&
                    Array.isArray(saved.shuffledWords) &&
                    saved.vocabularyWords.length === vocabularyWords.length &&
                    new Set(saved.vocabularyWords).size === vocabularyWords.length &&
                    saved.vocabularyWords.every(word => vocabularyWordSet.has(word)) &&
                    saved.shuffledWords.length === vocabularyWords.length &&
                    new Set(saved.shuffledWords).size === vocabularyWords.length &&
                    saved.shuffledWords.every(word => vocabularyWordSet.has(word)) &&
                    Number.isInteger(saved.nextIndex) &&
                    saved.nextIndex >= 0 &&
                    saved.nextIndex <= saved.shuffledWords.length &&
                    Number.isInteger(saved.cycle) &&
                    saved.cycle >= 1;

                if (validSavedState) {
                    shuffleBag = saved.shuffledWords;
                    nextBagIndex = saved.nextIndex;
                    shuffleCycle = saved.cycle;
                    return;
                }
            } catch (error) {
                console.warn("保存済み学習順序を読み込めませんでした：", error);
            }

            shuffleBag = shuffle(vocabularyWords);
            nextBagIndex = 0;
            shuffleCycle = 1;
            saveShuffleProgress();
        }

        function getNextSessionWords(size) {
            if (nextBagIndex >= shuffleBag.length) {
                shuffleBag = shuffle(getVocabularyWords());
                nextBagIndex = 0;
                shuffleCycle++;
                saveShuffleProgress();
            }

            sessionStartIndex = nextBagIndex;
            const endIndex = Math.min(sessionStartIndex + size, shuffleBag.length);
            return shuffleBag
                .slice(sessionStartIndex, endIndex)
                .map(word => originalDeck.find(item => item.word === word));
        }

        function getExampleJapanese(item) {
            return item.example || item.example_japanese || "";
        }

        function getExampleEnglish(item) {
            return item.translation || item.example_english || "";
        }

        function hideAnswer() {
            readingElement.classList.add("hidden");
            meaningElement.classList.add("hidden");
            exampleElement.classList.add("hidden");
            resetTutorForNewCard();
        }

        function showAnswer(item, asMissedFeedback = false) {
            readingElement.textContent = item.reading || "";
            meaningElement.textContent = item.meaning || "";

            const exampleJapanese = getExampleJapanese(item);
            const exampleEnglish = getExampleEnglish(item);

            exampleJapaneseElement.textContent = exampleJapanese;
            exampleEnglishElement.textContent = exampleEnglish;

            readingElement.classList.toggle("hidden", !item.reading);
            meaningElement.classList.toggle("hidden", !item.meaning);

            exampleElement.classList.toggle(
                "hidden",
                !exampleJapanese && !exampleEnglish
            );

            answerRevealed = true;
            answerShownAsFeedback = asMissedFeedback;
            currentTutorItem = item;
            tutorControls.classList.remove("hidden");
            cardLabel.textContent = asMissedFeedback
                ? "答え"
                : "読み方と意味を確認して、覚えていたか回答してください";

            if (asMissedFeedback) {
                missedButton.textContent = "← 次へ";
                rememberedButton.textContent = "次へ →";
            } else {
                missedButton.textContent = "← 思い出せなかった";
                rememberedButton.textContent = "覚えていた →";
            }
        }

        function updateProgress() {
            const total = currentDeck.length;
            const completed = Math.min(currentIndex, total);
            const percentage = total === 0
                ? 0
                : (completed / total) * 100;

            roundLabel.textContent = `ラウンド ${currentRound}`;
            progressLabel.textContent = `${completed} / ${total}`;
            progressBar.style.width = `${percentage}%`;

            progressTrack.setAttribute(
                "aria-valuenow",
                String(Math.round(percentage))
            );
        }

        function renderCard() {
            if (currentIndex >= currentDeck.length) {
                finishRound();
                return;
            }

            const item = currentDeck[currentIndex];

            wordElement.textContent = item.word;
            hideAnswer();
            resetExampleHintForNewCard();

            answerRevealed = false;
            answerShownAsFeedback = false;
            cardLabel.textContent = "この単語の意味は？";
            missedButton.textContent = "← 思い出せなかった";
            rememberedButton.textContent = "覚えていた →";

            updateProgress();
        }

        function revealCurrentAnswer() {
            if (sessionFinished || currentIndex >= currentDeck.length) {
                return;
            }

            if (!answerRevealed) {
                showAnswer(currentDeck[currentIndex]);
                return;
            }

            if (!answerShownAsFeedback) {
                hideAnswer();
                answerRevealed = false;
                cardLabel.textContent = "この単語の意味は？";
                missedButton.textContent = "← 思い出せなかった";
                rememberedButton.textContent = "覚えていた →";
            }
        }

        function recordMissed(item) {
            if (currentRound === 1) {
                if (!missedThisRound.some(missed => missed.word === item.word)) {
                    missedThisRound.push(item);
                }
                if (!missedFirstRound.some(missed => missed.word === item.word)) {
                    missedFirstRound.push(item);
                }
            } else if (!missedThisRound.some(missed => missed.word === item.word)) {
                missedThisRound.push(item);
            }
        }

        function markMissed() {
            if (sessionFinished || currentIndex >= currentDeck.length) {
                return;
            }

            const item = currentDeck[currentIndex];

            if (answerShownAsFeedback) {
                currentIndex++;
                renderCard();
                return;
            }

            recordMissed(item);

            if (!answerRevealed) {
                showAnswer(item, true);
                return;
            }

            currentIndex++;
            renderCard();
        }

        function markRemembered() {
            if (sessionFinished || currentIndex >= currentDeck.length) {
                return;
            }

            if (answerShownAsFeedback) {
                currentIndex++;
                renderCard();
                return;
            }

            const item = currentDeck[currentIndex];

            if (currentRound === 1) {
                firstRoundRemembered.add(item.word);
            } else {
                correctedWords.add(item.word);
            }

            // Correct answers also reveal the definition and example.
            // The next click on either action button advances to the next card.
            showAnswer(item, true);
        }

        function finishRound() {
            completedRounds++;

            if (currentRound === 1) {
                if (missedThisRound.length > 0) {
                    beginReviewRound();
                } else {
                    finishSession();
                }

                return;
            }

            if (missedThisRound.length > 0) {
                beginReviewRound();
            } else {
                finishSession();
            }
        }

        function beginReviewRound() {
            currentRound++;
            currentDeck = shuffle(missedThisRound);
            missedThisRound = [];
            currentIndex = 0;

            renderCard();
        }

        function finishSession() {
            if (sessionFinished) {
                return;
            }

            sessionFinished = true;
            setSessionChrome(false);
            // Keep the results in view: the deck list comes back with 別の学習を始める.
            deckSection.classList.add("hidden");

            // Advance the vocabulary cycle only after this session and its missed-word review finish.
            // If the page is closed before completion, this batch will be offered again.
            nextBagIndex = Math.min(
                sessionStartIndex + selectedSessionSize,
                shuffleBag.length
            );
            saveShuffleProgress();

            studySection.classList.add("hidden");
            summarySection.classList.remove("hidden");

            const total = sessionDeck.length;
            const remembered = firstRoundRemembered.size;
            const accuracy = total === 0
                ? 0
                : Math.round((remembered / total) * 100);

            document.getElementById("stat-accuracy").textContent =
                `${accuracy}%`;
            document.getElementById("stat-corrected").textContent =
                correctedWords.size;
            document.getElementById("stat-rounds").textContent =
                completedRounds;

            document.getElementById("summary-title").textContent =
                "学習完了！";

            document.getElementById("summary-message").textContent =
                missedFirstRound.length === 0
                    ? "すばらしい！初回ですべての単語を覚えていました。"
                    : "今回の学習は終了です。繰り返し復習して、記憶を定着させましょう。";

            reviewButton.classList.toggle(
                "hidden",
                missedFirstRound.length === 0
            );

            // Count this completed session once. Optional review-again rounds
            // remain part of the same session and must not increment again.
            if (!sessionCounted) {
                sessionCounted = true;
                fetch("/api/study-session/complete", { method: "POST" })
                    .then(response => {
                        if (!response.ok) {
                            throw new Error("学習完了を記録できませんでした。");
                        }
                        return response.json();
                    })
                    .then(result => {
                        document.getElementById("visit-count").textContent =
                            result.count;
                    })
                    .catch(error => {
                        console.error("学習完了の記録に失敗しました：", error);
                    });
            }
        }

        function startReviewAgain() {
            if (missedFirstRound.length === 0) {
                return;
            }

            summarySection.classList.add("hidden");
            studySection.classList.remove("hidden");
            setSessionChrome(true);

            currentRound++;
            currentDeck = shuffle(missedFirstRound);
            missedThisRound = [];
            currentIndex = 0;
            sessionFinished = false;

            renderCard();
        }

        function repeatSameLevel() {
            if (!sessionFinished || !sessionDeck.length) return;
            // The shuffle bag has already advanced in finishSession(), so the next
            // session prefers unseen words until the current cycle is exhausted.
            startSession(selectedLevelSize);
        }

        // Two screens outside a session: home (the deck list) and a deck's level
        // picker. Tapping a deck card opens its level picker; 学習を始める from a
        // level starts the session.
        function showHome() {
            setSessionChrome(false);
            summarySection.classList.add("hidden");
            studySection.classList.add("hidden");
            levelSection.classList.add("hidden");
            errorMessage.classList.add("hidden");
            deckSection.classList.remove("hidden");
            resetTutorForNewCard();
        }

        function showLevels() {
            setSessionChrome(false);
            summarySection.classList.add("hidden");
            studySection.classList.add("hidden");
            errorMessage.classList.add("hidden");
            deckSection.classList.add("hidden");
            levelSection.classList.remove("hidden");
            resetTutorForNewCard();
            window.scrollTo({ top: 0 });
        }

        function returnToLevelSelection() {
            showHome();
        }

        function exitSessionEarly() {
            if (sessionFinished || !currentDeck.length) {
                returnToLevelSelection();
                return;
            }

            const confirmed = window.confirm(
                "現在の学習を終了して、レベル選択に戻りますか？\nこのセッションは完了として記録されません。"
            );
            if (!confirmed) return;

            // Do not count this as a completed session or advance the shuffle bag.
            sessionFinished = true;
            currentDeck = [];
            sessionDeck = [];
            currentIndex = 0;
            returnToLevelSelection();
        }

        function startSession(size) {
            selectedLevelSize = size;
            currentDeck = getNextSessionWords(size);
            sessionDeck = [...currentDeck];
            selectedSessionSize = currentDeck.length;

            if (currentDeck.length === 0 || currentDeck.some(item => !item)) {
                levelSection.classList.add("hidden");
                studySection.classList.remove("hidden");
                errorMessage.textContent = "学習できる単語がありません。単語データを確認してください。";
                errorMessage.classList.remove("hidden");
                return;
            }

            currentIndex = 0;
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

            levelSection.classList.add("hidden");
            summarySection.classList.add("hidden");
            studySection.classList.remove("hidden");
            setSessionChrome(true);
            loading.classList.add("hidden");
            errorMessage.classList.add("hidden");
            cardArea.classList.remove("hidden");

            renderCard();
        }

        async function loadVocabulary(deckId = activeDeckId, { openDeck = false } = {}) {
            setSessionChrome(false);
            const loadRequestId = ++vocabularyLoadRequestId;
            loading.textContent = `${deckNames[deckId] || "単語"}を読み込んでいます…`;
            // On first page load the deck is fetched quietly behind the deck list.
            loading.classList.toggle("hidden", !openDeck);
            errorMessage.classList.add("hidden");
            cardArea.classList.add("hidden");
            summarySection.classList.add("hidden");
            levelSection.classList.add("hidden");
            deckSection.classList.toggle("hidden", openDeck);
            studySection.classList.toggle("hidden", !openDeck);
            resetTutorForNewCard();

            try {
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

                const vocabulary = await response.json();
                if (loadRequestId !== vocabularyLoadRequestId) return;

                if (!Array.isArray(vocabulary) || vocabulary.length === 0) {
                    throw new Error(`${deckNames[deckId] || "選択した"}デッキに単語がありません。JSONファイルを確認してください。`);
                }

                originalDeck = vocabulary;

                const wordNames = getVocabularyWords();
                if (new Set(wordNames).size !== wordNames.length) {
                    throw new Error("単語データに同じ単語が重複しています。単語データベースを確認してください。");
                }

                loadShuffleProgress();
                activeDeckLabel.textContent = `デッキ：${deckNames[deckId] || deckId}`;
                renderDeckCards();
                loading.classList.add("hidden");
                if (openDeck) {
                    showLevels();
                } else {
                    studySection.classList.add("hidden");
                }
            } catch (error) {
                if (loadRequestId !== vocabularyLoadRequestId) return;
                loading.classList.add("hidden");
                studySection.classList.remove("hidden");
                cardArea.classList.add("hidden");
                errorMessage.textContent =
                    `単語を読み込めませんでした：${error.message}`;
                errorMessage.classList.remove("hidden");
            }
        }

        async function switchVocabularyDeck(deckId) {
            if (!Object.prototype.hasOwnProperty.call(deckNames, deckId)) return;
            if (deckId === activeDeckId && originalDeck.length) {
                showLevels();
                return;
            }

            const inActiveStudy = !studySection.classList.contains("hidden") &&
                !cardArea.classList.contains("hidden") &&
                !sessionFinished && currentDeck.length > 0;
            if (inActiveStudy &&
                !window.confirm("デッキを切り替えると、現在のセッションは終了します。切り替えますか？")) {
                return;
            }

            activeDeckId = deckId;
            renderDeckCards();
            currentDeck = [];
            sessionDeck = [];
            currentIndex = 0;
            missedThisRound = [];
            missedFirstRound = [];
            firstRoundRemembered = new Set();
            correctedWords = new Set();
            completedRounds = 0;
            sessionFinished = false;
            sessionCounted = false;
            await loadVocabulary(deckId, { openDeck: true });
        }

        exitSessionButton.addEventListener("click", exitSessionEarly);
        document.getElementById("back-to-decks").addEventListener("click", showHome);

        deckStack.querySelectorAll("[data-deck]").forEach(card => {
            card.addEventListener("click", () => {
                switchVocabularyDeck(card.dataset.deck);
            });
        });

        missedButton.addEventListener("click", markMissed);
        rememberedButton.addEventListener("click", markRemembered);
        reviewButton.addEventListener("click", startReviewAgain);
        restartButton.addEventListener("click", returnToLevelSelection);
        repeatLevelButton.addEventListener("click", repeatSameLevel);

        document.querySelectorAll(".level-button").forEach(button => {
            button.addEventListener("click", () => {
                startSession(Number(button.dataset.size));
            });
        });

        document.addEventListener("keydown", event => {
            if (
                event.target instanceof HTMLInputElement ||
                event.target instanceof HTMLTextAreaElement ||
                event.target instanceof HTMLSelectElement ||
                event.target.isContentEditable ||
                event.target.closest("#deck-stack")
            ) {
                return;
            }

            if (
                sessionFinished ||
                studySection.classList.contains("hidden")
            ) {
                return;
            }

            if (event.key === "ArrowLeft") {
                event.preventDefault();
                markMissed();
            } else if (event.key === "ArrowRight") {
                event.preventDefault();
                markRemembered();
            }
        });

        let touchStartX = null;
        let touchStartY = null;

        flashcard.addEventListener("touchstart", event => {
            if (event.touches.length !== 1) {
                return;
            }

            touchStartX = event.touches[0].clientX;
            touchStartY = event.touches[0].clientY;
        }, { passive: true });

        flashcard.addEventListener("click", event => {
            if (suppressNextCardClick) {
                suppressNextCardClick = false;
                return;
            }
            revealCurrentAnswer();
        });

        flashcard.addEventListener("keydown", event => {
            if (event.key === "Enter" || event.key === " ") {
                event.preventDefault();
                revealCurrentAnswer();
            }
        });

        flashcard.addEventListener("touchend", event => {
            if (
                touchStartX === null ||
                touchStartY === null ||
                event.changedTouches.length !== 1
            ) {
                return;
            }

            const deltaX = event.changedTouches[0].clientX - touchStartX;
            const deltaY = event.changedTouches[0].clientY - touchStartY;

            touchStartX = null;
            touchStartY = null;

            if (
                Math.abs(deltaX) < 60 ||
                Math.abs(deltaX) < Math.abs(deltaY)
            ) {
                return;
            }

            if (deltaX < 0) {
                suppressNextCardClick = true;
                markMissed();
            } else {
                suppressNextCardClick = true;
                markRemembered();
            }
        }, { passive: true });

        renderDeckCards();
        loadVocabulary();
    