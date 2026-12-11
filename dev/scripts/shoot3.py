from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    br=p.chromium.launch(executable_path="/usr/bin/google-chrome")
    for sch in ["light","dark"]:
        pg=br.new_page(viewport={"width":390,"height":844}, color_scheme=sch)
        pg.route("**/fonts.googleapis.com/**", lambda r: r.abort()); pg.route("**/cdn.jsdelivr.net/**", lambda r: r.abort())
        pg.goto("http://127.0.0.1:5055/"); pg.wait_for_timeout(600)
        pg.screenshot(path=f"/tmp/preview/tabbar-{sch}.png", clip={"x":0,"y":600,"width":390,"height":244})
    br.close()
