from playwright.sync_api import sync_playwright
import sys
H=int(sys.argv[1]) if len(sys.argv)>1 else 750
with sync_playwright() as p:
    br=p.chromium.launch(executable_path="/usr/bin/google-chrome")
    ctx=br.new_context(locale="en-US", viewport={"width":390,"height":H}, has_touch=True, is_mobile=True, device_scale_factor=2)
    ctx.add_init_script("sessionStorage.setItem('tango-splash-seen','1')")
    pg=ctx.new_page(); errs=[]; pg.on("pageerror", lambda e: errs.append(str(e))); pg.on("dialog", lambda d: d.accept())
    def sh(name):
        r=pg.evaluate("[document.documentElement.scrollHeight, innerHeight]"); print(name, "scrollHeight", r[0], "viewport", r[1], "OVER" if r[0]>r[1]+1 else "fits")
        pg.screenshot(path=f"/tmp/preview/fit-{name}.png", full_page=True)
    pg.goto("http://127.0.0.1:5055/"); pg.wait_for_timeout(2500); sh("home")
    pg.evaluate("[...document.querySelectorAll('.bubble-choice')][0].click()"); pg.wait_for_timeout(300); sh("home-answered")
    pg.tap(".tg-deck[data-deck='main']"); pg.wait_for_timeout(800); sh("levels")
    pg.tap("#setup-tabs [data-tab='free']"); pg.wait_for_timeout(200); sh("levels-free")   # 自由に練習 (2026-12-18)
    pg.tap("#setup-tabs [data-tab='free']"); pg.tap(".mode-option[data-mode='reading']"); pg.tap(".level-button[data-size='10']"); pg.tap("#start-session"); pg.wait_for_timeout(400); sh("study")
    pg.tap("#exit-session-button"); pg.wait_for_timeout(800)   # ‹ goes back to どう練習する？ (2026-12-12)
    pg.tap("#setup-tabs [data-tab='free']"); pg.tap(".mode-option[data-mode='flip']"); pg.tap(".level-button[data-size='10']"); pg.tap("#start-session"); pg.wait_for_timeout(400); sh("study-flip")
    pg.click("#remembered-button"); pg.wait_for_timeout(300); sh("study-answer")
    for _ in range(40):
        if pg.evaluate("sessionFinished"): break
        pg.click("#remembered-button"); pg.wait_for_timeout(30)
    pg.wait_for_timeout(800); sh("summary")
    pg.evaluate("showHome()"); pg.tap(".tg-deck[data-deck='stations']"); pg.wait_for_timeout(1200); sh("levels-stations")
    pg.tap("#setup-tabs [data-tab='free']"); pg.wait_for_timeout(200); sh("levels-stations-free")
    pg.goto("http://127.0.0.1:5055/stats"); pg.wait_for_timeout(1000); sh("stats")
    pg.goto("http://127.0.0.1:5055/settings"); pg.wait_for_timeout(800); sh("settings")
    print("errors", errs); br.close()
