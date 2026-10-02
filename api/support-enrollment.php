<?php
declare(strict_types=1);
ini_set('display_errors','0');
header('Content-Type: application/json; charset=utf-8');
header('Cache-Control: no-store');
header('X-Content-Type-Options: nosniff');
try {
    require_once getenv('SUPPORT_ENROLLMENT_LIBRARY') ?: '/srv/8west/www/8westit.com/current/private/support-enrollment.php';
    [$status,$body] = support_enrollment_http(support_enrollment_config());
    http_response_code($status);
    if ($status === 429) header('Retry-After: 600');
    echo json_encode($body,JSON_THROW_ON_ERROR);
} catch (Throwable) {
    error_log('Support enrollment unavailable');
    http_response_code(503);
    echo '{"accepted":false,"error":"unavailable"}';
}
