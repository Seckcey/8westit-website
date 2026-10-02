<?php
declare(strict_types=1);
if (PHP_SAPI !== 'cli') { http_response_code(404); exit; }
require_once __DIR__ . '/inquiries.php';
try {
    $websiteInquiryConfig = inquiry_config();
    // Existing protected operator transport. No secret is copied into this release.
    require_once '/srv/8west/apps/ewid/current/lib/mailer.php';
    $stats = inquiry_deliver($websiteInquiryConfig, static function(string $to, string $subject, string $body): bool {
        $error = null;
        return mail_send($to,$subject,$body,$error);
    }, time());
    // Enrollment is a separate durable inbox; an unavailable inbox never loses an inquiry.
    $enrollmentFailed = false;
    if (is_dir(dirname($websiteInquiryConfig['queue']) . '/enrollments')) {
        require_once __DIR__ . '/support-enrollment.php';
        $enrollmentConfig = $websiteInquiryConfig;
        $enrollmentConfig['queue'] = dirname($websiteInquiryConfig['queue']) . '/enrollments';
        $enrollmentStats = support_enrollment_notify($enrollmentConfig, static function(string $to, string $subject, string $body): bool {
            $error = null;
            return mail_send($to,$subject,$body,$error);
        }, time());
        $stats['enrollments'] = $enrollmentStats;
        $enrollmentFailed = $enrollmentStats['failed'] > 0;
    }
    echo json_encode($stats,JSON_THROW_ON_ERROR) . PHP_EOL;
    exit($stats['failed'] || $stats['expired'] || $enrollmentFailed ? 1 : 0);
} catch (Throwable $error) {
    fwrite(STDERR,"Website inquiry delivery unavailable. Inspect the protected queue.\n");
    exit(1);
}
