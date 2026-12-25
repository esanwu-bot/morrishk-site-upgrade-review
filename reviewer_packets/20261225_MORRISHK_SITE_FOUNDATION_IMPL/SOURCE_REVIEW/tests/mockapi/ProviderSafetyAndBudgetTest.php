<?php

namespace tests\mockapi;

use app\service\dsbit\DisabledDsBitProductProvider;
use app\service\products\ArrayProductCache;
use app\service\products\MockProductViewRepository;
use app\service\products\ProductCache;
use app\service\products\ProductServiceFactory;
use app\service\products\ProviderAuthException;
use app\service\products\ProviderCallBudget;
use app\service\products\ProviderConfigException;
use app\service\products\ProviderForbiddenException;
use app\service\products\ProviderProtocolException;
use app\service\products\ProviderTimeoutException;
use Codeception\Test\Unit;
use yii\caching\ArrayCache;

/**
 * WP-06 / AC-14 / AC-15：Provider 禁用保护、缓存前 fail-closed 与 fake 总超时预算。
 */
class ProviderSafetyAndBudgetTest extends Unit
{
    /** 记录缓存 get 是否被调用（证明真实 Provider 配置下在读缓存之前就 fail-closed） */
    private function spyCache(?int &$getCalls): ProductCache
    {
        $getCalls = 0;
        return new class($getCalls) implements ProductCache {
            private $ref;
            public function __construct(int &$ref) { $this->ref =& $ref; }
            public function get(string $key): ?array { $this->ref++; return ['cached' => true]; }
            public function set(string $key, array $value, int $ttlSeconds, array $documentIds = []): void {}
            public function invalidateDocument(string $documentId): void {}
            public function clear(): void {}
            public function acquireRefreshLock(string $key): ?string { return 'spy-token'; }
            public function releaseRefreshLock(string $key, string $token): void {}
        };
    }

    public function testDisabledDsBitProviderThrowsConfigErrorWithoutSideEffects(): void
    {
        $provider = new DisabledDsBitProductProvider();
        // 零属性（不持有 client/secret/url 配置）
        $this->assertCount(0, get_object_vars($provider));

        $caught = false;
        try {
            $provider->readByDocumentId('SYNTH-DOC-000001');
        } catch (ProviderConfigException $e) {
            $caught = true;
            $this->assertFalse($e->isRetryable());
        }
        $this->assertTrue($caught);
    }

    public function testSelectingDsbitOrFlagBlocksBeforeAnyCacheRead(): void
    {
        $configs = [
            ['productDataProvider' => 'dsbit', 'dsbitReadEnabledFlag' => false, 'mockScenario' => 'normal'],
            ['productDataProvider' => 'mock', 'dsbitReadEnabledFlag' => true, 'mockScenario' => 'normal'],
            ['productDataProvider' => 'unknown_provider', 'dsbitReadEnabledFlag' => false, 'mockScenario' => 'normal'],
        ];
        foreach ($configs as $params) {
            $getCalls = 0;
            $cache = $this->spyCache($getCalls);
            $service = ProductServiceFactory::createViewService($params, new ArrayCache(), $cache);

            foreach ([
                fn () => $service->search(['q' => 'SYNTH']),
                fn () => $service->detail('SYNTH-LM358-001'),
                fn () => $service->home('en', null),
            ] as $call) {
                $thrown = null;
                try {
                    $call();
                } catch (\Throwable $e) {
                    $thrown = $e;
                }
                $this->assertInstanceOf(ProviderConfigException::class, $thrown);
            }
            $this->assertSame(0, $getCalls, 'Disabled provider must fail before reading cache');
        }
    }

    public function testFakeTimeoutRetryBudgetSharesSingle5000msDeadline(): void
    {
        // 场景 1：所有步骤跑满的最坏耗时 = fake Token 500 + 退避 200 + 业务 2×2000 = 4700ms <= 5000ms
        $budget = new ProviderCallBudget(5000);

        // fake Token 模拟（只存在于测试代码）：单独 1 次、500ms、不独立重试、不计入业务读取次数
        $tokenAttempts = 0;
        $tokenTimeoutMs = 500;
        if ($budget->canStart($tokenTimeoutMs, 0)) {
            $tokenAttempts++;
            $budget->consume($tokenTimeoutMs);
        }
        $this->assertSame(1, $tokenAttempts);
        $this->assertSame(500, $budget->elapsedMs());

        // fake 业务读取：单次 2000ms，最多 2 次尝试，第 2 次前退避 200ms，启动前检查共享预算
        $businessAttempts = 0;
        for ($attempt = 1; $attempt <= 2; $attempt++) {
            $backoff = $attempt > 1 ? 200 : 0;
            if (!$budget->canStart(2000, $backoff)) {
                break;
            }
            $budget->consume($backoff);
            $businessAttempts++;
            $budget->consume(2000); // 模拟本次业务读取超时耗尽
        }

        $this->assertSame(2, $businessAttempts);
        $this->assertSame(4700, $budget->elapsedMs());
        $this->assertLessThanOrEqual(5000, $budget->elapsedMs());
        $this->assertSame(300, $budget->remainingMs());

        // 场景 2：剩余预算不足以覆盖退避+下次操作超时时，绝不启动下一次业务尝试
        $budget2 = new ProviderCallBudget(5000);
        $budget2->consume(500); // fake Token 500ms
        $business2 = 0;
        for ($attempt = 1; $attempt <= 2; $attempt++) {
            $backoff = $attempt > 1 ? 200 : 0;
            if (!$budget2->canStart(2000, $backoff)) {
                break;
            }
            $budget2->consume($backoff);
            $business2++;
            // 第 1 次业务读取额外消耗了 350ms（例如慢响应），使第 2 次预算不足：500+2350=2850，剩 2150 < 200+2000=2200
            $budget2->consume($attempt === 1 ? 2350 : 2000);
        }
        $this->assertSame(1, $business2, 'Must not start 2nd business attempt when remaining budget is insufficient');
        $this->assertSame(2850, $budget2->elapsedMs());

        // 场景 3：若剩余预算连 fake Token 的 500ms 都放不下，也不启动 Token 步骤
        $tiny = new ProviderCallBudget(400);
        $this->assertFalse($tiny->canStart(500, 0));
    }

    public function testRetryableClassificationMatchesContract(): void
    {
        $this->assertTrue((new ProviderTimeoutException())->isRetryable());
        $this->assertFalse((new ProviderAuthException())->isRetryable());
        $this->assertFalse((new ProviderForbiddenException())->isRetryable());
        $this->assertFalse((new ProviderProtocolException())->isRetryable());
        $this->assertFalse((new ProviderConfigException())->isRetryable());
    }

    public function testMockScenarioTimeoutConsumesAtMostTwoBusinessAttemptsWithinBudget(): void
    {
        $repo = new MockProductViewRepository('timeout');
        $budgetBefore = microtime(true);
        try {
            $repo->searchPublic(['q' => 'SYNTH']);
            $this->fail('timeout scenario must throw ProviderTimeoutException');
        } catch (ProviderTimeoutException $e) {
            $this->assertSame('corr-synth-007-timeout', $e->getCorrelationId());
            $this->assertTrue($e->isRetryable());
        }
        // 逻辑计时模拟，不产生 2×2000ms 的真实等待（本地执行应极快完成）
        $this->assertLessThan(2.0, microtime(true) - $budgetBefore);
    }
}
