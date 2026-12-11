from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    br=p.chromium.launch(executable_path="/usr/bin/google-chrome")
    pg=br.new_page(viewport={"width":390,"height":844})
    pg.route("**/fonts.googleapis.com/**", lambda r: r.abort()); pg.route("**/cdn.jsdelivr.net/**", lambda r: r.abort())
    pg.goto("http://127.0.0.1:5055/"); pg.wait_for_timeout(2200)
    pg.click(".tg-deck[data-deck='main']"); pg.wait_for_timeout(1200); pg.click(".level-button[data-size='10']"); pg.wait_for_timeout(600)
    pg.evaluate("wordElement.textContent='意思表示する'; wordElement.style.setProperty('--len','6')")
    pg.wait_for_timeout(500)
    print(pg.evaluate("[getComputedStyle(wordElement).getPropertyValue('--len'), getComputedStyle(wordElement).getPropertyValue('--fit'), getComputedStyle(wordElement).fontSize, wordElement.getBoundingClientRect().height]"))
    pg.screenshot(path="/tmp/preview/long.png")
    br.close()
