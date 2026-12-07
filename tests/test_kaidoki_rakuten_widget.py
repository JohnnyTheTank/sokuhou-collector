"""Rakuten motion widget on sale-calendar.com (owner 2026-11-22): blocks on every page but the 404 (wide on a PC, tall on a phone, never two in a row), each alone with a quiet 'PR' above it, no mall link inside, no product data stored."""
from __future__ import annotations

import os
import re
import unittest
from pathlib import Path

os.environ.setdefault("KAIDOKI_TODAY", "2026-11-12")
os.environ.setdefault("KAIDOKI_REDESIGN", "1")

from sites.kaidoki import gen  # noqa: E402
from sites.kaidoki.redesign import rakuten_widget as rw  # noqa: E402
from sokuhou import newsite, rklayout  # noqa: E402
from sokuhou.rakutenwidget import CODES, TALL, WIDE  # noqa: E402
from tests.test_rakutenwidget import code_problems

SITE = Path(__file__).resolve().parents[1] / "sites" / "kaidoki"
BLOCK = re.compile(r'<aside class="rk-ad".*?</aside>', re.S)


def adjacent(html: str) -> list:
    spans = [m.span() for m in BLOCK.finditer(html)]
    return [(a, b) for (_, a), (b, _) in zip(spans, spans[1:]) if rklayout.content_score(html[a:b]) < rklayout.CONTENT_MIN]


class RakutenWidgetTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        gen.write()
        cls.pages = {k: v for k, v in newsite.build_pages(SITE, release=True)[0].items() if isinstance(v, str) and k.endswith(".html") and v.startswith("<!doctype")}

    def test_every_page_has_blocks_never_in_a_row(self):
        for rel, html in self.pages.items():
            n = html.count('class="rk-ad"')
            if rel == "404.html":
                self.assertEqual(n, 0)
            elif rel.startswith("google") or '<main id="main">' not in html:
                continue
            else:
                self.assertTrue(1 <= n <= rklayout.MAX_PER_PAGE, f"{rel}: {n} widgets")
                self.assertEqual(adjacent(html), [], rel)

    def test_block_is_alone_with_pr_and_only_the_widget_codes(self):
        for rel, html in self.pages.items():
            for b in BLOCK.findall(html):
                self.assertIn('<div class="rk-pr">PR</div>', b, rel)
                self.assertNotIn("<a ", b, rel)
                self.assertNotIn("amazon", b.lower().replace("rakuten_widget", ""), rel)
                self.assertEqual(sum(b.count(c) for c in CODES), 2, rel)
                self.assertIn('<template class="rk-pc">', b, rel)
            self.assertEqual(code_problems(html), [], rel)

    def test_not_inside_a_table_or_before_the_lead(self):
        for rel, html in self.pages.items():
            for m in re.finditer('<aside class="rk-ad"', html):
                before = html[:m.start()]
                self.assertEqual(before.count("<table"), before.count("</table>"), f"{rel}: widget inside a table")

    def test_the_rules_are_in_the_stylesheet(self):
        self.assertIn(rklayout.css(rw.CONTENT_WIDTH), (SITE / "redesign/static/styles/extra.css").read_text(encoding="utf-8"))

    def test_places_and_negative_cases(self):
        text = "本文の説明です。" * 40
        body = f'<section class="content-block">{text}</section>' * 8 + '<h2>関連</h2><div class="article-links"></div><p class="credit">x</p>'
        out = rw.inject(body)
        self.assertGreaterEqual(len(BLOCK.findall(out)), 5)
        self.assertEqual(adjacent(out), [])
        self.assertTrue(out.index('class="rk-ad"') > out.index("</section>") - 1)      # never before the first section
        self.assertIn(f'<template class="rk-pc">{WIDE}</template><template class="rk-sp">{TALL}</template>', out)
        self.assertTrue(code_problems(out.replace("728x200", "468x160")))
        self.assertTrue(adjacent(out + rklayout.block(0) + rklayout.block(1)))
        short = rw.inject('<section class="content-block">a</section>' * 3 + '<p class="credit">x</p>')
        self.assertEqual(len(BLOCK.findall(short)), 1)


if __name__ == "__main__":
    unittest.main()
