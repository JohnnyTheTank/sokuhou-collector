"""楽天モーションウィジェットを、saichin の全ページ(広告を出さないページを除く)に共通で入れる(オーナー指示 2026-11-22。置き方は 2026-12-07 夕の指示。計画 docs/office/RAKUTEN_WIDGET_PLAN_2026-11-22.md)。
出し分け・間隔・左の追従枠は共通部品 sokuhou/rklayout.py(本文内は PC=横長・スマホ=縦長、連続させない、見出しは PR だけ、幅の広い PC は左に追従の縦長)。
置ける場所: リード直後、各 h2 の前、関連ページの前、本文の終わり。間に読むものが足りない所には置かない。
商品情報はリポジトリにも出力にも保存しない。layout() が本文(body)に対して呼ぶ。
AdSense のコードと ads.txt には触らない。広告を出さないページ(NO_ADS_PATHS と運営者情報・プライバシー)にはウィジェットも出さない。"""
from __future__ import annotations

import re

from sokuhou import rklayout

MARK = rklayout.MARK
MAX_PER_PAGE = rklayout.MAX_PER_PAGE
CONTENT_WIDTH = 960
# 広告(AdSense・楽天)を出さないページ。build.NO_ADS_PATHS に加えて、法的な固定ページ。
EXTRA_SKIP = {"/about/", "/privacy/"}


def _slots(t: str) -> list[int]:
    """Character offsets in body t where a widget goes, in page order."""
    h1 = t.find("</h1>")
    start = h1 if h1 >= 0 else 0
    m = re.search(r'<p class="lead">.*?</p>', t[start:], re.S)
    if m:
        first = start + m.end()
        if t[first:first + 1] == "\n":
            first += 1
    elif h1 >= 0:
        first = h1 + len("</h1>")
    else:
        return []
    h2s = [first + x.start() for x in re.finditer(r"<h2[^>]*>", t[first:])]
    related = next((p for p in h2s if t.startswith("<h2>関連ページ</h2>", p)), None)
    last = related if related is not None else len(t)
    return rklayout.spaced(t, [first] + [p for p in h2s if p < last] + [last, len(t)])


def applies(path: str, no_ads: set[str]) -> bool:
    return path not in no_ads and path not in EXTRA_SKIP


def add(path: str, body: str, no_ads: set[str]) -> str:
    """body with the widgets put in; unchanged if the page shows no ads or already has them."""
    if not applies(path, no_ads) or MARK in body:
        return body
    return rklayout.insert(body, _slots(body), CONTENT_WIDTH, inline=False)      # the rules are in assets/style.css
