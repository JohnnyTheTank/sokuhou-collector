#!/usr/bin/env python3
"""2026-12-09 (the desk's request): add Belluna Gourmet (AccessTrade, already a partner) to the KFC lucky-bag page,
with an introduction of the product it sells (its condition).  The product and the free-shipping line were read on the
shop's own top page on 2026-12-09.  The ad code is the issued one, byte for byte (sokuhou/adcodes.py checks it).
Safe to run twice."""
import json
import os

PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "content", "trend-kfc-fukubukuro-tousen-2027.json")
CODE = ('<a href="https://h.accesstrade.net/sp/cc?rk=0100pm2x00p2yp" rel="nofollow" '
        'referrerpolicy="no-referrer-when-downgrade">ベルーナグルメ<img src="https://h.accesstrade.net/sp/rr?rk=0100pm2x00p2yp" '
        'width="1" height="1" border="0" alt=""></a>')
INTRO = ("食品通販のベルーナグルメには、お肉の惣菜として「骨付き辛うまチキン」（税込2,149円、2026年12月9日の表示）があります。"
         "辛口のチキンなので、辛い物が苦手な家族がいる場合は別の品も一緒に選びましょう。"
         "単品の食品は税込7,560円以上で送料無料になるため、年末年始のおかずとまとめて頼むかを先に決めると無駄がありません。"
         "お届けの時期は注文画面で確認してください。")


def main():
    with open(PATH, encoding="utf-8") as fh:
        d = json.load(fh)
    secs = d["sections"]
    if any("0100pm2x00p2yp" in s.get("html", "") for s in secs):
        print("skip (already)")
        return
    start = next(i for i, s in enumerate(secs) if s.get("h2") == "次にやること")
    first = next(i for i in range(start, len(secs)) if "（PR）</p>" in secs[i].get("html", "") or "<a " in secs[i].get("html", ""))
    secs[first:first] = [{"paras": [INTRO]}, {"html": "<p>" + CODE + "（PR）</p>"}]
    with open(PATH, "w", encoding="utf-8", newline="") as fh:
        fh.write(json.dumps(d, ensure_ascii=False, indent=1) + "\n")
    print("changed")


if __name__ == "__main__":
    main()
