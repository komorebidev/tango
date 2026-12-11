from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    br=p.chromium.launch(executable_path="/usr/bin/google-chrome")
    for w in (390,360,320):
        pg=br.new_page(viewport={"width":w,"height":844})
        pg.goto("http://127.0.0.1:5055/"); pg.wait_for_timeout(2300)
        print(w, pg.evaluate("(()=>{const l=document.getElementById('bubble-label');return [l.scrollWidth,l.clientWidth,getComputedStyle(l).fontSize]})()"))
        pg.screenshot(path=f"/tmp/preview/label{w}.png", clip={"x":0,"y":80,"width":w,"height":180})
    br.close()
