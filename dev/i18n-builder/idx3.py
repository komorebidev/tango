import sys; sys.path.insert(0,'/home/claude/i18nwork')
from kit import *
e=Ed('/home/claude/tango/tangoapp/templates/index.html')
r=e.r
r('''                const word = hour >= 4 && hour < 11 ? "おはよう" : hour >= 11 && hour < 18 ? "こんにちは" : "こんばんは";
                greet.textContent = word + "、" + greet.dataset.name + "さん";''','''                const key = hour >= 4 && hour < 11 ? "splash.morning" : hour >= 11 && hour < 18 ? "splash.afternoon" : "splash.evening";
                greet.textContent = t(key, { name: greet.dataset.name });''')
add('splash.morning','おはよう、{name}さん','Good morning, {name}'); add('splash.afternoon','こんにちは、{name}さん','Hello, {name}'); add('splash.evening','こんばんは、{name}さん','Good evening, {name}')
# AI progress stages: UI
for k,ja,en in [('ai.stage.sending','ヒントのリクエストを送信','Sending the request'),('ai.stage.accepted','サーバーでリクエストを受付','Server accepted the request'),('ai.stage.inference','AIが例文を生成中','AI is writing an example'),('ai.stage.response','AI応答を受信','Got the AI reply'),('ai.stage.completed','例文ヒントを表示','Showing the hint')]:
    add(k,ja,en)
r('''            ["sending", "ヒントのリクエストを送信"],
            ["accepted", "サーバーでリクエストを受付"],
            ["inference", "AIが例文を生成中"],
            ["response_received", "AI応答を受信"],
            ["completed", "例文ヒントを表示"]''','''            ["sending", t("ai.stage.sending")],
            ["accepted", t("ai.stage.accepted")],
            ["inference", t("ai.stage.inference")],
            ["response_received", t("ai.stage.response")],
            ["completed", t("ai.stage.completed")]''')
for k,ja,en in [('ai.estage.sending','解説リクエストを送信','Sending the request'),('ai.estage.inference','AI推論を実行中','AI is thinking'),('ai.estage.completed','解説を画面に表示','Showing the explanation')]: add(k,ja,en)
r('''            ["sending", "解説リクエストを送信"],
            ["accepted", "サーバーでリクエストを受付"],
            ["inference", "AI推論を実行中"],
            ["response_received", "AI応答を受信"],
            ["completed", "解説を画面に表示"]''','''            ["sending", t("ai.estage.sending")],
            ["accepted", t("ai.stage.accepted")],
            ["inference", t("ai.estage.inference")],
            ["response_received", t("ai.stage.response")],
            ["completed", t("ai.estage.completed")]''')
r('|| "<p>解説が空でした。</p>";','|| `<p>${t("ai.empty")}</p>`;',count=0); add('ai.empty','解説が空でした。','The explanation was empty.')
r('failure.textContent = "! エラーが発生しました";','failure.textContent = "! " + '+J('ai.error','エラーが発生しました','Something went wrong')+';')
r('failure.textContent = "! 例文ヒントの生成に失敗しました";','failure.textContent = "! " + '+J('ai.hintFailed','例文ヒントの生成に失敗しました',"Couldn't make a hint")+';')
r('exampleHintTranslationButton.textContent = "英訳を見る";','exampleHintTranslationButton.textContent = '+J('ai.showTranslation','英訳を見る','Show English')+';')
r('exampleHintButton.textContent = "AIで例文ヒントを生成";','exampleHintButton.textContent = '+J('ai.hintButton','AIで例文ヒントを生成','AI example hint')+';')
r('exampleHintButton.textContent = "例文ヒントを生成中…";','exampleHintButton.textContent = '+J('ai.hintWorking','例文ヒントを生成中…','Making a hint…')+';')
r('throw new Error(started.error || `リクエストに失敗しました（HTTP ${response.status}）。`);','throw new Error(started.error || t("ai.requestFailed", { status: response.status }));',count=0); add('ai.requestFailed','リクエストに失敗しました（HTTP {status}）。','The request failed (HTTP {status}).')
r('throw new Error("進捗確認用の情報がサーバーから返されませんでした。");','throw new Error('+J('ai.noJob','進捗確認用の情報がサーバーから返されませんでした。',"The server didn't return a job to track.")+');')
r('throw new Error("サーバーから進捗確認用の情報が返されませんでした。");','throw new Error(t("ai.noJob"));')
r('throw new Error(status.error || `進捗を取得できませんでした（HTTP ${statusResponse.status}）。`);','throw new Error(status.error || t("ai.statusFailed", { status: statusResponse.status }));',count=0); add('ai.statusFailed','進捗を取得できませんでした（HTTP {status}）。',"Couldn't get progress (HTTP {status}).")
r('throw new Error("AI応答に例文が含まれていませんでした。");','throw new Error('+J('ai.noSentence','AI応答に例文が含まれていませんでした。',"The AI reply had no example.")+');')
r('exampleHintMasked = "（答えが入るため、例文は答えのあとで表示します）";','exampleHintMasked = '+J('ai.maskedLater','（答えが入るため、例文は答えのあとで表示します）','(This example contains the answer, so it shows after you answer.)')+';')
r('exampleHintButton.textContent = "別の例文を生成";','exampleHintButton.textContent = '+J('ai.another','別の例文を生成','Another example')+';')
r('throw new Error(status.error || "AI推論に失敗しました。");','throw new Error(status.error || t("ai.inferenceFailed"));',count=0); add('ai.inferenceFailed','AI推論に失敗しました。','The AI failed.')
r('exampleHintStatus.textContent = `失敗：${error && error.message ? error.message : "不明なエラー"}`;','exampleHintStatus.textContent = t("ai.failed", { detail: error && error.message ? error.message : t("ai.unknown") });'); add('ai.failed','失敗：{detail}','Failed: {detail}'); add('ai.unknown','不明なエラー','unknown error')
r('exampleHintButton.textContent = "再試行";','exampleHintButton.textContent = t("common.retry");')
r('exampleHintTranslationButton.textContent = willShow ? "英訳を隠す" : "英訳を見る";','exampleHintTranslationButton.textContent = willShow ? '+J('ai.hideTranslation','英訳を隠す','Hide English')+' : t("ai.showTranslation");')
r('tutorHelpButton.textContent = "AIに解説してもらう";','tutorHelpButton.textContent = t("ai.explainButton");',count=0)
r('tutorHelpButton.textContent = "解説をリクエスト中…";','tutorHelpButton.textContent = '+J('ai.explainWorking','解説をリクエスト中…','Asking the AI…')+';')
r('renderTutorMarkdown(status.explanation || "解説が空でした。もう一度お試しください。");','renderTutorMarkdown(status.explanation || '+J('ai.emptyRetry','解説が空でした。もう一度お試しください。','The explanation was empty. Please try again.')+');')
r('tutorHelpButton.textContent = "もう一度解説してもらう";','tutorHelpButton.textContent = '+J('ai.explainAgain','もう一度解説してもらう','Explain again')+';')
r('const detail = error && error.message ? error.message : "不明なエラー";\n                    tutorStatus.textContent = `失敗：${detail}`;\n                    tutorExplanationContent.textContent = "解説を取得できませんでした。接続状態とサーバーログを確認して再試行してください。";','const detail = error && error.message ? error.message : t("ai.unknown");\n                    tutorStatus.textContent = t("ai.failed", { detail });\n                    tutorExplanationContent.textContent = '+J('ai.explainFailed','解説を取得できませんでした。接続状態とサーバーログを確認して再試行してください。',"Couldn't get an explanation. Check your connection and try again.")+';')
r('if (tutorHelpButton.textContent === "解説をリクエスト中…") {','if (tutorHelpButton.textContent === t("ai.explainWorking")) {')
r('''            reading: { label: "読み", desc: "漢字を見て、読みを入力" },
            meaning: { label: "意味から", desc: "英語を見て、日本語を思い出す" },
            kanji: { label: "漢字", desc: "読みを見て、漢字を選ぶ" },
            flip: { label: "カード", desc: "漢字を見て、スワイプで答える" }''','''            reading: { label: t("mode.reading"), desc: t("mode.readingLong") },
            meaning: { label: t("mode.meaning"), desc: t("mode.meaningLong") },
            kanji: { label: t("mode.kanji"), desc: t("mode.kanjiLong") },
            flip: { label: t("mode.flip"), desc: t("mode.flipLong") }''')
add('mode.readingLong','漢字を見て、読みを入力','See the kanji, type the reading'); add('mode.meaningLong','英語を見て、日本語を思い出す','See the English, recall the Japanese'); add('mode.kanjiLong','読みを見て、漢字を選ぶ','See the reading, pick the kanji'); add('mode.flipLong','漢字を見て、スワイプで答える','See the kanji, swipe to answer')
r('return gap === 0 ? "次にもう一度" : `${gap}枚後にもう一度`;','return gap === 0 ? '+J('again.next','次にもう一度','Again next')+' : t("again.later", { n: gap });'); add('again.later','{n}枚後にもう一度','Again in {n} cards')
r('cells[0].textContent = before ? `← ${before[0]}` : "始発";','cells[0].textContent = before ? `← ${before[0]}` : '+J('line.first','始発','First stop')+';')
r('cells[2].textContent = after ? `${after[0]} →` : "終点";','cells[2].textContent = after ? `${after[0]} →` : '+J('line.last','終点','Last stop')+';')
r('''all.innerHTML = '<span class="line-dot">全</span><small>全路線</small>';''','''all.innerHTML = `<span class="line-dot">${t("line.allDot")}</span><small>${t("line.all")}</small>`;'''); add('line.allDot','全','All'); add('line.all','全路線','All lines')
r('document.getElementById("line-start").textContent = `${selectedLine.name}をはじめる（${items.length}駅）`;','document.getElementById("line-start").textContent = t("line.start", { line: selectedLine.name, n: items.length });'); add('line.start','{line}をはじめる（{n}駅）','Start {line} ({n} stations)')
r('promptSub.textContent = `次の駅は？（${item.__line.name}）`;','promptSub.textContent = t("line.nextPrompt", { line: item.__line.name });'); add('line.nextPrompt','次の駅は？（{line}）','Next station? ({line})')
r('choiceStatus.textContent = "正解！";','choiceStatus.textContent = '+J('answer.correct','正解！','Correct!')+';')
r('choiceStatus.textContent = `正しくは「${item.word}」`;','choiceStatus.textContent = t("answer.correctIs", { answer: item.word });'); add('answer.correctIs','正しくは「{answer}」','It’s “{answer}”')
r('missWithPopup(item, `あなた：<u>${esc}</u>`);','missWithPopup(item, t("answer.yours", { answer: `<u>${esc}</u>` }));'); add('answer.yours','あなた：{answer}','You: {answer}')
r('document.getElementById("mode-reveal-name").textContent = count ? `${MODES[mode].label}モード · ${count}語` : `${MODES[mode].label}モード`;','document.getElementById("mode-reveal-name").textContent = count ? t("random.modeCount", { mode: MODES[mode].label, n: count }) : t("random.mode", { mode: MODES[mode].label });'); add('random.modeCount','{mode}モード · {n}語','{mode} · {n} words'); add('random.mode','{mode}モード','{mode}')
r('stampLeft.textContent = input ? "わからない" : "もう一回";','stampLeft.textContent = input ? '+J('answer.dontKnow','わからない',"Don't know")+' : t("answer.again");')
r('''                ? "わからない時は「わからない」か、カードを左にスワイプ（←キー）。"
                : "カードを左右にスワイプ（←／→キー）して答えられます。";''','''                ? '''+J('hint.input','わからない時は「わからない」か、カードを左にスワイプ（←キー）。',"Stuck? Tap “Don't know” or swipe the card left (← key).")+'''
                : '''+J('hint.flip','カードを左右にスワイプ（←／→キー）して答えられます。','Swipe the card left or right (← / → keys) to answer.')+''';''')
r('''                left.textContent = "わからない";
                right.textContent = "覚えた";''','''                left.textContent = t("answer.dontKnow");
                right.textContent = t("answer.remembered");''')
r('right.textContent = "次へ";','right.textContent = '+J('answer.next','次へ','Next')+';')
r('''                left.textContent = "もう一回";
                right.textContent = "ほぼ正解";''','''                left.textContent = t("answer.again");
                right.textContent = t("answer.remembered");''')
r('''                left.textContent = "もう一回";
                right.textContent = "覚えた";''','''                left.textContent = t("answer.again");
                right.textContent = t("answer.remembered");''')
r('            weak: "苦手",','            weak: t("weak.title"),')
r('countElement.textContent = total ? `${total}語` : (ACCOUNTS ? "0語" : "未学習");','countElement.textContent = total ? t("count.words", { n: total }) : (ACCOUNTS ? t("count.words", { n: 0 }) : '+J('count.notStudied','未学習','Not studied')+');'); add('count.words','{n}語','{n} words')
r('percentElement.title = "今の周回で学習済みの割合";','percentElement.title = '+J('deck.pctTitle','今の周回で学習済みの割合','Share studied in this round')+';')
r('card.setAttribute("aria-label", `${deckNames[deckId] || deckId}を開く${total ? `（${total}語）` : ""}`);','card.setAttribute("aria-label", t("deck.open", { deck: deckNames[deckId] || deckId }) + (total ? ` (${t("count.words", { n: total })})` : ""));'); add('deck.open','{deck}を開く','Open {deck}')
r('cardLabel.textContent = `答え：${item.reading || ""} ${item.meaning || ""}`;','cardLabel.textContent = t("card.answer", { reading: item.reading || "", meaning: item.meaning || "" });'); add('card.answer','答え：{reading} {meaning}','Answer: {reading} {meaning}')
r('roundLabel.textContent = `復習 ${currentRound - 1}`;','roundLabel.textContent = t("study.reviewN", { n: currentRound - 1 });'); add('study.reviewN','復習 {n}','Review {n}')
r('const modeLabel = cardMode === "next" ? "次の駅" : MODES[cardMode].label;','const modeLabel = cardMode === "next" ? '+J('mode.next','次の駅','Next station')+' : MODES[cardMode].label;')
r('''                ? "正しい漢字をえらんでください"
                : cardMode === "flip" ? "タップで答えを見る" : "読みを入力してください";''','''                ? '''+J('card.pickKanji','正しい漢字をえらんでください','Pick the right kanji')+'''
                : cardMode === "flip" ? '''+J('card.tapToSee','タップで答えを見る','Tap to see the answer')+''' : '''+J('card.typeReading','読みを入力してください','Type the reading')+''';''')
r('''                    ? "正しい漢字をえらんでください"
                    : cardMode === "flip" ? "タップで答えを見る" : "読みを入力してください";''','''                    ? t("card.pickKanji")
                    : cardMode === "flip" ? t("card.tapToSee") : t("card.typeReading");''')
r('document.getElementById("card-label").textContent = "止めました。上か下にスワイプで続けます";','document.getElementById("card-label").textContent = '+J('missed.paused','止めました。上か下にスワイプで続けます','Paused. Swipe up or down to continue.')+';')
r('title.textContent = "やったね！";','title.textContent = '+J('summary.great','やったね！','You did it!')+';')
r('title.textContent = "いい調子！";','title.textContent = '+J('summary.good','いい調子！','Nice going!')+';')
r('title.textContent = "つぎは覚えられるよ";','title.textContent = '+J('summary.next','つぎは覚えられるよ',"You'll get them next time")+';')
r('title.textContent = "おつかれさま！";','title.textContent = t("summary.title");')
r('tag.textContent = done ? "達成！" : `${count} / ${goal}`;','tag.textContent = done ? '+J('goal.done','達成！','Done!')+' : `${count} / ${goal}`;')
r('tag.setAttribute("aria-label", done ? `今日の目標${goal}枚を達成` : `今日の目標 ${goal}枚中${count}枚`);','tag.setAttribute("aria-label", done ? t("goal.doneA11y", { goal }) : t("goal.a11y", { goal, count }));'); add('goal.doneA11y','今日の目標{goal}枚を達成',"Today's goal of {goal} cards reached"); add('goal.a11y','今日の目標 {goal}枚中{count}枚',"{count} of today's {goal} cards")
r('''            normal: ["単語を準備中…", "ちょっと待っててね", "カードをシャッフル中…", "今日の単語を探してるよ", "ノートを開いてるところ…"],
            slow: ["もう少しだけ…", "サーバーが起きるのを\\n待ってるよ", "お茶でも飲んで\\n待とうか"],
            first: ["記録を持ってきてるよ", "はじめまして！\\n準備するね"]''','''            normal: [t("talk.n1"), t("talk.n2"), t("talk.n3"), t("talk.n4"), t("talk.n5")],
            slow: [t("talk.s1"), t("talk.s2"), t("talk.s3")],
            first: [t("talk.f1"), t("talk.f2")]''')
for k,ja,en in [('talk.n1','単語を準備中…','Getting your words ready…'),('talk.n2','ちょっと待っててね','Hang on a moment'),('talk.n3','カードをシャッフル中…','Shuffling your cards…'),('talk.n4','今日の単語を探してるよ',"Looking for today's word"),('talk.n5','ノートを開いてるところ…','Opening my notebook…'),('talk.s1','もう少しだけ…','Just a little longer…'),('talk.s2','サーバーが起きるのを\n待ってるよ','Waiting for the server\nto wake up'),('talk.s3','お茶でも飲んで\n待とうか','Shall we have some tea\nwhile we wait?'),('talk.f1','記録を持ってきてるよ','Fetching your progress'),('talk.f2','はじめまして！\n準備するね','Nice to meet you!\nGetting set up')]: add(k,ja,en)
r('result.textContent = ok ? "正解！" : "ざんねん、正しくはこちら";','result.textContent = ok ? t("answer.correct") : '+J('bubble.wrong','ざんねん、正しくはこちら','Not quite — here it is')+';')
r('tag.textContent = "苦手";','tag.textContent = t("weak.title");')
r('row.setAttribute("aria-label", `${item.word}の答えを見る`);','row.setAttribute("aria-label", t("summary.rowA11y", { word: item.word }));'); add('summary.rowA11y','{word}の答えを見る','See the answer for {word}')
r('document.getElementById("weak-deck-count").textContent = `よく間違える${weakCount}語`;','document.getElementById("weak-deck-count").textContent = t("weak.count", { n: weakCount });'); add('weak.count','よく間違える{n}語','{n} words you often miss')
r('document.getElementById("summary-title").textContent = "おつかれさま！";','document.getElementById("summary-title").textContent = t("summary.title");')
r('''                    ? "すばらしい！1回目で全部正解でした。"
                    : `${total}語中${remembered}語を1回目で正解。間違えた単語も最後には覚えました。`;''','''                    ? '''+J('summary.perfect','すばらしい！1回目で全部正解でした。','Brilliant! All right on the first try.')+'''
                    : t("summary.partial", { total, remembered });''')
add('summary.partial','{total}語中{remembered}語を1回目で正解。間違えた単語も最後には覚えました。','{remembered} of {total} right on the first try, and you got the rest in the end.')
r('reviewButton.textContent = `まちがえた${missedFirstRound.length}語を復習`;','reviewButton.textContent = t("summary.reviewN", { n: missedFirstRound.length });'); add('summary.reviewN','まちがえた{n}語を復習','Review {n} missed words')
r('throw new Error("学習完了を記録できませんでした。");','throw new Error('+J('err.recordSession','学習完了を記録できませんでした。',"Couldn't record the session.")+');')
r('"現在の学習を終了して、レベル選択に戻りますか？\\nこのセッションは完了として記録されません。"',J('study.exitConfirm','現在の学習を終了して、レベル選択に戻りますか？\nこのセッションは完了として記録されません。',"End this session and go back?\nIt won't count as completed."))
r('errorMessage.textContent = "学習できる単語がありません。単語データを確認してください。";','errorMessage.textContent = '+J('err.noWords','学習できる単語がありません。単語データを確認してください。','There are no words to study. Check the word list.')+';')
r('throw new Error(`単語を読み込めませんでした（${detail}）。`);','throw new Error(t("err.loadDetail", { detail }));'); add('err.loadDetail','単語を読み込めませんでした（{detail}）。',"Couldn't load the words ({detail}).")
r('loading.textContent = `${deckNames[deckId] || "単語"}を読み込んでいます…`;','loading.textContent = t("study.loadingDeck", { deck: deckNames[deckId] || "" });'); add('study.loadingDeck','{deck}を読み込んでいます…','Loading {deck}…')
r('''                        ? `「${deckNames[deckId] || "このデッキ"}」にはまだ単語がありません。追加 から入れるか、⋯ メニューからインポートしてください。`
                        : `${deckNames[deckId] || "選択した"}デッキに単語がありません。JSONファイルを確認してください。`);''','''                        ? t("err.emptyDeck", { deck: deckNames[deckId] || "" })
                        : t("err.emptyFile", { deck: deckNames[deckId] || "" }));''')
add('err.emptyDeck','「{deck}」にはまだ単語がありません。追加 から入れるか、⋯ メニューからインポートしてください。','“{deck}” has no words yet. Add some from Add, or import from the ⋯ menu.')
add('err.emptyFile','{deck}デッキに単語がありません。JSONファイルを確認してください。','The {deck} deck has no words. Check the JSON file.')
r('throw new Error("単語データに同じ単語が重複しています。単語データベースを確認してください。");','throw new Error('+J('err.duplicate','単語データに同じ単語が重複しています。単語データベースを確認してください。','The word list has the same word twice. Check the word list.')+');')
r('activeDeckLabel.textContent = `デッキ：${deckNames[deckId] || deckId}`;','activeDeckLabel.textContent = t("setup.deckLabel", { deck: deckNames[deckId] || deckId });'); add('setup.deckLabel','デッキ：{deck}','Deck: {deck}')
r('`単語を読み込めませんでした：${error.message}`;','t("err.load", { detail: error.message });'); add('err.load','単語を読み込めませんでした：{detail}',"Couldn't load the words: {detail}")
r('!window.confirm("デッキを切り替えると、現在のセッションは終了します。切り替えますか？")','!window.confirm('+J('study.switchConfirm','デッキを切り替えると、現在のセッションは終了します。切り替えますか？','Switching decks ends this session. Switch?')+')')
r('''            const lead = { reading: "読みで", meaning: "意味から", kanji: "漢字で", flip: "カードで" }[selectedMode] || "";
            startSessionButton.innerHTML = `${lead}${pickedSize}語はじめる <span aria-hidden="true">›</span>`;''','''            startSessionButton.innerHTML = `${escapeText(t("setup.startWith", { mode: MODES[selectedMode] ? MODES[selectedMode].label : "", n: pickedSize }))} <span aria-hidden="true">›</span>`;''')
add('setup.startWith','{mode}で{n}語はじめる','Start {n} words · {mode}')
r('''choiceArea.querySelector(".kana-label").textContent = cardMode === "next" ? "次の駅をえらぶ" : "正しい漢字をえらぶ";
            choiceGrid.setAttribute("aria-label", cardMode === "next" ? "次の駅をえらぶ" : "正しい漢字をえらぶ");''','''choiceArea.querySelector(".kana-label").textContent = cardMode === "next" ? t("choice.next") : t("choice.kanji");
            choiceGrid.setAttribute("aria-label", cardMode === "next" ? t("choice.next") : t("choice.kanji"));'''); add('choice.next','次の駅をえらぶ','Pick the next station')
r('kanaLabel.textContent = cardMode === "meaning" ? "日本語の読みを入力" : "読みをひらがなで";','kanaLabel.textContent = cardMode === "meaning" ? '+J('field.labelMeaning','日本語の読みを入力','Type the Japanese reading')+' : t("field.label");')
r('flipHint.textContent = state === "back" ? "← もう一回 ／ 覚えた →" : "タップでめくる";','flipHint.textContent = state === "back" ? t("flip.back") : '+J('flip.front','タップでめくる','Tap to flip')+';'); add('flip.back','← もう一回 ／ 覚えた →','← Again / Got it →')
r('kanaStatus.textContent = typed.length ? "⏎ を押すか、キーボードの改行で答え合わせ" : "";','kanaStatus.textContent = typed.length ? '+J('field.howToCheck','⏎ を押すか、キーボードの改行で答え合わせ','Tap ⏎ or press return to check')+' : "";')
r('kanaCount.textContent = `${target.length} 文字`;','kanaCount.textContent = t("field.count", { n: target.length });'); add('field.count','{n} 文字','{n} letters')
r('kanaCount.textContent = `${typed.length} / ${target.length} 文字`;','kanaCount.textContent = t("field.countOf", { typed: typed.length, n: target.length });'); add('field.countOf','{typed} / {n} 文字','{typed} / {n} letters')
r('kanaStatus.textContent = "正解！";','kanaStatus.textContent = t("answer.correct");')
r('kanaStatus.textContent = `正しくは「${kanaExpected[0]}」`;','kanaStatus.textContent = t("answer.correctIs", { answer: kanaExpected[0] });')
r('return `あなた：${marked}`;','return t("answer.yours", { answer: marked });')
e.save()
