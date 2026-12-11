import json, sys
sys.path.insert(0, '.')
from lines import LINES, PREFECTURE, SUBNAME
from examples import CUSTOM, TEMPLATES, TRANSFER, LINE_JA

stations = {}   # kanji -> {reading, romaji, lines[]}
order = []
for line, stops in LINES:
    for kanji, kana, romaji in stops:
        st = stations.get(kanji)
        if st is None:
            st = stations[kanji] = {"reading": kana, "romaji": romaji, "lines": []}
            order.append(kanji)
        else:
            assert st["reading"] == kana, (kanji, st["reading"], kana)
            assert st["romaji"] == romaji, (kanji, st["romaji"], romaji)
        if line not in st["lines"]:
            st["lines"].append(line)

cards, t = [], 0
for i, kanji in enumerate(order):
    st = stations[kanji]
    name = st["romaji"] + (f" ({SUBNAME[kanji]})" if kanji in SUBNAME else "")
    where = f"; {PREFECTURE[kanji]} Prefecture" if kanji in PREFECTURE else ""
    meaning = f"{name} — " + ", ".join(st["lines"]) + where
    if kanji in CUSTOM:
        ja, en = CUSTOM[kanji]
    elif len(st["lines"]) > 1 and i % 3 == 0:
        to = st["lines"][-1]
        ja = TRANSFER[0].format(s=kanji, to=LINE_JA[to])
        en = TRANSFER[1].format(r=st["romaji"], to_en=to)
    else:
        ja, en = TEMPLATES[t % len(TEMPLATES)]
        ja, en = ja.format(s=kanji), en.format(r=st["romaji"])
        t += 1
    cards.append({"word": kanji, "reading": st["reading"], "meaning": meaning,
                  "example": ja, "translation": en})

json.dump(cards, open("stations.json", "w", encoding="utf-8"), ensure_ascii=False, indent=2)
open("stations.json", "a").write("\n")
print(len(cards), "cards;", sum(len(l[1]) for l in LINES), "line-stops;",
      sum(1 for k in order if k in CUSTOM), "custom examples")
missing = set(CUSTOM) - set(order)
print("custom keys not matching a station:", missing)
