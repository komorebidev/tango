# DeckCard

A coloured collection card: deck name, progress percentage, word-count chip, and an arrow disc that opens the deck.

Every deck owns one of four deck colours — `sakura`, `peach`, `sand`, `cocoa` — chosen when the deck is made (or changed from its ⋯ menu) and kept everywhere the deck appears. Text on the card uses `on-deck`; only `cocoa` takes `on-deck-cocoa` (white). The whole card is one button labelled 「<deck>を開く」.

With accounts on, a 36px ⋯ button sits in the top-right corner (outside the card's button) and opens the deck menu sheet: rename and colour, 路線モード, export, import, delete — see *Patterns*. 路線モード is off for every new deck. Decks with it on show the station features (line strip, next-station questions) whatever their name, but the train line picker on the study setup appears only when the deck actually holds station names, so an empty or ordinary deck never shows it.

Props: `title`, `color`, `level`, `count`, `percent`, `onOpen`.
