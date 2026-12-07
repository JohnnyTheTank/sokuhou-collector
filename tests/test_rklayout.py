"""楽天の枠の置き方の共通部品(sokuhou/rklayout.py。オーナー指示 2026-12-07)。連続させない・箱や表の中に入れない・PR だけ・出さない型は読み込まない。"""
import re
import unittest

from sokuhou import rklayout
from sokuhou.rakutenwidget import TALL, WIDE
from tests.test_rakutenwidget import code_problems

TEXT = "本文の説明です。" * 40


def at(t, marker):
    return t.index(marker)


class Place(unittest.TestCase):
    def test_never_inside_a_box_list_or_table(self):
        for opening, closing in (('<aside class="pr-box">', "</aside>"), ('<div class="card">', "</div>"), ('<div class="notice">', "</div>"), ('<div class="stats-grid">', "</div>"),
                                 ("<table><tr><td>", "</td></tr></table>"), ("<ul><li>", "</li></ul>"), ("<details>", "</details>")):
            t = f'<main><div class="wrap">{opening}<h2>x</h2>{closing}<h2>y</h2></div></main>'
            self.assertFalse(rklayout.open_ground(t, at(t, "<h2>x")), opening)
            self.assertTrue(rklayout.open_ground(t, at(t, "<h2>y")), opening)
        script = '<main><script>var a="<div class=card>";</script><h2>x</h2></main>'
        self.assertTrue(rklayout.open_ground(script, at(script, "<h2>")))

    def test_spaced_drops_a_place_with_too_little_before_it_and_keeps_the_cap(self):
        t = "<main><h2>a</h2><p>x</p><h2>b</h2><p>" + TEXT + "</p><h2>c</h2></main>"
        self.assertEqual(rklayout.spaced(t, [at(t, "<h2>a"), at(t, "<h2>b"), at(t, "<h2>c")]), [at(t, "<h2>a"), at(t, "<h2>c")])
        many = "<main>" + "".join(f"<h2>{i}</h2><p>{TEXT}</p>" for i in range(20)) + "</main>"
        got = rklayout.spaced(many, [m.start() for m in re.finditer("<h2>", many)])
        self.assertEqual(len(got), rklayout.MAX_PER_PAGE)

    def test_insert_writes_pr_only_both_codes_unloaded_and_one_side_column(self):
        t = "<html><body><main><h2>a</h2><p>" + TEXT + "</p><h2>b</h2></main></body></html>"
        out = rklayout.insert(t, [at(t, "<h2>a"), at(t, "<h2>b")], 960)
        self.assertEqual(out.count('<div class="rk-pr">PR</div>'), 3)
        self.assertEqual(out.count('class="rk-ad"'), 2)
        self.assertEqual(out.count('class="rk-rail"'), 1)
        self.assertEqual(code_problems(out), [])
        self.assertIn(f'<template class="rk-pc">{WIDE}</template><template class="rk-sp">{TALL}</template>', out)
        self.assertNotIn("rakuten", re.sub(r"<template.*?</template>", "", out, flags=re.S))
        self.assertIn("(min-width:1410px) and (min-height:720px)", out)
        self.assertNotIn("楽天市場", out)
        self.assertEqual(rklayout.insert(out, [0], 960), out)
        self.assertTrue(code_problems(out.replace("728x200", "468x160")))


if __name__ == "__main__":
    unittest.main()
