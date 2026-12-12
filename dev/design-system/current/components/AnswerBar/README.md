# AnswerBar

The answer buttons under the Flashcard. **カード mode** (the only mode where you judge yourself) has two: もう一回 (left) and 覚えた (right). **読み, 意味から, 漢字 and 次の駅** have one small centred わからない button (44px, ink-muted text): what you type or pick decides, so there is no 覚えた, swiping right and → do nothing, and swiping left / ← is わからない.

They are told apart by more than hue: もう一回 is an outlined `surface` button with a ‹ chevron, 覚えた is a solid `ok` (sage) fill with ink text and a › chevron. The chevrons echo the ← → keys and the swipe directions, and the card shows matching swipe stamps (覚えた / もう一回) while you drag. Keep the two カード buttons equal width and 56px tall (48px with the keyboard open); never add a third answer.
