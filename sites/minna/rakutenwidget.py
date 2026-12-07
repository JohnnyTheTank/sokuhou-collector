"""楽天モーションウィジェットを、全ページに共通の位置で入れる(2026-11-22 オーナー指示。計画: sokuhou-sites/docs/office/RAKUTEN_WIDGET_PLAN_2026-11-22.md。末尾の 2026-12-07 夕の指示が正)。

置き場所は <main> の直下のブロックの切れ目だけ(ブロックの中には入れない。長い一覧は区切って途中にも置く):
  最初の答え(h1・lead・利用条件の枠)の直後、本文の切れ目、最後のブロック(関連)の前と終わり。
ウィジェットは連続させない(間に必ず本文や画像などの中身をはさむ)。目標は5か所以上(長いページは最大8)で、入らない短いページは数を減らす。
本文内は、幅780px以上=横長、それより狭い画面=縦長。出さない方は <template> の中に置くので読み込まれない。コードは発行されたまま(中身に手を加えない)。
幅の広いPC(1530px以上・高さ720px以上)では、左の余白に追従する縦長を1つ足す。
見出しは『PR』だけ。楽天の商品情報はウィジェットが閲覧時に出す(このリポジトリに商品の情報は入れない。アフィリエイトID は公開されるタグ)。
"""
from __future__ import annotations

import re

from sokuhou.rakutenwidget import TALL, TALL_RANKING, WIDE, WIDE_RANKING

MAX_LONG, MAX_MID, MAX_SHORT = 8, 6, 5       # places per page by the number of blocks in <main> (12+, 8-11, fewer)
MAX_PER_PAGE = 8
CONTENT_MIN = 150                          # what must lie between two places: characters of visible text, a picture counting as 200
SKIP = {"404.html", "contact/thanks.html"}      # nothing to read there

PC_MIN = 780                               # from this width the wide code (728px fits), below it the tall one
RAIL_MEDIA = "(min-width:1530px) and (min-height:720px)"       # a 200px column fits left of the 1080px content, under the header
MARK = 'class="rk-ad"'
RAIL_MARK = 'class="rk-rail"'
# 2026-12-07 (owner): the one not shown stays inside <template> (never loaded); the code is written as it is, nothing in it is changed
_SHOW = ("<script>(function(b){document.write(b.querySelector(matchMedia(\"(min-width:%dpx)\").matches?\"template.rk-pc\":\"template.rk-sp\").innerHTML)})"
         "(document.currentScript.parentNode)</script>") % PC_MIN
_RAIL_SHOW = ("<script>if(matchMedia(\"%s\").matches)document.write(document.currentScript.previousElementSibling.innerHTML)</script>") % RAIL_MEDIA


def widget_block(n: int) -> str:
    """n = position on the page (0 first).  Every third place shows the ranking type, the others match the page."""
    wide, tall = (WIDE_RANKING, TALL_RANKING) if n % 3 == 2 else (WIDE, TALL)
    return (f'<aside class="rk-ad" aria-label="広告"><p class="rk-pr">PR</p>'
            f'<div class="rk-slot"><template class="rk-pc">{wide}</template><template class="rk-sp">{tall}</template>{_SHOW}</div></aside>' + chr(10))


def rail_block() -> str:
    return f'<aside class="rk-rail" aria-label="広告"><p class="rk-pr">PR</p><template>{TALL}</template>{_RAIL_SHOW}</aside>' + chr(10)


_TAG = re.compile(r"<!--.*?-->|<(/?)([a-zA-Z][a-zA-Z0-9]*)\b[^>]*>", re.S)
_VOID = {"img", "br", "hr", "input", "meta", "link", "source", "wbr", "area", "col", "embed", "param", "track"}
_RAW = {"script", "style", "textarea"}
_TAIL_CLASS = {"pager", "prevnext", "share"}


def top_blocks(inner: str) -> list[tuple[int, int, str, str]]:
    """The elements that sit directly in <main>: (start, end, tag, opening tag text)."""
    out, depth, start, tag0, open0, pos = [], 0, 0, "", "", 0
    while True:
        m = _TAG.search(inner, pos)
        if not m:
            break
        pos = m.end()
        if m.group(2) is None:                                   # a comment
            continue
        closing, tag = m.group(1) == "/", m.group(2).lower()
        if not closing and tag in _RAW:
            end = re.compile(rf"</{tag}\s*>", re.I).search(inner, pos)
            pos = end.end() if end else len(inner)
            if depth == 0:
                out.append((m.start(), pos, tag, m.group(0)))
            continue
        if tag in _VOID:
            if depth == 0 and not closing:
                out.append((m.start(), m.end(), tag, m.group(0)))
            continue
        if closing:
            depth = max(0, depth - 1)
            if depth == 0:
                out.append((start, m.end(), tag0, open0))
        else:
            if depth == 0:
                start, tag0, open0 = m.start(), tag, m.group(0)
            depth += 1
    return out


def content_score(chunk: str) -> int:
    """How much a reader sees in a piece of <main>: characters of text plus 200 for each picture."""
    text = re.sub(r"<(script|style|template)\b.*?</\1>|<[^>]+>", "", chunk, flags=re.S)
    return len(re.sub(r"\s+", "", text)) + 200 * chunk.count("<img")


def insertion_points(inner: str) -> list[int]:
    """Offsets in the text of <main> where a widget goes (ascending; never two without content between them)."""
    blocks = top_blocks(inner)
    if not blocks:
        return []
    h1 = next((i for i, b in enumerate(blocks) if "<h1" in inner[b[0]:b[1]]), None)
    if h1 is None:
        return []
    j = h1
    for _ in range(2):                                           # the lead paragraph and the licence strip belong to the first answer
        if j + 1 < len(blocks) and (('class="lead"' in blocks[j + 1][3] and blocks[j + 1][2] == "p") or 'licence-box' in blocks[j + 1][3]):
            j += 1
    first = blocks[j][1]
    body = list(blocks[j + 1:])
    while body and (body[-1][2] in ("script", "style") or _TAIL_CLASS & set(" ".join(re.findall(r'class="([^"]*)"', body[-1][3])).split())):
        body.pop()                                               # trailing structured data, page links and the share strip are not content
    gaps, prev = [], first
    for b in body:                                               # a gap counts only when enough has been read since the place before it
        if content_score(inner[prev:b[1]]) >= CONTENT_MIN:
            gaps.append(b[1])
            prev = b[1]
    cap = MAX_LONG if len(blocks) >= 12 else (MAX_MID if len(blocks) >= 8 else MAX_SHORT)
    k = min(len(gaps), cap - 1)
    if k < len(gaps):                                            # spread evenly, the last gap (the end of the content) kept
        gaps = [gaps[int((t + 1) * len(gaps) / k) - 1] for t in range(k)]
    return [first] + gaps


SPLIT = "<!--rk-split-->"


def split_grids(inner: str) -> str:
    """2026-12-07: a list page is one long <ul> grid; cut a grid of 8+ items into up to five <ul>s of the same class so a place can sit between two parts (in the middle of a list).
    The cuts that get no widget are joined again by add_widgets."""
    out, last = [], 0
    for start, end, tag, op in top_blocks(inner):
        if tag != "ul" or not re.search(r'class="[^"]*(grid|readlist)', op) or inner.count("<ul", start, end) != 1:
            continue
        cuts = [m.end() for m in re.finditer(r"</li>\s*(?=<li\b)", inner[start:end])]
        if len(cuts) + 1 < 8:
            continue
        parts = min(5, (len(cuts) + 1) // 4)
        at = [start + cuts[round((t + 1) * (len(cuts) + 1) / parts) - 1] for t in range(parts - 1)]
        out.append(inner[last:start])
        prev = start
        for a in at:
            out.append(inner[prev:a] + "</ul>" + SPLIT + op)
            prev = a
        out.append(inner[prev:end])
        last = end
    out.append(inner[last:])
    return "".join(out)


def join_unused(inner: str) -> str:
    """Join again the parts of a grid that got no widget between them, and drop the markers."""
    inner = re.sub(r"</ul>" + re.escape(SPLIT) + r"<ul\b[^>]*>", "", inner)
    return inner.replace(SPLIT, "")


def add_widgets(html: str) -> str:
    if MARK in html:
        return html
    m = re.search(r"(<main\b[^>]*>)(.*?)(</main>)", html, re.S)
    if not m:
        return html
    inner = split_grids(m.group(2))
    pts = insertion_points(inner)
    if not pts:
        return html
    out, last = [], 0
    for n, p in enumerate(pts):
        out.append(inner[last:p])
        out.append(("\n" if inner[p - 1:p] != "\n" else "") + widget_block(n))
        last = p
    out.append(inner[last:])
    html = html[:m.start(2)] + join_unused("".join(out)) + html[m.end(2):]
    end = html.rfind("</body>")
    return html if end < 0 else html[:end] + rail_block() + html[end:]


def add_to_pages(pages: dict) -> int:
    """Put the widgets into every built HTML page (before the sitemap is made; thin and noindex pages included). Returns the number of pages changed."""
    n = 0
    for rel, text in list(pages.items()):
        if isinstance(text, str) and rel.endswith(".html") and rel not in SKIP:
            new = add_widgets(text)
            if new != text:
                pages[rel] = new
                n += 1
    return n
