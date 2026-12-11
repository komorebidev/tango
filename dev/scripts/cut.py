from playwright.sync_api import sync_playwright
import json
items=json.load(open('/home/claude/tango/db.json'))
long=[it for it in items if len(it.get('reading',''))>=7][:40]
with sync_playwright() as p:
    br=p.chromium.launch(executable_path="/usr/bin/google-chrome")
    for w in (390,375):
        ctx=br.new_context(viewport={"width":w,"height":844}, service_workers="block")
        pg=ctx.new_page()
        pg.goto("http://127.0.0.1:5055/"); pg.wait_for_timeout(2500)
        # save only long-reading words, reload so the saved-word path (shown while loading) is used
        pg.evaluate("w=>localStorage.setItem('tango-home-words-v1', JSON.stringify(w))", long)
        cut=0; total=0
        for _ in range(15):
            pg.add_init_script("sessionStorage.setItem('tango-splash-seen','1')")
            pg.reload(); pg.wait_for_timeout(120)
            r=pg.evaluate("""()=>{const b=document.querySelector('.word-bubble').getBoundingClientRect();const r=document.getElementById('bubble-reading').getBoundingClientRect();const wd=document.getElementById('bubble-word').getBoundingClientRect();return [document.getElementById('bubble-word').textContent, r.right<=b.right-4 && wd.right<=b.right-4, document.getElementById('home-word').className]}""")
            total+=1; cut+= (not r[1])
            if not r[1]: print("CUT at first paint", w, r)
            pg.wait_for_timeout(1500)
            r2=pg.evaluate("""()=>{const b=document.querySelector('.word-bubble').getBoundingClientRect();const r=document.getElementById('bubble-reading').getBoundingClientRect();return [document.getElementById('bubble-word').textContent, r.right<=b.right-4]}""")
            if not r2[1]: print("CUT after load", w, r2); cut+=1
        print(w, "checks", total*2, "cut", cut)
        ctx.close()
    br.close()
