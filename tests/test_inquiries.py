"""Exercise intake and delivery without sending email."""
import shutil
import json
import os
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

    @unittest.skipUnless(shutil.which('php'), 'PHP runtime required')
    def test_worker_preserves_website_config_when_mailer_defines_global_config(self):
        with tempfile.TemporaryDirectory(prefix='8west-worker-tests-') as directory:
            test_root = Path(directory)
            queue = test_root / 'queue'
            queue.mkdir()
            config = test_root / 'config.php'
            # A mailer bootstrap may define $config in the including file's scope.
            mailer = test_root / 'mailer.php'
            mailer.write_text("<?php $config=['mail'=>'transport']; function mail_send($to,$subject,$body,&$error){global $config; return $config['mail']==='transport' && $to==='info@8westit.com';}")
            config.write_text("<?php return ['secret'=>str_repeat('test-only-',8),'queue'=>" + json.dumps(queue.as_posix()) + "];" )
            shutil.copyfile(ROOT / 'ops/inquiries.php', test_root / 'inquiries.php')
            source = (ROOT / 'ops/deliver-inquiries.php').read_text()
            source = source.replace('/srv/8west/apps/ewid/current/lib/mailer.php', mailer.as_posix())
            worker = test_root / 'worker.php'
            worker.write_text(source)
            record = {'id':'test','kind':'consultation','name':'Test','email':'test@example.invalid','message':'Local worker test','created':1790000000,'state':'queued','attempts':0,'next_attempt':0,'sent_at':None}
            import time
            record['created'] = int(time.time())
            record_path = queue / 'test.json'
            record_path.write_text(json.dumps(record))
            env = dict(os.environ, INQUIRY_CONFIG_FILE=str(config))
            result = subprocess.run(['php',str(worker)],capture_output=True,text=True,env=env)
            self.assertEqual(result.returncode,0,result.stdout+result.stderr)
            self.assertEqual(json.loads(result.stdout)['sent'],1)
            self.assertEqual(json.loads(record_path.read_text())['state'],'sent')
            self.assertEqual(result.stderr,'')
