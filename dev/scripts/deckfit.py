from playwright.sync_api import sync_playwright
import json
log={"answers":[{"deck":"main","word":"言い合い","correct":False,"t":1765000000000+i} for i in range(4)],"sessions":[]}
with sync_playwright() as p:
    br=p.chromium.launch(executable_path="/usr/bin/google-chrome")
    for w,h in [(393,852-34-47),(390,667-20),(375,600),(430,932-34-47)]:
        ctx=br.new_context(viewport={"width":w,"height":h}, has_touch=True, is_mobile=True, device_scale_factor=2)
        ctx.add_init_script("sessionStorage.setItem('tango-splash-seen','1')")
        pg=ctx.new_page(); pg.goto("http://127.0.0.1:5055/"); pg.wait_for_timeout(2500)
        r=pg.evaluate("""() => { const d=[...document.querySelectorAll('.tg-deck')].map(c=>{const n=c.nextElementSibling; const ch=c.querySelector('[data-role=count]').getBoundingClientRect(); const top=n&&n.classList.contains('tg-deck')?n.getBoundingClientRect().top:1e9; return Math.round(ch.bottom)<=Math.round(top)}); return [document.documentElement.scrollHeight, innerHeight, d, document.getElementById('deck-stack').className, !!document.querySelector('#weak-deck:not([hidden])')]}""")
        print(w,h,r); pg.screenshot(path=f"/tmp/preview/deck-{w}x{h}.png"); ctx.close()
    br.close()
