"""Interface language: Japanese or English, picked from the device language.

The strings live in i18n/en.json and i18n/ja.json (same keys). Pages use {{ t("key") }}, scripts use
window.t("key"), and both read the same files. Any language other than Japanese gets English.
AI hints and explanations are not interface text: they stay in Japanese for everyone.
"""
import json
import re
from pathlib import Path

from flask import g, has_request_context, request

LANGUAGES = ("en", "ja")
FALLBACK = "en"
_DIR = Path(__file__).resolve().parent / "i18n"
STRINGS = {lang: json.loads((_DIR / f"{lang}.json").read_text(encoding="utf-8")) for lang in LANGUAGES}


def current_lang():
    if not has_request_context():
        return FALLBACK
    if "tango_lang" not in g:
        g.tango_lang = request.accept_languages.best_match(["ja", "en"], default=FALLBACK) or FALLBACK
    return g.tango_lang


def t(key, lang=None, **values):
    lang = lang or current_lang()
    text = STRINGS.get(lang, {}).get(key)
    if text is None:
        text = STRINGS[FALLBACK].get(key, key)
    if "|" in text and "n" in values:
        text = text.split("|")[0 if str(values["n"]) == "1" else 1]
    if values:
        text = re.sub(r"\{(\w+)\}", lambda m: str(values.get(m.group(1), m.group(0))), text)
    return text


def init_app(app):
    app.jinja_env.globals["t"] = t

    @app.context_processor
    def i18n_context():
        lang = current_lang()
        return {"lang": lang, "i18n_strings": STRINGS[lang]}

    @app.after_request
    def vary_on_language(response):
        if response.mimetype == "text/html":
            response.vary.add("Accept-Language")
        return response
