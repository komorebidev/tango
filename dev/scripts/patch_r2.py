p='/home/claude/tango/tangoapp/templates/index.html'; s=open(p).read()
def rep(a,b,cnt=1):
    global s
    assert s.count(a)==cnt,(a[:100],s.count(a)); s=s.replace(a,b)

GEAR='<symbol id="i-gear" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="3"/><path d="M19.4 15a1.7 1.7 0 0 0 .3 1.8l.1.1a2 2 0 1 1-2.8 2.8l-.1-.1a1.7 1.7 0 0 0-1.8-.3 1.7 1.7 0 0 0-1 1.5V21a2 2 0 1 1-4 0v-.1a1.7 1.7 0 0 0-1.1-1.5 1.7 1.7 0 0 0-1.8.3l-.1.1a2 2 0 1 1-2.8-2.8l.1-.1a1.7 1.7 0 0 0 .3-1.8 1.7 1.7 0 0 0-1.5-1H3a2 2 0 1 1 0-4h.1a1.7 1.7 0 0 0 1.5-1.1 1.7 1.7 0 0 0-.3-1.8l-.1-.1a2 2 0 1 1 2.8-2.8l.1.1a1.7 1.7 0 0 0 1.8.3H9a1.7 1.7 0 0 0 1-1.5V3a2 2 0 1 1 4 0v.1a1.7 1.7 0 0 0 1 1.5 1.7 1.7 0 0 0 1.8-.3l.1-.1a2 2 0 1 1 2.8 2.8l-.1.1a1.7 1.7 0 0 0-.3 1.8V9a1.7 1.7 0 0 0 1.5 1H21a2 2 0 1 1 0 4h-.1a1.7 1.7 0 0 0-1.5 1z"/></symbol>'
rep('''            <symbol id="i-home"''','            '+GEAR+'\n            <symbol id="i-home"')
# ---------- gear ----------
rep('''                <a class="tg-btn tg-btn-primary tg-btn-sm" href="/add-vocabulary"><svg class="tg-icon"><use href="#i-plus"/></svg>単語を追加</a>
            </div>
        </header>''','''                <a class="tg-btn tg-btn-primary tg-btn-sm" href="/add-vocabulary"><svg class="tg-icon"><use href="#i-plus"/></svg>単語を追加</a>
                <a class="tg-btn tg-btn-outline tg-btn-sm" href="/settings" aria-label="設定"><svg class="tg-icon"><use href="#i-gear"/></svg></a>
            </div>
            <a class="icon-button settings-link tg-mobile-only" href="/settings" aria-label="設定"><svg class="tg-icon" aria-hidden="true"><use href="#i-gear"/></svg></a>
        </header>''')
rep('''            .visit-counter {
                position: absolute;
                top: calc(var(--space-5) + 20px);
                right: 0;
                margin: 0;
            }''','''            .visit-counter {
                position: absolute;
                top: calc(var(--space-5) + 52px);
                right: 0;
                margin: 0;
            }
            .settings-link { position: absolute; top: var(--space-4); right: calc(-1 * var(--space-2)); }''')

# ---------- goal ring around the home mascot ----------
rep('''                <div class="home-mascot" id="home-mascot" aria-hidden="true"></div>''','''                <div class="home-mascot-wrap" id="home-mascot-wrap">
                    <svg class="goal-ring" viewBox="0 0 112 112" aria-hidden="true">
                        <circle class="goal-ring-track" cx="56" cy="56" r="52"></circle>
                        <circle class="goal-ring-bar" id="goal-ring-bar" cx="56" cy="56" r="52"></circle>
                    </svg>
                    <div class="home-mascot" id="home-mascot" aria-hidden="true"></div>
                    <span class="goal-tag" id="goal-tag" role="status"></span>
                </div>''')
rep('''        .home-mascot { flex: none; display: block; width: 104px; height: 104px; cursor: pointer; -webkit-tap-highlight-color: transparent; }''','''        /* Daily goal: a ring around the mascot that fills with today's cards. */
        .home-mascot-wrap { --size: 112px; position: relative; flex: none; width: var(--size); height: var(--size); margin-bottom: 14px; }
        .goal-ring { position: absolute; inset: 0; width: 100%; height: 100%; transform: rotate(-90deg); }
        .goal-ring circle { fill: none; stroke-width: 6; }
        .goal-ring-track { stroke: var(--line); }
        .goal-ring-bar { stroke: var(--sakura-ink); stroke-linecap: round; stroke-dasharray: 326.7; stroke-dashoffset: 326.7; transition: stroke-dashoffset .8s cubic-bezier(.2,.8,.2,1), stroke .3s ease; }
        .home-mascot-wrap.is-done .goal-ring-bar { stroke: #8E9A5B; }
        .home-mascot { position: absolute; inset: 9%; display: block; cursor: pointer; -webkit-tap-highlight-color: transparent; }
        .home-mascot.hidden + .goal-tag { bottom: 50%; transform: translate(-50%, 50%); border: 0; background: transparent; font-size: 15px; }
        .goal-tag {
            position: absolute;
            left: 50%;
            bottom: -12px;
            transform: translateX(-50%);
            padding: 2px 8px;
            border: 1px solid var(--line);
            border-radius: var(--radius-pill);
            background: var(--surface);
            color: var(--ink);
            font-size: 11px;
            line-height: 16px;
            font-weight: 700;
            white-space: nowrap;
            font-variant-numeric: tabular-nums;
        }
        .home-mascot-wrap.is-done .goal-tag { border-color: var(--ok); background: var(--ok); color: var(--on-ok); }''')
rep('''        @media (max-width: 374px) {
            .home-mascot { width: 80px; height: 80px; }''','''        @media (max-width: 374px) {
            .home-mascot-wrap { --size: 88px; }''')
rep('''        @media (max-width: 340px) {
            .home-mascot { width: 64px; height: 64px; }
        }''','''        @media (max-width: 340px) {
            .home-mascot-wrap { --size: 72px; }
        }''')
rep('''        .home-mascot svg, .summary-mascot svg { display: block; width: 100%; height: 100%; }''','''        .home-mascot svg, .summary-mascot svg { display: block; width: 100%; height: 100%; }
        .home-mascot svg { overflow: visible; }''')

# ---------- mini quiz B in the bubble ----------
rep('''                    <div class="word-bubble-body">
                        <div class="word-bubble-main">
                            <span class="word-bubble-word" id="bubble-word" lang="ja"></span>
                            <span class="word-bubble-reading" id="bubble-reading" lang="ja"></span>
                        </div>
                        <div class="word-bubble-meaning" id="bubble-meaning"></div>
                    </div>''','''                    <div class="word-bubble-body">
                        <div class="word-bubble-main">
                            <span class="word-bubble-word" id="bubble-word" lang="ja"></span>
                            <span class="word-bubble-reading" id="bubble-reading" lang="ja"></span>
                        </div>
                        <div class="word-bubble-meaning" id="bubble-meaning"></div>
                        <div class="bubble-choices" id="bubble-choices" role="group" aria-label="意味をえらぶ"></div>
                        <p class="bubble-result" id="bubble-result" role="status"></p>
                    </div>''')
rep('''        .word-bubble { height: 140px; box-sizing: border-box; display: flex; flex-direction: column; overflow: hidden; }''','''        .word-bubble { height: 184px; box-sizing: border-box; display: flex; flex-direction: column; overflow: hidden; }
        /* Mini quiz: pick the meaning first; the reading and meaning show after. */
        .bubble-choices { display: none; flex-direction: column; gap: 4px; margin-top: var(--space-2); padding-right: var(--space-2); }
        .home-word.is-quiz .bubble-choices { display: flex; }
        .home-word.is-quiz .word-bubble-reading,
        .home-word.is-quiz .word-bubble-meaning { display: none; }
        .bubble-choice {
            min-height: 34px;
            padding: 0 12px;
            border: 1px solid var(--line);
            border-radius: var(--radius-sm);
            background: var(--surface-sunken);
            color: var(--ink);
            font: inherit;
            font-size: 13px;
            font-weight: 600;
            text-align: left;
            white-space: nowrap;
            overflow: hidden;
            text-overflow: ellipsis;
            cursor: pointer;
            touch-action: manipulation;
        }
        .bubble-choice:focus-visible { outline: 3px solid var(--focus-ring); outline-offset: 1px; }
        .bubble-result { display: none; margin: var(--space-2) 0 0; font-size: 13px; font-weight: 700; }
        .home-word.is-answered .bubble-result { display: block; }
        .bubble-result.is-right { color: var(--ink); }
        .bubble-result.is-wrong { color: var(--sakura-ink); }''')
rep('''        .word-bubble-dots { display: none; height: 58px; align-items: center; }''','''        .word-bubble-dots { display: none; flex: 1; align-items: center; }''')

# ---------- seasonal decoration ----------
rep('''        <section class="deck-section" id="deck-section" aria-labelledby="deck-heading">''','''        <div class="season-decor hidden" id="season-decor" aria-hidden="true"></div>
        <section class="deck-section" id="deck-section" aria-labelledby="deck-heading">''')
rep('''        /* ----- Mascot + この単語、覚えてる？ (home) ----- */''','''        /* ----- Seasonal touches: a few petals, leaves or snowflakes drifting at the top of home ----- */
        .season-decor { position: absolute; top: 0; left: 0; right: 0; height: 420px; overflow: hidden; pointer-events: none; z-index: 0; }
        .season-decor span { position: absolute; top: -24px; width: 14px; height: 14px; opacity: .55; animation: season-fall linear infinite; }
        .season-decor svg { width: 100%; height: 100%; display: block; }
        @keyframes season-fall {
            from { transform: translate(0, 0) rotate(0deg); }
            to { transform: translate(var(--drift, 30px), 440px) rotate(220deg); }
        }
        main.container > *:not(.season-decor) { position: relative; z-index: 1; }

        /* ----- Mascot + この単語、覚えてる？ (home) ----- */''')

# ---------- stations: badges + line picker ----------
rep('''                        <div class="word" id="word" lang="ja"></div>''','''                        <div class="line-badges hidden" id="line-badges"></div>
                        <div class="word" id="word" lang="ja"></div>''')
rep('''                        <div class="example hidden" id="example">''','''                        <div class="line-strip hidden" id="line-strip"></div>
                        <div class="example hidden" id="example">''')
rep('''            <h2 id="level-heading">どう練習する？</h2>
''','''            <h2 id="level-heading">どう練習する？</h2>

            <div class="line-picker hidden" id="line-picker">
                <h3 class="level-subheading">路線</h3>
                <div class="line-grid" id="line-grid" role="radiogroup" aria-label="路線"></div>
                <div class="line-styles hidden" id="line-styles" role="radiogroup" aria-label="この路線の練習方法">
                    <button type="button" class="line-style" role="radio" data-style="order"><strong>順番に</strong><span id="line-style-order"></span></button>
                    <button type="button" class="line-style" role="radio" data-style="next"><strong>次の駅クイズ</strong><span>「〇〇の次は？」を4択で</span></button>
                    <button type="button" class="line-style" role="radio" data-style="shuffle"><strong>シャッフル</strong><span>この路線の駅をランダムに</span></button>
                </div>
            </div>
''')
rep('''            <h3 class="level-subheading">単語数をえらんで開始</h3>''','''            <button type="button" class="tg-btn tg-btn-primary line-start hidden" id="line-start">はじめる</button>

            <h3 class="level-subheading" id="level-subheading">単語数をえらんで開始</h3>''')
rep('''        /* ----- さっきの単語: the word you just swiped left on ----- */''','''        /* ----- Stations: line badges (letter + number in the line colour) and line study ----- */
        .line-badges { display: flex; flex-wrap: wrap; justify-content: center; gap: 6px; margin-bottom: var(--space-2); }
        .line-badge {
            height: 26px;
            display: inline-flex;
            align-items: stretch;
            overflow: hidden;
            border: 2px solid var(--line-color);
            border-radius: 8px;
            font-size: 13px;
            line-height: 1;
            font-weight: 700;
            font-variant-numeric: tabular-nums;
        }
        .line-badge b { padding: 0 6px; display: flex; align-items: center; background: var(--line-color); color: #FFFFFF; text-shadow: 0 0 2px rgba(0, 0, 0, .45); font-weight: 800; }
        .line-badge i { padding: 0 6px; display: flex; align-items: center; background: #FFFFFF; color: #1F1A1C; font-style: normal; }
        .line-strip { width: 100%; box-sizing: border-box; margin-top: var(--space-4); padding: 10px 12px; border-radius: var(--radius-md); background: var(--surface-sunken); text-align: left; }
        .line-strip-row { display: grid; grid-template-columns: minmax(0, 1fr) auto minmax(0, 1fr); align-items: center; gap: var(--space-2); font-size: 13px; }
        .line-strip-row span:first-child { color: var(--ink-muted); }
        .line-strip-row span:last-child { color: var(--ink-muted); text-align: right; }
        .line-strip-row strong { font-family: var(--font-jp); }
        .line-strip-track { position: relative; height: 6px; margin-top: 6px; border-radius: var(--radius-pill); background: var(--line-color); }
        .line-strip-track::after { content: ""; position: absolute; left: 50%; top: -5px; width: 16px; height: 16px; box-sizing: border-box; margin-left: -8px; border-radius: 50%; border: 4px solid var(--line-color); background: #FFFFFF; }
        .line-strip-note { margin-top: 6px; color: var(--ink-muted); font-size: 11px; }
        .line-strip + .line-strip { margin-top: var(--space-2); }

        .line-grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(76px, 1fr)); gap: 6px; margin-top: var(--space-2); }
        .line-chip {
            min-height: 64px;
            padding: 6px 4px;
            border: 1px solid var(--line);
            border-radius: var(--radius-md);
            background: var(--surface);
            color: var(--ink);
            font: inherit;
            display: flex;
            flex-direction: column;
            align-items: center;
            justify-content: center;
            gap: 4px;
            cursor: pointer;
        }
        .line-chip[aria-checked="true"] { border: 2px solid var(--sakura-ink); padding: 5px 3px; }
        .line-chip:focus-visible, .line-style:focus-visible { outline: 3px solid var(--focus-ring); outline-offset: 2px; }
        .line-dot { width: 26px; height: 26px; box-sizing: border-box; border-radius: 50%; border: 4px solid var(--line-color, var(--line)); background: #FFFFFF; color: #1F1A1C; display: flex; align-items: center; justify-content: center; font-size: 11px; font-weight: 800; }
        .line-chip small { font-family: var(--font-jp); font-size: 11px; font-weight: 600; }
        .line-styles { display: flex; flex-direction: column; gap: var(--space-2); margin-top: var(--space-3); }
        .line-style {
            min-height: 56px;
            padding: 8px 16px;
            border: 1px solid var(--line);
            border-radius: var(--radius-md);
            background: var(--surface);
            color: var(--ink);
            font: inherit;
            text-align: left;
            display: flex;
            align-items: baseline;
            flex-wrap: wrap;
            gap: 4px 10px;
            cursor: pointer;
        }
        .line-style[aria-checked="true"] { border: 2px solid var(--sakura-ink); padding: 7px 15px; }
        .line-style strong { font-size: 15px; }
        .line-style span { color: var(--ink-muted); font-size: 12px; }
        .line-start { width: 100%; margin-top: var(--space-4); }

        /* ----- さっきの単語: the word you just swiped left on ----- */''')
rep('''    <script src="/static/study-log.js"></script>
    <script src="/static/mascot.js"></script>''','''    <script src="/static/study-log.js"></script>
    <script src="/static/settings.js"></script>
    <script src="/static/mascot.js"></script>
    <script src="/static/sound.js"></script>
    <script src="/static/lines.js"></script>''')
open(p,'w').write(s); print("html/css ok")
