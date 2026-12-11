p='tangoapp/templates/index.html'
s=open(p).read()
def rep(a,b,cnt=1):
    global s
    assert s.count(a)==cnt, (a[:100], s.count(a))
    s=s.replace(a,b)

CHART='<svg class="tg-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M4 20V10M10 20V4M16 20v-7M22 20H2"/></svg>'

# ---------- icons ----------
rep('''            <symbol id="i-home"''','''            <symbol id="i-flame" viewBox="0 0 24 24" fill="currentColor"><path d="M12 2c1 3 4 5 4 9a4 4 0 0 1-8 0c0-1.5.6-2.6 1.4-3.4C9.6 9.2 11 9 11 6.5 11 5 11.5 3.5 12 2z"/><path d="M12 22a6 6 0 0 1-6-6c0-2 1-3.5 2-4.5 0 2 1.5 3 3 3 2.5 0 3.5-2 3.5-4 2 1.5 3.5 3.5 3.5 5.5a6 6 0 0 1-6 6z" opacity=".55"/></symbol>
            <symbol id="i-shuffle" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M16 3h5v5M4 20L21 3M21 16v5h-5M15 15l6 6M4 4l5 5"/></symbol>
            <symbol id="i-offline" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M7 18h10a4 4 0 0 0 .5-7.97A6 6 0 0 0 6.1 9.5 4.5 4.5 0 0 0 7 18z"/><path d="M4 4l16 16"/></symbol>
            <symbol id="i-home"''')

# ---------- header: streak + 記録 ----------
rep('''                    <div class="subtitle">復習アプリ</div>
                </div>''','''                    <div class="subtitle">復習アプリ</div>
                    <div class="streak-line hidden" id="streak-line"><svg class="tg-icon" aria-hidden="true"><use href="#i-flame"/></svg><span id="streak-count">0</span>日連続</div>
                </div>''')
rep('''                <a class="tg-btn tg-btn-outline tg-btn-sm" href="/reading"><svg class="tg-icon"><use href="#i-book"/></svg>読解練習</a>''','''                <a class="tg-btn tg-btn-outline tg-btn-sm" href="/stats">'''+CHART+'''記録</a>
                <a class="tg-btn tg-btn-outline tg-btn-sm" href="/reading"><svg class="tg-icon"><use href="#i-book"/></svg>読解練習</a>''')
rep('''        <a class="tg-tab" href="/reading"><svg class="tg-icon"><use href="#i-book"/></svg>読解</a>
        <a class="tg-tab" href="/vocabulary-search"><svg class="tg-icon"><use href="#i-search"/></svg>検索</a>
        <a class="tg-tab" href="/add-vocabulary"><svg class="tg-icon"><use href="#i-plus"/></svg>追加</a>''','''        <a class="tg-tab" href="/stats">'''+CHART+'''記録</a>
        <a class="tg-tab" href="/reading" data-online-only><svg class="tg-icon"><use href="#i-book"/></svg>読解</a>
        <a class="tg-tab" href="/vocabulary-search" data-online-only><svg class="tg-icon"><use href="#i-search"/></svg>検索</a>
        <a class="tg-tab" href="/add-vocabulary" data-online-only><svg class="tg-icon"><use href="#i-plus"/></svg>追加</a>''')

# ---------- deck section: offline banner + 苦手 deck ----------
rep('''        <section class="deck-section" id="deck-section" aria-labelledby="deck-heading">
            <h2 class="section-label" id="deck-heading">デッキ</h2>
            <div class="tg-deck-stack" id="deck-stack">''','''        <section class="deck-section" id="deck-section" aria-labelledby="deck-heading">
            <p class="offline-banner" id="offline-banner" role="status"><svg class="tg-icon" aria-hidden="true"><use href="#i-offline"/></svg>オフライン · 保存済みのデッキで学習できます</p>
            <button type="button" class="weak-deck hidden" id="weak-deck" data-weak-deck>
                <span class="weak-deck-text"><strong>苦手</strong><span id="weak-deck-count">よく間違える単語</span></span>
                <span class="weak-deck-go">練習</span>
            </button>
            <h2 class="section-label" id="deck-heading">デッキ</h2>
            <div class="tg-deck-stack" id="deck-stack">''')

# ---------- level section: mode picker ----------
rep('''            <h2 id="level-heading">学習レベルを選択</h2>
            <p class="level-description">今回学習する単語数を選んでください。データベースの全単語を一度に学習する必要はありません。</p>
''','''            <h2 id="level-heading">どう練習する？</h2>

            <div class="mode-options" role="radiogroup" aria-label="練習モード" id="mode-options">
                <button type="button" class="mode-option" role="radio" data-mode="reading">
                    <span class="mode-icon" aria-hidden="true">漢→あ</span>
                    <span class="mode-text"><strong>読み</strong><span>漢字を見て、読みを入力</span></span>
                </button>
                <button type="button" class="mode-option" role="radio" data-mode="meaning">
                    <span class="mode-icon" aria-hidden="true">A→あ</span>
                    <span class="mode-text"><strong>意味から</strong><span>英語を見て、日本語を思い出す</span></span>
                </button>
                <button type="button" class="mode-option" role="radio" data-mode="kanji">
                    <span class="mode-icon" aria-hidden="true">あ→漢</span>
                    <span class="mode-text"><strong>漢字</strong><span>読みを見て、漢字を選ぶ</span></span>
                </button>
                <button type="button" class="mode-option" role="radio" data-mode="random">
                    <span class="mode-icon mode-icon-random" aria-hidden="true"><svg class="tg-icon"><use href="#i-shuffle"/></svg></span>
                    <span class="mode-text"><strong>ランダム</strong><span>毎回どれかを自動で選ぶ</span></span>
                </button>
            </div>

            <h3 class="level-subheading">単語数をえらんで開始</h3>
''')

# ---------- card: repeat badge, prompt sub, choices ----------
rep('''                        <span class="sr-only" id="card-label" aria-live="polite">読みを入力してください</span>
                        <div class="word" id="word" lang="ja"></div>''','''                        <span class="repeat-badge hidden" id="repeat-badge">↻ もう一度</span>
                        <span class="sr-only" id="card-label" aria-live="polite">読みを入力してください</span>
                        <div class="word" id="word" lang="ja"></div>
                        <div class="prompt-sub hidden" id="prompt-sub"></div>''')
rep('''                    <p class="kana-status" id="kana-status" role="status"></p>''','''                    <p class="kana-status" id="kana-status" role="status"></p>
                </div>

                <div class="choice-area hidden" id="choice-area">
                    <p class="kana-label">正しい漢字をえらぶ</p>
                    <div class="choice-grid" id="choice-grid" role="group" aria-label="正しい漢字をえらぶ"></div>
                    <p class="kana-status" id="choice-status" role="status"></p>''')
rep('''                <p class="ai-offline-note" ''','''                <p class="ai-offline-note" ''',0) if 'ai-offline-note' in s else None
rep('''                <div class="button-row">''','''                <p class="ai-offline-note"><svg class="tg-icon" aria-hidden="true"><use href="#i-offline"/></svg>AIヒントはオンライン時のみ</p>

                <div class="button-row">''')

# missed strip: repeat note
rep('''                    <span class="missed-strip-meaning" id="missed-strip-meaning"></span>''','''                    <span class="missed-strip-meaning" id="missed-strip-meaning"></span>
                    <span class="missed-strip-again hidden" id="missed-strip-again"></span>''')

# ---------- mode reveal overlay ----------
rep('''        <dialog class="missed-dialog" id="missed-dialog"''','''        <div class="mode-reveal hidden" id="mode-reveal" role="status" aria-live="polite">
            <p class="mode-reveal-kicker">ランダムモード</p>
            <div class="mode-reel" aria-hidden="true"><div class="mode-reel-strip" id="mode-reel-strip"></div></div>
            <div class="mode-reveal-result">
                <p class="mode-reveal-name" id="mode-reveal-name"></p>
                <p class="mode-reveal-desc" id="mode-reveal-desc"></p>
            </div>
            <p class="mode-reveal-skip">タップでスキップ</p>
        </div>

        <dialog class="missed-dialog" id="missed-dialog"''')

# ---------- summary ----------
start=s.index('        <section id="summary-section" class="summary hidden">')
end=s.index('</section>', start)+len('</section>')
s=s[:start]+'''        <section id="summary-section" class="summary hidden" aria-labelledby="summary-title">
            <p class="summary-streak hidden" id="summary-streak"><svg class="tg-icon" aria-hidden="true"><use href="#i-flame"/></svg><span id="summary-streak-count">0</span>日連続</p>
            <h2 id="summary-title">おつかれさま！</h2>
            <p id="summary-message"></p>

            <div class="summary-ring">
                <svg viewBox="0 0 136 136" aria-hidden="true">
                    <circle cx="68" cy="68" r="56" class="summary-ring-track"></circle>
                    <circle cx="68" cy="68" r="56" class="summary-ring-bar" id="summary-ring-bar"></circle>
                </svg>
                <div class="summary-ring-text">
                    <strong id="stat-accuracy">0%</strong>
                    <span>1回目で正解</span>
                </div>
            </div>

            <div class="summary-stats">
                <div class="stat"><div class="stat-value" id="stat-words">0</div><div class="stat-label">単語</div></div>
                <div class="stat"><div class="stat-value" id="stat-time">0:00</div><div class="stat-label">かかった時間</div></div>
                <div class="stat"><div class="stat-value" id="stat-missed">0</div><div class="stat-label">まちがえた</div></div>
            </div>

            <div class="summary-missed-wrap hidden" id="summary-missed-wrap">
                <h3 class="summary-subheading">まちがえた単語 <span>（タップで答え）</span></h3>
                <div class="summary-missed" id="summary-missed"></div>
            </div>

            <div class="summary-actions">
                <button type="button" class="tg-btn tg-btn-primary summary-review" id="review-button">まちがえた単語を復習</button>
                <div class="summary-actions-row">
                    <button type="button" class="tg-btn tg-btn-outline" id="repeat-level-button">もう一度</button>
                    <button type="button" class="tg-btn tg-btn-outline" id="restart-button">デッキ一覧</button>
                </div>
            </div>
        </section>'''+s[end:]

# ---------- CSS ----------
rep('''        /* ----- さっきの単語: the word you just swiped left on ----- */''','''        /* ----- Streak, offline, 苦手 deck ----- */
        .streak-line {
            display: inline-flex;
            align-items: center;
            gap: 4px;
            margin-top: 2px;
            color: var(--sakura-ink);
            font-size: 13px;
            line-height: 18px;
            font-weight: 700;
        }
        .streak-line .tg-icon { width: 15px; height: 15px; }

        .offline-banner {
            display: none;
            align-items: center;
            gap: var(--space-2);
            margin: 0 0 var(--space-4);
            padding: 10px 14px;
            border-radius: var(--radius-md);
            background: var(--inverse);
            color: var(--on-inverse);
            font-size: 13px;
            line-height: 18px;
            font-weight: 600;
        }
        body.is-offline .offline-banner { display: flex; }
        body.is-offline .tg-tab[data-online-only] { opacity: .45; pointer-events: none; }
        .ai-offline-note {
            display: none;
            align-items: center;
            justify-content: center;
            gap: var(--space-2);
            margin: var(--space-4) auto 0;
            width: fit-content;
            padding: 10px 16px;
            border: 1px dashed var(--line);
            border-radius: var(--radius-pill);
            color: var(--ink-muted);
            font-size: 13px;
            font-weight: 600;
        }
        body.is-offline .ai-offline-note { display: flex; }
        body.is-offline .example-hint-controls,
        body.is-offline .example-hint-panel,
        body.is-offline .tutor-controls,
        body.is-offline .tutor-explanation { display: none !important; }

        .weak-deck {
            width: 100%;
            min-height: 72px;
            margin: 0 0 var(--space-5);
            padding: var(--space-4) var(--space-5);
            box-sizing: border-box;
            display: flex;
            align-items: center;
            gap: var(--space-3);
            border: 2px dashed var(--sakura);
            border-radius: var(--radius-lg);
            background: var(--surface);
            color: var(--ink);
            font: inherit;
            text-align: left;
            cursor: pointer;
        }
        .weak-deck:focus-visible { outline: 3px solid var(--focus-ring); outline-offset: 2px; }
        .weak-deck-text { display: flex; flex-direction: column; gap: 2px; }
        .weak-deck-text strong { font-size: 20px; line-height: 26px; font-weight: 600; }
        .weak-deck-text span { color: var(--ink-muted); font-size: 13px; }
        .weak-deck-go {
            margin-left: auto;
            padding: 6px 14px;
            border-radius: var(--radius-pill);
            background: var(--sakura-ink);
            color: #FFFFFF;
            font-size: 14px;
            font-weight: 700;
        }

        /* ----- Modes ----- */
        .mode-options { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: var(--space-3); margin-top: var(--space-4); }
        .mode-option {
            min-height: 68px;
            padding: var(--space-3) var(--space-4);
            box-sizing: border-box;
            display: flex;
            align-items: center;
            gap: var(--space-3);
            border: 1px solid var(--line);
            border-radius: var(--radius-md);
            background: var(--surface);
            color: var(--ink);
            font: inherit;
            text-align: left;
            cursor: pointer;
        }
        .mode-option[aria-checked="true"] { border: 2px solid var(--sakura-ink); padding: calc(var(--space-3) - 1px) calc(var(--space-4) - 1px); background: var(--surface); }
        .mode-option:focus-visible { outline: 3px solid var(--focus-ring); outline-offset: 2px; }
        .mode-icon {
            flex: none;
            min-width: 40px;
            height: 36px;
            padding: 0 6px;
            box-sizing: border-box;
            display: inline-flex;
            align-items: center;
            justify-content: center;
            border-radius: var(--radius-sm);
            background: var(--surface-sunken);
            font-family: var(--font-jp);
            font-size: 12px;
            font-weight: 700;
        }
        .mode-icon-random { background: var(--sakura-soft); color: var(--sakura-ink); }
        .mode-text { display: flex; flex-direction: column; gap: 2px; min-width: 0; }
        .mode-text strong { font-size: 16px; line-height: 22px; font-weight: 600; }
        .mode-text span { color: var(--ink-muted); font-size: 12px; line-height: 16px; }
        .level-subheading { margin: var(--space-6) 0 0; color: var(--ink-muted); font-size: 13px; line-height: 16px; font-weight: 600; }

        .mode-reveal {
            position: fixed;
            inset: 0;
            z-index: 90;
            display: flex;
            flex-direction: column;
            align-items: center;
            justify-content: center;
            gap: var(--space-6);
            padding: var(--space-6);
            background: var(--bg);
            cursor: pointer;
            transition: opacity .3s ease;
        }
        .mode-reveal.hidden { display: none; }
        .mode-reveal.is-leaving { opacity: 0; }
        .mode-reveal-kicker { margin: 0; color: var(--ink-muted); font-size: 14px; font-weight: 600; }
        .mode-reel {
            position: relative;
            width: 240px;
            height: 96px;
            overflow: hidden;
            border: 1px solid var(--line);
            border-radius: var(--radius-lg);
            background: var(--surface);
            box-shadow: var(--shadow-card);
        }
        .mode-reel::after {
            content: "";
            position: absolute;
            inset: 0;
            background: linear-gradient(var(--surface), transparent 30%, transparent 70%, var(--surface));
            pointer-events: none;
        }
        .mode-reel-strip { will-change: transform; }
        .mode-reel-strip.is-spinning { transition: transform 1.6s cubic-bezier(.15, .7, .25, 1); }
        .mode-reel-item {
            height: 96px;
            display: flex;
            align-items: center;
            justify-content: center;
            font-family: var(--font-jp);
            font-size: 34px;
            font-weight: 700;
        }
        .mode-reel-item.is-final { color: var(--sakura-ink); }
        .mode-reveal-result { min-height: 56px; text-align: center; opacity: 0; transform: translateY(8px); transition: opacity .3s ease, transform .3s ease; }
        .mode-reveal.is-landed .mode-reveal-result { opacity: 1; transform: none; }
        .mode-reveal-name { margin: 0; font-size: 22px; font-weight: 700; }
        .mode-reveal-desc { margin: 4px 0 0; color: var(--ink-muted); font-size: 14px; }
        .mode-reveal-skip { margin: 0; color: var(--ink-muted); font-size: 13px; }

        /* Prompt variants: English meaning, or kana reading for the kanji mode. */
        .word.is-meaning { font-family: var(--font-sans); font-size: clamp(1.75rem, 8vw, 2.5rem); line-height: 1.2; letter-spacing: -0.01em; overflow-wrap: break-word; }
        .word.is-kana { font-weight: 400; letter-spacing: 0.1em; }
        .prompt-sub { margin-top: var(--space-1); color: var(--ink-muted); font-size: 15px; line-height: 20px; }
        .repeat-badge {
            position: absolute;
            top: 14px;
            right: 56px;
            padding: 4px 10px;
            border-radius: var(--radius-pill);
            background: var(--sakura-soft);
            color: var(--sakura-ink);
            font-size: 12px;
            line-height: 16px;
            font-weight: 700;
        }

        .choice-area { margin-top: var(--space-5); }
        .choice-area .kana-label { display: block; margin: 0 0 var(--space-3); text-align: center; }
        .choice-grid { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: var(--space-3); }
        .choice-button {
            min-height: 76px;
            padding: var(--space-2);
            border: 1px solid var(--line);
            border-radius: var(--radius-lg);
            background: var(--surface);
            color: var(--ink);
            font-family: var(--font-jp);
            font-size: clamp(20px, 7vw, 30px);
            font-weight: 700;
            cursor: pointer;
            touch-action: manipulation;
        }
        .choice-button:focus-visible { outline: 3px solid var(--focus-ring); outline-offset: 2px; }
        .choice-button.is-correct { border-color: var(--deck-lime); background: var(--deck-lime); color: var(--on-deck); }
        .choice-button.is-wrong { border: 2px solid var(--deck-tangerine); color: var(--sakura-ink); }
        .choice-grid.is-done .choice-button:not(.is-correct):not(.is-wrong) { opacity: .45; }
        .choice-area .kana-status { margin-top: var(--space-3); }

        .missed-strip-again {
            flex: none;
            padding: 2px 8px;
            border-radius: var(--radius-pill);
            background: var(--surface);
            font-size: 12px;
            font-weight: 600;
            white-space: nowrap;
        }

        /* ----- さっきの単語: the word you just swiped left on ----- */''')

# summary CSS replace
start=s.index('        /* ----- Summary ----- */')
end=s.index('        /* ----- Small screens ----- */')
s=s[:start]+'''        /* ----- Summary ----- */
        .summary {
            padding: var(--space-8) var(--space-6);
            background: var(--surface);
            border: 1px solid var(--line);
            border-radius: var(--radius-lg);
            box-shadow: var(--shadow-card);
            text-align: center;
        }
        .summary-streak {
            display: inline-flex;
            align-items: center;
            gap: 4px;
            margin: 0 0 var(--space-2);
            color: var(--sakura-ink);
            font-size: 14px;
            font-weight: 700;
        }
        .summary-streak .tg-icon { width: 16px; height: 16px; }
        .summary h2 {
            margin: 0 0 var(--space-2);
            font-size: 32px;
            line-height: 38px;
            font-weight: 700;
            letter-spacing: -0.02em;
        }
        #summary-message { margin: 0; color: var(--ink-muted); line-height: 22px; }
        .summary-ring { position: relative; width: 148px; height: 148px; margin: var(--space-5) auto 0; }
        .summary-ring svg { width: 100%; height: 100%; transform: rotate(-90deg); }
        .summary-ring circle { fill: none; stroke-width: 12; }
        .summary-ring-track { stroke: var(--line); }
        .summary-ring-bar { stroke: var(--sakura-ink); stroke-linecap: round; transition: stroke-dashoffset .8s cubic-bezier(.2,.8,.2,1); }
        .summary-ring-text { position: absolute; inset: 0; display: flex; flex-direction: column; align-items: center; justify-content: center; }
        .summary-ring-text strong { font-size: 32px; line-height: 36px; font-weight: 700; font-variant-numeric: tabular-nums; }
        .summary-ring-text span { color: var(--ink-muted); font-size: 12px; }
        .summary-stats { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: var(--space-2); margin-top: var(--space-5); }
        .stat { padding: var(--space-3) var(--space-2); border: 1px solid var(--line); border-radius: var(--radius-md); background: var(--surface); }
        .stat-value { font-size: 22px; line-height: 28px; font-weight: 700; font-variant-numeric: tabular-nums; }
        .stat-label { margin-top: 2px; color: var(--ink-muted); font-size: 12px; line-height: 16px; }
        .summary-missed-wrap { margin-top: var(--space-6); text-align: left; }
        .summary-subheading { margin: 0 0 var(--space-2); color: var(--ink-muted); font-size: 13px; font-weight: 600; }
        .summary-subheading span { font-weight: 400; }
        .summary-missed { border: 1px solid var(--line); border-radius: var(--radius-md); overflow: hidden; }
        .summary-missed-row {
            width: 100%;
            min-height: 52px;
            box-sizing: border-box;
            padding: var(--space-2) var(--space-4);
            display: flex;
            align-items: center;
            gap: var(--space-3);
            border: 0;
            border-bottom: 1px solid var(--line);
            background: transparent;
            color: var(--ink);
            font: inherit;
            text-align: left;
            cursor: pointer;
        }
        .summary-missed-row:last-child { border-bottom: 0; }
        .summary-missed-row:hover { background: var(--surface-sunken); }
        .summary-missed-word { font-family: var(--font-jp); font-size: 18px; font-weight: 700; white-space: nowrap; }
        .summary-missed-reading { min-width: 0; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; font-family: var(--font-jp); font-size: 13px; font-weight: 300; letter-spacing: .08em; color: var(--ink-muted); }
        .summary-missed-meaning { margin-left: auto; min-width: 0; max-width: 45%; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; font-size: 13px; font-weight: 600; }
        .weak-tag { flex: none; padding: 1px 7px; border-radius: var(--radius-pill); background: var(--sakura-soft); color: var(--sakura-ink); font-size: 11px; font-weight: 700; }
        .summary-actions { display: flex; flex-direction: column; gap: var(--space-3); margin-top: var(--space-6); }
        .summary-actions-row { display: flex; gap: var(--space-3); }
        .summary-actions-row .tg-btn { flex: 1; }

'''+s[end:]
rep('''            .summary-stats { grid-template-columns: repeat(2, minmax(0, 1fr)); }
            .summary-stats .stat.hero { grid-column: 1 / -1; }
            .summary-actions { flex-direction: column; }
''','''            .mode-options { grid-template-columns: 1fr; }
''')
rep('''            .summary h2 { font-size: 40px; line-height: 44px; }''','''            .summary h2 { font-size: 28px; line-height: 34px; }''')

# card label default for modes handled in JS
# scripts
rep('''    <script>
        const pageHeader = document.getElementById("page-header");''','''    <script src="/static/study-log.js"></script>
    <script>
        const pageHeader = document.getElementById("page-header");''')
open(p,'w').write(s)
print("ok")
