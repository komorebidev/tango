from playwright.sync_api import sync_playwright
BASE = """
.tg-tabbar, .gl { position: fixed; isolation: isolate; overflow: hidden;
  background: var(--g-bg) !important; -webkit-backdrop-filter: blur(var(--g-blur)) saturate(var(--g-sat)); backdrop-filter: blur(var(--g-blur)) saturate(var(--g-sat));
  border: 1px solid var(--g-rim) !important;
  box-shadow: inset 0 1px 1px rgba(255,255,255,.9), inset 0 -1px 1px rgba(255,255,255,.35), inset 0 0 18px rgba(255,255,255,var(--g-glow)), 0 10px 28px rgba(110,75,62,.18), 0 1px 3px rgba(110,75,62,.12) !important; }
.tg-tabbar::before, .gl::before { content:""; position:absolute; inset:0; border-radius:inherit; pointer-events:none; z-index:-1;
  background: linear-gradient(160deg, rgba(255,255,255,var(--g-shine)) 0%, rgba(255,255,255,0) 42%, rgba(255,255,255,0) 70%, rgba(255,255,255,calc(var(--g-shine) * .5)) 100%); }
.tg-tabbar .tg-tab[aria-current="page"] { background: var(--g-active) !important; }
.gl { position: relative; }
"""
V = {
 "now": None,
 "clear":  "--g-bg: rgba(255,255,255,.16); --g-blur: 6px;  --g-sat: 190%; --g-rim: rgba(255,255,255,.75); --g-glow:.25; --g-shine:.55; --g-active: rgba(255,255,255,.55);",
 "default":"--g-bg: rgba(255,250,251,.48); --g-blur: 14px; --g-sat: 170%; --g-rim: rgba(255,255,255,.8);  --g-glow:.35; --g-shine:.6;  --g-active: rgba(237,200,208,.6);",
 "tinted": "--g-bg: rgba(250,232,236,.82); --g-blur: 22px; --g-sat: 140%; --g-rim: rgba(255,255,255,.7);  --g-glow:.2;  --g-shine:.45; --g-active: rgba(168,77,91,.16);",
}
SEED = """() => { const d=['main','common','school','stations']; for(let i=0;i<40;i++) TangoLog.recordAnswer(d[i%4], {word:'語'+i, reading:'ご'}, i%5!==0, 'reading'); TangoLog.recordSession && TangoLog.recordSession({deck:'main', size:10, correct:8}); }"""
def apply(pg, k):
    if V[k] is None: return
    pg.add_style_tag(content=":root{"+V[k]+"}"+BASE)
    pg.evaluate("""() => { document.querySelectorAll('#kana-check, .settings-link').forEach(e=>e.classList.add('gl')); }""")
with sync_playwright() as p:
    br=p.chromium.launch(executable_path="/usr/bin/google-chrome")
    ctx=br.new_context(viewport={"width":393,"height":852}, has_touch=True, is_mobile=True, device_scale_factor=2)
    ctx.add_init_script("sessionStorage.setItem('tango-splash-seen','1')")
    pg=ctx.new_page(); pg.goto("http://127.0.0.1:5055/"); pg.wait_for_timeout(1500); pg.evaluate(SEED)
    for k in V:
        pg.goto("http://127.0.0.1:5055/"); pg.wait_for_timeout(2500); apply(pg,k); pg.wait_for_timeout(300)
        pg.screenshot(path=f"/tmp/glass/home-{k}.png")
        pg.goto("http://127.0.0.1:5055/stats"); pg.wait_for_timeout(1500); apply(pg,k)
        pg.evaluate("(() => { const e=document.querySelector('.week-bars'); const r=e.getBoundingClientRect(); window.scrollBy(0, r.top + r.height/2 - 790); })()"); pg.wait_for_timeout(300)
        pg.screenshot(path=f"/tmp/glass/stats-{k}.png")
        pg.goto("http://127.0.0.1:5055/"); pg.wait_for_timeout(2000)
        pg.tap(".tg-deck[data-deck='main']"); pg.wait_for_timeout(600); pg.tap(".mode-option[data-mode='reading']"); pg.tap(".level-button[data-size='10']"); pg.wait_for_timeout(900)
        apply(pg,k); pg.wait_for_timeout(300)
        pg.screenshot(path=f"/tmp/glass/study-{k}.png")
    br.close()
