<?php
declare(strict_types=1);
// This entry point is public. Configuration, queue and implementation are not.
ini_set('display_errors', '0');
header('Content-Type: application/json; charset=utf-8');
header('Cache-Control: no-store');
header('X-Content-Type-Options: nosniff');
try {
    $library = getenv('INQUIRY_LIBRARY') ?: '/srv/8west/www/8westit.com/current/private/inquiries.php';
    require_once $library;
    [$status, $body] = inquiry_http(inquiry_config());
    http_response_code($status);
    if ($status === 429) header('Retry-After: 600');
    echo json_encode($body, JSON_THROW_ON_ERROR);
} catch (Throwable $error) {
    // Do not put submitted data, transport errors or private paths in responses/logs.
    error_log('Website inquiry: service unavailable');
    http_response_code(503);
    echo '{"accepted":false,"error":"unavailable"}';
}
