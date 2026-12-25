<?php

namespace tests\mockapi;

use app\service\products\ArrayProductCache;
use app\service\products\FileProductCache;
use app\service\products\MockProductViewRepository;
use app\service\products\ProductCache;
use app\service\products\ProductView;
use app\service\products\ProductViewRepository;
use app\service\products\ProductViewService;
use app\service\products\ProviderTimeoutException;
use Codeception\Test\Unit;
use yii\caching\ArrayCache;
use yii\caching\FileCache;

/**
 * F-02 定向测试：owner-token 刷新锁、真正 single-flight（等待者不调用仓储）、
 * 等待超时 fail-closed、leader 失败后接管，以及跨进程可控阻塞仓储验证。
 */
class SingleFlightAndLockTest extends Unit
{
    private function countingRepository(): ProductViewRepository
    {
        $inner = new MockProductViewRepository('normal');
        return new class($inner) implements ProductViewRepository {
            public $searchCalls = 0;
            public $detailCalls = 0;
            private $inner;

            public function __construct(ProductViewRepository $inner)
            {
                $this->inner = $inner;
            }

            public function findPublicByMpn(string $mpn): ?ProductView
            {
                $this->detailCalls++;
                return $this->inner->findPublicByMpn($mpn);
            }

            public function searchPublic(array $query): array
            {
                $this->searchCalls++;
                return $this->inner->searchPublic($query);
            }
        };
    }

    public function testRefreshLockOwnerTokenSemanticsOnArrayCache(): void
    {
        $cache = new ArrayProductCache();
        $token = $cache->acquireRefreshLock('key1');
        $this->assertIsString($token);
        $this->assertNotSame('', $token);
        $this->assertNull($cache->acquireRefreshLock('key1'), 'Second acquirer must fail while lock is held');

        // 错误 owner token 不能释放锁
        $cache->releaseRefreshLock('key1', 'not-the-owner');
        $this->assertNull($cache->acquireRefreshLock('key1'));

        // 正确 token 释放后可重新获取，且新 token 与旧 token 不同
        $cache->releaseRefreshLock('key1', $token);
        $token2 = $cache->acquireRefreshLock('key1');
        $this->assertIsString($token2);
        $this->assertNotSame($token, $token2);
        $cache->releaseRefreshLock('key1', $token2);
        $this->assertIsString($cache->acquireRefreshLock('key1'));
    }

    public function testStaleOwnerReleaseDoesNotDeleteLaterLock(): void
    {
        $tmpDir = sys_get_temp_dir() . DIRECTORY_SEPARATOR . 'morrishk-lock-' . bin2hex(random_bytes(4));
        mkdir($tmpDir, 0777, true);
        $lockDir = $tmpDir . '/locks';
        try {
            // 参考租约设为 1s：A 持有锁超过参考租约边界后仍持有 OS flock 句柄，B 不能凭租约到期抢锁
            $cacheA = new FileProductCache(new ArrayCache(), 1, $lockDir);
            $cacheB = new FileProductCache(new ArrayCache(), 1, $lockDir);
            $cacheC = new FileProductCache(new ArrayCache(), 1, $lockDir);

            $beforeAcquire = microtime(true);
            $tokenA = $cacheA->acquireRefreshLock('key1');
            $afterAcquire = microtime(true);
            $this->assertIsString($tokenA);

            // 真实等待越过 1s 参考租约到期时间（A 尚未释放锁句柄）
            usleep(1150000);
            $this->assertGreaterThan($beforeAcquire + 1.0, microtime(true));
            $this->assertGreaterThan($afterAcquire + 1.0, microtime(true), 'Must actually cross lease reference boundary');

            // 越过参考租约边界后 B 与 C 仍均无法取得锁
            $this->assertNull($cacheB->acquireRefreshLock('key1'), 'Lock must not transfer on lease expiry while A still holds handle');
            $this->assertNull($cacheC->acquireRefreshLock('key1'));

            // A 的错误 token 释放不生效；A 正确释放后 B 取得新锁
            $cacheA->releaseRefreshLock('key1', 'wrong-token');
            $this->assertNull($cacheB->acquireRefreshLock('key1'));
            $cacheA->releaseRefreshLock('key1', $tokenA);

            $tokenB = $cacheB->acquireRefreshLock('key1');
            $this->assertIsString($tokenB);
            $this->assertNotSame($tokenA, $tokenB);

            // A 迟到重复释放 tokenA（无论是 A 实例还是第三方 C 实例）均不能释放 B 的锁
            $cacheA->releaseRefreshLock('key1', $tokenA);
            $cacheC->releaseRefreshLock('key1', $tokenB);
            $this->assertNull($cacheC->acquireRefreshLock('key1'), 'Stale/foreign release must not release B lock');

            $cacheB->releaseRefreshLock('key1', $tokenB);
            $tokenC = $cacheC->acquireRefreshLock('key1');
            $this->assertIsString($tokenC);
            $cacheC->releaseRefreshLock('key1', $tokenC);
        } finally {
            $this->removeDir($tmpDir);
        }
    }

    /**
     * 跨进程验证释放窗口互斥：A 在释放方法内（自身句柄尚未 LOCK_UN 前）暂停 350ms 时，
     * B 的非阻塞 acquireRefreshLock 返回 null；直到 A 完成释放后 B 才能取得新 token。
     */
    public function testReleaseCriticalSectionSerializesWithConcurrentAcquireAcrossProcesses(): void
    {
        $tmpDir = sys_get_temp_dir() . DIRECTORY_SEPARATOR . 'morrishk-lock-toctou-' . bin2hex(random_bytes(4));
        $cacheDir = $tmpDir . '/cache';
        $lockDir = $tmpDir . '/locks';
        $marker = $tmpDir . '/release.marker';
        mkdir($cacheDir, 0777, true);
        $key = 'lock-interleave-key';
        $script = __DIR__ . '/support/lock_release_pause.php';

        $pipes = [];
        $proc = proc_open(
            [PHP_BINARY, $script, $cacheDir, $lockDir, $marker, $key, '350'],
            [0 => ['pipe', 'r'], 1 => ['pipe', 'w'], 2 => ['pipe', 'w']],
            $pipes,
            dirname(__DIR__, 2)
        );
        $this->assertIsResource($proc);
        fclose($pipes[0]);
        $closed = false;
        try {
            $deadline = microtime(true) + 5.0;
            while (!is_file($marker) && microtime(true) < $deadline) {
                usleep(5000);
            }
            $this->assertFileExists($marker, 'Child did not enter release window');
            $tokenA = trim((string) file_get_contents($marker));
            $this->assertNotSame('', $tokenA);

            $parentCache = new FileProductCache(new FileCache(['cachePath' => $cacheDir, 'gcProbability' => 0]), 30, $lockDir);
            // 在子进程释放窗口内连续尝试获取（窗口约 350ms），必须全部拿不到锁
            $windowStart = microtime(true);
            while (microtime(true) - $windowStart < 0.15) {
                $this->assertNull($parentCache->acquireRefreshLock($key), 'Lock must remain held during A release window');
                usleep(5000);
            }

            // 等子进程完成释放并退出
            $deadline = microtime(true) + 5.0;
            $tokenB = null;
            while (microtime(true) < $deadline) {
                $tokenB = $parentCache->acquireRefreshLock($key);
                if ($tokenB !== null) {
                    break;
                }
                usleep(5000);
            }

            $stdout = stream_get_contents($pipes[1]);
            $stderr = stream_get_contents($pipes[2]);
            fclose($pipes[1]);
            fclose($pipes[2]);
            $exit = proc_close($proc);
            $closed = true;

            $this->assertSame(0, $exit, 'Child process failed: ' . $stderr);
            $this->assertIsString($tokenB, 'After A releases, B must acquire the lock');
            $this->assertNotSame($tokenA, $tokenB);
            $this->assertNull($parentCache->acquireRefreshLock($key), 'B now holds lock');
            $parentCache->releaseRefreshLock($key, $tokenB);
        } finally {
            if (!$closed) {
                @proc_terminate($proc);
                foreach ($pipes as $pipe) {
                    if (is_resource($pipe)) {
                        @fclose($pipe);
                    }
                }
                @proc_close($proc);
            }
            $this->removeDir($tmpDir);
        }
    }

    public function testFileProductCacheLockLifecycleConstantsAndNoTtlTakeoverConstant(): void
    {
        $this->assertSame(30, FileProductCache::DEFAULT_LEASE_REFERENCE_SECONDS);
        $this->assertSame(20000, ProductViewService::REFRESH_MAX_DURATION_MS);
        $this->assertFalse(defined(ProductViewService::class . '::REFRESH_LEASE_TTL_SECONDS'), 'TTL lease transfer constant must be removed');
        $cache = new FileProductCache(new ArrayCache(), 7);
        $this->assertSame(7, $cache->getLeaseReferenceSeconds(), 'Reference lease is diagnostic metadata only');
    }

    public function testOverBudgetRefreshFailsClosedAndDoesNotWriteCache(): void
    {
        $inner = new MockProductViewRepository('normal');
        $slowRepo = new class($inner) implements ProductViewRepository {
            public $calls = 0;
            private $inner;

            public function __construct(ProductViewRepository $inner)
            {
                $this->inner = $inner;
            }

            public function findPublicByMpn(string $mpn): ?ProductView
            {
                usleep(120000);
                $this->calls++;
                return $this->inner->findPublicByMpn($mpn);
            }

            public function searchPublic(array $query): array
            {
                $this->calls++;
                usleep(120000); // 模拟仓储刷新超过 50ms 的执行预算
                return $this->inner->searchPublic($query);
            }
        };

        $cache = new class extends ArrayProductCache {
            public $setCalls = 0;
            public $releasedTokens = [];

            public function set(string $key, array $value, int $ttlSeconds, array $documentIds = []): void
            {
                $this->setCalls++;
                parent::set($key, $value, $ttlSeconds, $documentIds);
            }

            public function releaseRefreshLock(string $key, string $token): void
            {
                $this->releasedTokens[] = $token;
                parent::releaseRefreshLock($key, $token);
            }
        };

        // 执行预算 50ms，仓储耗时 ~120ms：超预算结果必须丢弃且不写缓存
        $service = new ProductViewService($slowRepo, $cache, 'mock', false, 1000, 5, 50);
        $caught = null;
        try {
            $service->search(['q' => 'SYNTH']);
        } catch (\Throwable $e) {
            $caught = $e;
        }

        $this->assertInstanceOf(ProviderTimeoutException::class, $caught);
        $this->assertSame(1, $slowRepo->calls);
        $this->assertSame(0, $cache->setCalls, 'Over-budget refresh result must not be written to cache');
        $this->assertCount(1, $cache->releasedTokens, 'Lock must still be released by owner token in finally');
        $this->assertNull($cache->get('search:' . hash('sha256', json_encode(['q' => 'SYNTH']))));
    }

    public function testWaiterReturnsLeaderCachedResultWithoutCallingRepository(): void
    {
        $fakeCache = new class implements ProductCache {
            public $getCalls = 0;
            public $acquireCalls = 0;
            public $setCalls = 0;
            public $releaseCalls = 0;

            public function get(string $key): ?array
            {
                $this->getCalls++;
                if ($this->getCalls === 1) {
                    return null;
                }
                // 模拟 leader 在阻塞刷新完成后写入的缓存条目（原始 cache_status=miss）
                return [
                    'data' => ['items' => [], 'total_estimate' => 7, 'facets' => []],
                    'meta' => [
                        'match_level' => 'loose',
                        'took_ms' => 0,
                        'cursor' => ['next' => null, 'has_more' => false],
                        'degraded' => false,
                    ],
                    'data_source' => ['provider' => 'mock', 'synthetic' => true, 'cache_status' => 'miss'],
                ];
            }

            public function set(string $key, array $value, int $ttlSeconds, array $documentIds = []): void
            {
                $this->setCalls++;
            }

            public function invalidateDocument(string $documentId): void
            {
            }

            public function clear(): void
            {
            }

            public function acquireRefreshLock(string $key): ?string
            {
                $this->acquireCalls++;
                return null; // 锁始终由并发 leader 持有
            }

            public function releaseRefreshLock(string $key, string $token): void
            {
                $this->releaseCalls++;
            }
        };

        $repo = $this->countingRepository();
        $service = new ProductViewService($repo, $fakeCache, 'mock', false, 500, 5);
        $out = $service->search(['q' => 'SYNTH', 'limit' => 5]);

        $this->assertSame('hit', $out['data_source']['cache_status']);
        $this->assertSame(7, $out['data']['total_estimate']);
        $this->assertSame(0, $repo->searchCalls, 'Waiter must never call repository while leader holds lock');
        $this->assertSame(0, $fakeCache->setCalls, 'Waiter must not write cache');
        $this->assertSame(0, $fakeCache->releaseCalls, 'Waiter never owned the lock and must not release it');
        $this->assertGreaterThanOrEqual(1, $fakeCache->acquireCalls, 'Waiter must attempt lock acquisition');
        $this->assertGreaterThanOrEqual(2, $fakeCache->getCalls, 'Waiter must poll cache for leader result');
    }

    public function testDetailWaiterAlsoReturnsLeaderCachedResultWithoutCallingRepository(): void
    {
        $fakeCache = new class implements ProductCache {
            public $getCalls = 0;
            public $acquireCalls = 0;
            public $releaseCalls = 0;

            public function get(string $key): ?array
            {
                $this->getCalls++;
                if ($this->getCalls === 1) {
                    return null;
                }
                return [
                    'data' => ['mpn' => 'SYNTH-LM358-001'],
                    'data_source' => ['provider' => 'mock', 'synthetic' => true, 'cache_status' => 'miss'],
                ];
            }

            public function set(string $key, array $value, int $ttlSeconds, array $documentIds = []): void
            {
            }

            public function invalidateDocument(string $documentId): void
            {
            }

            public function clear(): void
            {
            }

            public function acquireRefreshLock(string $key): ?string
            {
                $this->acquireCalls++;
                return null;
            }

            public function releaseRefreshLock(string $key, string $token): void
            {
                $this->releaseCalls++;
            }
        };

        $repo = $this->countingRepository();
        $service = new ProductViewService($repo, $fakeCache, 'mock', false, 500, 5);
        $out = $service->detail('SYNTH-LM358-001');

        $this->assertNotNull($out);
        $this->assertSame('hit', $out['data_source']['cache_status']);
        $this->assertSame(0, $repo->detailCalls);
        $this->assertSame(0, $fakeCache->releaseCalls);
        $this->assertGreaterThanOrEqual(1, $fakeCache->acquireCalls);
        $this->assertGreaterThanOrEqual(2, $fakeCache->getCalls);
    }

    public function testWaiterTakesOverRefreshWhenLeaderReleasesWithoutCache(): void
    {
        $fakeCache = new class implements ProductCache {
            public $acquireCalls = 0;
            public $setCalls = 0;
            public $releasedTokens = [];

            public function get(string $key): ?array
            {
                return null;
            }

            public function set(string $key, array $value, int $ttlSeconds, array $documentIds = []): void
            {
                $this->setCalls++;
            }

            public function invalidateDocument(string $documentId): void
            {
            }

            public function clear(): void
            {
            }

            public function acquireRefreshLock(string $key): ?string
            {
                $this->acquireCalls++;
                // 首次：leader 仍持有锁；随后 leader 失败释放锁，等待者重试取得 token
                return $this->acquireCalls === 1 ? null : 'token-waiter';
            }

            public function releaseRefreshLock(string $key, string $token): void
            {
                $this->releasedTokens[] = $token;
            }
        };

        $repo = $this->countingRepository();
        $service = new ProductViewService($repo, $fakeCache, 'mock', false, 500, 5);
        $out = $service->search(['q' => 'SYNTH', 'limit' => 5]);

        $this->assertSame('miss', $out['data_source']['cache_status']);
        $this->assertSame(1, $repo->searchCalls, 'Only the request that acquired the lock may refresh');
        $this->assertSame(1, $fakeCache->setCalls);
        $this->assertSame(['token-waiter'], $fakeCache->releasedTokens);
        $this->assertSame(2, $fakeCache->acquireCalls);
    }

    public function testWaiterFailsClosedWithTimeoutWhenRefreshLockNeverClears(): void
    {
        $fakeCache = new class implements ProductCache {
            public $acquireCalls = 0;

            public function get(string $key): ?array
            {
                return null;
            }

            public function set(string $key, array $value, int $ttlSeconds, array $documentIds = []): void
            {
            }

            public function invalidateDocument(string $documentId): void
            {
            }

            public function clear(): void
            {
            }

            public function acquireRefreshLock(string $key): ?string
            {
                $this->acquireCalls++;
                return null;
            }

            public function releaseRefreshLock(string $key, string $token): void
            {
            }
        };

        $repo = $this->countingRepository();
        $service = new ProductViewService($repo, $fakeCache, 'mock', false, 80, 5);
        $started = microtime(true);
        $thrown = null;
        try {
            $service->search(['q' => 'SYNTH']);
        } catch (\Throwable $e) {
            $thrown = $e;
        }
        $elapsed = microtime(true) - $started;

        $this->assertInstanceOf(ProviderTimeoutException::class, $thrown);
        $this->assertSame(0, $repo->searchCalls, 'Timed-out waiter must not call repository');
        $this->assertGreaterThan(1, $fakeCache->acquireCalls);
        $this->assertGreaterThanOrEqual(0.05, $elapsed);
        $this->assertLessThan(2.0, $elapsed);
    }

    public function testLeaderExceptionReleasesLockForNextRequest(): void
    {
        $cache = new ArrayProductCache();
        $failing = new ProductViewService(new MockProductViewRepository('timeout'), $cache, 'mock', false, 200, 5);
        $caught = false;
        try {
            $failing->search(['q' => 'SYNTH']);
        } catch (ProviderTimeoutException $e) {
            $caught = true;
        }
        $this->assertTrue($caught);

        // leader 抛异常后 finally 已按 token 释放锁：后续正常请求可立即取得锁并刷新，而非等待超时
        $repo = $this->countingRepository();
        $normal = new ProductViewService($repo, $cache, 'mock', false, 200, 5);
        $out = $normal->search(['q' => 'SYNTH']);
        $this->assertSame('miss', $out['data_source']['cache_status']);
        $this->assertSame(1, $repo->searchCalls);

        $out2 = $normal->search(['q' => 'SYNTH']);
        $this->assertSame('hit', $out2['data_source']['cache_status']);
        $this->assertSame(1, $repo->searchCalls);
    }

    public function testCrossProcessBlockedLeaderSingleFlightWait(): void
    {
        $tmpDir = sys_get_temp_dir() . DIRECTORY_SEPARATOR . 'morrishk-sf-' . bin2hex(random_bytes(4));
        $cacheDir = $tmpDir . DIRECTORY_SEPARATOR . 'cache';
        $lockDir = $tmpDir . DIRECTORY_SEPARATOR . 'locks';
        $marker = $tmpDir . DIRECTORY_SEPARATOR . 'leader.marker';
        mkdir($cacheDir, 0777, true);
        $query = ['q' => 'SYNTH', 'limit' => 50];
        $script = __DIR__ . '/support/singleflight_leader.php';

        $pipes = [];
        $proc = proc_open(
            [PHP_BINARY, $script, $cacheDir, $marker, '700', json_encode($query), $lockDir],
            [0 => ['pipe', 'r'], 1 => ['pipe', 'w'], 2 => ['pipe', 'w']],
            $pipes,
            dirname(__DIR__, 2)
        );
        $this->assertIsResource($proc);
        fclose($pipes[0]);
        $closed = false;
        try {
            // 等待 leader 进程真正进入阻塞仓储（此时它已持有刷新锁）
            $deadline = microtime(true) + 5.0;
            while (!is_file($marker) && microtime(true) < $deadline) {
                usleep(5000);
            }
            $this->assertFileExists($marker, 'Leader process did not enter blocking repository in time');

            $yiiCache = new FileCache(['cachePath' => $cacheDir, 'gcProbability' => 0]);
            $parentCache = new FileProductCache($yiiCache, 30, $lockDir);

            $repo = $this->countingRepository();
            $service = new ProductViewService($repo, $parentCache, 'mock', false, 3000, 5);

            $started = microtime(true);
            $out = $service->search($query);
            $elapsedMs = (microtime(true) - $started) * 1000;

            $stdout = stream_get_contents($pipes[1]);
            $stderr = stream_get_contents($pipes[2]);
            fclose($pipes[1]);
            fclose($pipes[2]);
            $exit = proc_close($proc);
            $closed = true;

            $this->assertSame(0, $exit, 'Leader process failed: ' . $stderr);
            $leader = json_decode($stdout, true);
            $this->assertIsArray($leader);
            $this->assertSame('miss', $leader['cache_status']);
            $this->assertGreaterThan(0, $leader['total']);

            // 等待者不调用仓储，消费 leader 写入的缓存；确实等待了被阻塞的 leader
            $this->assertSame(0, $repo->searchCalls, 'Cross-process waiter must not call repository');
            $this->assertSame('hit', $out['data_source']['cache_status']);
            $this->assertSame($leader['total'], $out['data']['total_estimate']);
            $this->assertGreaterThan(100, $elapsedMs, 'Waiter must wait for the blocked leader refresh');
            $this->assertLessThan(3000, $elapsedMs);
        } finally {
            if (!$closed) {
                @proc_terminate($proc);
                foreach ($pipes as $pipe) {
                    if (is_resource($pipe)) {
                        @fclose($pipe);
                    }
                }
                @proc_close($proc);
            }
            $this->removeDir($tmpDir);
        }
    }

    /**
     * 带共享并发统计的仓储代理（跨进程记录同时在仓储内执行的活跃数与峰值）
     */
    private function statsTrackingRepository(string $statsFile): ProductViewRepository
    {
        $inner = new MockProductViewRepository('normal');
        return new class($inner, $statsFile) implements ProductViewRepository {
            public $searchCalls = 0;
            public $enterAt = 0.0;
            private $inner;
            private $statsFile;

            public function __construct(ProductViewRepository $inner, string $statsFile)
            {
                $this->inner = $inner;
                $this->statsFile = $statsFile;
            }

            public function findPublicByMpn(string $mpn): ?ProductView
            {
                return $this->inner->findPublicByMpn($mpn);
            }

            public function searchPublic(array $query): array
            {
                $this->searchCalls++;
                $this->enterAt = microtime(true);
                $fh = fopen($this->statsFile . '.mutex', 'c+');
                flock($fh, LOCK_EX);
                $s = is_file($this->statsFile) ? json_decode((string) file_get_contents($this->statsFile), true) : null;
                if (!is_array($s)) {
                    $s = ['active' => 0, 'max_active' => 0, 'total_calls' => 0];
                }
                $s['active']++;
                $s['total_calls']++;
                $s['max_active'] = max($s['max_active'], $s['active']);
                file_put_contents($this->statsFile, json_encode($s));
                flock($fh, LOCK_UN);
                fclose($fh);

                try {
                    return $this->inner->searchPublic($query);
                } finally {
                    $fh = fopen($this->statsFile . '.mutex', 'c+');
                    flock($fh, LOCK_EX);
                    $s2 = json_decode((string) file_get_contents($this->statsFile), true);
                    $s2['active'] = max(0, (int) $s2['active'] - 1);
                    file_put_contents($this->statsFile, json_encode($s2));
                    flock($fh, LOCK_UN);
                    fclose($fh);
                }
            }
        };
    }

    /**
     * 启动 singleflight_leader 子进程并等待其进入仓储（已持有刷新锁）。
     * @return array{0: resource, 1: array} [proc, pipes(已关闭 stdin)]
     */
    private function startBlockingLeader(
        string $cacheDir,
        string $lockDir,
        string $marker,
        array $query,
        int $sleepMs,
        int $leaseRefSeconds,
        int $budgetMs,
        string $statsFile
    ): array {
        $script = __DIR__ . '/support/singleflight_leader.php';
        $pipes = [];
        $proc = proc_open(
            [PHP_BINARY, $script, $cacheDir, $marker, (string) $sleepMs, json_encode($query), $lockDir, (string) $leaseRefSeconds, (string) $budgetMs, $statsFile],
            [0 => ['pipe', 'r'], 1 => ['pipe', 'w'], 2 => ['pipe', 'w']],
            $pipes,
            dirname(__DIR__, 2)
        );
        $this->assertIsResource($proc);
        fclose($pipes[0]);
        unset($pipes[0]);

        $deadline = microtime(true) + 5.0;
        while (!is_file($marker) && microtime(true) < $deadline) {
            usleep(5000);
        }
        $this->assertFileExists($marker, 'Leader child did not enter repository in time');
        return [$proc, $pipes];
    }

    /** @param resource $proc */
    private function collectLeader($proc, array $pipes): array
    {
        $stdout = stream_get_contents($pipes[1]);
        $stderr = stream_get_contents($pipes[2]);
        fclose($pipes[1]);
        fclose($pipes[2]);
        $exit = proc_close($proc);
        $this->assertSame(0, $exit, 'Leader process failed: ' . $stderr . ' raw=' . $stdout);
        $decoded = json_decode($stdout, true);
        $this->assertIsArray($decoded, 'Leader output not JSON: ' . $stdout);
        return $decoded;
    }

    /**
     * 核心边界测试（对应 Reviewer 要求）：
     * A 持锁执行时间（2.0s）超过参考租约边界（1s），B 尝试接管并跨越租约到期时间持续等待：
     * - B 不得接管并发刷新（B 仓储调用 0 次）；
     * - 共享并发统计 max_active 恒为 1（整个过程中只有一个仓储刷新在执行）；
     * - A 的结果在持有锁期间写入缓存，B 最终读到 A 的结果（hit），不存在旧 owner 覆盖新 owner。
     */
    public function testOwnerExecutingPastLeaseBoundaryKeepsMutualExclusionAndResultIntegrity(): void
    {
        $tmpDir = sys_get_temp_dir() . DIRECTORY_SEPARATOR . 'morrishk-lease-boundary-' . bin2hex(random_bytes(4));
        $cacheDir = $tmpDir . '/cache';
        $lockDir = $tmpDir . '/locks';
        $marker = $tmpDir . '/leader.marker';
        $statsFile = $tmpDir . '/repo-stats.json';
        mkdir($cacheDir, 0777, true);
        $query = ['q' => 'SYNTH', 'limit' => 50];

        list($proc, $pipes) = $this->startBlockingLeader($cacheDir, $lockDir, $marker, $query, 2000, 1, 10000, $statsFile);
        $closed = false;
        try {
            $parentCache = new FileProductCache(new FileCache(['cachePath' => $cacheDir, 'gcProbability' => 0]), 1, $lockDir);
            $repo = $this->statsTrackingRepository($statsFile);
            $service = new ProductViewService($repo, $parentCache, 'mock', false, 5000, 5);

            // 在参考租约到期前主动尝试直接抢锁也必须失败
            $this->assertNull($parentCache->acquireRefreshLock('search:' . hash('sha256', json_encode($query))), 'Direct lock acquire while A holds must fail');

            $bStart = microtime(true);
            $out = $service->search($query);
            $bEnd = microtime(true);

            $leader = $this->collectLeader($proc, $pipes);
            $closed = true;

            // 确认 A 的真实仓储执行跨过了锁文件中的参考租约到期时间，且 B 的等待也跨过了该时间点
            $this->assertGreaterThan((float) $leader['lease_expires_at'], (float) $leader['exit_at'], 'A execution must exceed reference lease boundary');
            $this->assertGreaterThan((float) $leader['lease_expires_at'], $bEnd, 'B wait must cross the lease reference expiry timestamp');
            $this->assertArrayNotHasKey('error', $leader);

            // B 未调用仓储、直接消费了 A 写入的缓存结果
            $this->assertSame(0, $repo->searchCalls, 'B must not call repository while A executes (even past lease boundary)');
            $this->assertSame('hit', $out['data_source']['cache_status']);
            $this->assertSame('miss', $leader['cache_status']);
            $this->assertSame($leader['total'], $out['data']['total_estimate']);

            // 全程共享并发统计：仅 1 次仓储调用，最大并发执行数 = 1
            $stats = json_decode((string) file_get_contents($statsFile), true);
            $this->assertSame(1, $stats['max_active'], 'Two refreshes must never execute concurrently');
            $this->assertSame(1, $stats['total_calls']);
            $this->assertSame(0, $stats['active']);
            $this->assertGreaterThan(0.5, $bEnd - $bStart);
        } finally {
            if (!$closed) {
                @proc_terminate($proc);
                foreach ($pipes as $pipe) {
                    if (is_resource($pipe)) {
                        @fclose($pipe);
                    }
                }
                @proc_close($proc);
            }
            $this->removeDir($tmpDir);
        }
    }

    /**
     * 等待方自身超时（1.6s）跨越参考租约边界（1s）但早于 A 完成（2.2s）：
     * B 必须按超时 fail-closed（503 语义 ProviderTimeoutException），绝不因租约到期而绕过锁接管并发刷新；
     * A 仍在执行期间统计的 max_active 仍为 1。
     */
    public function testWaiterTimesOutPastLeaseBoundaryWithoutTakingOverWhileOwnerStillRuns(): void
    {
        $tmpDir = sys_get_temp_dir() . DIRECTORY_SEPARATOR . 'morrishk-lease-timeout-' . bin2hex(random_bytes(4));
        $cacheDir = $tmpDir . '/cache';
        $lockDir = $tmpDir . '/locks';
        $marker = $tmpDir . '/leader.marker';
        $statsFile = $tmpDir . '/repo-stats.json';
        mkdir($cacheDir, 0777, true);
        $query = ['q' => 'SYNTH', 'limit' => 50];

        list($proc, $pipes) = $this->startBlockingLeader($cacheDir, $lockDir, $marker, $query, 2200, 1, 10000, $statsFile);
        $closed = false;
        try {
            $parentCache = new FileProductCache(new FileCache(['cachePath' => $cacheDir, 'gcProbability' => 0]), 1, $lockDir);
            $repo = $this->statsTrackingRepository($statsFile);
            // B 等待超时 1600ms > 参考租约 1s，但 < A 仓储执行 2.2s
            $service = new ProductViewService($repo, $parentCache, 'mock', false, 1600, 5);

            $thrown = null;
            try {
                $service->search($query);
            } catch (\Throwable $e) {
                $thrown = $e;
            }

            $this->assertInstanceOf(ProviderTimeoutException::class, $thrown, 'B must fail closed after wait timeout instead of taking over');
            $this->assertSame(0, $repo->searchCalls, 'Timed-out B must never have executed repository');
            // 此刻 A 仍在执行（2.2s 未到）：共享统计应显示只有 A 一个仓储调用且已结束其 active 段或仍在执行，max_active=1
            $statsDuring = json_decode((string) file_get_contents($statsFile), true);
            $this->assertSame(1, $statsDuring['max_active'], 'No concurrent refresh may occur past lease boundary');
            $this->assertSame(1, $statsDuring['total_calls'], 'Only A may have entered repository');

            $leader = $this->collectLeader($proc, $pipes);
            $closed = true;
            $this->assertArrayNotHasKey('error', $leader);
            $this->assertGreaterThan((float) $leader['lease_expires_at'], (float) $leader['exit_at']);

            // A 释放后 B 重试直接命中 A 的缓存，仓储调用仍为 0
            $outRetry = $service->search($query);
            $this->assertSame('hit', $outRetry['data_source']['cache_status']);
            $this->assertSame(0, $repo->searchCalls);
        } finally {
            if (!$closed) {
                @proc_terminate($proc);
                foreach ($pipes as $pipe) {
                    if (is_resource($pipe)) {
                        @fclose($pipe);
                    }
                }
                @proc_close($proc);
            }
            $this->removeDir($tmpDir);
        }
    }

    /**
     * 超预算 leader A（仓储耗时 300ms > 预算 150ms）不写缓存并释放锁后，
     * 等待者 B 才在其完全结束后串行取得锁并刷新；验证两次仓储执行区间不重叠且旧 owner 结果不覆盖新 owner。
     */
    public function testOverBudgetLeaderReleasesSequentiallyAndCannotOverwriteNextOwner(): void
    {
        $tmpDir = sys_get_temp_dir() . DIRECTORY_SEPARATOR . 'morrishk-overbudget-seq-' . bin2hex(random_bytes(4));
        $cacheDir = $tmpDir . '/cache';
        $lockDir = $tmpDir . '/locks';
        $marker = $tmpDir . '/leader.marker';
        $statsFile = $tmpDir . '/repo-stats.json';
        mkdir($cacheDir, 0777, true);
        $query = ['q' => 'SYNTH', 'limit' => 50];

        list($proc, $pipes) = $this->startBlockingLeader($cacheDir, $lockDir, $marker, $query, 300, 30, 150, $statsFile);
        $closed = false;
        try {
            $parentCache = new FileProductCache(new FileCache(['cachePath' => $cacheDir, 'gcProbability' => 0]), 30, $lockDir);
            $repo = $this->statsTrackingRepository($statsFile);
            // B 预算给足（默认 20000ms），A 的预算在子进程中仅 150ms
            $service = new ProductViewService($repo, $parentCache, 'mock', false, 3000, 5);

            $out = $service->search($query);
            $leader = $this->collectLeader($proc, $pipes);
            $closed = true;

            $this->assertSame('timeout', $leader['error'], 'A must exceed its 150ms budget and fail closed');
            $this->assertSame(1, $repo->searchCalls, 'B must take over sequentially after A released without caching');
            $this->assertGreaterThanOrEqual((float) $leader['exit_at'], $repo->enterAt, 'B repository start must be after A repository end (strictly serial, never overlapping)');
            $this->assertSame('miss', $out['data_source']['cache_status']);
            $this->assertSame('hit', $service->search($query)['data_source']['cache_status'], 'Cached value is B result');
            $stats = json_decode((string) file_get_contents($statsFile), true);
            $this->assertSame(1, $stats['max_active']);
            $this->assertSame(2, $stats['total_calls']);
        } finally {
            if (!$closed) {
                @proc_terminate($proc);
                foreach ($pipes as $pipe) {
                    if (is_resource($pipe)) {
                        @fclose($pipe);
                    }
                }
                @proc_close($proc);
            }
            $this->removeDir($tmpDir);
        }
    }

    /**
     * 持有进程被强制终止（kill，不执行 finally）时，OS 自动回收 flock，
     * 新请求无需等待 30s 参考租约到期即可立即获得锁。
     */
    public function testKilledOwnerReleasesFlockWithoutWaitingForLeaseExpiry(): void
    {
        $tmpDir = sys_get_temp_dir() . DIRECTORY_SEPARATOR . 'morrishk-kill-lock-' . bin2hex(random_bytes(4));
        $cacheDir = $tmpDir . '/cache';
        $lockDir = $tmpDir . '/locks';
        $marker = $tmpDir . '/holder.marker';
        mkdir($cacheDir, 0777, true);
        $key = 'crash-lock-key';
        $script = __DIR__ . '/support/lock_crash_holder.php';

        $pipes = [];
        $proc = proc_open(
            [PHP_BINARY, $script, $cacheDir, $lockDir, $marker, $key, '30'],
            [0 => ['pipe', 'r'], 1 => ['pipe', 'w'], 2 => ['pipe', 'w']],
            $pipes,
            dirname(__DIR__, 2)
        );
        $this->assertIsResource($proc);
        fclose($pipes[0]);
        unset($pipes[0]);
        $closed = false;
        try {
            $deadline = microtime(true) + 5.0;
            while (!is_file($marker) && microtime(true) < $deadline) {
                usleep(5000);
            }
            $this->assertFileExists($marker);
            $meta = json_decode((string) file_get_contents($marker), true);
            $tokenA = $meta['token'];

            $parentCache = new FileProductCache(new FileCache(['cachePath' => $cacheDir, 'gcProbability' => 0]), 30, $lockDir);
            $this->assertNull($parentCache->acquireRefreshLock($key), 'While holder process alive, B cannot acquire');

            // 强制终止持锁进程（不经过 releaseRefreshLock / finally）
            proc_terminate($proc);
            foreach ($pipes as $pipe) {
                if (is_resource($pipe)) {
                    @fclose($pipe);
                }
            }
            @proc_close($proc);
            $closed = true;

            $killAt = microtime(true);
            $tokenB = null;
            $deadline = microtime(true) + 2.0;
            while (microtime(true) < $deadline) {
                $tokenB = $parentCache->acquireRefreshLock($key);
                if ($tokenB !== null) {
                    break;
                }
                usleep(10000);
            }
            $acquireMs = (microtime(true) - $killAt) * 1000;

            $this->assertIsString($tokenB, 'OS must release flock on process kill');
            $this->assertNotSame($tokenA, $tokenB);
            $this->assertLessThan(2000, $acquireMs, 'Recovery must not wait for 30s lease TTL');
            // A 的迟到释放（已终止进程的 token）不能释放 B 的新锁
            $parentCache->releaseRefreshLock($key, $tokenA);
            $this->assertNull($parentCache->acquireRefreshLock($key));
            $parentCache->releaseRefreshLock($key, $tokenB);
        } finally {
            if (!$closed) {
                @proc_terminate($proc);
                foreach ($pipes as $pipe) {
                    if (is_resource($pipe)) {
                        @fclose($pipe);
                    }
                }
                @proc_close($proc);
            }
            $this->removeDir($tmpDir);
        }
    }

    private function removeDir(string $dir): void
    {
        if (!is_dir($dir)) {
            return;
        }
        $it = new \RecursiveIteratorIterator(
            new \RecursiveDirectoryIterator($dir, \FilesystemIterator::SKIP_DOTS),
            \RecursiveIteratorIterator::CHILD_FIRST
        );
        foreach ($it as $file) {
            if ($file->isDir()) {
                @rmdir($file->getPathname());
            } else {
                @unlink($file->getPathname());
            }
        }
        @rmdir($dir);
    }
}
