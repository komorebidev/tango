from playwright.sync_api import sync_playwright
import json, sys
R=[]
def ok(name, cond, extra=""):
    R.append((name, bool(cond), extra)); print(("PASS" if cond else "FAIL"), name, extra)
with sync_playwright() as p:
    br=p.chromium.launch(executable_path="/usr/bin/google-chrome")
    ctx=br.new_context(viewport={"width":390,"height":844}, has_touch=True, is_mobile=True, device_scale_factor=2)
    errs=[]
    pg=ctx.new_page(); pg.on("pageerror", lambda e: errs.append(str(e))); pg.on("dialog", lambda d: d.accept())
    pg.goto("http://127.0.0.1:5055/"); pg.wait_for_timeout(2500)
    ok("home loads, splash gone", pg.query_selector("#splash") is None)
    ok("sw registered", pg.evaluate("navigator.serviceWorker.getRegistration().then(r=>!!r)"))
    pg.screenshot(path="/tmp/preview/t-home.png")
    # --- meaning mode
    pg.tap(".tg-deck[data-deck='main']"); pg.wait_for_timeout(1200)
    pg.screenshot(path="/tmp/preview/t-levels.png", full_page=True)
    pg.tap(".mode-option[data-mode='meaning']"); pg.tap(".level-button[data-size='10']"); pg.tap("#start-session"); pg.wait_for_timeout(400)
    item=pg.evaluate("currentDeck[currentIndex]")
    ok("meaning prompt shows English", pg.evaluate("wordElement.textContent")==item["meaning"], item["meaning"])
    ok("speaker hidden in meaning mode", pg.evaluate("speakWordButton.classList.contains('hidden')"))
    pg.screenshot(path="/tmp/preview/t-meaning.png")
    pg.tap("#kana-input"); pg.keyboard.type(item["reading"].split("、")[0]); pg.wait_for_timeout(400)
    ok("meaning typed correct → word revealed", pg.evaluate("wordElement.textContent")==item["word"] and pg.evaluate("typedResult")=="correct")
    log=pg.evaluate("TangoLog.read().answers")
    ok("answer logged", len(log)==1 and log[0][3]==1 and log[0][4]=="meaning", str(log))
    pg.tap("#exit-session-button"); pg.wait_for_timeout(300)
    # --- kanji mode
    pg.tap(".tg-deck[data-deck='main']"); pg.wait_for_timeout(500)
    pg.tap(".mode-option[data-mode='kanji']"); pg.tap(".level-button[data-size='10']"); pg.tap("#start-session"); pg.wait_for_timeout(400)
    item=pg.evaluate("currentDeck[currentIndex]")
    n=pg.evaluate("choiceGrid.querySelectorAll('.choice-button').length")
    ok("kanji mode shows 4 choices + kana prompt", n==4 and pg.evaluate("wordElement.classList.contains('is-kana')"), f"{n}")
    pg.screenshot(path="/tmp/preview/t-kanji.png")
    wrong=pg.evaluate("[...choiceGrid.querySelectorAll('.choice-button')].find(b=>b.dataset.word!==currentDeck[currentIndex].word).dataset.word")
    before=pg.evaluate("currentDeck.length")
    pg.click(f".choice-button[data-word='{wrong}']"); pg.wait_for_timeout(400)
    ok("kanji wrong → requeued", pg.evaluate("currentDeck.length")==before+1 and pg.evaluate("currentDeck.some((c,i)=>i>currentIndex&&c.__repeat&&c.word===currentDeck[currentIndex].word)"), pg.evaluate("choiceStatus.textContent"))
    pg.screenshot(path="/tmp/preview/t-kanji-wrong.png")
    # advance until repeat shows
    found=False
    for _ in range(8):
        pg.click("#remembered-button"); pg.wait_for_timeout(120)
        if pg.evaluate("currentDeck[currentIndex] && currentDeck[currentIndex].__repeat"): found=True; break
        pg.click(".choice-button.is-correct") if False else None
        # answer current card correctly via right choice then next
        pg.evaluate("chooseOption(currentDeck[currentIndex].word)"); pg.wait_for_timeout(100)
    ok("repeat card returns with badge", found and not pg.evaluate("repeatBadge.classList.contains('hidden')"))
    pg.screenshot(path="/tmp/preview/t-repeat.png")
    pg.evaluate("chooseOption(currentDeck[currentIndex].word)"); pg.wait_for_timeout(100)
    ok("repeat answered right → out of review", item["word"] not in pg.evaluate("missedThisRound.map(x=>x.word)"))
    # finish session
    for _ in range(40):
        if pg.evaluate("sessionFinished"): break
        if pg.evaluate("cardMode")=="kanji" and not pg.evaluate("answerShownAsFeedback"):
            pg.evaluate("chooseOption(currentDeck[currentIndex].word)")
        else:
            pg.click("#remembered-button")
        pg.wait_for_timeout(60)
    pg.wait_for_timeout(1000)
    ok("summary shown", not pg.evaluate("summarySection.classList.contains('hidden')"))
    ok("summary missed list has word", item["word"] in pg.inner_text("#summary-missed"))
    ok("session logged", len(pg.evaluate("TangoLog.read().sessions"))==1)
    pg.screenshot(path="/tmp/preview/t-summary.png", full_page=True)
    pg.click(".summary-missed-row"); pg.wait_for_timeout(300)
    ok("summary row opens answer", pg.evaluate("missedDialog.open")); pg.click("#missed-dialog-close")
    # --- reading mode swipe-left strip text
    pg.click("#restart-button"); pg.wait_for_timeout(300)
    pg.tap(".tg-deck[data-deck='main']"); pg.wait_for_timeout(500)
    pg.tap(".mode-option[data-mode='reading']"); pg.tap(".level-button[data-size='10']"); pg.tap("#start-session"); pg.wait_for_timeout(300)
    pg.click("#missed-button"); pg.wait_for_timeout(300)
    ok("card shows again-note", "もう一度" in pg.inner_text("#missed-dialog-again"), pg.inner_text("#missed-dialog-again"))
    pg.screenshot(path="/tmp/preview/t-strip.png")
    pg.tap("#exit-session-button"); pg.wait_for_timeout(300)
    # --- random
    pg.tap(".tg-deck[data-deck='main']"); pg.wait_for_timeout(500)
    pg.tap('#random-start'); pg.wait_for_timeout(900)
    ok("random overlay visible", not pg.evaluate("modeReveal.classList.contains('hidden')"))
    pg.screenshot(path="/tmp/preview/t-random-spin.png")
    pg.wait_for_timeout(800); pg.screenshot(path="/tmp/preview/t-random-land.png")
    pg.wait_for_timeout(1500)
    ok("random overlay gone, mode set", pg.evaluate("modeReveal.classList.contains('hidden')") and pg.evaluate("sessionMode") in ("reading","meaning","kanji","flip"), pg.evaluate("sessionMode"))
    pg.tap("#exit-session-button"); pg.wait_for_timeout(300)
    # --- weak deck
    pg.evaluate("""(()=>{const it=originalDeck[3]; for(let i=0;i<3;i++) TangoLog.recordAnswer('main', it, false, 'reading');})()""")
    pg.evaluate("showHome()"); pg.wait_for_timeout(200)
    ok("weak deck visible", not pg.evaluate("weakDeckButton.classList.contains('hidden')"), pg.inner_text("#weak-deck"))
    ok("streak shown", not pg.evaluate("document.getElementById('streak-line').classList.contains('hidden')"))
    pg.screenshot(path="/tmp/preview/t-home2.png")
    pg.tap("#weak-deck"); pg.wait_for_timeout(600)
    ok("weak deck opens levels", not pg.evaluate("levelSection.classList.contains('hidden')") and pg.evaluate("activeDeckId")=="weak", pg.inner_text("#active-deck-label"))
    pg.tap(".mode-option[data-mode='reading']"); pg.tap(".level-button[data-size='10']"); pg.tap("#start-session"); pg.wait_for_timeout(300)
    ok("weak session runs", pg.evaluate("currentDeck.length")>=1 and pg.evaluate("deckChipName.textContent")=="My vocabulary", pg.evaluate("deckChipName.textContent"))
    pg.tap("#exit-session-button"); pg.wait_for_timeout(300)
    # --- stats
    pg.goto("http://127.0.0.1:5055/stats"); pg.wait_for_timeout(1500)
    ok("stats renders", "記録" in pg.inner_text("h1") and pg.query_selector_all(".heat-day.l1, .heat-day.l2, .heat-day.l3, .heat-day.l4") and pg.query_selector(".week-day.is-today"), pg.inner_text(".streak-banner"))
    pg.screenshot(path="/tmp/preview/t-stats.png", full_page=True)
    # --- offline
    pg.goto("http://127.0.0.1:5055/"); pg.wait_for_timeout(2000)
    ctx.set_offline(True)
    pg.reload(); pg.wait_for_timeout(2500)
    ok("offline: page loads from cache", pg.query_selector("#deck-stack") is not None)
    ok("offline banner", pg.evaluate("document.body.classList.contains('is-offline')"))
    pg.screenshot(path="/tmp/preview/t-offline.png")
    pg.tap(".tg-deck[data-deck='main']"); pg.wait_for_timeout(1200)
    ok("offline: deck opens", not pg.evaluate("levelSection.classList.contains('hidden')"), pg.inner_text("#error-message") if pg.query_selector("#error-message") else "")
    pg.tap(".mode-option[data-mode='reading']"); pg.tap(".level-button[data-size='10']"); pg.tap("#start-session"); pg.wait_for_timeout(300)
    ok("offline: AI note visible", pg.is_visible(".ai-offline-note"))
    pg.screenshot(path="/tmp/preview/t-offline-study.png")
    ctx.set_offline(False)
    print("ERRORS", errs)
    ok("no page errors", not errs, str(errs))
    # desktop pass
    d=br.new_page(viewport={"width":1280,"height":900}); derr=[]; d.on("pageerror", lambda e: derr.append(str(e)))
    d.goto("http://127.0.0.1:5055/"); d.wait_for_timeout(2300)
    d.click(".tg-deck[data-deck='main']"); d.wait_for_timeout(1000); d.click(".mode-option[data-mode='kanji']"); d.click(".level-button[data-size='10']"); d.click("#start-session"); d.wait_for_timeout(300)
    d.keyboard.press("1"); d.wait_for_timeout(200)
    ok("desktop: number key picks a choice", d.evaluate("choiceGrid.classList.contains('is-done')"))
    d.screenshot(path="/tmp/preview/t-desktop.png")
    d.goto("http://127.0.0.1:5055/stats"); d.wait_for_timeout(1200); d.screenshot(path="/tmp/preview/t-desktop-stats.png", full_page=True)
    ok("desktop no errors", not derr, str(derr))
    br.close()
print("SUMMARY", sum(1 for r in R if r[1]), "/", len(R))
