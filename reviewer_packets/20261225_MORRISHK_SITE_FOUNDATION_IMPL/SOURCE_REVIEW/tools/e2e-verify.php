<?php

/**
 * Mock-only 端到端验收脚本（仅请求本地 Next.js 与本地 Yii2，不访问任何外部主机）。
 *
 * 用法（PHP 7.4+）：
 *   php tools/e2e-verify.php --mode=real --base=http://127.0.0.1:3000 --api=http://127.0.0.1:8080/api/v1
 * 支持模式：real | timeout | dsbit | mock
 */

$opts = getopt('', ['mode:', 'base:', 'api:']);
$mode = $opts['mode'] ?? 'real';
$base = rtrim($opts['base'] ?? 'http://127.0.0.1:3000', '/');
$api = rtrim($opts['api'] ?? 'http://127.0.0.1:8080/api/v1', '/');

// 防止误配到非本机地址（脚本硬校验只允许 127.0.0.1 / localhost）
foreach ([$base, $api] as $u) {
    $host = parse_url($u, PHP_URL_HOST);
    if (!in_array($host, ['127.0.0.1', 'localhost'], true)) {
        fwrite(STDERR, "Refusing non-loopback target: $u\n");
        exit(2);
    }
}

$failures = [];
$passes = 0;

function check(bool $cond, string $label): void
{
    global $failures, $passes;
    if ($cond) {
        $passes++;
        echo "PASS  $label\n";
    } else {
        $failures[] = $label;
        echo "FAIL  $label\n";
    }
}

function fetchLocal(string $url, string $method = 'GET', ?string $body = null, array $headers = []): array
{
    $hdr = implode("\r\n", $headers);
    $ctx = stream_context_create([
        'http' => [
            'method' => $method,
            'header' => $hdr,
            'content' => $body ?? '',
            'ignore_errors' => true,
            'timeout' => 20,
        ],
        'ssl' => ['verify_peer' => false, 'verify_peer_name' => false],
    ]);
    $raw = file_get_contents($url, false, $ctx);
    $status = 0;
    $respHeaders = $http_response_header ?? [];
    foreach ($respHeaders as $h) {
        if (preg_match('#^HTTP/\S+\s+(\d{3})#', $h, $m)) {
            $status = (int) $m[1];
        }
    }
    $dom = preg_replace('#<script\b[^>]*>.*?</script>#si', '', (string) $raw);
    return ['status' => $status, 'raw' => (string) $raw, 'dom' => (string) $dom, 'headers' => $respHeaders];
}

function fetchApiJson(string $url): array
{
    $r = fetchLocal($url);
    return ['status' => $r['status'], 'json' => json_decode($r['raw'], true), 'raw' => $r['raw']];
}

function postApiJson(string $url, array $payload, array $headers = []): array
{
    $hdrs = array_merge(['Content-Type: application/json'], $headers);
    $r = fetchLocal($url, 'POST', json_encode($payload), $hdrs);
    return ['status' => $r['status'], 'json' => json_decode($r['raw'], true), 'raw' => $r['raw']];
}

function e2eRunId(): string
{
    return date('YmdHis') . '-' . random_int(1000, 9999);
}

echo "=== E2E MODE: $mode (Next=$base, Yii2=$api) ===\n";

if ($mode === 'real') {
    $health = fetchApiJson("$api/health");
    check($health['status'] === 200 && ($health['json']['data']['db_configured'] ?? true) === false, 'Yii2 /health 200 and db_configured=false');

    $home = fetchLocal("$base/");
    check($home['status'] === 200, 'Home HTTP 200');
    check(strpos($home['dom'], 'SYNTHETIC DATA / NOT LIVE DSBIT') !== false, 'Home displays synthetic badge in DOM');
    check(strpos($home['dom'], 'SYNTH-LM358-001') !== false, 'Home recommended section contains SYN-001 from Yii2');
    check(strpos($home['dom'], 'Recommended synthetic parts') !== false && strpos($home['dom'], 'Recommended parts') === false, 'Home is served from Yii2 mock (not build-time builtin mock)');
    foreach (['SYNTH-PEND', 'SYNTH-MULTIDOC', 'SYNTH-ILLEGAL', 'document_id', '127.0.0.1:8080'] as $bad) {
        check(strpos($home['raw'], $bad) === false, "Home raw HTML does not contain '$bad'");
    }

    $list = fetchLocal("$base/products");
    check($list['status'] === 200 && strpos($list['dom'], 'SYNTH-LM358-001') !== false, 'Products list HTTP 200 and contains SYN-001');
    check(strpos($list['dom'], 'SYNTH-PEND') === false, 'Products list DOM excludes PENDING fixtures');

    $d1 = fetchLocal("$base/products/SYNTH-LM358-001");
    check($d1['status'] === 200 && preg_match('#<h1[^>]*>SYNTH-LM358-001</h1>#', $d1['dom']) === 1, 'Detail SYN-001 HTTP 200 with h1');
    check(strpos($d1['dom'], '<dd>rev-synth-1.0</dd>') !== false, 'Detail SYN-001 shows document_version rev-synth-1.0');
    check(strpos($d1['raw'], 'application/ld+json') !== false, 'Detail SYN-001 includes JSON-LD');

    $d5 = fetchLocal("$base/products/SYNTH-OPTO-005");
    check($d5['status'] === 200 && preg_match('#<h1[^>]*>SYNTH-OPTO-005</h1>#', $d5['dom']) === 1, 'Detail SYN-005 HTTP 200');
    check(strpos($d5['dom'], '<dd>Version not provided</dd>') !== false, 'Detail SYN-005 shows Version not provided placeholder');
    check(strpos($d5['dom'], 'No image available') !== false, 'Detail SYN-005 shows missing image placeholder');

    $dSpec = fetchLocal("$base/products/SYNTH-SPECIAL%2B1%2F2");
    check($dSpec['status'] === 200 && strpos($dSpec['dom'], 'SYNTH-SPECIAL+1/2') !== false, 'Special MPN (+ and /) detail roundtrip HTTP 200 and rendered');
    check(strpos($dSpec['dom'], 'application/ld+json') === false || strpos($dSpec['raw'], '"offers"') === false, 'inquiry_only detail JSON-LD omits offers price');

    foreach (['SYNTH-PEND-BOTH-002', 'SYNTH-PEND-BRAND-003', 'SYNTH-PEND-MPN-004', 'SYNTH-ILLEGAL-011', 'SYNTH-MULTIDOC-012'] as $mpn) {
        $r = fetchLocal("$base/products/$mpn");
        $notFoundHit = strpos($r['raw'], 'NEXT_HTTP_ERROR_FALLBACK;404') !== false || strpos($r['dom'], 'Part number not found') !== false;
        check($notFoundHit, "Unapproved detail $mpn uses notFound path");
        check(strpos($r['dom'], ">$mpn</h1>") === false && strpos($r['raw'], 'application/ld+json') === false, "Unapproved detail $mpn has no model H1 or JSON-LD");
        check($r['status'] === 404, "Unapproved detail $mpn returns HTTP 404 (got {$r['status']})");
    }

    $s = fetchLocal("$base/search?q=SYNTH");
    check($s['status'] === 200 && strpos($s['dom'], 'SYNTH-LM358-001') !== false, 'Search SYNTH HTTP 200 with results');
    check(strpos($s['dom'], 'SYNTH-PEND') === false && strpos($s['dom'], 'SYNTH-MULTIDOC') === false, 'Search DOM excludes unapproved fixtures');
    check(strpos($s['raw'], 'name="robots" content="noindex') !== false, 'Search keeps noindex robots meta');

    $sPend = fetchLocal("$base/search?q=SYNTH-PEND");
    check($sPend['status'] === 200 && strpos($sPend['dom'], 'No matching part numbers') !== false, 'Search pending MPN shows empty state, not provider error');

    $cat = fetchLocal("$base/categories/analog-ics");
    check($cat['status'] === 200 && strpos($cat['dom'], 'SYNTH-LM358-001') !== false, 'Category analog-ics HTTP 200 with SYN-001');
    $badCat = fetchLocal("$base/categories/not-a-real-slug");
    check($badCat['status'] === 404, "Unknown category slug returns HTTP 404 (got {$badCat['status']})");

    $sm = fetchLocal("$base/sitemap.xml");
    check($sm['status'] === 200 && strpos($sm['raw'], 'SYNTH-LM358-001') !== false && strpos($sm['raw'], 'SYNTH-OPTO-005') !== false, 'sitemap.xml includes public synthetic MPNs');
    check(strpos($sm['raw'], 'SYNTH-PEND') === false && strpos($sm['raw'], 'SYNTH-MULTIDOC') === false && strpos($sm['raw'], 'STM32F103C8T6') === false, 'sitemap.xml excludes unapproved and build-time mock MPNs');

    $de = fetchLocal("$base/de/products/SYNTH-LM358-001");
    check($de['status'] === 200 && strpos($de['dom'], 'SYNTH-LM358-001') !== false, 'German locale detail page HTTP 200');

    $rfq = fetchLocal("$base/rfq");
    check($rfq['status'] === 200, 'RFQ page HTTP 200');

    // F-03：询盘契约（201 首次 / 200 同 key 重放 / 409 同业务指纹不同 key / 201 新指纹）
    $runId = e2eRunId();
    $inqPayload = [
        'email' => 'e2e-' . strtolower($runId) . '@example.test',
        'company' => 'Synthetic E2E Buyer',
        'consent' => true,
        'lang' => 'en',
        'items' => [
            ['mpn' => 'SYNTH-LM358-001', 'qty' => 10],
            ['mpn' => 'SYNTH-PEND-BOTH-002', 'qty' => 2],
        ],
    ];
    $inq1 = postApiJson("$api/inquiries", $inqPayload, ["Idempotency-Key: SYNTH-E2E-KEY1-$runId"]);
    $leadNo = $inq1['json']['data']['lead_no'] ?? '';
    check($inq1['status'] === 201 && ($inq1['json']['code'] ?? -1) === 0 && preg_match('/^MR-261225-\d{6}$/', $leadNo) === 1, 'Inquiry first submit HTTP 201 with synthetic lead_no');
    check(($inq1['json']['data_source']['synthetic'] ?? false) === true, 'Inquiry response marked synthetic=true');

    $inq2 = postApiJson("$api/inquiries", $inqPayload, ["Idempotency-Key: SYNTH-E2E-KEY1-$runId"]);
    check($inq2['status'] === 200 && ($inq2['json']['data']['lead_no'] ?? '') === $leadNo, 'Inquiry same Idempotency-Key replay HTTP 200 with same lead_no');

    $inq3 = postApiJson("$api/inquiries", [
        'email' => '  ' . strtoupper($inqPayload['email']) . ' ',
        'company' => 'Another Synthetic E2E Buyer',
        'consent' => true,
        'lang' => 'en',
        'items' => [
            ['mpn' => ' synth-pend-both-002 ', 'qty' => 5],
            ['mpn' => 'synth-lm358-001', 'qty' => 7],
        ],
    ], ["Idempotency-Key: SYNTH-E2E-KEY2-$runId"]);
    check($inq3['status'] === 409 && ($inq3['json']['code'] ?? 0) === 40901 && ($inq3['json']['data']['lead_no'] ?? '') === $leadNo, 'Inquiry different key same fingerprint returns HTTP 409 code 40901 with existing lead_no');

    $freshPayload = $inqPayload;
    $freshPayload['email'] = 'e2e-fresh-' . strtolower($runId) . '@example.test';
    $inq4 = postApiJson("$api/inquiries", $freshPayload, ["Idempotency-Key: SYNTH-E2E-KEY3-$runId"]);
    check($inq4['status'] === 201 && ($inq4['json']['data']['lead_no'] ?? '') !== '' && ($inq4['json']['data']['lead_no'] ?? '') !== $leadNo, 'Inquiry different key and fingerprint creates new lead_no HTTP 201');
}

if ($mode === 'timeout') {
    $apiS = fetchApiJson("$api/search?q=SYNTH");
    check($apiS['status'] === 503 && ($apiS['json']['code'] ?? 0) === 50301, 'Yii2 search returns 503 code 50301 under MOCK_SCENARIO=timeout');

    $home = fetchLocal("$base/");
    check(strpos($home['dom'], 'Data source is temporarily unavailable.') !== false, 'Home under timeout shows recoverable upstream error');
    check(strpos($home['dom'], 'Recommended parts') === false && strpos($home['dom'], 'LM358DR') === false && strpos($home['dom'], 'SYNTH-LM358-001') === false, 'Home under timeout does NOT fall back to mock catalog');

    $list = fetchLocal("$base/products");
    check(strpos($list['dom'], 'Data source is temporarily unavailable.') !== false, 'List under timeout shows provider error message');
    check(strpos($list['dom'], 'No parts in this category yet') === false, 'List under timeout does NOT show empty-category state');

    $s = fetchLocal("$base/search?q=SYNTH");
    check(strpos($s['dom'], 'Search is temporarily unavailable') !== false && strpos($s['dom'], 'No matching part numbers') === false, 'Search under timeout distinguishes provider failure from 0 results');

    $d = fetchLocal("$base/products/SYNTH-LM358-001");
    check(strpos($d['raw'], 'NEXT_HTTP_ERROR_FALLBACK;404') === false, 'Detail under timeout is NOT converted into 404/notFound');

    $sm = fetchLocal("$base/sitemap.xml");
    check($sm['status'] === 200 && strpos($sm['raw'], 'SYNTH-LM358-001') === false && strpos($sm['raw'], 'STM32F103C8T6') === false, 'sitemap.xml under timeout has no model detail URLs');

    // SYN-013：产品 Provider 超时不影响 synthetic 询盘
    $runId = e2eRunId();
    $inq = postApiJson("$api/inquiries", [
        'email' => 'e2e-timeout-' . strtolower($runId) . '@example.test',
        'company' => 'Synthetic Timeout Buyer',
        'consent' => true,
        'lang' => 'en',
        'items' => [['mpn' => 'SYNTH-LM358-001', 'qty' => 1]],
    ], ["Idempotency-Key: SYNTH-E2E-TO-$runId"]);
    check($inq['status'] === 201 && ($inq['json']['data_source']['synthetic'] ?? false) === true, 'Inquiry still works (HTTP 201 synthetic) during product provider timeout');
}

if ($mode === 'dsbit') {
    $apiS = fetchApiJson("$api/search?q=SYNTH");
    check($apiS['status'] === 503 && ($apiS['json']['code'] ?? 0) === 50301, 'PRODUCT_DATA_PROVIDER=dsbit returns 503 on Yii2 (no mock fallback)');
    $list = fetchLocal("$base/products");
    check(strpos($list['dom'], 'Data source is temporarily unavailable.') !== false && strpos($list['dom'], 'LM358DR') === false, 'Frontend under dsbit-disabled shows error, never falls back to builtin mock');

    // SYN-013：产品 Provider 禁用时 synthetic 询盘仍独立可用（不读取产品 Provider）
    $runId = e2eRunId();
    $inq = postApiJson("$api/inquiries", [
        'email' => 'e2e-dsbit-' . strtolower($runId) . '@example.test',
        'company' => 'Synthetic Dsbit Buyer',
        'consent' => true,
        'lang' => 'en',
        'items' => [['mpn' => 'SYNTH-LM358-001', 'qty' => 1]],
    ], ["Idempotency-Key: SYNTH-E2E-DS-$runId"]);
    check($inq['status'] === 201 && ($inq['json']['data_source']['synthetic'] ?? false) === true, 'Inquiry still works (HTTP 201 synthetic) while product provider is disabled');
}

if ($mode === 'mock') {
    // 前端独立 mock 模式（Yii2 可完全关闭）
    $home = fetchLocal("$base/");
    check($home['status'] === 200 && strpos($home['dom'], 'Recommended parts') !== false && strpos($home['dom'], 'LM358DR') !== false, 'API_MODE=mock home works with builtin mock catalog');
    check(strpos($home['dom'], 'SYNTHETIC DATA / NOT LIVE DSBIT') !== false, 'API_MODE=mock home shows SyntheticDataNotice');
    $p = fetchLocal("$base/products");
    check($p['status'] === 200 && strpos($p['dom'], 'SYNTH-LM358-001') === false, 'API_MODE=mock products list uses builtin mock without Yii2');
    $s = fetchLocal("$base/search?q=STM32");
    check($s['status'] === 200 && strpos($s['raw'], 'name="robots" content="noindex') !== false, 'API_MODE=mock search works and keeps noindex');
}

echo "=== RESULT: $passes passed, " . count($failures) . " failed ===\n";
exit(count($failures) === 0 ? 0 : 1);
