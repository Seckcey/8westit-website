"""Exercise intake and delivery without sending email."""
import re
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

class InquiryTests(unittest.TestCase):
    @unittest.skipUnless(shutil.which('php'), 'PHP runtime required')
    def test_intake_and_delivery(self):
        with tempfile.TemporaryDirectory(prefix='8west-inquiry-tests-') as queue, \
                tempfile.TemporaryDirectory(prefix='8west-inquiry-lock-') as lock_dir:
            # The worker lock is preprovisioned outside the queue, as root does for the mail worker.
            lock = Path(lock_dir) / 'worker.lock'
            lock.touch()
            result = subprocess.run(['php', str(ROOT / 'tests/inquiries_cases.php'), queue, str(lock)],
                                    capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            self.assertIn('PASS', result.stdout)

    def test_worker_uses_its_own_identity_and_transport_without_id_import(self):
        for name in ['inquiries.php', 'inquiry-transport.php', 'deliver-inquiries.php']:
            source = (ROOT / 'ops' / name).read_text(encoding='utf-8')
            self.assertNotIn('/srv/8west/apps/ewid', source)
            self.assertNotIn('mailer.php', source)
            self.assertIsNone(re.search(r'(?<![A-Za-z0-9_])mail_send\(', source), f'{name} calls the ID mailer')
        worker = (ROOT / 'ops/deliver-inquiries.php').read_text(encoding='utf-8')
        self.assertIn('inquiry_mail_config()', worker)
        self.assertIn('inquiry_transport_accepted(inquiry_mail_send(', worker)
        self.assertNotIn('inquiry_config()', worker)
        transport = (ROOT / 'ops/inquiry-transport.php').read_text(encoding='utf-8')
        self.assertIn("return $outcome === 'accepted';", transport)
        self.assertIn('CURLOPT_FOLLOWLOCATION=>false', transport)
        for rejected in ('ledger', 'receipts.json', 'digest', 'legacy_hold', 'inflight', 'mail(', 'SMTP'):
            self.assertNotIn(rejected, transport)
        unit = (ROOT / 'ops/8west-website-inquiries.service').read_text(encoding='utf-8')
        self.assertIn('User=eightwest-inquiry-mail\n', unit)
        self.assertIn('SupplementaryGroups=eightwest-inquiry-queue\n', unit)
        self.assertIn('ReadWritePaths=/srv/8west/www/8westit.com/shared/inquiries/queue\n', unit)
        self.assertIn('InaccessiblePaths=/srv/8west/apps /srv/8west/secrets', unit)
        self.assertNotIn('www-data', unit)

    def test_queue_keeps_its_existing_semantics(self):
        library = (ROOT / 'ops/inquiries.php').read_text(encoding='utf-8')
        # The blocking accept lock, rate/capacity limits, retry backoff, retention and four counters are unchanged.
        self.assertIn("fopen($config['queue'] . '/accept.lock', 'c')", library)
        self.assertIn('flock($lock, LOCK_EX)) throw', library)
        self.assertIn('$ipCount >= 6 || $emailCount >= 4 || $dailyCount >= 100', library)
        self.assertIn('min(3600,60 * 2 ** min(6,$record[\'attempts\']))', library)
        self.assertIn("$stats = ['sent'=>0,'failed'=>0,'pending'=>0,'expired'=>0];", library)
        self.assertIn('LOCK_EX | LOCK_NB', library)
        self.assertIn("=== true", library)
        self.assertNotIn('(bool)$send', library)


if __name__ == '__main__':
    unittest.main()
