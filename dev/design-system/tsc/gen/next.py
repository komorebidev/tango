import sys, json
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
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Inter+Tight:wght@400;500;600;700&amp;family=Noto+Sans+JP:wght@300;400;500;700;900&amp;display=swap">
<style>
body{{margin:0}}
.tg-root{{--bg:#FFF5F5;--surface:#FFFFFF;--sunken:#FBECEF;--line:#EBD5D9;--ink:#1F1A1C;--ink-muted:#6B5A5E;--sakura:#C87985;--sakura-soft:#F2DDE0;--sakura-ink:#A84D5B;--lime:#DDF26B;--lilac:#D9B8F5;--cobalt:#3D4FD1;--tangerine:#F0603A;--font-sans:"Inter Tight","Noto Sans JP",system-ui,sans-serif}}
.tg-root.is-dark{{--bg:#161214;--surface:#221C1F;--sunken:#2B2326;--line:#3A3034;--ink:#F6EEF0;--ink-muted:#B8A8AC;--sakura-soft:#3E2A30;--sakura-ink:#E8A3AF}}
.jp{{font-family:"Noto Sans JP",sans-serif}}
.tile{{width:46px;height:54px;box-sizing:border-box;border-radius:14px;border:2px solid var(--line);background:var(--sunken);display:flex;align-items:center;justify-content:center;font-family:"Noto Sans JP",sans-serif;font-size:22px}}
.pill{{height:52px;border-radius:999px;font-family:inherit;font-size:15px;font-weight:600;display:flex;align-items:center;justify-content:center;gap:6px}}
{css}
@media (prefers-reduced-motion: reduce){{*{{animation:none!important}}}}
</style>
</helmet>
<div class="{{{{rootClass}}}}" style="width: 390px; height: 844px; box-sizing: border-box; background: var(--bg); color: var(--ink); font-family: var(--font-sans); display: flex; flex-direction: column; padding: 56px 20px 32px; position: relative; overflow: hidden">
{body}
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
X = '<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true"><path d="M6 6l12 12M18 6L6 18"></path></svg>'
RET = '<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M20 5v6a3 3 0 0 1-3 3H5"></path><path d="M9 10l-4 4 4 4"></path></svg>'
CLOUD = '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M7 18h10a4 4 0 0 0 .5-7.97A6 6 0 0 0 6.1 9.5 4.5 4.5 0 0 0 7 18z"></path><path d="M4 4l16 16"></path></svg>'
FLAME = '<svg width="18" height="18" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M12 2c1 3 4 5 4 9a4 4 0 0 1-8 0c0-1.5.6-2.6 1.4-3.4C9.6 9.2 11 9 11 6.5 11 5 11.5 3.5 12 2z"></path><path d="M12 22a6 6 0 0 1-6-6c0-2 1-3.5 2-4.5 0 2 1.5 3 3 3 2.5 0 3.5-2 3.5-4 2 1.5 3.5 3.5 3.5 5.5a6 6 0 0 1-6 6z" opacity=".55"></path></svg>'
SHUF = '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M16 3h5v5M4 20L21 3M21 16v5h-5M15 15l6 6M4 4l5 5"></path></svg>'

def topbar(n="5 / 20"):
    return f'''  <div style="display: flex; align-items: center; gap: 12px">
    <button aria-label="学習を終了" style="width: 44px; height: 44px; border: 0; background: transparent; color: var(--ink-muted); display: flex; align-items: center; justify-content: center">{X}</button>
    <div aria-hidden="true" style="flex: 1; height: 4px; border-radius: 999px; background: var(--line); overflow: hidden"><div style="width: 25%; height: 100%; background: var(--sakura)"></div></div>
    <span style="font-size: 13px; font-weight: 600; color: var(--ink-muted)">{n}</span>
  </div>'''
def chip(name="駅名", color="var(--cobalt)"):
    return f'<span style="position: absolute; top: 20px; left: 20px; display: flex; align-items: center; gap: 6px; font-size: 12px; font-weight: 600; color: var(--ink-muted)"><span style="width: 8px; height: 8px; border-radius: 50%; background: {color}"></span>{name}</span>'
def tiles(chars, n):
    out=[]
    for i in range(n):
        c = chars[i] if i < len(chars) else ''
        st = 'background: var(--surface)' if c else ('border-color: var(--sakura); background: var(--surface)' if i==len(chars) else '')
        out.append(f'<div class="tile" style="{st}">{c}</div>')
    return ''.join(out)
def answer_zone(chars, n, label="読みをひらがなで"):
    return f'''  <div style="margin-top: 24px; display: flex; flex-direction: column; align-items: center; gap: 10px">
    <span style="font-size: 13px; font-weight: 600; color: var(--ink-muted)">{label}</span>
    <div style="display: flex; gap: 8px; align-items: center"><div aria-hidden="true" style="display: flex; gap: 8px">{tiles(chars, n)}</div>
      <button aria-label="答え合わせ" style="width: 50px; height: 50px; margin-left: 4px; border: 2px solid var(--line); border-radius: 999px; background: var(--surface); color: var(--ink-muted); display: flex; align-items: center; justify-content: center">{RET}</button></div>
  </div>'''
def bottom_buttons():
    return '''  <div style="margin-top: auto; display: flex; gap: 12px">
    <button class="pill" style="flex: 1; border: 1px solid var(--line); background: var(--surface); color: var(--ink)">もう一回</button>
    <button class="pill" style="flex: 1; border: 0; background: var(--lime); color: #1F1A1C">覚えた</button>
  </div>'''
def card(inner, h=330, extra=''):
    return f'''  <div style="margin-top: 24px; height: {h}px; border-radius: 28px; background: var(--surface); border: 1px solid var(--line); box-shadow: 0 14px 40px rgba(61,52,39,.07); position: relative; display: flex; flex-direction: column; align-items: center; justify-content: center; gap: 6px; padding: 0 24px{extra}">
{inner}
  </div>'''

B = {}
# ---------- 1. Mode picker ----------
def mode_card(jp, sub, ex, sel=False, rnd=False):
    border = 'border: 2px solid var(--sakura-ink); background: var(--surface)' if sel else 'border: 1px solid var(--line); background: var(--surface)'
    icon = f'<span style="width: 36px; height: 36px; border-radius: 12px; background: var(--sakura-soft); color: var(--sakura-ink); display: flex; align-items: center; justify-content: center">{SHUF}</span>' if rnd else f'<span class="jp" style="min-width: 36px; height: 36px; padding: 0 6px; box-sizing: border-box; border-radius: 12px; background: var(--sunken); display: flex; align-items: center; justify-content: center; font-size: 13px; font-weight: 700">{ex}</span>'
    return f'''      <button style="width: 100%; min-height: 64px; box-sizing: border-box; padding: 10px 14px; border-radius: 18px; {border}; font-family: inherit; color: var(--ink); text-align: left; display: flex; align-items: center; gap: 12px" aria-pressed="{'true' if sel else 'false'}">
        {icon}
        <span style="display: flex; flex-direction: column; gap: 2px"><strong style="font-size: 16px">{jp}</strong><span style="font-size: 13px; color: var(--ink-muted)">{sub}</span></span>
      </button>'''
B['ModePick'] = dict(title='Mode A · Pick a mode before the size', body=f'''  <button style="align-self: flex-start; height: 36px; padding: 0 12px; border: 0; border-radius: 999px; background: transparent; color: var(--ink-muted); font-family: inherit; font-size: 14px; font-weight: 600">← デッキ一覧</button>
  <p style="margin: 12px 0 0; display: flex; align-items: center; gap: 6px; font-size: 13px; font-weight: 600; color: var(--ink-muted)"><span style="width: 8px; height: 8px; border-radius: 50%; background: var(--cobalt)"></span>駅名 · 216語</p>
  <h1 style="margin: 4px 0 16px; font-size: 28px; line-height: 34px; font-weight: 700">どう練習する？</h1>
  <div style="display: flex; flex-direction: column; gap: 10px">
{mode_card("読み", "漢字を見て、読みを入力", "漢→あ", sel=False)}
{mode_card("意味から", "英語を見て、日本語を思い出す", "A→あ")}
{mode_card("漢字", "読みを見て、漢字を選ぶ", "あ→漢")}
{mode_card("ランダム", "毎回どれかを自動で選ぶ", "", sel=True, rnd=True)}
  </div>
  <p style="margin: 20px 0 10px; font-size: 13px; font-weight: 600; color: var(--ink-muted)">単語数</p>
  <div style="display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: 8px">
    <button class="pill" style="height: 48px; border: 1px solid var(--line); background: var(--surface); color: var(--ink)">10</button>
    <button class="pill" style="height: 48px; border: 0; background: var(--ink); color: var(--bg)">20</button>
    <button class="pill" style="height: 48px; border: 1px solid var(--line); background: var(--surface); color: var(--ink)">40</button>
    <button class="pill" style="height: 48px; border: 1px solid var(--line); background: var(--surface); color: var(--ink)">80</button>
  </div>
  <button class="pill" style="margin-top: auto; border: 0; background: var(--sakura-ink); color: #FFFFFF; font-size: 16px">はじめる</button>''')

# ---------- 2. Random animations ----------
B['RandomSlot'] = dict(title='Random A · Slot reel lands on a mode', css='''.reel{animation:reel 1.6s cubic-bezier(.15,.7,.25,1) .3s both}
@keyframes reel{from{transform:translateY(0)}to{transform:translateY(-384px)}}
.land{animation:land .4s cubic-bezier(.2,.9,.3,1.4) 1.9s both}
@keyframes land{from{opacity:0;transform:translateY(8px)}to{opacity:1;transform:none}}''', body='''  <div style="flex: 1; display: flex; flex-direction: column; align-items: center; justify-content: center; gap: 24px">
    <p style="margin: 0; display: flex; align-items: center; gap: 8px; font-size: 14px; font-weight: 600; color: var(--ink-muted)">ランダムモード</p>
    <div aria-hidden="true" style="width: 240px; height: 96px; border-radius: 24px; background: var(--surface); border: 1px solid var(--line); box-shadow: 0 14px 40px rgba(61,52,39,.08); overflow: hidden; position: relative">
      <div class="reel" style="display: flex; flex-direction: column">
        <div class="jp" style="height: 96px; display: flex; align-items: center; justify-content: center; font-size: 34px; font-weight: 700">読み</div>
        <div class="jp" style="height: 96px; display: flex; align-items: center; justify-content: center; font-size: 34px; font-weight: 700">漢字</div>
        <div class="jp" style="height: 96px; display: flex; align-items: center; justify-content: center; font-size: 34px; font-weight: 700">読み</div>
        <div class="jp" style="height: 96px; display: flex; align-items: center; justify-content: center; font-size: 34px; font-weight: 700">漢字</div>
        <div class="jp" style="height: 96px; display: flex; align-items: center; justify-content: center; font-size: 34px; font-weight: 700; color: var(--sakura-ink)">意味から</div>
      </div>
      <div style="position: absolute; inset: 0; background: linear-gradient(var(--surface), transparent 30%, transparent 70%, var(--surface))"></div>
    </div>
    <div class="land" style="display: flex; flex-direction: column; align-items: center; gap: 4px">
      <h1 style="margin: 0; font-size: 22px; font-weight: 700">意味から</h1>
      <p style="margin: 0; font-size: 14px; color: var(--ink-muted)">英語を見て、日本語を思い出す</p>
    </div>
  </div>
  <p style="margin: 0; text-align: center; font-size: 13px; color: var(--ink-muted)">タップでスキップ</p>''')
B['RandomCards'] = dict(title='Random B · Three cards shuffle, one flips', css='''.sh{animation:sh 1.4s ease-in-out .2s both}
.sh2{animation:sh2 1.4s ease-in-out .2s both}
.sh3{animation:sh3 1.4s ease-in-out .2s both}
@keyframes sh{0%{transform:translateX(-100px) rotate(-8deg)}33%{transform:translateX(100px) rotate(6deg)}66%{transform:translateX(0) rotate(-4deg)}100%{transform:translateX(-112px) rotate(-6deg) scale(.88)}}
@keyframes sh2{0%{transform:none}33%{transform:translateX(-100px) rotate(-6deg)}66%{transform:translateX(100px) rotate(6deg)}100%{transform:translateY(-10px) scale(1.06)}}
@keyframes sh3{0%{transform:translateX(100px) rotate(8deg)}33%{transform:none}66%{transform:translateX(-100px) rotate(-6deg)}100%{transform:translateX(112px) rotate(6deg) scale(.88)}}
.flip{animation:flip .5s ease 1.7s both}
@keyframes flip{from{opacity:0;transform:rotateY(90deg)}to{opacity:1;transform:none}}''', body='''  <div style="flex: 1; display: flex; flex-direction: column; align-items: center; justify-content: center; gap: 40px">
    <p style="margin: 0; font-size: 14px; font-weight: 600; color: var(--ink-muted)">ランダムモード</p>
    <div style="position: relative; width: 120px; height: 160px">
      <div class="sh" aria-hidden="true" style="position: absolute; inset: 0; border-radius: 20px; background: var(--lilac); box-shadow: 0 10px 24px rgba(31,26,28,.12)"></div>
      <div class="sh3" aria-hidden="true" style="position: absolute; inset: 0; border-radius: 20px; background: var(--lime); box-shadow: 0 10px 24px rgba(31,26,28,.12)"></div>
      <div class="sh2" style="position: absolute; inset: 0; border-radius: 20px; background: var(--surface); border: 2px solid var(--sakura-ink); box-shadow: 0 16px 32px rgba(168,77,91,.2); display: flex; align-items: center; justify-content: center">
        <span class="flip jp" style="font-size: 26px; font-weight: 700; color: var(--sakura-ink)">漢字</span>
      </div>
    </div>
    <div class="flip" style="display: flex; flex-direction: column; align-items: center; gap: 4px">
      <h1 style="margin: 0; font-size: 22px; font-weight: 700">漢字モード</h1>
      <p style="margin: 0; font-size: 14px; color: var(--ink-muted)">読みを見て、漢字を選ぶ</p>
    </div>
  </div>
  <p style="margin: 0; text-align: center; font-size: 13px; color: var(--ink-muted)">タップでスキップ</p>''')
B['RandomDots'] = dict(title='Random C · Deck dots spin and settle', css='''.spin{animation:spin 1.4s cubic-bezier(.2,.7,.2,1) both}
@keyframes spin{from{transform:rotate(0)}to{transform:rotate(1170deg)}}
.pop{animation:pop .45s cubic-bezier(.2,.9,.3,1.4) 1.4s both}
@keyframes pop{from{opacity:0;transform:scale(.6)}to{opacity:1;transform:none}}''', body='''  <div style="flex: 1; display: flex; flex-direction: column; align-items: center; justify-content: center; gap: 28px">
    <div style="position: relative; width: 200px; height: 200px">
      <div class="spin" aria-hidden="true" style="position: absolute; inset: 0">
        <span style="position: absolute; left: 50%; top: 0; width: 22px; height: 22px; margin-left: -11px; border-radius: 50%; background: var(--sakura)"></span>
        <span style="position: absolute; right: 13px; bottom: 40px; width: 22px; height: 22px; border-radius: 50%; background: var(--lime)"></span>
        <span style="position: absolute; left: 13px; bottom: 40px; width: 22px; height: 22px; border-radius: 50%; background: var(--lilac)"></span>
      </div>
      <div class="pop" style="position: absolute; inset: 44px; border-radius: 50%; background: var(--surface); border: 1px solid var(--line); box-shadow: 0 14px 32px rgba(168,77,91,.14); display: flex; align-items: center; justify-content: center">
        <span class="jp" style="font-size: 30px; font-weight: 700">読み</span>
      </div>
    </div>
    <div class="pop" style="display: flex; flex-direction: column; align-items: center; gap: 4px">
      <h1 style="margin: 0; font-size: 22px; font-weight: 700">読みモード</h1>
      <p style="margin: 0; font-size: 14px; color: var(--ink-muted)">漢字を見て、読みを入力</p>
    </div>
  </div>
  <p style="margin: 0; text-align: center; font-size: 13px; color: var(--ink-muted)">タップでスキップ</p>''')

# ---------- 3. Reverse cards ----------
B['RevMeaning'] = dict(title='Reverse · 意味から: English → type the reading', body=topbar()+card(f'''    {chip()}
    <span style="position: absolute; top: 18px; right: 20px; padding: 2px 10px; border-radius: 999px; background: var(--sakura-soft); font-size: 12px; font-weight: 700">意味から</span>
    <p style="margin: 0; font-size: 34px; line-height: 40px; font-weight: 700; text-align: center">Oshiage</p>
    <p style="margin: 0; font-size: 15px; color: var(--ink-muted); text-align: center">Skytree · Hanzomon Line</p>''')+answer_zone("おし", 4, "日本語の読みを入力")+bottom_buttons())
B['RevKanji'] = dict(title='Reverse · 漢字: reading → pick the kanji', body=topbar()+card(f'''    {chip()}
    <span style="position: absolute; top: 18px; right: 20px; padding: 2px 10px; border-radius: 999px; background: var(--sakura-soft); font-size: 12px; font-weight: 700">漢字</span>
    <p class="jp" lang="ja" style="margin: 0; font-size: 44px; line-height: 52px; font-weight: 400; letter-spacing: .1em">おしあげ</p>
    <p style="margin: 0; font-size: 14px; color: var(--ink-muted)">Oshiage</p>''', h=260)+'''  <p style="margin: 20px 0 10px; text-align: center; font-size: 13px; font-weight: 600; color: var(--ink-muted)">正しい漢字をえらぶ</p>
  <div style="display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 10px">
    <button class="jp" style="height: 76px; border-radius: 20px; border: 1px solid var(--line); background: var(--surface); color: var(--ink); font-size: 30px; font-weight: 700">押上</button>
    <button class="jp" style="height: 76px; border-radius: 20px; border: 1px solid var(--line); background: var(--surface); color: var(--ink); font-size: 30px; font-weight: 700">浅草</button>
    <button class="jp" style="height: 76px; border-radius: 20px; border: 1px solid var(--line); background: var(--surface); color: var(--ink); font-size: 30px; font-weight: 700">押切</button>
    <button class="jp" style="height: 76px; border-radius: 20px; border: 1px solid var(--line); background: var(--surface); color: var(--ink); font-size: 30px; font-weight: 700">上野</button>
  </div>
  <p style="margin: auto 0 0; text-align: center; font-size: 12px; color: var(--ink-muted)">わからなければ左にスワイプ</p>''')
B['RevKanjiResult'] = dict(title='Reverse · 漢字: answer picked', body=topbar()+card(f'''    {chip()}
    <p class="jp" lang="ja" style="margin: 0; font-size: 56px; line-height: 64px; font-weight: 700">押上</p>
    <p class="jp" lang="ja" style="margin: 0; font-size: 20px; font-weight: 300; letter-spacing: .2em; color: var(--ink-muted)">おしあげ</p>
    <p style="margin: 6px 0 0; font-size: 16px; font-weight: 600">Oshiage (Skytree)</p>''', h=260)+'''  <p style="margin: 20px 0 10px; text-align: center; font-size: 14px; font-weight: 700">正解！</p>
  <div style="display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 10px">
    <button class="jp" style="height: 76px; border-radius: 20px; border: 2px solid var(--lime); background: var(--lime); color: #1F1A1C; font-size: 30px; font-weight: 700">押上</button>
    <button class="jp" style="height: 76px; border-radius: 20px; border: 1px solid var(--line); background: var(--surface); color: var(--ink-muted); font-size: 30px; font-weight: 700; opacity: .5">浅草</button>
    <button class="jp" style="height: 76px; border-radius: 20px; border: 1px solid var(--line); background: var(--surface); color: var(--ink-muted); font-size: 30px; font-weight: 700; opacity: .5">押切</button>
    <button class="jp" style="height: 76px; border-radius: 20px; border: 1px solid var(--line); background: var(--surface); color: var(--ink-muted); font-size: 30px; font-weight: 700; opacity: .5">上野</button>
  </div>
  <button class="pill" style="margin-top: auto; border: 0; background: var(--ink); color: var(--bg)">次へ</button>''')

# ---------- 4. Short-term repetition ----------
B['RepeatQueued'] = dict(title='Repeat · Missed card is queued', body=topbar()+'''  <button style="margin-top: 16px; width: 100%; box-sizing: border-box; padding: 10px 14px 12px; border: 0; border-radius: 16px; background: var(--sakura-soft); color: var(--ink); font-family: inherit; text-align: left; display: flex; align-items: center; gap: 10px; position: relative; overflow: hidden">
    <span style="font-size: 11px; font-weight: 700; color: var(--sakura-ink); white-space: nowrap">さっきの単語</span>
    <span class="jp" style="font-size: 20px; font-weight: 700">押上</span>
    <span class="jp" style="font-size: 15px; font-weight: 300; letter-spacing: .12em; color: var(--ink-muted)">おしあげ</span>
    <span style="margin-left: auto; padding: 2px 8px; border-radius: 999px; background: var(--surface); font-size: 12px; font-weight: 600; white-space: nowrap">3枚後にもう一度</span>
    <span aria-hidden="true" style="position: absolute; left: 0; bottom: 0; height: 3px; width: 60%; background: var(--sakura)"></span>
  </button>'''+card(f'''    {chip()}
    <span class="jp" style="font-size: 88px; line-height: 96px; font-weight: 700">浅草</span>''', h=300).replace('margin-top: 24px','margin-top: 12px')+answer_zone("", 4)+bottom_buttons())
B['RepeatBack'] = dict(title='Repeat · It comes back a few cards later', body=topbar("8 / 20")+card(f'''    {chip()}
    <span style="position: absolute; top: 16px; right: 16px; display: flex; align-items: center; gap: 6px; padding: 4px 10px; border-radius: 999px; background: var(--sakura-soft); color: var(--sakura-ink); font-size: 12px; font-weight: 700">↻ もう一度</span>
    <span class="jp" style="font-size: 88px; line-height: 96px; font-weight: 700">押上</span>''')+answer_zone("", 4)+'''  <p style="margin: 14px 0 0; text-align: center; font-size: 13px; color: var(--ink-muted)">正解するまで、数枚おきに戻ってきます</p>'''+bottom_buttons())

# ---------- 5. Summary ----------
def ring(pct):
    import math
    r=54; c=2*math.pi*r; off=c*(1-pct/100)
    return f'<svg width="136" height="136" viewBox="0 0 136 136" role="img" aria-label="正答率 {pct}%"><circle cx="68" cy="68" r="{r}" fill="none" stroke="var(--line)" stroke-width="12"></circle><circle cx="68" cy="68" r="{r}" fill="none" stroke="var(--sakura-ink)" stroke-width="12" stroke-linecap="round" stroke-dasharray="{c:.1f}" stroke-dashoffset="{off:.1f}" transform="rotate(-90 68 68)"></circle></svg>'
missed_rows = ''.join(f'''      <button style="width: 100%; min-height: 52px; box-sizing: border-box; padding: 8px 12px; border: 0; border-bottom: 1px solid var(--line); background: transparent; color: var(--ink); font-family: inherit; text-align: left; display: flex; align-items: center; gap: 10px">
        <span class="jp" style="font-size: 18px; font-weight: 700; min-width: 56px">{w}</span><span class="jp" style="font-size: 13px; font-weight: 300; letter-spacing: .08em; color: var(--ink-muted)">{r}</span><span style="margin-left: auto; font-size: 13px; font-weight: 600">{m}</span>{flag}
      </button>''' for w,r,m,flag in [("押上","おしあげ","Oshiage",'<span style="padding: 1px 7px; border-radius: 999px; background: var(--sakura-soft); color: var(--sakura-ink); font-size: 11px; font-weight: 700">苦手</span>'),("神保町","じんぼうちょう","Jimbocho",""),("御徒町","おかちまち","Okachimachi","")])
B['SummaryRing'] = dict(title='Summary A · Accuracy ring + missed words', body=f'''  <div style="display: flex; flex-direction: column; align-items: center; gap: 6px">
    <p style="margin: 0; display: flex; align-items: center; gap: 6px; font-size: 13px; font-weight: 600; color: var(--sakura-ink)">{FLAME}12日連続</p>
    <h1 style="margin: 0; font-size: 26px; font-weight: 700">おつかれさま！</h1>
  </div>
  <div style="margin-top: 16px; display: flex; align-items: center; justify-content: center; position: relative">
    {ring(85)}
    <div style="position: absolute; display: flex; flex-direction: column; align-items: center"><strong style="font-size: 30px; line-height: 34px">85%</strong><span style="font-size: 11px; color: var(--ink-muted)">1回目で正解</span></div>
  </div>
  <div style="margin-top: 14px; display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 8px; text-align: center">
    <div style="padding: 10px 4px; border-radius: 16px; background: var(--surface); border: 1px solid var(--line)"><strong style="font-size: 20px">20</strong><div style="font-size: 11px; color: var(--ink-muted)">単語</div></div>
    <div style="padding: 10px 4px; border-radius: 16px; background: var(--surface); border: 1px solid var(--line)"><strong style="font-size: 20px">6:12</strong><div style="font-size: 11px; color: var(--ink-muted)">かかった時間</div></div>
    <div style="padding: 10px 4px; border-radius: 16px; background: var(--surface); border: 1px solid var(--line)"><strong style="font-size: 20px">3</strong><div style="font-size: 11px; color: var(--ink-muted)">まちがえた</div></div>
  </div>
  <p style="margin: 18px 0 4px; font-size: 13px; font-weight: 600; color: var(--ink-muted)">まちがえた単語</p>
  <div style="border-radius: 16px; background: var(--surface); border: 1px solid var(--line); overflow: hidden">
{missed_rows}
  </div>
  <div style="margin-top: auto; display: flex; flex-direction: column; gap: 10px">
    <button class="pill" style="border: 0; background: var(--sakura-ink); color: #FFFFFF">まちがえた3語を復習</button>
    <div style="display: flex; gap: 10px"><button class="pill" style="flex: 1; border: 1px solid var(--line); background: var(--surface); color: var(--ink)">もう一度</button><button class="pill" style="flex: 1; border: 1px solid var(--line); background: var(--surface); color: var(--ink)">デッキ一覧</button></div>
  </div>''')
B['SummaryCards'] = dict(title='Summary B · Missed words as a card stack', body=f'''  <h1 style="margin: 0; font-size: 26px; font-weight: 700">おつかれさま！</h1>
  <p style="margin: 4px 0 0; font-size: 15px; color: var(--ink-muted)">20語中17語を1回目で正解（85%）</p>
  <div aria-hidden="true" style="margin-top: 16px; height: 10px; border-radius: 999px; background: var(--line); overflow: hidden; display: flex"><div style="width: 85%; background: var(--lime)"></div><div style="width: 15%; background: var(--sakura)"></div></div>
  <div style="margin-top: 8px; display: flex; justify-content: space-between; font-size: 12px; color: var(--ink-muted)"><span>正解 17</span><span>まちがい 3 · 6分12秒</span></div>
  <div style="margin-top: 20px; display: flex; align-items: center; gap: 10px; padding: 12px 14px; border-radius: 16px; background: var(--sakura-soft)"><span style="color: var(--sakura-ink)">{FLAME}</span><div><strong style="font-size: 15px">12日連続！</strong><div style="font-size: 12px; color: var(--ink-muted)">明日も続けると13日</div></div></div>
  <p style="margin: 20px 0 8px; font-size: 13px; font-weight: 600; color: var(--ink-muted)">まちがえた単語（タップで答え）</p>
  <div style="display: flex; gap: 10px; overflow: hidden">
    <button style="flex: none; width: 132px; height: 150px; border-radius: 20px; border: 1px solid var(--line); background: var(--surface); color: var(--ink); font-family: inherit; display: flex; flex-direction: column; align-items: center; justify-content: center; gap: 4px; position: relative"><span style="position: absolute; top: 10px; right: 10px; padding: 1px 7px; border-radius: 999px; background: var(--sakura-soft); color: var(--sakura-ink); font-size: 11px; font-weight: 700">苦手</span><span class="jp" style="font-size: 30px; font-weight: 700">押上</span><span class="jp" style="font-size: 13px; font-weight: 300; color: var(--ink-muted)">おしあげ</span><span style="font-size: 12px; font-weight: 600">Oshiage</span></button>
    <button style="flex: none; width: 132px; height: 150px; border-radius: 20px; border: 1px solid var(--line); background: var(--surface); color: var(--ink); font-family: inherit; display: flex; flex-direction: column; align-items: center; justify-content: center; gap: 4px"><span class="jp" style="font-size: 30px; font-weight: 700">神保町</span><span class="jp" style="font-size: 13px; font-weight: 300; color: var(--ink-muted)">じんぼうちょう</span><span style="font-size: 12px; font-weight: 600">Jimbocho</span></button>
    <button style="flex: none; width: 132px; height: 150px; border-radius: 20px; border: 1px solid var(--line); background: var(--surface); color: var(--ink); font-family: inherit; display: flex; flex-direction: column; align-items: center; justify-content: center; gap: 4px"><span class="jp" style="font-size: 30px; font-weight: 700">御徒町</span><span class="jp" style="font-size: 13px; font-weight: 300; color: var(--ink-muted)">おかちまち</span><span style="font-size: 12px; font-weight: 600">Okachimachi</span></button>
  </div>
  <div style="margin-top: auto; display: flex; flex-direction: column; gap: 10px">
    <button class="pill" style="border: 0; background: var(--sakura-ink); color: #FFFFFF">まちがえた3語を復習</button>
    <div style="display: flex; gap: 10px"><button class="pill" style="flex: 1; border: 1px solid var(--line); background: var(--surface); color: var(--ink)">もう一度</button><button class="pill" style="flex: 1; border: 1px solid var(--line); background: var(--surface); color: var(--ink)">デッキ一覧</button></div>
  </div>''')

# ---------- 6. Stats ----------
import random
random.seed(7)
def heat(weeks=18):
    cols=[]
    shades=['var(--sunken)','#F2DDE0','#E3AAB4','#C87985','#A84D5B']
    for w in range(weeks):
        cells=''.join(f'<span style="width: 13px; height: 13px; border-radius: 3px; background: {shades[(0 if random.random()<.28 else random.randint(1,4)) if w<weeks-1 or d<5 else 0]}"></span>' for d in range(7))
        cols.append(f'<div style="display: flex; flex-direction: column; gap: 3px">{cells}</div>')
    return f'<div role="img" aria-label="過去18週間の学習日" style="display: flex; gap: 3px">{"".join(cols)}</div>'
def deckbar(name,color,done,total):
    pct=round(done/total*100)
    return f'''    <div style="display: flex; flex-direction: column; gap: 6px"><div style="display: flex; justify-content: space-between; font-size: 13px"><span style="display: flex; align-items: center; gap: 6px; font-weight: 600"><span style="width: 8px; height: 8px; border-radius: 50%; background: {color}"></span>{name}</span><span style="color: var(--ink-muted)">{done} / {total}</span></div><div style="height: 6px; border-radius: 999px; background: var(--line); overflow: hidden"><div style="width: {pct}%; height: 100%; background: {color}"></div></div></div>'''
TABS = '''  <nav aria-label="メイン" style="margin: auto -20px -32px; padding: 8px 20px 28px; display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); border-top: 1px solid var(--line); background: var(--surface); font-size: 11px; font-weight: 600; text-align: center; color: var(--ink-muted)">
    <a href="#" style="color: inherit; text-decoration: none; padding: 8px 0">ホーム</a><a href="#" style="color: inherit; text-decoration: none; padding: 8px 0">検索</a><a href="#" style="color: var(--ink); text-decoration: none; padding: 8px 0; border-radius: 12px; background: var(--sakura-soft)">記録</a><a href="#" style="color: inherit; text-decoration: none; padding: 8px 0">追加</a>
  </nav>'''
B['StatsA'] = dict(title='Stats A · Streak, heatmap, decks', body=f'''  <h1 style="margin: 0; font-size: 28px; font-weight: 700">記録</h1>
  <div style="margin-top: 16px; display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 8px">
    <div style="padding: 12px; border-radius: 18px; background: var(--sakura-soft)"><span style="color: var(--sakura-ink)">{FLAME}</span><div style="font-size: 24px; font-weight: 700">12日</div><div style="font-size: 11px; color: var(--ink-muted)">連続</div></div>
    <div style="padding: 12px; border-radius: 18px; background: var(--surface); border: 1px solid var(--line)"><div style="height: 18px"></div><div style="font-size: 24px; font-weight: 700">348</div><div style="font-size: 11px; color: var(--ink-muted)">覚えた単語</div></div>
    <div style="padding: 12px; border-radius: 18px; background: var(--surface); border: 1px solid var(--line)"><div style="height: 18px"></div><div style="font-size: 24px; font-weight: 700">82%</div><div style="font-size: 11px; color: var(--ink-muted)">30日の正答率</div></div>
  </div>
  <div style="margin-top: 14px; padding: 14px; border-radius: 18px; background: var(--surface); border: 1px solid var(--line)">
    <div style="display: flex; justify-content: space-between; margin-bottom: 10px; font-size: 13px; font-weight: 600"><span>学習した日</span><span style="color: var(--ink-muted); font-weight: 500">8月〜12月</span></div>
    {heat()}
    <div style="margin-top: 8px; display: flex; align-items: center; justify-content: flex-end; gap: 4px; font-size: 11px; color: var(--ink-muted)">少<span style="width: 10px; height: 10px; border-radius: 2px; background: var(--sunken)"></span><span style="width: 10px; height: 10px; border-radius: 2px; background: #F2DDE0"></span><span style="width: 10px; height: 10px; border-radius: 2px; background: #E3AAB4"></span><span style="width: 10px; height: 10px; border-radius: 2px; background: #C87985"></span><span style="width: 10px; height: 10px; border-radius: 2px; background: #A84D5B"></span>多</div>
  </div>
  <div style="margin-top: 14px; padding: 14px; border-radius: 18px; background: var(--surface); border: 1px solid var(--line); display: flex; flex-direction: column; gap: 12px">
{deckbar("My vocabulary","var(--sakura)",210,412)}
{deckbar("Common","var(--lilac)",64,150)}
{deckbar("駅名","var(--cobalt)",74,216)}
  </div>
{TABS}''')
def bars():
    vals=[60,72,68,80,77,85,82]; days=["月","火","水","木","金","土","日"]
    return ''.join(f'<div style="flex: 1; display: flex; flex-direction: column; align-items: center; gap: 4px"><div style="width: 100%; height: 90px; display: flex; align-items: flex-end"><div style="width: 100%; height: {v}%; border-radius: 6px 6px 2px 2px; background: {"var(--sakura-ink)" if i==6 else "var(--sakura-soft)"}"></div></div><span style="font-size: 11px; color: var(--ink-muted)">{d}</span></div>' for i,(v,d) in enumerate(zip(vals,days)))
B['StatsB'] = dict(title='Stats B · Week view + 苦手 list', body=f'''  <h1 style="margin: 0; font-size: 28px; font-weight: 700">記録</h1>
  <div style="margin-top: 14px; padding: 16px; border-radius: 20px; background: var(--ink); color: var(--bg); display: flex; align-items: center; gap: 14px">
    <span style="width: 48px; height: 48px; border-radius: 50%; background: var(--sakura); color: #FFFFFF; display: flex; align-items: center; justify-content: center">{FLAME}</span>
    <div><div style="font-size: 22px; font-weight: 700">12日連続</div><div style="font-size: 12px; opacity: .8">最長 21日 · 今日はもう学習済み</div></div>
  </div>
  <div style="margin-top: 14px; padding: 14px; border-radius: 18px; background: var(--surface); border: 1px solid var(--line)">
    <div style="display: flex; justify-content: space-between; font-size: 13px; font-weight: 600"><span>今週の正答率</span><span>82%</span></div>
    <div role="img" aria-label="曜日ごとの正答率" style="margin-top: 10px; display: flex; gap: 8px">{bars()}</div>
  </div>
  <div style="margin-top: 14px; padding: 14px; border-radius: 18px; background: var(--surface); border: 1px solid var(--line)">
    <div style="display: flex; justify-content: space-between; align-items: center"><span style="font-size: 13px; font-weight: 600">苦手な単語 · 9語</span><button style="height: 32px; padding: 0 12px; border: 0; border-radius: 999px; background: var(--sakura-soft); color: var(--ink); font-family: inherit; font-size: 12px; font-weight: 700">練習する</button></div>
    <div style="margin-top: 10px; display: flex; flex-wrap: wrap; gap: 6px">
      <span class="jp" style="padding: 6px 10px; border-radius: 10px; background: var(--sunken); font-size: 15px; font-weight: 700">押上</span><span class="jp" style="padding: 6px 10px; border-radius: 10px; background: var(--sunken); font-size: 15px; font-weight: 700">意思表示</span><span class="jp" style="padding: 6px 10px; border-radius: 10px; background: var(--sunken); font-size: 15px; font-weight: 700">世辞</span><span class="jp" style="padding: 6px 10px; border-radius: 10px; background: var(--sunken); font-size: 15px; font-weight: 700">支度</span><span class="jp" style="padding: 6px 10px; border-radius: 10px; background: var(--sunken); font-size: 15px; font-weight: 700">御徒町</span><span style="padding: 6px 10px; font-size: 13px; color: var(--ink-muted)">+4</span>
    </div>
  </div>
{TABS}''')
def deck(name,color,count,pct,extra=''):
    return f'''    <button style="width: 100%; min-height: 76px; box-sizing: border-box; padding: 14px 16px; border-radius: 20px; border: 0; background: {color}; color: #1F1A1C; font-family: inherit; text-align: left; display: flex; align-items: center; gap: 12px; box-shadow: 0 8px 20px rgba(31,26,28,.08)">
      <span style="display: flex; flex-direction: column; gap: 2px"><strong style="font-size: 18px">{name}</strong><span style="font-size: 12px; opacity: .8">{count}</span></span>{extra}<span style="margin-left: auto; font-size: 13px; font-weight: 600">{pct}</span>
    </button>'''
B['HomeStreak'] = dict(title='Home · Streak + 苦手 deck', body=f'''  <div style="display: flex; align-items: center; justify-content: space-between">
    <h1 style="margin: 0; font-size: 30px; font-weight: 700; letter-spacing: -.02em">Tango</h1>
    <span style="height: 34px; padding: 0 12px; border-radius: 999px; background: var(--sakura-soft); color: var(--sakura-ink); display: flex; align-items: center; gap: 6px; font-size: 14px; font-weight: 700">{FLAME}12</span>
  </div>
  <p style="margin: 4px 0 18px; font-size: 14px; color: var(--ink-muted)">今日はまだ学習していません</p>
  <div style="display: flex; flex-direction: column; gap: 10px">
    <button style="width: 100%; min-height: 76px; box-sizing: border-box; padding: 14px 16px; border-radius: 20px; border: 2px dashed var(--sakura); background: var(--surface); color: var(--ink); font-family: inherit; text-align: left; display: flex; align-items: center; gap: 12px">
      <span style="display: flex; flex-direction: column; gap: 2px"><strong style="font-size: 18px">苦手</strong><span style="font-size: 12px; color: var(--ink-muted)">よく間違える9語</span></span><span style="margin-left: auto; height: 32px; padding: 0 12px; border-radius: 999px; background: var(--sakura-ink); color: #FFFFFF; display: flex; align-items: center; font-size: 13px; font-weight: 700">練習</span>
    </button>
{deck("My vocabulary","#F2DDE0","412語","51%")}
{deck("Common","var(--lilac)","150語","43%")}
{deck("School","var(--lime)","88語","20%")}
    <button style="width: 100%; min-height: 76px; box-sizing: border-box; padding: 14px 16px; border-radius: 20px; border: 0; background: var(--cobalt); color: #FFFFFF; font-family: inherit; text-align: left; display: flex; align-items: center; gap: 12px"><span style="display: flex; flex-direction: column; gap: 2px"><strong style="font-size: 18px">駅名</strong><span style="font-size: 12px; opacity: .85">216語</span></span><span style="margin-left: auto; font-size: 13px; font-weight: 600">34%</span></button>
  </div>
{TABS}''')

# ---------- 7. Offline ----------
B['OfflineHome'] = dict(title='Offline · Banner + what still works', body=f'''  <div role="status" style="display: flex; align-items: center; gap: 10px; padding: 10px 14px; border-radius: 14px; background: var(--ink); color: var(--bg); font-size: 13px; font-weight: 600">{CLOUD}<span>オフライン · 保存済みのデッキで学習できます</span></div>
  <h1 style="margin: 18px 0 14px; font-size: 30px; font-weight: 700; letter-spacing: -.02em">Tango</h1>
  <div style="display: flex; flex-direction: column; gap: 10px">
{deck("My vocabulary","#F2DDE0","412語 · 保存済み","51%")}
{deck("Common","var(--lilac)","150語 · 保存済み","43%")}
{deck("School","var(--lime)","88語 · 保存済み","20%")}
    <button style="width: 100%; min-height: 76px; box-sizing: border-box; padding: 14px 16px; border-radius: 20px; border: 0; background: var(--cobalt); color: #FFFFFF; font-family: inherit; text-align: left; display: flex; align-items: center; gap: 12px"><span style="display: flex; flex-direction: column; gap: 2px"><strong style="font-size: 18px">駅名</strong><span style="font-size: 12px; opacity: .85">216語 · 保存済み</span></span><span style="margin-left: auto; font-size: 13px; font-weight: 600">34%</span></button>
  </div>
  <nav aria-label="メイン" style="margin: auto -20px -32px; padding: 8px 20px 28px; display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); border-top: 1px solid var(--line); background: var(--surface); font-size: 11px; font-weight: 600; text-align: center; color: var(--ink-muted)">
    <a href="#" style="color: var(--ink); text-decoration: none; padding: 8px 0; border-radius: 12px; background: var(--sakura-soft)">ホーム</a><a href="#" aria-disabled="true" style="color: inherit; opacity: .45; text-decoration: none; padding: 8px 0">検索</a><a href="#" style="color: inherit; text-decoration: none; padding: 8px 0">記録</a><a href="#" aria-disabled="true" style="color: inherit; opacity: .45; text-decoration: none; padding: 8px 0">追加</a>
  </nav>''')
B['OfflineStudy'] = dict(title='Offline · AI button explains itself', body=topbar()+card(f'''    {chip()}
    <span class="jp" style="font-size: 88px; line-height: 96px; font-weight: 700">押上</span>''', h=300)+answer_zone("", 4)+f'''  <button disabled style="margin-top: 16px; align-self: center; height: 44px; padding: 0 16px; border: 1px dashed var(--line); border-radius: 999px; background: transparent; color: var(--ink-muted); font-family: inherit; font-size: 13px; font-weight: 600; display: flex; align-items: center; gap: 8px">{CLOUD}AIヒントはオンライン時のみ</button>'''+bottom_buttons())

ORDER = [("ModePick","RandomSlot","RandomCards","RandomDots"),("RevMeaning","RevKanji","RevKanjiResult","RepeatQueued","RepeatBack"),("SummaryRing","SummaryCards","StatsA","StatsB","HomeStreak"),("OfflineHome","OfflineStudy")]
ROWNOTES = ["Modes + random pick animation","Reverse cards + short-term repetition","Summary, stats, streaks, 苦手","Offline mode"]
if sys.argv[1] == 'canvas':
    p='/home/claude/tsc/project/canvas.json'
    c=json.load(open(p))
    c["pages"]=[{"id":"study","name":"Splash & study screen"},{"id":"next","name":"Next features"}]
    y=0
    for r,row in enumerate(ORDER):
        c["notes"][f"next{r}"]={"x":0,"y":y-300,"text":ROWNOTES[r],"kind":"title1","maxW":2300,"page":"next"}
        for i,n in enumerate(row):
            c["boards"][n+".dc.html"]={"x":470*i,"y":y,"w":390,"h":844,"title":B[n]["title"],"radius":44,"page":"next"}
            if n+".dc.html" not in c["order"]: c["order"].append(n+".dc.html")
        y+=844+120+300
    json.dump(c,open(p,'w'),ensure_ascii=False,indent=1)
    print("canvas ok")
else:
    for n in sys.argv[1:]:
        v=B[n]
        open(f'/home/claude/tsc/project/{n}.dc.html','w').write(HEAD.format(title=v['title'], css=v.get('css',''), body=v['body']))
        print(n)
