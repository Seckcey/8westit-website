<?php
declare(strict_types=1);
if (PHP_SAPI !== 'cli') { http_response_code(404); exit; }
require_once __DIR__ . '/inquiries.php';
require_once __DIR__ . '/inquiry-transport.php';
try {
    // Dedicated mail identity and private transport; no ID application import. The producer config is not read.
    $websiteInquiryConfig = inquiry_mail_config();
    $stats = inquiry_deliver($websiteInquiryConfig, static function(string $to, string $subject, string $body) use ($websiteInquiryConfig): bool {
        return inquiry_transport_accepted(inquiry_mail_send($websiteInquiryConfig['transport'], $to, $subject, $body));
    }, time());
    echo json_encode($stats,JSON_THROW_ON_ERROR) . PHP_EOL;
    exit($stats['failed'] || $stats['expired'] ? 1 : 0);
} catch (Throwable $error) {
    fwrite(STDERR,"Website inquiry delivery unavailable. Inspect the protected queue.\n");
    exit(1);
}
