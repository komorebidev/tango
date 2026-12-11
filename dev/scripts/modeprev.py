from playwright.sync_api import sync_playwright
import sys
H=int(sys.argv[1]) if len(sys.argv)>1 else 852
W=393 if H>700 else 375
VAR={
"A": """<button type="button" class="tg-btn tg-btn-primary summary-review">まちがえた3語を復習</button>
<div class="mode-next"><div class="mode-next-label">モードを選んでもう一度（10語）</div>
<div class="mode-next-row"><button class="tg-chip">読み</button><button class="tg-chip">意味から</button><button class="tg-chip">漢字</button><button class="tg-chip tg-chip-solid">カード</button></div></div>
<button type="button" class="tg-btn tg-btn-outline">デッキ一覧</button>""",
"B": """<button type="button" class="tg-btn tg-btn-primary summary-review">まちがえた3語を復習</button>
<div class="summary-actions-row"><button type="button" class="tg-btn tg-btn-outline">もう一度</button><button type="button" class="tg-btn tg-btn-outline">モードを変える</button></div>
<button type="button" class="tg-btn tg-btn-ghost tg-btn-sm" style="min-height:36px">デッキ一覧</button>""",
"C": """<button type="button" class="tg-btn tg-btn-primary summary-review">まちがえた3語を復習</button>
<div class="summary-actions-row"><button type="button" class="tg-btn tg-btn-outline" style="flex:1.5">もう一度 · カード <span style="margin-left:6px;color:var(--ink-muted)">▾</span></button><button type="button" class="tg-btn tg-btn-outline">デッキ一覧</button></div>""",
}
CSS="""<style>.mode-next{display:flex;flex-direction:column;gap:6px;align-items:center}
.mode-next-label{font-size:12px;color:var(--ink-muted);font-weight:600}
.mode-next-row{display:flex;gap:6px;justify-content:center;flex-wrap:wrap}
.mode-next-row .tg-chip{background:var(--surface);color:var(--ink);border-color:var(--line);height:36px;padding:0 14px;font-size:14px;font-family:var(--font-jp)}
.mode-next-row .tg-chip-solid{background:var(--inverse);color:var(--on-inverse);border-color:var(--inverse)}</style>"""
SHEET="""<div class="tg-backdrop is-open"></div><div class="tg-sheet is-open"><div class="tg-sheet-grab"></div><h2>どのモードでもう一度？</h2><p class="tg-sheet-sub">同じデッキ・10語</p>
<div style="display:flex;flex-direction:column;gap:8px" id="sheetmodes"></div></div>"""
with sync_playwright() as p:
    br=p.chromium.launch(executable_path="/usr/bin/google-chrome")
    for scheme in ["light","dark"]:
      ctx=br.new_context(locale="ja-JP", service_workers="block", viewport={"width":W,"height":H}, has_touch=True, is_mobile=True, device_scale_factor=2, color_scheme=scheme)
      ctx.add_init_script("sessionStorage.setItem('tango-splash-seen','1'); localStorage.setItem('tango-mascot-v1','owl')")
      pg=ctx.new_page(); pg.goto("http://127.0.0.1:5055/"); pg.wait_for_timeout(1800)
      pg.tap(".tg-deck[data-deck='main']"); pg.wait_for_timeout(500)
      if scheme=="light" and H>700: pg.screenshot(path=f"/tmp/modeprev/setup.png")
      pg.tap(".mode-option[data-mode=flip]"); pg.tap(".level-button[data-size='10']"); pg.tap("#start-session"); pg.wait_for_timeout(600)
      for i in range(60):
          if pg.is_visible("#summary-section"): break
          if pg.evaluate("currentRound")==1 and pg.evaluate("currentIndex") < 3 and not pg.evaluate("currentDeck[currentIndex] && currentDeck[currentIndex].__repeat"):
              pg.evaluate("markMissed()")
          else:
              pg.evaluate("markRemembered()")
          pg.wait_for_timeout(60)
      pg.wait_for_timeout(800)
      for _ in range(3):
          b=pg.locator('text=閉じて続ける')
          if b.count() and b.first.is_visible(): b.first.click(); pg.wait_for_timeout(500)
      for i in range(30):
          if pg.is_visible('#summary-section'): break
          pg.evaluate('markRemembered()'); pg.wait_for_timeout(60)
      pg.wait_for_timeout(1200)
      pg.evaluate("css => document.head.insertAdjacentHTML('beforeend', css)", CSS)
      for k,html in VAR.items():
          pg.evaluate("h => { const a=document.querySelector('.summary-actions'); a.innerHTML=h; }", html)
          pg.wait_for_timeout(200)
          over=pg.evaluate("document.documentElement.scrollHeight - innerHeight")
          tab=pg.evaluate("(()=>{const a=document.querySelector('.summary-actions').getBoundingClientRect(), t=document.querySelector('.tg-tabbar').getBoundingClientRect(); const l=document.querySelector('#summary-missed').getBoundingClientRect(); return [Math.round(a.bottom), Math.round(t.top), Math.round(l.height)]})()")
          print(scheme,H,k,"scroll",over,"actionsBottom/tabTop/listH",tab)
          pg.screenshot(path=f"/tmp/modeprev/{k}-{scheme}-{H}.png")
      pg.evaluate("h => document.body.insertAdjacentHTML('beforeend', h)", SHEET)
      pg.evaluate("""() => { const m=[['読み','漢字 → 読みを入力'],['意味から','英語 → 日本語'],['漢字','読み → 漢字を選ぶ'],['カード','めくってスワイプ']];
        document.getElementById('sheetmodes').innerHTML = m.map((x,i)=>`<button class="mode-option" role="radio" aria-checked="${i==3}" style="text-align:left"><b>${x[0]}</b> <span style="color:var(--ink-muted);font-size:13px">${x[1]}</span></button>`).join('') + '<button class="tg-btn tg-btn-primary" style="margin-top:6px">はじめる</button>'; }""")
      pg.wait_for_timeout(300)
      pg.screenshot(path=f"/tmp/modeprev/C2-{scheme}-{H}.png")
      ctx.close()
    br.close()
