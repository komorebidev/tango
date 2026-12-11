from playwright.sync_api import sync_playwright
CSS = """
.missed-dialog{position:fixed; overflow:hidden}
.mk-tag{display:inline-flex;align-items:center;height:22px;padding:0 9px;border-radius:999px;background:var(--sakura-soft);color:var(--sakura-ink);font-size:11px;font-weight:700;margin-left:8px}
.mk-cap{margin:var(--space-4) 0 0;text-align:center;color:var(--ink-muted);font-size:13px;font-weight:600}
.mk-cap + .missed-dialog-close{margin-top:var(--space-2)}
/* A */
.mk-bar{position:absolute;left:0;right:0;top:0;height:5px;background:var(--sakura-soft)}
.mk-bar i{display:block;height:100%;width:var(--left);background:var(--sakura-ink);border-radius:0 999px 999px 0}
/* B */
.mk-fill{position:relative;overflow:hidden;background:var(--sakura-ink) !important}
.mk-fill::before{content:"";position:absolute;inset:0;width:var(--done);background:rgba(255,255,255,.22)}
.mk-fill span{position:relative}
.mk-paused{position:absolute;top:14px;right:56px;display:inline-flex;gap:4px;align-items:center;height:24px;padding:0 10px;border-radius:999px;background:var(--surface-sunken);color:var(--ink-muted);font-size:11px;font-weight:700}
/* C */
.mk-chev{position:absolute;left:50%;transform:translateX(-50%);color:var(--sakura-ink);opacity:.8;display:flex;animation:mkb 1.2s ease-in-out infinite}
.mk-up{top:4px}.mk-dn{bottom:4px}
.mk-sheet{margin:auto auto 12px;border-radius:28px}
.mk-row{white-space:nowrap;display:flex;align-items:center;justify-content:space-between;margin-top:var(--space-4);color:var(--ink-muted);font-size:13px;font-weight:600}
.mk-row + .missed-dialog-close{margin-top:var(--space-2)}
.mk-grab{width:40px;height:5px;border-radius:3px;background:var(--line);margin:-8px auto 10px}
.mk-pill{display:inline-flex;align-items:center;gap:6px;height:32px;padding:0 12px 0 4px;border:1px solid var(--line);border-radius:999px;background:var(--surface);color:var(--ink);font-size:12px;font-weight:700}
.mk-pill svg{width:26px;height:26px}
"""
RING = lambda frac, n: f'<svg viewBox="0 0 26 26"><circle cx="13" cy="13" r="10" fill="none" stroke="var(--line)" stroke-width="3"/><circle cx="13" cy="13" r="10" fill="none" stroke="var(--sakura-ink)" stroke-width="3" stroke-linecap="round" stroke-dasharray="{62.8*frac} 62.8" transform="rotate(-90 13 13)"/><text x="13" y="17" text-anchor="middle" font-size="10" font-weight="700" fill="var(--ink)">{n}</text></svg>'
CHU='<svg viewBox="0 0 24 24" width="22" height="22" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"><path d="M6 15l6-6 6 6"/></svg>'; CHD='<svg viewBox="0 0 24 24" width="22" height="22" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"><path d="M6 9l6 6 6-6"/></svg>'
JS = {
("S","1run"): f"""() => {{ const b=document.getElementById('missed-dialog-close'); b.style.display='none'; b.insertAdjacentHTML('beforebegin','<div class="mk-row" style="justify-content:center;gap:8px;height:44px;margin-top:var(--space-4)"><span style="width:26px;height:26px;display:inline-flex">{RING(0.6,4)}</span>タップでとめる</div>'); }}""",
("S","2pause"): f"""() => {{ const d=missedDialog; d.style.overflow='visible'; d.style.paddingTop='28px'; d.style.paddingBottom='28px';
   d.insertAdjacentHTML('afterbegin','<div class="mk-chev mk-up">{CHU}</div>'); d.insertAdjacentHTML('beforeend','<div class="mk-chev mk-dn">{CHD}</div>');
   const b=document.getElementById('missed-dialog-close'); b.style.display='none'; b.insertAdjacentHTML('beforebegin','<div class="mk-row" style="justify-content:center;gap:6px;height:44px;margin-top:var(--space-4);color:var(--sakura-ink)">上か下にスワイプで続ける</div>'); }}""",
("S","3swipe"): f"""() => {{ const d=missedDialog; d.style.overflow='visible'; d.style.paddingTop='28px'; d.style.paddingBottom='28px';
   d.insertAdjacentHTML('afterbegin','<div class="mk-chev mk-up">{CHU}</div>'); d.insertAdjacentHTML('beforeend','<div class="mk-chev mk-dn">{CHD}</div>');
   const b=document.getElementById('missed-dialog-close'); b.style.display='none'; b.insertAdjacentHTML('beforebegin','<div class="mk-row" style="justify-content:center;gap:6px;height:44px;margin-top:var(--space-4);color:var(--sakura-ink)">上か下にスワイプで続ける</div>');
   d.style.transform='translateY(-190px) rotate(-2deg)'; d.style.opacity='.95'; }}""",
}
with sync_playwright() as p:
    br=p.chromium.launch(executable_path="/usr/bin/google-chrome")
    ctx=br.new_context(service_workers="block", viewport={"width":393,"height":852}, has_touch=True, is_mobile=True, device_scale_factor=2)
    ctx.add_init_script("sessionStorage.setItem('tango-splash-seen','1')")
    pg=ctx.new_page()
    for (v,st),js in [((None,"now"),None)]+list(JS.items()):
        pg.goto("http://127.0.0.1:5055/"); pg.wait_for_timeout(1800)
        pg.tap(".tg-deck[data-deck='main']"); pg.wait_for_timeout(400)
        pg.tap(".mode-option[data-mode=reading]"); pg.tap(".level-button[data-size='10']"); pg.wait_for_timeout(600)
        pg.evaluate("() => { let i=currentDeck.findIndex(x=>getExampleJapanese(x)); if(i>0){const t=currentDeck[0];currentDeck[0]=currentDeck[i];currentDeck[i]=t; renderCard();} }"); pg.wait_for_timeout(300)
        pg.evaluate("markMissed()"); pg.wait_for_timeout(500)
        if v is None:
            pg.screenshot(path="/tmp/mk/now-strip.png")
        pg.evaluate("openMissedDialog()"); pg.wait_for_timeout(300)
        pg.add_style_tag(content=CSS)
        pg.evaluate("() => { const h=missedDialog.querySelector('.missed-dialog-label'); h.insertAdjacentHTML('afterend','<span class=\"mk-tag\">5枚後にもう一度</span>'); }")
        if js: pg.evaluate(js)
        pg.wait_for_timeout(300); pg.evaluate("document.activeElement && document.activeElement.blur()")
        pg.screenshot(path=f"/tmp/mk/{v or 'now'}-{st}.png")
    br.close()
