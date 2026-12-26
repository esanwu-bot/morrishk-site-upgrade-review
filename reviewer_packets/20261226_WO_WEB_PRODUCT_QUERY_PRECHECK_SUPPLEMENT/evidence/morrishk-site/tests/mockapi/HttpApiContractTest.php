<?php

namespace tests\mockapi;

use yii\caching\ArrayCache;

/**
 * WP-01 / WP-03 / WP-05：/api/v1 端到端 HTTP 契约（进程内完整 Yii2 请求管道 + JSON 格式化）。
 */
class HttpApiContractTest extends ApiHttpTestCase
{
    public function testTestConfigNeverRegistersDatabaseOrMailer(): void
    {
        $config = require dirname(__DIR__, 2) . '/config/api-test.php';
        $this->assertArrayNotHasKey('db', $config['components']);
        $this->assertArrayNotHasKey('mailer', $config['components']);

        $res = $this->callApi('GET', '/api/v1/health');
        $this->assertFalse($res['app_has_db']);
        $this->assertFalse($res['app_has_mailer']);
        $this->assertSame(200, $res['status']);
        $this->assertSame('ok', $res['json']['data']['status']);
        $this->assertSame('down', $res['json']['data']['db']);
        $this->assertFalse($res['json']['data']['db_configured']);
        $this->assertSame('mock', $res['json']['data']['provider']);
        $this->assertTrue($res['json']['data_source']['synthetic']);
    }

    public function testRequestIdHeaderMatchesBodyAndErrorEnvelopeShape(): void
    {
        $res = $this->callApi('GET', '/api/v1/health');
        $this->assertSame(200, $res['status']);
        $this->assertSame(0, $res['json']['code']);
        $this->assertRegExp('/^req_[0-9a-f]{16}$/', $res['json']['request_id']);
        // headers->toArray() 值为数组
        $hdr = array_change_key_case($res['headers'], CASE_LOWER);
        $this->assertSame([$res['json']['request_id']], $hdr['x-request-id']);
        $this->assertSame(['no-store'], $hdr['cache-control']);
        // 不开放 CORS
        $this->assertArrayNotHasKey('access-control-allow-origin', $hdr);

        $notFoundRoute = $this->callApi('GET', '/api/v1/does-not-exist');
        $this->assertSame(404, $notFoundRoute['status']);
        $this->assertSame(40401, $notFoundRoute['json']['code']);
        $this->assertSame('Not found', $notFoundRoute['json']['message']);
        $this->assertArrayHasKey('request_id', $notFoundRoute['json']);
        $this->assertStringNotContainsString('<html', strtolower($notFoundRoute['raw']));
    }

    public function testHomeSearchDetailContractsAndPublicationFiltering(): void
    {
        $home = $this->callApi('GET', '/api/v1/home?locale=en');
        $this->assertSame(200, $home['status']);
        $this->assertTrue($home['json']['data_source']['synthetic']);
        $this->assertSame('mock', $home['json']['data_source']['provider']);
        $homeRaw = $home['raw'];
        $this->assertStringContainsString('SYNTH-LM358-001', $homeRaw);
        foreach (['SYNTH-PEND-BOTH-002', 'SYNTH-PEND-BRAND-003', 'SYNTH-PEND-MPN-004', 'SYNTH-ILLEGAL-011', 'SYNTH-MULTIDOC-012', 'document_id'] as $bad) {
            $this->assertStringNotContainsString($bad, $homeRaw, "Home must not leak $bad");
        }

        $badLocale = $this->callApi('GET', '/api/v1/home?locale=xx');
        $this->assertSame(400, $badLocale['status']);
        $this->assertNotEmpty($badLocale['json']['data']['fields']);

        $search = $this->callApi('GET', '/api/v1/search?q=SYNTH&limit=20');
        $this->assertSame(200, $search['status']);
        // meta 在 Envelope 顶层（与 client.ts 契约一致）
        $this->assertArrayHasKey('meta', $search['json']);
        $this->assertArrayHasKey('cursor', $search['json']['meta']);
        $this->assertArrayHasKey('has_more', $search['json']['meta']['cursor']);
        $this->assertArrayNotHasKey('engine', $search['json']['meta']);
        $this->assertTrue($search['json']['data_source']['synthetic']);
        foreach (['SYNTH-PEND-BOTH-002', 'SYNTH-PEND-BRAND-003', 'SYNTH-PEND-MPN-004', 'SYNTH-ILLEGAL-011', 'SYNTH-MULTIDOC-012', 'document_id', 'uid-synth'] as $bad) {
            $this->assertStringNotContainsString($bad, $search['raw'], "Search must not leak $bad");
        }

        // 未批准 MPN 直接搜索返回 200 空结果，不泄露存在性
        $pendSearch = $this->callApi('GET', '/api/v1/search?q=SYNTH-PEND');
        $this->assertSame(200, $pendSearch['status']);
        $this->assertSame(0, $pendSearch['json']['data']['total_estimate']);
        $this->assertSame([], $pendSearch['json']['data']['items']);

        // brand 重复参数与 brand[] 两种形式均支持
        $brandRepeat = $this->callApi('GET', '/api/v1/search?q=SYNTH&brand=synth-analog&brand=other');
        $this->assertSame(200, $brandRepeat['status']);
        $this->assertGreaterThan(0, $brandRepeat['json']['data']['total_estimate']);

        // 非法搜索参数 400 + data.fields
        $badSearch = $this->callApi('GET', '/api/v1/search?limit=0&sort=hack&cursor=bad');
        $this->assertSame(400, $badSearch['status']);
        $this->assertSame(40001, $badSearch['json']['code']);
        $this->assertGreaterThanOrEqual(3, count($badSearch['json']['data']['fields']));

        // 详情正常 + 特殊字符 MPN 单次解码
        $detail = $this->callApi('GET', '/api/v1/models/SYNTH-LM358-001');
        $this->assertSame(200, $detail['status']);
        $this->assertSame('SYNTH-LM358-001', $detail['json']['data']['mpn']);
        $this->assertSame('rev-synth-1.0', $detail['json']['data']['document_version']);

        $special = $this->callApi('GET', '/api/v1/models/' . rawurlencode('SYNTH-SPECIAL+1/2'));
        $this->assertSame(200, $special['status']);
        $this->assertSame('SYNTH-SPECIAL+1/2', $special['json']['data']['mpn']);
        $this->assertArrayNotHasKey('price', $special['json']['data']);

        $opt = $this->callApi('GET', '/api/v1/models/SYNTH-OPTO-005');
        $this->assertSame(200, $opt['status']);
        $this->assertArrayHasKey('document_version', $opt['json']['data']);
        $this->assertNull($opt['json']['data']['document_version']);
        $this->assertNull($opt['json']['data']['image_url']);
        $this->assertNull($opt['json']['data']['package']);

        foreach (['SYNTH-PEND-BOTH-002', 'SYNTH-PEND-BRAND-003', 'SYNTH-PEND-MPN-004', 'SYNTH-ILLEGAL-011', 'SYNTH-MULTIDOC-012', 'NO-SUCH-PART'] as $mpn) {
            $r = $this->callApi('GET', '/api/v1/models/' . rawurlencode($mpn));
            $this->assertSame(404, $r['status']);
            $this->assertSame(40401, $r['json']['code']);
            $this->assertSame('Not found', $r['json']['message']);
            $this->assertStringNotContainsString('PENDING', $r['raw']);
            $this->assertStringNotContainsString('ambiguous', strtolower($r['raw']));
        }

        // 工单明确不在首期范围的端点一律 404 JSON
        foreach (['/api/v1/models', '/api/v1/suggest?prefix=LM', '/api/v1/categories/analog-ics', '/api/v1/inquiries/MR-261225-000001'] as $outOfScope) {
            $r = $this->callApi('GET', $outOfScope);
            $this->assertSame(404, $r['status'], "$outOfScope must remain unimplemented (404)");
            $this->assertNotNull($r['json']);
        }
    }

    public function testScenarioMatrixSyn006ThroughSyn010(): void
    {
        // SYN-006：空结果集 = 200 空状态，不是 Provider 错误
        $empty = $this->callApi('GET', '/api/v1/search?q=SYNTH', null, [], ['mockScenario' => 'empty']);
        $this->assertSame(200, $empty['status']);
        $this->assertSame(0, $empty['json']['data']['total_estimate']);
        $this->assertSame('none', $empty['json']['meta']['match_level']);
        $this->assertSame([], $empty['logs'], 'Empty result must not write error logs');

        $cases = [
            'timeout' => ['corr-synth-007-timeout', 'timeout'],
            'auth' => ['corr-synth-008-auth', 'auth'],
            'forbidden' => ['corr-synth-009-forbidden', 'forbidden'],
            'malformed' => ['corr-synth-010-protocol', 'protocol'],
        ];
        foreach ($cases as $scenario => $expect) {
            foreach (['/api/v1/search?q=SYNTH', '/api/v1/home?locale=en', '/api/v1/models/SYNTH-LM358-001'] as $uri) {
                $res = $this->callApi('GET', $uri, null, [], ['mockScenario' => $scenario]);
                $this->assertSame(503, $res['status'], "$scenario $uri must return HTTP 503");
                $this->assertSame(50301, $res['json']['code']);
                $this->assertSame('Service temporarily unavailable', $res['json']['message']);
                // 上游 correlation_id 只进服务端日志，不进浏览器响应
                $this->assertStringNotContainsString($expect[0], $res['raw']);
                $this->assertStringNotContainsString('SYNTH-DOC-', $res['raw']);
                $this->assertNotNull($res['json']['request_id']);

                // 日志存在且可按 request_id / correlation_id 关联，且严格在白名单内
                $matched = array_values(array_filter($res['logs'], function ($row) use ($res) {
                    return ($row['request_id'] ?? '') === $res['json']['request_id'];
                }));
                $this->assertNotEmpty($matched, "$scenario $uri should write audit log with matching request_id");
                $logRow = $matched[0];
                $this->assertSame($expect[0], $logRow['correlation_id']);
                $this->assertSame($expect[1], $logRow['error_category']);
                $this->assertSame(503, $logRow['status']);
            }
        }

        // 非法 MOCK_SCENARIO 配置 fail-closed 为 503 而非静默回落 normal
        $unknown = $this->callApi('GET', '/api/v1/search?q=SYNTH', null, [], ['mockScenario' => 'made-up']);
        $this->assertSame(503, $unknown['status']);
        $this->assertSame(50301, $unknown['json']['code']);
    }

    public function testDsbitSelectionAndFlagFailClosedOverHttp(): void
    {
        foreach ([
            ['productDataProvider' => 'dsbit', 'dsbitReadEnabledFlag' => false],
            ['productDataProvider' => 'mock', 'dsbitReadEnabledFlag' => true],
        ] as $overrides) {
            $overrides['mockScenario'] = 'normal';
            foreach (['/api/v1/home?locale=en', '/api/v1/search?q=SYNTH', '/api/v1/models/SYNTH-LM358-001'] as $uri) {
                $res = $this->callApi('GET', $uri, null, [], $overrides);
                $this->assertSame(503, $res['status']);
                $this->assertSame(50301, $res['json']['code']);
                $this->assertStringNotContainsString('SYNTH-LM358-001"', $res['raw']);
            }
            // health 无上游依赖仍存活，非敏感摘要明确标出禁用状态
            $health = $this->callApi('GET', '/api/v1/health', null, [], $overrides);
            $this->assertSame(200, $health['status']);
            $this->assertSame('dsbit(disabled)', $health['json']['data']['provider']);
        }
    }

    public function testInquiryDeterministicSyntheticAndValidation(): void
    {
        $sharedCache = new ArrayCache();
        $payload = [
            'email' => 'buyer@example.test',
            'company' => 'Synthetic Buyer Ltd',
            'consent' => true,
            'lang' => 'en',
            'items' => [
                ['mpn' => 'SYNTH-LM358-001', 'qty' => 100],
                ['mpn' => 'SYNTH-PEND-BOTH-002', 'qty' => 50],
            ],
        ];
        $headers = ['Idempotency-Key' => 'SYNTH-KEY-0001'];
        $r1 = $this->callApi('POST', '/api/v1/inquiries', $payload, $headers, [], null, $sharedCache);
        $r2 = $this->callApi('POST', '/api/v1/inquiries', $payload, $headers, [], null, $sharedCache);
        $this->assertSame(201, $r1['status'], 'First submission must return HTTP 201');
        $this->assertSame(0, $r1['json']['code']);
        $this->assertSame(200, $r2['status'], 'Same Idempotency-Key replay within 24h must return HTTP 200');
        $this->assertSame($r1['json']['data'], $r2['json']['data'], 'Replay must return the first result');
        $d = $r1['json']['data'];
        $this->assertRegExp('/^MR-261225-\d{6}$/', $d['lead_no']);
        $this->assertSame('new', $d['status']);
        $this->assertSame(2, $d['item_count']);
        $this->assertSame(1, $d['matched_count'], 'Only public MPNs count as matched; PENDING items must not match');
        $this->assertTrue($r1['json']['data_source']['synthetic']);
        $this->assertTrue($r2['json']['data_source']['synthetic']);
        $this->assertSame('bypass', $r2['json']['data_source']['cache_status']);
        // 原始 email/company 不写入日志
        $this->assertStringNotContainsString('buyer@example.test', json_encode($r1['logs']));
        $this->assertStringNotContainsString('Synthetic Buyer Ltd', json_encode($r1['logs']));

        // SYN-013 不依赖产品故障场景（即使产品 Provider 注入超时，RFQ Mock 仍不回归）
        $duringOutageReplay = $this->callApi('POST', '/api/v1/inquiries', $payload, $headers, ['mockScenario' => 'timeout'], null, $sharedCache);
        $this->assertSame(200, $duringOutageReplay['status']);
        $this->assertSame($d['lead_no'], $duringOutageReplay['json']['data']['lead_no']);

        $duringOutageNew = $this->callApi('POST', '/api/v1/inquiries', [
            'email' => 'outage@example.test', 'company' => 'Outage Buyer', 'consent' => true,
            'items' => [['mpn' => 'SYNTH-OPTO-005', 'qty' => 1]],
        ], ['Idempotency-Key' => 'SYNTH-KEY-0009'], ['mockScenario' => 'timeout'], null, $sharedCache);
        $this->assertSame(201, $duringOutageNew['status']);
        $this->assertNotSame($d['lead_no'], $duringOutageNew['json']['data']['lead_no']);

        // 参数错误：缺少 Idempotency-Key / 非 email / consent=false / honeypot 非空
        $bad = $this->callApi('POST', '/api/v1/inquiries', [
            'email' => 'invalid', 'company' => '', 'consent' => false, 'honeypot' => 'bot', 'items' => [],
        ], [], [], null, $sharedCache);
        $this->assertSame(400, $bad['status']);
        $this->assertSame(40001, $bad['json']['code']);
        $this->assertIsArray($bad['json']['data']['fields']);

        // 非法 JSON 请求体 → 统一 JSON 400 ErrorEnvelope（非 HTML 错误页）
        $badJson = $this->callApi('POST', '/api/v1/inquiries', null, $headers, [], '{"items": broken', $sharedCache);
        $this->assertSame(400, $badJson['status']);
        $this->assertNotNull($badJson['json']);
        $this->assertSame(40001, $badJson['json']['code']);
        $this->assertRegExp('/^req_/', $badJson['json']['request_id']);
    }

    public function testInquiryReplayConflictAndFingerprintWindowOverHttp(): void
    {
        $sharedCache = new ArrayCache();
        $payload = [
            'email' => 'buyer@example.test',
            'company' => 'Synthetic Buyer Ltd',
            'consent' => true,
            'lang' => 'en',
            'items' => [
                ['mpn' => 'SYNTH-LM358-001', 'qty' => 100],
                ['mpn' => 'SYNTH-PEND-BOTH-002', 'qty' => 50],
            ],
        ];
        $first = $this->callApi('POST', '/api/v1/inquiries', $payload, ['Idempotency-Key' => 'SYNTH-KEY-0101'], [], null, $sharedCache);
        $this->assertSame(201, $first['status']);
        $leadNo = $first['json']['data']['lead_no'];
        $createdAt = $first['json']['data']['created_at'];

        // 同 key 不同请求体：24h 内仍重放首次结果（HTTP 200），不新建、不 409
        $replayDifferentBody = $this->callApi('POST', '/api/v1/inquiries', [
            'email' => 'changed@example.test',
            'company' => 'Changed Co',
            'consent' => true,
            'items' => [['mpn' => 'SYNTH-OPTO-005', 'qty' => 1]],
        ], ['Idempotency-Key' => 'SYNTH-KEY-0101'], [], null, $sharedCache);
        $this->assertSame(200, $replayDifferentBody['status']);
        $this->assertSame(0, $replayDifferentBody['json']['code']);
        $this->assertSame($first['json']['data'], $replayDifferentBody['json']['data']);

        // 不同 key + 相同业务指纹（邮箱大小写/空白、型号集合顺序/大小写不同）→ 409 + 已有 lead_no
        $conflict = $this->callApi('POST', '/api/v1/inquiries', [
            'email' => '  BUYER@Example.Test ',
            'company' => 'Another Synthetic Co',
            'consent' => true,
            'lang' => 'en',
            'items' => [
                ['mpn' => ' synth-pend-both-002 ', 'qty' => 5],
                ['mpn' => 'SYNTH-LM358-001', 'qty' => 7],
            ],
        ], ['Idempotency-Key' => 'SYNTH-KEY-0102'], [], null, $sharedCache);
        $this->assertSame(409, $conflict['status']);
        $this->assertSame(40901, $conflict['json']['code']);
        $this->assertSame('Duplicate inquiry', $conflict['json']['message']);
        $this->assertSame($leadNo, $conflict['json']['data']['lead_no']);
        $this->assertSame($createdAt, $conflict['json']['data']['created_at']);
        $this->assertRegExp('/^req_[0-9a-f]{16}$/', $conflict['json']['request_id']);
        $this->assertArrayNotHasKey('data_source', $conflict['json']);
        $this->assertStringNotContainsString('BUYER@Example.Test', $conflict['raw']);

        // 409 写入白名单审计日志，类别 duplicate_fingerprint，且不含邮箱原文
        $matched = array_values(array_filter($conflict['logs'], function ($row) use ($conflict) {
            return ($row['request_id'] ?? '') === $conflict['json']['request_id'];
        }));
        $this->assertCount(1, $matched);
        $this->assertSame(409, $matched[0]['status']);
        $this->assertSame('duplicate_fingerprint', $matched[0]['error_category']);
        $this->assertStringNotContainsString('buyer@example.test', strtolower(json_encode($conflict['logs'])));

        // 不同 key + 不同业务指纹 → 新建 201，lead_no 不同
        $fresh = $this->callApi('POST', '/api/v1/inquiries', [
            'email' => 'fresh@example.test',
            'company' => 'Fresh Co',
            'consent' => true,
            'items' => [['mpn' => 'SYNTH-OPTO-005', 'qty' => 1]],
        ], ['Idempotency-Key' => 'SYNTH-KEY-0103'], [], null, $sharedCache);
        $this->assertSame(201, $fresh['status']);
        $this->assertNotSame($leadNo, $fresh['json']['data']['lead_no']);

        // 冲突后原 key 重放仍返回首次结果 200
        $replayAfterConflict = $this->callApi('POST', '/api/v1/inquiries', $payload, ['Idempotency-Key' => 'SYNTH-KEY-0101'], [], null, $sharedCache);
        $this->assertSame(200, $replayAfterConflict['status']);
        $this->assertSame($leadNo, $replayAfterConflict['json']['data']['lead_no']);
    }

    public function testCacheHeaderReportsHitOnRepeatedHttpRequestsWithSharedCache(): void
    {
        $sharedCache = new ArrayCache();
        $r1 = $this->callApi('GET', '/api/v1/models/SYNTH-LM358-001', null, [], [], null, $sharedCache);
        $r2 = $this->callApi('GET', '/api/v1/models/SYNTH-LM358-001', null, [], [], null, $sharedCache);
        $this->assertSame(200, $r1['status']);
        $this->assertSame('miss', $r1['json']['data_source']['cache_status']);
        $this->assertSame('hit', $r2['json']['data_source']['cache_status']);
        $this->assertNotSame($r1['json']['request_id'], $r2['json']['request_id']);
    }
}
