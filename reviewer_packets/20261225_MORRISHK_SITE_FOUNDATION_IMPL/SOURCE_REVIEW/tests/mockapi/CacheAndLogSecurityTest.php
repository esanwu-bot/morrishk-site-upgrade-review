<?php

namespace tests\mockapi;

use app\components\api\ApiLogger;
use app\service\products\ArrayProductCache;
use app\service\products\MockProductViewRepository;
use app\service\products\ProductViewService;
use app\service\products\ProviderErrorMapper;
use app\service\products\ProviderTimeoutException;
use Codeception\Test\Unit;

/**
 * AC-16 / AC-17：缓存安全（TTL、不回退 stale、异常不缓存、单飞锁）与日志脱敏白名单。
 */
class CacheAndLogSecurityTest extends Unit
{
    public function testCacheTtlExpiryNeverServesStaleWhenRefreshFails(): void
    {
        $now = 1700000000000.0;
        $clock = static function () use (&$now) { return $now; };
        $cache = new ArrayProductCache($clock);

        $normalRepo = new MockProductViewRepository('normal');
        $normalService = new ProductViewService($normalRepo, $cache, 'mock', false);

        $first = $normalService->detail('SYNTH-LM358-001');
        $this->assertSame('miss', $first['data_source']['cache_status']);
        $second = $normalService->detail('SYNTH-LM358-001');
        $this->assertSame('hit', $second['data_source']['cache_status']);

        // 在 TTL 内推进时间仍为 hit，且 cached 内容不变化
        $now += 59000;
        $this->assertSame('hit', $normalService->detail('SYNTH-LM358-001')['data_source']['cache_status']);

        // 超过 TTL（60s）后缓存条目被物理删除
        $now += 2000;
        $this->assertNull($cache->get('model:SYNTH-LM358-001'));

        // 过期后上游刷新超时：绝不回退旧缓存，也不把异常写入缓存
        $timeoutService = new ProductViewService(new MockProductViewRepository('timeout'), $cache, 'mock', false);
        $caught = false;
        try {
            $timeoutService->detail('SYNTH-LM358-001');
        } catch (ProviderTimeoutException $e) {
            $caught = true;
        }
        $this->assertTrue($caught, 'Expired cache + timeout provider must throw, never serve stale');
        $this->assertNull($cache->get('model:SYNTH-LM358-001'));

        // 未公开/不存在的条目同样不写入缓存
        $missService = new ProductViewService($normalRepo, $cache, 'mock', false);
        $this->assertNull($missService->detail('SYNTH-PEND-BOTH-002'));
        $this->assertNull($cache->get('model:SYNTH-PEND-BOTH-002'));
    }

    public function testSearchCacheStoresOnlyFilteredPublicResultsAndSingleFlightLock(): void
    {
        $cache = new ArrayProductCache();
        $service = new ProductViewService(new MockProductViewRepository('normal'), $cache, 'mock', false);

        $r1 = $service->search(['q' => 'SYNTH', 'limit' => 50]);
        $this->assertSame('miss', $r1['data_source']['cache_status']);
        $this->assertStringNotContainsString('SYNTH-PEND', json_encode($r1));
        $this->assertStringNotContainsString('SYNTH-MULTIDOC', json_encode($r1));
        $this->assertStringNotContainsString('SYNTH-DOC-', json_encode($r1));

        $r2 = $service->search(['q' => 'SYNTH', 'limit' => 50]);
        $this->assertSame('hit', $r2['data_source']['cache_status']);

        // 按 document_id 主动失效详情缓存
        $service->detail('SYNTH-LM358-001');
        $docId = \app\service\products\MockFixtures::records()[0]['v4']['document_id'];
        $cache->invalidateDocument($docId);
        $this->assertNull($cache->get('model:SYNTH-LM358-001'));

        // 单飞刷新锁：owner token 语义（成功返回唯一 token，持有期间其他请求失败，按 token 释放）
        $token = $cache->acquireRefreshLock('key1');
        $this->assertIsString($token);
        $this->assertNotSame('', $token);
        $this->assertNull($cache->acquireRefreshLock('key1'));
        $cache->releaseRefreshLock('key1', 'wrong-token');
        $this->assertNull($cache->acquireRefreshLock('key1'), 'Wrong owner token must not release the lock');
        $cache->releaseRefreshLock('key1', $token);
        $token2 = $cache->acquireRefreshLock('key1');
        $this->assertIsString($token2);
        $this->assertNotSame($token, $token2);
        $cache->releaseRefreshLock('key1', $token2);
        $this->assertIsString($cache->acquireRefreshLock('key1'));
    }

    public function testErrorMapperHidesProviderDetailsFromPublicEnvelope(): void
    {
        $mapper = new ProviderErrorMapper();
        $e = new ProviderTimeoutException('connect timeout to https://secret-internal.example/v1 with token abc', 'corr-synth-007-timeout');
        $pub = $mapper->toPublicError($e);
        $this->assertSame(503, $pub['httpStatus']);
        $this->assertSame(50301, $pub['code']);
        $this->assertSame('Service temporarily unavailable', $pub['message']);

        $ctx = $mapper->logContext($e, 'req_test123', 'models/view', 503, 42, 'mock', 'bypass');
        $expectedKeys = [
            'time', 'route', 'status', 'duration_ms', 'provider', 'cache_status',
            'request_id', 'correlation_id', 'error_category',
        ];
        sort($expectedKeys);
        $actualKeys = array_keys($ctx);
        sort($actualKeys);
        $this->assertSame($expectedKeys, $actualKeys);
        $this->assertSame('corr-synth-007-timeout', $ctx['correlation_id']);
        $this->assertSame('timeout', $ctx['error_category']);
        $this->assertStringNotContainsString('token', json_encode($ctx));
    }

    public function testApiLoggerStripsNonWhitelistedFieldsInMemoryAndFileModes(): void
    {
        $memoryLogger = new ApiLogger(['memoryMode' => true]);
        $memoryLogger->write([
            'request_id' => 'req_ok',
            'status' => 503,
            'error_category' => 'auth',
            'token' => 'SECRET_TOKEN_SHOULD_NOT_PERSIST',
            'client_secret' => 'secret',
            'url' => 'https://dsbit.internal/read',
            'sql' => 'SELECT * FROM secret',
            'document_id' => 'SYNTH-DOC-000001',
            'correlation_id' => 'corr-1',
        ]);
        $this->assertCount(1, $memoryLogger->records);
        $encoded = json_encode($memoryLogger->records[0]);
        $this->assertStringNotContainsString('SECRET_TOKEN_SHOULD_NOT_PERSIST', $encoded);
        $this->assertStringNotContainsString('client_secret', $encoded);
        $this->assertStringNotContainsString('SYNTH-DOC-', $encoded);
        $this->assertArrayNotHasKey('sql', $memoryLogger->records[0]);
        $this->assertArrayNotHasKey('url', $memoryLogger->records[0]);

        // 文件模式同样只落白名单
        $tmpFile = sys_get_temp_dir() . DIRECTORY_SEPARATOR . 'morrishk-audit-test-' . bin2hex(random_bytes(4)) . '.jsonl';
        try {
            $fileLogger = new ApiLogger(['memoryMode' => false, 'logFile' => $tmpFile]);
            $fileLogger->write([
                'request_id' => 'req_file1', 'status' => 503, 'time' => '2026-12-25T00:00:00Z',
                'password' => 'LEAK_ME_NOT', 'raw_response' => '{"internal":true}',
            ]);
            $content = file_get_contents($tmpFile);
            $this->assertStringNotContainsString('LEAK_ME_NOT', $content);
            $this->assertStringNotContainsString('raw_response', $content);
            $decodedLine = json_decode($content, true);
            ksort($decodedLine);
            $this->assertSame(['request_id' => 'req_file1', 'status' => 503, 'time' => '2026-12-25T00:00:00Z'], $decodedLine);
        } finally {
            if (is_file($tmpFile)) {
                unlink($tmpFile);
            }
        }
    }
}
