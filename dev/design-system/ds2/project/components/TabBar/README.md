# TabBar

Floating pill navigation pinned 16px above the bottom of the screen on phones.

Five destinations: 単語帳, 読解, ホーム, 検索, 追加 — they replace the header's link buttons. `surface` fill with a `line` border and `shadow-float`, so it is white in light mode and dark grey in dark mode — never black on the light ground. Labels and icons in `ink-muted`; the current tab is `ink` on a `sakura-soft` pill. On screens wider than 760px move these into the header as `outline`/`sm` Buttons instead. Leave `space-12` of page padding beneath content so the bar never covers the AnswerBar.
