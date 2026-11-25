# Tango | 単語

A Japanese vocabulary study app built with **Python, Flask, and AI**, designed to help learners memorize vocabulary, practice reading comprehension, and discover new Japanese words.

## Features

- **Flashcards** — Study randomized vocabulary with multiple session sizes, progress tracking, and missed-word reviews.
- **JLPT Reading Practice** — Generate N3–N1 Japanese reading passages using vocabulary from your database.
- **AI Vocabulary Assistance** — Generate example sentences, translations, and vocabulary explanations.
- **Vocabulary Search** — Search your database by Japanese word, reading, or English meaning, with Jisho integration.
- **Vocabulary Discovery** — Select unfamiliar words from generated reading passages and add them to your database.
- **Multiple Decks** — Switch between personal vocabulary and additional study decks.
- **Sakura Soft UI** — Responsive, mobile-friendly interface with adjustable reading text size.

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
## License

Personal learning project.
