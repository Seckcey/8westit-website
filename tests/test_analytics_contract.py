from __future__ import annotations

import re
import unittest
from pathlib import Path
from urllib.parse import urlsplit


ROOT = Path(__file__).resolve().parents[1]
ANALYTICS_JS = ROOT / "analytics.js"
PRIVACY_HTML = ROOT / "privacy.html"
INDEX_HTML = ROOT / "index.html"
GA4_PLACEHOLDER = "G-REPLACE-WITH-8WESTIT-ID"
GA4_MEASUREMENT_ID = "G-33982TC49Q"
GSC_VERIFICATION_TOKEN = "W77Vf4sLzboqGHIn2HCyINqq4IM2fahChsLFxmsAo6I"


class AnalyticsContractTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.javascript = ANALYTICS_JS.read_text(encoding="utf-8")
        cls.privacy = PRIVACY_HTML.read_text(encoding="utf-8")

        match = re.search(
            r'const GA4_MEASUREMENT_ID = "([^"]+)";',
            cls.javascript,
        )
        if not match:
            raise AssertionError("analytics.js must declare GA4_MEASUREMENT_ID")
        cls.measurement_id = match.group(1)

    def test_ga4_measurement_id_is_deployable(self) -> None:
        """The source must contain the approved public web-stream ID."""
        self.assertNotEqual(
            self.measurement_id,
            GA4_PLACEHOLDER,
            "replace the GA4 placeholder before deployment",
        )
        self.assertEqual(self.measurement_id, GA4_MEASUREMENT_ID)

    def test_homepage_contains_search_console_verification(self) -> None:
        homepage = INDEX_HTML.read_text(encoding="utf-8")
        self.assertEqual(homepage.count('name="google-site-verification"'), 1)
        self.assertIn(
            f'name="google-site-verification" content="{GSC_VERIFICATION_TOKEN}"',
            homepage,
        )

    def test_uses_ga4_and_removes_legacy_tracker(self) -> None:
        self.assertIn(
            '"https://www.googletagmanager.com/gtag/js?id="',
            self.javascript,
        )
        self.assertIn(
            'const ALLOWED_HOSTS = ["8westit.com", "www.8westit.com"]',
            self.javascript,
        )

        legacy_name = "um" + "ami"
        for token in (
            "window." + legacy_name,
            legacy_name + ".track",
            legacy_name + ".identify",
            ".".join(("analytics", "8westventures", "com")),
            "data-" + "website-id",
        ):
            self.assertNotIn(token, self.javascript)

    def test_google_tag_requires_explicit_consent(self) -> None:
        self.assertIn(
            "if (googleTagRequested || consentState !== CONSENT_GRANTED) return;",
            self.javascript,
        )
        self.assertIn(
            "if (!isProductionHost() || !measurementIdConfigured()) return;",
            self.javascript,
        )
        self.assertEqual(self.javascript.count("document.head.appendChild(script)"), 1)
        self.assertEqual(self.javascript.count("GOOGLE_TAG_SCRIPT +"), 1)

        public_html = [
            path
            for path in ROOT.rglob("*.html")
            if "docs" not in path.parts
            and "Website Frontdoor Rollout Docs" not in path.parts
            and "tools" not in path.parts
        ]
        for path in public_html:
            html = path.read_text(encoding="utf-8")
            self.assertNotIn("googletagmanager.com", html, str(path))
            self.assertNotIn("google-analytics.com", html, str(path))

    def test_every_public_page_declares_a_safe_canonical(self) -> None:
        public_html = [
            path
            for path in ROOT.rglob("*.html")
            if "docs" not in path.parts
            and "Website Frontdoor Rollout Docs" not in path.parts
            and "tools" not in path.parts
        ]
        self.assertGreaterEqual(len(public_html), 16)

        for path in public_html:
            html = path.read_text(encoding="utf-8")
            match = re.search(
                r'<link\s+rel="canonical"\s+href="([^"]+)"',
                html,
                re.IGNORECASE,
            )
            self.assertIsNotNone(match, f"missing canonical link: {path}")
            canonical = urlsplit(match.group(1))
            self.assertEqual(canonical.scheme, "https", str(path))
            self.assertIn(canonical.hostname, {"8westit.com", "www.8westit.com"}, str(path))
            self.assertIsNone(canonical.port, str(path))
            self.assertTrue(canonical.path.startswith("/"), str(path))
            self.assertEqual(canonical.query, "", str(path))
            self.assertEqual(canonical.fragment, "", str(path))

    def test_consent_mode_v2_defaults_to_denied(self) -> None:
        self.assertIn('window.gtag("consent", "default", {', self.javascript)
        self.assertIn('window.gtag("consent", "update", {', self.javascript)
        self.assertIn("analytics_storage: CONSENT_DENIED", self.javascript)
        self.assertIn("ad_storage: CONSENT_DENIED", self.javascript)
        self.assertIn("ad_user_data: CONSENT_DENIED", self.javascript)
        self.assertIn("ad_personalization: CONSENT_DENIED", self.javascript)
        self.assertIn("functionality_storage: CONSENT_DENIED", self.javascript)
        self.assertIn("personalization_storage: CONSENT_DENIED", self.javascript)
        self.assertIn("security_storage: CONSENT_DENIED", self.javascript)
        self.assertIn('window.gtag("set", "ads_data_redaction", true)', self.javascript)
        self.assertIn("CONSENT_STORAGE_KEY", self.javascript)

    def test_advertising_features_stay_disabled(self) -> None:
        self.assertIn("allow_google_signals: false", self.javascript)
        self.assertIn("allow_ad_personalization_signals: false", self.javascript)
        self.assertNotIn("allow_google_signals: true", self.javascript)
        self.assertNotIn("allow_ad_personalization_signals: true", self.javascript)
        self.assertNotIn("url_passthrough", self.javascript)

    def test_page_view_is_single_and_privacy_bounded(self) -> None:
        self.assertIn("send_page_view: false", self.javascript)
        self.assertEqual(
            self.javascript.count('window.gtag("event", "page_view", {'),
            1,
        )
        self.assertIn("page_category: page.category", self.javascript)
        self.assertIn(
            'document.querySelector(\'link[rel="canonical"][href]\')',
            self.javascript,
        )
        self.assertIn('page.protocol !== "https:"', self.javascript)
        self.assertIn("page.port", self.javascript)
        self.assertIn(
            "ALLOWED_HOSTS.indexOf(page.hostname.toLowerCase()) !== -1",
            self.javascript,
        )
        self.assertIn('location: "https://8westit.com/404.html"', self.javascript)
        self.assertIn(
            "page_location: canonicalPage.location",
            self.javascript,
        )
        self.assertIn("page_title: page.category", self.javascript)
        self.assertIn("page_referrer: referrer.location", self.javascript)
        self.assertIn("referrer_category: referrer.category", self.javascript)
        self.assertIn("PAGE_CONTEXTS", self.javascript)
        self.assertIn("REFERRER_CONTEXTS", self.javascript)

        for token in (
            "window.location.search",
            "window.location.hash",
            "window.location.href",
            "window.location.origin",
            "window.location.pathname",
            "location.href",
            "document.title",
            "page.search",
            "page.hash",
            "referrer.pathname",
            "referrer.search",
            "referrer.hash",
        ):
            self.assertNotIn(token, self.javascript)

    def test_withdrawing_consent_reloads_into_a_tag_free_page(self) -> None:
        self.assertIn(
            "value === CONSENT_DENIED && googleTagRequested",
            self.javascript,
        )
        self.assertIn("window.location.reload();", self.javascript)

        choice_start = self.javascript.index("function applyConsentChoice(value)")
        choice_end = self.javascript.index("function showConsentPrompt", choice_start)
        choice_body = self.javascript[choice_start:choice_end]
        reload_index = choice_body.index("window.location.reload()")
        self.assertLess(choice_body.index("storeConsent(value)"), reload_index)
        self.assertLess(choice_body.index("updateGoogleConsent(value)"), reload_index)

    def test_contains_only_approved_custom_event_names(self) -> None:
        approved = {
            "central_explored",
            "central_coverage_viewed",
            "central_signin_clicked",
            "consultation_button_clicked",
            "contact_email_clicked",
            "milepost_login_clicked",
            "service_link_clicked",
            "blog_link_clicked",
            "signup_link_clicked",
            "suite_signin_clicked",
            "sandbox_opened",
            "sales_email_clicked",
            "pricing_link_clicked",
            "trail_game_opened",
            "westy_example_completed",
            "inquiry_submitted",
        }
        tracked = set(re.findall(r'trackEvent\("([a-z_]+)"', self.javascript))

        self.assertEqual(tracked - approved, set(), "unapproved event name in analytics.js")
        self.assertEqual(approved - tracked, set(), "approved event name is no longer sent")

    def test_plan_property_comes_from_a_fixed_list(self) -> None:
        self.assertIn("KNOWN_PLANS", self.javascript)
        self.assertIn("KNOWN_PLANS.indexOf(candidate) === -1", self.javascript)

        for plan in ("founding", "crew", "fleet", "harbor"):
            self.assertIn(f'"{plan}"', self.javascript)

    def test_custom_event_values_stay_categorical(self) -> None:
        for token in (
            "link_text",
            "link_url",
            "link.href",
            "getLinkLabel",
            "textContent",
            "innerText",
            "innerHTML",
            "FormData",
            "user_id",
            "user_properties",
        ):
            self.assertNotIn(token, self.javascript)

        for property_name in (
            "environment",
            "source_area",
            "plan",
            "destination_category",
        ):
            self.assertIn(property_name, self.javascript)

    def test_accessible_choice_and_durable_preferences_control_exist(self) -> None:
        self.assertIn('panel.setAttribute("role", "dialog")', self.javascript)
        self.assertIn('panel.setAttribute("aria-labelledby"', self.javascript)
        self.assertIn('panel.setAttribute("aria-describedby"', self.javascript)
        self.assertIn('"Decline analytics"', self.javascript)
        self.assertIn('"Allow analytics"', self.javascript)
        self.assertIn("data-analytics-preferences", self.privacy)
        self.assertIn("data-analytics-preference-status", self.privacy)


if __name__ == "__main__":
    unittest.main()
