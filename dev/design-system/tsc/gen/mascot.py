import sys, json
INK = "#3A2E31"
BLUSH = "#F2A7B4"
def face(cx, cy, expr, spread=20, eye_r=4.5, owl=False, mouth_dy=14, ink=INK):
    lx, rx = cx - spread, cx + spread
    out = []
    if owl:
        for x in (lx, rx):
            out.append(f'<circle cx="{x}" cy="{cy}" r="{eye_r*3.2}" fill="#FFFFFF" stroke="{ink}" stroke-width="3"/>')
    out.append('<g class="eyes" style="transform-box: fill-box; transform-origin: center">')
    if expr in ("happy", "cheer"):
        for x in (lx, rx):
            out.append(f'<path d="M{x-6} {cy+2} Q{x} {cy-6} {x+6} {cy+2}" fill="none" stroke="{ink}" stroke-width="3.2" stroke-linecap="round"/>')
    elif expr == "sleepy":
        for x in (lx, rx):
            out.append(f'<path d="M{x-6} {cy+1} Q{x} {cy+5} {x+6} {cy+1}" fill="none" stroke="{ink}" stroke-width="3" stroke-linecap="round"/>')
    else:  # encourage: open eyes with a highlight
        for x in (lx, rx):
            out.append(f'<circle cx="{x}" cy="{cy}" r="{eye_r}" fill="{ink}"/><circle cx="{x+1.6}" cy="{cy-1.8}" r="1.5" fill="#FFFFFF"/>')
    out.append("</g>")
    # cheeks
    for x in (lx - 9, rx + 9):
        out.append(f'<ellipse cx="{x}" cy="{cy+9}" rx="7" ry="4.5" fill="{BLUSH}" opacity=".8"/>')
    my = cy + mouth_dy
    if expr == "cheer":
        out.append(f'<path d="M{cx-7} {my-2} Q{cx} {my+10} {cx+7} {my-2} Z" fill="#E0707F" stroke="{ink}" stroke-width="2.6" stroke-linejoin="round"/>')
    elif expr == "happy":
        out.append(f'<path d="M{cx-6} {my-1} Q{cx-3} {my+4} {cx} {my} Q{cx+3} {my+4} {cx+6} {my-1}" fill="none" stroke="{ink}" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"/>')
    elif expr == "sleepy":
        out.append(f'<ellipse cx="{cx}" cy="{my+1}" rx="3" ry="2.4" fill="none" stroke="{ink}" stroke-width="2.4"/>')
    else:
        out.append(f'<path d="M{cx-5} {my} Q{cx} {my+5} {cx+5} {my}" fill="none" stroke="{ink}" stroke-width="2.6" stroke-linecap="round"/>')
    return "".join(out)

def extras(expr, x=168, y=40):
    if expr == "cheer":
        return (f'<path d="M{x} {y-10} l3 7 7 3 -7 3 -3 7 -3 -7 -7 -3 7 -3z" fill="#F5C542"/>'
                f'<path d="M{200-x} {y+6} l2 5 5 2 -5 2 -2 5 -2 -5 -5 -2 5 -2z" fill="#F2A7B4"/>')
    if expr == "sleepy":
        return f'<text x="{x-6}" y="{y+8}" font-family="Inter Tight, sans-serif" font-size="20" font-weight="700" fill="#8D7A7F">z</text><text x="{x+8}" y="{y-6}" font-family="Inter Tight, sans-serif" font-size="14" font-weight="700" fill="#8D7A7F">z</text>'
    return ""

S = f'stroke="{INK}" stroke-width="3.2" stroke-linejoin="round"'

def bunny(e):
    return (f'<ellipse cx="78" cy="68" rx="13" ry="34" transform="rotate(-12 78 68)" fill="#FFFAFA" {S}/>'
            f'<ellipse cx="78" cy="70" rx="6" ry="22" transform="rotate(-12 78 70)" fill="#F7C9D1"/>'
            f'<ellipse cx="122" cy="64" rx="13" ry="34" transform="rotate(14 122 64)" fill="#FFFAFA" {S}/>'
            f'<ellipse cx="122" cy="68" rx="6" ry="22" transform="rotate(14 122 68)" fill="#F7C9D1"/>'
            f'<path d="M130 36 q8 -8 14 -1 q-2 10 -12 9 q-6 -3 -2 -8z" fill="#E7A0AE" stroke="{INK}" stroke-width="2.2"/>'
            f'<path d="M28 136 C28 84 172 84 172 136 C172 178 28 178 28 136Z" fill="#FFFAFA" {S}/>'
            + face(100, 132, e) + extras(e))
def tanuki(e):
    return (f'<circle cx="62" cy="72" r="14" fill="#8A6A55" {S}/><circle cx="138" cy="72" r="14" fill="#8A6A55" {S}/>'
            f'<ellipse cx="100" cy="122" rx="66" ry="56" fill="#C29A7C" {S}/>'
            f'<ellipse cx="100" cy="146" rx="34" ry="24" fill="#F3E3D3"/>'
            f'<ellipse cx="78" cy="116" rx="17" ry="13" fill="#6E5242"/><ellipse cx="122" cy="116" rx="17" ry="13" fill="#6E5242"/>'
            f'<path d="M98 56 q-22 -20 -6 -40 q20 12 6 40z" fill="#9CCB6B" stroke="{INK}" stroke-width="2.6"/><path d="M98 56 q-6 -18 -6 -40" stroke="{INK}" stroke-width="1.8" fill="none"/>'
            + face(100, 116, e, spread=22, ink="#FFFFFF" if e == "encourage" else INK).replace(f'fill="{INK}"/><circle', 'fill="#2A2124"/><circle') + extras(e))
def shiba(e):
    return (f'<path d="M50 78 L58 36 L86 62Z" fill="#E7A66B" {S}/><path d="M150 78 L142 36 L114 62Z" fill="#E7A66B" {S}/>'
            f'<path d="M58 70 L62 48 L76 62Z" fill="#F7C9D1"/><path d="M142 70 L138 48 L124 62Z" fill="#F7C9D1"/>'
            f'<rect x="38" y="58" width="124" height="112" rx="56" fill="#E7A66B" {S}/>'
            f'<path d="M58 132 C58 112 142 112 142 132 C142 162 58 162 58 132Z" fill="#FFF6EC"/>'
            f'<ellipse cx="100" cy="128" rx="6" ry="4.5" fill="{INK}"/>'
            f'<ellipse cx="78" cy="96" rx="5" ry="3" fill="#FFF6EC"/><ellipse cx="122" cy="96" rx="5" ry="3" fill="#FFF6EC"/>'
            + face(100, 108, e, spread=24, mouth_dy=30) + extras(e))
def owl(e):
    return (f'<path d="M52 62 L62 36 L80 56Z" fill="#B8916E" {S}/><path d="M148 62 L138 36 L120 56Z" fill="#B8916E" {S}/>'
            f'<ellipse cx="100" cy="114" rx="62" ry="66" fill="#D9B999" {S}/>'
            f'<ellipse cx="100" cy="138" rx="36" ry="30" fill="#F8EDE1"/>'
            f'<path d="M44 150 Q100 170 156 150 L156 162 Q100 182 44 162Z" fill="#C87985" {S}/>'
            + face(100, 100, e, spread=24, owl=True, mouth_dy=40).replace('Q', 'Q', 1)
            + f'<path d="M94 112 L106 112 L100 122Z" fill="#F0A23A" stroke="{INK}" stroke-width="2.2" stroke-linejoin="round"/>' + extras(e))
def hamster(e):
    return (f'<circle cx="64" cy="66" r="14" fill="#F1CFA6" {S}/><circle cx="136" cy="66" r="14" fill="#F1CFA6" {S}/>'
            f'<circle cx="64" cy="66" r="7" fill="#F7C9D1"/><circle cx="136" cy="66" r="7" fill="#F7C9D1"/>'
            f'<ellipse cx="100" cy="120" rx="72" ry="58" fill="#F1CFA6" {S}/>'
            f'<ellipse cx="100" cy="140" rx="48" ry="34" fill="#FFF8EE"/>'
            f'<circle cx="52" cy="126" r="20" fill="#F6DCBB"/><circle cx="148" cy="126" r="20" fill="#F6DCBB"/>'
            f'<g transform="rotate(-8 100 156)"><rect x="80" y="146" width="40" height="26" rx="5" fill="#FFFFFF" {S}/><text x="100" y="165" text-anchor="middle" font-family="Noto Sans JP, sans-serif" font-size="14" font-weight="700" fill="{INK}">単</text></g>'
            f'<ellipse cx="80" cy="158" rx="7" ry="5" fill="#F1CFA6" {S}/><ellipse cx="120" cy="158" rx="7" ry="5" fill="#F1CFA6" {S}/>'
            + face(100, 110, e, spread=20, mouth_dy=13) + extras(e))
def neko(e):
    return (f'<path d="M46 84 L54 38 L88 64Z" fill="#F6F1F2" {S}/><path d="M154 84 L146 38 L112 64Z" fill="#F6F1F2" {S}/>'
            f'<path d="M56 74 L59 50 L77 64Z" fill="#F7C9D1"/><path d="M144 74 L141 50 L123 64Z" fill="#F7C9D1"/>'
            f'<ellipse cx="100" cy="118" rx="68" ry="56" fill="#F6F1F2" {S}/>'
            f'<path d="M80 76 q6 8 0 16 M100 72 v18 M120 76 q-6 8 0 16" stroke="#D9B8C0" stroke-width="3" fill="none" stroke-linecap="round"/>'
            f'<path d="M34 122 h22 M36 132 h20 M144 122 h22 M144 132 h20" stroke="{INK}" stroke-width="2" stroke-linecap="round"/>'
            + face(100, 114, e, spread=22) + extras(e))
def mochi(e):
    return (f'<path d="M32 134 C32 70 168 70 168 134 C168 170 32 170 32 134Z" fill="#F4C3CC" {S}/>'
            f'<path d="M26 128 C36 184 164 184 174 128 C150 156 50 156 26 128Z" fill="#8DB466" {S}/>'
            f'<path d="M100 150 L100 176 M100 160 L80 152 M100 166 L122 156" stroke="#5B7E3E" stroke-width="2" fill="none" stroke-linecap="round"/>'
            f'<path d="M96 74 q7 -12 14 -3 q-2 9 -14 3z" fill="#E7A0AE" stroke="{INK}" stroke-width="2"/>'
            + face(100, 114, e) + extras(e))
def petal(e):
    return (f'<path d="M100 32 C112 46 126 48 128 40 C152 72 160 120 140 150 C122 176 78 176 60 150 C40 120 48 72 72 40 C74 48 88 46 100 32Z" fill="#F7CFD6" {S}/>'
            f'<path d="M58 124 q-18 4 -22 -8" stroke="{INK}" stroke-width="3.2" fill="none" stroke-linecap="round"/><path d="M142 124 q18 4 22 -8" stroke="{INK}" stroke-width="3.2" fill="none" stroke-linecap="round"/>'
            + face(100, 112, e, spread=18) + extras(e))
def card(e):
    return (f'<rect x="46" y="44" width="108" height="132" rx="16" fill="#FFFFFF" {S}/>'
            f'<path d="M126 44 L154 44 L154 72Z" fill="#F2DDE0" {S}/>'
            f'<text x="100" y="92" text-anchor="middle" font-family="Noto Sans JP, sans-serif" font-size="30" font-weight="900" fill="#C87985">単</text>'
            f'<path d="M46 132 q-16 -2 -18 -16" stroke="{INK}" stroke-width="3.2" fill="none" stroke-linecap="round"/><path d="M154 132 q16 -2 18 -16" stroke="{INK}" stroke-width="3.2" fill="none" stroke-linecap="round"/>'
            + face(100, 126, e, spread=20, mouth_dy=13) + extras(e))

M = {
 "MascotBunny": ("もち うさぎ", "Mochi bunny", bunny, "まるくて、もちもち。耳にさくらの花びら。いちばん表情を出しやすい形。", True),
 "MascotTanuki": ("たぬき", "Study tanuki", tanuki, "頭に葉っぱ。昔話で「化ける」葉＝学んで変わる、の意味。", False),
 "MascotShiba": ("しば", "Shiba pup", shiba, "元気で人なつっこい。連続記録のお祝いに向いている。", False),
 "MascotOwl": ("ふくろう", "Owl chick", owl, "ふわふわの丸。デッキ色のマフラー。落ち着いた勉強の相棒。", False),
 "MascotHamster": ("はむすたー", "Hamster", hamster, "ほっぺに単語をためこむ。単語カードを抱えている。", False),
 "MascotNeko": ("ねこ", "Neko", neko, "まるい白ねこ。オフライン時は丸まって寝る。", False),
 "MascotMochi": ("さくらもち", "Sakura mochi", mochi, "動物ではないけれど、色がTangoにぴったり。", False),
 "MascotPetal": ("はなびら", "Petal sprite", petal, "さくらの花びらの妖精。軽くてやさしい印象。", False),
 "MascotCard": ("カードちゃん", "Card-chan", card, "単語カードそのもの。勉強アプリらしさが一番強い。", False),
}
EXPR = [("cheer", "やったね"), ("encourage", "がんばろ"), ("sleepy", "おねむ")]

def svg(fn, expr, size, label):
    return f'<svg width="{size}" height="{size}" viewBox="0 0 200 200" role="img" aria-label="{label}">{fn(expr)}</svg>'

def board(key):
    jp, en, fn, desc, rec = M[key]
    smalls = "".join(f'''      <div style="flex: 1; display: flex; flex-direction: column; align-items: center; gap: 4px; padding: 8px 0 10px; border-radius: 18px; background: #FFF5F5">
        {svg(fn, ex, 84, f"{jp}：{lab}")}
        <span style="font-size: 12px; font-weight: 600; color: #6B5A5E">{lab}</span>
      </div>''' for ex, lab in EXPR)
    badge = '<span style="padding: 3px 10px; border-radius: 999px; background: #A84D5B; color: #FFFFFF; font-size: 12px; font-weight: 700">おすすめ</span>' if rec else ''
    return f'''<!doctype html>
<html lang="ja">
<head>
<meta charset="utf-8">
<title>{en} mascot</title>
<script src="./support.js"></script>
</head>
<body>
<x-dc>
<helmet>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Inter+Tight:wght@400;600;700&amp;family=Noto+Sans+JP:wght@400;700;900&amp;display=swap">
<style>
body{{margin:0}}
.bob{{animation:bob 2.4s ease-in-out infinite;transform-origin:50% 90%}}
@keyframes bob{{0%,100%{{transform:translateY(0) scale(1,1)}}50%{{transform:translateY(-6px) scale(1.02,.98)}}}}
@media (prefers-reduced-motion: reduce){{.bob{{animation:none}}}}
</style>
</helmet>
<div style="width: 390px; height: 560px; box-sizing: border-box; padding: 24px 20px; background: #FFFFFF; color: #1F1A1C; font-family: 'Inter Tight', 'Noto Sans JP', sans-serif; display: flex; flex-direction: column; gap: 14px">
  <div style="display: flex; align-items: center; justify-content: space-between">
    <div><h1 style="margin: 0; font-size: 22px; line-height: 28px; font-weight: 700">{jp}</h1><p style="margin: 0; font-size: 13px; color: #6B5A5E">{en}</p></div>
    {badge}
  </div>
  <div style="height: 236px; border-radius: 24px; background: #FFF5F5; display: flex; align-items: center; justify-content: center">
    <div class="bob">{svg(fn, "happy", 220, f"{jp}：うれしい")}</div>
  </div>
  <div style="display: flex; gap: 8px">
{smalls}
  </div>
  <p style="margin: 0; font-size: 14px; line-height: 21px; color: #3A2E31">{desc}</p>
</div>
</x-dc>
<script type="text/x-dc" data-dc-script data-props='{{"$preview":{{"width":390,"height":560}}}}'>
class Component extends DCLogic {{
  renderVals() {{ return {{}}; }}
}}
</script>
</body>
</html>
'''
ROWS = [["MascotBunny","MascotTanuki","MascotShiba"],["MascotOwl","MascotHamster","MascotNeko"],["MascotMochi","MascotPetal","MascotCard"]]
NOTES = ["Animal mascots","Animal mascots (cont.)","Not animals (first ideas)"]
if sys.argv[1] == "canvas":
    p='/home/claude/tsc/project/canvas.json'
    c=json.load(open(p))
    if not any(pg["id"]=="mascot" for pg in c["pages"]): c["pages"].append({"id":"mascot","name":"Mascot ideas"})
    y=0
    for r,row in enumerate(ROWS):
        if r != 1:
            c["notes"][f"mascot{r}"]={"x":0,"y":y-300,"text":NOTES[r],"kind":"title1","maxW":1330,"page":"mascot"}
        for i,k in enumerate(row):
            c["boards"][k+".dc.html"]={"x":470*i,"y":y,"w":390,"h":560,"title":M[k][1],"radius":24,"page":"mascot"}
            if k+".dc.html" not in c["order"]: c["order"].append(k+".dc.html")
        y += 560 + (120 if r==0 else 420)
    json.dump(c,open(p,'w'),ensure_ascii=False,indent=1); print("canvas")
else:
    for k in sys.argv[1:]:
        open(f'/home/claude/tsc/project/{k}.dc.html','w').write(board(k)); print(k)
