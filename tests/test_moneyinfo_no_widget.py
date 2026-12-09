"""kurashi-no-money.com carries no Rakuten motion widget (owner 2026-12-09)."""
import re
import unittest
from pathlib import Path

SITE = Path(__file__).resolve().parents[1] / "sites" / "moneyinfo"
MARKS = re.compile(r"widgetplace\.add|rakuten_affiliateId|xml\.affiliate\.rakuten\.co\.jp|rakuten_design")


def with_widget(texts):
    return [name for name, text in texts if MARKS.search(text)]


class MoneyinfoNoWidgetTest(unittest.TestCase):
    def test_no_source_adds_a_widget(self):
        files = [p for p in SITE.rglob("*") if p.suffix in (".py", ".html", ".js")]
        self.assertTrue(files)
        self.assertEqual([], with_widget((str(p), p.read_text(encoding="utf-8", errors="ignore")) for p in files))

    def test_the_old_build_line_is_found(self):
        self.assertEqual(["build.py"], with_widget([("build.py", "widgetplace.add_to_folder(out)")]))


if __name__ == "__main__":
    unittest.main()
