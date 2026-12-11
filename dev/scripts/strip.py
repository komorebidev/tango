from playwright.sync_api import sync_playwright
items=[("二次流通品","にじりゅうつうひん","magnificent house; luxurious home"),("意思表示","いしひょうじ","declaration of intention"),("猫","ねこ","cat"),("国際連合安全保障理事会","こくさいれんごうあんぜんほしょうりじかい","UN Security Council")]
with sync_playwright() as p:
    br=p.chromium.launch(executable_path="/usr/bin/google-chrome")
    for w,h,kb in [(393,852,False),(393,520,True),(375,440,True)]:
        ctx=br.new_context(viewport={"width":w,"height":h}, has_touch=True, is_mobile=True, device_scale_factor=2)
        ctx.add_init_script("sessionStorage.setItem('tango-splash-seen','1')")
        pg=ctx.new_page(); pg.goto("http://127.0.0.1:5055/"); pg.wait_for_timeout(2000)
        pg.tap(".tg-deck[data-deck='main']"); pg.wait_for_timeout(700)
        pg.tap(".mode-option[data-mode='meaning']"); pg.tap(".level-button[data-size='10']"); pg.tap("#start-session"); pg.wait_for_timeout(500)
        if kb: pg.evaluate("document.body.classList.add('kb-open')")
        for i,(wd,rd,mn) in enumerate(items):
            pg.evaluate("([w,r,m]) => { window.MISSED_STRIP_MS_BAK=1; showMissedStrip({word:w,reading:r,meaning:m}, 5); }", [wd,rd,mn]); pg.wait_for_timeout(400)
            r=pg.evaluate("() => { const rd=document.getElementById('missed-strip-reading'); const s=document.getElementById('missed-strip'); const sr=s.getBoundingClientRect(), rr=rd.getBoundingClientRect(); return [rr.right<=sr.right-8, rd.scrollWidth<=rd.clientWidth+1, s.classList.contains('is-long'), Math.round(sr.height), document.documentElement.scrollHeight<=innerHeight+1]}")
            print(w,h,kb,wd,r)
            pg.screenshot(path=f"/tmp/preview/strip-{w}-{h}-{i}.png", clip={"x":0,"y":0,"width":w,"height":min(h,420)})
        ctx.close()
    br.close()
