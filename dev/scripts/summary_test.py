from playwright.sync_api import sync_playwright
import sys
R=[]
sizes=[(393,852),(314,682),(375,667),(320,568)]
with sync_playwright() as p:
    br=p.chromium.launch(executable_path="/usr/bin/google-chrome")
    for w,h in sizes:
        ctx=br.new_context(locale="ja-JP", service_workers="block", viewport={"width":w,"height":h}, has_touch=True, is_mobile=True, device_scale_factor=2)
        ctx.add_init_script("sessionStorage.setItem('tango-splash-seen','1'); localStorage.setItem('tango-mascot-v1','owl')")
        pg=ctx.new_page(); pg.goto("http://127.0.0.1:5055/"); pg.wait_for_timeout(1800)
        pg.tap(".tg-deck[data-deck='main']"); pg.wait_for_timeout(500)
        pg.tap("#setup-tabs [data-tab='free']"); pg.tap(".mode-option[data-mode=flip]"); pg.tap(".level-button[data-size='10']"); pg.tap("#start-session"); pg.wait_for_timeout(600)
        for i in range(60):
            if pg.is_visible("#summary-section"): break
            if pg.evaluate("currentRound")==1 and pg.evaluate("currentIndex") < 7 and not pg.evaluate("currentDeck[currentIndex] && currentDeck[currentIndex].__repeat"):
                pg.evaluate("markMissed()")
            else:
                pg.evaluate("markRemembered()")
            pg.wait_for_timeout(60)
        pg.wait_for_timeout(900)
        r=pg.evaluate("""() => {
          const q=s=>document.querySelector(s); const box=e=>e.getBoundingClientRect();
          const list=q('#summary-missed'), btn=q('#review-button'), sub=q('.summary-subheading'), sec=q('#summary-section'), tab=q('.tg-tabbar');
          return {listH: Math.round(box(list).height), overlap: box(sub).bottom > box(btn).top+1 || box(list).bottom > box(btn).top+1,
                  secBottom: Math.round(box(sec).bottom), tabTop: Math.round(box(tab).top), scroll: document.documentElement.scrollHeight - innerHeight,
                  rows: list.children.length, firstRowVisible: box(list.children[0]).bottom <= box(list).bottom + 1}
        }""")
        ok = (not r['overlap']) and r['listH']>=60 and r['secBottom']<=r['tabTop'] and r['scroll']<=1
        R.append(ok); print("PASS" if ok else "FAIL", w,h,r)
        pg.screenshot(path=f"/tmp/preview/sum-{w}x{h}.png"); ctx.close()
    br.close()
print("SUMMARY", sum(R), "/", len(R))
