# Working on Tango

House rules from the owner. Follow them on every request.

## Every request

- **Update the documentation every time.** Change the docs a request affects as part of that request, without being asked:
  - `README.md` (very short, simple wording)
  - `bicep/ACCOUNTS-SETUP.md` and `bicep/README.md` for anything about Azure or accounts
  - the Tango design system page for anything visual
  - `LEARNINGS.md` when something teaches a lesson worth carrying to the next app (put it in the right section)
- **Show mockups and options before building** anything visual. Wait for a pick.
- **No scrolling on phone screens** (iPhone 393×852 with larger text). Only 記録 (stats) may scroll. The deck page is the one other exception: the page stays fixed and only its word list scrolls inside it.
- **Design:** use the colour names in `tangoapp/static/tango.css`, never raw colour codes. No text below 12px. White text never goes on `sakura-ink`; use `brand-fill`.
- **Don't add properties to `stations.json`.**
- **Interface text goes in both language files.** Never write text directly into a page or script: add a key to `tangoapp/i18n/ja.json` and `tangoapp/i18n/en.json`, then use `{{ t("key") }}` (templates), `t("key")` (scripts) or `t("key")` from `i18n` (Python). English plurals use `"1 word|{n} words"`. Japanese phones get Japanese; everything else gets English. AI hints and explanations, deck content and station names stay Japanese. Check that both languages fit without scrolling.

## Every push

- Push straight to `main` (no branches). Ask before pushing unless the owner says "push".
- **Add an entry to `CHANGELOG.md` in the same push**, at the top: date and title, then **Idea / Asked for / Changed** in a few plain lines.
- Before committing, restore `tangoapp/__pycache__/` and `tangoapp/visits.json` (`git checkout -- …`).
- `bicep/main.bicep`, `bicep/blob.bicep` and `bicep/README.md` use CRLF line endings. Keep them that way.
- Root `*.md` and `*.json` changes don't trigger a deploy. Everything else deploys the app through GitHub Actions.
- Bicep and Azure settings are deployed only by `bicep/setup-accounts.ps1`, which the owner runs. Never deploy `main.bicep` any other way.
