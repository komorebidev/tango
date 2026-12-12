# Handover: continuing Tango in Claude Code

Written 2026-12-11 when work moved from a Claude chat to Claude Code. Read this, then `CLAUDE.md`, then the last few entries of `CHANGELOG.md` and `PROMPTS.md`.

**To start in Claude Code:** open the repo and say *"Read HANDOVER.md and continue."* `CLAUDE.md` (which Claude Code reads by itself) also points here.

## The owner

- Not a programmer. Uses an iPhone. Wants plain, short explanations and no jargon.
- Decides everything visual from mockups. Asks "check, don't touch" when they only want answers.
- Pushes only when they say "push".

## What Tango is

A Japanese vocabulary app: Flask + Jinja + plain JS, on Azure App Service. See `README.md` for features.

| | |
|---|---|
| Repo | `komorebidev/tango`, push straight to `main` |
| App folder | `tangoapp/` (only this folder is deployed) |
| Web app | `tangoapp-d3c0`, resource group `tango-d3c0`, plan `tango-plan-d3c0` (**B1**, Linux) |
| Subscription | `89ca3363-489e-48b8-b449-f61c1069d3c0` |
| Main tenant | `b021614f-bc20-4b53-b919-2a753834fa6f` |
| Sign-in tenant | External ID `tangovocab.onmicrosoft.com` (email code, claims `email` + `given_name`) |
| Data | Cosmos DB for Table (decks, words, users), Blob (progress, visits), Key Vault (secrets) |
| Server | gunicorn, 1 worker, 4 threads (`tangoapp/gunicorn.conf.py`), `alwaysOn: false` |

## How changes go live

- **Code:** push to `main` → GitHub Actions deploys `tangoapp/` (about 3 minutes). Root `*.md` and `*.json` don't deploy.
- **Azure setup (Bicep):** only the owner runs `bicep/setup-accounts.ps1`. Never deploy Bicep any other way.
- Details: `bicep/ACCOUNTS-SETUP.md` ("Two separate deploys").

## Rules that are easy to miss

All are in `CLAUDE.md`. The ones that bit before:

- Every request: update the docs it affects, add a line to `PROMPTS.md`, add lessons to `LEARNINGS.md`.
- Every push: a `CHANGELOG.md` entry (Idea / Asked for / Changed); restore `tangoapp/__pycache__/` and `tangoapp/visits.json` first.
- `bicep/main.bicep`, `bicep/blob.bicep`, `bicep/README.md` (and `bicep/serviceplan.bicep`) are CRLF.
- No scrolling on phones (393×852, larger text) except 記録 and the deck page's list. No text under 12px. Colour names from `tango.css` only.
- All interface text in `tangoapp/i18n/ja.json` + `en.json`. AI hints, deck content and station names stay Japanese.
- Restart the Flask server after editing templates when testing (templates are cached).

## Current state (2026-12-11)

- App code last changed in `80cb6c3` (threads + `LEARNINGS.md`), deployed and working. Later commits are docs and `dev/` only (see `git log`).
- Nothing half-built in the code.

## Waiting on the owner

- **Straight-line navigation (replaces the A/B/C mode-change options, 2026-12-12).** The owner wants every screen to go one step forward or one step back (ホーム → どう練習する？ → lesson → results), and every screen to have a way back to Home. Checked: only the lesson has no way home; its × and the results screen's デッキ一覧 jump to Home and skip a step; the back buttons say デッキ一覧 but go to Home. Options rendered on the real app (`dev/mockups/navprev/`, made by `dev/scripts/navprev.py`):
  - **D:** back (‹) at the top left of every step, a Home icon at the top right in the lesson and on the results screen. Results: 復習 + 「もう一度（同じ設定）」; ‹ どう練習する？ is the way to change the mode.
  - **E:** a step trail at the top (ホーム › 設定 › 練習 › 結果); tap an earlier step to go back. Results: 復習, 「‹ 設定を変える」 + 「もう一度」.
  - **F:** like D, but the tab bar stays visible in the lesson too, so Home is always in the same place.
  - All fit on 393×852 and 375×667 without scrolling. Buttons today: `#exit-session-button`, `#review-button`, `#repeat-level-button`, `#restart-button`, `#back-to-decks` in `tangoapp/templates/index.html`. New labels need keys in both language files.

## Ideas parked (not asked to build)

- **Always On** (free on B1): biggest speed win; owner hasn't asked for it.
- **Pictures in hints:** emoji in the hint text + a live Wikipedia picture lookup, nothing stored. Owner doesn't want to keep or maintain pictures.
- **Free tier:** asked for, then cancelled. If it comes back: the command is in `bicep/README.md`; `serviceplan.bicep` still says B1, so the setup script switches back.
- **Sign-in with a client secret** (future work in `bicep/ACCOUNTS-SETUP.md`).
- **Language from the `xms_pl` claim:** parked; the UI already follows the phone's language.

## Tools and tips

- **Azure MCP server** works for read-only checks (metrics, deploys, settings). Pass `tenant: b021614f-bc20-4b53-b919-2a753834fa6f` on every call, or it signs in to the wrong tenant. It can't read process-level diagnostics or change the plan size.
- **Design system:** the "Tango design system" page in the owner's Claude artifacts (tokens, patterns, components). Update it for anything visual. Claude Code may not be able to reach it; if not, tell the owner what changed so they can update it.
- **Tests:** in `dev/scripts/` (see `dev/README.md`). Start a test server with `python dev/scripts/serve.py` (port 5055, no accounts) or `python dev/scripts/serve_acct.py 5071 owner@example.com` (accounts). The Playwright suites still have the old workspace's Chrome path and `/tmp/preview/` screenshot folder; adjust before running.
- **Skill:** `app-build-learnings` (Tango's lessons for new apps) is in `dev/skills/app-build-learnings/SKILL.md`. To use it in Claude Code everywhere, copy that folder to `~/.claude/skills/`.

## Where everything from the chat went

Nothing from the chat workspace is left behind:

| What | Where now |
|---|---|
| App code, docs, Bicep | repo (as before) |
| Every prompt and what was done | `PROMPTS.md` |
| Lessons for future apps | `LEARNINGS.md`, and as a skill in `dev/skills/` |
| Test servers, test suites, one-off helper scripts | `dev/scripts/` |
| Test accounts and import files | `dev/test-data/` |
| Every mockup and screenshot shown to the owner (incl. the change-mode options) | `dev/mockups/` |
| Language-file builder | `dev/i18n-builder/` (the JSON files in `tangoapp/i18n/` are now the source) |
| Station and line data builders | `dev/stations-builder/` |
| Design system and canvas source copies | `dev/design-system/` (the live one is the "Tango design system" artifact in Claude) |
| Sound design page | `dev/sounds/` |

Left out on purpose: server logs and automatic screenshot output from test runs (they're recreated by running the tests).

## Every repo: prompt log

The owner wants this in **every** repo, not just Tango: a `PROMPTS.md` with one line per prompt (`date · what was asked → what Claude did`), added in the same turn, committed with the next push. To apply it everywhere in Claude Code, put this in `~/.claude/CLAUDE.md` (the user-level file Claude Code reads for every project):

```markdown
## Where everything from the chat went

Nothing from the chat workspace is left behind:

| What | Where now |
|---|---|
| App code, docs, Bicep | repo (as before) |
| Every prompt and what was done | `PROMPTS.md` |
| Lessons for future apps | `LEARNINGS.md`, and as a skill in `dev/skills/` |
| Test servers, test suites, one-off helper scripts | `dev/scripts/` |
| Test accounts and import files | `dev/test-data/` |
| Every mockup and screenshot shown to the owner (incl. the change-mode options) | `dev/mockups/` |
| Language-file builder | `dev/i18n-builder/` (the JSON files in `tangoapp/i18n/` are now the source) |
| Station and line data builders | `dev/stations-builder/` |
| Design system and canvas source copies | `dev/design-system/` (the live one is the "Tango design system" artifact in Claude) |
| Sound design page | `dev/sounds/` |

Left out on purpose: server logs and automatic screenshot output from test runs (they're recreated by running the tests).

## Every repo: prompt log
- Keep a `PROMPTS.md` at the repo root (create it if missing).
- After every prompt, add one line under today's date: `what was asked → what Claude did`. Questions count ("→ explained …"); if nothing changed, say so.
- Commit it with the next push. Keep it short and plain.
```
