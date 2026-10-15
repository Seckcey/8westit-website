"""Protect the preview boundary and generated Central discovery paths."""
import json
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

class CentralMarketingTests(unittest.TestCase):
    def test_preview_does_not_offer_checkout_or_human_support(self):
        page = (ROOT / 'central/index.html').read_text(encoding='utf-8')
        self.assertIn('Public signup is not open yet.', page)
        self.assertIn('Human technical support and technician escalation are not included.', page)
        self.assertNotRegex(page, r'(?i)<form|href="[^"]*(?:checkout|signup)|\$\d')
        schemas = re.findall(r'<script type="application/ld\+json">(.*?)</script>', page, re.S)
        for schema in schemas:
            self.assertNotIn('offers', json.loads(schema))
        self.assertIn('AI assistance and device enrollment', page)
        self.assertIn('Verified protection and supported repairs', page)

    def test_customer_launch_replaces_central_promotion_but_retains_archive(self):
        home = (ROOT / 'index.html').read_text(encoding='utf-8')
        self.assertNotIn('id="central"', home)
        for file in ['index.html', 'plenipo/index.html']:
            with self.subTest(page=file):
                page = (ROOT / file).read_text(encoding='utf-8')
                header = re.search(r'<header\b.*?</header>', page, re.S).group(0)
                self.assertNotIn('href="/central/"', header)
        self.assertIn('FamilyCare', home)
        for file in ['sitemap.xml', 'tools/blog-admin/lib/blog-core.js']:
            self.assertIn('/central/', (ROOT / file).read_text(encoding='utf-8'))
        manifest = (ROOT / 'DEPLOYMENT_MANIFEST.md').read_text(encoding='utf-8')
        self.assertIn('central/index.html', manifest)
        self.assertIn('central.css', manifest)
