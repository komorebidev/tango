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
.tg-root{{--bg:#FFF5F5;--surface:#FFFFFF;--sunken:#FBECEF;--line:#EBD5D9;--ink:#1F1A1C;--ink-muted:#6B5A5E;--sakura:#C87985;--sakura-soft:#F2DDE0;--sakura-ink:#A84D5B;--lime:#DDF26B;--cobalt:#3D4FD1;--font-sans:"Inter Tight","Noto Sans JP",system-ui,sans-serif}}
.tg-root.is-dark{{--bg:#161214;--surface:#221C1F;--sunken:#2B2326;--line:#3A3034;--ink:#F6EEF0;--ink-muted:#B8A8AC;--sakura-soft:#3E2A30;--sakura-ink:#E8A3AF}}
.jp{{font-family:"Noto Sans JP",sans-serif}}
.tile{{width:48px;height:56px;box-sizing:border-box;border-radius:14px;border:2px solid var(--line);background:var(--sunken)}}
.drain{{animation:drain 4s linear infinite;transform-origin:left}}
@keyframes drain{{from{{transform:scaleX(1)}}to{{transform:scaleX(0)}}}}
.drop{{animation:drop .5s cubic-bezier(.2,.8,.2,1) both}}
@keyframes drop{{from{{opacity:0;transform:translateY(-12px)}}to{{opacity:1;transform:none}}}}
@media (prefers-reduced-motion: reduce){{.drain,.drop{{animation:none}}}}
</style>
</helmet>
<div class="{{{{rootClass}}}}" style="width: 390px; height: 844px; box-sizing: border-box; background: var(--bg); color: var(--ink); font-family: var(--font-sans); display: flex; flex-direction: column; padding: 56px 20px 32px; position: relative; overflow: hidden">
  <div style="display: flex; align-items: center; gap: 12px">
    <button aria-label="学習を終了" style="width: 44px; height: 44px; border: 0; background: transparent; color: var(--ink-muted); display: flex; align-items: center; justify-content: center"><svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true"><path d="M6 6l12 12M18 6L6 18"></path></svg></button>
    <div aria-hidden="true" style="flex: 1; height: 4px; border-radius: 999px; background: var(--line); overflow: hidden"><div style="width: 50%; height: 100%; background: var(--sakura)"></div></div>
    <span style="font-size: 13px; font-weight: 600; color: var(--ink-muted)">5 / 10</span>
  </div>
{top}
  <div style="margin-top: {cardgap}px; height: {cardh}px; border-radius: 28px; background: var(--surface); border: 1px solid var(--line); box-shadow: 0 14px 40px rgba(61,52,39,.07); position: relative; display: flex; align-items: center; justify-content: center">
    <span style="position: absolute; top: 20px; left: 20px; display: flex; align-items: center; gap: 6px; font-size: 12px; font-weight: 600; color: var(--ink-muted)"><span style="width: 8px; height: 8px; border-radius: 50%; background: var(--cobalt)"></span>駅名</span>
    <span class="jp" lang="ja" style="font-size: 88px; line-height: 96px; font-weight: 700">浅草</span>
{incard}
  </div>
  <div style="margin-top: 24px; display: flex; flex-direction: column; align-items: center; gap: 10px">
    <span style="font-size: 13px; font-weight: 600; color: var(--ink-muted)">読みをひらがなで</span>
    <div aria-hidden="true" style="display: flex; gap: 8px"><div class="tile" style="border-color: var(--sakura); background: var(--surface)"></div><div class="tile"></div><div class="tile"></div><div class="tile"></div></div>
  </div>
{mid}
  <div style="margin-top: auto; display: flex; gap: 12px">
    <button style="flex: 1; height: 52px; border-radius: 999px; border: 1px solid var(--line); background: var(--surface); color: var(--ink); font-family: inherit; font-size: 15px; font-weight: 600">もう一回</button>
    <button style="flex: 1; height: 52px; border-radius: 999px; border: 0; background: var(--lime); color: #1F1A1C; font-family: inherit; font-size: 15px; font-weight: 600">覚えた</button>
  </div>
{overlay}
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
SPK = '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M11 5L6 9H3v6h3l5 4V5z"></path><path d="M15.5 8.5a5 5 0 010 7"></path></svg>'
CHEV = '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M6 9l6 6 6-6"></path></svg>'
V = {}
V['MissA'] = dict(title='Missed A · Strip above the next card', cardgap=12, cardh=300, incard='', mid='', overlay='', top=f'''  <button class="drop" style="margin-top: 16px; width: 100%; box-sizing: border-box; padding: 10px 14px 12px; border: 0; border-radius: 16px; background: var(--sakura-soft); color: var(--ink); font-family: inherit; text-align: left; position: relative; overflow: hidden; display: flex; align-items: center; gap: 12px">
    <span style="font-size: 11px; font-weight: 700; color: var(--sakura-ink); letter-spacing: .04em; white-space: nowrap">さっきの単語</span>
    <span class="jp" lang="ja" style="font-size: 20px; font-weight: 700">押上</span>
    <span class="jp" lang="ja" style="font-size: 15px; font-weight: 300; letter-spacing: .12em; color: var(--ink-muted)">おしあげ</span>
    <span style="margin-left: auto; font-size: 14px; font-weight: 600; white-space: nowrap; overflow: hidden; text-overflow: ellipsis">Oshiage</span>
    <span aria-hidden="true" class="drain" style="position: absolute; left: 0; right: 0; bottom: 0; height: 3px; background: var(--sakura)"></span>
  </button>''')
V['MissB'] = dict(title='Missed B · Last card docks in the corner', cardgap=28, cardh=340, incard='', mid='', top='', overlay=f'''  <button class="drop" style="position: absolute; top: 108px; right: 14px; width: 150px; padding: 10px 12px 12px; border: 1px solid var(--line); border-radius: 16px; background: var(--surface); color: var(--ink); font-family: inherit; text-align: left; box-shadow: 0 12px 28px rgba(31,26,28,.16); transform: rotate(3deg); display: flex; flex-direction: column; gap: 2px; z-index: 2">
    <span style="font-size: 10px; font-weight: 700; color: var(--sakura-ink); letter-spacing: .04em">さっきの単語</span>
    <span class="jp" lang="ja" style="font-size: 26px; line-height: 32px; font-weight: 700">押上</span>
    <span class="jp" lang="ja" style="font-size: 13px; font-weight: 300; letter-spacing: .12em; color: var(--ink-muted)">おしあげ</span>
    <span style="font-size: 12px; font-weight: 600">Oshiage (Skytree)</span>
  </button>''')
V['MissC'] = dict(title='Missed C · Line under the tiles', cardgap=28, cardh=340, incard='', top='', overlay='', mid=f'''  <button class="drop" style="margin-top: 20px; align-self: center; max-width: 100%; box-sizing: border-box; padding: 8px 8px 8px 14px; border: 1px solid var(--line); border-radius: 999px; background: var(--surface); color: var(--ink); font-family: inherit; display: flex; align-items: center; gap: 10px">
    <span aria-hidden="true" style="width: 8px; height: 8px; border-radius: 50%; background: var(--sakura)"></span>
    <span class="jp" lang="ja" style="font-size: 15px; font-weight: 700">押上</span>
    <span class="jp" lang="ja" style="font-size: 13px; font-weight: 300; letter-spacing: .1em; color: var(--ink-muted)">おしあげ</span>
    <span style="font-size: 13px; font-weight: 600">Oshiage</span>
    <span style="width: 28px; height: 28px; border-radius: 50%; background: var(--sunken); display: flex; align-items: center; justify-content: center; color: var(--ink-muted)">{CHEV}</span>
  </button>''')
V['MissD'] = dict(title='Missed D · Tap the strip → full answer', cardgap=12, cardh=300, incard='', mid='', top='''  <div style="margin-top: 16px; height: 48px"></div>''', overlay=f'''  <div aria-hidden="true" style="position: absolute; inset: 0; background: rgba(31,26,28,.28)"></div>
  <div role="dialog" aria-label="さっきの単語" style="position: absolute; left: 12px; right: 12px; top: 100px; padding: 20px; border-radius: 24px; background: var(--surface); box-shadow: 0 20px 48px rgba(31,26,28,.25); display: flex; flex-direction: column; gap: 4px">
    <div style="display: flex; align-items: center; justify-content: space-between">
      <span style="font-size: 12px; font-weight: 700; color: var(--sakura-ink)">さっきの単語 · もう一回</span>
      <button aria-label="発音を聞く" style="width: 40px; height: 40px; border: 0; border-radius: 999px; background: transparent; color: var(--ink); display: flex; align-items: center; justify-content: center">{SPK}</button>
    </div>
    <span class="jp" lang="ja" style="font-size: 48px; line-height: 56px; font-weight: 700">押上</span>
    <span class="jp" lang="ja" style="font-size: 20px; font-weight: 300; letter-spacing: .2em; color: var(--ink-muted)">おしあげ</span>
    <p style="margin: 8px 0 0; font-size: 17px; font-weight: 600">Oshiage (Skytree)</p>
    <p style="margin: 0; font-size: 13px; color: var(--ink-muted)">Hanzomon Line · Toei Asakusa Line</p>
    <div style="margin-top: 12px; padding: 12px 14px; border-radius: 14px; background: var(--sunken)">
      <p class="jp" lang="ja" style="margin: 0; font-size: 15px; line-height: 22px">押上駅で降りて、スカイツリーに行きました。</p>
      <p style="margin: 2px 0 0; font-size: 13px; color: var(--ink-muted)">I got off at Oshiage and went to the Skytree.</p>
    </div>
    <button style="margin-top: 14px; height: 48px; border: 0; border-radius: 999px; background: var(--ink); color: var(--bg); font-family: inherit; font-size: 15px; font-weight: 600">閉じて続ける</button>
  </div>''')
n=sys.argv[1]; v=V[n]
open(f'/home/claude/tsc/project/{n}.dc.html','w').write(HEAD.format(**v))
print(n)
