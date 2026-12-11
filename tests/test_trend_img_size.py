import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from sites.trend import hooks  # noqa: E402


def size_of(path):
    return {"/assets/img/a.webp": (1280, 720)}.get(path)


class ImgSizeTest(unittest.TestCase):
    def test_height_follows_declared_width(self):
        out = hooks.add_img_height('<img src="/assets/img/a.webp" width="640" alt="x">', size_of)
        self.assertEqual(out, '<img src="/assets/img/a.webp" width="640" height="360" alt="x">')

    def test_no_width_gets_both(self):
        out = hooks.add_img_height('<img src="/assets/img/a.webp" alt="x">', size_of)
        self.assertEqual(out, '<img src="/assets/img/a.webp" width="1280" height="720" alt="x">')

    def test_ad_tags_and_unknown_files_are_untouched(self):
        for tag in ('<img src="//ad.jp.ap.valuecommerce.com/servlet/gifbanner?sid=1&pid=2" height="1" width="0" border="0">',
                    '<img border="0" width="1" height="1" src="https://www12.a8.net/0.gif?a8mat=x" alt="">',
                    '<img src="https://example.com/a.png" width="100">',
                    '<img src="/assets/img/missing.webp" width="100">'):
            self.assertEqual(hooks.add_img_height(tag, size_of), tag)


if __name__ == "__main__":
    unittest.main()
