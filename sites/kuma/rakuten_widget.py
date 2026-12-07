"""kuma: 楽天モーションウィジェットを、広告を出すページすべてに共通で入れる(オーナー指示 2026-11-22。置き方は 2026-12-07 夕の指示。計画 docs/office/RAKUTEN_WIDGET_PLAN_2026-11-22.md)。
出し分け・間隔・左の追従枠は共通部品 sokuhou/rklayout.py(本文内は PC=横長・スマホ=縦長、連続させない、見出しは PR だけ、幅の広い PC は左に追従の縦長)。
置ける場所: リード直後、各 h2 の前、関連の前、本文の終わり。間に読むものが足りない所には置かない。
人身被害・死亡を主題にしたページは、本文の最後に1つだけで、追従枠も出さない。最初の節が死亡事故の節の都道府県ページは、中ほどより前には置かない。死亡事故の節の前後にも置かない。
広告を出さないページ(連絡先・プライバシー等・noindex)には出さない。ウィジェットは楽天のスクリプトが商品を出す(商品情報はリポジトリにも出力にも保存しない)。"""
from __future__ import annotations

import re

from sokuhou import rklayout

MARK = rklayout.MARK
MAX_PER_PAGE = rklayout.MAX_PER_PAGE
CONTENT_WIDTH = 960

# pages that never get one (the same list as the pages without the AdSense tag, plus the reference pages and the legal pages)
EXCLUDED = frozenset({"about/index.html", "privacy/index.html", "contact/index.html", "contact/thanks.html", "404.html", "search/index.html", "notify/index.html",
                      "live/index.html", "official/index.html", "notices/index.html", "map/index.html", "cite/index.html", "data/index.html"})
HARM_H1 = re.compile(r"死亡|死者|人身|被害|負傷|けが|襲")
HARM_H2 = re.compile(r"死亡|死者|人身被害")

_LEAD = re.compile(r'<h2[\s>]|<div class="(?:tabs|tablewrap|stats|chart-box)"|<ul class="(?:link-list|mini-list)"')
_TAGS = re.compile(r"<[^>]+>")


def page_kind(t: str) -> str:
    """'harm' = the page is about deaths / injuries (the end only); 'harm_first' = a page whose first section is about deaths (no widget before the middle); else 'normal'."""
    h1 = re.search(r"<h1[^>]*>(.*?)</h1>", t, re.S)
    if h1 and HARM_H1.search(_TAGS.sub("", h1.group(1))):
        return "harm"
    m = re.search(r"<h2[^>]*>(.*?)</h2>", t[t.find("</h1>"):], re.S) if "</h1>" in t else None
    if m and HARM_H2.search(_TAGS.sub("", m.group(1))):
        return "harm_first"
    return "normal"


def eligible(rel: str, t: str) -> bool:
    return (rel.endswith(".html") and rel not in EXCLUDED and "<main" in t and "</h1>" in t and "noindex" not in t[: t.find("</head>")] and MARK not in t)


def _slots(rel: str, t: str) -> list[int]:
    """Character offsets in t where a widget goes, in page order."""
    m_end = t.find("</main>")
    if m_end < 0:
        return []
    h1 = t.find("</h1>", t.find("<main"))
    if h1 < 0 or h1 > m_end:
        return []
    kind = page_kind(t)
    if rel == "index.html" and kind == "normal":      # the top page opens with the death counts: nothing before the middle
        kind = "harm_first"
    h2s = [h1 + m.start() for m in re.finditer(r"<h2[^>]*>", t[h1:m_end])]
    related = next((p for p in reversed(h2s) if re.match(r"<h2[^>]*>(?:<[^>]+>)*(?:関連|ほかの|他の)", t[p:p + 120])), None)
    last = related if related is not None else m_end
    if kind == "harm":
        return [last]
    body = [p for p in h2s if p < last]
    about_harm = [bool(HARM_H2.search(_TAGS.sub("", t[p:t.find("</h2>", p)]))) for p in body]
    usable = [p for i, p in enumerate(body) if not about_harm[i] and not (i and about_harm[i - 1])]    # not beside a section about deaths
    cands = [p for p in usable if p >= body[len(body) // 2]] if kind == "harm_first" and body else usable if kind == "normal" else []
    if kind == "normal":
        lead = _LEAD.search(t, h1 + 5, m_end)
        if lead and lead.start() < last and not (body and about_harm[0] and lead.start() >= body[0]):
            cands.append(lead.start())
        cands.append(m_end)
    return rklayout.spaced(t, cands + [last])


def add(rel: str, t: str) -> str:
    if not eligible(rel, t):
        return t
    slots = _slots(rel, t)
    new = rklayout.insert(t, slots, CONTENT_WIDTH)
    if page_kind(t) == "harm":                        # a page about deaths: the one at the end, nothing that follows the reader
        new = new.replace(rklayout.rail(CONTENT_WIDTH), "")
    return new


def add_all(pages: dict) -> int:
    """Put the widgets into every eligible page of a built site (a dict rel -> html); returns how many pages changed."""
    n = 0
    for rel, t in pages.items():
        if isinstance(t, str):
            new = add(rel, t)
            if new != t:
                pages[rel] = new
                n += 1
    return n
