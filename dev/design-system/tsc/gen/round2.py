import sys, json, math
exec(open('/home/claude/tsc/gen/home.py').read().split('H = {')[0])
LINES = {"G":("銀座線","#FF9500"),"M":("丸ノ内線","#F62E36"),"H":("日比谷線","#B5B5AC"),"T":("東西線","#009BBF"),"C":("千代田線","#00BB85"),"Y":("有楽町線","#C1A470"),"Z":("半蔵門線","#8F76D6"),"N":("南北線","#00AC9B"),"F":("副都心線","#9C5E31"),"A":("浅草線","#E85298"),"I":("三田線","#0079C2"),"S":("新宿線","#6CBB5A"),"E":("大江戸線","#B6007A")}
def ring_badge(code, size=40):
    l,n = code.split("-"); c = LINES[l][1]
    return f'<span role="img" aria-label="{LINES[l][0]} {code}" style="width: {size}px; height: {size}px; box-sizing: border-box; border-radius: 50%; border: {max(4,size//9)}px solid {c}; background: #FFFFFF; color: #1F1A1C; display: inline-flex; flex-direction: column; align-items: center; justify-content: center; line-height: 1; font-family: \'Inter Tight\', sans-serif"><span style="font-size: {size*0.3:.0f}px; font-weight: 700">{l}</span><span style="font-size: {size*0.3:.0f}px; font-weight: 700">{n}</span></span>'
def pill_badge(code):
    l,n = code.split("-"); c = LINES[l][1]
    return f'<span role="img" aria-label="{LINES[l][0]} {code}" style="height: 26px; display: inline-flex; align-items: stretch; border-radius: 8px; overflow: hidden; border: 2px solid {c}; font-family: \'Inter Tight\', sans-serif; font-size: 13px; font-weight: 700"><span style="padding: 0 6px; background: {c}; color: #FFFFFF; display: flex; align-items: center; text-shadow: 0 0 2px rgba(0,0,0,.35)">{l}</span><span style="padding: 0 6px; background: #FFFFFF; color: #1F1A1C; display: flex; align-items: center">{n}</span></span>'
TOP = lambda n="5 / 20": f'''  <div style="display: flex; align-items: center; gap: 12px; padding: 56px 20px 0">
    <span aria-hidden="true" style="width: 44px; height: 44px; display: flex; align-items: center; justify-content: center; color: #6B5A5E"><svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><path d="M6 6l12 12M18 6L6 18"></path></svg></span>
    <div aria-hidden="true" style="flex: 1; height: 4px; border-radius: 999px; background: #EBD5D9; overflow: hidden"><div style="width: 25%; height: 100%; background: #C87985"></div></div>
    <span style="font-size: 13px; font-weight: 600; color: #6B5A5E">{n}</span>
  </div>'''
CHIP = '<span style="position: absolute; top: 18px; left: 20px; display: flex; align-items: center; gap: 6px; font-size: 12px; font-weight: 600; color: #6B5A5E"><span style="width: 8px; height: 8px; border-radius: 50%; background: #6E4B3E"></span>駅名</span>'
JP = "font-family: 'Noto Sans JP', sans-serif"
def pill(label, primary=False, ok=False):
    bg = "#A84D5B" if primary else ("#B7BD8C" if ok else "#FFFFFF"); fg = "#FFFFFF" if primary else "#1F1A1C"
    bd = "0" if (primary or ok) else "1px solid #EBD5D9"
    return f'<button style="flex: 1; height: 52px; border-radius: 999px; border: {bd}; background: {bg}; color: {fg}; font-family: inherit; font-size: 15px; font-weight: 600">{label}</button>'

# ---------- seasonal accessories (drawn on top of a mascot, same 200x200 box) ----------
def acc(season):
    if season=="spring":
        return ('<g><path d="M150 40 q6 -10 14 -4 q-1 10 -10 10z" fill="#F2A7B4" stroke="#3A2E31" stroke-width="2"/>'
                '<path d="M158 48 q10 -2 12 6 q-8 6 -14 0z" fill="#F7C9D1" stroke="#3A2E31" stroke-width="2"/>'
                '<path d="M146 52 q-4 9 4 12 q6 -6 2 -12z" fill="#F7C9D1" stroke="#3A2E31" stroke-width="2"/>'
                '<circle cx="154" cy="50" r="3" fill="#E39AA8"/>'
                '<path d="M30 30 q4 -6 8 -2 q-1 6 -6 6z" fill="#F7C9D1" opacity=".8"/><path d="M176 96 q4 -6 8 -2 q-1 6 -6 6z" fill="#F2A7B4" opacity=".8"/></g>')
    if season=="summer":
        return ('<g><ellipse cx="100" cy="62" rx="58" ry="12" fill="#E6C47A" stroke="#3A2E31" stroke-width="3"/>'
                '<path d="M70 60 Q72 30 100 30 Q128 30 130 60Z" fill="#EFD08C" stroke="#3A2E31" stroke-width="3"/>'
                '<path d="M71 52 Q100 58 129 52 L130 60 Q100 66 70 60Z" fill="#C87985"/></g>')
    if season=="autumn":
        pts=[]
        for i in range(10):
            r = 16 if i%2==0 else 7; a=-math.pi/2 + i*math.pi/5
            pts.append(f"{132+r*math.cos(a):.1f},{50+r*math.sin(a):.1f}")
        return (f'<g><polygon points="{" ".join(pts)}" fill="#D9643C" stroke="#3A2E31" stroke-width="2.4" stroke-linejoin="round"/><path d="M132 50 L136 70" stroke="#3A2E31" stroke-width="2.4" stroke-linecap="round"/>'
                '<path d="M28 150 q6 -8 12 0 q-6 6 -12 0z" fill="#E39A6A" opacity=".85"/><path d="M168 30 q5 -7 10 0 q-5 5 -10 0z" fill="#D8B65E" opacity=".85"/></g>')
    if season=="winter":
        return ('<g><path d="M48 150 Q100 172 152 150 L154 166 Q100 188 46 166Z" fill="#C87985" stroke="#3A2E31" stroke-width="3"/>'
                '<path d="M128 160 l6 26 l14 -4 l-6 -24z" fill="#C87985" stroke="#3A2E31" stroke-width="3" stroke-linejoin="round"/>'
                '<path d="M62 160 v8 M78 164 v8 M94 166 v8 M110 166 v8 M126 164 v8" stroke="#F2DDE0" stroke-width="3" stroke-linecap="round"/>'
                '<g stroke="#9FB3C8" stroke-width="2" stroke-linecap="round"><path d="M30 40 v12 M24 46 h12 M26 42 l8 8 M34 42 l-8 8"/><path d="M172 70 v10 M167 75 h10"/></g></g>')
    return ""
def seasonal(mkey, season, expr="happy", size=120):
    fn = M[mkey][2]
    return svg(lambda e, f=fn, s=season: f(e)+acc(s), expr, size, f"{M[mkey][0]}（{season}）")

B = {}
# ================= SETTINGS =================
def toggle(on=True):
    return f'<span role="switch" aria-checked="{"true" if on else "false"}" style="flex: none; width: 52px; height: 32px; border-radius: 999px; background: {"#A84D5B" if on else "#EBD5D9"}; position: relative"><span style="position: absolute; top: 3px; {"right" if on else "left"}: 3px; width: 26px; height: 26px; border-radius: 50%; background: #FFFFFF; box-shadow: 0 1px 3px rgba(0,0,0,.2)"></span></span>'
def seg(opts, sel):
    return '<div role="radiogroup" style="display: grid; grid-template-columns: repeat(%d, minmax(0, 1fr)); gap: 4px; padding: 4px; border-radius: 14px; background: #FBECEF">' % len(opts) + "".join(f'<span role="radio" aria-checked="{"true" if o==sel else "false"}" style="height: 36px; border-radius: 10px; display: flex; align-items: center; justify-content: center; font-size: 14px; font-weight: 600; {"background: #FFFFFF; box-shadow: 0 1px 3px rgba(31,26,28,.12)" if o==sel else "color: #6B5A5E"}">{o}</span>' for o in opts) + '</div>'
def slider(pct=60):
    return f'''<div style="display: flex; align-items: center; gap: 10px"><span style="font-size: 12px; color: #6B5A5E">小</span><div role="slider" aria-label="音量" aria-valuenow="{pct}" style="flex: 1; position: relative; height: 6px; border-radius: 999px; background: #EBD5D9"><div style="width: {pct}%; height: 100%; border-radius: 999px; background: #A84D5B"></div><span style="position: absolute; left: calc({pct}% - 13px); top: -10px; width: 26px; height: 26px; border-radius: 50%; background: #FFFFFF; box-shadow: 0 1px 4px rgba(31,26,28,.25)"></span></div><span style="font-size: 12px; color: #6B5A5E">大</span><button aria-label="音を試す" style="width: 40px; height: 40px; border-radius: 50%; border: 1px solid #EBD5D9; background: #FFFFFF; color: #A84D5B; font-size: 14px">▶</button></div>'''
def row(label, right, sub=""):
    return f'<div style="min-height: 56px; padding: 10px 16px; display: flex; align-items: center; gap: 12px; border-bottom: 1px solid #F2E4E7"><div style="flex: 1"><div style="font-size: 15px; font-weight: 600">{label}</div>{f"<div style=\"font-size: 12px; color: #6B5A5E\">{sub}</div>" if sub else ""}</div>{right}</div>'
def group(title, inner):
    return f'<p style="margin: 18px 4px 6px; font-size: 13px; font-weight: 600; color: #6B5A5E">{title}</p><div style="border-radius: 20px; background: #FFFFFF; border: 1px solid #EBD5D9; overflow: hidden">{inner}</div>'
B["SetList"] = ("Settings A · Grouped list", f'''  <div style="padding: 52px 20px 0">
    <a href="#" style="display: inline-flex; min-height: 36px; align-items: center; color: #6B5A5E; font-size: 14px; font-weight: 600; text-decoration: none">← 戻る</a>
    <h1 style="margin: 2px 0 0; font-size: 30px; font-weight: 700">設定</h1>
    {group("マスコット", row("マスコット", f'<span style="display: flex; align-items: center; gap: 6px; color: #6B5A5E; font-size: 14px">{svg(M["MascotShiba"][2], "happy", 40, "しば")}ランダム ›</span>', "今日は しば") + row("季節の飾り", toggle(True), "春はさくら、冬はマフラー"))}
    {group("効果音", row("効果音", toggle(True), "ころころ") + f'<div style="padding: 12px 16px 14px">{slider(60)}</div>')}
    {group("1日の目標", f'<div style="padding: 12px">{seg(["10","20","30","50"],"20")}<p style="margin: 8px 4px 0; font-size: 12px; color: #6B5A5E">ホームの輪が1日20枚でいっぱいになります</p></div>')}
  </div>
{TABS.replace('ホーム</a><a href="#" style="padding: 10px 0; color: inherit','ホーム</a><a href="#" style="padding: 10px 0; color: inherit').replace('background: #F2DDE0; color: #1F1A1C; text-decoration: none">ホーム','color: inherit; text-decoration: none">ホーム')}''')
B["SetCards"] = ("Settings B · Mascot up top, cards below", f'''  <div style="padding: 52px 20px 0">
    <h1 style="margin: 0; font-size: 30px; font-weight: 700">設定</h1>
    <div style="margin-top: 14px; padding: 14px; border-radius: 24px; background: #FFFFFF; border: 1px solid #EBD5D9; display: flex; align-items: center; gap: 12px">
      {seasonal("MascotShiba","winter","cheer",92)}
      <div style="flex: 1"><div style="font-size: 12px; font-weight: 700; color: #A84D5B">マスコット</div><div style="font-size: 18px; font-weight: 700">ランダム</div><div style="font-size: 12px; color: #6B5A5E">今日は しば · 冬のマフラー</div></div>
      <span style="color: #A84D5B; font-size: 14px; font-weight: 700">変更 ›</span>
    </div>
    <div style="margin-top: 12px; padding: 14px 16px; border-radius: 24px; background: #FFFFFF; border: 1px solid #EBD5D9">
      <div style="display: flex; align-items: center; justify-content: space-between"><div><div style="font-size: 16px; font-weight: 700">効果音</div><div style="font-size: 12px; color: #6B5A5E">ころころ</div></div>{toggle(True)}</div>
      <div style="margin-top: 12px">{slider(60)}</div>
    </div>
    <div style="margin-top: 12px; padding: 14px 16px; border-radius: 24px; background: #FFFFFF; border: 1px solid #EBD5D9">
      <div style="font-size: 16px; font-weight: 700; margin-bottom: 10px">1日の目標</div>{seg(["10枚","20枚","30枚","50枚"],"20枚")}
    </div>
    <div style="margin-top: 12px; padding: 14px 16px; border-radius: 24px; background: #FFFFFF; border: 1px solid #EBD5D9; display: flex; align-items: center; justify-content: space-between"><div><div style="font-size: 16px; font-weight: 700">季節の飾り</div><div style="font-size: 12px; color: #6B5A5E">マスコットが季節の小物をつける</div></div>{toggle(True)}</div>
  </div>
{TABS}''')

# ================= GOAL RING =================
def ring_svg(pct, size, stroke=8, color="#A84D5B"):
    r=(size-stroke)/2; c=2*math.pi*r
    return f'<svg width="{size}" height="{size}" viewBox="0 0 {size} {size}" aria-hidden="true" style="position: absolute; inset: 0; transform: rotate(-90deg)"><circle cx="{size/2}" cy="{size/2}" r="{r}" fill="none" stroke="#EBD5D9" stroke-width="{stroke}"/><circle cx="{size/2}" cy="{size/2}" r="{r}" fill="none" stroke="{color}" stroke-width="{stroke}" stroke-linecap="round" stroke-dasharray="{c:.1f}" stroke-dashoffset="{c*(1-pct):.1f}"/></svg>'
def word_bubble(word="整理券", reading="せいりけん", meaning="numbered ticket", hidden=False, quiz=None):
    if quiz == "choices":
        body = f'''<div style="display: flex; align-items: baseline; gap: 10px"><span style="{JP}; font-size: 28px; font-weight: 700">{word}</span></div>
      <div style="margin-top: 6px; display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 6px">{"".join(f'<button style="min-height: 40px; padding: 4px; border-radius: 12px; border: 1px solid #EBD5D9; background: #FBECEF; font-family: inherit; font-size: 12px; font-weight: 600; color: #1F1A1C">{o}</button>' for o in ["ticket","receipt","coupon"])}</div>'''
    elif hidden:
        body = f'''<div style="display: flex; align-items: baseline; gap: 10px"><span style="{JP}; font-size: 30px; font-weight: 700">{word}</span></div>
      <button style="margin-top: 6px; height: 36px; padding: 0 14px; border-radius: 999px; border: 1px dashed #D9B8C0; background: #FBECEF; font-family: inherit; font-size: 13px; font-weight: 600; color: #6B5A5E">タップで読みと意味</button>'''
    else:
        body = f'''<div style="display: flex; align-items: baseline; gap: 10px"><span style="{JP}; font-size: 30px; font-weight: 700">{word}</span><span style="{JP}; font-size: 14px; font-weight: 300; letter-spacing: .15em; color: #6B5A5E">{reading}</span></div>
      <div style="font-size: 13px; font-weight: 600">{meaning}</div>'''
    return f'''    <div style="flex: 1; position: relative; margin-bottom: 18px; height: 140px; box-sizing: border-box; padding: 12px 14px; border-radius: 20px; background: #FFFFFF; border: 1px solid #EBD5D9; box-shadow: 0 8px 20px rgba(61,52,39,.06); display: flex; flex-direction: column">
      <span aria-hidden="true" style="position: absolute; left: -7px; bottom: 22px; width: 12px; height: 12px; background: #FFFFFF; border-left: 1px solid #EBD5D9; border-bottom: 1px solid #EBD5D9; transform: rotate(45deg)"></span>
      <div style="display: flex; align-items: center; justify-content: space-between"><span style="font-size: 12px; font-weight: 700; color: #A84D5B">この単語、覚えてる？</span><span style="display: flex; gap: 14px; color: #6B5A5E"><svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M11 5L6 9H3v6h3l5 4V5z"></path><path d="M15.5 8.5a5 5 0 010 7"></path></svg><svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M20 12a8 8 0 1 1-2.3-5.7M20 4v5h-5"></path></svg></span></div>
      <div style="flex: 1; display: flex; flex-direction: column; justify-content: center">{body}</div>
    </div>'''
def home(mascot_html, bubble, header_extra="", after=""):
    return f'''  <div style="padding: 52px 20px 0">
  <div style="display: flex; align-items: center; gap: 12px">
    <img src="{ICON}" alt="" style="width: 56px; height: 56px; border-radius: 14px">
    <div style="flex: 1"><div style="font-size: 34px; line-height: 36px; font-weight: 700; letter-spacing: -.02em">Tango</div><div style="display: flex; align-items: center; gap: 4px; font-size: 13px; font-weight: 700; color: #A84D5B">{FLAME}12日連続</div></div>
    {header_extra}
  </div>
  <div style="margin-top: 18px; display: flex; align-items: flex-end; gap: 4px">
    <div style="flex: none; position: relative">{mascot_html}</div>
{bubble}
  </div>
{after}
{decks().replace("#D9B8F5","#EDB298").replace("#DDF26B","#E6D5BC").replace("#3D4FD1","#6E4B3E")}
  </div>
{TABS}'''
mascot_in_ring = f'<div style="position: relative; width: 112px; height: 112px">{ring_svg(0.6,112,7)}<div style="position: absolute; inset: 8px">{svg(M["MascotShiba"][2],"happy",96,"しば")}</div><span style="position: absolute; left: 50%; bottom: -12px; transform: translateX(-50%); padding: 2px 8px; border-radius: 999px; background: #FFFFFF; border: 1px solid #EBD5D9; font-size: 11px; font-weight: 700; white-space: nowrap">12 / 20</span></div>'
B["GoalAround"] = ("Goal A · Ring around the mascot", home(mascot_in_ring, word_bubble()))
chip = f'<div style="position: relative; width: 58px; height: 58px; flex: none">{ring_svg(0.6,58,6)}<div style="position: absolute; inset: 0; display: flex; flex-direction: column; align-items: center; justify-content: center"><strong style="font-size: 15px; line-height: 16px">12</strong><span style="font-size: 10px; color: #6B5A5E">/ 20</span></div></div>'
B["GoalHeader"] = ("Goal B · Small ring in the header", home(svg(M["MascotShiba"][2],"happy",104,"しば"), word_bubble(), chip))
bar = '''  <div style="margin-top: -4px; padding: 10px 14px; border-radius: 16px; background: #FFFFFF; border: 1px solid #EBD5D9; display: flex; align-items: center; gap: 12px"><span style="font-size: 13px; font-weight: 700">今日の目標</span><div style="flex: 1; height: 8px; border-radius: 999px; background: #EBD5D9; overflow: hidden"><div style="width: 60%; height: 100%; border-radius: 999px; background: #A84D5B"></div></div><span style="font-size: 13px; font-weight: 600; color: #6B5A5E">12 / 20</span></div>'''
B["GoalBar"] = ("Goal C · Thin bar under the bubble", home(svg(M["MascotShiba"][2],"happy",104,"しば"), word_bubble(), "", bar))
done_ring = f'<div style="position: relative; width: 112px; height: 112px">{ring_svg(1,112,7,"#8E9A5B")}<div style="position: absolute; inset: 8px" class="jump">{svg(M["MascotShiba"][2],"cheer",96,"しば")}</div><span style="position: absolute; left: 50%; bottom: -12px; transform: translateX(-50%); padding: 2px 8px; border-radius: 999px; background: #B7BD8C; font-size: 11px; font-weight: 700; white-space: nowrap">達成！</span></div>'
B["GoalDone"] = ("Goal A · Goal reached", home(done_ring, word_bubble()))

# ================= MINI QUIZ =================
B["QuizHidden"] = ("Mini quiz A · Word only, tap to reveal", home(svg(M["MascotBunny"][2],"encourage",104,"うさぎ"), word_bubble(hidden=True)))
revealed = word_bubble().replace('<div style="font-size: 13px; font-weight: 600">numbered ticket</div>','<div style="font-size: 13px; font-weight: 600">numbered ticket</div><div style="margin-top: 8px; display: flex; gap: 6px"><button style="height: 32px; padding: 0 12px; border-radius: 999px; border: 0; background: #B7BD8C; font-family: inherit; font-size: 12px; font-weight: 700; color: #1F1A1C">覚えてた</button><button style="height: 32px; padding: 0 12px; border-radius: 999px; border: 1px solid #EBD5D9; background: #FFFFFF; font-family: inherit; font-size: 12px; font-weight: 700; color: #A84D5B">苦手に追加</button></div>').replace("height: 140px","height: 156px")
B["QuizRevealed"] = ("Mini quiz A · After the tap", home(svg(M["MascotBunny"][2],"happy",104,"うさぎ"), revealed))
B["QuizChoices"] = ("Mini quiz B · Pick the meaning (3 choices)", home(svg(M["MascotBunny"][2],"encourage",104,"うさぎ"), word_bubble(quiz="choices")))

# ================= SEASONS =================
seasons=[("spring","春","3〜5月","さくらの花びら"),("summer","夏","6〜8月","むぎわら帽子"),("autumn","秋","9〜11月","もみじ"),("winter","冬","12〜2月","マフラー")]
cols=""
for key,jp,months,item in seasons:
    cols += f'''    <div style="display: flex; flex-direction: column; align-items: center; gap: 6px; padding: 14px 8px; border-radius: 24px; background: #FFFFFF; border: 1px solid #EBD5D9">
      <strong style="font-size: 18px">{jp}<span style="margin-left: 6px; font-size: 12px; font-weight: 500; color: #6B5A5E">{months}</span></strong>
      <div style="display: flex; gap: 2px">{seasonal("MascotBunny",key,"happy",110)}{seasonal("MascotTanuki",key,"happy",110)}</div>
      <div style="display: flex; gap: 2px">{seasonal("MascotOwl",key,"happy",110)}{seasonal("MascotNeko",key,"happy",110)}</div>
      <span style="font-size: 13px; color: #6B5A5E">{item}</span>
    </div>
'''
SEASON_PAGE = f'''  <div style="padding: 28px">
    <h1 style="margin: 0; font-size: 26px; font-weight: 700">季節の飾り</h1>
    <p style="margin: 4px 0 16px; font-size: 14px; color: #6B5A5E">日付で自動に切り替わります。マスコットが小物をつけるだけで、色やレイアウトは変わりません。</p>
    <div style="display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: 12px">
{cols}    </div>
  </div>'''
def petals_bg():
    out=""
    import random; random.seed(3)
    for i in range(9):
        x=random.randint(10,370); y=random.randint(40,300); r=random.randint(-40,40)
        out+=f'<path d="M{x} {y} q6 -9 12 -2 q-1 8 -9 8z" fill="#F2A7B4" opacity=".55" transform="rotate({r} {x} {y})"/>'
    return f'<svg aria-hidden="true" width="390" height="340" style="position: absolute; top: 0; left: 0; pointer-events: none">{out}</svg>'
B["SeasonHomeA"] = ("Seasons A · Accessory only (spring)", home(seasonal("MascotBunny","spring","happy",104), word_bubble()))
B["SeasonHomeB"] = ("Seasons B · Accessory + a few falling petals", petals_bg()+home(seasonal("MascotBunny","spring","happy",104), word_bubble()))

# ================= STATIONS =================
card_rev = f'''  <div style="margin: 24px 20px 0; height: 380px; border-radius: 28px; background: #FFFFFF; border: 1px solid #EBD5D9; box-shadow: 0 14px 40px rgba(61,52,39,.07); position: relative; display: flex; flex-direction: column; align-items: center; justify-content: center; gap: 6px; padding: 0 20px">
    {CHIP}
    <div style="display: flex; gap: 8px">{{BADGES}}</div>
    <span style="{JP}; font-size: 64px; line-height: 72px; font-weight: 700">押上</span>
    <span style="{JP}; font-size: 20px; font-weight: 300; letter-spacing: .2em; color: #6B5A5E">おしあげ</span>
    <span style="font-size: 16px; font-weight: 600">Oshiage (Skytree)</span>
    <div style="margin-top: 10px; width: 100%; padding: 10px 12px; box-sizing: border-box; border-radius: 16px; background: #FBECEF">
      <div style="display: flex; align-items: center; justify-content: space-between; font-size: 13px"><span style="color: #6B5A5E">← 錦糸町</span><strong style="{JP}">押上</strong><span style="color: #6B5A5E">終点</span></div>
      <div style="margin-top: 6px; height: 6px; border-radius: 999px; background: #8F76D6; position: relative"><span style="position: absolute; right: 0; top: -5px; width: 16px; height: 16px; border-radius: 50%; background: #FFFFFF; border: 4px solid #8F76D6; box-sizing: border-box"></span><span style="position: absolute; left: 30%; top: -3px; width: 12px; height: 12px; border-radius: 50%; background: #FFFFFF; border: 3px solid #8F76D6; box-sizing: border-box"></span></div>
      <div style="margin-top: 6px; font-size: 11px; color: #6B5A5E">半蔵門線 Z-13 → Z-14</div>
    </div>
  </div>'''
B["StaRing"] = ("Stations A · Round badges like station signs", TOP()+card_rev.replace("{BADGES}", ring_badge("Z-14",44)+ring_badge("A-20",44))+'''  <div style="margin: auto 20px 32px; display: flex; gap: 12px">'''+pill("もう一回")+pill("次へ",primary=True)+'</div>')
B["StaPill"] = ("Stations B · Compact pill badges", TOP()+card_rev.replace("{BADGES}", pill_badge("Z-14")+pill_badge("A-20"))+'''  <div style="margin: auto 20px 32px; display: flex; gap: 12px">'''+pill("もう一回")+pill("次へ",primary=True)+'</div>')
lines_grid = "".join(f'<button aria-pressed="{"true" if k=="G" else "false"}" style="min-height: 64px; padding: 8px 6px; border-radius: 16px; border: {"2px solid #A84D5B" if k=="G" else "1px solid #EBD5D9"}; background: #FFFFFF; font-family: inherit; color: #1F1A1C; display: flex; flex-direction: column; align-items: center; gap: 4px"><span style="width: 26px; height: 26px; border-radius: 50%; border: 4px solid {c}; box-sizing: border-box; display: flex; align-items: center; justify-content: center; font-size: 11px; font-weight: 800">{k}</span><span style="{JP}; font-size: 11px; font-weight: 600">{n}</span></button>' for k,(n,c) in LINES.items())
B["StaLines"] = ("Stations · Pick a line, then how to study", f'''  <div style="padding: 52px 20px 0">
    <a href="#" style="display: inline-flex; min-height: 36px; align-items: center; color: #6B5A5E; font-size: 14px; font-weight: 600; text-decoration: none">← デッキ一覧</a>
    <p style="margin: 4px 0 0; display: flex; align-items: center; gap: 6px; font-size: 13px; font-weight: 600; color: #6B5A5E"><span style="width: 8px; height: 8px; border-radius: 50%; background: #6E4B3E"></span>駅名 · 216駅</p>
    <h1 style="margin: 2px 0 12px; font-size: 26px; font-weight: 700">路線をえらぶ</h1>
    <div style="display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: 6px">{lines_grid}<button style="min-height: 64px; border-radius: 16px; border: 1px dashed #D9B8C0; background: #FFFFFF; font-family: inherit; font-size: 12px; font-weight: 700; color: #6B5A5E">全路線</button><button style="min-height: 64px; border-radius: 16px; border: 1px dashed #D9B8C0; background: #FFFFFF; font-family: inherit; font-size: 12px; font-weight: 700; color: #6B5A5E">ランダム</button><span></span></div>
    <p style="margin: 16px 0 8px; font-size: 13px; font-weight: 600; color: #6B5A5E">銀座線 · 19駅 · どう練習する？</p>
    <div style="display: flex; flex-direction: column; gap: 8px">
      <button style="min-height: 56px; padding: 0 16px; border-radius: 16px; border: 2px solid #A84D5B; background: #FFFFFF; font-family: inherit; text-align: left; color: #1F1A1C"><strong style="font-size: 15px">順番に</strong><span style="margin-left: 8px; font-size: 12px; color: #6B5A5E">渋谷 G-01 → 浅草 G-19</span></button>
      <button style="min-height: 56px; padding: 0 16px; border-radius: 16px; border: 1px solid #EBD5D9; background: #FFFFFF; font-family: inherit; text-align: left; color: #1F1A1C"><strong style="font-size: 15px">次の駅クイズ</strong><span style="margin-left: 8px; font-size: 12px; color: #6B5A5E">「上野の次は？」</span></button>
      <button style="min-height: 56px; padding: 0 16px; border-radius: 16px; border: 1px solid #EBD5D9; background: #FFFFFF; font-family: inherit; text-align: left; color: #1F1A1C"><strong style="font-size: 15px">シャッフル</strong><span style="margin-left: 8px; font-size: 12px; color: #6B5A5E">この路線の駅をランダムに</span></button>
    </div>
  </div>''')
opts = [("上野広小路",False,False),("稲荷町",True,False),("田原町",False,False),("末広町",False,False)]
ogrid = "".join(f'<button style="min-height: 64px; border-radius: 18px; border: 1px solid #EBD5D9; background: #FFFFFF; {JP}; font-size: 22px; font-weight: 700; color: #1F1A1C">{o}</button>' for o,_,_ in opts)
B["StaNext"] = ("Stations · 次の駅クイズ", TOP("4 / 19")+f'''  <div style="margin: 24px 20px 0; height: 300px; border-radius: 28px; background: #FFFFFF; border: 1px solid #EBD5D9; box-shadow: 0 14px 40px rgba(61,52,39,.07); position: relative; display: flex; flex-direction: column; align-items: center; justify-content: center; gap: 10px">
    <span style="position: absolute; top: 18px; left: 20px; display: flex; align-items: center; gap: 6px; font-size: 12px; font-weight: 600; color: #6B5A5E"><span style="width: 8px; height: 8px; border-radius: 50%; background: #FF9500"></span>銀座線 · 浅草方面</span>
    <div style="display: flex; align-items: center; gap: 10px">{ring_badge("G-16",40)}<span style="{JP}; font-size: 48px; font-weight: 700">上野</span></div>
    <div aria-hidden="true" style="display: flex; align-items: center; gap: 6px"><span style="width: 60px; height: 6px; border-radius: 999px; background: #FF9500"></span><span style="width: 22px; height: 22px; border-radius: 50%; border: 4px dashed #FF9500; box-sizing: border-box"></span></div>
    <p style="margin: 0; font-size: 18px; font-weight: 700">次の駅は？</p>
    <p style="margin: 0; font-size: 12px; color: #6B5A5E">G-17</p>
  </div>
  <div style="margin: 18px 20px 0; display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 10px">{ogrid}</div>
  <p style="margin: auto 0 32px; text-align: center; font-size: 12px; color: #6B5A5E">わからなければ左にスワイプ</p>''')

ROWS = [("Settings (sound volume lives here)", ["SetList","SetCards"]),
        ("Daily goal ring", ["GoalAround","GoalHeader","GoalBar","GoalDone"]),
        ("この単語、覚えてる？ as a mini quiz", ["QuizHidden","QuizRevealed","QuizChoices"]),
        ("Seasonal touches", ["SeasonHomeA","SeasonHomeB"]),
        ("Stations: line badges + study by line", ["StaRing","StaPill","StaLines","StaNext"])]
if sys.argv[1]=="canvas":
    p='/home/claude/tsc/project/canvas.json'; cj=json.load(open(p))
    if not any(pg["id"]=="round2" for pg in cj["pages"]): cj["pages"].append({"id":"round2","name":"Settings, goal, quiz, seasons, stations"})
    y=0
    for r,(title,keys) in enumerate(ROWS):
        cj["notes"][f"r2-{r}"]={"x":0,"y":y-300,"text":title,"kind":"title1","maxW":1800,"page":"round2"}
        for i,k in enumerate(keys):
            cj["boards"][k+".dc.html"]={"x":470*i,"y":y,"w":390,"h":844,"title":B[k][0],"radius":44,"page":"round2"}
            if k+".dc.html" not in cj["order"]: cj["order"].append(k+".dc.html")
        if title.startswith("Seasonal"):
            cj["boards"]["SeasonSheet.dc.html"]={"x":940,"y":y,"w":1100,"h":500,"title":"Seasons · all four, four mascots","radius":24,"page":"round2"}
            if "SeasonSheet.dc.html" not in cj["order"]: cj["order"].append("SeasonSheet.dc.html")
        y += 844+120+300
    json.dump(cj,open(p,'w'),ensure_ascii=False,indent=1); print("canvas")
else:
    for k in sys.argv[1:]:
        if k=="SeasonSheet":
            html=HEAD.format(title="Seasons", body=SEASON_PAGE).replace("width: 390px; height: 844px","width: 1100px; height: 500px").replace('"width":390,"height":844','"width":1100,"height":500')
        else:
            html=HEAD.format(title=B[k][0], body=B[k][1])
        open(f'/home/claude/tsc/project/{k}.dc.html','w').write(html); print(k, end=" ")
