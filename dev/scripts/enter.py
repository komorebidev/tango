from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    br=p.chromium.launch(executable_path="/usr/bin/google-chrome"); errs=[]
    ctx=br.new_context(viewport={"width":390,"height":844}, has_touch=True, is_mobile=True, device_scale_factor=2)
    pg=ctx.new_page(); pg.on("pageerror", lambda e: errs.append(str(e)))
    pg.route("**/fonts.googleapis.com/**", lambda r: r.abort()); pg.route("**/cdn.jsdelivr.net/**", lambda r: r.abort())
    pg.goto("http://127.0.0.1:5055/"); pg.wait_for_timeout(2200)
    pg.tap(".tg-deck[data-deck='main']"); pg.wait_for_timeout(1200); pg.tap(".level-button[data-size='10']"); pg.wait_for_timeout(400)
    # find a card with reading length>=3
    for _ in range(10):
        item=pg.evaluate("currentDeck[currentIndex]")
        if len(item["reading"])>=3 and "、" not in item["reading"]: break
        pg.keyboard.press("ArrowRight"); pg.keyboard.press("ArrowRight"); pg.wait_for_timeout(200)
    print(item["word"], item["reading"])
    pg.screenshot(path="/tmp/preview/e0.png")
    pg.tap("#kana-input"); pg.evaluate("document.documentElement.style.setProperty('--vv-h','508px'); document.body.classList.add('kb-open')")
    pg.keyboard.type(item["reading"][:1]); pg.wait_for_timeout(300); pg.screenshot(path="/tmp/preview/e1.png")
    print("btn", pg.evaluate("[kanaCheck.disabled, kanaCheck.className]"))
    wrong=item["reading"][1:-1]+("あ" if item["reading"][-1]!="あ" else "い")
    pg.keyboard.type(wrong); pg.wait_for_timeout(400); pg.screenshot(path="/tmp/preview/e2.png")
    print("btn", pg.evaluate("[kanaCheck.disabled, kanaCheck.className, kanaStatus.textContent]"))
    pg.tap("#kana-check"); pg.wait_for_timeout(500); pg.screenshot(path="/tmp/preview/e3.png")
    print("after", pg.evaluate("[typedResult, kanaCheck.className, document.activeElement.id, kanaStatus.textContent]"))
    print(errs); br.close()
