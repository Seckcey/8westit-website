from __future__ import annotations

import hashlib
import re
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


class TrailIntegrationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.product = (ROOT / "8-west-it-365" / "index.html").read_text(
            encoding="utf-8"
        )
        cls.trail = (ROOT / "trail" / "index.html").read_text(encoding="utf-8")
        cls.styles = (ROOT / "styles.css").read_text(encoding="utf-8")
        cls.analytics = (ROOT / "analytics.js").read_text(encoding="utf-8")

    def test_product_page_module_sits_between_tool_comparison_and_westy(self) -> None:
        services = self.product.index('<section class="services section-pad">')
        trail = self.product.index('<section id="trail"')
        westy = self.product.index('<section id="westy"')
        self.assertLess(services, trail)
        self.assertLess(trail, westy)

    def test_trail_page_has_one_h1_and_canonical_url(self) -> None:
        self.assertEqual(len(re.findall(r"<h1[\s>]", self.trail, re.IGNORECASE)), 1)
        self.assertIn('<link rel="canonical" href="https://8westit.com/trail/">', self.trail)
        self.assertIn('property="og:url" content="https://8westit.com/trail/"', self.trail)

    def test_game_links_announce_new_tab_behavior(self) -> None:
        game_links = re.findall(
            r'<a\b[^>]*href="https://8wt\.8westit\.com/[^\"]*"[^>]*>',
            self.product + self.trail,
            re.IGNORECASE,
        )
        self.assertGreaterEqual(len(game_links), 4)
        for link in game_links:
            self.assertIn('target="_blank"', link)
            self.assertIn('rel="noopener noreferrer"', link)
            self.assertRegex(link, r'aria-label="[^"]*opens in a new tab[^"]*"')
            self.assertIn('utm_id=8w365-ft-2026-09', link)
            self.assertIn('utm_campaign=founding_trail_sep_2026', link)
            self.assertIn('utm_source_platform=8westit', link)

    def test_trail_copy_uses_plain_language(self) -> None:
        module = self.product[
            self.product.index('<section id="trail"') : self.product.index('<section id="westy"')
        ]
        self.assertNotIn("tool-sprawl", module.lower())
        self.assertNotIn("tool sprawl", module.lower())
        self.assertNotIn("tool-sprawl", self.trail.lower())
        self.assertNotIn("tool sprawl", self.trail.lower())

    def test_trail_asset_filenames_match_their_content_hash(self) -> None:
        references = set(
            re.findall(
                r'(?:/)?assets/trail/([a-z0-9-]+\.(?:png|webp))',
                self.product + self.trail + self.styles,
            )
        )
        self.assertGreaterEqual(len(references), 6)
        for filename in references:
            asset = ROOT / "assets" / "trail" / filename
            self.assertTrue(asset.is_file(), filename)
            expected = hashlib.sha256(asset.read_bytes()).hexdigest()[:8]
            self.assertIn(f"-{expected}.", filename)

    def test_trail_tracking_stays_in_the_approved_categorical_contract(self) -> None:
        self.assertIn('trail: {\n      category: "trail"', self.analytics)
        self.assertIn('trackEvent("trail_game_opened", { source_area: area })', self.analytics)
        self.assertNotIn("utm_source", self.analytics)
        self.assertNotIn("utm_campaign", self.analytics)

    def test_legacy_365_redirect_preserves_query_parameters(self) -> None:
        htaccess = (ROOT / ".htaccess").read_text(encoding="utf-8")
        self.assertIn(
            "RewriteRule ^365/?$ /8-west-it-365/ [R=301,L]",
            htaccess,
        )
        self.assertNotIn(
            "RewriteRule ^365/?$ /8-west-it-365/ [R=301,L,QSD]",
            htaccess,
        )

    def test_trail_page_is_kept_in_static_surface_manifests(self) -> None:
        sitemap = (ROOT / "sitemap.xml").read_text(encoding="utf-8")
        generator = (ROOT / "tools" / "blog-admin" / "lib" / "blog-core.js").read_text(
            encoding="utf-8"
        )
        validator = (ROOT / "scripts" / "validate-westalytics-surface.mjs").read_text(
            encoding="utf-8"
        )
        deploy_manifest = (ROOT / "DEPLOYMENT_MANIFEST.md").read_text(encoding="utf-8")

        self.assertIn("https://8westit.com/trail/", sitemap)
        self.assertIn("{ loc: '/trail/'", generator)
        self.assertIn("'trail/index.html'", validator)
        self.assertIn("trail/index.html", deploy_manifest)


if __name__ == "__main__":
    unittest.main()
