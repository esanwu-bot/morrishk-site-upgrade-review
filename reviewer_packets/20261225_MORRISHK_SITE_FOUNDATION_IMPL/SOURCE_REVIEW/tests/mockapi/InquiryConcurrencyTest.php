<?php

namespace tests\mockapi;

use app\service\products\CacheInquiryStore;
use app\service\products\InquiryStore;
use app\service\products\MockInquiryService;
use Codeception\Test\Unit;
use yii\caching\FileCache;

/**
 * F-03 并发幂等定向测试（跨进程真实并发，共享本地 FileCache + flock 互斥锁）：
 * - 同 Idempotency-Key、不同请求体同时提交：恰好 1 个新建（201），其余重放首次结果（200），lead_no 与 data 完全一致；
 * - 不同 Idempotency-Key、相同业务指纹同时提交：恰好 1 个新建（201），其余冲突（409，携带赢家 lead_no/created_at）；
 * - 跨进程互斥临界区：他人持锁临界区未结束时，新请求阻塞等待并在其结束后读取已提交占位记录。
 */
class InquiryConcurrencyTest extends Unit
{
    private function payload(string $email, array $mpns): array
    {
        $items = [];
        foreach ($mpns as $mpn) {
            $items[] = ['mpn' => $mpn, 'qty' => 10];
        }
        return [
            'email' => $email,
            'company' => 'Concurrent Synthetic Buyer',
            'consent' => true,
            'lang' => 'en',
            'items' => $items,
        ];
    }

    public function testConcurrentSameKeyDifferentPayloadCreatesOnceAndReplaysAll(): void
    {
        $tmpDir = $this->makeTempDir('inq-conc-key-');
        $cacheDir = $tmpDir . '/cache';
        $lockDir = $tmpDir . '/locks';
        mkdir($cacheDir, 0777, true);
        $startFlag = $tmpDir . '/start.flag';
        $script = __DIR__ . '/support/inquiry_worker.php';
        $key = 'SYNTH-CONC-KEY-100';

        $procs = [];
        try {
            for ($i = 1; $i <= 5; $i++) {
                $payload = $i % 2 === 0
                    ? $this->payload('worker' . $i . '@example.test', ['SYNTH-OPTO-005'])
                    : $this->payload('worker' . $i . '@example.test', ['SYNTH-LM358-001', 'SYNTH-PEND-BOTH-002']);
                $job = json_encode(['key' => $key, 'payload' => $payload, 'now' => 1700000000]);
                $procs[] = $this->startProcess([PHP_BINARY, $script, 'service', $cacheDir, $lockDir, $startFlag, $job]);
            }

            // 所有子进程就绪后同时放行，最大化并发交叠
            file_put_contents($startFlag, 'go');
            $results = $this->collectProcesses($procs);
            $procs = [];

            $created = 0;
            $replayed = 0;
            $leadNos = [];
            $datas = [];
            foreach ($results as $r) {
                $this->assertSame(0, $r['exit'], 'Worker failed: ' . $r['stderr'] . ' ' . $r['stdout']);
                $j = $r['json'];
                $this->assertIsArray($j);
                if ($j['outcome'] === 'created') {
                    $created++;
                    $this->assertSame(201, $j['httpStatus']);
                    $winnerLeadNo = $j['lead_no'];
                } elseif ($j['outcome'] === 'replay') {
                    $replayed++;
                    $this->assertSame(200, $j['httpStatus']);
                } else {
                    $this->fail('Unexpected worker outcome: ' . json_encode($j));
                }
                $leadNos[] = $j['lead_no'];
                $datas[json_encode($j['data'])] = true;
            }

            $this->assertSame(1, $created, 'Exactly one request may create for concurrent same key');
            $this->assertSame(4, $replayed, 'All other concurrent same-key requests must replay first result');
            $this->assertCount(1, array_unique($leadNos), 'All responses must share the same lead_no');
            $this->assertCount(1, $datas, 'All responses must return identical data');

            // 冲突后重放仍稳定：再以不同体重放同 key，返回首次结果
            $yiiCache = new FileCache(['cachePath' => $cacheDir, 'gcProbability' => 0]);
            $store = new CacheInquiryStore($yiiCache, $lockDir);
            $service = new MockInquiryService(MockInquiryService::DEFAULT_PUBLIC_MPNS, $store, function () {
                return 1700000000;
            });
            $after = $service->createSyntheticResult($this->payload('late@example.test', ['SYNTH-SPECIAL+1/2']), $key);
            $this->assertTrue($after['replayed']);
            $this->assertSame($winnerLeadNo, $after['data']['lead_no']);
        } finally {
            $this->cleanupProcesses($procs);
            $this->removeDir($tmpDir);
        }
    }

    public function testConcurrentDifferentKeysSameFingerprintCreatesOneAndConflictsOthers(): void
    {
        $tmpDir = $this->makeTempDir('inq-conc-fp-');
        $cacheDir = $tmpDir . '/cache';
        $lockDir = $tmpDir . '/locks';
        mkdir($cacheDir, 0777, true);
        $startFlag = $tmpDir . '/start.flag';
        $script = __DIR__ . '/support/inquiry_worker.php';

        $mpnOrders = [
            ['SYNTH-LM358-001', 'SYNTH-PEND-BOTH-002'],
            ['synth-pend-both-002', 'synth-lm358-001'],
            ['SYNTH-PEND-BOTH-002', 'SYNTH-LM358-001'],
            [' synth-lm358-001 ', ' SYNTH-PEND-BOTH-002 '],
            ['SYNTH-PEND-BOTH-002', 'SYNTH-LM358-001', 'SYNTH-LM358-001'],
        ];

        $procs = [];
        try {
            $keys = [];
            for ($i = 0; $i < 5; $i++) {
                $k = 'SYNTH-CONC-FP-' . ($i + 1);
                $keys[] = $k;
                $email = $i % 2 === 0 ? 'fp.buyer@example.test' : '  FP.Buyer@Example.Test ';
                $payload = $this->payload($email, $mpnOrders[$i]);
                $job = json_encode(['key' => $k, 'payload' => $payload, 'now' => 1700000000]);
                $procs[] = $this->startProcess([PHP_BINARY, $script, 'service', $cacheDir, $lockDir, $startFlag, $job]);
            }

            file_put_contents($startFlag, 'go');
            $results = $this->collectProcesses($procs);
            $procs = [];

            $created = 0;
            $conflict = 0;
            $winnerLeadNo = null;
            $winnerCreatedAt = null;
            $winnerKey = null;
            foreach ($results as $idx => $r) {
                $this->assertSame(0, $r['exit'], 'Worker failed: ' . $r['stderr'] . ' ' . $r['stdout']);
                $j = $r['json'];
                $this->assertIsArray($j);
                if ($j['outcome'] === 'created') {
                    $created++;
                    $this->assertSame(201, $j['httpStatus']);
                    $winnerLeadNo = $j['lead_no'];
                    $winnerCreatedAt = $j['created_at'];
                    $winnerKey = $keys[$idx];
                } elseif ($j['outcome'] === 'conflict') {
                    $conflict++;
                    $this->assertSame(409, $j['httpStatus']);
                } else {
                    $this->fail('Unexpected worker outcome: ' . json_encode($j));
                }
            }

            $this->assertSame(1, $created, 'Only one request may create for concurrent same business fingerprint');
            $this->assertSame(4, $conflict, 'All other concurrent same-fingerprint requests must conflict with 409');

            // 由于子进程按启动顺序写入 results，逐个重验冲突结果指向赢家
            foreach ($results as $idx => $r) {
                $j = $r['json'];
                if ($j['outcome'] === 'conflict') {
                    $this->assertSame($winnerLeadNo, $j['lead_no']);
                    $this->assertSame($winnerCreatedAt, $j['created_at']);
                }
            }

            // 冲突请求不得写入自己的 idem 占位记录（只有赢家的 idem 记录存在）
            $yiiCache = new FileCache(['cachePath' => $cacheDir, 'gcProbability' => 0]);
            $store = new CacheInquiryStore($yiiCache, $lockDir);
            foreach ($keys as $idx => $k) {
                if ($k === $winnerKey) {
                    $rec = $store->get('idem:' . $k);
                    $this->assertIsArray($rec);
                    $this->assertSame($winnerLeadNo, $rec['response']['lead_no']);
                } else {
                    $this->assertNull($store->get('idem:' . $k), 'Conflicted request must not write idempotency record');
                }
            }
        } finally {
            $this->cleanupProcesses($procs);
            $this->removeDir($tmpDir);
        }
    }

    public function testCriticalSectionBlocksConcurrentInquiryUntilReservationCommitted(): void
    {
        $tmpDir = $this->makeTempDir('inq-hold-');
        $cacheDir = $tmpDir . '/cache';
        $lockDir = $tmpDir . '/locks';
        mkdir($cacheDir, 0777, true);
        $markerFile = $tmpDir . '/hold.marker';
        $script = __DIR__ . '/support/inquiry_worker.php';
        $key = 'SYNTH-HOLD-KEY-1';
        $now = 1700000000;
        $holderResponse = [
            'lead_no' => 'MR-261225-777777',
            'status' => 'new',
            'created_at' => '2026-12-25T00:00:00Z',
            'item_count' => 1,
            'matched_count' => 1,
            'query_token' => 'synth-qtoken-holder',
        ];

        $procs = [];
        try {
            $job = json_encode(['key' => $key, 'response' => $holderResponse, 'now' => $now]);
            $procs[] = $this->startProcess([PHP_BINARY, $script, 'hold', $cacheDir, $lockDir, $markerFile, '350', $job]);

            $deadline = microtime(true) + 5.0;
            while (!is_file($markerFile) && microtime(true) < $deadline) {
                usleep(5000);
            }
            $this->assertFileExists($markerFile, 'Holder did not enter exclusive section');

            $yiiCache = new FileCache(['cachePath' => $cacheDir, 'gcProbability' => 0]);
            $store = new CacheInquiryStore($yiiCache, $lockDir);
            $service = new MockInquiryService(
                MockInquiryService::DEFAULT_PUBLIC_MPNS,
                $store,
                function () use ($now) {
                    return $now;
                }
            );

            $started = microtime(true);
            $out = $service->createSyntheticResult($this->payload('other@example.test', ['SYNTH-OPTO-005']), $key);
            $elapsed = microtime(true) - $started;

            $this->assertTrue($out['replayed'], 'Must observe reservation committed by lock holder instead of double-creating');
            $this->assertSame($holderResponse, $out['data']);
            $this->assertGreaterThanOrEqual(0.2, $elapsed, 'Inquiry must have waited for the critical section to finish');

            $results = $this->collectProcesses($procs);
            $procs = [];
            $this->assertSame(0, $results[0]['exit'], $results[0]['stderr']);
            $this->assertSame('held-ok', $results[0]['json']['status']);
        } finally {
            $this->cleanupProcesses($procs);
            $this->removeDir($tmpDir);
        }
    }

    /**
     * 所有 get/set 必须发生在 withExclusiveLock 临界区内；抛异常时锁也必须释放。
     */
    public function testServicePerformsAllStoreReadsAndWritesInsideExclusiveLock(): void
    {
        $spy = new class(new \app\service\products\ArrayInquiryStore()) implements InquiryStore {
            public $insideLock = false;
            public $lockCalls = 0;
            public $unlockCalls = 0;
            public $events = [];
            private $inner;

            public function __construct(InquiryStore $inner)
            {
                $this->inner = $inner;
            }

            public function get(string $key): ?array
            {
                $this->events[] = $this->insideLock ? 'get:inside' : 'get:OUTSIDE';
                return $this->inner->get($key);
            }

            public function set(string $key, array $value, int $ttlSeconds): void
            {
                $this->events[] = $this->insideLock ? 'set:inside' : 'set:OUTSIDE';
                $this->inner->set($key, $value, $ttlSeconds);
            }

            public function withExclusiveLock(callable $callback)
            {
                $this->lockCalls++;
                $this->insideLock = true;
                try {
                    return $callback();
                } finally {
                    $this->insideLock = false;
                    $this->unlockCalls++;
                }
            }
        };

        $now = 1700000000;
        $service = new MockInquiryService(MockInquiryService::DEFAULT_PUBLIC_MPNS, $spy, function () use ($now) {
            return $now;
        });
        $payload = [
            'email' => 'a@example.test',
            'consent' => true,
            'items' => [['mpn' => 'SYNTH-LM358-001', 'qty' => 1]],
        ];

        $service->createSyntheticResult($payload, 'K1');
        $service->createSyntheticResult($payload, 'K1'); // 重放
        try {
            $service->createSyntheticResult($payload, 'K2'); // 指纹冲突异常路径
        } catch (\app\service\products\InquiryConflictException $e) {
        }

        $this->assertSame(3, $spy->lockCalls);
        $this->assertSame(3, $spy->unlockCalls);
        $this->assertFalse($spy->insideLock, 'Lock must be released after exception');
        foreach ($spy->events as $ev) {
            $this->assertNotSame('get:OUTSIDE', $ev);
            $this->assertNotSame('set:OUTSIDE', $ev);
        }
    }

    private function startProcess(array $cmd): array
    {
        $pipes = [];
        $proc = proc_open(
            $cmd,
            [0 => ['pipe', 'r'], 1 => ['pipe', 'w'], 2 => ['pipe', 'w']],
            $pipes,
            dirname(__DIR__, 2)
        );
        $this->assertIsResource($proc);
        fclose($pipes[0]);
        return ['proc' => $proc, 'pipes' => $pipes];
    }

    private function collectProcesses(array &$procs): array
    {
        $out = [];
        foreach ($procs as &$entry) {
            $pipes = $entry['pipes'];
            $stdout = stream_get_contents($pipes[1]);
            $stderr = stream_get_contents($pipes[2]);
            fclose($pipes[1]);
            fclose($pipes[2]);
            $exit = proc_close($entry['proc']);
            $json = json_decode($stdout, true);
            $out[] = ['exit' => $exit, 'stdout' => $stdout, 'stderr' => $stderr, 'json' => $json];
        }
        unset($entry);
        $procs = [];
        return $out;
    }

    private function cleanupProcesses(array &$procs): void
    {
        foreach ($procs as &$entry) {
            @proc_terminate($entry['proc']);
            foreach ($entry['pipes'] as $pipe) {
                if (is_resource($pipe)) {
                    @fclose($pipe);
                }
            }
            @proc_close($entry['proc']);
        }
        unset($entry);
        $procs = [];
    }

    private function makeTempDir(string $prefix): string
    {
        $dir = sys_get_temp_dir() . DIRECTORY_SEPARATOR . $prefix . bin2hex(random_bytes(4));
        mkdir($dir, 0777, true);
        return $dir;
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
