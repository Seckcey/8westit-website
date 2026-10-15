<?php
declare(strict_types=1);

/*
 * Independent website inquiry mail transport (W-a). It replaces the absolute ID mailer import: no ID bootstrap,
 * arbitrary URL, fallback sender, local MTA path or producer-readable credential. Delivery keeps the existing
 * at-least-once queue semantics in inquiries.php: only provider acceptance counts as sent; not_sent and
 * uncertain both retry with the existing backoff. No delivery record store, content hash or hold state exists.
 */

const INQUIRY_MAIL_CONFIG_DIR = '/etc/8west/inquiry-mail';
const INQUIRY_MAIL_QUEUE = '/srv/8west/www/8westit.com/shared/inquiries/queue';
const INQUIRY_MAIL_WORKER_LOCK = '/var/lib/8west-inquiry-mail/worker.lock';

/** Fixed worker configuration. The worker never reads the producer's HMAC/queue config. */
function inquiry_mail_config(): array {
    if (!function_exists('posix_geteuid')) throw new RuntimeException('POSIX runtime required');
    $worker = posix_getpwnam('eightwest-inquiry-mail');
    $producer = posix_getpwnam('eightwest-website');
    if (!is_array($worker) || !is_array($producer) || posix_geteuid() !== $worker['uid']
        || posix_getegid() !== $worker['gid'] || $worker['uid'] === $producer['uid']) {
        throw new RuntimeException('Worker identity unavailable');
    }
    $transport = inquiry_mail_transport_config(INQUIRY_MAIL_CONFIG_DIR . '/config.json', $worker['gid']);
    return ['queue' => INQUIRY_MAIL_QUEUE, 'worker_lock' => INQUIRY_MAIL_WORKER_LOCK, 'transport' => $transport];
}

/** Read the root-owned, worker-group-readable transport config through one checked descriptor. */
function inquiry_mail_transport_config(string $path, int $gid): array {
    clearstatcache(true, $path);
    $named = @lstat($path);
    if (!is_array($named) || ($named['mode'] & 0170000) !== 0100000 || $named['uid'] !== 0 || $named['gid'] !== $gid
        || ($named['mode'] & 07777) !== 0640 || $named['nlink'] !== 1 || $named['size'] < 2 || $named['size'] > 16000) {
        throw new RuntimeException('Transport configuration metadata');
    }
    $handle = @fopen($path, 'rb');
    if (!$handle) throw new RuntimeException('Transport configuration unavailable');
    try {
        $opened = fstat($handle);
        if (!is_array($opened) || $opened['ino'] !== $named['ino'] || $opened['dev'] !== $named['dev']) {
            throw new RuntimeException('Transport configuration replaced');
        }
        $raw = stream_get_contents($handle, 16001);
    } finally { fclose($handle); }
    if (!is_string($raw) || strlen($raw) !== $named['size']) throw new RuntimeException('Transport configuration changed');
    $config = json_decode($raw, true, 8, JSON_THROW_ON_ERROR);
    return inquiry_mail_validate_transport($config);
}

function inquiry_mail_validate_transport($config): array {
    if (!is_array($config) || array_keys($config) !== ['transport'] || !is_array($config['transport'])) {
        throw new RuntimeException('Transport configuration schema');
    }
    $transport = $config['transport'];
    if (array_keys($transport) !== ['tenant_id','client_id','client_secret','sender']) {
        throw new RuntimeException('Transport configuration schema');
    }
    foreach (['tenant_id','client_id'] as $key) {
        if (!is_string($transport[$key]) || !preg_match('/^[a-f0-9]{8}-[a-f0-9]{4}-[a-f0-9]{4}-[a-f0-9]{4}-[a-f0-9]{12}$/Di', $transport[$key])) {
            throw new RuntimeException('Transport identity invalid');
        }
    }
    if (!is_string($transport['client_secret']) || strlen($transport['client_secret']) < 16 || strlen($transport['client_secret']) > 4096
        || !is_string($transport['sender']) || strlen($transport['sender']) > 254 || !filter_var($transport['sender'], FILTER_VALIDATE_EMAIL)) {
        throw new RuntimeException('Transport configuration invalid');
    }
    return $transport;
}

/** Bounded, verified TLS to the two fixed Microsoft origins; redirects are never followed. */
function inquiry_mail_post(string $url, array $headers, string $payload): array {
    if (!preg_match('~^https://(?:login\.microsoftonline\.com/[a-f0-9-]+/oauth2/v2\.0/token|graph\.microsoft\.com/v1\.0/users/[^/?#]+/sendMail)$~Di', $url)) {
        throw new RuntimeException('Transport origin refused');
    }
    $handle = curl_init($url);
    if ($handle === false) throw new RuntimeException('Transport unavailable');
    $body = '';
    try {
        curl_setopt_array($handle, [CURLOPT_POST=>true, CURLOPT_HTTPHEADER=>$headers, CURLOPT_POSTFIELDS=>$payload,
            CURLOPT_CONNECTTIMEOUT=>5, CURLOPT_TIMEOUT=>20, CURLOPT_FOLLOWLOCATION=>false,
            CURLOPT_PROTOCOLS=>CURLPROTO_HTTPS, CURLOPT_SSL_VERIFYPEER=>true, CURLOPT_SSL_VERIFYHOST=>2,
            CURLOPT_WRITEFUNCTION=>static function($unused, string $chunk) use (&$body): int {
                if (strlen($body) + strlen($chunk) > 65536) return 0;
                $body .= $chunk; return strlen($chunk);
            }]);
        $ok = curl_exec($handle);
        return ['complete'=>$ok !== false && curl_errno($handle) === 0,
            'http'=>(int)curl_getinfo($handle, CURLINFO_RESPONSE_CODE), 'body'=>$body];
    } finally { curl_close($handle); }
}

/**
 * Explicit outcome: 'accepted' is provider acceptance only (not inbox delivery); 'not_sent' means sendMail was
 * never attempted; 'uncertain' means it may or may not have been accepted. The recipient set is fixed.
 */
function inquiry_mail_send(array $transport, string $to, string $subject, string $body, ?callable $post = null): string {
    if (!in_array($to, ['info@8westit.com','sales@8westit.com'], true)) throw new RuntimeException('Recipient refused');
    $post ??= 'inquiry_mail_post';
    try {
        $tokenResult = $post('https://login.microsoftonline.com/' . rawurlencode($transport['tenant_id']) . '/oauth2/v2.0/token',
            ['Content-Type: application/x-www-form-urlencoded'], http_build_query([
                'grant_type'=>'client_credentials','client_id'=>$transport['client_id'],
                'client_secret'=>$transport['client_secret'],'scope'=>'https://graph.microsoft.com/.default']));
        if (($tokenResult['complete'] ?? false) !== true || ($tokenResult['http'] ?? 0) !== 200) return 'not_sent';
        $tokenData = json_decode((string)($tokenResult['body'] ?? ''), true, 8, JSON_THROW_ON_ERROR);
        $token = is_array($tokenData) ? ($tokenData['access_token'] ?? null) : null;
        if (!is_string($token) || $token === '' || strlen($token) > 16384 || preg_match('/[\r\n]/', $token)) return 'not_sent';
    } catch (Throwable $error) { return 'not_sent'; }
    $payload = json_encode(['message'=>['subject'=>$subject,'body'=>['contentType'=>'Text','content'=>$body],
        'toRecipients'=>[['emailAddress'=>['address'=>$to]]]], 'saveToSentItems'=>true],
        JSON_THROW_ON_ERROR | JSON_UNESCAPED_UNICODE);
    try {
        $result = $post('https://graph.microsoft.com/v1.0/users/' . rawurlencode($transport['sender']) . '/sendMail',
            ['Authorization: Bearer ' . $token,'Content-Type: application/json'], $payload);
        return ($result['complete'] ?? false) === true && ($result['http'] ?? 0) === 202 ? 'accepted' : 'uncertain';
    } catch (Throwable $error) { return 'uncertain'; }
}

/** The strict boolean adapter for the existing queue: only 'accepted' is true; not_sent/uncertain retry. */
function inquiry_transport_accepted(string $outcome): bool {
    return $outcome === 'accepted';
}
