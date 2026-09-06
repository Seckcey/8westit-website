<?php
declare(strict_types=1);
require dirname(__DIR__) . '/ops/inquiries.php';
$config = ['secret'=>str_repeat('test-only-',8),'queue'=>$argv[1]];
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
echo "PASS $checks inquiry checks\n";
