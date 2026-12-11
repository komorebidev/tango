import sys; sys.path.insert(0,'/home/claude/i18nwork')
from kit import *
T='/home/claude/tango/tangoapp/'
# lines.js: display label per language
e=Ed(T+'static/lines.js')
e.r('''    window.TangoLines.forEach(line => line.stations.forEach(''','''    // label: the line name in the interface language (銀座線 / Ginza Line). Station names stay Japanese.
    window.TangoLines.forEach(line => { line.label = window.TANGO_LANG === "ja" || !line.en ? line.name : line.en; });
    window.TangoLines.forEach(line => line.stations.forEach(''')
e.save()
e=Ed(T+'templates/index.html')
for a,b in [('aria-label="${stop.line.name} ${stop.number}"','aria-label="${stop.line.label} ${stop.number}"'),('`${stop.line.name} ${stop.number}`','`${stop.line.label} ${stop.number}`'),('<small>${line.name}</small>','<small>${line.label}</small>'),('{ line: selectedLine.name, n: items.length }','{ line: selectedLine.label, n: items.length }'),('{ line: item.__line.name }','{ line: item.__line.label }'),('` · ${item.__line.name}`','` · ${item.__line.label}`')]:
    e.r(a,b)
e.save()
# mascot.js
e=Ed(T+'static/mascot.js')
e.r('''        { id: "bunny", name: "もち うさぎ", desc: "まるくて、もちもち。耳にさくらの花びら。" },
        { id: "tanuki", name: "たぬき", desc: "頭に葉っぱ。学んで変わる、の意味。" },
        { id: "shiba", name: "しば", desc: "元気で人なつっこい。連続記録の応援係。" },
        { id: "owl", name: "ふくろう", desc: "ミルクティー色。落ち着いた勉強の相棒。" },
        { id: "hamster", name: "はむすたー", desc: "ほっぺに単語をためこむ。" },
        { id: "neko", name: "ねこ", desc: "まるい白ねこ。ときどきお昼寝。" }''','''        { id: "bunny", name: t("mascot.bunny"), desc: t("mascot.bunnyDesc") },
        { id: "tanuki", name: t("mascot.tanuki"), desc: t("mascot.tanukiDesc") },
        { id: "shiba", name: t("mascot.shiba"), desc: t("mascot.shibaDesc") },
        { id: "owl", name: t("mascot.owl"), desc: t("mascot.owlDesc") },
        { id: "hamster", name: t("mascot.hamster"), desc: t("mascot.hamsterDesc") },
        { id: "neko", name: t("mascot.neko"), desc: t("mascot.nekoDesc") }''')
for k,ja,en in [('bunny','もち うさぎ','Mochi bunny'),('bunnyDesc','まるくて、もちもち。耳にさくらの花びら。','Round and squishy, with a sakura petal on one ear.'),('tanuki','たぬき','Tanuki'),('tanukiDesc','頭に葉っぱ。学んで変わる、の意味。','A leaf on its head: learning changes you.'),('shiba','しば','Shiba'),('shibaDesc','元気で人なつっこい。連続記録の応援係。','Cheerful and friendly. Your streak cheerleader.'),('owl','ふくろう','Owl'),('owlDesc','ミルクティー色。落ち着いた勉強の相棒。','Milk-tea coloured. A calm study buddy.'),('hamster','はむすたー','Hamster'),('hamsterDesc','ほっぺに単語をためこむ。','Stuffs words into its cheeks.'),('neko','ねこ','Cat'),('nekoDesc','まるい白ねこ。ときどきお昼寝。','A round white cat. Naps now and then.')]:
    add('mascot.'+k,ja,en)
e.save()
# accounts.js
e=Ed(T+'static/accounts.js')
e.r('toast("この端末の記録をアカウントに引き継ぎました", "連続記録・苦手・設定");','toast(t("sync.moved"), t("sync.movedSub"));'); add('sync.moved','この端末の記録をアカウントに引き継ぎました',"This device's progress was moved into your account"); add('sync.movedSub','連続記録・苦手・設定','Streak, tricky words, settings')
e.r('''        if (seconds < 60) return "たった今";
        if (seconds < 3600) return `${Math.floor(seconds / 60)}分前`;
        return `${Math.floor(seconds / 3600)}時間前`;''','''        if (seconds < 60) return t("time.now");
        if (seconds < 3600) return t("time.minutes", { n: Math.floor(seconds / 60) });
        return t("time.hours", { n: Math.floor(seconds / 3600) });''')
add('time.now','たった今','just now'); add('time.minutes','{n}分前','{n} min ago'); add('time.hours','{n}時間前','{n} h ago')
e.save()
e=Ed(T+'static/study-log.js')
e.r('throw new Error("Tangoの記録ファイルではありません。");','throw new Error(window.t ? t("log.notTango") : "Not a Tango progress file.");'); add('log.notTango','Tangoの記録ファイルではありません。',"This isn't a Tango progress file.")
e.save()
# mascot page
e=Ed(T+'templates/mascot.html'); r=e.r
r('<title>マスコット | Tango</title>','<title>{{ t("settings.mascot") }} | Tango</title>')
r('href="/settings">← 設定</a>','href="/settings">← {{ t("nav.settings") }}</a>')
r('<h1>マスコット</h1>','<h1>{{ t("settings.mascot") }}</h1>')
r('id="grid-label">えらぶ</p>','id="grid-label">'+H('mascot.pick','えらぶ','Choose')+'</p>')
r('<p class="note">ホーム画面と学習のまとめに登場します。タップするとぴょんと跳ねます。選んだマスコットはこの端末に保存され、いつでも変えられます。</p>','<p class="note">'+H('mascot.note','ホーム画面と学習のまとめに登場します。タップするとぴょんと跳ねます。選んだマスコットはこの端末に保存され、いつでも変えられます。','Appears on the home screen and the session summary. Tap it to make it hop. Your choice is saved and you can change it any time.')+'</p>')
r('''art.innerHTML = '<div class="preview-none">表示しない</div>';''','''art.innerHTML = `<div class="preview-none">${t("mascot.hidden")}</div>`;''')
r('document.getElementById("preview-name").textContent = "なし";','document.getElementById("preview-name").textContent = t("mascot.none");')
r('document.getElementById("preview-desc").textContent = "マスコットを表示しません。";','document.getElementById("preview-desc").textContent = '+J('mascot.noneDesc','マスコットを表示しません。','No mascot is shown.')+';')
r('choice === "random" ? `ランダム · 今日は${info.name}` : info.name;','choice === "random" ? `${t("mascot.random")} · ${t("mascot.today", { name: info.name })}` : info.name;')
r('choice === "random" ? "毎日ちがうマスコットが出てきます。" : info.desc;','choice === "random" ? '+J('mascot.randomDesc','毎日ちがうマスコットが出てきます。','A different mascot every day.')+' : info.desc;')
r('''"ランダム", "毎日かわる", true);''','''t("mascot.random"), '''+J('mascot.daily','毎日かわる','Changes daily')+''', true);''')
r('''"なし", "表示しない", true);''','''t("mascot.none"), t("mascot.hidden"), true);''')
e.save()
# login / not invited
e=Ed(T+'templates/login.html'); r=e.r
r('<title>ログイン | Tango</title>','<title>'+H('login.title','ログイン','Sign in')+' | Tango</title>')
r('<p>単語と記録を、どの端末でも。</p>','<p>'+H('login.tagline','単語と記録を、どの端末でも。','Your words and progress, on every device.')+'</p>')
r('href="{{ login_url }}">メールでログイン</a>','href="{{ login_url }}">'+H('login.button','メールでログイン','Sign in with email')+'</a>')
r('<p class="note">メールに届く6桁のコードで入れます。<br>パスワードはいりません。</p>','<p class="note">'+H('login.note1','メールに届く6桁のコードで入れます。','Sign in with a 6-digit code sent to your email.')+'<br>'+H('login.note2','パスワードはいりません。','No password needed.')+'</p>')
e.save()
e=Ed(T+'templates/not_invited.html'); r=e.r
r('<title>招待されていません | Tango</title>','<title>'+H('invite.title','招待されていません','Not invited')+' | Tango</title>')
r('<h2>まだ招待されていません</h2>','<h2>'+H('invite.heading','まだ招待されていません',"You haven't been invited yet")+'</h2>')
r('<p>{% if email %}{{ email }} は{% else %}このアカウントは{% endif %} Tango を使えません。<br>オーナーに招待してもらってください。</p>','<p>{% if email %}{{ t("invite.email", email=email) }}{% else %}{{ t("invite.account") }}{% endif %}<br>{{ t("invite.ask") }}</p>')
add('invite.email','{email} は Tango を使えません。',"{email} can't use Tango."); add('invite.account','このアカウントは Tango を使えません。',"This account can't use Tango."); add('invite.ask','オーナーに招待してもらってください。','Ask the owner to invite you.')
r('href="/logout">別のメールでログイン</a>','href="/logout">'+H('invite.other','別のメールでログイン','Sign in with another email')+'</a>')
e.save()
