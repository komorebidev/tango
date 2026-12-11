import sys, json
exec(open('/home/claude/tsc/gen/picker.py').read().split('B_ = {')[0])
SPK = '<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M11 5L6 9H3v6h3l5 4V5z"></path><path d="M15.5 8.5a5 5 0 010 7"></path></svg>'
REF = '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M20 12a8 8 0 1 1-2.3-5.7M20 4v5h-5"></path></svg>'
ICON = '/_blob/c5ed0ab5f5c160ee9902b4f8204651c2'
def header():
    return f'''  <div style="display: flex; align-items: center; gap: 12px">
    <img src="{ICON}" alt="" style="width: 56px; height: 56px; border-radius: 14px; box-shadow: 0 0 0 1px rgba(31,26,28,.08)">
    <div><div style="font-size: 34px; line-height: 36px; font-weight: 700; letter-spacing: -.02em">Tango</div><div style="font-size: 13px; color: #6B5A5E">復習アプリ</div><div style="display: flex; align-items: center; gap: 4px; font-size: 13px; font-weight: 700; color: #A84D5B">{FLAME}12日連続</div></div>
  </div>'''
def decks():
    d = [("My vocabulary","#C87985","412語","51%","#1F1A1C"),("Common","#D9B8F5","150語","43%","#1F1A1C"),("School","#DDF26B","88語","20%","#1F1A1C"),("駅名","#3D4FD1","216語","34%","#FFFFFF")]
    out = '  <p style="margin: 18px 0 8px; font-size: 13px; font-weight: 600; color: #6B5A5E">デッキ</p>\n  <div style="display: flex; flex-direction: column">'
    for i,(n,c,cnt,pct,fg) in enumerate(d):
        out += f'<div style="{"margin-top: -22px; " if i else ""}height: 92px; box-sizing: border-box; padding: 16px 18px; border-radius: 28px; background: {c}; color: {fg}; display: flex; justify-content: space-between"><span style="font-size: 24px; font-weight: 500">{n}</span><span style="font-size: 13px">{pct}</span></div>'
    return out + '</div>'
TABS = '''  <nav aria-label="メイン" style="position: absolute; left: 16px; right: 16px; bottom: 20px; padding: 8px; border-radius: 999px; border: 1px solid #EBD5D9; background: #FFFFFF; box-shadow: 0 10px 30px rgba(31,26,28,.12); display: grid; grid-template-columns: repeat(5, minmax(0, 1fr)); text-align: center; font-size: 11px; font-weight: 600; color: #6B5A5E">
    <a href="#" style="padding: 10px 0; border-radius: 999px; background: #F2DDE0; color: #1F1A1C; text-decoration: none">ホーム</a><a href="#" style="padding: 10px 0; color: inherit; text-decoration: none">記録</a><a href="#" style="padding: 10px 0; color: inherit; text-decoration: none">読解</a><a href="#" style="padding: 10px 0; color: inherit; text-decoration: none">検索</a><a href="#" style="padding: 10px 0; color: inherit; text-decoration: none">追加</a>
  </nav>'''
# A: mascot + speech bubble word
A = f'''  <div style="padding: 52px 20px 0">
{header()}
  <div style="margin-top: 18px; display: flex; align-items: flex-end; gap: 4px">
    <div class="bob" style="flex: none">{svg(M["MascotTanuki"][2], "happy", 108, "たぬき")}</div>
    <div style="flex: 1; position: relative; margin-bottom: 18px; padding: 12px 14px; border-radius: 20px; background: #FFFFFF; border: 1px solid #EBD5D9; box-shadow: 0 8px 20px rgba(61,52,39,.06)">
      <span aria-hidden="true" style="position: absolute; left: -7px; bottom: 22px; width: 12px; height: 12px; background: #FFFFFF; border-left: 1px solid #EBD5D9; border-bottom: 1px solid #EBD5D9; transform: rotate(45deg)"></span>
      <div style="display: flex; align-items: center; justify-content: space-between"><span style="font-size: 11px; font-weight: 700; color: #A84D5B">今日の単語</span>
        <span style="display: flex; gap: 2px; color: #6B5A5E"><button aria-label="発音を聞く" style="width: 32px; height: 32px; border: 0; background: transparent; color: inherit">{SPK}</button><button aria-label="別の単語" style="width: 32px; height: 32px; border: 0; background: transparent; color: inherit">{REF}</button></span></div>
      <div style="display: flex; align-items: baseline; gap: 10px"><span style="font-family: 'Noto Sans JP', sans-serif; font-size: 30px; font-weight: 700">躊躇</span><span style="font-family: 'Noto Sans JP', sans-serif; font-size: 14px; font-weight: 300; letter-spacing: .15em; color: #6B5A5E">ちゅうちょ</span></div>
      <div style="font-size: 13px; font-weight: 600">hesitation</div>
    </div>
  </div>
{decks()}
  </div>
{TABS}'''
# B: flashcard with mascot peeking, tap to reveal
B = f'''  <div style="padding: 52px 20px 0">
{header()}
  <div style="margin-top: 52px; position: relative">
    <div class="bob" style="position: absolute; right: 18px; top: -62px; z-index: 0">{svg(M["MascotBunny"][2], "encourage", 96, "もち うさぎ")}</div>
    <button style="position: relative; z-index: 1; width: 100%; padding: 16px 18px 18px; border-radius: 24px; border: 1px solid #EBD5D9; background: #FFFFFF; color: #1F1A1C; font-family: inherit; text-align: left; box-shadow: 0 10px 28px rgba(61,52,39,.08)">
      <span style="display: block; font-size: 11px; font-weight: 700; color: #A84D5B">今日の単語 · My vocabulary</span>
      <span style="display: block; margin-top: 4px; font-family: 'Noto Sans JP', sans-serif; font-size: 40px; line-height: 48px; font-weight: 700">躊躇</span>
      <span style="display: flex; align-items: center; justify-content: space-between; margin-top: 6px"><span style="padding: 4px 10px; border-radius: 999px; background: #FBECEF; font-size: 12px; font-weight: 600; color: #6B5A5E">タップで読みと意味</span><span style="font-size: 12px; color: #6B5A5E">更新するたびに変わる</span></span>
    </button>
  </div>
{decks()}
  </div>
{TABS}'''
H = {"HomeWordA": ("Home · Mascot says today's word", A), "HomeWordB": ("Home · Word card with mascot peeking (tap to reveal)", B)}
if sys.argv[1] == "canvas":
    p='/home/claude/tsc/project/canvas.json'; cj=json.load(open(p))
    y = 2640 + 844 + 120 + 300
    cj["notes"]["homeword"]={"x":0,"y":y-300,"text":"Home: mascot + today's word","kind":"title1","maxW":860,"page":"mascot"}
    for i,k in enumerate(H):
        cj["boards"][k+".dc.html"]={"x":470*i,"y":y,"w":390,"h":844,"title":H[k][0],"radius":44,"page":"mascot"}
        if k+".dc.html" not in cj["order"]: cj["order"].append(k+".dc.html")
    json.dump(cj,open(p,'w'),ensure_ascii=False,indent=1); print("canvas")
else:
    for k in sys.argv[1:]:
        open(f'/home/claude/tsc/project/{k}.dc.html','w').write(HEAD.format(title=H[k][0], body=H[k][1])); print(k)
