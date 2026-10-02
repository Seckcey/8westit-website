import shutil
import subprocess
import tempfile
import unittest
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

class SupportEnrollmentTests(unittest.TestCase):
    @unittest.skipUnless(shutil.which('php'), 'PHP runtime required')
    def test_concurrent_submissions_create_one_request(self):
        code = r'''
require $argv[2];
$c=['queue'=>$argv[1],'secret'=>str_repeat('synthetic-test-',5)];
$i=['token'=>inquiry_token($c,'192.0.2.20',time()),'request_id'=>sprintf('%08x-1111-4111-8111-111111111111',(int)$argv[3]),
'business'=>'Concurrent fixture','name'=>'Test Owner','email'=>'race@example.invalid','message'=>'Concurrent synthetic request.', 'website'=>'','consent'=>'yes'];
echo json_encode(support_enrollment_accept($c,$i,'192.0.2.20',time()));
'''
        with tempfile.TemporaryDirectory(prefix='support-enrollment-race-') as queue:
            processes = [subprocess.Popen(['php','-r',code,queue,str(ROOT/'ops/support-enrollment.php'),str(i)],
                         stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True) for i in range(1,9)]
            responses=[]
            for process in processes:
                stdout,stderr=process.communicate(timeout=20)
                self.assertEqual(process.returncode,0,stderr)
                responses.append(json.loads(stdout))
            self.assertEqual(sum(response[0]==202 for response in responses),1)
            self.assertTrue(all(response[0] in (200,202) for response in responses))
            self.assertEqual(len({response[1]['reference'] for response in responses}),1)
            self.assertEqual(len(list(Path(queue).glob('*.json'))),1)

    @unittest.skipUnless(shutil.which('php'), 'PHP runtime required')
    def test_durable_intake_and_staff_notification(self):
        with tempfile.TemporaryDirectory(prefix='support-enrollment-test-') as queue:
            run = subprocess.run(['php', str(ROOT/'tests/support_enrollment_cases.php'), queue], capture_output=True, text=True)
            self.assertEqual(run.returncode, 0, run.stdout+run.stderr)
            self.assertIn('PASS support enrollment', run.stdout)

    def test_audience_routes(self):
        home = (ROOT/'index.html').read_text(encoding='utf-8')
        choices = (ROOT/'start-here/index.html').read_text(encoding='utf-8')
        business = (ROOT/'business-signup/index.html').read_text(encoding='utf-8')
        self.assertGreaterEqual(home.count('href="/start-here/"'), 3)
        self.assertIn('Customer sign in', home)
        self.assertIn('https://id.8westit.com/signup.php', choices)
        self.assertIn('href="/business-signup/"', choices)
        self.assertIn('data-support-enrollment', business)
        self.assertNotIn('name="plan"', business)
        self.assertNotIn('name="tenant', business)
        self.assertIn('before support is activated', business)
