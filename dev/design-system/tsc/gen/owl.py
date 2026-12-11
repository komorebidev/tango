import sys, json
exec(open('/home/claude/tsc/gen/mascot.py').read().split('ROWS = ')[0])
def owl_c(e, body, belly, tuft, scarf, beak="#F0A23A"):
    return (f'<path d="M52 62 L62 36 L80 56Z" fill="{tuft}" {S}/><path d="M148 62 L138 36 L120 56Z" fill="{tuft}" {S}/>'
            f'<ellipse cx="100" cy="114" rx="62" ry="66" fill="{body}" {S}/>'
            f'<ellipse cx="100" cy="138" rx="36" ry="30" fill="{belly}"/>'
            f'<path d="M44 150 Q100 170 156 150 L156 162 Q100 182 44 162Z" fill="{scarf}" {S}/>'
            + face(100, 100, e, spread=24, owl=True, mouth_dy=40)
            + f'<path d="M94 112 L106 112 L100 122Z" fill="{beak}" stroke="{INK}" stroke-width="2.2" stroke-linejoin="round"/>' + extras(e))
V = [
 ("ラベンダー", "いまの色", "#D9C7EF", "#F4EEFB", "#B9A3D8", "#3D4FD1"),
 ("さくら", "Tangoのメイン色", "#F4C3CC", "#FFF1F3", "#E39AA8", "#A84D5B"),
 ("ミルクティー", "あたたかい茶色", "#D9B999", "#F8EDE1", "#B8916E", "#C87985"),
 ("ゆき", "白いふくろう", "#F7F4F2", "#FFFFFF", "#D9D2CE", "#DDF26B"),
 ("そら", "うすい青", "#BFD3F2", "#EEF4FD", "#93AEDB", "#F0603A"),
 ("まっちゃ", "やさしい緑", "#CFE0B4", "#F3F8EA", "#A9C487", "#A84D5B"),
]
cells = ""
for name, sub, body, belly, tuft, scarf in V:
    fn = lambda e, b=body, be=belly, t=tuft, sc=scarf: owl_c(e, b, be, t, sc)
    cells += f'''    <div style="padding: 12px 8px 14px; border-radius: 24px; background: #FFFFFF; border: 1px solid #EBD5D9; display: flex; flex-direction: column; align-items: center; gap: 4px">
      <div class="bob">{svg(fn, "happy", 150, f"ふくろう {name}")}</div>
      <div style="display: flex; gap: 2px">{svg(fn, "cheer", 56, "")}{svg(fn, "encourage", 56, "")}{svg(fn, "sleepy", 56, "")}</div>
      <strong style="font-size: 16px">{name}</strong>
      <span style="font-size: 12px; color: #6B5A5E">{sub}</span>
      <span aria-hidden="true" style="display: flex; gap: 4px; margin-top: 2px"><span style="width: 14px; height: 14px; border-radius: 50%; background: {body}; box-shadow: 0 0 0 1px rgba(31,26,28,.15)"></span><span style="width: 14px; height: 14px; border-radius: 50%; background: {scarf}; box-shadow: 0 0 0 1px rgba(31,26,28,.15)"></span></span>
    </div>
'''
html = f'''<!doctype html>
<html lang="ja">
<head>
<meta charset="utf-8">
<title>Owl colour options</title>
<script src="./support.js"></script>
</head>
<body>
<x-dc>
<helmet>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Inter+Tight:wght@400;600;700&amp;family=Noto+Sans+JP:wght@400;700&amp;display=swap">
<style>
body{{margin:0}}
.bob{{animation:bob 2.4s ease-in-out infinite}}
@keyframes bob{{0%,100%{{transform:translateY(0)}}50%{{transform:translateY(-5px)}}}}
@media (prefers-reduced-motion: reduce){{.bob{{animation:none}}}}
</style>
</helmet>
<div style="width: 900px; height: 860px; box-sizing: border-box; padding: 28px; background: #FFF5F5; color: #1F1A1C; font-family: 'Inter Tight', 'Noto Sans JP', sans-serif">
  <h1 style="margin: 0; font-size: 26px; font-weight: 700">ふくろうの色</h1>
  <p style="margin: 4px 0 18px; font-size: 14px; color: #6B5A5E">体の色とマフラーの色の組み合わせ。マフラーはデッキの色から。</p>
  <div style="display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 14px">
{cells}  </div>
</div>
</x-dc>
<script type="text/x-dc" data-dc-script data-props='{{"$preview":{{"width":900,"height":860}}}}'>
class Component extends DCLogic {{
  renderVals() {{ return {{}}; }}
}}
</script>
</body>
</html>
'''
open('/home/claude/tsc/project/OwlColors.dc.html','w').write(html)
p='/home/claude/tsc/project/canvas.json'; cj=json.load(open(p))
cj["boards"]["OwlColors.dc.html"]={"x":1880,"y":2640,"w":900,"h":860,"title":"Owl colour options","radius":24,"page":"mascot"}
if "OwlColors.dc.html" not in cj["order"]: cj["order"].append("OwlColors.dc.html")
json.dump(cj,open(p,'w'),ensure_ascii=False,indent=1); print("ok")
