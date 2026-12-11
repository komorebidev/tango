# Flashcard

The study card: the word large in the centre, with the answer for the chosen mode underneath.

- **Modes:** 読み (type the reading in the reading field), 意味→読み (meaning shown, type the Japanese reading), 漢字 (kana shown, pick the kanji from four choices; 路線モード decks also ask for the next station), カード (tap to flip, then 覚えた / もう一回 — no typing).
- Front: the word in `word` (72px, 48px past four characters), the deck name with its colour dot, a speaker button.
- Back: reading in `reading` / ink-muted (after a wrong typed answer the wrong characters are marked in `miss-ink`), meaning in `title`, then the example under a `line` rule with the studied word in `sakura-ink`.
- AI hints that would give the answer away are masked until the answer is shown.
- Two faded layers behind the card show there are more cards in the round; pass `stacked={false}` on the summary or search screens.

Swipe left / right on the card maps to AnswerBar's two buttons, with stamps showing which; the consumer wires that gesture.
