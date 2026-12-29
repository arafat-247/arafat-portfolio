import json
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import author_pages as pages


class AuthorPagesTests(unittest.TestCase):
    def render(self, kind):
        authors = [{"name": "Other reporter"}]
        if kind == "byline":
            authors.append(pages.PROFILE.copy())
        data = {"@type": "Article", "author": authors}
        source = ('<title>Test</title><meta name="description" content="Example">'
                  f'<link rel="canonical" href="{pages.BASE}/stories/test/">'
                  + pages.schema(data) +
                  '<div class="byline"><picture></picture><div>Other reporter and Arafat Rahaman'
                  '<span class="meta">Date</span></div></div>')
        record = {"credit_type": kind, "local_url": "stories/test/"}
        result = pages.credit_story(source, record)
        pages.check_story(result, record)
        return result, record

    def test_coauthors_and_visible_link(self):
        result, record = self.render("byline")
        self.assertIn("Other reporter and " + pages.LINK, result)
        self.assertEqual(result, pages.credit_story(result, record))

    def test_contributions_are_not_authorship(self):
        result, _ = self.render("contribution")
        data = json.loads(pages.seo.JSON_LD.search(result)[2])
        self.assertEqual(data["author"], [{"name": "Other reporter"}])
        self.assertEqual(data["contributor"]["@id"], pages.PERSON)
        self.assertNotIn('rel="author"', result)

    def test_canonical_and_indexing_guards(self):
        source, record = self.render("byline")
        for broken in (source.replace("/stories/test/", "/bad/"),
                       '<meta name="robots" content="noindex">' + source,
                       source.replace(pages.LINK, pages.NAME)):
            with self.assertRaises(ValueError):
                pages.check_story(broken, record)
