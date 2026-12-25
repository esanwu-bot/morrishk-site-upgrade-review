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
            // 注入可控时钟：租约 10s，模拟 A 的刷新耗时超过租约导致锁过期
            $now = 1000.0;
            $clock = function () use (&$now) {
                return $now;
            };
            $yiiCache = new ArrayCache();
            $cache = new FileProductCache($yiiCache, 10, $lockDir, $clock);

            $tokenA = $cache->acquireRefreshLock('key1');
            $this->assertIsString($tokenA);
            $this->assertNull($cache->acquireRefreshLock('key1'));

            // 锁未到期时 A 的租约保护其他请求不取得锁
            $now = 1009.9;
            $this->assertNull($cache->acquireRefreshLock('key1'));

            // 锁在 t=1010 到期（A 仍在执行），B 随后取得新锁 tokenB
            $now = 1010.5;
            $tokenB = $cache->acquireRefreshLock('key1');
            $this->assertIsString($tokenB);
            $this->assertNotSame($tokenA, $tokenB);

            // A 的迟到释放必须原子 compare-and-delete，不能误删 B 的锁
            $cache->releaseRefreshLock('key1', $tokenA);
            $this->assertNull($cache->acquireRefreshLock('key1'), 'Stale owner must not release the new lock');

            $cache->releaseRefreshLock('key1', $tokenB);
            $tokenC = $cache->acquireRefreshLock('key1');
            $this->assertIsString($tokenC);
            $cache->releaseRefreshLock('key1', $tokenC);
        } finally {
            $this->removeDir($tmpDir);
        }
    }

    /**
     * 跨进程验证释放与获取的临界区互斥：A 在释放临界区内暂停 350ms 时，B 的 acquireRefreshLock 必须阻塞等待，
     * 直到 A 完成清除并释放 flock 后才能取得新 token（不存在 A 读 token 与清锁之间的外部交错窗口）。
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
            $this->assertFileExists($marker, 'Child did not enter release critical section');
            $tokenA = trim((string) file_get_contents($marker));
            $this->assertNotSame('', $tokenA);

            $parentCache = new FileProductCache(new FileCache(['cachePath' => $cacheDir, 'gcProbability' => 0]), 30, $lockDir);
            $started = microtime(true);
            $tokenB = $parentCache->acquireRefreshLock($key);
            $waited = microtime(true) - $started;

            $stdout = stream_get_contents($pipes[1]);
            $stderr = stream_get_contents($pipes[2]);
            fclose($pipes[1]);
            fclose($pipes[2]);
            $exit = proc_close($proc);
            $closed = true;

            $this->assertSame(0, $exit, 'Child process failed: ' . $stderr);
            $this->assertIsString($tokenB, 'After A releases, B must acquire the lock');
            $this->assertNotSame($tokenA, $tokenB);
            $this->assertGreaterThanOrEqual(0.2, $waited, 'Concurrent acquire must block until A release critical section ends');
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

    public function testFileProductCacheLockDirIsolationAndLeaseDefaults(): void
    {
        $this->assertSame(30, FileProductCache::DEFAULT_LOCK_TTL_SECONDS);
        $this->assertSame(30, ProductViewService::REFRESH_LEASE_TTL_SECONDS);
        $this->assertSame(20000, ProductViewService::REFRESH_MAX_DURATION_MS);
        // 租约必须大于单次刷新最大执行预算（留出安全余量），避免刷新仍在执行时锁过期
        $this->assertGreaterThan(ProductViewService::REFRESH_MAX_DURATION_MS / 1000, ProductViewService::REFRESH_LEASE_TTL_SECONDS);
        $this->assertGreaterThanOrEqual(
            ProductViewService::REFRESH_LEASE_TTL_SECONDS,
            FileProductCache::DEFAULT_LOCK_TTL_SECONDS
        );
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
