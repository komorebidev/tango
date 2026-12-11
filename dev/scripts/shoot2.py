from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    br=p.chromium.launch(executable_path="/usr/bin/google-chrome"); errs=[]
    pg=br.new_page(viewport={"width":390,"height":844})
    pg.on("pageerror", lambda e: errs.append(str(e)))
    pg.route("**/fonts.googleapis.com/**", lambda r: r.abort()); pg.route("**/cdn.jsdelivr.net/**", lambda r: r.abort())
    pg.goto("http://127.0.0.1:5055/"); pg.wait_for_timeout(600)
    pg.screenshot(path="/tmp/shots/v2-home.png")
    pg.click(".tg-deck[data-deck='common']"); pg.wait_for_timeout(900); print('err:', pg.inner_text('#error-message')[:120]); pg.click(".tg-deck[data-deck='main']"); pg.wait_for_timeout(900)
    pg.wait_for_timeout(600); print("active:", pg.eval_on_selector(".tg-deck[aria-current='true']","e=>e.dataset.deck"), "scrollY", pg.evaluate("scrollY"))
    pg.click(".level-button[data-size='10']"); pg.wait_for_timeout(300)
    print("tabbar visible in session:", pg.is_visible(".tg-tabbar"), "decks visible:", pg.is_visible("#deck-section"))
    for i in range(40):
        if pg.is_visible("#summary-section"): break
        pg.keyboard.press("ArrowRight"); pg.wait_for_timeout(50)
    pg.wait_for_timeout(300); pg.screenshot(path="/tmp/shots/v2-summary.png")
    print("decks visible on summary:", pg.is_visible("#deck-section"))
    pg.click("#restart-button"); pg.wait_for_timeout(300)
    print("decks back:", pg.is_visible("#deck-section"), pg.inner_text(".tg-deck[data-deck='common'] [data-role='percent']"))
    print("errors", errs); br.close()
