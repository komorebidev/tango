import sys
HEAD = '''<!doctype html>
<html lang="ja">
<head>
<meta charset="utf-8">
<title>{title}</title>
<script src="./support.js"></script>
<link rel="stylesheet" href="ds/tango/components/bundle.css">
<script src="ds/tango/components/bundle.js"></script>
</head>
<body>
<x-dc>
<helmet>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Inter+Tight:wght@400;500;600;700&amp;family=Noto+Sans+JP:wght@300;400;500;700&amp;display=swap">
<style>
body{{margin:0}}
.tg-root{{--bg:#FFF5F5;--surface:#FFFFFF;--sunken:#FBECEF;--line:#EBD5D9;--ink:#1F1A1C;--ink-muted:#6B5A5E;--sakura:#C87985;--sakura-soft:#F2DDE0;--sakura-ink:#A84D5B;--lime:#DDF26B;--cobalt:#3D4FD1;--kb:#D3D5DB;--key:#FFFFFF;--key-alt:#ABB0BA;--font-sans:"Inter Tight","Noto Sans JP",system-ui,sans-serif}}
.tg-root.is-dark{{--bg:#161214;--surface:#221C1F;--sunken:#2B2326;--line:#3A3034;--ink:#F6EEF0;--ink-muted:#B8A8AC;--sakura-soft:#3E2A30;--sakura-ink:#E8A3AF;--kb:#2B2B2E;--key:#6B6B6F;--key-alt:#4A4A4D}}
.sl{{width:44px;height:52px;box-sizing:border-box;border-radius:14px;border:2px solid var(--line);background:var(--surface);display:flex;align-items:center;justify-content:center;font-family:"Noto Sans JP",sans-serif;font-size:21px;color:var(--ink)}}
.k{{border-radius:6px;background:var(--key);box-shadow:0 1px 0 rgba(0,0,0,.3);display:flex;align-items:center;justify-content:center;font-family:"Noto Sans JP",sans-serif;font-size:18px;color:#1F1A1C}}
.ka{{background:var(--key-alt);font-size:13px}}
.pulse{{animation:pulse 1.6s ease-in-out infinite}}
@keyframes pulse{{0%,100%{{box-shadow:0 0 0 0 rgba(200,121,133,.45)}}50%{{box-shadow:0 0 0 8px rgba(200,121,133,0)}}}}
@media (prefers-reduced-motion: reduce){{.pulse{{animation:none}}}}
</style>
</helmet>
<div class="{{{{rootClass}}}}" style="width: 390px; height: 844px; box-sizing: border-box; background: var(--bg); color: var(--ink); font-family: var(--font-sans); display: flex; flex-direction: column; overflow: hidden">
  <div style="height: 508px; box-sizing: border-box; padding: 52px 16px 10px; display: flex; flex-direction: column">
    <div style="display: flex; align-items: center; gap: 10px">
      <button aria-label="学習を終了" style="width: 44px; height: 32px; border: 0; background: transparent; color: var(--ink-muted); display: flex; align-items: center; justify-content: center"><svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true"><path d="M6 6l12 12M18 6L6 18"></path></svg></button>
      <div aria-hidden="true" style="flex: 1; height: 4px; border-radius: 999px; background: var(--line); overflow: hidden"><div style="width: 40%; height: 100%; background: var(--sakura)"></div></div>
      <span style="font-size: 13px; font-weight: 600; color: var(--ink-muted)">4 / 10</span>
    </div>
    <div style="margin-top: 8px; flex: 1; min-height: 0; border-radius: 24px; background: var(--surface); border: 1px solid var(--line); position: relative; display: flex; align-items: center; justify-content: center">
      <span style="position: absolute; top: 14px; left: 16px; display: flex; align-items: center; gap: 6px; font-size: 12px; font-weight: 600; color: var(--ink-muted)"><span style="width: 8px; height: 8px; border-radius: 50%; background: var(--cobalt)"></span>駅名</span>
      <span lang="ja" style="font-family: 'Noto Sans JP', sans-serif; font-size: 56px; line-height: 64px; font-weight: 700">押上</span>
    </div>
{zone}
  </div>
  <div aria-hidden="true" style="flex: 1; background: var(--kb); padding: 8px 6px 34px; box-sizing: border-box; display: grid; grid-template-columns: 56px repeat(3, minmax(0, 1fr)) 56px; grid-template-rows: repeat(4, 48px); gap: 7px; position: relative">
    <div class="k ka">→</div><div class="k">あ</div><div class="k">か</div><div class="k">さ</div><div class="k ka">⌫</div>
    <div class="k ka">↶</div><div class="k">た</div><div class="k">な</div><div class="k">は</div><div class="k ka">空白</div>
    <div class="k ka">ABC</div><div class="k">ま</div><div class="k">や</div><div class="k">ら</div>
    <div class="{retclass}" style="grid-column: 5; grid-row: 3 / span 2{retstyle}">{retlabel}</div>
    <div class="k ka">☺</div><div class="k" style="font-size: 13px">小ﾞﾟ</div><div class="k">わ</div><div class="k">、。</div>
{kbextra}
  </div>
</div>
</x-dc>
<script type="text/x-dc" data-dc-script data-props='{{"dark":{{"editor":"boolean","default":false}},"$preview":{{"width":390,"height":844}}}}'>
class Component extends DCLogic {{
  renderVals() {{
    return {{ rootClass: this.props.dark ? 'tg-root is-dark' : 'tg-root' }};
  }}
}}
</script>
</body>
</html>
'''
TILES = '''<div class="sl">お</div><div class="sl">し</div><div class="sl">あ</div><div class="sl">け</div>'''
RET_PLAIN = ('k ka', '', '改行')
V = {}
V['EnterA'] = dict(title='Enter A · Key-cap hint under the tiles', ret=RET_PLAIN, kbextra='', zone=f'''    <div style="margin-top: 12px; display: flex; flex-direction: column; align-items: center; gap: 10px">
      <div style="display: flex; gap: 8px">{TILES}</div>
      <p class="pulse" role="status" style="margin: 0; padding: 6px 12px 6px 8px; border-radius: 999px; background: var(--sakura-soft); display: flex; align-items: center; gap: 8px; font-size: 14px; font-weight: 600; color: var(--ink)">
        <span style="min-width: 40px; height: 26px; padding: 0 8px; box-sizing: border-box; border-radius: 7px; background: var(--surface); border: 1px solid var(--line); box-shadow: 0 2px 0 var(--line); display: flex; align-items: center; justify-content: center; font-size: 12px">改行 ⏎</span>
        で答え合わせ
      </p>
    </div>''')
V['EnterB'] = dict(title='Enter B · Check button appears while typing', ret=RET_PLAIN, kbextra='', zone=f'''    <div style="margin-top: 12px; display: flex; flex-direction: column; align-items: center; gap: 10px">
      <div style="display: flex; gap: 8px">{TILES}</div>
      <button class="pulse" style="width: 100%; height: 48px; border: 0; border-radius: 999px; background: var(--sakura-ink); color: #FFFFFF; font-family: inherit; font-size: 16px; font-weight: 600; display: flex; align-items: center; justify-content: center; gap: 8px">答え合わせ
        <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M20 5v6a3 3 0 0 1-3 3H5"></path><path d="M9 10l-4 4 4 4"></path></svg>
      </button>
    </div>''')
V['EnterC'] = dict(title='Enter C · Return tile at the end of the row', ret=RET_PLAIN, kbextra='', zone=f'''    <div style="margin-top: 12px; display: flex; flex-direction: column; align-items: center; gap: 8px">
      <div style="display: flex; gap: 8px; align-items: center">{TILES}
        <button class="pulse" aria-label="答え合わせ" style="width: 52px; height: 52px; margin-left: 4px; border: 0; border-radius: 999px; background: var(--sakura-ink); color: #FFFFFF; display: flex; align-items: center; justify-content: center">
          <svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M20 5v6a3 3 0 0 1-3 3H5"></path><path d="M9 10l-4 4 4 4"></path></svg>
        </button>
      </div>
      <p role="status" style="margin: 0; font-size: 13px; font-weight: 600; color: var(--ink-muted)">⏎ を押すか、キーボードの改行で答え合わせ</p>
    </div>''')
V['EnterD'] = dict(title='Enter D · Point at the keyboard key', ret=('k', '; background: var(--sakura-ink); color: #FFFFFF; font-size: 14px; font-weight: 700; box-shadow: 0 0 0 3px var(--sakura-soft)', '改行'), kbextra='''    <div style="position: absolute; right: 70px; top: 100px; padding: 6px 10px; border-radius: 10px; background: var(--sakura-ink); color: #FFFFFF; font-size: 12px; font-weight: 600; white-space: nowrap; box-shadow: 0 6px 16px rgba(0,0,0,.18)">ここで答え合わせ →</div>''', zone=f'''    <div style="margin-top: 12px; display: flex; flex-direction: column; align-items: center; gap: 8px">
      <div style="display: flex; gap: 8px">{TILES}</div>
      <p role="status" style="margin: 0; display: flex; align-items: center; gap: 6px; font-size: 13px; font-weight: 600; color: var(--ink)">
        <span style="padding: 2px 8px; border-radius: 999px; background: var(--sakura-soft)">① 確定</span>
        <span style="color: var(--ink-muted)">→</span>
        <span style="padding: 2px 8px; border-radius: 999px; background: var(--sakura-ink); color: #FFFFFF">② 改行</span>
        <span style="color: var(--ink-muted)">で答え合わせ</span>
      </p>
    </div>''')
name = sys.argv[1]; v = V[name]
cls, sty, lab = v['ret']
out = HEAD.format(title=v['title'], zone=v['zone'], retclass=cls, retstyle=sty, retlabel=lab, kbextra=v['kbextra'])
open(f'/home/claude/tsc/project/{name}.dc.html','w').write(out)
print(name, len(out))
