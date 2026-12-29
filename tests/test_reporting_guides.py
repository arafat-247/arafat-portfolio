import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import reporting_guides as guides
import seo_postprocess as seo


class GuideTests(unittest.TestCase):
    def test_curated_topics_require_a_matching_byline(self):
        for guide in guides.GUIDES:
            record = {"id": guide["ids"][0], "credit_type": "byline"}
            self.assertTrue(seo.topic_matches(record, guide))
            self.assertFalse(seo.topic_matches(dict(record, credit_type="contributor"), guide))
            self.assertFalse(seo.topic_matches(dict(record, id="other"), guide))

    def test_context_is_outside_article_and_missing_guides_are_omitted(self):
        with TemporaryDirectory() as tmp:
            dist = Path(tmp)
            for section in ("about", "reporting", "education", "all-work", "stories/example", "data"):
                (dist / section).mkdir(parents=True)
                (dist / section / "index.html").write_text(
                    '<head></head><main id="main"><header></header><article>Original</article>'
                    '<section class="portfolio-related"></section></main>')
            guide = guides.GUIDES[0]
            record = {"id": guide["ids"][0], "credit_type": "byline", "title": "Example",
                      "local_url": "stories/example/"}
            (dist / "data/index.json").write_text(json.dumps({"articles": [record]}))
            with patch.object(seo, "DIST", dist), patch.object(seo, "TOPICS", guides.GUIDES):
                count, urls = seo.build_topic_hubs()
                self.assertEqual(count, 1)
                self.assertEqual(urls, [seo.SITE_BASE + "/" + guide["slug"] + "/"])
            guides.apply(dist)
            guides.apply(dist)
            page = (dist / "stories/example/index.html").read_text()
            self.assertIn('<article>Original</article><aside', page)
            self.assertEqual(page.count('<aside'), 1)
            self.assertIn(f'href="/{guide["slug"]}/"', page)
            self.assertNotIn(guides.GUIDES[1]["slug"], (dist / "about/index.html").read_text())
