from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    br=p.chromium.launch(executable_path="/usr/bin/google-chrome")
    ctx=br.new_context(viewport={"width":390,"height":844}, device_scale_factor=2, service_workers="block")
    ctx.add_init_script("""sessionStorage.setItem('tango-splash-seen','1');
      const of=window.fetch; window.fetch=(u,o)=>String(u).includes('deck=main')?new Promise(r=>setTimeout(r,1500)).then(()=>of(u,o)):of(u,o);""")
    pg=ctx.new_page(); errs=[]; pg.on("pageerror", lambda e: errs.append(str(e)))
    for run in ("first","second","third"):
        pg.goto("http://127.0.0.1:5055/"); pg.wait_for_timeout(250)
        y0=pg.evaluate("document.querySelector('[data-deck=main]').getBoundingClientRect().top"); s0=pg.evaluate("document.getElementById('home-word').className")
        pg.screenshot(path=f"/tmp/preview/s-{run}-0.png")
        pg.wait_for_timeout(2200)
        y1=pg.evaluate("document.querySelector('[data-deck=main]').getBoundingClientRect().top"); s1=pg.evaluate("document.getElementById('home-word').className")
        print(run, y0, y1, s0, "->", s1, pg.inner_text("#bubble-word"))
        pg.screenshot(path=f"/tmp/preview/s-{run}-1.png")
    print("errors", errs); br.close()
