# Tango

A private Japanese vocabulary flashcard app built with Flask, vanilla JavaScript, Cloudflare Workers AI, and Jisho.

## Features

Tango combines focused study sessions, on-demand AI explanations, and a reviewable workflow for adding vocabulary.

### Flashcard study

- Four session sizes: **10, 20, 40, or 80 words**.
- Randomized sessions use a browser `localStorage` shuffle bag to reduce repeats before the current word pool cycles.
- Tap/click a card to reveal the reading, meaning, and example; answer with buttons, left/right arrow keys, or horizontal swipe.
- Missed words enter review rounds until the current review round has no misses.
- The completion summary shows first-round accuracy, words corrected during review, and completed rounds.
- The “unique vocabulary studied” statistic has been removed; the separate completed-session counter remains.

### AI tutor

The Help button requests a live explanation for the current vocabulary card; explanations are not written to `db.json`.

- Shows request lifecycle stages and elapsed time rather than invented percentages.
- Displays headings, bold text, lists, and other Markdown using Marked, with generated HTML sanitized by DOMPurify.
- Marked and DOMPurify are loaded from jsDelivr, so formatted output requires browser access to that CDN.

### Add Vocabulary

The Add Vocabulary page builds an editable AI draft and lets you verify it before saving.

- Generates `word`, `reading`, `meaning`, `example`, and `translation` with Cloudflare Workers AI.
- Shows actual request stages and elapsed time for AI vocabulary generation and example/translation generation.
- Searches Jisho and lets you choose a result or copy its reading and/or meaning into the draft without overwriting the other fields.
- Can generate an example sentence and English translation based on a selected Jisho result.
- Shows raw AI output for troubleshooting; changes are only saved after you submit the form.
- Prevents adding a duplicate word and sorts saved entries by reading, then word.

### Vocabulary data

The database remains a JSON array and is not changed by tutor requests.

Each entry should use these fields:

```json
{
  "word": "意思表示",
  "reading": "いしひょうじ",
  "meaning": "showing intent",
  "example": "彼は意思表示をした。",
  "translation": "He expressed his intention."
}
```

- Local development reads and writes the project-root `db.json` when GitHub storage is not configured.
- When GitHub settings are configured, the app reads and updates the selected JSON file through the GitHub Contents API.
- The app can read older card fields `example_japanese` and `example_english` on the study page, but newly saved entries use `example` and `translation`.

### Session counter

The counter records completed study sessions, not the number of unique words learned.

- Locally, the count is stored in `visits.json`.
- When Azure Blob settings are present, the count is stored in a `visits.json` blob and uses `DefaultAzureCredential` for authentication.

## Project files

Keep the Flask entry point, AI helper, templates, and vocabulary JSON at the paths shown below.

```text
.
├── app.py
├── cloudflare_ai.py
├── db.json
├── visits.json                 # created locally as needed
└── templates/
    ├── index.html
    └── add_vocabulary.html
```

## Requirements

Use Python 3.10 or later and install the packages imported by the app.

```bash
python -m pip install Flask requests azure-core azure-identity azure-storage-blob
```

## Configuration

Set the environment variables for the services you use; never commit API tokens to the repository.

| Variable                        | Required            | Purpose                                                                                                  |
| ------------------------------- | ------------------- | -------------------------------------------------------------------------------------------------------- |
| `CLOUDFLARE_ACCOUNT_ID`         | Yes for AI features | Cloudflare account ID used by Workers AI.                                                                |
| `CLOUDFLARE_API_TOKEN`          | Yes for AI features | API token authorized to call Workers AI.                                                                 |
| `CLOUDFLARE_AI_CONNECT_TIMEOUT` | No                  | Connection timeout in seconds; defaults to `10`.                                                         |
| `CLOUDFLARE_AI_READ_TIMEOUT`    | No                  | AI response read timeout in seconds; defaults to `75`.                                                   |
| `GITHUB_TOKEN`                  | Optional            | Token with access to read and update the vocabulary file.                                                |
| `GITHUB_REPOSITORY`             | Optional            | Repository in `owner/repo` form; enables GitHub-backed vocabulary storage when used with `GITHUB_TOKEN`. |
| `GITHUB_BRANCH`                 | No                  | Branch used for the vocabulary file; defaults to `main`.                                                 |
| `GITHUB_DB_PATH`                | No                  | Path to the vocabulary JSON file in the repository; defaults to `db.json`.                               |
| `AZURE_STORAGE_ACCOUNT_URL`     | Optional            | Azure Storage account URL; enables Blob-backed session counter when used with the container setting.     |
| `AZURE_STORAGE_CONTAINER_NAME`  | Optional            | Existing Blob container for `visits.json`; the app identity needs blob read/write access.                |

If both GitHub settings are not configured, vocabulary is stored in the local `db.json`; if Azure Blob settings are absent, the counter uses local `visits.json`.

## Run locally

Run the app from the project root so that `db.json` and the `templates/` directory are found.

```bash
python app.py
```

Open `http://127.0.0.1:5000/` for study and `http://127.0.0.1:5000/add-vocabulary` to add an entry.

## API endpoints

These endpoints serve the browser pages and their AI, dictionary, and save requests.

| Method | Endpoint                               | Purpose                                                         |
| ------ | -------------------------------------- | --------------------------------------------------------------- |
| `GET`  | `/api/vocabulary`                      | Load the vocabulary list.                                       |
| `POST` | `/api/study-session/complete`          | Increment the completed-session counter.                        |
| `POST` | `/api/vocabulary/explain`              | Start an asynchronous tutor explanation job.                    |
| `GET`  | `/api/vocabulary/explain/<job_id>`     | Poll tutor job status and retrieve the explanation.             |
| `POST` | `/api/vocabulary/generate/start`       | Start progress-tracked AI vocabulary generation.                |
| `POST` | `/api/vocabulary/enrich-example/start` | Start progress-tracked example and translation generation.      |
| `GET`  | `/api/vocabulary/ai-jobs/<job_id>`     | Poll Add Vocabulary AI job status.                              |
| `POST` | `/api/vocabulary/generate`             | Backward-compatible synchronous vocabulary generation endpoint. |
| `POST` | `/api/vocabulary/enrich-example`       | Backward-compatible synchronous example generation endpoint.    |
| `POST` | `/api/vocabulary/jisho`                | Search Jisho.                                                   |
| `POST` | `/api/vocabulary/save`                 | Validate and save an entry.                                     |
| `GET`  | `/api/health`                          | Return a simple health status.                                  |
| `GET`  | `/api/stats`                           | Return the current vocabulary count.                            |

AI job status is held in process memory for a short time; this state is temporary and is not persisted to `db.json`.

## Deployment notes

Deploy `app.py`, `cloudflare_ai.py`, `templates/index.html`, and `templates/add_vocabulary.html` together so their routes and response formats match.

- Configure the Cloudflare environment variables in the hosting service before using AI features.
- For GitHub-backed storage, grant the token permission to read and update repository contents and set `GITHUB_DB_PATH` to the correct file.
- For Azure Blob counter storage, enable the app's managed identity and grant it the required Blob data permissions on the target container.
- The Markdown renderer depends on Marked and DOMPurify from a CDN; without those scripts, tutor output falls back to plain text.
- Back up the existing files and `db.json` before deployment, then test vocabulary generation, Jisho selection, save, a complete study session, and tutor output.

## Troubleshooting

Use the browser status messages and application logs to find the failing stage before changing working code.

- **AI request fails:** check Cloudflare account/token settings, token permissions, timeout logs, and provider errors.
- **Tutor stays in progress:** inspect the app logs and ensure the deployed `app.py` includes both tutor routes.
- **Add Vocabulary progress fails:** ensure the deployed page uses the `/start` endpoints and the app provides the matching AI job status endpoint.
- **Jisho search fails:** check outbound connectivity to `jisho.org` and try the search again.
- **Save fails:** verify the local `db.json` is writable or that the GitHub token, repository, branch, and path are correct.
- **Tutor Markdown appears as plain text:** check that the browser can load both jsDelivr scripts and that no content-security policy blocks them.

## Data and security

AI explanations and transient progress are not saved in the vocabulary JSON; only an explicitly saved vocabulary entry changes the database.

Keep `CLOUDFLARE_API_TOKEN` and `GITHUB_TOKEN` in environment settings or a secret store, not in source control. The application code shown here does not add authentication to the pages or API routes by itself.