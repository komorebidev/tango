# Tango

Japanese vocabulary flashcards built with Flask, vanilla JavaScript, Cloudflare Workers AI, Jisho, GitHub-hosted JSON, and Azure App Service.

## Features

### Study decks

Choose one of four session sizes; each deck keeps its own shuffled rotation in browser storage.

- **My vocabulary** — `db.json` (the editable deck).
- **Common** — `common.json` (read-only).
- **School** — `school.json` (read-only).
- **Stations** — `stations.json` (read-only; Tokyo 23-ward stations and the Den-en-toshi Line).
- Four study levels: **10, 20, 40, or 80 words**.
- Cards reveal reading, meaning, and example; answer by button, keyboard arrow, tap, or swipe.
- Missed words repeat in review rounds; completed-session count increments only when a session is completed, not when ended early.
- During study, the compact controls provide **終了**, **＋ 単語を追加**, and **🔎 単語を検索**.

### AI study tools

AI work is requested only when the learner clicks a relevant button; progress displays actual request stages and elapsed time.

- **AI tutor:** creates an explanation for the current card; Markdown is rendered with Marked and sanitized with DOMPurify.
- **Example hint:** creates a Japanese example sentence on demand; its English translation is revealed separately.
- Tutor explanations and generated hints are not written to the vocabulary JSON files.

### Add vocabulary

Create an AI draft, check Jisho data, edit the fields, and explicitly save the entry.

- AI generates word, reading, meaning, example, and translation with progress tracking.
- Jisho results can supply the preferred reading and meaning; Jisho lookup is used on the Add Vocabulary flow, not to overwrite readings during normal flashcard review.
- When the input cannot be identified confidently, AI can suggest up to three likely alternatives.
- Generate or enrich an example sentence and English translation on demand.
- Duplicate words are rejected; saved entries are sorted by reading, then word.

### Vocabulary search

The separate **🔎 単語を検索** page checks the main deck first, then Jisho, and only offers AI lookup when Jisho has no usable result or fails.

- Select a database or Jisho result, generate an example with AI, then send the draft to Add Vocabulary for review.
- Searching does not save anything by itself; saving still writes only to `db.json`.

## Data format

Each vocabulary file is a JSON array of entries using the same basic fields.

```json
{
  "word": "意思表示",
  "reading": "いしひょうじ",
  "meaning": "showing intent",
  "example": "彼は意思表示をした。",
  "translation": "He expressed his intention."
}
```

- `db.json` is the main writable deck; `common.json`, `school.json`, and `stations.json` are read-only in the app.
- The study page also reads legacy `example_japanese` and `example_english` fields.
- AI jobs and browser shuffle state are temporary/client-side state; tutor output is not persisted.

## Project layout

Run the app from the project root so the JSON paths and templates resolve correctly.

```text
.
├── app.py
├── cloudflare_ai.py
├── db.json
├── common.json
├── school.json
├── stations.json
├── visits.json                 # local session counter; created as needed
└── templates/
    ├── index.html
    ├── add_vocabulary.html
    └── vocabulary_search.html
```

## Development and deployment

Use the same `app.py`, helper module, and templates together so frontend requests match the backend routes.

```bash
python -m pip install Flask requests azure-core azure-identity azure-storage-blob gunicorn
python app.py
```

- Local app: `http://127.0.0.1:5000/`.
- Add page: `/add-vocabulary`.
- Search page: `/vocabulary-search` (the older `/jisho-search` URL remains an alias).
- Production Linux App Service starts the Flask app with Gunicorn; keep secrets in App Service settings, not source control.

## Configuration

GitHub-backed JSON and Azure Blob counter storage are optional; without them, local JSON files are used for development.

| Setting | Purpose |
|---|---|
| `CLOUDFLARE_ACCOUNT_ID` | Cloudflare account for Workers AI. |
| `CLOUDFLARE_API_TOKEN` | Workers AI API token. |
| `CLOUDFLARE_AI_CONNECT_TIMEOUT` / `CLOUDFLARE_AI_READ_TIMEOUT` | Optional AI request timeouts (defaults: 10 / 75 seconds). |
| `GITHUB_TOKEN` | GitHub Contents API access token. |
| `GITHUB_REPOSITORY` | Repository in `owner/repo` format. |
| `GITHUB_BRANCH` | Branch for JSON files (default: `main`). |
| `GITHUB_DB_PATH` | Main deck path (default: `db.json`). |
| `GITHUB_COMMON_DB_PATH` / `GITHUB_SCHOOL_DB_PATH` / `GITHUB_STATIONS_DB_PATH` | Optional paths for read-only decks. |
| `AZURE_STORAGE_ACCOUNT_URL` | Enables Blob-backed session counter when used with the container setting. |
| `AZURE_STORAGE_CONTAINER_NAME` | Existing container for `visits.json`; app identity needs Blob read/write access. |

## Main API routes

The browser uses these Flask routes for decks, search, progress-tracked AI jobs, and saving.

- `GET /api/vocabulary?deck=main|common|school|stations` — load a deck.
- `POST /api/vocabulary/search` — check `db.json`, then Jisho.
- `POST /api/vocabulary/jisho` — Jisho lookup; `POST /api/vocabulary/save` — save to main deck.
- `POST /api/vocabulary/generate/start`, `/api/vocabulary/suggest/start`, `/api/vocabulary/enrich-example/start`, `/api/vocabulary/hint/start` — start Add Vocabulary AI jobs.
- `POST /api/vocabulary/explain` and `GET /api/vocabulary/explain/<job_id>` — tutor job and status.
- `GET /api/vocabulary/ai-jobs/<job_id>` — poll Add Vocabulary AI job status.
- `POST /api/study-session/complete` — increment completed sessions; `GET /api/health` — health check.

## Safety and troubleshooting

Back up the current files and JSON decks before deployment; test each deck, search, AI actions, and saving after updates.

- If AI fails, check Cloudflare credentials, model availability, timeouts, and App Service logs.
- If GitHub reads or saves fail, check token permissions, repository, branch, and JSON paths.
- If alternative decks fail to load, confirm their JSON files exist at the configured paths and contain arrays.
- Tutor Markdown depends on browser access to the pinned Marked and DOMPurify scripts on jsDelivr.
- The app code does not add authentication by itself; secure the app and API if it should not be publicly accessible.