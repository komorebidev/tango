from playwright.sync_api import sync_playwright
import time
R=[]
def ok(n,c,e=""): R.append(bool(c)); print("PASS" if c else "FAIL", n, e)
with sync_playwright() as p:
    br=p.chromium.launch(executable_path="/usr/bin/google-chrome")
    ctx=br.new_context(locale="ja-JP", viewport={"width":393,"height":852}, service_workers="block")
    ctx.add_init_script("sessionStorage.setItem('tango-splash-seen','1'); window.__talk=[]; document.addEventListener('DOMContentLoaded',()=>{const w=document.getElementById('bubble-wait'); const m=document.getElementById('home-mascot'); window.__talk.push([w.textContent, !!m.querySelector('svg'), performance.now()|0]); new MutationObserver(()=>window.__talk.push([w.textContent, !!m.querySelector('svg'), performance.now()|0])).observe(w,{childList:true,characterData:true,subtree:true});});")
    def slow(route):
        time.sleep(4.5); route.continue_()
    pg=ctx.new_page(); errs=[]; pg.on("pageerror", lambda e: errs.append(str(e)))
    pg.route("**/api/me", slow)
    pg.goto("http://127.0.0.1:5071/", wait_until="commit"); pg.wait_for_timeout(1200)
    ok("first visit: mascot shown before account loads", pg.query_selector("#home-mascot svg") is not None)
    pass
    pg.screenshot(path="/tmp/ml-1.png")
    pg.wait_for_timeout(2600)
    talk=pg.evaluate("window.__talk"); print(talk)
    ok("first-sign-in line first", talk and talk[0][0] in ["記録を持ってきてるよ","はじめまして！\n準備するね"] and talk[0][1], talk[:2])
    ok("then a slow line ~3s later", any(t[0] in ["もう少しだけ…","サーバーが起きるのを\n待ってるよ","お茶でも飲んで\n待とうか"] and 2500<t[2]<3800 for t in talk), talk)
    pg.screenshot(path="/tmp/ml-2.png")
    pg.wait_for_timeout(4000)
    ok("word appears after load", not pg.evaluate("document.getElementById('home-word').classList.contains('is-loading')"))
    pg.unroute("**/api/me")
    pg.route("**/api/me", lambda r: (time.sleep(1.5), r.continue_()))
    pg.reload(wait_until="commit"); pg.wait_for_timeout(700)
    t3=pg.inner_text("#bubble-wait") if pg.evaluate("document.getElementById('home-word').classList.contains('is-loading')") else "(already loaded)"
    ok("second visit: everyday line", t3 in ["単語を準備中…","ちょっと待っててね","カードをシャッフル中…","今日の単語を探してるよ","ノートを開いてるところ…","(already loaded)"], t3)
    ok("no errors", not errs, errs)
    br.close()
print("SUMMARY", sum(R), "/", len(R))
