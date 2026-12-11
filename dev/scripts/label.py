from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    br=p.chromium.launch(executable_path="/usr/bin/google-chrome")
    for w in (430,390,375,360,320):
        pg=br.new_page(viewport={"width":w,"height":844})
        pg.goto("http://127.0.0.1:5055/"); pg.wait_for_timeout(2300)
        print(w, pg.evaluate("(()=>{const l=document.getElementById('bubble-label');return [l.getBoundingClientRect().height, getComputedStyle(l).lineHeight, l.getBoundingClientRect().width, document.querySelector('.word-bubble-head').getBoundingClientRect().width]})()"))
        if w==375: pg.screenshot(path="/tmp/preview/label375.png", clip={"x":0,"y":80,"width":375,"height":180})
    br.close()
