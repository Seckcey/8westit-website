from __future__ import annotations

import json
import re
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
CORPORATE_LOGO = "assets/brand/corporate/8westit-horizontal-transparent-20260909.png"
VERSIONED_CORPORATE_LOGO = "/assets/brand/corporate/8westit-horizontal-transparent-20260909.png"
REJECTED_HEADER_LOCKUP = "8w365-horizontal-dark-no-tagline.svg"
PRODUCT_ROUTE = "/8-west-it-365/"


def read_page(relative_path: str) -> str:
    return (ROOT / relative_path).read_text(encoding="utf-8")


def element(html: str, tag: str) -> str:
    match = re.search(rf"<{tag}\b.*?</{tag}>", html, re.IGNORECASE | re.DOTALL)
    if match is None:
        raise AssertionError(f"missing {tag} element")
    return match.group(0)


def public_html_pages() -> list[Path]:
    excluded_parts = {"docs", "Website Frontdoor Rollout Docs", "tools"}
    return [
        path
        for path in ROOT.rglob("*.html")
        if not excluded_parts.intersection(path.parts)
    ]


class ProductBrandingTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.home = read_page("index.html")
        cls.product = read_page("8-west-it-365/index.html")
        cls.pricing = read_page("pricing.html")
        cls.trail = read_page("trail/index.html")

    def test_every_global_header_uses_the_corporate_identity(self) -> None:
        pages_with_headers = 0
        for path in public_html_pages():
            html = path.read_text(encoding="utf-8")
            if not re.search(r"<header\b", html, re.IGNORECASE):
                continue

            pages_with_headers += 1
            name = path.relative_to(ROOT).as_posix()
            header = element(html, "header")
            if name == 'central/index.html':
                self.assertIn('assets/brand/central/central-on-dark.png', header)
                self.assertIn('alt="Central by 8 West IT"', header)
                self.assertIn('href="/">8 West IT</a>', element(html, 'footer'))
                continue
            self.assertIn(CORPORATE_LOGO, header, name)
            self.assertIn('alt="8 West IT, LLC"', header, name)
            self.assertIn('aria-label="8 West IT home"', header, name)
            self.assertNotIn(REJECTED_HEADER_LOCKUP, header, name)
            self.assertNotIn("brand--product", header, name)

        self.assertGreaterEqual(pages_with_headers, 10)

    def test_homepage_is_the_customer_offer_with_separate_managed_services(self) -> None:
        head = element(self.home, "head")
        self.assertIn("AI Computer Care", element(self.home, "title"))
        self.assertIn("small businesses and families", head)
        self.assertIn('class="business-home westy-site automation-site"', self.home)
        self.assertIn('<link rel="canonical" href="https://8westit.com/">', head)
        self.assertIn('<link rel="manifest" href="/site.webmanifest?v=20260907-branding">', head)
        self.assertNotIn("site-365.webmanifest", head)

        self.assertIn("Life keeps moving.", self.home)
        self.assertIn("Separate managed business services", self.home)
        self.assertIn("arranged separately from Small Business Essentials and FamilyCare", self.home)
        self.assertIn('id="services"', self.home)
        self.assertIn('id="how"', self.home)
        self.assertIn('id="contact"', self.home)
        self.assertIn('data-inquiry-kind="consultation"', self.home)
        self.assertIn(f'href="{PRODUCT_ROUTE}"', self.home)

    def test_homepage_has_one_restrained_365_product_bridge(self) -> None:
        self.assertEqual(self.home.count('id="platform"'), 1)
        self.assertRegex(self.home, r'class="[^"]*\bwy-bridge\b[^"]*"')
        self.assertIn('aria-label="8 West IT 365"', self.home)
        self.assertIn("Running an MSP? Meet the suite built inside ours.", self.home)
        self.assertIn("/assets/brand/8w365/8w365-symbol-dark.svg", self.home)
        self.assertIn(
            f'href="{PRODUCT_ROUTE}"',
            self.home,
        )

        for product_funnel_only_content in (
            'id="westy"',
            'id="apps"',
            '"@type": "SoftwareApplication"',
            "Founding Crew",
        ):
            self.assertNotIn(product_funnel_only_content, self.home)

    def test_primary_funnels_force_the_current_corporate_header_logo(self) -> None:
        for name, html in (("homepage", self.home), ("product", self.product)):
            header = element(html, "header")
            self.assertIn(VERSIONED_CORPORATE_LOGO, header, name)
            self.assertIn('alt="8 West IT, LLC"', header, name)

    def test_product_page_has_a_distinct_badge_free_hero_identity(self) -> None:
        self.assertIn('class="product-landing westy-site automation-site"', self.product)
        self.assertIn('aria-label="8 West IT 365"', self.product)
        self.assertIn("Run your MSP.", self.product)
        self.assertIn("See what happens next.", self.product)
        self.assertIn('id="westy"', self.product)
        self.assertIn('id="apps"', self.product)
        self.assertIn("Westy drafts. You decide.", self.product)
        self.assertNotIn(REJECTED_HEADER_LOCKUP, self.product)

        styles = read_page("styles.css")
        product_name_rule = re.search(
            r"\.product-name\s*\{(?P<body>.*?)\}",
            styles,
            re.DOTALL,
        )
        self.assertIsNotNone(product_name_rule)
        self.assertIn("font-size: clamp(", product_name_rule.group("body"))

    def test_product_page_targets_msps_with_own_msp_proof(self) -> None:
        self.assertIn("Built by the MSP that uses it.", self.product)
        self.assertIn("Our own managed service business", self.product)
        self.assertIn("We use the live tools in our own operation", self.product)
        self.assertIn("MSPs and IT support businesses", self.product)
        self.assertIn(
            "8 West IT is the managed service provider behind 8 West IT 365",
            self.product,
        )
        self.assertIn("approval-based automation", self.product)
        self.assertIn("internal pilot", self.product)

        self.assertNotIn(
            "8 West IT is the managed service provider behind 8 West IT 365",
            self.home,
        )
        self.assertNotIn("We use the live tools in our own operation", self.home)

    def test_product_metadata_and_manifest_are_scoped_to_the_product_route(self) -> None:
        head = element(self.product, "head")
        self.assertIn(
            '<link rel="canonical" href="https://8westit.com/8-west-it-365/">',
            head,
        )
        self.assertIn('<link rel="manifest" href="/site-365.webmanifest">', head)
        self.assertIn('property="og:site_name" content="8 West IT 365"', head)
        self.assertIn('"@type": "SoftwareApplication"', head)
        self.assertIn('"slogan": "Work where life takes you."', head)

        manifest = json.loads((ROOT / "site-365.webmanifest").read_text(encoding="utf-8"))
        self.assertEqual(manifest["name"], "8 West IT 365")
        self.assertEqual(manifest["start_url"], PRODUCT_ROUTE)
        self.assertEqual(manifest["scope"], PRODUCT_ROUTE)
        for icon in manifest["icons"]:
            self.assertTrue((ROOT / icon["src"].lstrip("/")).is_file(), icon["src"])

    def test_product_assets_exist_and_social_art_is_page_specific(self) -> None:
        required_assets = (
            "assets/brand/8w365/8w365-symbol-dark.svg",
            "assets/brand/8w365/favicon-32x32.png",
            "assets/brand/8w365/apple-touch-icon.png",
            "assets/brand/8w365/android-chrome-192x192.png",
            "assets/brand/8w365/android-chrome-512x512.png",
        )
        for relative_path in required_assets:
            self.assertTrue((ROOT / relative_path).is_file(), relative_path)

        match = re.search(
            r'<meta property="og:image" content="https://8westit\.com/(?P<path>assets/og/[^"?]+)(?:\?v=[0-9a-f]{8})?">',
            self.product,
        )
        self.assertIsNotNone(match)
        self.assertTrue((ROOT / match.group("path")).is_file(), match.group("path"))

        self.assertIn(
            "https://8westit.com/assets/trail/og-card-2fa8bcd4.webp",
            self.trail,
        )
        self.assertNotEqual(match.group("path"), "assets/trail/og-card-2fa8bcd4.webp")

    def test_pricing_and_trail_route_back_to_the_product_landing_page(self) -> None:
        for name, html in {"pricing": self.pricing, "trail": self.trail}.items():
            header = element(html, "header")
            self.assertRegex(header, rf'href="{PRODUCT_ROUTE}#(?:how|westy)"', name)
            self.assertIn(f'href="{PRODUCT_ROUTE}#apps"', header, name)
            self.assertIn(f'href="{PRODUCT_ROUTE}"', html, name)

    def test_homepage_service_links_have_stable_supporting_destinations(self) -> None:
        services = read_page("services.html")
        self.assertIn('id="microsoft-365"', services)
        self.assertIn('id="security"', services)
        self.assertIn('href="/services.html#microsoft-365"', self.home)
        self.assertIn('href="/services.html#security"', self.home)

    def test_conversion_and_workflow_boundaries_remain_explicit(self) -> None:
        self.assertIn('data-inquiry-kind="consultation"', self.home)
        self.assertIn('action="/api/inquiries.php"', self.home)
        self.assertIn('data-inquiry-kind="walkthrough"', self.product)
        self.assertIn('action="/api/inquiries.php"', self.product)
        self.assertIn("Interactive illustrations with sample data", self.product)
        self.assertIn("No real monitoring or repair runs", self.product)
        self.assertIn("does not post or send an invoice", self.product)

    def test_product_route_is_in_all_static_surface_plumbing(self) -> None:
        sitemap = read_page("sitemap.xml")
        generator = read_page("tools/blog-admin/lib/blog-core.js")
        validator = read_page("scripts/validate-westalytics-surface.mjs")
        deployment_manifest = read_page("DEPLOYMENT_MANIFEST.md")
        deployment_guide = read_page("README_DEPLOYMENT.md")
        htaccess = read_page(".htaccess")

        self.assertIn("https://8westit.com/8-west-it-365/", sitemap)
        self.assertIn("{ loc: '/8-west-it-365/'", generator)
        self.assertIn("'8-west-it-365/index.html'", validator)
        self.assertIn("8-west-it-365/index.html", deployment_manifest)
        self.assertIn("8-west-it-365/index.html", deployment_guide)
        self.assertIn("site-365.webmanifest", deployment_manifest)
        self.assertIn("site-365.webmanifest", deployment_guide)
        self.assertIn(
            "RewriteRule ^365/?$ /8-west-it-365/ [R=301,L]",
            htaccess,
        )


if __name__ == "__main__":
    unittest.main()
