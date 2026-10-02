<?php
declare(strict_types=1);
require_once __DIR__.'/../ops/support-enrollment.php';
$config=['queue'=>$argv[1],'secret'=>str_repeat('synthetic-test-',5)];
$now=1800000000; $ip='192.0.2.10'; $checks=0;
function enrollment_check(bool $ok,string $name): void { global $checks; $checks++; if (!$ok) throw new RuntimeException($name); }
$input=['token'=>inquiry_token($config,$ip,$now),'request_id'=>'11111111-1111-4111-8111-111111111111',
    'business'=>'Synthetic Business','name'=>'Test Owner','email'=>'owner@example.invalid','message'=>'Synthetic support enrollment test.', 'website'=>'','consent'=>'yes'];
[$status,$body]=support_enrollment_accept($config,$input,$ip,$now);
enrollment_check($status===202 && $body['state']==='pending_review','durable pending request');
$rows=support_enrollment_rows($config); $id=$rows[0]['id'];
enrollment_check(count($rows)===1 && $rows[0]['provider']==='8west' && $rows[0]['review']['state']==='pending','exact provider and review default');
enrollment_check(PHP_OS_FAMILY==='Windows' || (fileperms(support_enrollment_path($config,$id)) & 0777)===0600,'private record permissions on POSIX host');
[$status2,$body2]=support_enrollment_accept($config,$input,$ip,$now);
enrollment_check($status2===200 && $body2===$body,'same request replay');
$other=$input; $other['request_id']='22222222-2222-4222-8222-222222222222';
enrollment_check(support_enrollment_accept($config,$other,$ip,$now)[1]===$body && count(support_enrollment_rows($config))===1,'same content in second tab deduplicated');
$changed=$input; $changed['business']='Changed';
enrollment_check(support_enrollment_accept($config,$changed,$ip,$now)[0]===409,'changed replay refused');
foreach (['provider'=>'other','role'=>'msp_owner','tenant_id'=>'99'] as $key=>$value) {
    $bad=$input; $bad[$key]=$value;
    enrollment_check(support_enrollment_accept($config,$bad,$ip,$now)[0]===422,'unexpected ownership input refused');
}
$bad=$input; $bad['token'].='x';
enrollment_check(support_enrollment_accept($config,$bad,$ip,$now)[0]===403,'token tampering');
enrollment_check(support_enrollment_accept($config,$input,'192.0.2.11',$now)[0]===403,'wrong IP token');
enrollment_check(support_enrollment_accept($config,$input,$ip,$now+7201)[0]===403,'expired token');
$bad=$input; $bad['consent']='no';
enrollment_check(support_enrollment_accept($config,$bad,$ip,$now)[0]===422,'consent required');
$bad=$input; $bad['website']='bot';
enrollment_check(support_enrollment_accept($config,$bad,$ip,$now)[0]===422,'honeypot');
$bad=$input; $bad['business']=['invalid'];
enrollment_check(support_enrollment_accept($config,$bad,$ip,$now)[0]===422,'malformed input');
$sent=[];
$failed=support_enrollment_notify($config,static fn()=>false,$now);
enrollment_check($failed['failed']===1 && support_enrollment_read($config,$id)['review']['state']==='pending','mail failure retains enrollment');
$delivered=support_enrollment_notify($config,static function($to,$subject,$message) use(&$sent,$config,$id): bool {
    // A reviewer can write while SMTP runs; its state must survive delivery completion.
    support_enrollment_locked($config,static function() use($config,$id): void {
        $row=support_enrollment_read($config,$id);$row['review']=['state'=>'declined'];support_enrollment_save($config,$row);
    });
    $sent[]=[$to,$subject,$message];return true;
},$now+3600);
enrollment_check(support_enrollment_read($config,$id)['review']['state']==='declined','mail completion preserves concurrent staff review');
enrollment_check($delivered['sent']===1 && $sent[0][0]==='info@8westit.com' && str_contains($sent[0][2],'support_enrollments.php?request='.$id),'staff review notification only');
enrollment_check(!str_contains($sent[0][2],$input['email']) && !str_contains($sent[0][2],$input['message']),'notification excludes submitted content');
enrollment_check(support_enrollment_notify($config,static fn()=>throw new RuntimeException('must not send'),$now+86400*40)['sent']===0 && count(support_enrollment_rows($config))===1,'delivered request remains durable until reviewed');
file_put_contents($config['queue'].'/partial.tmp','{');
enrollment_check(count(support_enrollment_rows($config))===1,'interrupted temporary write never becomes a request');
try {support_enrollment_read($config,'../outside');enrollment_check(false,'path traversal');} catch (RuntimeException) {enrollment_check(true,'path traversal refused');}
for($i=2;$i<=4;$i++) {
    $new=$input; $new['request_id']=sprintf('%08x-1111-4111-8111-111111111111',$i); $new['message']='Different synthetic support request '.$i;
    enrollment_check(support_enrollment_accept($config,$new,$ip,$now)[0]===202,'within rate');
}
$new['request_id']='99999999-1111-4111-8111-111111111111';$new['message']='Rate limited synthetic request';
enrollment_check(support_enrollment_accept($config,$new,$ip,$now)[0]===429,'email rate limit');
echo "PASS support enrollment: $checks checks\n";
