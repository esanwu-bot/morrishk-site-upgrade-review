<?php

namespace tests\mockapi;

use app\service\products\ArrayInquiryStore;
use app\service\products\CacheInquiryStore;
use app\service\products\InquiryConflictException;
use app\service\products\MockInquiryService;
use app\service\products\ProviderErrorMapper;
use Codeception\Test\Unit;
use yii\caching\ArrayCache;

/**
 * F-03 定向测试：Mock 询盘契约语义（同 key 24h 重放、业务指纹 10 分钟冲突、窗口过期、存储脱敏）。
 */
class InquiryIdempotencyTest extends Unit
{
    private function payload(string $email = 'buyer@example.test', array $mpns = ['SYNTH-LM358-001', 'SYNTH-PEND-BOTH-002']): array
    {
        $items = [];
        foreach ($mpns as $mpn) {
            $items[] = ['mpn' => $mpn, 'qty' => 10];
        }
        return [
            'email' => $email,
            'company' => 'Synthetic Buyer Ltd',
            'consent' => true,
            'lang' => 'en',
            'items' => $items,
        ];
    }

    public function testSameIdempotencyKeyReplaysFirstResultWithin24HoursRegardlessOfPayload(): void
    {
        $now = 1700000000;
        $clock = function () use (&$now) {
            return $now;
        };
        $service = new MockInquiryService(MockInquiryService::DEFAULT_PUBLIC_MPNS, new ArrayInquiryStore(), $clock);

        $first = $service->createSyntheticResult($this->payload(), 'SYNTH-KEY-1001');
        $this->assertFalse($first['replayed']);
        $this->assertRegExp('/^MR-261225-\d{6}$/', $first['data']['lead_no']);
        $this->assertSame('new', $first['data']['status']);
        $this->assertSame(2, $first['data']['item_count']);
        $this->assertSame(1, $first['data']['matched_count']);

        // 同 key 同体：重放首次结果
        $now += 60;
        $replay = $service->createSyntheticResult($this->payload(), 'SYNTH-KEY-1001');
        $this->assertTrue($replay['replayed']);
        $this->assertSame($first['data'], $replay['data']);

        // 同 key 不同体（不同邮箱/型号）：仍返回首次结果，不新建、不冲突
        $differentBody = $this->payload('changed@example.test', ['SYNTH-OPTO-005']);
        $replayDifferent = $service->createSyntheticResult($differentBody, 'SYNTH-KEY-1001');
        $this->assertTrue($replayDifferent['replayed']);
        $this->assertSame($first['data'], $replayDifferent['data']);

        // 23h59m59s 仍在 24h 窗口内
        $now = 1700000000 + 86399;
        $stillReplay = $service->createSyntheticResult($this->payload(), 'SYNTH-KEY-1001');
        $this->assertTrue($stillReplay['replayed']);
        $this->assertSame($first['data'], $stillReplay['data']);

        // 满 24h 后幂等记录失效：不同体按新请求创建（新 lead_no）；同体也重新创建
        $now = 1700000000 + 86400;
        $expired = $service->createSyntheticResult($differentBody, 'SYNTH-KEY-1001');
        $this->assertFalse($expired['replayed']);
        $this->assertNotSame($first['data']['lead_no'], $expired['data']['lead_no']);

        // 兼容入口 createSynthetic 返回响应数据本体
        $compat = $service->createSynthetic($differentBody, 'SYNTH-KEY-1001');
        $this->assertSame($expired['data'], $compat);
    }

    public function testDifferentKeySameFingerprintConflictsWithin10Minutes(): void
    {
        $now = 1700000000;
        $clock = function () use (&$now) {
            return $now;
        };
        $service = new MockInquiryService(MockInquiryService::DEFAULT_PUBLIC_MPNS, new ArrayInquiryStore(), $clock);

        $first = $service->createSyntheticResult($this->payload(), 'SYNTH-KEY-2001');

        // 同邮箱不同大小写/空白 + 相同型号集合不同顺序/大小写 → 同一业务指纹
        $variant = $this->payload('  BUYER@Example.Test ', [' synth-pend-both-002 ', 'SYNTH-LM358-001']);
        $caught = null;
        try {
            $service->createSyntheticResult($variant, 'SYNTH-KEY-2002');
        } catch (InquiryConflictException $e) {
            $caught = $e;
        }
        $this->assertInstanceOf(InquiryConflictException::class, $caught);
        $this->assertSame($first['data']['lead_no'], $caught->leadNo);
        $this->assertSame($first['data']['created_at'], $caught->createdAt);

        // 9m59s 内仍冲突
        $now += 599;
        $caught2 = null;
        try {
            $service->createSyntheticResult($this->payload(), 'SYNTH-KEY-2003');
        } catch (InquiryConflictException $e) {
            $caught2 = $e;
        }
        $this->assertInstanceOf(InquiryConflictException::class, $caught2);
        $this->assertSame($first['data']['lead_no'], $caught2->leadNo);

        // 满 10 分钟后窗口失效：同指纹不同 key 可创建新询盘
        $now += 1;
        $after = $service->createSyntheticResult($variant, 'SYNTH-KEY-2002');
        $this->assertFalse($after['replayed']);
        $this->assertNotSame($first['data']['lead_no'], $after['data']['lead_no']);

        // 不同邮箱（即使型号集合相同）不构成冲突
        $otherEmail = $service->createSyntheticResult($this->payload('other@example.test'), 'SYNTH-KEY-2004');
        $this->assertFalse($otherEmail['replayed']);
        $this->assertNotSame($first['data']['lead_no'], $otherEmail['data']['lead_no']);
    }

    public function testSameKeyReplayTakesPrecedenceOverFingerprintConflict(): void
    {
        $now = 1700000000;
        $clock = function () use (&$now) {
            return $now;
        };
        $service = new MockInquiryService(MockInquiryService::DEFAULT_PUBLIC_MPNS, new ArrayInquiryStore(), $clock);

        $first = $service->createSyntheticResult($this->payload(), 'SYNTH-KEY-2501');
        $now += 10;
        // 同 key 重放：即便其他业务指纹记录存在，也返回首次结果而不是 409
        $replay = $service->createSyntheticResult($this->payload('second@example.test', ['SYNTH-OPTO-005']), 'SYNTH-KEY-2501');
        $this->assertTrue($replay['replayed']);
        $this->assertSame($first['data'], $replay['data']);
    }

    public function testCacheInquiryStorePersistsOnlyHashedKeysAndNoRawPii(): void
    {
        $yiiCache = new ArrayCache();
        $lockDir = sys_get_temp_dir() . DIRECTORY_SEPARATOR . 'morrishk-inq-pii-test-' . bin2hex(random_bytes(4));
        $store = new CacheInquiryStore($yiiCache, $lockDir);
        $clock = function () {
            return 1700000000;
        };
        $payload = $this->payload('secret.buyer@example.test', ['SYNTH-LM358-001']);

        $service = new MockInquiryService(MockInquiryService::DEFAULT_PUBLIC_MPNS, $store, $clock);
        $result = $service->createSyntheticResult($payload, 'SYNTH-KEY-3001');
        $this->assertFalse($result['replayed']);

        // 存储键只含哈希；缓存值不含原始邮箱/型号
        $idemValue = $yiiCache->get('inq_' . sha1('idem:SYNTH-KEY-3001'));
        $this->assertIsArray($idemValue);
        $encoded = json_encode($idemValue);
        $this->assertStringNotContainsString('secret.buyer@example.test', $encoded);
        $this->assertStringNotContainsString('SYNTH-LM358-001', $encoded);

        // 跨服务实例（同一缓存）重放生效
        $service2 = new MockInquiryService(MockInquiryService::DEFAULT_PUBLIC_MPNS, new CacheInquiryStore($yiiCache), $clock);
        $replay = $service2->createSyntheticResult($payload, 'SYNTH-KEY-3001');
        $this->assertTrue($replay['replayed']);
        $this->assertSame($result['data'], $replay['data']);

        // 互斥锁文件不写入邮箱/型号等 PII，也不写入记录内容（flock 锁由内核句柄语义保证）
        foreach (glob($lockDir . DIRECTORY_SEPARATOR . '*.lock') ?: [] as $lockFile) {
            $lockContent = (string) file_get_contents($lockFile);
            $this->assertStringNotContainsString('secret.buyer@example.test', $lockContent);
            $this->assertStringNotContainsString('SYNTH-LM358-001', $lockContent);
            @unlink($lockFile);
        }
        @rmdir($lockDir);
    }

    public function testConflictExceptionMapsTo409EnvelopeCategory(): void
    {
        $mapper = new ProviderErrorMapper();
        $e = new InquiryConflictException('MR-261225-123456', '2026-12-25T00:00:00Z');
        $pub = $mapper->toPublicError($e);
        $this->assertSame(409, $pub['httpStatus']);
        $this->assertSame(ProviderErrorMapper::PUBLIC_CODE_CONFLICT, $pub['code']);
        $this->assertSame(40901, $pub['code']);
        $this->assertSame('Duplicate inquiry', $pub['message']);
        $this->assertSame('duplicate_fingerprint', $pub['category']);
        $this->assertNull($pub['correlation_id']);

        $ctx = $mapper->logContext($e, 'req_test409', 'inquiry/create', 409, 3, 'mock', 'bypass');
        $this->assertSame('duplicate_fingerprint', $ctx['error_category']);
        $this->assertSame(409, $ctx['status']);
        $this->assertArrayNotHasKey('lead_no', $ctx);
    }
}
