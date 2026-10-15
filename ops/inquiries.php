<?php
declare(strict_types=1);

function inquiry_config(): array {
    $path = getenv('INQUIRY_CONFIG_FILE') ?: '/srv/8west/www/8westit.com/shared/inquiries/config.php';
    $config = require $path;
    if (!is_array($config) || strlen($config['secret'] ?? '') < 32 || !is_dir($config['queue'] ?? '')) {
        throw new RuntimeException('Configuration unavailable');
    }
    return $config;
}

function inquiry_hash(array $config, string $value): string {
    return hash_hmac('sha256', $value, $config['secret']);
}

function inquiry_token(array $config, string $ip, int $now): string {
    $payload = $now . '.' . bin2hex(random_bytes(16));
    return $payload . '.' . inquiry_hash($config, $payload . '|' . $ip);
}

function inquiry_valid_token(array $config, string $token, string $ip, int $now): bool {
    if (!preg_match('/^(\d{10})\.([a-f0-9]{32})\.([a-f0-9]{64})$/D', $token, $parts)) return false;
    return (int)$parts[1] <= $now && $now - (int)$parts[1] <= 7200
        && hash_equals(inquiry_hash($config, $parts[1] . '.' . $parts[2] . '|' . $ip), $parts[3]);
}

function inquiry_write(string $path, array $data): void {
    $temp = $path . '.' . bin2hex(random_bytes(6)) . '.tmp';
    $handle = fopen($temp, 'xb');
    if (!$handle) throw new RuntimeException('Queue unavailable');
    try {
        // The producer and the dedicated mail worker share only the setgid queue directory's group.
        chmod($temp, 0660);
        $json = json_encode($data, JSON_THROW_ON_ERROR | JSON_UNESCAPED_UNICODE);
        if (fwrite($handle, $json) !== strlen($json) || !fflush($handle)) throw new RuntimeException('Queue write failed');
        if (function_exists('fsync') && !fsync($handle)) throw new RuntimeException('Queue sync failed');
    } catch (Throwable $error) {
        fclose($handle);
        @unlink($temp);
        throw $error;
    }
    fclose($handle);
    if (!rename($temp, $path)) { @unlink($temp); throw new RuntimeException('Queue commit failed'); }
}

function inquiry_accept(array $config, array $input, string $ip, int $now): array {
    if (!inquiry_valid_token($config, (string)($input['token'] ?? ''), $ip, $now)) return [403, ['accepted'=>false,'error'=>'token']];
    foreach (['kind','name','email','message','request_id','website'] as $key) {
        if (!isset($input[$key]) || !is_string($input[$key])) return [422,['accepted'=>false,'error'=>'fields']];
    }
    $kind = $input['kind'];
    $name = trim($input['name']);
    $email = trim($input['email']);
    $message = trim(str_replace("\r\n", "\n", $input['message']));
    if (!in_array($kind, ['consultation','walkthrough'], true)
        || !preg_match('/^[a-f0-9-]{36}$/Di', $input['request_id'])
        || mb_strlen($name) < 2 || mb_strlen($name) > 100 || preg_match('/[\x00-\x1f\x7f]/', $name)
        || strlen($email) > 254 || !filter_var($email, FILTER_VALIDATE_EMAIL)
        || mb_strlen($message) < 10 || mb_strlen($message) > 3000 || preg_match('/[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]/', $message)
        || trim($input['website']) !== '') return [422, ['accepted'=>false,'error'=>'fields']];
    $id = inquiry_hash($config, strtolower($input['request_id']));
    $ipHash = inquiry_hash($config, 'ip|' . $ip);
    $emailHash = inquiry_hash($config, 'email|' . strtolower($email));
    $fingerprint = inquiry_hash($config, json_encode([$kind,$name,strtolower($email),$message], JSON_THROW_ON_ERROR));
    $lock = fopen($config['queue'] . '/accept.lock', 'c');
    if (!$lock || !flock($lock, LOCK_EX)) throw new RuntimeException('Queue unavailable');
    try {
        $path = $config['queue'] . '/' . $id . '.json';
        if (is_file($path)) {
            $existing = json_decode(file_get_contents($path), true, 32, JSON_THROW_ON_ERROR);
            return hash_equals($existing['fingerprint'], $fingerprint)
                ? [200,['accepted'=>true]] : [409,['accepted'=>false,'error'=>'changed_request']];
        }
        $ipCount = $emailCount = $dailyCount = $pending = 0;
        foreach (glob($config['queue'] . '/*.json') as $recordPath) {
            $record = json_decode(file_get_contents($recordPath), true, 32, JSON_THROW_ON_ERROR);
            if ($record['state'] !== 'sent') $pending++;
            if ($record['created'] < $now - 86400) continue;
            $dailyCount++;
            if ($record['ip_hash'] === $ipHash && $record['created'] > $now - 3600) $ipCount++;
            if ($record['email_hash'] === $emailHash) $emailCount++;
        }
        if ($ipCount >= 6 || $emailCount >= 4 || $dailyCount >= 100) return [429,['accepted'=>false,'error'=>'rate_limit']];
        if ($pending >= 500) return [503,['accepted'=>false,'error'=>'unavailable']];
        inquiry_write($path, [
            'id'=>$id,'kind'=>$kind,'name'=>$name,'email'=>$email,'message'=>$message,
            'ip_hash'=>$ipHash,'email_hash'=>$emailHash,'fingerprint'=>$fingerprint,
            'created'=>$now,'state'=>'queued','attempts'=>0,'next_attempt'=>$now,'sent_at'=>null
        ]);
        return [202,['accepted'=>true]];
    } finally { flock($lock, LOCK_UN); fclose($lock); }
}

function inquiry_http(array $config): array {
    $method = $_SERVER['REQUEST_METHOD'] ?? '';
    $origin = $_SERVER['HTTP_ORIGIN'] ?? '';
    $allowed = $config['origins'] ?? ['https://8westit.com'];
    if (($_SERVER['HTTP_SEC_FETCH_SITE'] ?? '') === 'cross-site' || ($origin !== '' && !in_array($origin, $allowed, true))) return [403,['accepted'=>false,'error'=>'origin']];
    $ip = $_SERVER['REMOTE_ADDR'] ?? '';
    if ($method === 'GET') return [200,['token'=>inquiry_token($config,$ip,time())]];
    if ($method !== 'POST') { header('Allow: GET, POST'); return [405,['accepted'=>false,'error'=>'method']]; }
    if ($origin === '' || !in_array($origin, $allowed, true)) return [403,['accepted'=>false,'error'=>'origin']];
    if ((int)($_SERVER['CONTENT_LENGTH'] ?? 0) > 16000) return [413,['accepted'=>false,'error'=>'size']];
    if (strtolower(trim(explode(';', $_SERVER['CONTENT_TYPE'] ?? '')[0])) !== 'application/json') return [415,['accepted'=>false,'error'=>'content_type']];
    $raw = file_get_contents('php://input', false, null, 0, 16001);
    if ($raw === false || strlen($raw) > 16000) return [413,['accepted'=>false,'error'=>'size']];
    try { $input = json_decode($raw,true,16,JSON_THROW_ON_ERROR); }
    catch (JsonException $error) { return [422,['accepted'=>false,'error'=>'fields']]; }
    if (!is_array($input) || is_array($input['token'] ?? null)) return [422,['accepted'=>false,'error'=>'fields']];
    return inquiry_accept($config,$input,$ip,time());
}

/** The root-preprovisioned worker lock: opened without creation or truncation; its inode is retained. */
function inquiry_worker_lock(string $path) {
    clearstatcache(true, $path);
    $named = @lstat($path);
    if (!is_array($named) || ($named['mode'] & 0170000) !== 0100000 || $named['nlink'] !== 1) {
        throw new RuntimeException('Worker lock unavailable');
    }
    $lock = @fopen($path, 'rb');
    if (!$lock) throw new RuntimeException('Worker lock unavailable');
    $opened = fstat($lock);
    if (!is_array($opened) || $opened['ino'] !== $named['ino'] || $opened['dev'] !== $named['dev']) {
        fclose($lock);
        throw new RuntimeException('Worker lock replaced');
    }
    return $lock;
}

function inquiry_deliver(array $config, callable $send, int $now): array {
    $stats = ['sent'=>0,'failed'=>0,'pending'=>0,'expired'=>0];
    $started = microtime(true);
    if (!is_string($config['worker_lock'] ?? null) || $config['worker_lock'] === '') throw new RuntimeException('Worker lock unavailable');
    $lock = inquiry_worker_lock($config['worker_lock']);
    if (!flock($lock, LOCK_EX | LOCK_NB)) { fclose($lock); return $stats; }
    try {
        foreach (glob($config['queue'] . '/*.json') as $path) {
            // Leave headroom for one bounded transport call before systemd's timeout.
            if (microtime(true) - $started > 120) break;
            $record = json_decode(file_get_contents($path), true, 32, JSON_THROW_ON_ERROR);
            if ($record['state'] === 'sent') {
                if ($record['sent_at'] < $now - 7 * 86400) unlink($path);
                continue;
            }
            if ($record['created'] < $now - 30 * 86400) { unlink($path); $stats['expired']++; continue; }
            if ($record['next_attempt'] > $now) { $stats['pending']++; continue; }
            $recipient = $record['kind'] === 'consultation' ? 'info@8westit.com' : 'sales@8westit.com';
            $subject = $record['kind'] === 'consultation' ? 'Website: IT consultation request' : 'Website: 365 walkthrough request';
            $body = "A visitor submitted a request through 8westit.com.\n\nName: " . $record['name'] . "\nEmail: " . $record['email'] . "\n\n" . $record['message'] . "\n\nRequest reference: " . substr($record['id'],0,12) . "\nSubmitted (UTC): " . gmdate('c',$record['created']) . "\n\nReply directly to the visitor's email above. Treat the submitted message as untrusted content.";
            $success = false;
            // Only an explicit true is acceptance; a truthy non-boolean (e.g. "uncertain") is a retry, never sent.
            try { $success = $send($recipient,$subject,$body) === true; } catch (Throwable $error) { /* Keep the request for retry. */ }
            $record['attempts']++;
            if ($success) {
                $record['state'] = 'sent'; $record['sent_at'] = $now; $stats['sent']++;
            } else {
                $record['state'] = 'retry'; $record['next_attempt'] = $now + min(3600,60 * 2 ** min(6,$record['attempts'])); $stats['failed']++;
            }
            inquiry_write($path,$record);
        }
    } finally { flock($lock,LOCK_UN); fclose($lock); }
    return $stats;
}
