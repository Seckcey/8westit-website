<?php
/** Private, durable business enrollment inbox. No account or subscription creation. */
declare(strict_types=1);
require_once __DIR__ . '/inquiries.php';

function support_enrollment_config(): array {
    $config = inquiry_config();
    $config['queue'] = dirname($config['queue']) . '/enrollments';
    if (!is_dir($config['queue'])) throw new RuntimeException('Enrollment unavailable');
    return $config;
}

function support_enrollment_locked(array $config, callable $operation): mixed {
    $lock = fopen($config['queue'] . '/enrollment.lock', 'c');
    if (!$lock || !flock($lock, LOCK_EX)) throw new RuntimeException('Enrollment unavailable');
    chmod($config['queue'] . '/enrollment.lock',0600);
    try { return $operation(); }
    finally { flock($lock, LOCK_UN); fclose($lock); }
}

function support_enrollment_path(array $config, string $id): string {
    if (!preg_match('/\A[0-9a-f]{64}\z/D', $id)) throw new RuntimeException('Invalid enrollment reference');
    return $config['queue'] . '/' . $id . '.json';
}

function support_enrollment_read(array $config, string $id): array {
    $path = support_enrollment_path($config, $id);
    if (!is_file($path) || filesize($path) > 20000) throw new RuntimeException('Enrollment unavailable');
    $row = json_decode(file_get_contents($path), true, 24, JSON_THROW_ON_ERROR);
    if (!is_array($row) || ($row['schema_version'] ?? null) !== 1 || ($row['id'] ?? null) !== $id
        || ($row['provider'] ?? null) !== '8west' || !is_array($row['review'] ?? null)
        || !in_array($row['review']['state'] ?? null, ['pending', 'declined', 'creating', 'created'], true)) {
        throw new RuntimeException('Enrollment record unavailable');
    }
    return $row;
}

/** Call while holding enrollment.lock, including changes made by the staff reviewer. */
function support_enrollment_save(array $config, array $row): void {
    inquiry_write(support_enrollment_path($config, $row['id']), $row);
}

function support_enrollment_rows(array $config): array {
    $rows = [];
    foreach (glob($config['queue'] . '/*.json') as $path) {
        $rows[] = support_enrollment_read($config, basename($path, '.json'));
    }
    usort($rows, static fn($a, $b) => $b['created'] <=> $a['created']);
    return $rows;
}

function support_enrollment_accept(array $config, array $input, string $ip, int $now): array {
    $keys = ['token', 'request_id', 'business', 'name', 'email', 'message', 'website', 'consent'];
    if (array_diff(array_keys($input), $keys) || array_diff($keys, array_keys($input))) return [422, ['accepted'=>false,'error'=>'fields']];
    foreach ($keys as $key) if (!is_string($input[$key])) return [422, ['accepted'=>false,'error'=>'fields']];
    if (!inquiry_valid_token($config, $input['token'], $ip, $now)) return [403, ['accepted'=>false,'error'=>'token']];
    $business = trim($input['business']); $name = trim($input['name']);
    $email = mb_strtolower(trim($input['email']));
    $message = trim(str_replace("\r\n", "\n", $input['message']));
    if (!preg_match('/\A[0-9a-f]{8}-[0-9a-f]{4}-4[0-9a-f]{3}-[89ab][0-9a-f]{3}-[0-9a-f]{12}\z/Di', $input['request_id'])
        || mb_strlen($business) < 2 || mb_strlen($business) > 128 || preg_match('/[\x00-\x1f\x7f]/', $business)
        || mb_strlen($name) < 2 || mb_strlen($name) > 100 || preg_match('/[\x00-\x1f\x7f]/', $name)
        || strlen($email) > 190 || !filter_var($email, FILTER_VALIDATE_EMAIL)
        || mb_strlen($message) < 10 || mb_strlen($message) > 3000 || preg_match('/[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]/', $message)
        || trim($input['website']) !== '' || $input['consent'] !== 'yes') return [422, ['accepted'=>false,'error'=>'fields']];
    $id = inquiry_hash($config, 'support-enrollment|' . strtolower($input['request_id']));
    $fingerprint = inquiry_hash($config, json_encode([$business,$name,$email,$message], JSON_THROW_ON_ERROR));
    $ipHash = inquiry_hash($config, 'support-ip|' . $ip);
    $emailHash = inquiry_hash($config, 'support-email|' . $email);
    return support_enrollment_locked($config, static function() use ($config,$id,$fingerprint,$ipHash,$emailHash,$business,$name,$email,$message,$now): array {
        $response = static fn(array $row): array => ['accepted'=>true,'state'=>'pending_review','reference'=>substr($row['id'],0,16)];
        if (is_file(support_enrollment_path($config, $id))) {
            $row = support_enrollment_read($config, $id);
            return hash_equals($row['fingerprint'], $fingerprint) ? [200,$response($row)] : [409,['accepted'=>false,'error'=>'changed_request']];
        }
        $rows = support_enrollment_rows($config); $ipCount = $emailCount = $daily = 0;
        foreach ($rows as $row) {
            // A second tab or a lost browser session cannot create an identical enrollment.
            if (hash_equals($row['fingerprint'], $fingerprint)) return [200,$response($row)];
            if ($row['created'] < $now - 86400) continue;
            $daily++;
            if ($row['ip_hash'] === $ipHash && $row['created'] > $now - 3600) $ipCount++;
            if ($row['email_hash'] === $emailHash) $emailCount++;
        }
        if ($ipCount >= 6 || $emailCount >= 4 || $daily >= 100) return [429,['accepted'=>false,'error'=>'rate_limit']];
        if (count($rows) >= 2000) return [503,['accepted'=>false,'error'=>'unavailable']];
        $row = ['schema_version'=>1,'id'=>$id,'provider'=>'8west','business'=>$business,'name'=>$name,'email'=>$email,'message'=>$message,
            'consent_version'=>'support-review-v1','created'=>$now,'fingerprint'=>$fingerprint,'ip_hash'=>$ipHash,'email_hash'=>$emailHash,
            'notification'=>['state'=>'queued','attempts'=>0,'next_attempt'=>$now], 'review'=>['state'=>'pending']];
        support_enrollment_save($config, $row);
        return [202,$response($row)];
    });
}

function support_enrollment_http(array $config): array {
    $method = $_SERVER['REQUEST_METHOD'] ?? '';
    $origin = $_SERVER['HTTP_ORIGIN'] ?? '';
    $allowed = $config['origins'] ?? ['https://8westit.com'];
    if (($_SERVER['HTTP_SEC_FETCH_SITE'] ?? '') === 'cross-site' || ($origin !== '' && !in_array($origin,$allowed,true))) return [403,['accepted'=>false,'error'=>'origin']];
    $ip = $_SERVER['REMOTE_ADDR'] ?? '';
    if ($method === 'GET') return [200,['token'=>inquiry_token($config,$ip,time())]];
    if ($method !== 'POST') { header('Allow: GET, POST'); return [405,['accepted'=>false,'error'=>'method']]; }
    if (!in_array($origin,$allowed,true)) return [403,['accepted'=>false,'error'=>'origin']];
    if ((int)($_SERVER['CONTENT_LENGTH'] ?? 0) > 16000) return [413,['accepted'=>false,'error'=>'size']];
    if (strtolower(trim(explode(';',$_SERVER['CONTENT_TYPE'] ?? '')[0])) !== 'application/json') return [415,['accepted'=>false,'error'=>'content_type']];
    $raw = file_get_contents('php://input',false,null,0,16001);
    if ($raw === false || strlen($raw) > 16000) return [413,['accepted'=>false,'error'=>'size']];
    try { $input = json_decode($raw,true,16,JSON_THROW_ON_ERROR); }
    catch (JsonException) { return [422,['accepted'=>false,'error'=>'fields']]; }
    return is_array($input) ? support_enrollment_accept($config,$input,$ip,time()) : [422,['accepted'=>false,'error'=>'fields']];
}

/** Staff notification only. Enrollment survives notification failure and is never auto-deleted. */
function support_enrollment_notify(array $config, callable $send, int $now): array {
    $stats = ['sent'=>0,'failed'=>0,'pending'=>0];
    // Claim one notice at a time; network delivery must not block intake or staff review.
    for ($attempts=0; $attempts<2; $attempts++) {
        $claimed = support_enrollment_locked($config, static function() use ($config,$now): ?array {
        foreach (support_enrollment_rows($config) as $row) {
            $notice = $row['notification'];
            if ($notice['state'] === 'sent' || $notice['next_attempt'] > $now) continue;
            $row['notification'] = ['state'=>'sending','attempts'=>$notice['attempts']+1,'next_attempt'=>$now+600,'lease'=>bin2hex(random_bytes(16))];
            support_enrollment_save($config,$row);
            return $row;
        }
        return null;
        });
        if ($claimed === null) break;
        $body = "A business requested 8 West IT support. Review it in Milepost:\nhttps://support.8westit.com/support_enrollments.php?request=" . $claimed['id']
                . "\n\nReference: " . substr($claimed['id'],0,16) . "\nNo customer, subscription, or service activation was created by this request. Sign in as an 8 West IT administrator to review.";
        try { $sent = (bool)$send('info@8westit.com','Business support enrollment awaiting review',$body); }
        catch (Throwable) { $sent = false; }
        support_enrollment_locked($config, static function() use ($config,$claimed,$sent,$now): void {
            $row=support_enrollment_read($config,$claimed['id']);
            if (($row['notification']['lease'] ?? null)!==$claimed['notification']['lease']) return;
            $row['notification'] = ['state'=>$sent?'sent':'retry','attempts'=>$claimed['notification']['attempts'],'next_attempt'=>$now+min(3600,60*2**min(6,$claimed['notification']['attempts']))];
            support_enrollment_save($config,$row);
        });
        $stats[$sent?'sent':'failed']++;
    }
    foreach (support_enrollment_rows($config) as $row) if ($row['notification']['state']!=='sent') $stats['pending']++;
    return $stats;
}
