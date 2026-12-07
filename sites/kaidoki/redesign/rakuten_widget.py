"""Rakuten motion widget (owner 2026-11-22; the layout of 2026-12-07 evening, docs/office/RAKUTEN_WIDGET_PLAN_2026-11-22.md): put in by wrap() for every page but the 404.

The places, the wide code for a PC and the tall one for a phone, the quiet "PR" and the side column of a wide screen come from sokuhou/rklayout.py.
A place may go between the page's sections (never before the first one), before the related-article list, before the credit line and at the end; never two without
something to read between them.  No product data is stored here: the widget draws its own."""
from __future__ import annotations

import re

from sokuhou import rklayout

CONTENT_WIDTH = 1180      # extra.css .wrap
CANDIDATE = re.compile(r'<section class="(?:content-block|section)[ "]')
RELATED = re.compile(r'<h2[^>]*>[^<]*</h2>\s*<div class="article-links"')
CREDIT = re.compile(r'<p class="credit">')


def inject(body: str) -> str:
    cands = [m.start() for m in CANDIDATE.finditer(body)][1:]
    cands += [m.start() for m in (RELATED.search(body), CREDIT.search(body)) if m] + [len(body)]
    return rklayout.insert(body, rklayout.spaced(body, cands), CONTENT_WIDTH, inline=False)      # the rules are in static/styles/extra.css
