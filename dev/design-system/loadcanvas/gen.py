import json, os
TOK = ('.tg-root{--bg:#FFF5F5;--surface:#FFFFFF;--surface-sunken:#FBECEF;--line:#EBD5D9;--ink:#1F1A1C;--ink-muted:#6B5A5E;--inverse:#1F1A1C;--on-inverse:#FFFFFF;--sakura:#C87985;--sakura-soft:#F2DDE0;--sakura-ink:#A84D5B;--deck-lilac:#D9B8F5;--deck-lime:#DDF26B;--deck-cobalt:#3D4FD1;--deck-tangerine:#F0603A;--on-deck:#1F1A1C;--on-deck-cobalt:#FFFFFF;--font-sans:"Inter Tight","Noto Sans JP",system-ui,sans-serif;--font-jp:"Noto Sans JP",system-ui,sans-serif;--space-1:4px;--space-2:8px;--space-3:12px;--space-4:16px;--space-5:20px;--space-6:24px;--radius-sm:12px;--radius-md:16px;--radius-lg:28px;--radius-pill:999px}\n'
       '.tg-root.is-dark{--bg:#161214;--surface:#221C1F;--surface-sunken:#2B2326;--line:#3A3034;--ink:#F6EEF0;--ink-muted:#B8A8AC;--inverse:#F6EEF0;--on-inverse:#161214;--sakura-soft:#3E2A30;--sakura-ink:#E8A3AF}\n'
       '.stage{position:relative;height:128px;display:flex;align-items:center;justify-content:center;overflow:hidden}\n'
       '.cd{position:absolute;width:44px;height:60px;border-radius:8px;box-shadow:0 1px 0 rgba(0,0,0,.08),0 0 0 1px rgba(31,26,28,.08)}\n'
       '.k1{background:var(--sakura)}.k2{background:var(--deck-lilac)}.k3{background:var(--deck-lime)}.k4{background:var(--deck-cobalt)}.k5{background:var(--deck-tangerine)}\n'
       '@media (prefers-reduced-motion: reduce){.stage *{animation:none!important}}\n')

def board(fname, title, heading, status, stage, css, dark_default=False):
    html = f'''<!doctype html>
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
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Inter+Tight:wght@400;500;600;700&amp;family=Noto+Sans+JP:wght@400;500;600;700&amp;display=swap">
<style>
body{{margin:0}}
{TOK}{css}
</style>
</helmet>
<div class="{{{{rootClass}}}}" style="width: 420px; height: 320px; box-sizing: border-box; padding: 24px; background: var(--bg); color: var(--ink); font-family: var(--font-sans)">
  <x-import component-from-global-scope="Tango.HintPanel" title="{heading}" hint-size="372px,240px">
    <div class="stage" aria-hidden="true">
{stage}
    </div>
    <p role="status" style="margin: 8px 0 0; text-align: center; font-size: 14px; line-height: 20px; color: var(--ink-muted)">{status}</p>
  </x-import>
</div>
</x-dc>
<script type="text/x-dc" data-dc-script data-props='{{"dark":{{"editor":"boolean","default":{str(dark_default).lower()}}},"$preview":{{"width":420,"height":320}}}}'>
class Component extends DCLogic {{
  renderVals() {{
    return {{ rootClass: this.props.dark ? 'tg-root is-dark' : 'tg-root' }};
  }}
}}
</script>
</body>
</html>
'''
    open(f'project/{fname}', 'w').write(html)

B = []
# ---------- Shuffle concepts ----------
B.append(("Main.dc.html", "A · Riffle", "例文ヒント", "例文を生成しています…",
'''      <div class="cd k1 rl" style="--d:0s;--y:0px"></div>
      <div class="cd k2 rr" style="--d:.15s;--y:-4px"></div>
      <div class="cd k3 rl" style="--d:.3s;--y:-8px"></div>
      <div class="cd k4 rr" style="--d:.45s;--y:-12px"></div>
      <div class="cd k5 rl" style="--d:.6s;--y:-16px"></div>''',
'''.rl{animation:rl 2.4s cubic-bezier(.5,0,.3,1) var(--d) infinite}.rr{animation:rr 2.4s cubic-bezier(.5,0,.3,1) var(--d) infinite}
@keyframes rl{0%,15%{transform:translate(-46px,8px) rotate(-14deg)}40%,70%{transform:translate(0,var(--y)) rotate(0)}95%,100%{transform:translate(-46px,8px) rotate(-14deg)}}
@keyframes rr{0%,15%{transform:translate(46px,8px) rotate(14deg)}40%,70%{transform:translate(0,var(--y)) rotate(0)}95%,100%{transform:translate(46px,8px) rotate(14deg)}}'''))

B.append(("Cycle.dc.html", "B · Top card to the back", "例文ヒント", "例文を生成しています…",
'''      <div class="cd k1 cy" style="--d:0s"></div>
      <div class="cd k2 cy" style="--d:-.8s"></div>
      <div class="cd k4 cy" style="--d:-1.6s"></div>
      <div class="cd k3 cy" style="--d:-2.4s"></div>''',
'''.cy{width:56px;height:76px;animation:cy 3.2s ease-in-out var(--d) infinite}
@keyframes cy{0%{transform:translate(0,12px);z-index:4}12%{transform:translate(62px,-6px) rotate(10deg);z-index:4}22%{transform:translate(0,-12px) scale(.9);z-index:1}25%{transform:translate(0,-12px) scale(.9);z-index:1}50%{transform:translate(0,-4px) scale(.94);z-index:2}75%{transform:translate(0,4px) scale(.97);z-index:3}100%{transform:translate(0,12px);z-index:4}}'''))

B.append(("Fan.dc.html", "C · Fan and gather", "例文ヒント", "例文を生成しています…",
'''      <div class="cd k1 fan" style="--r:-32deg"></div>
      <div class="cd k2 fan" style="--r:-16deg"></div>
      <div class="cd k3 fan" style="--r:0deg"></div>
      <div class="cd k4 fan" style="--r:16deg"></div>
      <div class="cd k5 fan" style="--r:32deg"></div>''',
'''.fan{transform-origin:50% 120%;top:30px;animation:fan 1.8s ease-in-out infinite alternate}
@keyframes fan{0%,15%{transform:rotate(0)}85%,100%{transform:rotate(var(--r))}}'''))

B.append(("Hop.dc.html", "D · Deal from pile to pile", "例文ヒント", "例文を生成しています…",
'''      <div class="cd k3" style="transform: translate(-70px, 4px)"></div>
      <div class="cd k3" style="transform: translate(70px, 4px)"></div>
      <div class="cd k1 hop" style="--d:0s"></div>
      <div class="cd k2 hop" style="--d:.5s"></div>
      <div class="cd k4 hop" style="--d:1s"></div>
      <div class="cd k5 hop" style="--d:1.5s"></div>''',
'''.hop{animation:hop 2s cubic-bezier(.45,0,.35,1) var(--d) infinite;opacity:0}
@keyframes hop{0%{transform:translate(-70px,0);opacity:1}30%{transform:translate(0,-40px) rotate(180deg);opacity:1}55%{transform:translate(70px,0) rotate(360deg);opacity:1}60%,100%{transform:translate(70px,0) rotate(360deg);opacity:0}}'''))

B.append(("Swap.dc.html", "E · Shell-game swap", "例文ヒント", "例文を生成しています…",
'''      <div class="cd k1 sw" style="--d:0s"></div>
      <div class="cd k2 sw" style="--d:-1s"></div>
      <div class="cd k4 sw" style="--d:-2s"></div>''',
'''.sw{animation:sw 3s ease-in-out var(--d) infinite}
@keyframes sw{0%,12%{transform:translate(-64px,0)}33%,45%{transform:translate(0,14px)}66%,78%{transform:translate(64px,0)}88%{transform:translate(0,-18px) scale(.9)}100%{transform:translate(-64px,0)}}'''))

# ---------- Other loading ideas ----------
B.append(("Flip.dc.html", "F · Flipping card", "単語の解説", "単語の解説を作成しています…",
'''      <div class="flip"><div class="face front" lang="ja">単</div><div class="face back" lang="ja">たん</div></div>''',
'''.stage{perspective:600px}.flip{position:relative;width:64px;height:88px;transform-style:preserve-3d;animation:flip 2.4s ease-in-out infinite}
.face{position:absolute;inset:0;border-radius:10px;display:flex;align-items:center;justify-content:center;backface-visibility:hidden;font-family:var(--font-jp);font-weight:500}
.front{background:var(--surface);border:1px solid var(--line);font-size:34px;color:var(--ink)}.back{background:var(--sakura);color:var(--on-deck);font-size:18px;transform:rotateY(180deg)}
@keyframes flip{0%,30%{transform:rotateY(0)}50%,80%{transform:rotateY(180deg)}100%{transform:rotateY(360deg)}}'''))

B.append(("Typing.dc.html", "G · Writing the word", "例文ヒント", "AIが例文を書いています…",
'''      <div class="type" lang="ja"><span class="txt">たんごを</span><span class="caret"></span></div>''',
'''.type{display:flex;align-items:center;font-family:var(--font-jp);font-size:28px;color:var(--ink)}
.txt{display:inline-block;width:4em;overflow:hidden;white-space:nowrap;animation:type 3s steps(4) infinite}.caret{width:2px;height:30px;margin-left:2px;background:var(--sakura-ink);animation:blink .8s steps(1) infinite}
@keyframes type{0%{width:0}60%,85%{width:4em}100%{width:0}}@keyframes blink{50%{opacity:0}}'''))

B.append(("Petals.dc.html", "H · Falling sakura petals", "読解練習", "文章を生成しています…",
'''      <div class="pt" style="left:18%;--d:0s;--x:30px"></div>
      <div class="pt" style="left:34%;--d:.9s;--x:-24px"></div>
      <div class="pt" style="left:50%;--d:1.8s;--x:28px"></div>
      <div class="pt" style="left:66%;--d:.4s;--x:-30px"></div>
      <div class="pt" style="left:82%;--d:1.3s;--x:22px"></div>''',
'''.pt{position:absolute;top:-16px;width:14px;height:10px;background:var(--sakura);border-radius:100% 0 100% 0;opacity:0;animation:fall 3.6s linear var(--d) infinite}
@keyframes fall{0%{transform:translate(0,0) rotate(0);opacity:0}10%{opacity:1}50%{transform:translate(var(--x),70px) rotate(180deg)}90%{opacity:1}100%{transform:translate(0,150px) rotate(360deg);opacity:0}}'''))

B.append(("Line.dc.html", "I · Subway line progress", "単語を追加", "AIが単語の情報を確認しています…",
'''      <div class="ln">
        <div class="rail"></div><div class="fill"></div><div class="train"></div>
        <div class="st" style="left:0%"><i></i><span>準備</span></div>
        <div class="st" style="left:33.3%"><i style="--t:33%"></i><span>生成</span></div>
        <div class="st" style="left:66.6%"><i style="--t:66%"></i><span>確認</span></div>
        <div class="st" style="left:100%"><i style="--t:99%"></i><span>完了</span></div>
      </div>''',
'''.ln{position:relative;width:260px;height:56px}.rail,.fill{position:absolute;left:0;top:14px;height:6px;border-radius:999px}.rail{right:0;background:var(--line)}.fill{width:0;background:var(--deck-cobalt);animation:go 6s ease-in-out infinite}
.train{position:absolute;top:9px;left:0;width:26px;height:16px;margin-left:-13px;border-radius:999px;background:var(--deck-cobalt);box-shadow:0 0 0 3px var(--surface);animation:gol 6s ease-in-out infinite}
.st{position:absolute;top:0;transform:translateX(-50%);display:flex;flex-direction:column;align-items:center;gap:8px}.st i{display:block;width:14px;height:14px;margin-top:10px;border-radius:50%;background:var(--surface);border:3px solid var(--line);box-sizing:border-box}.st span{font-size:12px;font-weight:600;color:var(--ink-muted);font-family:var(--font-jp)}
@keyframes go{0%{width:0}85%,100%{width:100%}}@keyframes gol{0%{left:0}85%,100%{left:100%}}'''))

B.append(("Skeleton.dc.html", "J · Card skeleton shimmer", "単語の解説", "単語の解説を作成しています…",
'''      <div class="sk">
        <div class="b" style="width:72px;height:28px"></div>
        <div class="b" style="width:48px;height:10px"></div>
        <div class="b" style="width:220px;height:10px;margin-top:8px"></div>
        <div class="b" style="width:180px;height:10px"></div>
      </div>''',
'''.sk{display:flex;flex-direction:column;align-items:center;gap:8px}.b{border-radius:6px;background:linear-gradient(90deg,var(--line) 0%,var(--surface) 50%,var(--line) 100%);background-size:200% 100%;animation:sh 1.4s linear infinite}
@keyframes sh{0%{background-position:150% 0}100%{background-position:-50% 0}}'''))

B.append(("Dots.dc.html", "K · Deck-color dots", "例文ヒント", "例文を生成しています…",
'''      <div style="display:flex;gap:10px">
        <div class="dt k1" style="--d:0s"></div><div class="dt k2" style="--d:.15s"></div><div class="dt k3" style="--d:.3s"></div><div class="dt k4" style="--d:.45s"></div>
      </div>''',
'''.dt{width:14px;height:14px;border-radius:50%;animation:bob 1.2s ease-in-out var(--d) infinite}
@keyframes bob{0%,60%,100%{transform:translateY(0)}30%{transform:translateY(-14px)}}'''))

for f,t,h,s,st,css in B: board(f,t,h,s,st,css)

boards, order = {}, []
for i,(f,t,*_) in enumerate(B):
    if i < 5: x, y = i*500, 0
    else: x, y = (i-5)*500, 760
    boards[f] = {"x":x,"y":y,"w":420,"h":320,"title":t}
    order.append(f)
idx = {"v":3,"createdOnFiles":{"v":1,"at":"2026-11-30T10:20:00Z"},"title":"Tango loading animations","launch":{"view":"canvas"},"pages":[],
 "boards":boards,"order":order,
 "notes":{"shuffle":{"x":0,"y":-300,"text":"Shuffling cards","kind":"title1","maxW":2420},
          "other":{"x":0,"y":460,"text":"Other ways to show waiting","kind":"title1","maxW":2920}},
 "designSystems":[{"title":"Tango","namespace":"tango","artifact":"https://claude.ai/artifact/5CzGY58kAeofLmN1fQSPQS","version":"1795680832-f164","copiedAt":"2026-11-30T10:20:00Z"}]}
json.dump(idx, open('project/canvas.json','w'), ensure_ascii=False, indent=1)
print(len(B), 'boards')
