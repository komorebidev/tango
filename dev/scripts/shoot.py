from playwright.sync_api import sync_playwright
B="http://127.0.0.1:5055"
with sync_playwright() as p:
    br=p.chromium.launch(executable_path="/usr/bin/google-chrome")
    errs=[]
    for scheme in ["light","dark"]:
        for name,vp in [("phone",{"width":390,"height":844}),("desk",{"width":1100,"height":900})]:
            ctx=br.new_context(viewport=vp, color_scheme=scheme, device_scale_factor=1)
            pg=ctx.new_page()
            pg.on("pageerror", lambda e: errs.append(str(e)))
            pg.route("**/fonts.googleapis.com/**", lambda r: r.abort())
            pg.route("**/cdn.jsdelivr.net/**", lambda r: r.abort())
            pg.goto(B+"/")
            pg.evaluate("""localStorage.setItem('tango-study-shuffle-bag-v1:common', JSON.stringify({version:1,vocabularyWords:['a','b','c','d'],shuffledWords:['a','b','c','d'],nextIndex:1,cycle:1}))""")
            pg.reload(); pg.wait_for_timeout(800)
            pg.screenshot(path=f"/tmp/shots/{scheme}-{name}-home.png", full_page=True)
            if scheme=="light" or name=="phone":
                pg.click(".level-button[data-size='10']"); pg.wait_for_timeout(300)
                pg.screenshot(path=f"/tmp/shots/{scheme}-{name}-card.png", full_page=True)
                pg.click("#flashcard"); pg.wait_for_timeout(300)
                pg.screenshot(path=f"/tmp/shots/{scheme}-{name}-revealed.png", full_page=True)
                for i in range(30):
                    if pg.is_visible("#summary-section"): break
                    pg.keyboard.press("ArrowRight"); pg.wait_for_timeout(60)
                pg.wait_for_timeout(300)
                pg.screenshot(path=f"/tmp/shots/{scheme}-{name}-summary.png", full_page=True)
            for sub in ["reading","add-vocabulary","vocabulary-search"]:
                pg.goto(B+"/"+sub); pg.wait_for_timeout(300)
                pg.screenshot(path=f"/tmp/shots/{scheme}-{name}-{sub}.png", full_page=True)
            ctx.close()
    print("errors:",errs)
    br.close()
