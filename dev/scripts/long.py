from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    br=p.chromium.launch(executable_path="/usr/bin/google-chrome"); errs=[]
    for vp in [(390,844),(1280,900)]:
        pg=br.new_page(viewport={"width":vp[0],"height":vp[1]})
        pg.on("pageerror", lambda e: errs.append(str(e)))
        pg.route("**/fonts.googleapis.com/**", lambda r: r.abort()); pg.route("**/cdn.jsdelivr.net/**", lambda r: r.abort())
        pg.goto("http://127.0.0.1:5055/"); pg.wait_for_timeout(2200)
        pg.click(".tg-deck[data-deck='main']"); pg.wait_for_timeout(1200); pg.click(".level-button[data-size='10']"); pg.wait_for_timeout(300)
        pg.evaluate("wordElement.textContent='意思表示する'; wordElement.style.setProperty('--len','6')")
        r=pg.evaluate("[getComputedStyle(wordElement).fontSize, wordElement.getBoundingClientRect().height, document.activeElement.id]")
        print(vp, r)
        pg.keyboard.press("ArrowRight"); pg.wait_for_timeout(300); print("after arrow feedback", pg.evaluate("answerShownAsFeedback"))
        pg.keyboard.press("ArrowRight"); pg.wait_for_timeout(300); print("idx", pg.evaluate("currentIndex"))
        pg.screenshot(path=f"/tmp/preview/desk-{vp[0]}.png")
    print(errs); br.close()
