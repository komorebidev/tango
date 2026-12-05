# Tango | 単語

A Japanese vocabulary study app built with **Python, Flask, and AI**, designed to help learners memorize vocabulary, practice reading comprehension, and discover new Japanese words.

## Features

- **Flashcards** — Study randomized vocabulary with multiple session sizes, progress tracking, and missed-word reviews.
- **JLPT Reading Practice** — Generate N3–N1 Japanese reading passages using vocabulary from your database.
- **AI Vocabulary Assistance** — Generate example sentences, translations, and vocabulary explanations.
- **Vocabulary Search** — Search your database by Japanese word, reading, or English meaning, with Jisho integration.
- **Vocabulary Discovery** — Select unfamiliar words from generated reading passages and add them to your database.
- **Multiple Decks** — My vocabulary, Common, School, and 駅名 (all Tokyo Metro and Toei subway stations).
- **Type the Reading** — Type the kana for each card and tap ⏎ (or 改行) to check. Or just swipe: right = remembered, left = again (the answer shows above the next card as さっきの単語; tap it for more).
- **Study Modes** — 読み (kanji → type the reading), 意味から (English → type the reading), 漢字 (reading → pick the kanji from 4 words in the same deck), or ランダム (picks one with a card-shuffle animation).
- **Short-term Repetition** — A missed card comes back 3–5 cards later until you get it right.
- **Stats, Streaks and 苦手** — A 記録 page with your streak, this week's accuracy, study days and learned words. Words you keep missing collect in a 苦手 deck. All of this is stored only on your device (no server); back it up from the 記録 page.
- **Offline** — Works without a connection on decks you've opened before. AI, search and adding words need the internet.
- **Audio** — Hear the word and example sentence with the phone's built-in Japanese voice.
- **No Duplicates** — A word already in any deck can't be added again.
- **Sakura Soft UI** — Responsive, mobile-friendly interface with a splash screen and light/dark mode.

## AI Integration

Tango uses two AI providers:

- **Cloudflare Workers AI (Qwen)** — Primary provider for vocabulary assistance.
- **Azure OpenAI (GPT-5 mini)** — Primary provider for reading passages and fallback for vocabulary AI requests.

Azure authentication uses Microsoft Entra managed identity.

## Technology Stack

- **Backend:** Python, Flask
- **Frontend:** HTML, CSS, JavaScript
- **Hosting:** Azure App Service
- **Infrastructure:** Azure Bicep
- **Vocabulary Storage:** JSON files synchronized with GitHub
- **AI:** Cloudflare Workers AI, Azure OpenAI
- **Dictionary:** Jisho

## How It Works

1. Add Japanese vocabulary manually, through Jisho, or with AI assistance.
2. Study randomized flashcards and repeat missed words until remembered.
3. Generate Japanese reading passages based on your vocabulary.
4. Identify unfamiliar expressions and add them to your collection.
5. Continue studying with new randomized sessions.

## Design

Colors, fonts and shared components live in `tangoapp/static/tango.css`.

## Deployment

Every push to `main` deploys to Azure automatically (`.github/workflows/deploy.yml`). Changes to only `.json` or `.md` files don't trigger a deploy.

To set up the same for another Flask app, run `setup-github-deploy.ps1` once.

## License

Personal learning project.
