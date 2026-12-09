#!/usr/bin/env python3
"""2026-12-10: the day's rewrite of a page with impressions (D54): Christmas cake reservation.  Answer first in the
title, plus the days left to each deadline (our own count from dates already on the page).  Safe to run twice."""
import json

import apply_deadline_20261202 as b
import apply_deadline_20261208 as prev

b.TODAY = "2026-12-10"


def cake():
    s = "trend-xmas-cake-hayawari"
    f = prev.retitle(s, "クリスマスケーキの予約は12月13日から締切！店ごとの期限を日付順に")
    lead = "クリスマスケーキの予約は、早いものは12月13日（日）で締め切られます。"
    text = lead + "早割は12月1日で終わりました。セブンは16日と19日、ローソン店頭は18日、ファミマは14日・16日・20日です。"
    f.update({"top_lead": lead, "answer": text, "description": text})
    b.edit(s, [], f)
    path, d = b.load(s)
    before = json.dumps(d, ensure_ascii=False)
    for sec in d["sections"]:
        t = sec.get("table")
        if t and t["cols"] == ["締切", "店と条件"]:
            days = {"12月13日": "あと3日", "12月14日": "あと4日", "12月16日": "あと6日", "12月18日": "あと8日",
                    "12月19日": "あと9日", "12月20日": "あと10日"}
            t["cols"] = ["締切", "12月10日から", "店と条件"]
            t["rows"] = [[r[0], days[r[0].split("日")[0] + "日"], r[1]] for r in t["rows"]]
    b.save(path, d, before)


if __name__ == "__main__":
    cake()
    prev.related_texts()
