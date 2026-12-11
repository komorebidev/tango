import sys, json
exec(open('/home/claude/tsc/gen/mascot.py').read().split('ROWS = ')[0])
CELLS = [
 ("still", "止まる", "動かない。いちばん静か", "MascotTanuki", ""),
 ("blink", "まばたき", "数秒に一回、目をぱちっ", "MascotBunny", "blink"),
 ("breathe", "いき", "ゆっくりふくらむ。ほぼ気づかない", "MascotOwl", "breathe"),
 ("tilt", "かしげる", "ときどき首をかしげる", "MascotShiba", "tilt"),
 ("look", "きょろきょろ", "目だけ左右を見る", "MascotHamster", "look"),
 ("tap", "タップで反応", "ふだんは静か。さわると跳ねる", "MascotNeko", "tap"),
]
cells=""
for key,jp,sub,m,cls in CELLS:
    inner = svg(M[m][2], "encourage" if key in ("look","blink") else "happy", 150, f"{M[m][0]}：{jp}")
    if key=="tap":
        art=f'<button class="tapme" aria-label="さわってみる" style="border: 0; background: transparent; padding: 0; cursor: pointer">{inner}</button>'
    else:
        art=f'<div class="{cls}">{inner}</div>'
    rec = '<span style="padding: 2px 8px; border-radius: 999px; background: #A84D5B; color: #FFFFFF; font-size: 11px; font-weight: 700">おすすめ</span>' if key in ("blink",) else ''
    cells+=f'''    <div style="padding: 16px 10px 14px; border-radius: 24px; background: #FFFFFF; border: 1px solid #EBD5D9; display: flex; flex-direction: column; align-items: center; gap: 4px">
      <div style="height: 156px; display: flex; align-items: flex-end">{art}</div>
      <div style="display: flex; align-items: center; gap: 6px"><strong style="font-size: 16px">{jp}</strong>{rec}</div>
      <span style="font-size: 12px; color: #6B5A5E">{sub}</span>
    </div>
'''
html=f'''<!doctype html>
<html lang="ja">
<head>
<meta charset="utf-8">
<title>Mascot idle animations</title>
<script src="./support.js"></script>
</head>
<body>
<x-dc>
<helmet>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Inter+Tight:wght@400;600;700&amp;family=Noto+Sans+JP:wght@400;700&amp;display=swap">
<style>
body{{margin:0}}
.blink .eyes{{animation:blink 4s infinite}}
@keyframes blink{{0%,92%,100%{{transform:scaleY(1)}}95%{{transform:scaleY(.1)}}}}
.breathe svg{{animation:breathe 3.6s ease-in-out infinite;transform-origin:50% 100%}}
@keyframes breathe{{0%,100%{{transform:scale(1,1)}}50%{{transform:scale(1.03,.98)}}}}
.tilt svg{{animation:tilt 6s ease-in-out infinite;transform-origin:50% 90%}}
@keyframes tilt{{0%,70%,100%{{transform:rotate(0)}}78%,88%{{transform:rotate(-7deg)}}}}
.look .eyes{{animation:look 5s ease-in-out infinite}}
@keyframes look{{0%,20%,100%{{transform:translateX(0)}}30%,45%{{transform:translateX(-4px)}}55%,70%{{transform:translateX(4px)}}}}
.tapme:active svg,.tapme:focus-visible svg{{animation:hop .5s cubic-bezier(.3,.7,.4,1)}}
.tapme svg{{transform-origin:50% 100%}}
@keyframes hop{{0%,100%{{transform:translateY(0) scale(1)}}35%{{transform:translateY(-16px) scale(.96,1.04)}}70%{{transform:translateY(0) scale(1.05,.95)}}}}
@media (prefers-reduced-motion: reduce){{.blink .eyes,.breathe svg,.tilt svg,.look .eyes,.tapme svg{{animation:none!important}}}}
</style>
</helmet>
<div style="width: 900px; height: 640px; box-sizing: border-box; padding: 28px; background: #FFF5F5; color: #1F1A1C; font-family: 'Inter Tight', 'Noto Sans JP', sans-serif">
  <h1 style="margin: 0; font-size: 26px; font-weight: 700">マスコットの待機アニメーション</h1>
  <p style="margin: 4px 0 18px; font-size: 14px; color: #6B5A5E">ふわふわ浮く動きの代わり。どれも「動きを減らす」設定では止まります。ねこはタップ（押し続け）で試せます。</p>
  <div style="display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 14px">
{cells}  </div>
</div>
</x-dc>
<script type="text/x-dc" data-dc-script data-props='{{"$preview":{{"width":900,"height":640}}}}'>
class Component extends DCLogic {{
  renderVals() {{ return {{}}; }}
}}
</script>
</body>
</html>
'''
open('/home/claude/tsc/project/MascotIdle.dc.html','w').write(html)
p='/home/claude/tsc/project/canvas.json'; cj=json.load(open(p))
cj["boards"]["MascotIdle.dc.html"]={"x":1880,"y":0,"w":900,"h":640,"title":"Mascot idle animations","radius":24,"page":"loading","is_interactive":True}
if "MascotIdle.dc.html" not in cj["order"]: cj["order"].append("MascotIdle.dc.html")
json.dump(cj,open(p,'w'),ensure_ascii=False,indent=1); print("ok")
