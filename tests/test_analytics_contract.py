from __future__ import annotations

import unittest
from pathlib import Path


ANALYTICS_JS = Path(__file__).resolve().parents[1] / "analytics.js"


class AnalyticsContractTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.javascript = ANALYTICS_JS.read_text(encoding="utf-8")

    def test_uses_umami_property_and_domain_allowlist(self) -> None:
        self.assertIn("55ff5195-9059-495e-a2fc-5a707081404d", self.javascript)
        self.assertIn("https://analytics.8westventures.com/script.js", self.javascript)
        self.assertIn('script.setAttribute("data-domains", ALLOWED_HOSTS.join(","))', self.javascript)
        self.assertIn('script.setAttribute("data-exclude-search", "true")', self.javascript)
        self.assertIn('script.setAttribute("data-exclude-hash", "true")', self.javascript)

    def test_removes_google_analytics_and_freeform_url_tracking(self) -> None:
        for token in (
            "googletagmanager.com",
            "GA_MEASUREMENT_ID",
            "window.gtag",
            "link_text",
            "link_url",
            "link.href",
            "getLinkLabel",
        ):
            self.assertNotIn(token, self.javascript)

    def test_contains_only_approved_event_names(self) -> None:
        for event_name in (
            "consultation_button_clicked",
            "contact_email_clicked",
            "milepost_login_clicked",
            "service_link_clicked",
            "blog_link_clicked",
        ):
            self.assertIn(event_name, self.javascript)

        self.assertNotIn("umami.identify", self.javascript)
        self.assertNotIn("FormData", self.javascript)


if __name__ == "__main__":
    unittest.main()
