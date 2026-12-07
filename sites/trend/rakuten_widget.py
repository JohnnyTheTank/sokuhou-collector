"""楽天モーションウィジェットを、トップ・カテゴリ・記事の全ページに共通で入れる(オーナー指示 2026-11-22。置き方は 2026-12-07 夕の指示。計画 docs/office/RAKUTEN_WIDGET_PLAN_2026-11-22.md)。
出し分け・間隔・左の追従枠は共通部品 sokuhou/rklayout.py(本文内は PC=横長・スマホ=縦長、連続させない、見出しは PR だけ、幅の広い PC は左に追従の縦長)。
置ける場所: トップは各節の前と終わり、カテゴリは一覧の前と各見出しの前と終わり、記事は各 h2 の前・関連記事の前・終わり。間に読むものが足りない所には置かない。
商品情報はリポジトリにも出力にも保存しない。ページごとの手書きはせず、hooks.post() がここを呼ぶ。"""
from __future__ import annotations

import re

from sokuhou import rklayout, widgetplace

MARK = rklayout.MARK
MAX_PER_PAGE = rklayout.MAX_PER_PAGE
CONTENT_WIDTH, HOME_WIDTH = 960, 1120      # style.css, home.css
# the home page's top picture is as wide as the screen: the side column lives only in the part below it and follows the scroll there (no script, nothing hidden)
HOME_TRACK_STYLE = ("<style>.rk-flow{position:relative}"
                    f".rk-flow>.rk-track{{position:absolute;top:0;bottom:0;left:calc(50% - {HOME_WIDTH // 2}px - 212px);width:200px;pointer-events:none}}"
                    ".rk-flow>.rk-track>.rk-rail{position:sticky;top:120px;left:auto;pointer-events:auto}</style>")


def _rail_below_hero(t: str) -> str:
    """Move the side column from the end of the body into a track that starts where the home page's top picture ends."""
    rail = rklayout.rail(HOME_WIDTH)
    m = re.search(r"(<main\b[^>]*>)(.*?)(</main>)", t, re.S)
    hero = next((b for b in widgetplace.top_blocks(m.group(2)) if re.search(r'class="hero[" ]', b[3])), None) if m else None
    if rail not in t or not hero:
        return t.replace(rail, "")      # no known place under the picture: no side column rather than one over the picture
    cut, end = m.start(2) + hero[1], m.end(2)
    page = t[:cut] + HOME_TRACK_STYLE + '<div class="rk-flow"><div class="rk-track">' + rail + "</div>" + t[cut:end] + "</div>" + t[end:]
    last = page.rfind(rail)             # the copy rklayout put before </body>
    return page[:last] + page[last + len(rail):]


def _slots(rel: str, t: str) -> list[int]:
    """Character offsets in t where a widget goes, in page order."""
    m_end = t.find("</main>")
    if m_end < 0:
        m_end = t.find("<footer")
    if rel == "index.html":
        starts = [m.start() for m in re.finditer(r'<section class="block wrap"', t)]
        return rklayout.spaced(t, starts + ([m_end] if starts and m_end > 0 else []))
    main = t.find("<main")
    h1 = t.find("</h1>", main)
    if h1 < 0:
        return []
    h2s = [h1 + m.start() for m in re.finditer(r"<h2[^>]*>", t[h1:m_end])]
    if rel.startswith("cat/"):
        cards = t.find('<div class="cards">', h1)
        return rklayout.spaced(t, [p for p in [cards] + h2s + [m_end] if p > 0])
    if not h2s:
        return []
    related = next((p for p in h2s if t.startswith("<h2>関連するページ</h2>", p)), None)
    last = related if related is not None else (t.find('<p class="credit"', h1) if t.find('<p class="credit"', h1) > 0 else m_end)
    return rklayout.spaced(t, [p for p in h2s if p < last] + [last, m_end])


def add(rel: str, t: str) -> str:
    if MARK in t:
        return t
    home = rel == "index.html"
    out = rklayout.insert(t, _slots(rel, t), HOME_WIDTH if home else CONTENT_WIDTH)
    return _rail_below_hero(out) if home and out != t else out
