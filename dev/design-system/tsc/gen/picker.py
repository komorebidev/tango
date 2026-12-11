import sys, json, math
_src = open('/home/claude/tsc/gen/mascot.py').read().split('ROWS = ')[0]
exec(_src)
ORDER = ["MascotBunny","MascotTanuki","MascotShiba","MascotOwl","MascotHamster","MascotNeko"]
SHUF = '<svg width="30" height="30" viewBox="0 0 24 24" fill="none" stroke="#A84D5B" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M16 3h5v5M4 20L21 3M21 16v5h-5M15 15l6 6M4 4l5 5"></path></svg>'
NONE = '<svg width="30" height="30" viewBox="0 0 24 24" fill="none" stroke="#6B5A5E" stroke-width="2" stroke-linecap="round" aria-hidden="true"><circle cx="12" cy="12" r="8"></circle><path d="M6.5 17.5l11-11"></path></svg>'
FLAME = '<svg width="16" height="16" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M12 2c1 3 4 5 4 9a4 4 0 0 1-8 0c0-1.5.6-2.6 1.4-3.4C9.6 9.2 11 9 11 6.5 11 5 11.5 3.5 12 2z"></path></svg>'
HEAD = '''<!doctype html>
<html lang="ja">
<head>
<meta charset="utf-8">
<title>{title}</title>
<script src="./support.js"></script>
</head>
<body>
<x-dc>
<helmet>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Inter+Tight:wght@400;500;600;700&amp;family=Noto+Sans+JP:wght@300;400;700;900&amp;display=swap">
<style>
body{{margin:0}}
.bob{{animation:bob 2.4s ease-in-out infinite;transform-origin:50% 90%}}
@keyframes bob{{0%,100%{{transform:translateY(0)}}50%{{transform:translateY(-6px)}}}}
.jump{{animation:jump 1s cubic-bezier(.3,.7,.4,1) infinite;transform-origin:50% 100%}}
@keyframes jump{{0%,100%{{transform:translateY(0) scale(1)}}30%{{transform:translateY(-14px) scale(.96,1.04)}}60%{{transform:translateY(0) scale(1.05,.95)}}}}
@media (prefers-reduced-motion: reduce){{.bob,.jump{{animation:none}}}}
</style>
</helmet>
<div style="width: 390px; height: 844px; box-sizing: border-box; background: #FFF5F5; color: #1F1A1C; font-family: 'Inter Tight', 'Noto Sans JP', sans-serif; display: flex; flex-direction: column; position: relative; overflow: hidden">
{body}
</div>
</x-dc>
<script type="text/x-dc" data-dc-script data-props='{{"$preview":{{"width":390,"height":844}}}}'>
class Component extends DCLogic {{
  renderVals() {{ return {{}}; }}
}}
</script>
</body>
</html>
'''
def tile(key, sel=False, size=72):
    jp, en, fn = M[key][0], M[key][1], M[key][2]
    border = 'border: 2px solid #A84D5B; background: #FFFFFF' if sel else 'border: 1px solid #EBD5D9; background: #FFFFFF'
    check = '<span aria-hidden="true" style="position: absolute; top: 6px; right: 6px; width: 20px; height: 20px; border-radius: 50%; background: #A84D5B; color: #FFFFFF; font-size: 12px; font-weight: 700; display: flex; align-items: center; justify-content: center">✓</span>' if sel else ''
    return f'''<button aria-pressed="{'true' if sel else 'false'}" style="position: relative; min-height: 104px; padding: 6px 4px 8px; border-radius: 18px; {border}; font-family: inherit; color: #1F1A1C; display: flex; flex-direction: column; align-items: center; gap: 2px">{check}{svg(fn, "happy", size, jp)}<span style="font-size: 12px; font-weight: 600">{jp}</span></button>'''
def special(icon, label, sub):
    return f'''<button aria-pressed="false" style="min-height: 104px; padding: 6px 4px 8px; border-radius: 18px; border: 1px dashed #D9B8C0; background: #FFFFFF; font-family: inherit; color: #1F1A1C; display: flex; flex-direction: column; align-items: center; justify-content: center; gap: 4px"><span style="width: 52px; height: 52px; border-radius: 50%; background: #FBECEF; display: flex; align-items: center; justify-content: center">{icon}</span><span style="font-size: 12px; font-weight: 600">{label}</span><span style="font-size: 10px; color: #6B5A5E">{sub}</span></button>'''

grid = "".join(tile(k, k=="MascotBunny") for k in ORDER) + special(SHUF, "ランダム", "毎日かわる") + special(NONE, "なし", "表示しない")

# ---- A: bottom sheet over the 記録 page ----
A = f'''  <div aria-hidden="true" style="padding: 56px 20px 0; opacity: .5">
    <h1 style="margin: 0; font-size: 32px; font-weight: 700">記録</h1>
    <div style="margin-top: 16px; height: 80px; border-radius: 24px; background: #1F1A1C"></div>
    <div style="margin-top: 14px; height: 160px; border-radius: 24px; background: #FFFFFF; border: 1px solid #EBD5D9"></div>
  </div>
  <div aria-hidden="true" style="position: absolute; inset: 0; background: rgba(31,26,28,.32)"></div>
  <div role="dialog" aria-label="マスコットをえらぶ" style="position: absolute; left: 0; right: 0; bottom: 0; padding: 10px 16px 28px; border-radius: 28px 28px 0 0; background: #FFF5F5; box-shadow: 0 -12px 40px rgba(31,26,28,.18)">
    <div aria-hidden="true" style="width: 40px; height: 5px; margin: 0 auto 12px; border-radius: 999px; background: #D9B8C0"></div>
    <div style="display: flex; align-items: center; justify-content: space-between">
      <h2 style="margin: 0; font-size: 20px; font-weight: 700">マスコット</h2>
      <button style="height: 36px; padding: 0 14px; border: 0; border-radius: 999px; background: #1F1A1C; color: #FFFFFF; font-family: inherit; font-size: 14px; font-weight: 600">完了</button>
    </div>
    <p style="margin: 4px 0 12px; font-size: 13px; color: #6B5A5E">いつでも変えられます</p>
    <div style="display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: 8px">{grid}</div>
  </div>'''

# ---- B: settings page with big live preview ----
B = f'''  <div style="padding: 56px 20px 0; display: flex; flex-direction: column; flex: 1">
    <button style="align-self: flex-start; height: 36px; padding: 0 8px; margin-left: -8px; border: 0; background: transparent; color: #6B5A5E; font-family: inherit; font-size: 14px; font-weight: 600">← 記録</button>
    <h1 style="margin: 4px 0 0; font-size: 28px; font-weight: 700">マスコット</h1>
    <div style="margin-top: 14px; height: 250px; border-radius: 28px; background: #FFFFFF; border: 1px solid #EBD5D9; display: flex; flex-direction: column; align-items: center; justify-content: center; gap: 4px; position: relative">
      <div class="bob">{svg(M["MascotTanuki"][2], "cheer", 170, "たぬき")}</div>
      <p style="margin: 0; font-size: 18px; font-weight: 700">たぬき</p>
      <p style="margin: 0; font-size: 12px; color: #6B5A5E">頭に葉っぱ。学んで変わる、の意味。</p>
    </div>
    <p style="margin: 18px 0 8px; font-size: 13px; font-weight: 600; color: #6B5A5E">えらぶ</p>
    <div style="display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: 8px">{"".join(tile(k, k=="MascotTanuki", 60).replace("min-height: 104px","min-height: 88px") for k in ORDER)}{special(SHUF, "ランダム", "毎日かわる").replace("min-height: 104px","min-height: 88px").replace("width: 52px; height: 52px","width: 44px; height: 44px")}{special(NONE, "なし", "表示しない").replace("min-height: 104px","min-height: 88px").replace("width: 52px; height: 52px","width: 44px; height: 44px")}</div>
  </div>'''

# ---- C: summary with the mascot ----
c = 2*math.pi*56; off = c*(1-.9)
rows = "".join(f'''<button style="width: 100%; min-height: 48px; box-sizing: border-box; padding: 8px 12px; border: 0; border-bottom: 1px solid #EBD5D9; background: transparent; color: #1F1A1C; font-family: inherit; text-align: left; display: flex; align-items: center; gap: 10px"><span style="font-family: 'Noto Sans JP', sans-serif; font-size: 17px; font-weight: 700">{w}</span><span style="font-family: 'Noto Sans JP', sans-serif; font-size: 12px; font-weight: 300; letter-spacing: .08em; color: #6B5A5E">{r}</span><span style="margin-left: auto; font-size: 12px; font-weight: 600">{m}</span></button>''' for w,r,m in [("押上","おしあげ","Oshiage"),("神保町","じんぼうちょう","Jimbocho")])
C = f'''  <div style="padding: 52px 20px 28px; display: flex; flex-direction: column; flex: 1; text-align: center">
    <p style="margin: 0; display: inline-flex; align-self: center; align-items: center; gap: 4px; font-size: 13px; font-weight: 700; color: #A84D5B">{FLAME}12日連続</p>
    <div style="margin-top: 6px; display: flex; align-items: center; justify-content: center; gap: 4px">
      <div class="jump">{svg(M["MascotBunny"][2], "cheer", 132, "もち うさぎ：やったね")}</div>
      <div style="position: relative; margin-left: -8px; padding: 10px 14px; border-radius: 18px; background: #FFFFFF; border: 1px solid #EBD5D9; text-align: left; box-shadow: 0 6px 16px rgba(61,52,39,.06)">
        <span aria-hidden="true" style="position: absolute; left: -7px; top: 22px; width: 12px; height: 12px; background: #FFFFFF; border-left: 1px solid #EBD5D9; border-bottom: 1px solid #EBD5D9; transform: rotate(45deg)"></span>
        <strong style="display: block; font-size: 16px">やったね！</strong>
        <span style="font-size: 12px; color: #6B5A5E">20語中18語、1回目で正解</span>
      </div>
    </div>
    <div style="margin-top: 6px; display: flex; align-items: center; justify-content: center; gap: 16px">
      <div style="position: relative; width: 112px; height: 112px">
        <svg width="112" height="112" viewBox="0 0 136 136" aria-hidden="true" style="transform: rotate(-90deg)"><circle cx="68" cy="68" r="56" fill="none" stroke="#EBD5D9" stroke-width="12"></circle><circle cx="68" cy="68" r="56" fill="none" stroke="#A84D5B" stroke-width="12" stroke-linecap="round" stroke-dasharray="{c:.1f}" stroke-dashoffset="{off:.1f}"></circle></svg>
        <div style="position: absolute; inset: 0; display: flex; flex-direction: column; align-items: center; justify-content: center"><strong style="font-size: 26px">90%</strong><span style="font-size: 10px; color: #6B5A5E">1回目で正解</span></div>
      </div>
      <div style="display: flex; flex-direction: column; gap: 6px; text-align: left; font-size: 13px">
        <span><strong style="font-size: 18px">20</strong> 単語</span><span><strong style="font-size: 18px">6:12</strong> かかった時間</span><span><strong style="font-size: 18px">2</strong> まちがえた</span>
      </div>
    </div>
    <p style="margin: 16px 0 6px; text-align: left; font-size: 13px; font-weight: 600; color: #6B5A5E">まちがえた単語</p>
    <div style="border-radius: 16px; background: #FFFFFF; border: 1px solid #EBD5D9; overflow: hidden">{rows}</div>
    <div style="margin-top: auto; display: flex; flex-direction: column; gap: 10px">
      <button style="height: 52px; border: 0; border-radius: 999px; background: #A84D5B; color: #FFFFFF; font-family: inherit; font-size: 15px; font-weight: 600">まちがえた2語を復習</button>
      <div style="display: flex; gap: 10px"><button style="flex: 1; height: 52px; border: 1px solid #EBD5D9; border-radius: 999px; background: #FFFFFF; color: #1F1A1C; font-family: inherit; font-size: 15px; font-weight: 600">もう一度</button><button style="flex: 1; height: 52px; border: 1px solid #EBD5D9; border-radius: 999px; background: #FFFFFF; color: #1F1A1C; font-family: inherit; font-size: 15px; font-weight: 600">デッキ一覧</button></div>
    </div>
  </div>'''

# ---- D: summary, low score, different mascot ----
D = C.replace('svg(M["MascotBunny"]','').replace('やったね！','つぎは覚えられるよ').replace('20語中18語、1回目で正解','間違えた単語は復習でもう一度')
D = D.replace(svg(M["MascotBunny"][2], "cheer", 132, "もち うさぎ：やったね"), svg(M["MascotShiba"][2], "encourage", 132, "しば：がんばろ")).replace('90%','45%').replace(f'stroke-dashoffset="{off:.1f}"', f'stroke-dashoffset="{c*.55:.1f}"').replace('class="jump"','class="bob"')

B_ = {"PickSheet": ("Mascot picker A · Bottom sheet (from 記録)", A), "PickPage": ("Mascot picker B · Settings page with preview", B), "SumMascotHi": ("Summary with mascot · good score", C), "SumMascotLo": ("Summary with mascot · low score, other mascot", D)}
if sys.argv[1] == "canvas":
    p='/home/claude/tsc/project/canvas.json'; cj=json.load(open(p))
    y = 560+120+560+420+560+420  # below the mascot rows
    cj["notes"]["picker"]={"x":0,"y":y-300,"text":"Mascot picker + summary","kind":"title1","maxW":1800,"page":"mascot"}
    for i,k in enumerate(B_):
        cj["boards"][k+".dc.html"]={"x":470*i,"y":y,"w":390,"h":844,"title":B_[k][0],"radius":44,"page":"mascot"}
        if k+".dc.html" not in cj["order"]: cj["order"].append(k+".dc.html")
    json.dump(cj,open(p,'w'),ensure_ascii=False,indent=1); print("canvas")
else:
    for k in sys.argv[1:]:
        open(f'/home/claude/tsc/project/{k}.dc.html','w').write(HEAD.format(title=B_[k][0], body=B_[k][1])); print(k)
