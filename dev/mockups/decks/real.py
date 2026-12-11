from playwright.sync_api import sync_playwright
BASE = ""
V = {
"A": "", "Z":"",
"B": """
#deck-stack.tg-deck-stack{display:grid!important;grid-template-columns:1fr 1fr;gap:10px}
#deck-stack > .tg-deck + .tg-deck{margin-top:0!important}
#deck-stack .tg-deck{display:flex!important;flex-direction:column;justify-content:space-between;align-items:stretch;gap:10px;padding:14px 12px 12px 16px!important;min-height:108px;border-radius:24px}
#deck-stack .tg-deck-head{flex:none;flex-direction:column;align-items:flex-start;gap:0}
#deck-stack .tg-deck-title{font-size:22px;line-height:28px}
#deck-stack .tg-deck-pct{font-size:12px;opacity:.85}
#deck-stack .tg-deck-foot{width:100%;justify-content:space-between}
""",
"C": """
#deck-stack.tg-deck-stack{gap:8px}
#deck-stack > .tg-deck + .tg-deck{margin-top:0!important}
#deck-stack .tg-deck{padding:12px 12px 14px 18px!important;border-radius:20px;overflow:hidden}
#deck-stack .tg-deck::after{content:"";position:absolute;left:0;bottom:0;height:5px;width:var(--p,0%);background:currentColor;opacity:.35;border-radius:0 999px 999px 0}
#deck-stack .tg-deck::before{content:"";position:absolute;left:0;right:0;bottom:0;height:5px;background:currentColor;opacity:.1}
""",
"D": """
#deck-stack .tg-deck{--tuck:22px;padding:14px 18px 14px 20px!important}
#deck-stack .tg-deck:not(:last-child){padding-bottom:calc(14px + var(--tuck))!important}
#deck-stack .tg-deck-title{font-size:26px;line-height:30px}
#deck-stack .tg-deck-arrow{display:none!important}
#deck-stack .tg-deck-pct{display:none}
#deck-stack .tg-deck-foot [data-role=count]{border:0;padding:0;background:none;font-size:14px;font-weight:600;opacity:.85}
#deck-stack .tg-deck-foot [data-role=count]::after{content:attr(data-pct);margin-left:6px;opacity:.75}
""",
}
JS = """() => { document.querySelectorAll('#deck-stack .tg-deck').forEach(c => { const p=(c.querySelector('[data-role=percent]').textContent||'0%').trim()||'0%'; c.style.setProperty('--p', p); const ch=c.querySelector('[data-role=count]'); ch.dataset.pct = (ch.textContent.trim()==='未学習') ? '' : '· '+p; }); }"""
SEED = """() => { const it={word:'言い合い',reading:'いいあい',meaning:'quarrel'}; for(let i=0;i<3;i++) TangoLog.recordAnswer('main', it, false, 'reading'); for(let i=0;i<5;i++) TangoLog.recordAnswer('stations', {word:'上野'+i, reading:'うえの'}, true, 'reading'); }"""
with sync_playwright() as p:
    br=p.chromium.launch(executable_path="/usr/bin/google-chrome")
    ctx=br.new_context(viewport={"width":393,"height":852}, has_touch=True, is_mobile=True, device_scale_factor=2)
    ctx.add_init_script("sessionStorage.setItem('tango-splash-seen','1')")
    pg=ctx.new_page(); pg.goto("http://127.0.0.1:5055/"); pg.wait_for_timeout(1500); pg.evaluate(SEED)
    for k,css in [("A","")]:
        pg.goto("http://127.0.0.1:5055/"); pg.wait_for_timeout(2500)
        (pg.add_style_tag(content=css) if css else None); pg.evaluate(JS); pg.evaluate("fitHome()"); pg.wait_for_timeout(300)
        r=pg.evaluate("[document.documentElement.scrollHeight, innerHeight]")
        print(k, r); pg.screenshot(path=f"/tmp/decks/{k}.png")
    br.close()
