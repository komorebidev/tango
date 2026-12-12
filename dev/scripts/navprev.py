"""Mockups for linear navigation (2026-12-12): options D, E, F drawn on the real
setup, lesson and summary screens. Needs `python dev/scripts/serve.py` running.
Usage: python dev/scripts/navprev.py [height] [outdir]"""
from playwright.sync_api import sync_playwright
import sys, os
H = int(sys.argv[1]) if len(sys.argv) > 1 else 852
W = 393 if H > 700 else 375
OUT = sys.argv[2] if len(sys.argv) > 2 else "dev/mockups/navprev"
os.makedirs(OUT, exist_ok=True)

CSS = """<style>
.mk-bar{display:flex;align-items:center;justify-content:space-between;gap:8px;margin:-8px -8px 4px -12px}
.mk-back{display:inline-flex;align-items:center;gap:2px;min-height:44px;padding:0 10px 0 4px;border:0;background:none;color:var(--ink-muted);font:600 15px var(--font-sans)}
.mk-back .tg-icon{width:22px;height:22px}
.mk-trail{display:flex;align-items:center;gap:4px;margin:-4px 0 10px;flex-wrap:nowrap}
.mk-step{display:inline-flex;align-items:center;gap:4px;height:30px;padding:0 10px;border-radius:999px;border:1px solid var(--line);background:var(--surface);color:var(--ink-muted);font:600 12px var(--font-sans);white-space:nowrap}
.mk-step .tg-icon{width:14px;height:14px}
.mk-step.is-done{color:var(--ink);border-color:var(--ink-muted)}
.mk-step.is-now{background:var(--inverse);border-color:var(--inverse);color:var(--on-inverse)}
.mk-step.is-later{border-style:dashed;opacity:.7}
.mk-sep{color:var(--ink-muted);font-size:12px}
.mk-tap{outline:3px solid var(--sakura);outline-offset:2px;border-radius:12px}
.mk-label{position:fixed;left:8px;top:8px;z-index:99;background:var(--brand-fill);color:var(--on-brand-fill);font:700 12px var(--font-sans);padding:3px 8px;border-radius:999px;display:none}
</style>"""

def icon(name):
    return f'<svg class="tg-icon" aria-hidden="true"><use href="#i-{name}"/></svg>'

STEPS = ["ホーム", "どう練習する？", "練習", "結果"]
def trail(now):
    out = []
    for i, s in enumerate(STEPS):
        cls = "is-done" if i < now else "is-now" if i == now else "is-later"
        lab = (icon("home") + s) if i == 0 else s
        if i == 1: lab = "設定"
        out.append(f'<span class="mk-step {cls}">{lab}</span>')
    return '<div class="mk-trail">' + '<span class="mk-sep">›</span>'.join(out) + '</div>'

BACK_HOME = f'<button class="mk-back">{icon("chevron-left")}ホーム</button>'
BACK_SETUP = f'<button class="mk-back">{icon("chevron-left")}どう練習する？</button>'
HOME_BTN = f'<button class="icon-button" aria-label="ホーム">{icon("home")}</button>'

def setup(pg, opt):
    b = pg.locator("#back-to-decks")
    if opt == "D":
        pg.evaluate("h => { const b=document.getElementById('back-to-decks'); b.outerHTML=h; }", f'<div class="mk-bar">{BACK_HOME}<span></span></div>')
    elif opt == "E":
        pg.evaluate("h => { const b=document.getElementById('back-to-decks'); b.outerHTML=h; }", trail(1))
    elif opt == "F":
        pg.evaluate("h => { const b=document.getElementById('back-to-decks'); b.outerHTML=h; }", f'<div class="mk-bar">{BACK_HOME}<span></span></div>')

def lesson(pg, opt):
    if opt == "D":
        pg.evaluate("""([a,h]) => { const e=document.getElementById('exit-session-button'); e.innerHTML=a;
            document.getElementById('session-header').insertAdjacentHTML('beforeend', h); }""",
                    [icon("chevron-left"), HOME_BTN])
    elif opt == "E":
        pg.evaluate("""([t]) => { document.getElementById('exit-session-button').remove();
            document.getElementById('session-header').insertAdjacentHTML('beforebegin', t); }""", [trail(2)])
    elif opt == "F":
        pg.evaluate("""([a]) => { document.getElementById('exit-session-button').innerHTML=a;
            document.head.insertAdjacentHTML('beforeend','<style>body.in-session .tg-tabbar{display:flex}body.in-session main.container{height:calc(100dvh - 96px);padding-bottom:8px}</style>'); }""",
                    [icon("chevron-left")])

def summary(pg, opt):
    acts = pg.locator(".summary-actions")
    if opt == "D":
        html = '<button class="tg-btn tg-btn-primary summary-review">まちがえた3語を復習</button><button class="tg-btn tg-btn-outline">もう一度（同じ設定）</button>'
        top = f'<div class="mk-bar">{BACK_SETUP}{HOME_BTN}</div>'
    elif opt == "E":
        html = '<button class="tg-btn tg-btn-primary summary-review">まちがえた3語を復習</button><div class="summary-actions-row"><button class="tg-btn tg-btn-outline">‹ 設定を変える</button><button class="tg-btn tg-btn-outline">もう一度</button></div>'
        top = trail(3)
    else:
        html = '<button class="tg-btn tg-btn-primary summary-review">まちがえた3語を復習</button><button class="tg-btn tg-btn-outline">もう一度（同じ設定）</button>'
        top = f'<div class="mk-bar">{BACK_SETUP}<span></span></div>'
    pg.evaluate("([h,t]) => { document.querySelectorAll('.mk-trail').forEach(e=>e.remove()); document.querySelector('.summary-actions').innerHTML=h; document.getElementById('summary-section').insertAdjacentHTML('afterbegin', t); }", [html, top])

def fresh(br, scheme):
    ctx = br.new_context(locale="ja-JP", service_workers="block", viewport={"width": W, "height": H},
                         has_touch=True, is_mobile=True, device_scale_factor=2, color_scheme=scheme)
    ctx.add_init_script("sessionStorage.setItem('tango-splash-seen','1'); localStorage.setItem('tango-mascot-v1','owl')")
    pg = ctx.new_page(); pg.goto("http://127.0.0.1:5055/"); pg.wait_for_timeout(1500)
    pg.evaluate("css => document.head.insertAdjacentHTML('beforeend', css)", CSS)
    pg.tap(".tg-deck[data-deck='main']"); pg.wait_for_timeout(400)
    return ctx, pg

def over(pg):
    return pg.evaluate("document.documentElement.scrollHeight - innerHeight")

with sync_playwright() as p:
    br = p.chromium.launch(executable_path=os.environ.get("CHROME", "/opt/pw-browsers/chromium-1243/chrome-linux64/chrome"))
    for scheme in ["light", "dark"]:
        for opt in "DEF":
            ctx, pg = fresh(br, scheme)
            setup(pg, opt); pg.wait_for_timeout(150)
            print(scheme, H, opt, "setup scroll", over(pg))
            pg.screenshot(path=f"{OUT}/{opt}-{scheme}-{H}-1setup.png")
            pg.tap(".mode-option[data-mode=flip]"); pg.tap(".level-button[data-size='10']"); pg.tap("#start-session"); pg.wait_for_timeout(700)
            lesson(pg, opt); pg.wait_for_timeout(150)
            print(scheme, H, opt, "lesson scroll", over(pg))
            pg.screenshot(path=f"{OUT}/{opt}-{scheme}-{H}-2lesson.png")
            for i in range(80):
                if pg.is_visible("#summary-section"): break
                if pg.evaluate("currentRound") == 1 and pg.evaluate("currentIndex") < 3 and not pg.evaluate("!!(currentDeck[currentIndex] && currentDeck[currentIndex].__repeat)"):
                    pg.evaluate("markMissed()")
                else:
                    pg.evaluate("markRemembered()")
                pg.wait_for_timeout(60)
                d = pg.locator("#missed-dialog-close")
                if pg.evaluate("document.getElementById('missed-dialog').open"):
                    pg.evaluate("document.getElementById('missed-dialog').close()")
            pg.wait_for_timeout(1200)
            summary(pg, opt); pg.wait_for_timeout(200)
            print(scheme, H, opt, "summary scroll", over(pg))
            pg.screenshot(path=f"{OUT}/{opt}-{scheme}-{H}-3summary.png")
            ctx.close()
    br.close()
