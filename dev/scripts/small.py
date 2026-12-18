from playwright.sync_api import sync_playwright
import sys
SEL=[".mode-text span",".level-button strong",".level-button span",".random-start-text span",".stat-label",".summary-ring-text span",".mode-icon",".step-heading span"]
def run(port,W,H,tag):
    out={}
    with sync_playwright() as p:
        br=p.chromium.launch(executable_path="/usr/bin/google-chrome")
        ctx=br.new_context(locale="ja-JP", viewport={"width":W,"height":H}, has_touch=True, is_mobile=True, device_scale_factor=2)
        ctx.add_init_script("sessionStorage.setItem('tango-splash-seen','1')")
        pg=ctx.new_page()
        def check(name):
            fit=pg.evaluate("document.documentElement.scrollHeight<=innerHeight+1")
            bad=pg.evaluate("""(sels)=>{const r=[];for(const s of sels){for(const e of document.querySelectorAll(s)){if(!e.offsetParent)continue;
              if(e.scrollWidth>e.clientWidth+1||e.scrollHeight>e.clientHeight+2){r.push(s+':'+e.textContent.trim().slice(0,10))}
              const p=e.closest('button,.stat,.tg-stat,.summary-ring-text')||e.parentElement; if(p){const a=e.getBoundingClientRect(),b=p.getBoundingClientRect(); if(a.right>b.right+1||a.left<b.left-1) r.push(s+' sticks out:'+e.textContent.trim().slice(0,10))}}}return [...new Set(r)]}""",SEL)
            pg.screenshot(path=f"/tmp/small-{tag}-{W}x{H}-{name}.png")
            out[name]=(fit,bad)
        pg.goto(f"http://127.0.0.1:{port}/"); pg.wait_for_timeout(2000)
        pg.tap(".tg-deck[data-deck='main']"); pg.wait_for_timeout(800); check("levels")
        pg.tap("#setup-tabs [data-tab='free']"); pg.tap(".mode-option[data-mode='reading']"); pg.tap(".level-button[data-size='10']"); pg.tap("#start-session"); pg.wait_for_timeout(400); check("study")
        pg.evaluate("showHome()"); pg.wait_for_timeout(400); pg.tap(".tg-deck[data-deck='main']"); pg.wait_for_timeout(800)
        pg.tap("#setup-tabs [data-tab='free']"); pg.tap(".mode-option[data-mode='flip']"); pg.tap(".level-button[data-size='10']"); pg.tap("#start-session"); pg.wait_for_timeout(400)
        for _ in range(40):
            if pg.evaluate("sessionFinished"): break
            pg.click("#remembered-button"); pg.wait_for_timeout(30)
        pg.wait_for_timeout(800); check("summary")
        br.close()
    return out
for W,H in [(375,667),(390,700),(390,750),(393,852)]:
    n=run(5055,W,H,"new")
    for k in n: print(f"{W}x{H} {k:8} fit={n[k][0]} {n[k][1]}")
