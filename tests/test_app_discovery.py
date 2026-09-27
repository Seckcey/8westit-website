"""Public discovery must stay crawlable and separate from private app access."""
import hashlib
import json
import re
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
APPS = json.loads((ROOT / 'tools/automation/app-pages.json').read_text(encoding='utf-8'))


class AppDiscoveryTests(unittest.TestCase):
    def test_all_routes_have_public_discovery_signals_and_real_assets(self):
        sitemap = ET.parse(ROOT / 'sitemap.xml')
        locations = {item.text for item in sitemap.findall('.//{*}loc')}
        manifest = (ROOT / 'DEPLOYMENT_MANIFEST.md').read_text(encoding='utf-8')
        source_list = (ROOT / 'tools/blog-admin/lib/blog-core.js').read_text(encoding='utf-8')
        robots = (ROOT / 'robots.txt').read_text(encoding='utf-8').lower()
        self.assertIn('allow: /', robots)
        self.assertNotIn('disallow: /', robots.replace('disallow: /tools/', '').replace('disallow: /web_app/', ''))

        for slug, app in APPS.items():
            with self.subTest(app=slug):
                route = f'/{slug}/'
                page = (ROOT / slug / 'index.html').read_text(encoding='utf-8')
                self.assertIn(f'<link rel="canonical" href="https://8westit.com{route}">', page)
                self.assertIn(f'https://8westit.com{route}', locations)
                self.assertIn(f"loc: '{route}'", source_list)
                self.assertIn(f'{slug}/index.html', manifest)
                self.assertNotRegex(page.lower(), r'noindex|<form\b|"offers"|checkout')
                self.assertIn('App access requires an authorized account', page)
                self.assertIn(app['access_url'], page)
                self.assertIn('href="/8-west-it-365/"', page)
                self.assertEqual(len(re.findall(r'<h1\b', page)), 1)
                for other in APPS:
                    self.assertIn(f'href="/{other}/"', page)
                schema = [json.loads(text) for text in re.findall(
                    r'<script type="application/ld\+json">(.*?)</script>', page, re.S)]
                self.assertEqual([item['@type'] for item in schema], ['WebPage', 'BreadcrumbList'])
                self.assertEqual(schema[0]['url'], f'https://8westit.com{route}')
                logo = re.search(r'<div class="ad-logo-panel"><img src="(/assets/brand/apps/[^"]+)"', page)
                self.assertIsNotNone(logo)
                asset = ROOT / logo.group(1).lstrip('/')
                self.assertTrue(asset.is_file())
                self.assertIn(hashlib.sha256(asset.read_bytes()).hexdigest()[:8], asset.name)

    def test_suite_directory_and_cloudline_boundary(self):
        suite = (ROOT / '8-west-it-365/index.html').read_text(encoding='utf-8')
        pricing = (ROOT / 'pricing.html').read_text(encoding='utf-8')
        self.assertIn('id="app-directory"', suite)
        for slug in APPS:
            self.assertIn(f'href="/{slug}/"', suite)
        for page in (suite, pricing):
            self.assertIn('license resale and Coastmark invoicing are not complete', page)
            self.assertNotIn('Cloudline remains an incomplete product shell', page)


if __name__ == '__main__':
    unittest.main()
