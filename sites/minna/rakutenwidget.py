"""楽天モーションウィジェットを、全ページに共通の位置で入れる(2026-11-22 オーナー指示。計画: sokuhou-sites/docs/office/RAKUTEN_WIDGET_PLAN_2026-11-22.md)。

置き場所は <main> の直下のブロックの切れ目だけ(ブロックの中には入れない。絵・ダウンロードボタン・埋め込みコードの邪魔をしない):
  1. 最初の答え(h1 を含むブロック、そのあとの lead 段落・利用条件の枠)の直後
  2. 長いページだけ、残りのブロックの中ほど
  3. 最後のブロック(関連記事)の前
1ページ5か所以上(長いページは最大8。2026-12-07 オーナー指示で、旧計画の『最大3つ』を上書き)。どれも『PR』の表示つきで、部品は単独のブロック(他モールのリンクは混ぜない)。
楽天の商品情報はウィジェットが閲覧時に出す。このリポジトリにも出力にも、商品の情報は入れない(アフィリエイトID は公開されるタグ)。
"""
from __future__ import annotations

import re

from sokuhou.rakutenwidget import slot_box

MAX_LONG, MAX_MID, MAX_SHORT = 8, 6, 5       # places per page by the number of blocks in <main> (12+, 8-11, fewer)
MAX_PER_PAGE = 8
SKIP = {"404.html", "contact/thanks.html"}      # nothing to read there

# 2026-12-01 (owner): the code is the one the tool gave, as it is (sokuhou/rakutenwidget.py); no switching by screen width or position.
MARK = 'class="rk-ad"'


def widget_block(n: int, total: int = 1) -> str:
    """n = position on the page (0 first), total = the number of places on the page."""
    label = "楽天市場のおすすめ" if n == 0 else "楽天市場でさがす"
    return (f'<aside class="rk-ad" aria-label="広告(楽天市場)"><p class="rk-pr"><b>PR</b><span>{label}</span></p>'
            f'{slot_box(n, total, ranking=n % 3 == 2)}</aside>' + chr(10))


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


def insertion_points(inner: str) -> list[int]:
    """Offsets in the text of <main> where a widget goes (0 to 3 of them, ascending)."""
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
    points = [blocks[j][1]]
    body = list(blocks[j + 1:])
    while body and (body[-1][2] in ("script", "style") or _TAIL_CLASS & set(re.findall(r'class="([^"]*)"', body[-1][3])[0].split() if 'class=' in body[-1][3] else [])):
        body.pop()                                               # trailing structured data, page links and the share strip are not content
    if len(body) >= 2:
        # 2026-12-07 (owner: five or more places per page): every gap between two content blocks is a candidate; the first answer's gap and the gap before the last block
        # (the related part) are always used, the rest are spread evenly.  Never inside a block, never two places with no block between them.
        gaps = [b[1] for b in body]      # after every content block, the last one's end included
        cap = MAX_LONG if len(blocks) >= 12 else (MAX_MID if len(blocks) >= 8 else MAX_SHORT)
        want = min(cap - 1, len(gaps))
        want = max(want, 2)
        if want >= 1 and len(gaps) >= 2:
            pick = {gaps[-2], gaps[-1]}                                      # right before the last block (the related part), and the end
            inner_gaps = gaps[:-2]
            k = min(len(inner_gaps), want - 2)
            for t in range(k):                                               # the rest, spread evenly over the earlier gaps
                pick.add(inner_gaps[int((t + 0.5) * len(inner_gaps) / k)])
            points += sorted(pick)
    return sorted(set(points))[:MAX_PER_PAGE]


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
        out.append(("\n" if inner[p - 1:p] != "\n" else "") + widget_block(n, len(pts)))
        last = p
    out.append(inner[last:])
    return html[:m.start(2)] + join_unused("".join(out)) + html[m.end(2):]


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
