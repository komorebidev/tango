from playwright.sync_api import sync_playwright
def vis(pg): return {k:pg.is_visible(sel) for k,sel in [("decks","#deck-section"),("levels","#level-section"),("study","#study-section"),("summary","#summary-section"),("loading","#loading"),("tabbar",".tg-tabbar")]}
with sync_playwright() as p:
    br=p.chromium.launch(executable_path="/usr/bin/google-chrome"); errs=[]
    pg=br.new_page(viewport={"width":390,"height":844})
    pg.on("pageerror", lambda e: errs.append(str(e))); pg.on("dialog", lambda d: d.accept())
    pg.route("**/fonts.googleapis.com/**", lambda r: r.abort()); pg.route("**/cdn.jsdelivr.net/**", lambda r: r.abort())
    pg.goto("http://127.0.0.1:5055/"); pg.wait_for_timeout(700)
    print("home", vis(pg)); pg.screenshot(path="/tmp/preview/flow-1-home.png")
    pg.click(".tg-deck[data-deck='main']"); pg.wait_for_timeout(300)
    print("after tap", vis(pg)); pg.screenshot(path="/tmp/preview/flow-2-levels.png")
    pg.click("#back-to-decks"); pg.wait_for_timeout(200); print("back", vis(pg))
    pg.click(".tg-deck[data-deck='main']"); pg.wait_for_timeout(300)
    pg.click(".level-button[data-size='10']"); pg.wait_for_timeout(300); print("session", vis(pg))
    pg.click("#exit-session-button"); pg.wait_for_timeout(300); print("exit", vis(pg))
    pg.click(".tg-deck[data-deck='main']"); pg.wait_for_timeout(300); pg.click(".level-button[data-size='10']"); pg.wait_for_timeout(200)
    for i in range(40):
        if pg.is_visible("#summary-section"): break
        pg.keyboard.press("ArrowRight"); pg.wait_for_timeout(40)
    print("summary", vis(pg))
    pg.click("#repeat-level-button"); pg.wait_for_timeout(200); print("repeat", vis(pg))
    for i in range(40):
        if pg.is_visible("#summary-section"): break
        pg.keyboard.press("ArrowRight"); pg.wait_for_timeout(40)
    pg.click("#restart-button"); pg.wait_for_timeout(200); print("restart", vis(pg))
    pg.click(".tg-deck[data-deck='school']"); pg.wait_for_timeout(800); print("other deck (missing locally)", vis(pg), pg.is_visible("#error-message"))
    print("errors", errs); br.close()
