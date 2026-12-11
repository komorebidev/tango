from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    br=p.chromium.launch(executable_path="/usr/bin/google-chrome")
    for nm,vp,sch in [("phone",{"width":390,"height":844},"light"),("phone-dark",{"width":390,"height":844},"dark"),("desk",{"width":1100,"height":700},"light")]:
        pg=br.new_page(viewport=vp,color_scheme=sch)
        pg.route("**/fonts.googleapis.com/**", lambda r: r.abort()); pg.route("**/cdn.jsdelivr.net/**", lambda r: r.abort())
        pg.goto("http://127.0.0.1:5055/"); pg.wait_for_timeout(600)
        pg.screenshot(path=f"/tmp/preview/lockup-{nm}.png", clip={"x":0,"y":0,"width":vp["width"],"height":300})
    br.close()
