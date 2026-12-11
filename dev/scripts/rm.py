from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    br=p.chromium.launch(executable_path="/usr/bin/google-chrome")
    for rm in ["no-preference","reduce"]:
        pg=br.new_page(viewport={"width":390,"height":844}, reduced_motion=rm)
        pg.route("**/fonts.googleapis.com/**", lambda r: r.abort())
        pg.route("**/api/vocabulary/hint/start", lambda r: r.fulfill(status=202, content_type="application/json", body='{"job_id":"j1","status_url":"/api/fakejob/j1","stage":"inference"}'))
        pg.route("**/api/fakejob/**", lambda r: r.fulfill(status=200, content_type="application/json", body='{"status":"running","stage":"inference","elapsed_seconds":3}'))
        pg.goto("http://127.0.0.1:5055/"); pg.wait_for_timeout(500)
        pg.click(".tg-deck[data-deck='main']"); pg.click(".level-button[data-size='10']"); pg.click("#example-hint-button"); pg.wait_for_timeout(1000)
        print(rm, pg.eval_on_selector_all("#example-hint-dots span","els=>els.map(e=>getComputedStyle(e).animationName+' '+getComputedStyle(e).animationDelay)"))
    br.close()
