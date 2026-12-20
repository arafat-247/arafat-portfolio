import json, os, subprocess, sys, tempfile, unittest, shutil
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

class CaseStudyDrafts(unittest.TestCase):
    def test_drafts_are_never_published(self):
        p = os.path.join(ROOT, 'content', 'case-study-drafts.json')
        if not os.path.exists(p):
            self.skipTest('no drafts yet')
        drafts = json.load(open(p, encoding='utf-8')).get('drafts', [])
        live = json.load(open(os.path.join(ROOT, 'content', 'case-studies.json'), encoding='utf-8'))
        live_slugs = {c['slug'] for c in live.get('case_studies', live if isinstance(live, list) else [])}
        for d in drafts:
            self.assertEqual(d.get('status'), 'draft')
            self.assertNotIn(d['slug'], live_slugs)

    def test_promote_refuses_unwritten_draft(self):
        p = os.path.join(ROOT, 'content', 'case-study-drafts.json')
        if not os.path.exists(p):
            self.skipTest('no drafts yet')
        drafts = [d for d in json.load(open(p, encoding='utf-8')).get('drafts', []) if d.get('needs')]
        if not drafts:
            self.skipTest('no unwritten drafts')
        tmp = tempfile.mkdtemp()
        try:
            shutil.copytree(os.path.join(ROOT, 'content'), os.path.join(tmp, 'content'))
            shutil.copytree(os.path.join(ROOT, 'scripts'), os.path.join(tmp, 'scripts'))
            r = subprocess.run([sys.executable, 'scripts/promote_case_study.py', drafts[0]['slug']],
                               cwd=tmp, capture_output=True, text=True)
            self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
        finally:
            shutil.rmtree(tmp)

if __name__ == '__main__':
    unittest.main()
