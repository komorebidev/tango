from playwright.sync_api import sync_playwright
import re, json
JP=re.compile(r'[぀-ヿ㐀-鿿！-～]+')
found={}
def scan(pg, where):
    data=pg.evaluate("""()=>{const out=[];const w=document.createTreeWalker(document.body,NodeFilter.SHOW_TEXT);
      while(w.nextNode()){const n=w.currentNode;const p=n.parentElement;if(!p)continue;const cs=getComputedStyle(p);
        if(cs.display==='none'||cs.visibility==='hidden'||p.closest('.hidden,[hidden],script,style,template'))continue;
        if(p.closest('[lang=ja]'))continue; out.push(n.textContent)}
      document.querySelectorAll('[aria-label],[placeholder],[title]').forEach(e=>{['aria-label','placeholder','title'].forEach(a=>{const v=e.getAttribute(a);if(v&&!e.closest('[lang=ja]'))out.push('@'+a+':'+v)})});
      out.push('@title:'+document.title);return out}""")
    for t in data:
        if JP.search(t): found.setdefault(where,set()).add(t.strip()[:80])
with sync_playwright() as p:
    br=p.chromium.launch(executable_path="/usr/bin/google-chrome")
    ctx=br.new_context(locale="en-US", viewport={"width":393,"height":852}, has_touch=True, is_mobile=True, service_workers="block")
    ctx.add_init_script("sessionStorage.setItem('tango-splash-seen','1')")
    pg=ctx.new_page(); errs=[]; pg.on("pageerror", lambda e: errs.append(str(e))); pg.on("dialog", lambda d: d.accept())
    pg.goto("http://127.0.0.1:5055/"); pg.wait_for_timeout(2500); scan(pg,"home")
    pg.tap(".tg-deck[data-deck='stations']"); pg.wait_for_timeout(1200); scan(pg,"setup-stations")
    pg.evaluate("showHome()"); pg.wait_for_timeout(300)
    pg.tap(".tg-deck[data-deck='main']"); pg.wait_for_timeout(1000); scan(pg,"setup")
    for mode in ["reading","meaning","kanji","flip"]:
        pg.evaluate("showHome()"); pg.wait_for_timeout(300); pg.tap(".tg-deck[data-deck='main']"); pg.wait_for_timeout(800)
        pg.tap(f".mode-option[data-mode='{mode}']"); pg.tap(".level-button[data-size='10']"); pg.tap("#start-session"); pg.wait_for_timeout(500)
        scan(pg,"study-"+mode)
        pg.tap("#missed-button"); pg.wait_for_timeout(500); scan(pg,"missed-"+mode)
        pg.evaluate("missedDialog.open && missedDialog.close()")
    for _ in range(60):
        if pg.evaluate("sessionFinished"): break
        pg.click("#remembered-button"); pg.wait_for_timeout(40)
    pg.wait_for_timeout(900); scan(pg,"summary")
    for path in ["/stats","/settings","/mascot","/add-vocabulary","/vocabulary-search","/reading"]:
        pg.goto("http://127.0.0.1:5055"+path); pg.wait_for_timeout(1500); scan(pg,path)
    print(json.dumps({k:sorted(v) for k,v in found.items()},ensure_ascii=False,indent=1)); print("errors",errs)
    pg.goto("http://127.0.0.1:5055/"); pg.wait_for_timeout(2000); pg.screenshot(path="/tmp/en-home.png")
    pg.tap(".tg-deck[data-deck='main']"); pg.wait_for_timeout(800); pg.screenshot(path="/tmp/en-setup.png")
    pg.tap(".mode-option[data-mode='reading']"); pg.tap(".level-button[data-size='10']"); pg.tap("#start-session"); pg.wait_for_timeout(500); pg.screenshot(path="/tmp/en-study.png")
    br.close()
