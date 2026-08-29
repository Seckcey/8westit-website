"""Stamp a content hash onto image URLs so a changed file gets a changed URL.

The problem this exists to solve, found the hard way on 2026-08-10:

    .htaccess caches images for seven days (`max-age=604800`), and Cloudflare
    honours it. Replacing assets/westy/westy-point.png therefore deployed
    correctly and changed nothing a visitor could see -- the CDN kept serving
    the previous bytes from the same URL for a week. Verified: the plain URL
    returned the old 256x256 placeholder while the same URL with a cache-buster
    returned the new 512x512 file.

A long cache on images is right. Serving stale ones is not. The fix is that the
URL has to change when the content does, which is what this does: `?v=` plus
the first eight characters of the file's SHA-256.

Only pages are rewritten, and pages are sent `no-cache, must-revalidate`, so a
new stamp is picked up on the next page load rather than in seven days.

The stamp only moves when the file's bytes move, so running this on an
unchanged tree is a no-op and produces no commit noise.

Usage:  python tools/stamp-assets.py [--check]
        --check  report what would change and exit non-zero if anything would
"""
from __future__ import annotations

import hashlib
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

PAGES = ["index.html", "8-west-it-365/index.html", "pricing.html", "services.html",
         "service-area.html", "privacy.html", "signin.html", "404.html",
         "trail/index.html"]

# Stamp only brand and campaign assets whose bytes may evolve without a path
# change. The stable corporate logo and favicon intentionally stay out.
STAMPABLE = re.compile(r'(?:src|href|content)="((?:https://8westit\.com/)?/?assets/(?:westy|og|brand/(?:suite|8w365))/[^"?]+\.(?:png|svg|jpg))"')


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()[:8]


def resolve(url: str) -> Path | None:
    rel = url.replace("https://8westit.com/", "").lstrip("/")
    candidate = ROOT / rel
    return candidate if candidate.is_file() else None


def stamp(text: str, changes: list[str]) -> str:
    def replace(match: re.Match) -> str:
        url = match.group(1)
        path = resolve(url)
        if path is None:
            changes.append(f"  MISSING {url}")
            return match.group(0)
        stamped = f"{url}?v={digest(path)}"
        return match.group(0).replace(url, stamped)

    return STAMPABLE.sub(replace, text)


def main() -> int:
    check_only = "--check" in sys.argv
    changes: list[str] = []
    would_change = False

    for name in PAGES:
        page = ROOT / name
        if not page.exists():
            continue

        original = page.read_text(encoding="utf-8")
        # Drop any existing stamp first so re-running replaces rather than stacks.
        cleaned = re.sub(r'((?:src|href|content)="(?:https://8westit\.com/)?/?assets/'
                         r'(?:westy|og|brand/(?:suite|8w365))/[^"?]+\.(?:png|svg|jpg))\?v=[0-9a-f]+"',
                         r'\1"', original)
        updated = stamp(cleaned, changes)

        if updated != original:
            would_change = True
            n = len(re.findall(r"\?v=[0-9a-f]{8}", updated))
            changes.append(f"  {name}: {n} asset URL(s) stamped")
            if not check_only:
                page.write_text(updated, encoding="utf-8")

    for line in changes:
        print(line)
    if not changes:
        print("  nothing to stamp; every asset URL is current")

    return 1 if (check_only and would_change) else 0


if __name__ == "__main__":
    raise SystemExit(main())
