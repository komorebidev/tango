from playwright.sync_api import sync_playwright
MODES = """
#mode-options .mode-option{flex-direction:column;align-items:flex-start;justify-content:center;gap:2px;min-height:0!important;padding:10px 14px!important;text-align:left}
#mode-options .mode-icon{display:none}
#mode-options .mode-text strong{font-size:17px;line-height:22px}
#mode-options .mode-text span{font-size:12px;line-height:16px;white-space:nowrap}
.mk-step{display:flex;align-items:center;gap:8px;margin:14px 0 8px;font-size:13px;font-weight:700;color:var(--ink)}
.mk-step i{font-style:normal;display:inline-flex;width:20px;height:20px;border-radius:50%;align-items:center;justify-content:center;background:var(--sakura-ink);color:#fff;font-size:11px}
"""
A = MODES + """
.level-subheading{display:none!important}
.level-options{display:grid!important;grid-template-columns:repeat(4,1fr);gap:4px!important;padding:4px;border-radius:16px;background:var(--surface-sunken)}
.level-button{min-height:0!important;padding:8px 2px!important;border:0!important;background:transparent!important;box-shadow:none!important}
.level-button strong{order:2;font-size:10px!important;font-weight:600!important;color:var(--ink-muted)}
.level-button span{order:1;font-size:16px!important;font-weight:700;color:var(--ink)!important}
.level-button.mk-sel{background:var(--surface)!important;box-shadow:0 1px 3px rgba(31,26,28,.14)!important}
.level-button.recommended::before{display:none!important}
.level-button.recommended::after{display:none!important}
.mk-cta{width:100%;margin-top:16px;min-height:54px;font-size:16px;display:flex;justify-content:center;gap:6px}
.random-start{border:0!important;justify-content:center;padding:6px!important;margin-top:6px!important;background:none!important}
.random-start-icon{width:auto!important;height:auto!important;background:none!important}
.random-start-text span{display:none!important}
.random-start-text strong{font-size:14px!important;color:var(--sakura-ink)}
"""
B = MODES + """
.level-subheading{display:none!important}
.level-button{background:var(--sakura-soft)!important;border-color:transparent!important;position:relative;padding-top:30px!important}
.level-button::after{content:"▶";position:absolute;top:8px;left:50%;transform:translateX(-50%);width:20px;height:20px;border-radius:50%;background:var(--sakura-ink);color:#fff;font-size:9px;display:flex;align-items:center;justify-content:center;padding-left:2px;box-sizing:border-box}
.level-button span{font-size:15px!important;font-weight:700;color:var(--ink)!important}
.level-button.recommended{background:var(--sakura-ink)!important}
.level-button.recommended strong,.level-button.recommended span{color:#fff!important}
.level-button.recommended::after{background:#fff;color:var(--sakura-ink)}
"""
JS_COMMON = """() => {
 const d={reading:'漢字 → 読みを入力',meaning:'英語 → 日本語',kanji:'読み → 漢字を選ぶ',flip:'めくってスワイプ'};
 document.querySelectorAll('#mode-options .mode-option').forEach(b=>{b.querySelector('.mode-text span').textContent=d[b.dataset.mode]});
}"""
JS_A = """() => {
 document.getElementById('mode-options').insertAdjacentHTML('beforebegin','<p class="mk-step"><i>1</i>モードをえらぶ</p>');
 document.querySelector('.level-options').insertAdjacentHTML('beforebegin','<p class="mk-step"><i>2</i>単語数</p>');
 document.querySelectorAll('.level-button').forEach(b=>{ b.querySelector('span').textContent=b.dataset.size+'語'; if(b.dataset.size==='20') b.classList.add('mk-sel'); });
 document.querySelector('.level-options').insertAdjacentHTML('afterend','<button class="tg-btn tg-btn-primary mk-cta">カードで20語はじめる <span aria-hidden="true">›</span></button>');
 document.querySelector('.random-start-text strong').textContent='またはおまかせで開始';
}"""
JS_B = """() => {
 document.getElementById('mode-options').insertAdjacentHTML('beforebegin','<p class="mk-step"><i>1</i>モードをえらぶ</p>');
 document.querySelector('.level-options').insertAdjacentHTML('beforebegin','<p class="mk-step"><i>2</i>単語数をタップしてスタート</p>');
 document.querySelectorAll('.level-button').forEach(b=>{ b.querySelector('span').textContent=b.dataset.size+'語'; });
}"""
with sync_playwright() as p:
    br=p.chromium.launch(executable_path="/usr/bin/google-chrome")
    for w,h,tag in [(393,852,'n'),(342,741,'z')]:
        ctx=br.new_context(service_workers="block", viewport={"width":w,"height":h}, has_touch=True, is_mobile=True, device_scale_factor=3 if tag=='n' else 3.45)
        ctx.add_init_script("sessionStorage.setItem('tango-splash-seen','1'); localStorage.setItem('tango-study-mode-v1','flip')")
        pg=ctx.new_page()
        for k,css,js in [("now",None,None),("A",A,JS_A),("B",B,JS_B)]:
            pg.goto("http://127.0.0.1:5055/"); pg.wait_for_timeout(1500)
            pg.tap(".tg-deck[data-deck='main']"); pg.wait_for_timeout(500)
            if css: pg.add_style_tag(content=css); pg.evaluate(JS_COMMON); pg.evaluate(js)
            pg.wait_for_timeout(200)
            print(k,tag,pg.evaluate("[document.documentElement.scrollHeight, innerHeight]"))
            pg.screenshot(path=f"/tmp/lv/{k}-{tag}.png")
        ctx.close()
    br.close()
