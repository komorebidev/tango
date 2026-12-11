# Patterns

Parts of the live app (`tangoapp/static/tango.css` and the page templates) that are not bundle components. Same tokens and rules as everywhere else: no raw hex, nothing below 12px, each phone screen fits without scrolling.

## Reading field

The answer for the 読み (reading) and 意味→読み modes. **One plain text field on a notebook line**, so the Japanese keyboard's conversion and delete work normally. It replaced the one-box-per-character tiles, which broke while the keyboard was still converting.

- Label 読みをひらがなで in `label`, centred above.
- The field has no box, just a 2px `line` underline. The text is in `answer` (26px Noto Sans JP), left-aligned, with a `sakura-ink` caret. While focused the line turns `sakura`. The placeholder is タップして入力.
- Under the line on the left is a `caption` counter: `3 文字` before typing, then `2 / 3 文字`. It turns `miss-ink` when you type more characters than the answer has.
- On the right is a 44px round ⏎ button: `surface` with a `line` border, then `brand-fill` with a soft pulse once enough characters are typed. ⏎ or the keyboard's 改行 checks early. A correct answer is checked automatically.
- **Correct:** the line turns `ok` and the text pops.
- **Wrong:** the line turns `miss` and the field shakes. Wrong characters turn `miss-ink` with a 3px `miss` underline, so colour is never the only signal. The status line below says おしい！ 正しくは「…」.

## Splash

Shown once per visit, then fades after 1.5s, or straight away when tapped. Full-screen `brand-fill` with `on-brand-fill` text: 単 / 語 in 128px Noto Sans JP 900, たんご spaced underneath, and "Tango" near the bottom. When the account has a first name (the `given_name` claim from External ID), the top line says おはよう (4:00–10:59), こんにちは (11:00–17:59) or こんばんは, followed by 〇〇さん. Long names are cut short with an ellipsis.

## Missed-word card

Opens after もう一回. It shows the word, reading and meaning, with a countdown ring, then fades away after the time set in 設定 (4, 6 or 8 seconds; 4 by default). Tapping it stops the countdown. Swipe up or down to continue, with arrows showing the direction.

## Reading flash

After a correct answer, the reading flashes briefly in `ok-ink` (22px Noto Sans JP 700, wide tracking) over the card. It never blocks input.

## Study setup

Numbered steps: **1** mode, **2** word count. The step numbers are 22px `brand-fill` circles with `on-brand-fill` numbers. The big primary 学習を始める stays disabled-looking until both steps are chosen. おまかせ (random mode and count) is a separate button at the bottom.

## Deck ⋯ menu and sheets

With accounts on, each deck card has a 36px ⋯ button (a translucent white disc, or a stronger one on `deck-cocoa`). It opens a bottom **sheet**: a `surface` panel with a grab handle, a 19px heading and menu rows.

- **Menu row:** 56px tall, a 34px `sakura-soft` icon tile, a 15px label and an optional `caption` note.
- **Destructive row:** `miss-ink` text on a `tint-missing` icon tile.
- **Switch** (路線モード): 48×28, `line` when off and `ok` when on.
- **Colour picker:** four 40px deck-colour circles. The selected one gets a `surface` + `ink` double ring.
- **Import preview:** count pills in `tint-changed`, `tint-added`, `tint-missing` and `surface-sunken`. Changed words show the old value struck through in `ink-muted` and the new one in `ok-ink`.

## Dialog and toast

- **Dialog:** centred on `surface` with `radius-lg` and `shadow-float`. Full-width 50px buttons. The final destructive action is the `danger` button (削除する, バックアップして削除).
- **Toast:** at the top, an `inverse` pill with `on-inverse` text, and an optional underlined action such as 元に戻す.

## 設定 (settings)

An account card (email, sync status, ログアウト), then cards of rows with segmented controls such as the missed-word time. アカウントを削除 is a `miss-ink` text link that opens a dialog, where you have to type 削除 before it continues. The whole page fits without scrolling. On short phones, card subtitles hide and the delete link moves into the header row.

## Login

Uses the same ground as the app: the app icon, Tango in `display`, one primary メールでログイン button, and a line about email codes. Not invited shows まだ招待されていません with the email that was used.
