from __future__ import annotations

import json
import re
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
PRODUCT_LOGO = "/assets/brand/8w365/8w365-horizontal-dark-no-tagline.svg"
PRODUCT_OG = "https://8westit.com/assets/og/8w365-open-graph.png"


def read_page(relative_path: str) -> str:
    return (ROOT / relative_path).read_text(encoding="utf-8")


def element(html: str, tag: str) -> str:
    match = re.search(rf"<{tag}\b.*?</{tag}>", html, re.IGNORECASE | re.DOTALL)
    if match is None:
        raise AssertionError(f"missing {tag} element")
    return match.group(0)


class ProductBrandingTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.home = read_page("index.html")
        cls.pricing = read_page("pricing.html")
        cls.trail = read_page("trail/index.html")
        cls.services = read_page("services.html")
        cls.service_area = read_page("service-area.html")

    def test_product_routes_use_the_product_header_identity(self) -> None:
        for name, html in {
            "home": self.home,
            "pricing": self.pricing,
            "trail": self.trail,
        }.items():
            header = element(html, "header")
            self.assertIn("product-page", html, name)
            self.assertIn('class="brand brand--product"', header, name)
            self.assertIn(PRODUCT_LOGO, header, name)
            self.assertIn('aria-label="8 West IT 365 home"', header, name)
            self.assertIn('alt="8 West IT 365"', header, name)
            self.assertIn('width="1450" height="260"', header, name)
            self.assertIn('/site-365.webmanifest', html, name)

    def test_product_routes_keep_the_corporate_footer_identity(self) -> None:
        for name, html in {
            "home": self.home,
            "pricing": self.pricing,
            "trail": self.trail,
        }.items():
            footer = element(html, "footer")
            self.assertIn('assets/logo-light.svg', footer, name)
            self.assertIn('alt="8 West IT, LLC"', footer, name)
            self.assertNotIn("brand--product", footer, name)

    def test_corporate_routes_remain_corporate(self) -> None:
        for name, html in {
            "services": self.services,
            "service-area": self.service_area,
        }.items():
            header = element(html, "header")
            self.assertIn('assets/logo-light.svg', header, name)
            self.assertIn('aria-label="8 West IT home"', header, name)
            self.assertNotIn("brand--product", html, name)
            self.assertNotIn("product-page", html, name)
            self.assertIn('href="site.webmanifest"', html, name)

    def test_homepage_preserves_the_offer_and_adds_the_approved_tagline(self) -> None:
        h1 = "Watch the computers. Run the tickets. Send the bill."
        self.assertEqual(self.home.count(h1), 1)
        hero_tagline = '<p class="eyebrow product-tagline">Work where life takes you.</p>'
        self.assertEqual(self.home.count(hero_tagline), 1)
        self.assertIn('"slogan": "Work where life takes you."', self.home)
        self.assertLess(self.home.index(hero_tagline), self.home.index(f"<h1>{h1}</h1>"))

    def test_product_social_art_is_scoped_and_trail_art_is_preserved(self) -> None:
        for html in (self.home, self.pricing):
            self.assertIn(PRODUCT_OG, html)
            self.assertIn('content="8 West IT 365 — Work where life takes you."', html)

        self.assertIn(
            "https://8westit.com/assets/trail/og-card-2fa8bcd4.webp",
            self.trail,
        )
        self.assertNotIn(PRODUCT_OG, self.trail)

    def test_product_assets_and_manifest_are_complete(self) -> None:
        required_assets = (
            "assets/brand/8w365/8w365-horizontal-dark-no-tagline.svg",
            "assets/brand/8w365/favicon-32x32.png",
            "assets/brand/8w365/apple-touch-icon.png",
            "assets/brand/8w365/android-chrome-192x192.png",
            "assets/brand/8w365/android-chrome-512x512.png",
            "assets/og/8w365-open-graph.png",
        )
        for relative_path in required_assets:
            self.assertTrue((ROOT / relative_path).is_file(), relative_path)

        manifest = json.loads((ROOT / "site-365.webmanifest").read_text(encoding="utf-8"))
        self.assertEqual(manifest["name"], "8 West IT 365")
        self.assertEqual(manifest["start_url"], "/")
        for icon in manifest["icons"]:
            self.assertTrue((ROOT / icon["src"].lstrip("/")).is_file(), icon["src"])

        deployment_manifest = read_page("DEPLOYMENT_MANIFEST.md")
        deployment_guide = read_page("README_DEPLOYMENT.md")
        self.assertIn("site-365.webmanifest", deployment_manifest)
        self.assertIn("site-365.webmanifest", deployment_guide)


if __name__ == "__main__":
    unittest.main()
