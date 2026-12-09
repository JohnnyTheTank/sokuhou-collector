"""shiken-nittei.com: the deep page of each qualification (/shikaku/<slug>/, owner 2026-12-09).

Every file renewal/template/shikaku/<slug>.json becomes a page with the same sections in the same order; the list, the top page, the sitemap and the links between
the pages are made from the files.  The machinery is checked with files the test makes itself (the real pages come later, one at a time, from the writing relay);
the rules about the writing (not thin, no percentages of someone else's statistics) are checked on the real files.  Each check has a case that must fail.
"""
from __future__ import annotations

import importlib.util
import json
import os
import re
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SITE = ROOT / "sites" / "shiken"
TEMPLATE = SITE / "renewal" / "template"
REAL = {p.stem: json.loads(p.read_text(encoding="utf-8")) for p in sorted((TEMPLATE / "shikaku").glob("*.json"))}
KEYS = ["schedule", "eligibility", "cost", "difficulty", "study", "venue", "work", "related", "action"]
MIN_TEXT = 2500      # characters of the page's own writing: a thinner page is not published


def _load(path: Path, name: str):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


BUILD = _load(SITE / "build.py", "shiken_build_s")


def sample(slug: str, field: str, ads: dict, published: str, related=()) -> dict:
    return {"slug": slug, "name": f"見本{slug}", "field": field, "type": "国家資格", "published": published, "checked": published,
            "title": f"見本{slug}の試験と費用と仕事", "h1": f"見本{slug}の試験と仕事", "answer": "試験は年に1回です。",
            "description": f"見本{slug}の試験の日程、受験できる人、費用、勉強の進め方、会場、仕事への生かし方をまとめた見本のページです。",
            "facts": [["試験", "年1回"]], "sections": {k: {"html": f"<p>{k}の本文です。</p>"} for k in KEYS},
            "faq": [["一つ目の質問ですか?", "はい。"], ["二つ目の質問ですか?", "はい。"], ["三つ目の質問ですか?", "はい。"]],
            "ads": ads, "relatedPages": list(related)}


SAMPLES = {d["slug"]: d for d in (
    sample("alpha", "不動産・建築", {"study": "kantei", "travel": {"lead": "会場が少ない試験です。"}, "job": {"lead": "働き方を見直す方へ。"}}, "2026-12-09", ["beta"]),
    sample("beta", "食・調理", {"study": "chourishi"}, "2026-12-08"),
)}


def own_text(d: dict) -> str:
    parts = [d["answer"]] + [v for pair in d["facts"] for v in pair] + [s["html"] for s in d["sections"].values()] + [v for pair in d["faq"] for v in pair]
    return re.sub(r"\s+", "", re.sub(r"<[^>]+>", "", "".join(parts)))


def survey_figures(text: str) -> list[str]:
    """Pass rates and other percentages of someone else's statistics are not quoted (owner 2026-11-17): trends in words only."""
    return re.findall(r"[0-9０-９]+(?:[.．][0-9０-９]+)?\s*[%％]", text)


class Shikaku(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.out = Path(cls.tmp.name) / "site"
        files = Path(cls.tmp.name) / "files"
        files.mkdir()
        for slug, d in SAMPLES.items():
            (files / f"{slug}.json").write_text(json.dumps(d, ensure_ascii=False), encoding="utf-8")
        registry = json.loads((TEMPLATE / "schedule" / "registry.json").read_text(encoding="utf-8"))
        day = max([m["checkedAt"] for m in registry["meta"].values()] + [r["checkedAt"] for r in registry["rows"]] + ["2026-12-09"])
        old = os.environ.get("SHIKEN_SHIKAKU_DIR")
        os.environ["SHIKEN_SHIKAKU_DIR"] = str(files)
        try:
            BUILD.make_site(cls.out, day)
        finally:
            os.environ.pop("SHIKEN_SHIKAKU_DIR") if old is None else os.environ.__setitem__("SHIKEN_SHIKAKU_DIR", old)
        cls.pages = {p.relative_to(cls.out).as_posix(): p.read_text(encoding="utf-8") for p in cls.out.rglob("*.html")}

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def page(self, slug: str) -> str:
        return self.pages[f"shikaku/{slug}/index.html"]

    def test_each_file_has_its_page_with_the_sections_in_order(self):
        for slug, d in SAMPLES.items():
            ids = re.findall(r'<section class="ed-section legacy-section" id="([a-z]+)"', self.page(slug))
            self.assertEqual(ids, KEYS, slug)
            self.assertIn('"@type":"FAQPage"', self.page(slug), slug)
            self.assertIn('"datePublished":"' + d["published"] + '"', self.page(slug), slug)

    def test_the_list_the_top_page_and_the_sitemap_reach_every_page(self):
        hub, top = self.pages["shikaku/index.html"], self.pages["index.html"]
        sitemap = (self.out / "sitemap.xml").read_text(encoding="utf-8")
        for slug in SAMPLES:
            self.assertIn(f'href="/shikaku/{slug}/"', hub, slug)
            self.assertIn(f'href="/shikaku/{slug}/"', top, slug)
            self.assertIn(f"<loc>https://shiken-nittei.com/shikaku/{slug}/</loc>", sitemap, slug)
        for rel in ("index.html", "schedule/index.html", "yomimono/index.html"):
            self.assertIn('href="/shikaku/"', self.pages[rel], rel)

    def test_related_qualification_pages_link_both_ways(self):
        self.assertIn('href="/shikaku/beta/"', self.page("alpha"))
        self.assertIn('href="/shikaku/alpha/"', self.page("beta"))      # only alpha's file names the other

    def test_the_advertisements_are_marked_and_are_the_issued_codes(self):
        from sokuhou import adcodes, rakutenlinks
        for slug, d in SAMPLES.items():
            h = self.page(slug)
            self.assertIn("【PR】", h, slug)
            self.assertIn("このページには広告（PR）が含まれます", h, slug)
            self.assertEqual(adcodes.problems(h), [], slug)
            self.assertEqual(rakutenlinks.problems(h), [], slug)
            self.assertIn("tag=amazonmacs-22", h, slug)
            self.assertEqual("楽天トラベルで試験会場の近くの宿を探す" in h, "travel" in d["ads"], slug)
            # the job ad waits for the owner to register its code: until then neither its heading nor its link is shown
            self.assertNotIn('id="job-', h, slug)
        # negative case: an A8 link that is not in the ledger is refused
        fake = '<a href="https://px.a8.net/svt/ejp?a8mat=' + "NOTREGISTERED" + '" rel="nofollow">x</a>'
        self.assertTrue(adcodes.problems(self.page("alpha") + fake))

    def test_a_file_that_lacks_a_section_is_refused(self):
        bad = dict(SAMPLES["alpha"])
        bad["sections"] = {k: v for k, v in bad["sections"].items() if k != "work"}
        script = ("import {problemsOf} from './scripts/shikaku-pages.mjs';"
                  f"console.log(JSON.stringify(problemsOf('alpha',{json.dumps(bad)})))")
        r = subprocess.run([BUILD.find_node(), "--input-type=module", "-e", script], cwd=str(TEMPLATE), capture_output=True, text=True, encoding="utf-8")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn('section \\"work\\" is missing', r.stdout)

    def test_the_real_pages_are_not_thin_and_quote_no_percentages(self):
        for slug, d in REAL.items():
            self.assertGreaterEqual(len(own_text(d)), MIN_TEXT, slug)
            self.assertEqual(survey_figures(own_text(d)), [], slug)
        self.assertTrue(survey_figures("合格率は16.2％でした"))      # negative cases
        self.assertLess(len(own_text(SAMPLES["alpha"])), MIN_TEXT)


if __name__ == "__main__":
    unittest.main()
