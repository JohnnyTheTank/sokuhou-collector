"""The share cards are drawn once per run, however many pages the site has.

2026-12-08: the card cache was limited to 1,024 and one render drew 1,037 cards.  A build asks for the cards in the same order every time, so a cache that is
one card too small hits nothing: each render drew everything again (140 of 154 seconds) and the deploy's unit tests no longer finished in 50 minutes.
"""
import functools
import unittest

from sites.yorokobu import ogimage

CACHED = (ogimage.card, ogimage.chart_card, ogimage.persona_card)


def hits_of_a_second_pass(maxsize, keys):
    """How many hits a second pass over `keys` different cards gets from a cache of `maxsize`, in the order a build uses."""
    draw = functools.lru_cache(maxsize=maxsize)(lambda n: n)
    for n in list(range(keys)) * 2:
        draw(n)
    return draw.cache_info().hits


class CardCacheTest(unittest.TestCase):
    def test_a_cache_one_card_too_small_hits_nothing(self):
        self.assertEqual(hits_of_a_second_pass(1024, 1025), 0)          # the fault: not "a few less", none
        self.assertEqual(hits_of_a_second_pass(None, 1025), 1025)

    def test_the_card_caches_have_no_size_limit(self):
        for f in CACHED:
            self.assertIsNone(f.cache_info().maxsize, f"{f.__name__}: the number of pages only grows, so any limit is passed one day")

    @unittest.skipUnless(ogimage.available(), "Pillow or a Japanese font is missing")
    def test_the_same_card_is_drawn_once(self):
        before = ogimage.card.cache_info()
        first = ogimage.card(title="キャッシュの確認", tag="テスト", site="テスト")
        second = ogimage.card(title="キャッシュの確認", tag="テスト", site="テスト")
        after = ogimage.card.cache_info()
        self.assertIs(first, second)
        self.assertGreaterEqual(after.hits - before.hits, 1)


if __name__ == "__main__":
    unittest.main()
