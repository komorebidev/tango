import sys, json
exec(open('/home/claude/tsc/gen/home.py').read().split('H = {')[0])
CSS_EXTRA = '''<style>
.shim{background:linear-gradient(90deg,#F7E6E9 0%,#FFF5F5 50%,#F7E6E9 100%);background-size:200% 100%;animation:shim 1.4s linear infinite;border-radius:8px}
@keyframes shim{from{background-position:200% 0}to{background-position:-200% 0}}
.dot{width:9px;height:9px;border-radius:50%;animation:dot 1.2s ease-in-out infinite}
@keyframes dot{0%,60%,100%{transform:translateY(0)}30%{transform:translateY(-7px)}}
.rise{animation:rise .5s cubic-bezier(.2,.8,.2,1) both}
@keyframes rise{from{opacity:0;transform:translateY(14px)}to{opacity:1;transform:none}}
@media (prefers-reduced-motion: reduce){.shim,.dot,.rise{animation:none}}
</style>'''
def bubble_frame(inner, expr="happy"):
    return f'''  <div style="margin-top: 18px; display: flex; align-items: flex-end; gap: 4px">
    <div class="bob" style="flex: none">{svg(M["MascotTanuki"][2], expr, 108, "たぬき")}</div>
    <div style="flex: 1; position: relative; margin-bottom: 18px; min-height: 104px; box-sizing: border-box; padding: 12px 14px; border-radius: 20px; background: #FFFFFF; border: 1px solid #EBD5D9; box-shadow: 0 8px 20px rgba(61,52,39,.06)">
      <span aria-hidden="true" style="position: absolute; left: -7px; bottom: 22px; width: 12px; height: 12px; background: #FFFFFF; border-left: 1px solid #EBD5D9; border-bottom: 1px solid #EBD5D9; transform: rotate(45deg)"></span>
      <div style="font-size: 11px; font-weight: 700; color: #A84D5B">この単語、覚えてる？</div>
{inner}
    </div>
  </div>'''
def page(bub, decks_html, extra=''):
    return f'''  <div style="padding: 52px 20px 0">
{header()}
{bub}
{decks_html}
  </div>
{extra}{TABS}'''
SKEL = '''      <div class="shim" style="margin-top: 10px; width: 120px; height: 30px"></div>
      <div class="shim" style="margin-top: 8px; width: 160px; height: 14px"></div>'''
DOTS = '''      <div role="status" aria-label="単語をえらんでいます" style="height: 62px; display: flex; align-items: center; gap: 7px">
        <span class="dot" style="background: #C87985"></span><span class="dot" style="background: #EDB298; animation-delay: .15s"></span><span class="dot" style="background: #E6D5BC; animation-delay: .3s"></span><span class="dot" style="background: #6E4B3E; animation-delay: .45s"></span>
      </div>'''
WORD = '''      <div style="display: flex; align-items: baseline; gap: 10px; margin-top: 2px"><span style="font-family: 'Noto Sans JP', sans-serif; font-size: 30px; font-weight: 700">整理券</span><span style="font-family: 'Noto Sans JP', sans-serif; font-size: 14px; font-weight: 300; letter-spacing: .15em; color: #6B5A5E">せいりけん</span></div>
      <div style="font-size: 13px; font-weight: 600">numbered ticket</div>'''
def decks_rise():
    d=decks()
    return d.replace('<div style="margin-top: -22px;','<div class="rise" style="animation-delay: .5s; margin-top: -22px;').replace('<div style="height: 92px','<div class="rise" style="animation-delay: .35s; height: 92px',1)
SPL = f'''  <div style="position: absolute; inset: 0; background: #A84D5B; color: #FFFFFF; display: flex; flex-direction: column; align-items: center; justify-content: center">
    <div style="font-family: 'Noto Sans JP', sans-serif; font-size: 120px; line-height: 128px; font-weight: 900; text-align: center">単<br>語</div>
    <div style="margin-top: 14px; font-family: 'Noto Sans JP', sans-serif; font-size: 20px; font-weight: 300; letter-spacing: .4em">たんご</div>
    <div role="status" aria-label="読み込み中" style="position: absolute; bottom: 112px; display: flex; gap: 8px">
      <span class="dot" style="background: #FFFFFF"></span><span class="dot" style="background: #FFFFFF; opacity: .8; animation-delay: .15s"></span><span class="dot" style="background: #FFFFFF; opacity: .6; animation-delay: .3s"></span>
    </div>
    <div style="position: absolute; bottom: 72px; font-size: 20px; font-weight: 600; letter-spacing: .08em">Tango</div>
  </div>
'''
L = {
 "LoadSkeleton": ("Load A · Reserved spot with a shimmer", page(bubble_frame(SKEL), decks())),
 "LoadThinking": ("Load B · Mascot thinks, then the word pops in", page(bubble_frame(DOTS, "encourage"), decks())),
 "LoadStagger": ("Load C · Everything rises in together", page(bubble_frame(WORD).replace('<div style="margin-top: 18px;','<div class="rise" style="animation-delay: .1s; margin-top: 18px;'), decks_rise())),
 "LoadSplash": ("Load D · Splash waits for the word (first open only)", page(bubble_frame(WORD), decks(), SPL)),
}
if sys.argv[1]=="canvas":
    p='/home/claude/tsc/project/canvas.json'; cj=json.load(open(p))
    if not any(pg["id"]=="loading" for pg in cj["pages"]): cj["pages"].append({"id":"loading","name":"Home loading"})
    cj["notes"]["loading"]={"x":0,"y":-300,"text":"Home: hiding the late word","kind":"title1","maxW":1800,"page":"loading"}
    for i,k in enumerate(L):
        cj["boards"][k+".dc.html"]={"x":470*i,"y":0,"w":390,"h":844,"title":L[k][0],"radius":44,"page":"loading"}
        if k+".dc.html" not in cj["order"]: cj["order"].append(k+".dc.html")
    json.dump(cj,open(p,'w'),ensure_ascii=False,indent=1); print("canvas")
else:
    for k in sys.argv[1:]:
        html=HEAD.format(title=L[k][0], body=L[k][1]).replace('</helmet>', CSS_EXTRA+'\n</helmet>')
        open(f'/home/claude/tsc/project/{k}.dc.html','w').write(html); print(k)
