<?php
declare(strict_types=1);
require dirname(__DIR__) . '/ops/inquiries.php';
require dirname(__DIR__) . '/ops/inquiry-transport.php';
// argv[1]: a throwaway queue directory; argv[2]: a preprovisioned empty worker lock OUTSIDE the queue.
$config = ['secret'=>str_repeat('test-only-',8),'queue'=>$argv[1],'worker_lock'=>$argv[2]];
$now = 1790000000; $ip = '192.0.2.1';
$token = inquiry_token($config,$ip,$now);
$base = ['token'=>$token,'kind'=>'consultation','name'=>'Example Visitor','email'=>'visitor@example.invalid','message'=>'This is an automated local test request.','website'=>'','request_id'=>'00000000-0000-4000-8000-000000000001'];
$checks = 0;
function check(bool $ok, string $name): void { global $checks; if (!$ok) throw new RuntimeException($name); $checks++; }
check(inquiry_valid_token($config,$token,$ip,$now+20),'token valid');
check(!inquiry_valid_token($config,$token,'192.0.2.2',$now+20),'IP binding');
check(!inquiry_valid_token($config,$token,$ip,$now+7201),'token expiry');
check(!inquiry_valid_token($config,$token,$ip,$now-1),'future token');
check(!inquiry_valid_token($config,$token.'0',$ip,$now),'token tampering');
foreach ([['email',"bad\r\nBcc: bad@example.invalid"],['name',"Name\nInjected"],['message','short'],['message',str_repeat('a',3001)],['kind','arbitrary-recipient'],['request_id','../../outside.json'],['website','spam.example'],['name',[]]] as [$key,$value]) {
    $input=$base; $input[$key]=$value;
    check(inquiry_accept($config,$input,$ip,$now)[0]===422,'reject invalid '.$key);
}
check(inquiry_accept($config,$base,$ip,$now)[0]===202,'durable acceptance');
check(count(glob($config['queue'].'/*.json'))===1,'one queue entry');
check(inquiry_accept($config,$base,$ip,$now)[0]===200,'idempotent retry');
$changed=$base; $changed['message'].=' Changed.';
check(inquiry_accept($config,$changed,$ip,$now)[0]===409,'changed duplicate rejected');
$records=glob($config['queue'].'/*.json');
$record=json_decode(file_get_contents($records[0]),true);
check(!str_contains(file_get_contents($records[0]),$ip),'no raw IP stored');
check($record['message']===$base['message'],'saved exact request');
check(inquiry_deliver($config,fn()=>false,$now)['failed']===1,'failure retained');
$record=json_decode(file_get_contents($records[0]),true);
check($record['state']==='retry' && $record['attempts']===1,'retry state');
$sent=[];
$send=function($to,$subject,$body)use(&$sent){$sent[]=[$to,$subject,$body];return true;};
check(inquiry_deliver($config,$send,$now+1)['pending']===1 && count($sent)===0,'backoff respected');
check(inquiry_deliver($config,$send,$now+121)['sent']===1,'retry delivery');
check($sent[0][0]==='info@8westit.com','fixed consultation recipient');
check(str_contains($sent[0][2],'visitor@example.invalid'),'reply address included');
inquiry_deliver($config,$send,$now+122);
check(count($sent)===1,'already sent skipped');
for($i=2;$i<=4;$i++) { $input=$base;$input['request_id']=sprintf('00000000-0000-4000-8000-%012d',$i);check(inquiry_accept($config,$input,$ip,$now)[0]===202,'under rate cap'); }
$input['request_id']='00000000-0000-4000-8000-000000000005';
check(inquiry_accept($config,$input,$ip,$now)[0]===429,'email rate cap');
$input['kind']='walkthrough';$input['email']='second@example.invalid';
check(inquiry_accept($config,$input,$ip,$now)[0]===202,'walkthrough accepted');
inquiry_deliver($config,$send,$now+130);
check(count(array_filter($sent,fn($mail)=>$mail[0]==='sales@8westit.com'))===1,'fixed walkthrough recipient');
inquiry_deliver($config,$send,$now+8*86400);
check(count(glob($config['queue'].'/*.json'))===0,'sent retention cleanup');
$base['token']=inquiry_token($config,$ip,$now+9*86400);
check(inquiry_accept($config,$base,$ip,$now+9*86400)[0]===202,'new request after retention');
check(inquiry_deliver($config,fn()=>false,$now+40*86400)['expired']===1,'undelivered retention cleanup');

// W-a: shared-queue record mode, the root-preprovisioned worker lock and the accepted-only boolean.
$base['request_id']='00000000-0000-4000-8000-000000000010';
$base['token']=inquiry_token($config,'192.0.2.9',$now+50*86400);
check(inquiry_accept($config,$base,'192.0.2.9',$now+50*86400)[0]===202,'W-a intake still accepted');
$records=glob($config['queue'].'/*.json');
check(count($records)===1 && (fileperms($records[0]) & 0777)===0660,'records are shared with the queue group only');
$asked=0;
$uncertain=function()use(&$asked){$asked++;return 'uncertain';};
$stats=inquiry_deliver($config,$uncertain,$now+50*86400);
$record=json_decode(file_get_contents($records[0]),true);
check($asked===1 && $stats['failed']===1 && $stats['sent']===0 && $record['state']==='retry','a truthy uncertain string is a retry, never sent');
check(inquiry_deliver($config,function(){throw new RuntimeException('transport exception');},$now+51*86400)['failed']===1,'an exception keeps the retry');
check(array_keys($stats)===['sent','failed','pending','expired'],'the four counters are unchanged');
$held=fopen($config['worker_lock'],'rb'); flock($held,LOCK_EX);
$asked=0;
$stats=inquiry_deliver($config,fn()=>true,$now+52*86400);
check($asked===0 && $stats===['sent'=>0,'failed'=>0,'pending'=>0,'expired'=>0],'a held worker lock skips the run without sending');
flock($held,LOCK_UN); fclose($held);
function refused(callable $call): bool { try { $call(); } catch (RuntimeException $error) { return true; } return false; }
$missing=$config; $missing['worker_lock']=$config['worker_lock'].'.absent';
check(refused(fn()=>inquiry_deliver($missing,fn()=>true,$now)) && !file_exists($missing['worker_lock']),'a missing worker lock refuses and is never created');
$noLock=$config; unset($noLock['worker_lock']);
check(refused(fn()=>inquiry_deliver($noLock,fn()=>true,$now)) && !file_exists($config['queue'].'/worker.lock'),'the queue-local legacy lock is not a fallback');
check(inquiry_deliver($config,fn()=>true,$now+53*86400)['sent']===1,'explicit true is acceptance');

// Synthetic transport outcomes through an injected request function; no network, provider or credential.
$transport=['tenant_id'=>'00000000-0000-4000-8000-000000000000','client_id'=>'00000000-0000-4000-8000-000000000001',
    'client_secret'=>'synthetic-not-a-secret','sender'=>'inquiries@example.invalid'];
$tokenOk=['complete'=>true,'http'=>200,'body'=>'{"access_token":"synthetic"}'];
$calls=[];
$post=function(string $url,array $headers,string $payload)use(&$calls,$tokenOk){$calls[]=$url;return str_contains($url,'/token')?$tokenOk:['complete'=>true,'http'=>202,'body'=>''];};
check(inquiry_mail_send($transport,'info@8westit.com','s','b',$post)==='accepted' && count($calls)===2,'202 is provider acceptance');
check(inquiry_mail_send($transport,'sales@8westit.com','s','b',fn($u)=>str_contains($u,'/token')?['complete'=>false,'http'=>0,'body'=>'']:throw new RuntimeException('no send'))==='not_sent','token failure never attempts sendMail');
check(inquiry_mail_send($transport,'info@8westit.com','s','b',fn($u)=>str_contains($u,'/token')?$tokenOk:['complete'=>true,'http'=>500,'body'=>''])==='uncertain','a non-202 response is uncertain');
check(inquiry_mail_send($transport,'info@8westit.com','s','b',fn($u)=>str_contains($u,'/token')?$tokenOk:throw new RuntimeException('timeout'))==='uncertain','a send exception is uncertain');
check(refused(fn()=>inquiry_mail_send($transport,'attacker@example.invalid','s','b',$post)),'recipients stay fixed');
check(inquiry_transport_accepted('accepted') && !inquiry_transport_accepted('uncertain') && !inquiry_transport_accepted('not_sent'),'only accepted is true');
foreach ([['transport'=>$transport+['extra'=>1]],['transport'=>array_merge($transport,['client_id'=>'x'])],['mail'=>$transport]] as $bad) {
    check(refused(fn()=>inquiry_mail_validate_transport($bad)),'closed transport schema');
}
check(inquiry_mail_validate_transport(['transport'=>$transport])===$transport,'valid transport shape');
echo "PASS $checks inquiry checks\n";
