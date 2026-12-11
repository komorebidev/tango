p='/home/claude/tango/tangoapp/templates/index.html'; s=open(p).read()
def rep(a,b,cnt=1):
    global s
    assert s.count(a)==cnt,(a[:100],s.count(a)); s=s.replace(a,b)
# ---- move AI extras into the card ----
start=s.index('                <div class="example-hint-controls" id="example-hint-controls">')
endmark='AIヒントはオンライン時のみ</p>\n'
end=s.index(endmark, start)+len(endmark)
block=s[start:end]
s=s[:start]+s[end:]
anchor='''                    </div>
                </div>

                <div class="kana-answer" id="kana-answer">'''
assert s.count(anchor)==1
indented='\n'.join(('    '+l if l.strip() else l) for l in block.rstrip('\n').split('\n'))
s=s.replace(anchor,'''                        <div class="card-extras" id="card-extras">
'''+indented+'''
                        </div>
'''+anchor)
# card click/keys ignore extras
rep('''        flashcard.addEventListener("click", event => {
            if (event.target.closest("button")) return;''','''        flashcard.addEventListener("click", event => {
            if (event.target.closest("button") || event.target.closest(".card-extras")) return;''')

# ---- screen marker on body ----
rep('''        function showHome() {
            setSessionChrome(false);''','''        // Which main screen is showing: home, levels, study or summary (used to fit each one on the screen).
        function setScreen(name) {
            document.body.dataset.screen = name;
        }

        function showHome() {
            setScreen("home");
            setSessionChrome(false);''')
rep('''        function showLevels() {
            setSessionChrome(false);''','''        function showLevels() {
            setScreen("levels");
            setSessionChrome(false);''')
rep('''            studySection.classList.add("hidden");
            summarySection.classList.remove("hidden");

            const total = sessionDeck.length;''','''            studySection.classList.add("hidden");
            summarySection.classList.remove("hidden");
            setScreen("summary");

            const total = sessionDeck.length;''')
rep('''            levelSection.classList.add("hidden");
            summarySection.classList.add("hidden");
            studySection.classList.remove("hidden");
            setSessionChrome(true);''','''            levelSection.classList.add("hidden");
            summarySection.classList.add("hidden");
            studySection.classList.remove("hidden");
            setScreen("study");
            setSessionChrome(true);''')
rep('''<body>''','''<body data-screen="home">''')

# ---- fit-to-screen CSS (phones) ----
rep('''        /* ----- Keyboard open (phones) -----''','''        /* ----- One screen, no page scrolling (phones) -----
           Each main screen fits the visible height; if something can't fit, only
           one inner area scrolls (the card, or the missed-words list). */
        .card-extras { width: 100%; }
        .card-extras > * { text-align: left; }
        .card-extras .example-hint-controls,
        .card-extras .tutor-controls { display: flex; justify-content: center; }
        @media (max-width: 720px) {
            main.container { padding-top: var(--space-3); padding-bottom: var(--space-2); }

            /* Home */
            #page-header { margin-bottom: var(--space-3); }
            .brand-icon { width: 52px; height: 52px; border-radius: 13px; }
            .subtitle { display: none; }
            .visit-counter { display: none; }
            .home-word { margin-bottom: var(--space-3); }
            .word-bubble { height: 188px; padding-top: var(--space-2); padding-bottom: var(--space-2); }
            .bubble-choice { min-height: 30px; }
            #deck-heading { position: absolute; width: 1px; height: 1px; overflow: hidden; clip: rect(0 0 0 0); }
            .weak-deck { min-height: 48px; margin-bottom: var(--space-3); padding: var(--space-2) var(--space-4); }
            .weak-deck-text { flex-direction: row; align-items: baseline; gap: var(--space-2); }
            .weak-deck-text strong { font-size: 17px; }
            .tg-deck { padding: 14px 18px 16px; }
            .tg-deck-title { font-size: 24px; line-height: 28px; }
            .tg-deck-foot { margin-top: 6px; }
            .tg-deck-arrow { width: 32px; height: 32px; }
            .tg-deck-stack > .tg-deck + .tg-deck { margin-top: -22px; }

            /* Deck screen (どう練習する？) */
            body[data-screen="levels"] #page-header,
            body[data-screen="summary"] #page-header { display: none; }
            body[data-screen="levels"] .settings-link,
            body[data-screen="summary"] .settings-link { display: none !important; }
            .level-picker { padding: var(--space-3) var(--space-4) var(--space-4); }
            .level-picker h2 { font-size: 24px; line-height: 30px; margin-bottom: var(--space-1); }
            .back-button { margin-bottom: var(--space-1); }
            .mode-options { grid-template-columns: repeat(2, minmax(0, 1fr)); gap: var(--space-2); margin-top: var(--space-3); }
            .mode-option { min-height: 56px; padding: var(--space-2) var(--space-3); gap: var(--space-2); }
            .mode-option[aria-checked="true"] { padding: calc(var(--space-2) - 1px) calc(var(--space-3) - 1px); }
            .mode-icon { min-width: 34px; height: 30px; font-size: 11px; }
            .mode-text strong { font-size: 15px; line-height: 20px; }
            .mode-text span { font-size: 11px; line-height: 14px; }
            .level-subheading { margin-top: var(--space-4); }
            .level-options { grid-template-columns: repeat(4, minmax(0, 1fr)); gap: var(--space-2); margin-top: var(--space-2); }
            .level-button { min-height: 64px; padding: var(--space-2) 4px; }
            .level-button strong { font-size: 12px; line-height: 16px; }
            .level-button span { font-size: 13px; }
            .level-note { display: none; }
            .line-grid { display: flex; overflow-x: auto; scroll-snap-type: x proximity; padding-bottom: 4px; }
            .line-chip { flex: none; width: 72px; scroll-snap-align: start; }
            .line-styles { gap: 6px; margin-top: var(--space-2); }
            .line-style { min-height: 44px; padding: 6px 14px; }
            .line-style[aria-checked="true"] { padding: 5px 13px; }
            .line-start { margin-top: var(--space-3); }

            /* Study: the card fills whatever height is left; buttons stay at the bottom. */
            body.in-session main.container {
                height: 100vh;
                height: 100dvh;
                display: flex;
                flex-direction: column;
                overflow: hidden;
                padding-bottom: calc(var(--space-3) + env(safe-area-inset-bottom, 0px));
                box-sizing: border-box;
            }
            body.in-session .session-header { flex: none; margin-bottom: var(--space-2); }
            body.in-session #study-section,
            body.in-session #card-area:not(.hidden) { flex: 1; min-height: 0; display: flex; flex-direction: column; }
            body.in-session .card-stack { flex: 1 1 auto; min-height: 0; display: flex; }
            body.in-session .card {
                flex: 1;
                min-height: 0;
                overflow-y: auto;
                overscroll-behavior: contain;
                justify-content: flex-start;
                justify-content: safe center;
            }
            body.in-session .kana-answer { flex: none; margin-top: var(--space-3); }
            body.in-session .choice-area { flex: none; margin-top: var(--space-3); }
            body.in-session .button-row { flex: none; margin-top: var(--space-3); }
            body.in-session .hint { display: none; }
            body.in-session .missed-strip { flex: none; }

            /* Summary: everything fits; a long missed-words list scrolls in its own box. */
            body[data-screen="summary"] .summary {
                max-height: calc(100dvh - var(--tabbar-space) - var(--space-5));
                display: flex;
                flex-direction: column;
                padding: var(--space-4);
                box-sizing: border-box;
            }
            body[data-screen="summary"] .summary-streak { margin-bottom: 0; }
            body[data-screen="summary"] .summary-hero { margin-top: var(--space-1); flex: none; }
            body[data-screen="summary"] .summary-mascot { width: 96px; height: 96px; }
            body[data-screen="summary"] .summary-ring { width: 116px; height: 116px; margin-top: var(--space-3); flex: none; }
            body[data-screen="summary"] .summary-ring-text strong { font-size: 26px; line-height: 30px; }
            body[data-screen="summary"] .summary-stats { margin-top: var(--space-3); flex: none; }
            body[data-screen="summary"] .stat { padding: var(--space-2); }
            body[data-screen="summary"] .stat-value { font-size: 18px; line-height: 24px; }
            body[data-screen="summary"] .summary-missed-wrap { flex: 1 1 auto; min-height: 0; display: flex; flex-direction: column; margin-top: var(--space-3); }
            body[data-screen="summary"] .summary-missed-wrap.hidden { display: none; }
            body[data-screen="summary"] .summary-missed { min-height: 52px; overflow-y: auto; overscroll-behavior: contain; }
            body[data-screen="summary"] .summary-actions { flex: none; margin-top: var(--space-3); gap: var(--space-2); }
        }

        /* ----- Keyboard open (phones) -----''')
open(p,'w').write(s); print("ok")
