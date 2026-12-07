"""みんなのイラスト: 楽天モーションウィジェット(2026-11-22。置き方は 2026-12-07 夕のオーナー指示)。
本文内は PC=横長・狭い画面=縦長、連続させない、見出しは PR だけ、幅の広い PC は左に追従の縦長。コードは発行されたまま。"""
import re
import unittest
from pathlib import Path

from sites.minna import rakutenwidget as rw
from sokuhou.rakutenwidget import TALL, TALL_RANKING, WIDE, WIDE_RANKING
from tests.test_rakutenwidget import code_problems

TEXT = "ほんぶんの文章です。" * 20
ILLUST = """<nav class="crumbs">x</nav>
<div class="illust"><div class="pic"><img src="a.webp" alt="a"></div><div class="info"><h1>T</h1><p class="lead">L</p>
<p class="dl"><a class="btn" href="/files/a.png" download>PNG</a></p>
<details class="embed"><textarea>&lt;a&gt;</textarea></details>
<aside class="licence-box">free</aside></div></div>
<nav class="prevnext">p</nav>
""" + "".join(f"<section><h2>{i}</h2><p>{TEXT}</p></section>" for i in range(1, 7)) + f"""
<section><h2>related</h2><p>{TEXT}</p></section>
<div class="share">s</div>
<script type="application/ld+json">{{"a":1}}</script>"""


def page(inner):
    return f'<!doctype html><html><body><main class="wrap">{inner}</main><footer>f</footer></body></html>'


def places(html):
    return len(re.findall(r'<aside class="rk-ad"', html))


def too_few(html, minimum=5):
    """True when a page carries fewer than `minimum` places in its text (the side column is not counted)."""
    return places(html) < minimum


def adjacent(html):
    """The pairs of places with too little to read between them."""
    spans = [m.span() for m in re.finditer(r'<aside class="rk-ad".*?</aside>', html, re.S)]
    return [(a, b) for (_, a), (b, _) in zip(spans, spans[1:]) if rw.content_score(html[a:b]) < rw.CONTENT_MIN]


class Widget(unittest.TestCase):
    def test_many_places_outside_every_block_and_never_in_a_row(self):
        out = rw.add_widgets(page(ILLUST))
        n = places(out)
        self.assertGreaterEqual(n, 5)                                       # owner 2026-12-07: five or more on a page
        self.assertEqual(adjacent(out), [])                                 # owner 2026-12-07: never one right under another
        self.assertEqual(code_problems(out), [])
        self.assertEqual(out.count('<p class="rk-pr">PR</p>'), n + 1)       # the label is "PR" and nothing else (the side column too)
        self.assertNotIn("楽天市場", out)
        illust = re.search(r'<div class="illust">.*?</div></div>\n', out, re.S).group(0)
        self.assertNotIn("rk-ad", illust)
        self.assertLess(out.index("rk-ad"), out.index('class="prevnext"'))
        self.assertLess(out.rindex('class="rk-ad"'), out.index('class="share"'))

    def test_the_wide_one_for_a_wide_screen_the_tall_one_for_a_phone_and_only_one_is_loaded(self):
        for n, (wide, tall) in enumerate(((WIDE, TALL), (WIDE, TALL), (WIDE_RANKING, TALL_RANKING))):
            b = rw.widget_block(n)
            self.assertIn(f'<template class="rk-pc">{wide}</template>', b)
            self.assertIn(f'<template class="rk-sp">{tall}</template>', b)
            self.assertEqual(code_problems(b), [])                           # the obtained code, character for character
            outside = re.sub(r"<template.*?</template>", "", b, flags=re.S)
            self.assertNotIn("rakuten", outside)                             # nothing of the widget loads outside a <template>
            self.assertIn("(min-width:780px)", outside)
        self.assertTrue(code_problems(rw.widget_block(0).replace("728x200", "468x160")))

    def test_the_side_column_only_on_a_wide_screen(self):
        out = rw.add_widgets(page(ILLUST))
        self.assertEqual(out.count('class="rk-rail"'), 1)
        self.assertLess(out.index('class="rk-rail"'), out.index("</body>"))
        self.assertGreater(out.index('class="rk-rail"'), out.index("</main>"))
        self.assertIn(f"<template>{TALL}</template>", out)
        css = (Path(__file__).resolve().parents[1] / "sites/minna/assets/style.css").read_text(encoding="utf-8")
        self.assertIn(".rk-rail { display: none; }", css)
        self.assertIn("@media (min-width: 1530px) and (min-height: 720px) { .rk-rail", css)
        self.assertEqual(rw.RAIL_MEDIA.replace(":", ": "), "(min-width: 1530px) and (min-height: 720px)")

    def test_a_short_page_gets_fewer_never_a_row_of_them(self):
        out = rw.add_widgets(page('<h1>t</h1><p class="lead">l</p><ul><li>a</li></ul><nav class="pager">p</nav>'))
        self.assertEqual(places(out), 1)
        self.assertLess(out.index("rk-ad"), out.index("<ul>"))
        tiny = rw.add_widgets(page(f'<h1>t</h1><p class="lead">l</p><p>a</p><p>b</p><p>c</p><section><p>{TEXT}</p></section>'))
        self.assertEqual(adjacent(tiny), [])
        self.assertEqual(places(tiny), 2)

    def test_negative_four_places_and_two_in_a_row_are_found(self):
        out = rw.add_widgets(page(ILLUST))
        four = out
        for _ in range(places(out) - 4):                                     # cut it down to four on purpose
            four = re.sub(r'<aside class="rk-ad".*?</aside>\n', "", four, count=1, flags=re.S)
        self.assertTrue(too_few(four))
        self.assertFalse(too_few(out))
        self.assertTrue(adjacent(page(rw.widget_block(0) + "<p>タッチ</p>" + rw.widget_block(1))))

    def test_a_long_grid_is_cut_so_a_list_page_gets_five_or_more(self):
        li = "".join(f'<li><img src="{i}.webp" alt=""><a href="/{i}/">x{i}</a></li>' for i in range(24))
        out = rw.add_widgets(page('<nav>c</nav><h1>t</h1><p class="lead">l</p><ul class="illust-grid">' + li + "</ul>"))
        self.assertGreaterEqual(places(out), 5)
        self.assertEqual(adjacent(out), [])
        self.assertEqual(out.count("<li>"), 24)                              # no item lost or doubled
        self.assertEqual(out.count("<ul"), out.count("</ul>"))
        self.assertNotIn("rk-split", out)
        short = rw.add_widgets(page('<h1>t</h1><p class="lead">l</p><ul class="illust-grid"><li>a</li><li>b</li></ul>'))
        self.assertEqual(short.count("<ul"), 1)                              # a short grid is not cut

    def test_idempotent_and_skips_pages_without_main(self):
        once = rw.add_widgets(page(ILLUST))
        self.assertEqual(rw.add_widgets(once), once)
        self.assertEqual(rw.add_widgets("<html><body>x</body></html>"), "<html><body>x</body></html>")

    def test_add_to_pages_skips_404_and_non_html(self):
        pages = {"index.html": page(ILLUST), "404.html": page(ILLUST), "a.png": b"x", "sitemap.xml": "<x/>"}
        self.assertEqual(rw.add_to_pages(pages), 1)
        self.assertNotIn("rk-ad", pages["404.html"])

    def test_inline_script_text_does_not_confuse_the_block_finder(self):
        out = rw.add_widgets(page('<h1>t</h1><script>var a="</div><section>";</script><section><h2>x</h2></section><section><h2>y</h2></section>'))
        self.assertGreaterEqual(places(out), 1)


if __name__ == "__main__":
    unittest.main()
