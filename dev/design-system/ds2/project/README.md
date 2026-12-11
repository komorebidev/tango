# Tango

Tango (単語) is a Japanese vocabulary review app: pick a deck, pick how many words, flip cards, and mark each one 覚えていた or 思い出せなかった. This system keeps what already makes Tango Tango — the pale sakura ground, the soft rounded shapes, the cherry-blossom icon — and adds the confidence of the references it was built from: big grotesk type, a near-black anchor on every screen, and boldly coloured deck cards that stack like a real collection.

Built from the current app (`komorebidev/tango`, `tangoapp/templates/index.html`, the "Sakura Soft" styles) and six reference shots the owner chose: a colourful stacked-collection home, single-word cards with stacked layers behind them, a big-kanji card, a dark pill tab bar.

## Principles

1. **One word at a time.** The flashcard is the hero of the study screen; everything else is quieter than it.
2. **Soft ground, firm anchor.** Pages sit on `bg` (pale sakura). Each screen gets one `inverse` element — the primary button or the selected level — so the eye knows where to go.
3. **Decks are colour.** Every deck owns one deck colour and keeps it everywhere. Colour on Tango means *which deck*, plus lime for *remembered*. Nothing else is decorated.
4. **Calm feedback.** No red, no buzz. Missing a word is normal; it gets an outlined button and `sakura-ink`, not an alarm.

## Voice

UI copy is Japanese, short, in plain polite form. Buttons are verbs or short noun phrases with no 。: 学習を始める, 英訳を見る, 再試行. Helper text is one sentence. English appears only as glosses and translations, in ink-muted under the Japanese.

- Do: 今回学習する単語数を選んでください。 / 学習完了！ (the one exclamation mark the app earns).
- Don't: emoji in labels (the current 📖 🔎 💡 prefixes become line icons), stacked exclamation marks, scolding copy on a miss.

## Colour

Two themes, light first. Use semantic tokens, never raw hex.

| Role | Tokens |
|---|---|
| Ground and surfaces | `bg` → `surface` → `surface-sunken`; `line` for hairlines |
| Text | `ink`, `ink-muted`; `sakura-ink` for brand text, links, the missed label and errors |
| Anchor | `inverse` fill with `on-inverse` text — primary button, selected level, deck arrow. The tab bar is a light `surface` pill, not inverse |
| Brand | `sakura` (fill only — never text on bg, never white text on it), `sakura-soft` for secondary fills |
| Decks | `sakura`, `deck-lilac`, `deck-lime`, `deck-cobalt`, `deck-tangerine`; text `on-deck`, except cobalt takes `on-deck-cobalt` |
| Success | `deck-lime` — the 覚えていた button and the hero stat |
| Focus | `focus-ring`: 3px solid, 3px offset, on everything focusable |

Deck colours are the same in both themes and keep their own text colour, so a deck looks identical in light and dark. Every text pair in this system is at least 4.5:1 in both themes; tangerine takes ink, not white, for that reason.

## Type

Two families from Google Fonts: **Inter Tight** for interface and numbers, **Noto Sans JP** for Japanese (the `sans` stack falls back to it for kana and kanji automatically). The studied word uses the `jp` stack directly.

- `display` 48px for the one screen title. `title-lg` for deck names and section headings, `title` for level names and meanings, `stat` for numbers (tabular figures).
- `word` 72px on the card (48px past four characters), `reading` and `example` beneath it.
- `body`, `body-sm`, `button`, `label` for everything else.

Tight negative tracking on Latin display sizes; Japanese stays at default tracking.

## Shape, space and depth

- Radii run soft to softer: `radius-sm` 12 (panels, tiles), `radius-md` 16 (levels, answers), `radius-lg` 28 (surfaces), `radius-xl` 36 (deck cards), `radius-pill` (buttons, chips, tab bar).
- A 4px-based scale: `space-4` phone gutter, `space-6` card padding, `space-12` under content so the tab bar never covers it. Content column max 760px.
- Two shadows: `shadow-card` for resting surfaces, `shadow-float` for menus and the tab bar. Surfaces also carry a `line` border so they hold their edge in dark.
- Stacking is the signature: deck cards overlap by `space-6`; the flashcard shows two faded layers behind it.

## Motion

Short and physical: buttons scale to .98 on press (120ms), progress width eases 300ms, the card flip is a 200ms cross-fade. Respect `prefers-reduced-motion` by dropping the scale and fades.

## Iconography

24px line icons, 1.75 stroke, round caps, in `currentColor` — see Assets › Icons and the `Icon` component. Icons sit before the label in buttons and above it in the tab bar. The app icon (Assets › Logos) is the cherry blossom on a sakura tile; there is no wordmark — set "Tango" in `display`.

## Screens, in components

- **Home**: `display` title, `DeckStack`, `TabBar`.
- **Level select**: deck label in `sakura-ink`, `title-lg` heading, `LevelPicker`, primary 学習を始める.
- **Study**: `ProgressBar`, `Flashcard`, `HintPanel`s on demand, `AnswerBar`.
- **Summary**: 学習完了！ in `display`, a `StatTile` grid with the score as hero, primary もう一度 and secondary 別のデッキ.

## Using this system

Components are in `components/bundle.js` as `window.Tango` (React 18 on the page) with styles in `components/bundle.css`, which also loads the two Google Fonts. Tango itself is a Flask app with plain HTML; to adopt the system there, copy `tokens.css` and `bundle.css` into `static/` and use the `tg-` classes directly on the existing markup — the components are a reference for that markup, not a requirement to switch to React.
