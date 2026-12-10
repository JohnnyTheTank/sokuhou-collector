import unittest
from datetime import date

from sites.minna import build
from sites.minna.build import season_set_link
from tests.test_minna_hubs import CFG

SET = {"slug": "oseibo-reijo-wa", "season": {"from": "11-01", "to": "12-31"}}


class SeasonSetLinkTest(unittest.TestCase):
    def test_in_season_the_top_page_links_to_the_set(self):
        self.assertIn('href="/series/oseibo-reijo-wa/"', season_set_link([SET], date(2026, 12, 7)))

    def test_no_link_out_of_season_or_without_the_set(self):
        self.assertEqual(season_set_link([SET], date(2027, 3, 1)), "")
        self.assertEqual(season_set_link([], date(2026, 12, 7)), "")


class HomeLinksMonthPage(unittest.TestCase):
    def test_the_top_page_links_to_the_month_page(self):
        items, series = build.load_data()
        self.assertIn('href="/month/"', build.index_page(CFG, True, items, series, date(2026, 12, 10)))



if __name__ == "__main__":
    unittest.main()
