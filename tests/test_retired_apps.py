import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RETIRED = re.compile('logbook|cloudline', re.I)
SKIP = {'.git', 'tests', 'node_modules', '__pycache__'}
SUFFIXES = {'.html', '.js', '.mjs', '.py', '.json', '.xml', '.css', '.sh', '.webmanifest', '.webp', '.png', '.svg'}


class RetiredAppTests(unittest.TestCase):
    def test_no_page_script_or_asset_names_a_retired_app(self):
        found = []
        for path in ROOT.rglob('*'):
            name = path.relative_to(ROOT)
            if not path.is_file() or SKIP & set(name.parts) or path.suffix not in SUFFIXES:
                continue
            if RETIRED.search(name.as_posix()):
                found.append(name.as_posix())
            elif path.suffix not in {'.webp', '.png'} and RETIRED.search(path.read_text(encoding='utf-8')):
                found.append(name.as_posix())
        self.assertEqual(found, [])

    def test_old_addresses_redirect_to_the_product_page(self):
        rules = re.findall(r'^\s*RewriteRule (\S+) /8-west-it-365/ \[([^\]]+)\]',
                           (ROOT / '.htaccess').read_text(encoding='utf-8'), re.M)
        for old in ('logbook', 'logbook/', 'logbook/index.html', 'cloudline', 'cloudline/', 'cloudline/index.html'):
            self.assertTrue(any(re.search(pattern, old) and 'R=301' in flags for pattern, flags in rules), old)


if __name__ == '__main__':
    unittest.main()
