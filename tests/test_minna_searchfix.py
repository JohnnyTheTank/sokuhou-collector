"""みんなのイラスト: fixes made from Search Console (2026-12-09): the print PDFs are kept out of search results, and the birth-flower set shows more December flowers."""
import re
import unittest

from sokuhou.sitekit import HTACCESS
from sites.minna import build, redirects
from tests.test_minna_sitecache import shared_site


def pdfs_are_noindex(htaccess: str) -> bool:
    return bool(re.search(r'<FilesMatch "\\.pdf\$">\s*Header set X-Robots-Tag "noindex"\s*</FilesMatch>', htaccess))


class PdfsOutOfSearch(unittest.TestCase):
    def test_the_built_htaccess_marks_pdfs_noindex_and_robots_lets_google_read_it(self):
        out, files = shared_site()
        self.assertTrue(pdfs_are_noindex((out / ".htaccess").read_text(encoding="utf-8")))
        self.assertNotRegex((out / "robots.txt").read_text(encoding="utf-8"), r"Disallow:\s*/files")

    def test_the_check_notices_a_file_without_the_rule(self):
        self.assertFalse(pdfs_are_noindex(HTACCESS))
        self.assertFalse(pdfs_are_noindex(redirects.PDF_NOINDEX.replace("pdf", "png")))

    def test_html_pages_are_not_caught_by_the_rule(self):
        self.assertNotIn("html", redirects.PDF_NOINDEX)


class SetPicks(unittest.TestCase):
    def test_every_picked_picture_is_on_the_set_page_and_the_two_flower_sets_link_each_other(self):
        out, _ = shared_site()
        for slug, (heading, _note, ids, more) in build.SET_PICKS.items():
            html = (out / "series" / slug / "index.html").read_text(encoding="utf-8")
            self.assertIn(heading, html)
            for i in ids:
                self.assertIn(f'href="/illust/{i}/"', html, i)
            self.assertIn(f'href="/series/{more}/"', html)
            self.assertIn(f'href="/series/{slug}/"', (out / "series" / more / "index.html").read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
