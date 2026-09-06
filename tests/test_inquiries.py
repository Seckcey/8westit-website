"""Exercise intake and delivery without sending email."""
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

class InquiryTests(unittest.TestCase):
    @unittest.skipUnless(shutil.which('php'), 'PHP runtime required')
    def test_intake_and_delivery(self):
        with tempfile.TemporaryDirectory(prefix='8west-inquiry-tests-') as queue:
            result = subprocess.run(['php', str(ROOT / 'tests/inquiries_cases.php'), queue], capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            self.assertIn('PASS', result.stdout)
