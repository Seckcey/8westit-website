"""Keep the customer plan handoff and commercial boundaries coherent.

These tests validate the static candidate, never backend availability or billing.
"""
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import parse_qs, urlsplit
import unittest

ROOT = Path(__file__).resolve().parents[1]
PAGES = ['index.html', 'start-here/index.html', 'pricing.html',
         'business-signup/index.html', 'family-signup/index.html']


class Links(HTMLParser):
    def __init__(self, html):
        super().__init__()
        self.urls = []
        self.feed(html)

    def handle_starttag(self, tag, attrs):
        if tag == 'a':
            self.urls.append(dict(attrs).get('href', ''))


class CustomerTrialMarketingTests(unittest.TestCase):
    def test_customer_pages_have_no_placeholder_or_old_free_account_promise(self):
        for name in PAGES:
            page = (ROOT / name).read_text(encoding='utf-8')
            with self.subTest(page=name):
                self.assertNotIn('@@', page)
                self.assertNotIn('START HERE', page)
                self.assertNotIn('No payment details are required', page)
                self.assertIn('day 8 unless', page)
                self.assertRegex(page, r'(?i)payment method.{0,20}required|payment method is required')
                self.assertIn('cancellation', page)
                self.assertIn('Microsoft 365 licenses', page)

    def test_external_plan_links_match_id_owned_contract_without_price_authority(self):
        expected = {
            'business-signup/index.html': [{'offer': ['small_business_essentials'], 'offer_version': ['1'], 'seats': ['3']}],
            'family-signup/index.html': [
                {'offer': ['home_family_care_2'], 'offer_version': ['1'], 'extra_pcs': ['0']},
                {'offer': ['home_family_care_5'], 'offer_version': ['1'], 'extra_pcs': ['0']}],
        }
        for name, selections in expected.items():
            links = Links((ROOT / name).read_text(encoding='utf-8')).urls
            signup = [urlsplit(url) for url in links if 'customer-signup.php' in url]
            self.assertEqual(len(signup), len(selections), name)
            for url, selection in zip(signup, selections):
                self.assertEqual((url.scheme, url.netloc, url.path),
                                 ('https', 'id.8westit.com', '/customer-signup.php'))
                self.assertEqual(parse_qs(url.query), selection)
                self.assertFalse(url.fragment)

    def test_package_choices_lead_to_matching_customer_introductions(self):
        for name in ['index.html', 'start-here/index.html', 'pricing.html']:
            links = Links((ROOT / name).read_text(encoding='utf-8')).urls
            self.assertIn('/business-signup/', links, name)
            self.assertIn('/family-signup/', links, name)
        family = (ROOT / 'family-signup/index.html').read_text(encoding='utf-8')
        for price in ['$39', '$69', '$15/month']:
            self.assertIn(price, family)
        self.assertIn('including the household owner', family)
        business = (ROOT / 'business-signup/index.html').read_text(encoding='utf-8')
        self.assertIn('$87/month', business)
        self.assertIn('one supported Windows PC per employee', business)

    def test_msp_plan_destinations_stay_distinct(self):
        links = Links((ROOT / 'pricing.html').read_text(encoding='utf-8')).urls
        plans = [urlsplit(url) for url in links if 'id.8westit.com/signup.php?' in url]
        self.assertEqual([parse_qs(url.query)['plan'][0] for url in plans],
                         ['founding', 'crew', 'fleet', 'harbor'])

    def test_family_page_is_in_public_delivery_and_sitemap_sources(self):
        for name in ['sitemap.xml', 'tools/blog-admin/lib/blog-core.js']:
            self.assertIn('/family-signup/', (ROOT / name).read_text(encoding='utf-8'))
        for name in ['DEPLOYMENT_MANIFEST.md', 'scripts/validate-westalytics-surface.mjs']:
            self.assertIn('family-signup/index.html', (ROOT / name).read_text(encoding='utf-8'))
