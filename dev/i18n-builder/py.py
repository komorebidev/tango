import sys; sys.path.insert(0,'/home/claude/i18nwork')
from kit import *
T='/home/claude/tango/tangoapp/'
e=Ed(T+'app.py'); r=e.r
r('from flask import Flask, jsonify, render_template, request, send_from_directory','from flask import Flask, jsonify, render_template, request, send_from_directory\nfrom i18n import t, current_lang')
r('return jsonify({"error": "デッキが見つかりません。"}), 404','return jsonify({"error": t("err.deckNotFound")}), 404'); add('err.deckNotFound','デッキが見つかりません。',"Deck not found.")
r('''    return (
        f'「{existing.get("word", fallback_word)}」はすでに「{DECK_NAMES[deck]}」に登録されています'
        + (f"（{details}）" if details else "")
        + "。"
    )''','''    return t("add.existsIn", word=existing.get("word", fallback_word), deck=DECK_NAMES[deck]) + (f" ({details})" if details else "")''')
r('''    return (f'「{existing.get("word", fallback_word)}」はすでに「{deck["name"]}」に登録されています'
            + (f"（{details}）" if details else "") + "。")''','''    return t("add.existsIn", word=existing.get("word", fallback_word), deck=deck["name"]) + (f" ({details})" if details else "")''')
add('add.existsIn','「{word}」はすでに「{deck}」に登録されています。','“{word}” is already in “{deck}”.')
r('return jsonify({"error": "検索する単語を入力してください。"}), 400','return jsonify({"error": t("search.enterWord")}), 400'); add('search.enterWord','検索する単語を入力してください。','Type a word to search.')
r('"error": "My vocabularyを確認できませんでした。データベースへの接続を確認して、もう一度お試しください。",','"error": t("search.dbFailed"),'); add('search.dbFailed','My vocabularyを確認できませんでした。データベースへの接続を確認して、もう一度お試しください。',"Couldn't check your words. Check the connection and try again.")
r('"error": "Jishoへの接続がタイムアウトしました。",','"error": t("search.jishoTimeout"),'); add('search.jishoTimeout','Jishoへの接続がタイムアウトしました。','Jisho took too long to answer.')
r('"error": f"Jishoを検索できませんでした: {exc}",','"error": t("search.jishoError", detail=exc),'); add('search.jishoError','Jishoを検索できませんでした: {detail}',"Couldn't search Jisho: {detail}")
r('error="解説を生成できませんでした。設定・接続を確認して再試行してください。", finished_at=time.time())','error=t("ai.explainFailedServer", lang=data.get("_lang")), finished_at=time.time())'); add('ai.explainFailedServer','解説を生成できませんでした。設定・接続を確認して再試行してください。',"Couldn't generate an explanation. Check the settings and connection, then try again.")
r('    threading.Thread(target=_run_tutor_job, args=(job_id, data), daemon=True).start()','    data = dict(data, _lang=current_lang())\n    threading.Thread(target=_run_tutor_job, args=(job_id, data), daemon=True).start()')
r('return jsonify({"error": "保存先のデッキが見つかりません。"}), 404','return jsonify({"error": t("err.saveDeckNotFound")}), 404'); add('err.saveDeckNotFound','保存先のデッキが見つかりません。',"The deck to save to wasn't found.")
e.save()
e=Ed(T+'accounts.py'); r=e.r
r('import hashlib','import hashlib\nfrom i18n import t')
r('return jsonify({"error": "ログインしてください。", "login": "/login"}), 401','return jsonify({"error": t("auth.signIn"), "login": "/login"}), 401'); add('auth.signIn','ログインしてください。','Please sign in.')
r('return jsonify({"error": "このアカウントは招待されていません。"}), 403','return jsonify({"error": t("auth.notInvited")}), 403',count=0); add('auth.notInvited','このアカウントは招待されていません。',"This account hasn't been invited.")
r('raise ValueError(f"デッキは{MAX_DECKS}個までです。")','raise ValueError(t("deck.max", n=MAX_DECKS))'); add('deck.max','デッキは{n}個までです。','You can have up to {n} decks.')
r('"name": name.strip()[:40] or "新しいデッキ",','"name": name.strip()[:40] or t("deck.new"),')
r('return [], ["ファイルの中身は単語のリスト（[ ... ]）である必要があります。"]','return [], [t("json.mustList")]'); add('json.mustList','ファイルの中身は単語のリスト（[ ... ]）である必要があります。','The file must contain a list of words ([ ... ]).')
r('return [], [f"単語は{MAX_IMPORT_WORDS}語までです（このファイルは{len(raw)}語）。"]','return [], [t("json.tooMany", max=MAX_IMPORT_WORDS, n=len(raw))]'); add('json.tooMany','単語は{max}語までです（このファイルは{n}語）。','Up to {max} words (this file has {n}).')
r('problems.append(f"{index}番目：単語のデータ（{{ ... }}）ではありません。")','problems.append(t("json.notEntry", i=index))'); add('json.notEntry','{i}番目：単語のデータ（{ ... }）ではありません。',"#{i}: not a word entry ({ ... }).")
r('''problems.append(f"{index}番目{('（' + str(label) + '）') if label else ''}：{'・'.join(missing)} がありません。")''','''problems.append(t("json.missing", i=index, label=(f" ({label})" if label else ""), fields=", ".join(missing)))'''); add('json.missing','{i}番目{label}：{fields} がありません。','#{i}{label}: missing {fields}.')
r('''problems.append(f"{index}番目：「{entry['word']}」が{seen[key]}番目と重複しています。")''','''problems.append(t("json.duplicate", i=index, word=entry['word'], other=seen[key]))'''); add('json.duplicate','{i}番目：「{word}」が{other}番目と重複しています。','#{i}: “{word}” duplicates #{other}.')
r('return jsonify({"error": "ログインしてください。"}), 401','return jsonify({"error": t("auth.signIn")}), 401')
r('return None, (jsonify({"error": "デッキが見つかりません。"}), 404)','return None, (jsonify({"error": t("err.deckNotFound")}), 404)')
r('return jsonify({"error": "名前を入れてください。"}), 400','return jsonify({"error": t("deck.needName")}), 400',count=0)
r('return jsonify({"error": "ファイルに問題があります。", "problems": problems[:50]}), 400','return jsonify({"error": t("json.problems"), "problems": problems[:50]}), 400',count=0)
r('return jsonify({"error": "ファイルに問題があります。何も変更していません。", "problems": problems[:50],','return jsonify({"error": t("json.problems") + " " + t("json.nothingChanged"), "problems": problems[:50],')
r('return jsonify({"error": "元に戻せる変更がありません。"}), 404','return jsonify({"error": t("import.nothingToUndo")}), 404'); add('import.nothingToUndo','元に戻せる変更がありません。','Nothing to undo.')
r('return jsonify({"error": "記録が大きすぎます。"}), 413','return jsonify({"error": t("sync.tooBig")}), 413'); add('sync.tooBig','記録が大きすぎます。','The progress data is too large.')
r('if data.get("confirm") != "削除":\n        return jsonify({"error": "確認の文字が違います。"}), 400','if data.get("confirm") not in ("削除", "DELETE"):\n        return jsonify({"error": t("settings.confirmWrong")}), 400'); add('settings.confirmWrong','確認の文字が違います。',"The confirmation word doesn't match.")
e.save()
# reading.html: show local stage labels
e=Ed(T+'templates/reading.html')
e.r("job.stage_label,","((readingStages.find(([key])=>key===job.stage)||[])[1]||job.stage_label),")
e.save()
