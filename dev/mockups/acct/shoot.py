from playwright.sync_api import sync_playwright
CSS = r"""
.mk-back{position:fixed;inset:0;background:rgba(31,26,28,.34);z-index:900}
.mk-sheet{position:fixed;left:8px;right:8px;bottom:8px;background:var(--surface);border-radius:28px;padding:10px 20px 20px;z-index:901;box-shadow:var(--shadow-float);font-family:var(--font-sans);color:var(--ink)}
.mk-full{top:52px;overflow:hidden}
.mk-grab{width:40px;height:5px;border-radius:3px;background:var(--line);margin:0 auto 12px}
.mk-h{font-size:19px;font-weight:700;margin:2px 0 4px}
.mk-sub{color:var(--ink-muted);font-size:13px;line-height:19px;margin:0 0 14px}
.mk-row{display:flex;align-items:center;gap:12px;padding:12px 2px;border-top:1px solid var(--line);font-size:15px;font-weight:600}
.mk-row small{display:block;font-weight:400;color:var(--ink-muted);font-size:12px}
.mk-ic{flex:none;width:34px;height:34px;border-radius:10px;background:var(--sakura-soft);display:flex;align-items:center;justify-content:center;color:var(--sakura-ink);font-size:15px;font-weight:700}
.mk-switch{margin-left:auto;flex:none;width:48px;height:28px;border-radius:999px;background:var(--ok);position:relative}
.mk-switch::after{content:"";position:absolute;right:3px;top:3px;width:22px;height:22px;border-radius:50%;background:#fff;box-shadow:0 1px 3px rgba(0,0,0,.2)}
.mk-switch.off{background:var(--line)} .mk-switch.off::after{right:auto;left:3px}
.mk-danger{color:var(--miss)} .mk-danger .mk-ic{background:#F6DED8;color:var(--miss)}
.mk-input{display:block;border:1.5px solid var(--line);border-radius:14px;padding:12px 14px;font-size:16px;width:100%;box-sizing:border-box;background:var(--surface);color:var(--ink)}
.mk-label{font-size:13px;font-weight:700;margin:14px 0 6px}
.mk-colors{display:flex;gap:10px}
.mk-colors i{width:36px;height:36px;border-radius:50%;display:block}
.mk-colors i.on{box-shadow:0 0 0 3px var(--surface),0 0 0 5px var(--ink)}
.mk-btn{width:100%;margin-top:16px;min-height:50px}
.mk-link{display:block;text-align:center;margin-top:10px;color:var(--sakura-ink);font-size:14px;font-weight:600}
.mk-pills{display:flex;flex-wrap:wrap;gap:6px;margin:4px 0 12px}
.mk-pill{padding:4px 10px;border-radius:999px;font-size:12px;font-weight:700;background:var(--surface-sunken)}
.mk-pill.ch{background:#F7E7C9}.mk-pill.add{background:#E3E8CC}.mk-pill.del{background:#F6DED8;color:var(--miss)}
.mk-sec{font-size:12px;font-weight:700;color:var(--ink-muted);margin:12px 0 4px}
.mk-item{display:flex;gap:10px;align-items:baseline;padding:8px 0;border-top:1px solid var(--line);font-size:14px}
.mk-item b{font-family:var(--font-jp);font-size:16px;min-width:64px}
.mk-item s{color:var(--ink-muted)} .mk-item em{font-style:normal;color:#5d6331;font-weight:600}
.mk-box{flex:none;width:20px;height:20px;border:2px solid var(--line);border-radius:6px;align-self:center}
.mk-foot{position:absolute;left:0;right:0;bottom:0;padding:12px 20px 18px;background:var(--surface);border-top:1px solid var(--line)}
.mk-dialog{position:fixed;left:20px;right:20px;top:50%;transform:translateY(-50%);background:var(--surface);border-radius:28px;padding:24px 22px 20px;z-index:901;box-shadow:var(--shadow-float);text-align:center;color:var(--ink)}
.mk-toast{position:fixed;left:16px;right:16px;top:58px;z-index:950;display:flex;gap:10px;align-items:center;padding:12px 14px;border-radius:18px;background:var(--inverse);color:var(--on-inverse);font-size:13px;line-height:18px;box-shadow:var(--shadow-float)}
.mk-dots{order:4;display:inline-flex;align-items:center;justify-content:center;width:30px;height:30px;border-radius:50%;background:rgba(255,255,255,.35);font-weight:800;letter-spacing:1px;margin-left:8px;flex:none;font-size:14px}
.mk-new{display:flex;align-items:center;justify-content:center;gap:8px;height:52px;margin-top:10px;border:1.5px dashed var(--sakura);border-radius:20px;color:var(--sakura-ink);font-weight:700;font-size:15px}
.mk-screen{position:fixed;inset:0;z-index:800;background:var(--bg);display:flex;flex-direction:column;align-items:center;justify-content:center;padding:28px;text-align:center;color:var(--ink);font-family:var(--font-sans)}
.mk-code{display:flex;gap:8px;justify-content:center;margin:10px 0}
.mk-code span{width:40px;height:50px;border:1.5px solid var(--line);border-radius:12px;display:flex;align-items:center;justify-content:center;font-size:22px;font-weight:700}
.mk-card{background:var(--surface);border-radius:28px;padding:22px;box-shadow:var(--shadow-card);width:100%;box-sizing:border-box;text-align:left}
.mk-host{font-size:11px;color:var(--ink-muted);margin-top:14px;text-align:center}
.mk-acct{display:flex;align-items:center;gap:12px}
.mk-avatar{width:44px;height:44px;border-radius:50%;background:var(--sakura-soft);display:flex;align-items:center;justify-content:center;color:var(--sakura-ink);font-weight:800;font-size:18px;flex:none}
.mk-sync{display:inline-flex;align-items:center;gap:6px;font-size:12px;color:#5d6331;font-weight:600;margin-top:2px}
.mk-sync::before{content:"";width:8px;height:8px;border-radius:50%;background:var(--ok)}
.mk-picker{display:flex;gap:8px;overflow:hidden;margin:4px 0 14px}
.mk-picker span{flex:none;padding:8px 14px;border-radius:999px;border:1.5px solid var(--line);font-size:14px;font-weight:600;display:flex;gap:6px;align-items:center}
.mk-picker span i{width:10px;height:10px;border-radius:50%;display:block}
.mk-picker span.on{border-color:var(--ink);background:var(--surface)}
"""
MASCOT = "TangoMascot.svg('owl', '%s', %d)"
def screens(pg):
    base="http://127.0.0.1:5055"
    def go(path="/"):
        pg.goto(base+path); pg.wait_for_timeout(1700); pg.add_style_tag(content=CSS)
    def add(html): pg.evaluate("h => document.body.insertAdjacentHTML('beforeend', h)", html)
    def m(expr, size): return pg.evaluate(f"TangoMascot.svg('owl','{expr}',{size})")
    shots=[]
    # 1 login
    go("/"); add(f"""<div class="mk-screen">{m('happy',120)}
      <h1 style="font-size:40px;margin:12px 0 4px;letter-spacing:-.02em">Tango</h1>
      <p class="mk-sub" style="font-size:15px">単語と記録を、どの端末でも。</p>
      <button class="tg-btn tg-btn-primary mk-btn" style="margin-top:28px">メールでログイン</button>
      <p class="mk-sub" style="margin-top:12px">メールに届く6桁のコードで入れます。<br>パスワードはいりません。</p></div>""")
    shots.append(("1 ログイン","login")); pg.screenshot(path="/tmp/acct/login.png")
    # 2 code page
    go("/"); add("""<div class="mk-screen" style="justify-content:flex-start;padding-top:90px"><div class="mk-card">
      <div style="display:flex;align-items:center;gap:10px;margin-bottom:16px"><img src="/static/icon-192.png" onerror="this.style.display='none'" style="width:36px;height:36px;border-radius:10px"><b style="font-size:18px">Tango にサインイン</b></div>
      <p class="mk-label">メールアドレス</p><div class="mk-input">you@icloud.com</div>
      <p class="mk-label">メールに届いたコード</p><div class="mk-code"><span>4</span><span>8</span><span>2</span><span>9</span><span></span><span></span></div>
      <button class="tg-btn tg-btn-primary mk-btn">サインイン</button>
      <p class="mk-link">コードを再送する</p></div>
      <p class="mk-host">Microsoft がホストするサインイン画面（Tango の色とロゴ）</p></div>""")
    shots.append(("2 コード入力（Microsoft）","code")); pg.screenshot(path="/tmp/acct/code.png")
    # 3 not invited
    go("/"); add(f"""<div class="mk-screen">{m('sleepy',110)}
      <h2 style="font-size:22px;margin:14px 0 6px">まだ招待されていません</h2>
      <p class="mk-sub" style="font-size:14px;line-height:21px">friend@gmail.com は Tango を使えません。<br>オーナーに招待してもらってください。</p>
      <button class="tg-btn tg-btn-outline mk-btn">別のメールでログイン</button></div>""")
    shots.append(("3 招待されていない","invite")); pg.screenshot(path="/tmp/acct/invite.png")
    # 4 home with ⋯, new deck, sync toast
    go("/")
    pg.evaluate("""() => { document.querySelectorAll('#deck-stack .tg-deck').forEach(d => { d.insertAdjacentHTML('beforeend','<span class="mk-dots" aria-hidden="true">⋯</span>'); });
      document.getElementById('deck-stack').insertAdjacentHTML('afterend','<div class="mk-new">＋ 新しいデッキ</div>'); if (typeof fitHome==='function') fitHome(); }""")
    add("""<div class="mk-toast"><span style="font-size:18px">☁︎</span><span>この iPhone の記録をアカウントに引き継ぎました<br><span style="opacity:.75">連続記録・苦手・設定</span></span></div>""")
    shots.append(("4 ホーム（⋯ と 新しいデッキ）","home")); pg.screenshot(path="/tmp/acct/home.png")
    # 5 new user empty
    go("/")
    pg.evaluate("""() => { const st=document.getElementById('deck-stack'); [...st.querySelectorAll('.tg-deck')].slice(1).forEach(d=>d.remove());
      const d=st.querySelector('.tg-deck'); const c=d.querySelector('[data-role=count]'); if(c) c.textContent='0語'; const p=d.querySelector('[data-role=percent]'); if(p) p.textContent='';
      d.insertAdjacentHTML('beforeend','<span class="mk-dots">⋯</span>');
      st.insertAdjacentHTML('afterend','<div class="mk-new">＋ 新しいデッキ</div><p class="mk-sub" style="text-align:center;margin-top:16px">まだ単語がありません。<br><b style="color:var(--sakura-ink)">追加</b> から最初の単語を入れてみよう。</p>');
      document.getElementById('weak-deck')?.classList.add('hidden'); }""")
    shots.append(("5 新しいユーザー","empty")); pg.screenshot(path="/tmp/acct/empty.png")
    # 6 deck menu
    go("/"); add("""<div class="mk-back"></div><div class="mk-sheet"><div class="mk-grab"></div>
      <p class="mk-h">駅名</p><p class="mk-sub">216語 · 14% 覚えた</p>
      <div class="mk-row"><span class="mk-ic">✎</span>名前と色を変える</div>
      <div class="mk-row"><span class="mk-ic">🚇</span><span>路線モード<small>路線バッジ・路線えらび・次の駅</small></span><span class="mk-switch"></span></div>
      <div class="mk-row"><span class="mk-ic">↓</span><span>エクスポート<small>JSONファイルで保存（AIで編集できる）</small></span></div>
      <div class="mk-row"><span class="mk-ic">↑</span><span>インポート<small>編集したJSONで更新（反映前に確認）</small></span></div>
      <div class="mk-row mk-danger"><span class="mk-ic">✕</span><span>デッキを削除<small style="color:var(--miss);opacity:.8">先にバックアップを自動で保存</small></span></div></div>""")
    shots.append(("6 デッキの ⋯ メニュー","menu")); pg.screenshot(path="/tmp/acct/menu.png")
    # 7 new deck
    go("/"); add("""<div class="mk-back"></div><div class="mk-sheet"><div class="mk-grab"></div>
      <p class="mk-h">新しいデッキ</p>
      <p class="mk-label">名前</p><div class="mk-input">N2 文法</div>
      <p class="mk-label">色</p><div class="mk-colors"><i style="background:var(--sakura)"></i><i class="on" style="background:var(--deck-peach)"></i><i style="background:var(--deck-sand)"></i><i style="background:var(--deck-cocoa)"></i></div>
      <button class="tg-btn tg-btn-primary mk-btn">作成</button>
      <p class="mk-link">JSONファイルから作る</p></div>""")
    shots.append(("7 新しいデッキ","newdeck")); pg.screenshot(path="/tmp/acct/newdeck.png")
    # 8 import preview
    go("/"); add("""<div class="mk-back"></div><div class="mk-sheet mk-full"><div class="mk-grab"></div>
      <p class="mk-h">インポートの確認</p><p class="mk-sub">db-edited.json → My vocabulary</p>
      <div class="mk-pills"><span class="mk-pill ch">12 変更</span><span class="mk-pill add">5 追加</span><span class="mk-pill del">3 ファイルにない</span><span class="mk-pill">968 そのまま</span></div>
      <p class="mk-sec">変更</p>
      <div class="mk-item"><b>愛嬌</b><span><s>charm; amiability</s> → <em>charm; likability; amiability</em></span></div>
      <div class="mk-item"><b>出世</b><span>例文を追加 <em>彼は若くして出世した。</em></span></div>
      <p class="mk-sec">追加</p>
      <div class="mk-item"><b>雰囲気</b><span>ふんいき · atmosphere</span></div>
      <p class="mk-sec">ファイルにない（チェックした単語だけ削除）</p>
      <div class="mk-item"><span class="mk-box"></span><b>筆者</b><span>ひっしゃ · writer</span></div>
      <div class="mk-item"><span class="mk-box"></span><b>散策</b><span>さんさく · stroll</span></div>
      <div class="mk-foot"><p class="mk-sub" style="margin:0 0 8px;text-align:center">反映前の状態を保存します。あとで元に戻せます。</p>
      <button class="tg-btn tg-btn-primary" style="width:100%;min-height:50px">反映する（17語）</button></div></div>""")
    shots.append(("8 インポートの確認","import")); pg.screenshot(path="/tmp/acct/import.png")
    # 9 delete confirm
    go("/"); add("""<div class="mk-back"></div><div class="mk-dialog">
      <p class="mk-h">「School」を削除しますか？</p><p class="mk-sub" style="font-size:14px;line-height:21px">287語と学習記録が消えます。<br>削除の前に <b>school.json</b> を自動で保存します。</p>
      <button class="tg-btn mk-btn" style="background:var(--miss);color:#fff;margin-top:6px">バックアップして削除</button>
      <button class="tg-btn tg-btn-ghost mk-btn" style="margin-top:8px">キャンセル</button></div>""")
    shots.append(("9 デッキの削除","delete")); pg.screenshot(path="/tmp/acct/delete.png")
    # 10 settings account
    go("/settings"); pg.evaluate("""() => { const h=document.querySelector('main h1'); h.insertAdjacentHTML('afterend', `<section class="card"><div class="mk-acct"><span class="mk-avatar">K</span><div style="flex:1;min-width:0"><p class="card-title" style="margin:0">you@icloud.com</p><span class="mk-sync">同期済み · 2分前</span></div><button class="tg-btn tg-btn-outline tg-btn-sm">ログアウト</button></div></section>`); }""")
    pg.add_style_tag(content=".card-sub{display:none}")
    shots.append(("10 設定のアカウント","settings")); pg.screenshot(path="/tmp/acct/settings.png")
    # 11 add page deck picker
    go("/add-vocabulary"); pg.evaluate("""() => { const h=document.querySelector('main h1'); h.insertAdjacentHTML('afterend', `<p class="mk-label" style="margin-top:4px">保存先のデッキ</p><div class="mk-picker"><span class="on"><i style="background:var(--sakura)"></i>My vocabulary</span><span><i style="background:var(--deck-peach)"></i>Common</span><span><i style="background:var(--deck-sand)"></i>School</span><span><i style="background:var(--deck-cocoa)"></i>駅名</span></div>`); }""")
    shots.append(("11 追加：保存先デッキ","add")); pg.screenshot(path="/tmp/acct/add.png")
    # 12 line-mode suggestion
    go("/"); add("""<div class="mk-back"></div><div class="mk-dialog"><div style="font-size:34px">🚇</div>
      <p class="mk-h">路線モードをオンにする？</p><p class="mk-sub" style="font-size:14px;line-height:21px">このデッキの単語は、ほとんどが東京の駅名です。<br>路線バッジや「次の駅」クイズが使えます。</p>
      <button class="tg-btn tg-btn-primary mk-btn" style="margin-top:6px">オンにする</button>
      <button class="tg-btn tg-btn-ghost mk-btn" style="margin-top:8px">あとで</button></div>""")
    shots.append(("12 路線モードの提案","line")); pg.screenshot(path="/tmp/acct/line.png")
    return shots
with sync_playwright() as p:
    br=p.chromium.launch(executable_path="/usr/bin/google-chrome")
    ctx=br.new_context(service_workers="block", viewport={"width":393,"height":852}, has_touch=True, is_mobile=True, device_scale_factor=2)
    ctx.add_init_script("sessionStorage.setItem('tango-splash-seen','1'); localStorage.setItem('tango-mascot-v1','owl')")
    pg=ctx.new_page(); errs=[]; pg.on("pageerror", lambda e: errs.append(str(e)))
    shots=screens(pg)
    import json; json.dump(shots, open('/tmp/acct/shots.json','w'), ensure_ascii=False)
    print("errors", errs[:3])
    br.close()
