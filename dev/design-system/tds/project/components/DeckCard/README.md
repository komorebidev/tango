# DeckCard

A coloured collection card: deck name, progress percentage, level and word-count chips, and an arrow disc that opens the deck.

Every deck owns one deck colour — `sakura` (My vocabulary), `lilac`, `lime`, `cobalt`, `tangerine` — and keeps it everywhere the deck appears (this card, the dot in DeckMenu). Text on the card uses `on-deck`; only `cobalt` takes `on-deck-cobalt` (white). The whole card is one button labelled 「<deck>を開く」.

Props: `title`, `color`, `level`, `count`, `percent`, `onOpen`.
