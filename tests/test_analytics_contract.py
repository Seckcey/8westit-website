from __future__ import annotations

import re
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
            # The 8 West IT 365 funnel. Before these existed every signup click
            # was recorded as contact_email_clicked, which made the product
            # motion impossible to measure separately from the local business.
            "signup_started",
            "suite_signin_clicked",
            "sandbox_opened",
            "walkthrough_requested",
            "pricing_link_clicked",
        ):
            self.assertIn(event_name, self.javascript)

        self.assertNotIn("umami.identify", self.javascript)
        self.assertNotIn("FormData", self.javascript)

    def test_every_tracked_event_name_is_approved(self) -> None:
        """The allowlist has to be exhaustive, not just a minimum.

        Asserting that approved names are present cannot catch a new one being
        added, which is the change most likely to leak something.
        """
        approved = {
            "consultation_button_clicked",
            "contact_email_clicked",
            "milepost_login_clicked",
            "service_link_clicked",
            "blog_link_clicked",
            "signup_started",
            "suite_signin_clicked",
            "sandbox_opened",
            "walkthrough_requested",
            "pricing_link_clicked",
        }
        tracked = set(re.findall(r'trackEvent\("([a-z_]+)"', self.javascript))

        self.assertEqual(tracked - approved, set(), "unapproved event name in analytics.js")
        self.assertEqual(approved - tracked, set(), "approved event name is no longer sent")

    def test_plan_property_comes_from_a_fixed_list(self) -> None:
        """A signup link carries ?plan= — the one query string this file reads.

        Echoing it straight into an event property would reintroduce the
        free-form tracking the Umami migration deliberately removed, so the
        value must be matched against a known list before it is sent.
        """
        self.assertIn("KNOWN_PLANS", self.javascript)
        self.assertIn("KNOWN_PLANS.indexOf(candidate) === -1", self.javascript)

        for plan in ("founding", "crew", "fleet", "harbor"):
            self.assertIn(f'"{plan}"', self.javascript)

    def test_no_free_form_values_are_sent(self) -> None:
        """Event properties stay categorical.

        location.href, document.title, and element text are all things a future
        edit might reach for, and each would turn a categorical event into a
        record of what a specific visitor was looking at.
        """
        for token in (
            "location.href",
            "document.title",
            "textContent",
            "innerText",
            "innerHTML",
        ):
            self.assertNotIn(token, self.javascript)


if __name__ == "__main__":
    unittest.main()
