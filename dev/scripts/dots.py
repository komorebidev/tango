from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    br=p.chromium.launch(executable_path="/usr/bin/google-chrome"); errs=[]
    for sch in ["light","dark"]:
        pg=br.new_page(viewport={"width":390,"height":844},color_scheme=sch)
        pg.on("pageerror", lambda e: errs.append(str(e)))
        pg.route("**/fonts.googleapis.com/**", lambda r: r.abort())
        # fake AI job endpoints so the real code path runs and stays "in progress"
        pg.route("**/api/vocabulary/hint/start", lambda r: r.fulfill(status=202, content_type="application/json", body='{"job_id":"j1","status_url":"/api/fakejob/j1","stage":"inference"}'))
        pg.route("**/api/fakejob/**", lambda r: r.fulfill(status=200, content_type="application/json", body='{"status":"running","stage":"inference","elapsed_seconds":3}'))
        pg.goto("http://127.0.0.1:5055/"); pg.wait_for_timeout(600)
        pg.click(".tg-deck[data-deck='main']"); pg.wait_for_timeout(200)
        pg.click(".level-button[data-size='10']"); pg.wait_for_timeout(200)
        pg.click("#example-hint-button"); pg.wait_for_timeout(1200)
        el=pg.query_selector("#example-hint-panel")
        print(sch, "dots visible:", pg.is_visible("#example-hint-dots"), "status:", repr(pg.inner_text("#example-hint-status")))
        el.screenshot(path=f"/tmp/preview/dots-hint-{sch}.png")
    print("errors", errs); br.close()
