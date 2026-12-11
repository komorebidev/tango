from playwright.sync_api import sync_playwright
CSS = """
.mk-toast{position:fixed;left:50%;transform:translateX(-50%);z-index:50;display:inline-flex;align-items:baseline;gap:8px;padding:6px 14px;border-radius:999px;background:var(--surface);box-shadow:0 4px 14px rgba(31,26,28,.12);border:1px solid var(--line);font-size:14px;white-space:nowrap}
.mk-toast b{font-family:var(--font-jp);font-weight:700;color:var(--ink)}
.mk-toast span{font-family:var(--font-jp);color:var(--on-ok, #4c5230);font-weight:700;letter-spacing:.06em}
.mk-toast i{font-style:normal;color:#7d8450;font-weight:800}
.mk-float{position:absolute;left:0;right:0;text-align:center;font-family:var(--font-jp);font-size:22px;font-weight:700;letter-spacing:.12em;color:#7d8450;opacity:.75;pointer-events:none;z-index:5}
.mk-float small{display:block;font-size:11px;letter-spacing:0;color:var(--ink-muted);font-weight:600;opacity:.9}
.mk-furi{display:block;font-size:20px;letter-spacing:.14em;color:#7d8450;font-weight:700;margin-bottom:4px}
.mk-stamp{position:absolute;top:14px;right:16px;padding:2px 10px;border:2px solid #9aa16a;border-radius:8px;color:#7d8450;font-weight:800;font-size:13px;transform:rotate(8deg)}
"""
with sync_playwright() as p:
    br=p.chromium.launch(executable_path="/usr/bin/google-chrome")
    ctx=br.new_context(service_workers="block", viewport={"width":393,"height":852}, has_touch=True, is_mobile=True, device_scale_factor=2)
    ctx.add_init_script("sessionStorage.setItem('tango-splash-seen','1'); localStorage.setItem('tango-study-mode-v1','flip')")
    pg=ctx.new_page()
    def start():
        pg.goto("http://127.0.0.1:5055/"); pg.wait_for_timeout(1500)
        pg.tap(".tg-deck[data-deck='main']"); pg.wait_for_timeout(400)
        pg.tap(".mode-option[data-mode=flip]"); pg.tap(".level-button[data-size='10']"); pg.tap("#start-session"); pg.wait_for_timeout(700)
        pg.evaluate("() => { let i=currentDeck.findIndex(x=>/[一-龯]/.test(x.word) && x.word.length<=3 && firstReadingOf(x).length<=6); if(i>0){const t=currentDeck[0];currentDeck[0]=currentDeck[i];currentDeck[i]=t; renderCard();} }")
        pg.wait_for_timeout(400); pg.add_style_tag(content=CSS)
        return pg.evaluate("[currentDeck[0].word, firstReadingOf(currentDeck[0])]")
    # A: furigana on the outgoing card
    w,r=start()
    pg.evaluate("""([w,r]) => { const word=document.getElementById('word'); word.insertAdjacentHTML('afterbegin','<span class="mk-furi">'+r+'</span>');
       const c=document.getElementById('flashcard'); c.style.transition='none'; c.style.transform='translateX(60px) rotate(4deg)'; c.style.opacity='.9';
       c.insertAdjacentHTML('beforeend','<span class="mk-stamp">覚えた</span>'); }""",[w,r])
    pg.wait_for_timeout(200); pg.screenshot(path="/tmp/fl/A.png")
    # B: toast under progress
    w,r=start(); pg.evaluate("markRemembered()"); pg.wait_for_timeout(500)
    pg.evaluate("""([w,r]) => { const t=document.getElementById('progress-track').getBoundingClientRect();
      document.body.insertAdjacentHTML('beforeend','<div class="mk-toast" style="top:'+(t.bottom+10)+'px"><i>✓</i><b>'+w+'</b><span>'+r+'</span></div>'); }""",[w,r])
    pg.wait_for_timeout(200); pg.screenshot(path="/tmp/fl/B.png")
    # C: reading floats up over next card
    w,r=start(); pg.evaluate("markRemembered()"); pg.wait_for_timeout(500)
    pg.evaluate("""([w,r]) => { const c=document.getElementById('flashcard'); c.style.position='relative';
      c.insertAdjacentHTML('beforeend','<div class="mk-float" style="top:18%"><small>'+w+'</small>'+r+'</div>'); }""",[w,r])
    pg.wait_for_timeout(200); pg.screenshot(path="/tmp/fl/C.png")
    # D: chip above buttons
    w,r=start(); pg.evaluate("markRemembered()"); pg.wait_for_timeout(500)
    pg.evaluate("""([w,r]) => { const b=document.getElementById('remembered-button').getBoundingClientRect();
      document.body.insertAdjacentHTML('beforeend','<div class="mk-toast" style="top:'+(b.top-46)+'px;box-shadow:none;background:var(--ok, #B7BD8C);border-color:transparent"><i style="color:#3f4426">✓</i><b>'+w+'</b><span style="color:#3f4426">'+r+'</span></div>'); }""",[w,r])
    pg.wait_for_timeout(200); pg.screenshot(path="/tmp/fl/D.png")
    br.close()
