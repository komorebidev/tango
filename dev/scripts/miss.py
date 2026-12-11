from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    br=p.chromium.launch(executable_path="/usr/bin/google-chrome"); errs=[]
    ctx=br.new_context(viewport={"width":390,"height":844}, has_touch=True, is_mobile=True, device_scale_factor=2)
    pg=ctx.new_page(); pg.on("pageerror", lambda e: errs.append(str(e)))
    pg.route("**/fonts.googleapis.com/**", lambda r: r.abort()); pg.route("**/cdn.jsdelivr.net/**", lambda r: r.abort())
    pg.goto("http://127.0.0.1:5055/"); pg.wait_for_timeout(2200)
    pg.tap(".tg-deck[data-deck='main']"); pg.wait_for_timeout(1200); pg.tap(".level-button[data-size='10']"); pg.wait_for_timeout(400)
    first=pg.evaluate("currentDeck[currentIndex].word")
    box=pg.query_selector("#flashcard").bounding_box(); cx,cy=box["x"]+box["width"]/2, box["y"]+box["height"]/2
    cdp=ctx.new_cdp_session(pg)
    def t(tp,x,y): cdp.send("Input.dispatchTouchEvent",{"type":tp,"touchPoints":[] if tp=="touchEnd" else [{"x":x,"y":y}]})
    t("touchStart",cx,cy)
    for dx in range(0,160,15): t("touchMove",cx-dx,cy); pg.wait_for_timeout(15)
    t("touchEnd",cx-160,cy); pg.wait_for_timeout(700)
    print("first", first, "now", pg.evaluate("[currentIndex, currentDeck[currentIndex].word, answerShownAsFeedback, missedThisRound.map(x=>x.word)]"))
    pg.screenshot(path="/tmp/preview/m1.png")
    pg.tap("#missed-strip"); pg.wait_for_timeout(400); pg.screenshot(path="/tmp/preview/m2.png")
    print("dialog open", pg.evaluate("missedDialog.open"))
    pg.tap("#missed-dialog-close"); pg.wait_for_timeout(300)
    print("dialog open", pg.evaluate("missedDialog.open"), "strip", pg.evaluate("missedStrip.className"))
    # strip auto-hide
    pg.click("#missed-button"); pg.wait_for_timeout(300); print("strip shown", pg.evaluate("missedStrip.className"))
    pg.evaluate("document.documentElement.style.setProperty('--vv-h','508px'); document.body.classList.add('kb-open')"); pg.wait_for_timeout(300)
    pg.screenshot(path="/tmp/preview/m3.png")
    pg.wait_for_timeout(4800); print("after 5s", pg.evaluate("missedStrip.className"))
    print(errs); br.close()
