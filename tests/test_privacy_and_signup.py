"""The two promises the public site must keep.

Visitors are not tracked until they agree (and then only through a short list of
categorical events), and the sign-up buttons send people to
8 West ID with the plan they picked (that is where every 8 West IT 365 customer starts).
"""
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import parse_qs, urlsplit
import re
import unittest

ROOT = Path(__file__).resolve().parents[1]


class Links(HTMLParser):
    def __init__(self, html):
        super().__init__()
        self.urls = []
        self.feed(html)

    def handle_starttag(self, tag, attrs):
        if tag == 'a':
            self.urls.append(dict(attrs).get('href', ''))


def links(page):
    return Links((ROOT / page).read_text(encoding='utf-8')).urls


class PrivacyTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.javascript = (ROOT / 'analytics.js').read_text(encoding='utf-8')

    def test_tracking_starts_denied_until_the_visitor_agrees(self):
        self.assertIn('window.gtag("consent", "default", {', self.javascript)
        for storage in ['analytics_storage', 'ad_storage', 'ad_user_data', 'ad_personalization',
                        'functionality_storage', 'personalization_storage', 'security_storage']:
            self.assertIn(f'{storage}: CONSENT_DENIED', self.javascript)
        self.assertIn('if (googleTagRequested || consentState !== CONSENT_GRANTED) return;', self.javascript)

    def test_advertising_features_stay_off(self):
        self.assertIn('allow_google_signals: false', self.javascript)
        self.assertIn('allow_ad_personalization_signals: false', self.javascript)
        self.assertNotIn('allow_google_signals: true', self.javascript)
        self.assertNotIn('allow_ad_personalization_signals: true', self.javascript)
        self.assertNotIn('url_passthrough', self.javascript)

    def test_only_approved_events_with_categorical_values(self):
        approved = {
            'central_explored', 'central_coverage_viewed', 'central_signin_clicked',
            'consultation_button_clicked', 'contact_email_clicked', 'milepost_login_clicked',
            'service_link_clicked', 'blog_link_clicked', 'signup_link_clicked',
            'suite_signin_clicked', 'sandbox_opened', 'sales_email_clicked',
            'pricing_link_clicked', 'trail_game_opened', 'westy_example_completed',
            'inquiry_submitted',
        }
        sent = set(re.findall(r'trackEvent\("([a-z_]+)"', self.javascript))
        self.assertEqual(sent - approved, set(), 'a new analytics event needs a privacy look before it ships')
        for free_form in ['textContent', 'innerText', 'innerHTML', 'FormData', 'link.href', 'user_id', 'user_properties']:
            self.assertNotIn(free_form, self.javascript)


class SignupLinkTests(unittest.TestCase):
    def test_customer_plans_go_to_8_west_id_with_the_chosen_offer(self):
        expected = {
            'business-signup/index.html': [{'offer': ['small_business_essentials'], 'offer_version': ['1'], 'seats': ['3']}],
            'family-signup/index.html': [
                {'offer': ['home_family_care_2'], 'offer_version': ['1'], 'extra_pcs': ['0']},
                {'offer': ['home_family_care_5'], 'offer_version': ['1'], 'extra_pcs': ['0']}],
        }
        for page, offers in expected.items():
            signup = [urlsplit(url) for url in links(page) if 'customer-signup.php' in url]
            self.assertEqual(len(signup), len(offers), page)
            for url, offer in zip(signup, offers):
                self.assertEqual((url.scheme, url.netloc, url.path), ('https', 'id.8westit.com', '/customer-signup.php'))
                self.assertEqual(parse_qs(url.query), offer)

    def test_msp_plans_go_to_8_west_id_signup(self):
        plans = [urlsplit(url) for url in links('pricing.html') if 'id.8westit.com/signup.php?' in url]
        self.assertEqual([parse_qs(url.query)['plan'][0] for url in plans], ['founding', 'crew', 'fleet', 'harbor'])


if __name__ == '__main__':
    unittest.main()
