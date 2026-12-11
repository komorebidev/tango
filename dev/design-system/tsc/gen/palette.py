import sys, json
def lum(h):
    h=h.lstrip('#'); r,g,b=[int(h[i:i+2],16)/255 for i in (0,2,4)]
    f=lambda c: c/12.92 if c<=0.03928 else ((c+0.055)/1.055)**2.4
    return 0.2126*f(r)+0.7152*f(g)+0.0722*f(b)
def cr(a,b):
    la,lb=lum(a),lum(b); hi,lo=max(la,lb),min(la,lb); return (hi+.05)/(lo+.05)
INK="#1F1A1C"
def on(c): return INK if cr(c,INK)>=cr(c,"#FFFFFF") else "#FFFFFF"
P = {
 "PalCurrent": ("いまの配色", "Current", [("さくら","#C87985"),("ライラック","#D9B8F5"),("ライム","#DDF26B"),("コバルト","#3D4FD1")], "#DDF26B", "#F0603A", "参考：ピンクから離れた鮮やかな色"),
 "PalHojicha": ("ほうじ茶", "Hojicha", [("さくら","#C87985"),("きなこ","#E3C79B"),("まっちゃ","#A8B58C"),("ほうじ茶","#8A5A44")], "#A8B58C", "#C8643F", "お茶と和菓子の色。いちばん落ち着いた組み合わせ"),
 "PalTerracotta": ("テラコッタ", "Terracotta", [("さくら","#C87985"),("ピーチ","#EDB298"),("サンド","#E6D5BC"),("ココア","#6E4B3E")], "#B7BD8C", "#C0573F", "素焼きの器と砂。ピンクと一番なじむ"),
 "PalPersimmon": ("かき", "Autumn persimmon", [("さくら","#C87985"),("かき","#E39A6A"),("からし","#D8B65E"),("くり","#7E5440")], "#AEBB8A", "#B9502F", "秋の色。温かく、メリハリも強い"),
 "PalRosewood": ("ローズウッド", "Dusty rose", [("さくら","#C87985"),("ブラッシュ","#ECCFC6"),("トープ","#A89585"),("ローズウッド","#7D4A55")], "#B4BE93", "#B5533A", "ピンクの仲間でまとめた、いちばん統一感のある案"),
}
FL='<svg width="14" height="14" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M12 2c1 3 4 5 4 9a4 4 0 0 1-8 0c0-1.5.6-2.6 1.4-3.4C9.6 9.2 11 9 11 6.5 11 5 11.5 3.5 12 2z"></path></svg>'
def board(key):
    jp,en,decks,ok,bad,desc = P[key]
    names=["My vocabulary","Common","School","駅名"]
    stack=""
    for i,((cname,c),n) in enumerate(zip(decks,names)):
        fg=on(c)
        stack+=f'<div style="{"margin-top: -22px; " if i else ""}height: 84px; box-sizing: border-box; padding: 14px 18px; border-radius: 26px; background: {c}; color: {fg}; display: flex; justify-content: space-between; box-shadow: 0 -2px 0 rgba(255,255,255,.35) inset"><span style="font-size: 22px; font-weight: 500">{n}</span><span style="font-size: 13px">{["51%","43%","20%","34%"][i]}</span></div>'
    sw=""
    for cname,c in decks+[("正解",ok),("まちがい",bad)]:
        fg=on(c); ratio=cr(c,fg)
        sw+=f'''<div style="display: flex; flex-direction: column; gap: 3px"><span style="height: 44px; border-radius: 12px; background: {c}; color: {fg}; display: flex; align-items: center; justify-content: center; font-size: 11px; font-weight: 700">Aa {ratio:.1f}</span><span style="font-size: 10px; font-weight: 600">{cname}</span><span style="font-size: 9px; color: #6B5A5E">{c}</span></div>'''
    okfg=on(ok)
    tiles=''.join(f'<span style="width: 38px; height: 44px; border-radius: 12px; background: {ok}; color: {okfg}; display: flex; align-items: center; justify-content: center; font-family: \'Noto Sans JP\', sans-serif; font-size: 18px">{ch}</span>' for ch in "おしあ")
    tiles+=f'<span style="width: 38px; height: 44px; box-sizing: border-box; border-radius: 12px; border: 2px solid {bad}; background: #FFFFFF; color: #A84D5B; display: flex; align-items: center; justify-content: center; font-family: \'Noto Sans JP\', sans-serif; font-size: 18px">け</span>'
    return f'''<!doctype html>
<html lang="ja">
<head>
<meta charset="utf-8">
<title>Palette · {en}</title>
<script src="./support.js"></script>
</head>
<body>
<x-dc>
<helmet>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Inter+Tight:wght@400;500;600;700&amp;family=Noto+Sans+JP:wght@300;400;700&amp;display=swap">
<style>body{{margin:0}}</style>
</helmet>
<div style="width: 390px; height: 844px; box-sizing: border-box; padding: 48px 20px 24px; background: #FFF5F5; color: #1F1A1C; font-family: 'Inter Tight', 'Noto Sans JP', sans-serif; display: flex; flex-direction: column">
  <div style="display: flex; align-items: baseline; justify-content: space-between"><h1 style="margin: 0; font-size: 24px; font-weight: 700">{jp}</h1><span style="font-size: 13px; color: #6B5A5E">{en}</span></div>
  <p style="margin: 2px 0 14px; font-size: 13px; line-height: 18px; color: #6B5A5E">{desc}</p>
  <div style="display: flex; align-items: center; gap: 10px"><span style="width: 44px; height: 44px; border-radius: 12px; background: #F2DDE0"></span><div><div style="font-size: 26px; line-height: 28px; font-weight: 700">Tango</div><div style="display: flex; align-items: center; gap: 4px; font-size: 12px; font-weight: 700; color: #A84D5B">{FL}12日連続</div></div></div>
  <div style="margin-top: 16px; display: flex; flex-direction: column">{stack}</div>
  <div style="margin-top: 16px; padding: 14px; border-radius: 20px; background: #FFFFFF; border: 1px solid #EBD5D9; display: flex; flex-direction: column; gap: 10px">
    <span style="font-size: 12px; font-weight: 600; color: #6B5A5E">学習画面のアクセント</span>
    <div style="display: flex; gap: 6px; justify-content: center">{tiles}</div>
    <div style="display: flex; gap: 8px"><span style="flex: 1; height: 44px; border-radius: 999px; border: 1px solid #EBD5D9; display: flex; align-items: center; justify-content: center; font-size: 14px; font-weight: 600">もう一回</span><span style="flex: 1; height: 44px; border-radius: 999px; background: {ok}; color: {okfg}; display: flex; align-items: center; justify-content: center; font-size: 14px; font-weight: 600">覚えた</span></div>
  </div>
  <div style="margin-top: auto; display: grid; grid-template-columns: repeat(6, minmax(0, 1fr)); gap: 6px">{sw}</div>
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
if sys.argv[1]=="check":
    for k,(jp,en,decks,ok,bad,d) in P.items():
        cols=[c for _,c in decks]+[ok,bad]
        print(en, [(c, on(c), round(cr(c,on(c)),1), round(lum(c),2)) for c in cols], "bad vs white", round(cr(bad,"#FFFFFF"),1))
elif sys.argv[1]=="canvas":
    p='/home/claude/tsc/project/canvas.json'; cj=json.load(open(p))
    if not any(pg["id"]=="palette" for pg in cj["pages"]): cj["pages"].append({"id":"palette","name":"Colour options"})
    cj["notes"]["palette"]={"x":0,"y":-300,"text":"Warm earth palettes (sakura stays)","kind":"title1","maxW":2270,"page":"palette"}
    for i,k in enumerate(P):
        cj["boards"][k+".dc.html"]={"x":470*i,"y":0,"w":390,"h":844,"title":f"{P[k][0]} · {P[k][1]}","radius":44,"page":"palette"}
        if k+".dc.html" not in cj["order"]: cj["order"].append(k+".dc.html")
    json.dump(cj,open(p,'w'),ensure_ascii=False,indent=1); print("canvas")
else:
    for k in sys.argv[1:]:
        open(f'/home/claude/tsc/project/{k}.dc.html','w').write(board(k)); print(k)
