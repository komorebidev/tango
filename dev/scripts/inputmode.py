from playwright.sync_api import sync_playwright
R=[]
def ok(n,c,e=""): R.append(bool(c)); print("PASS" if c else "FAIL", n, e)
with sync_playwright() as p:
    br=p.chromium.launch(executable_path="/usr/bin/google-chrome")
    ctx=br.new_context(locale="ja-JP", viewport={"width":393,"height":852}, has_touch=True, is_mobile=True, device_scale_factor=2)
    ctx.add_init_script("sessionStorage.setItem('tango-splash-seen','1')")
    errs=[]; pg=ctx.new_page(); pg.on("pageerror", lambda e: errs.append(str(e)))
    pg.goto("http://127.0.0.1:5055/"); pg.wait_for_timeout(2000)
    pg.tap(".tg-deck[data-deck='main']"); pg.wait_for_timeout(800)
    pg.tap(".mode-option[data-mode='reading']"); pg.tap(".level-button[data-size='10']"); pg.tap("#start-session"); pg.wait_for_timeout(500)
    ok("only わからない shown", not pg.is_visible("#remembered-button") and pg.inner_text("#missed-button")=="わからない")
    ok("hint text", "わからない" in pg.inner_text("#study-hint"), pg.inner_text("#study-hint"))
    pg.screenshot(path="/tmp/im-start.png")
    # swipe right does nothing
    box=pg.query_selector("#flashcard").bounding_box(); y=box["y"]+box["height"]/2
    pg.evaluate("document.activeElement && document.activeElement.blur()")
    pg.keyboard.press("ArrowRight"); pg.wait_for_timeout(300)
    ok("→ key does nothing", pg.evaluate("currentIndex")==0)
    pg.tap("#word"); pg.wait_for_timeout(200)
    ok("tap card doesn't reveal", not pg.evaluate("answerRevealed"))
    # wrong
    target=pg.evaluate("kanaExpected[0]"); w=pg.evaluate("currentDeck[0].word")
    pg.tap("#kana-input"); pg.keyboard.type(target[:-1]+("あ" if target[-1]!="あ" else "い")); pg.keyboard.press("Enter"); pg.wait_for_timeout(300)
    ok("wrong mark visible before moving on", pg.evaluate("currentIndex")==0 and pg.query_selector("#kana-mark .is-wrong") is not None)
    pg.wait_for_timeout(600)
    ok("wrong → next card + pop-up with yours", pg.evaluate("currentIndex")==1 and pg.evaluate("missedDialog.open") and pg.inner_text("#missed-dialog-word")==w and "あなた" in pg.inner_text("#missed-dialog-yours"), pg.inner_text("#missed-dialog-yours"))
    pg.screenshot(path="/tmp/im-wrong.png")
    pg.evaluate("missedDialog.close()"); pg.wait_for_timeout(200)
    # correct
    t2=pg.evaluate("kanaExpected[0]")
    pg.tap("#kana-input"); pg.keyboard.type(t2); pg.wait_for_timeout(600)
    ok("correct → next card + flash meaning", pg.evaluate("currentIndex")==2 and pg.query_selector(".reading-flash .is-en") is not None)
    pg.screenshot(path="/tmp/im-correct.png")
    # give up
    w3=pg.evaluate("currentDeck[2].word")
    pg.tap("#missed-button"); pg.wait_for_timeout(400)
    ok("わからない → next + pop-up without yours", pg.evaluate("currentIndex")==3 and pg.evaluate("missedDialog.open") and pg.inner_text("#missed-dialog-word")==w3 and pg.evaluate("document.getElementById('missed-dialog-yours').classList.contains('hidden')"))
    pg.evaluate("missedDialog.close()")
    log=pg.evaluate("TangoLog.read().answers")
    ok("log: wrong, right, wrong", [a[3] for a in log]==[0,1,0], str([a[3] for a in log]))
    ok("no errors", not errs, errs)
    # flip mode unchanged
    pg.on("dialog", lambda d: d.accept()); pg.evaluate("showHome()"); pg.wait_for_timeout(400); pg.tap(".tg-deck[data-deck='main']"); pg.wait_for_timeout(800)
    pg.tap(".mode-option[data-mode='flip']"); pg.tap(".level-button[data-size='10']"); pg.tap("#start-session"); pg.wait_for_timeout(400)
    ok("flip keeps 覚えた / もう一回", pg.is_visible("#remembered-button") and pg.inner_text("#missed-button")=="もう一回")
    br.close()
print("SUMMARY", sum(R), "/", len(R))
