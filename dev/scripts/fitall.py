from playwright.sync_api import sync_playwright
import json
items=json.load(open('/home/claude/tango/db.json'))
with sync_playwright() as p:
    br=p.chromium.launch(executable_path="/usr/bin/google-chrome")
    for w in (390, 375):
        pg=br.new_page(viewport={"width":w,"height":844})
        pg.goto("http://127.0.0.1:5055/"); pg.wait_for_timeout(2500)
        bad=pg.evaluate("""(items)=>{const out=[];for(const it of items){mainDeckWords=[it];bubbleItem=null;renderBubbleWord();
          const m=document.querySelector('.word-bubble-main'),me=document.getElementById('bubble-meaning');
          if(m.scrollWidth>m.clientWidth+1||me.scrollHeight>me.clientHeight+1) out.push(it.word+' / '+it.meaning);}return [items.length,out];}""", items)
        print(w, "words:", bad[0], "not fitting:", len(bad[1]), bad[1][:5])
    br.close()
