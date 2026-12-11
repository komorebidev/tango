from playwright.sync_api import sync_playwright
R=[]
def ok(n,c,x=""): R.append(c); print("PASS" if c else "FAIL", n, x)
with sync_playwright() as p:
    br=p.chromium.launch(executable_path="/usr/bin/google-chrome")
    ctx=br.new_context(locale="ja-JP", viewport={"width":390,"height":844}, has_touch=True, is_mobile=True, device_scale_factor=2)
    pg=ctx.new_page(); errs=[]; pg.on("pageerror", lambda e: errs.append(str(e))); pg.on("dialog", lambda d: d.accept())
    pg.goto("http://127.0.0.1:5055/"); pg.wait_for_timeout(2800)
    ok("default choice random", pg.evaluate("TangoMascot.getChoice()")=="random")
    ok("home mascot shown", pg.evaluate("!document.getElementById('home-mascot').classList.contains('hidden') && !!document.querySelector('#home-mascot svg')"))
    w1=pg.inner_text("#bubble-word"); ok("bubble word from main", w1 in pg.evaluate("mainDeckWords.map(x=>x.word)"), w1)
    pg.screenshot(path="/tmp/preview/x-home.png")
    pg.click("#bubble-next"); w2=pg.inner_text("#bubble-word"); ok("↻ changes word", w2!=w1, w2)
    pg.reload(); pg.wait_for_timeout(2500); ok("reload shows a word", pg.inner_text("#bubble-word")!="")
    # deck colors
    bg=pg.evaluate("getComputedStyle(document.querySelector('[data-deck=stations]')).backgroundColor")
    ok("stations deck is cocoa", bg=="rgb(110, 75, 62)", bg)
    # mascot page
    pg.goto("http://127.0.0.1:5055/mascot"); pg.wait_for_timeout(800)
    ok("picker has 8 options", len(pg.query_selector_all(".choice"))==8)
    pg.screenshot(path="/tmp/preview/x-picker.png", full_page=True)
    pg.click(".choice[data-value=owl]"); pg.wait_for_timeout(200)
    ok("owl saved", pg.evaluate("TangoMascot.getChoice()")=="owl" and "ふくろう" in pg.inner_text("#preview-name"))
    pg.screenshot(path="/tmp/preview/x-picker-owl.png", full_page=True)
    pg.goto("http://127.0.0.1:5055/"); pg.wait_for_timeout(2500)
    ok("home uses owl", pg.evaluate("TangoMascot.current()")=="owl" and pg.query_selector("#home-mascot svg") is not None)
    # summary with mascot
    pg.tap(".tg-deck[data-deck='main']"); pg.wait_for_timeout(600)
    pg.tap(".mode-option[data-mode='flip']"); pg.tap(".level-button[data-size='10']"); pg.tap("#start-session"); pg.wait_for_timeout(300)
    for _ in range(40):
        if pg.evaluate("sessionFinished"): break
        pg.click("#remembered-button"); pg.wait_for_timeout(40)
    pg.wait_for_timeout(900)
    ok("summary mascot cheer", pg.inner_text("#summary-title")=="やったね！" and pg.query_selector("#summary-mascot svg") is not None)
    pg.screenshot(path="/tmp/preview/x-summary.png")
    # none
    pg.evaluate("TangoMascot.setChoice('none')"); pg.goto("http://127.0.0.1:5055/"); pg.wait_for_timeout(2500)
    ok("none hides home mascot, bubble stays", pg.evaluate("document.getElementById('home-mascot').classList.contains('hidden')") and pg.inner_text("#bubble-word")!="")
    pg.screenshot(path="/tmp/preview/x-home-none.png")
    pg.goto("http://127.0.0.1:5055/stats"); pg.wait_for_timeout(1200)
    ok("stats settings row", pg.query_selector("a.mascot-row[href=\"/settings\"]") is not None)
    ok("no errors", not errs, str(errs))
    br.close()
print("SUMMARY", sum(R), "/", len(R))
