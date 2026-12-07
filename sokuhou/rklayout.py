"""Where and how the Rakuten motion widgets sit on a page (owner 2026-12-07, evening; docs/office/RAKUTEN_WIDGET_PLAN_2026-11-22.md).

In the text: a wide screen gets the wide code, a phone the tall one; never two in a row (there is always something to read between two places); the label is "PR" and nothing else, kept quiet.
On a screen wide enough to leave a margin beside the content, one tall widget stays on the left while the page scrolls.
The code not shown stays inside <template>, so it is never loaded; each code is written exactly as it was obtained (sokuhou/rakutenwidget.py).  No product data is stored.
A site says only WHERE a place may go (offsets that do not cut a block); this module picks among them and writes the blocks."""
from __future__ import annotations

import re

from sokuhou.rakutenwidget import TALL, TALL_RANKING, WIDE, WIDE_RANKING

PC_MIN = 780                 # from this width the 728px code fits
CONTENT_MIN = 250            # what must lie between two places: characters of visible text, a picture counting as 200
MAX_PER_PAGE = 8
RAIL_ROOM = 450              # the viewport must be this much wider than the content for the side column
RAIL_HEIGHT = 720
MARK = 'class="rk-ad"'
RAIL_MARK = 'class="rk-rail"'

_SHOW = ("<script>(function(b){document.write(b.querySelector(matchMedia(\"(min-width:%dpx)\").matches?\"template.rk-pc\":\"template.rk-sp\").innerHTML)})"
         "(document.currentScript.parentNode)</script>") % PC_MIN


def rail_media(content_width: int) -> str:
    return f"(min-width:{content_width + RAIL_ROOM}px) and (min-height:{RAIL_HEIGHT}px)"


def css(content_width: int, top: int = 84) -> str:
    """The rules of the boxes; a site with its own stylesheet appends them there and calls insert(inline=False)."""
    return (".rk-ad{margin:28px auto;max-width:728px;text-align:center;clear:both}"
            ".rk-ad .rk-pr,.rk-rail .rk-pr{margin:0 0 4px;font-size:11px;font-weight:400;letter-spacing:.08em;color:#767676;text-align:right}"
            ".rk-slot{width:728px;max-width:100%;min-height:200px;margin:0 auto}.rk-slot iframe{max-width:100%}"
            f"@media (max-width:{PC_MIN - 1}px){{.rk-slot{{width:200px;min-height:600px}}}}"
            ".rk-rail{display:none}"
            f"@media {rail_media(content_width)}{{.rk-rail{{display:block;position:fixed;z-index:10;top:{top}px;left:calc(50% - {content_width // 2}px - 212px);width:200px}}}}"
            "@media print{.rk-ad,.rk-rail{display:none}}")


def style(content_width: int, top: int = 84) -> str:
    return f"<style>{css(content_width, top)}</style>"


def block(n: int) -> str:
    """n = position on the page (0 first).  Every third place shows the ranking type, the others match the page."""
    wide, tall = (WIDE_RANKING, TALL_RANKING) if n % 3 == 2 else (WIDE, TALL)
    return (f'<aside {MARK} aria-label="広告"><div class="rk-pr">PR</div>'
            f'<div class="rk-slot"><template class="rk-pc">{wide}</template><template class="rk-sp">{tall}</template>{_SHOW}</div></aside>' + chr(10))


def rail(content_width: int) -> str:
    return (f'<aside {RAIL_MARK} aria-label="広告"><div class="rk-pr">PR</div><template>{TALL}</template>'
            f'<script>if(matchMedia("{rail_media(content_width)}").matches)document.write(document.currentScript.previousElementSibling.innerHTML)</script></aside>' + chr(10))


def content_score(chunk: str) -> int:
    """How much a reader sees in a piece of a page: characters of text plus 200 for each picture."""
    text = re.sub(r"<(script|style|template)\b.*?</\1>|<[^>]+>", "", chunk, flags=re.S)
    return len(re.sub(r"\s+", "", text)) + 200 * chunk.count("<img")


_TAG = re.compile(r"<(/?)([a-zA-Z][a-zA-Z0-9]*)\b([^>]*)>")
_VOID = {"img", "br", "hr", "input", "meta", "link", "source", "wbr", "area", "col", "embed", "param", "track"}
_NEVER_IN = {"aside", "details", "table", "thead", "tbody", "tr", "td", "ul", "ol", "li", "dl", "form", "figure", "a", "nav", "p", "button", "label", "select", "svg", "template"}
_NOT_IN_CLASS = re.compile(r"grid|card|box|panel|notice|callout|alert|tile|tabs|carousel|slider|hero|banner|flex|cols|columns|row\b")


def enclosing(t: str, pos: int) -> list[tuple[str, str]]:
    """(tag, class) of every element still open at offset pos (scripts and styles left out)."""
    stack: list[tuple[str, str]] = []
    for m in _TAG.finditer(re.sub(r"(?s)(<(script|style)\b[^>]*>)(.*?)(</\2>)", lambda x: x.group(1) + " " * len(x.group(3)) + x.group(4), t[:pos])):
        closing, tag, attrs = m.group(1), m.group(2).lower(), m.group(3)
        if tag in _VOID or attrs.rstrip().endswith("/"):
            continue
        if not closing:
            c = re.search(r'\bclass="([^"]*)"', attrs)
            stack.append((tag, c.group(1) if c else ""))
        else:
            for i in range(len(stack) - 1, -1, -1):
                if stack[i][0] == tag:
                    del stack[i:]
                    break
    return stack


def open_ground(t: str, pos: int) -> bool:
    """True when a widget at pos would not sit inside a box, a list, a table or a row of columns."""
    return not any(tag in _NEVER_IN or (tag in ("div", "section", "article") and _NOT_IN_CLASS.search(cls)) for tag, cls in enclosing(t, pos))


def spaced(t: str, candidates: list[int], cap: int = MAX_PER_PAGE, minimum: int = CONTENT_MIN) -> list[int]:
    """The places to use among the candidate offsets (those inside a box, list, table or row of columns are dropped): the first one, then each that has enough to read since the one before; spread evenly when there are more than `cap`."""
    kept: list[int] = []
    for c in sorted(set(candidates)):
        if not open_ground(t, c):
            continue
        if not kept or content_score(t[kept[-1]:c]) >= minimum:
            kept.append(c)
    if len(kept) > cap:
        kept = [kept[round(i * (len(kept) - 1) / (cap - 1))] for i in range(cap)] if cap > 1 else kept[:1]
    return kept


def insert(t: str, positions: list[int], content_width: int, top: int = 84, inline: bool = True) -> str:
    """t with a widget at each position (ascending), the style before the first one and the side column at the end of the body."""
    if not positions or MARK in t:
        return t
    out, last = [], 0
    for n, p in enumerate(positions):
        out.append(t[last:p])
        out.append((style(content_width, top) if inline and n == 0 else "") + block(n))
        last = p
    out.append(t[last:])
    t = "".join(out)
    end = t.rfind("</body>")
    return t + rail(content_width) if end < 0 else t[:end] + rail(content_width) + t[end:]
