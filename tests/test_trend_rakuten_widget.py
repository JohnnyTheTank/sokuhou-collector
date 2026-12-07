"""trend: 楽天モーションウィジェットを、トップ・カテゴリ・記事の全ページに共通テンプレートで入れる(オーナー指示 2026-11-22)。
本文内は PC=横長・スマホ=縦長、連続させない、見出しは PR だけ・法務ページには入れない・楽天の部品は単独のブロック(他モールのリンクを混ぜない)・商品情報を出力に保存しない。
検査の関数に、決まりを破った形を渡して「検出できること」(負例)も確かめる。"""
from __future__ import annotations

import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "sites" / "trend"))
import rakuten_widget as rw  # noqa: E402
from sokuhou import rklayout  # noqa: E402
from sokuhou.rakutenwidget import CODES, TALL, WIDE  # noqa: E402
from tests.test_rakutenwidget import code_problems

BLOCK_RE = re.compile(r'<aside class="rk-ad".*?</aside>', re.S)


def widget_problems(rel: str, t: str) -> list[str]:
    out = []
    blocks = BLOCK_RE.findall(t)
    if len(blocks) > rw.MAX_PER_PAGE:
        out.append(f"{rel}: ウィジェットが{len(blocks)}個(最大{rw.MAX_PER_PAGE})")
    spans = [m.span() for m in BLOCK_RE.finditer(t)]
    if any(rklayout.content_score(t[a:b]) < rklayout.CONTENT_MIN for (_, a), (b, _) in zip(spans, spans[1:])):
        out.append(f"{rel}: ウィジェットが続けて並んでいる")
    for b in blocks:
        if '<div class="rk-pr">PR</div>' not in b:
            out.append(f"{rel}: ウィジェットの真上に『PR』が無い")
        if re.search(r"amazon|yahoo|a8\.net|valuecommerce|accesstrade", re.sub(r"<script.*?</script>", "", b, flags=re.S), re.I):
            out.append(f"{rel}: 楽天の部品に他モールのリンクが混ざっている")
        if re.search(r"position:\s*(fixed|sticky)|popup|modal", b, re.I):
            out.append(f"{rel}: 固定・ポップアップの表示がある")
    if code_problems(t) or any(sum(b.count(c) for c in CODES) != 2 or b.count("<script") != 5 for b in blocks):
        out.append(f"{rel}: 取得したコードのままでない")
    return out


TEXT = "本文の説明です。" * 40
ARTICLE = ('<main class="wrap"><h1>題</h1><p class="answer">答え</p><h2>3行まとめ</h2><p>' + TEXT + "</p>" + "".join(f"<h2>節{i}</h2><p>{TEXT}</p>" for i in range(6))
           + '<h2>関連するページ</h2><ul></ul><p class="credit">出典</p></main><footer></footer>')


class WidgetTemplate(unittest.TestCase):
    def test_article_gets_many_never_in_a_row(self):
        t = rw.add("x/index.html", ARTICLE)
        self.assertGreaterEqual(t.count('class="rk-ad"'), 5)
        self.assertEqual(widget_problems("x", t), [])
        self.assertLess(t.index('class="rk-ad"'), t.index("<h2>3行まとめ</h2>"))                 # right after the lead
        self.assertIn(f'<template class="rk-pc">{WIDE}</template><template class="rk-sp">{TALL}</template>', t)
        self.assertEqual(t.count('class="rk-rail"'), 1)

    def test_short_article_gets_fewer(self):
        t = rw.add("x/index.html", '<main class="wrap"><h1>題</h1><h2>a</h2><p>x</p><h2>関連するページ</h2><ul></ul></main>')
        self.assertEqual(t.count('class="rk-ad"'), 1)

    def test_idempotent(self):
        once = rw.add("x/index.html", ARTICLE)
        self.assertEqual(rw.add("x/index.html", once), once)

    def test_negative_cases_are_detected(self):
        ok = rw.add("x/index.html", ARTICLE)
        self.assertTrue(widget_problems("x", ok + rklayout.block(0) * 9))
        self.assertTrue(widget_problems("x", ok.replace("</main>", rklayout.block(0) + rklayout.block(1) + "</main>")))      # two in a row
        self.assertTrue(widget_problems("x", ok.replace('<div class="rk-pr">PR</div>', "")))
        self.assertTrue(widget_problems("x", ok.replace('<div class="rk-pr">', '<a href="https://www.amazon.co.jp/">a</a><div class="rk-pr">')))
        self.assertTrue(widget_problems("x", ok.replace('class="rk-ad"', 'class="rk-ad" style="position:fixed;bottom:0"')))
        self.assertTrue(widget_problems("x", ok.replace("728x200", "468x160")))      # a resized code is caught


class HomeRail(unittest.TestCase):
    HOME = ('<html><body><main><div class="hero"><img src="a.png"></div><section class="block wrap">' + TEXT + '</section><section class="block wrap">'
            + TEXT + "</section></main><footer></footer></body></html>")

    def test_the_side_column_starts_under_the_top_picture(self):
        t = rw.add("index.html", self.HOME)
        self.assertEqual(t.count('class="rk-rail"'), 1)
        self.assertEqual(home_rail_problems(t), [])
        self.assertLess(t.index('class="rk-rail"'), t.index("</main>"))
        self.assertTrue(home_rail_problems(rklayout.insert(self.HOME, rw._slots("index.html", self.HOME), rw.HOME_WIDTH)))      # fixed over the picture

    def test_without_the_picture_there_is_no_side_column(self):
        t = rw.add("index.html", self.HOME.replace('class="hero"', 'class="top"'))
        self.assertEqual(t.count('class="rk-rail"'), 0)
        self.assertGreaterEqual(t.count('class="rk-ad"'), 1)


def home_rail_problems(t: str) -> list:
    hero, rail = t.find('<div class="hero'), t.find('class="rk-rail"')
    if rail < 0:
        return []
    flow = t.find('<div class="rk-flow"><div class="rk-track">')
    return [] if 0 <= hero < flow < rail and t.find("</div>", hero) < flow else ["the side column can lie over the top picture"]


class RealBuild(unittest.TestCase):
    def test_pages(self):
        with tempfile.TemporaryDirectory() as d:
            subprocess.run([sys.executable, str(ROOT / "sites" / "trend" / "build.py"), "--release", "--out", d], check=True, capture_output=True, cwd=ROOT)
            out = Path(d)
            for rel in ("index.html", "cat/bousai/index.html", "bousai-light/index.html"):
                t = (out / rel).read_text(encoding="utf-8")
                self.assertGreaterEqual(t.count('class="rk-ad"'), 1, rel)
                self.assertEqual(widget_problems(rel, t), [], rel)
            home = (out / "index.html").read_text(encoding="utf-8")
            self.assertEqual((home.count('class="rk-rail"'), home_rail_problems(home)), (1, []))
            for rel in ("about/index.html", "privacy/index.html", "contact/index.html", "404.html"):
                self.assertNotIn('class="rk-ad"', (out / rel).read_text(encoding="utf-8"), rel)
            for f in out.rglob("index.html"):
                self.assertEqual(widget_problems(str(f), f.read_text(encoding="utf-8")), [], str(f))


if __name__ == "__main__":
    unittest.main()
