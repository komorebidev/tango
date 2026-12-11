from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    br=p.chromium.launch(executable_path="/usr/bin/google-chrome")
    pg=br.new_page(viewport={"width":390,"height":844}); errs=[]; pg.on("pageerror", lambda e: errs.append(str(e)))
    pg.goto("http://127.0.0.1:5055/"); pg.wait_for_timeout(2500)
    anim0=pg.evaluate("getComputedStyle(document.querySelector('#home-mascot svg')).animationName")
    pg.click("#home-mascot"); pg.wait_for_timeout(100)
    anim1=pg.evaluate("getComputedStyle(document.querySelector('#home-mascot svg')).animationName")
    print("idle:", anim0, "| after tap:", anim1, "| url:", pg.url)
    pg.goto("http://127.0.0.1:5055/mascot"); pg.wait_for_timeout(500); pg.click("#preview-art"); pg.wait_for_timeout(100)
    print("picker tap:", pg.evaluate("getComputedStyle(document.querySelector('#preview-art svg')).animationName"))
    print("errors", errs); br.close()
