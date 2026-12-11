# Flashcard

The study card: the word large in the centre; tap (or Enter / Space) to reveal reading, meaning and an example sentence.

- Front: the prompt この単語の意味は？ in `label`, the word in `word` (72px, 48px past four characters).
- Back: reading in `reading` / ink-muted, meaning in `title`, then the example under a `line` rule with the studied word in `sakura-ink`.
- Two faded layers behind the card show there are more cards in the round; pass `stacked={false}` on the summary or search screens.
- The speaker button appears only when `onSpeak` is given.

Swipe left / right on the card maps to AnswerBar's two buttons; the consumer wires that gesture.
