from playwright.sync_api import sync_playwright
CASES=[("押上","おしあげ","Oshiage"),("意思表示","いしひょうじ","showing intent"),("整理券","せいりけん","numbered ticket (for a queue at a shop, hospital or government office)"),("国立競技場前","こくりつきょうぎじょうまえ","Kokuritsu-Kyogijo (National Stadium) — Toei Oedo Line; Tokyo"),("手持ち無沙汰","てもちぶさた","having nothing to do with one's hands; being bored and idle while waiting")]
with sync_playwright() as p:
    br=p.chromium.launch(executable_path="/usr/bin/google-chrome")
    for w in (390, 360):
        pg=br.new_page(viewport={"width":w,"height":844}); errs=[]; pg.on("pageerror", lambda e: errs.append(str(e)))
        pg.goto("http://127.0.0.1:5055/"); pg.wait_for_timeout(2500)
        y0=pg.evaluate("document.querySelector('[data-deck=main]').getBoundingClientRect().top")
        for i,(a,b,c) in enumerate(CASES):
            r=pg.evaluate("""([a,b,c])=>{mainDeckWords=[{word:a,reading:b,meaning:c}]; bubbleItem=null; renderBubbleWord();
              const m=document.querySelector('.word-bubble-main'), me=document.getElementById('bubble-meaning');
              return [getComputedStyle(document.getElementById('bubble-word')).fontSize, m.scrollWidth<=m.clientWidth+1, me.scrollHeight<=me.clientHeight+1, getComputedStyle(me).fontSize, document.querySelector('[data-deck=main]').getBoundingClientRect().top]}""",[a,b,c])
            print(w, a, r, "deck moved" if r[4]!=y0 else "deck still")
            pg.screenshot(path=f"/tmp/preview/fit-{w}-{i}.png", clip={"x":0,"y":80,"width":w,"height":200})
        print("errors", errs)
    br.close()
