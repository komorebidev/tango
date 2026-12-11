from playwright.sync_api import sync_playwright
import re, json
JP=re.compile(r'[぀-ヿ㐀-鿿]+')
def scan(pg):
    return [t for t in pg.evaluate("""()=>{const out=[];const w=document.createTreeWalker(document.body,NodeFilter.SHOW_TEXT);while(w.nextNode()){const n=w.currentNode,p=n.parentElement;if(!p||p.closest('.hidden,script,style,[lang=ja]'))continue;if(getComputedStyle(p).display==='none')continue;out.push(n.textContent)}document.querySelectorAll('[aria-label],[placeholder]').forEach(e=>{if(!e.closest('[lang=ja]'))out.push('@'+(e.getAttribute('aria-label')||e.getAttribute('placeholder')))});return out}""") if JP.search(t)]
with sync_playwright() as p:
    br=p.chromium.launch(executable_path="/usr/bin/google-chrome")
    ctx=br.new_context(locale="en-GB", viewport={"width":393,"height":852}, service_workers="block")
    ctx.add_init_script("sessionStorage.setItem('tango-splash-seen','1')")
    pg=ctx.new_page(); errs=[]; pg.on("pageerror", lambda e: errs.append(str(e)))
    pg.goto("http://127.0.0.1:5072/"); pg.wait_for_timeout(3000); print("home", scan(pg))
    pg.click("[data-deck-more]"); pg.wait_for_timeout(500); print("menu", scan(pg)); pg.screenshot(path="/tmp/en-menu.png")
    pg.keyboard.press("Escape"); pg.goto("http://127.0.0.1:5072/"); pg.wait_for_timeout(2500)
    pg.click("#deck-new"); pg.wait_for_timeout(500); print("new", scan(pg))
    pg.goto("http://127.0.0.1:5072/settings"); pg.wait_for_timeout(1500); print("settings", scan(pg)); pg.screenshot(path="/tmp/en-settings.png")
    pg.click("#account-delete"); pg.wait_for_timeout(400); print("delete", scan(pg))
    pg.goto("http://127.0.0.1:5073/"); pg.wait_for_timeout(1500); print("stranger", pg.url, scan(pg))
    r=pg.evaluate("fetch('/api/decks').then(r=>r.json())"); print("api", r)
    print("errors", errs); br.close()
