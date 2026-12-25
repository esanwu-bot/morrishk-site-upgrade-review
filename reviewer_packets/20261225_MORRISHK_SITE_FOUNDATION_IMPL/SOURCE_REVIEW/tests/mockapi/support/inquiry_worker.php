<?php

/**
 * 测试专用并发询盘子进程：
 * 多个子进程基于共享 FileCache + CacheInquiryStore 同时执行同一契约，验证跨进程互斥幂等与指纹去重。
 *
 * 用法:
 *   服务模式: php inquiry_worker.php service <cacheDir> <lockDir> <startFlagFile> <jobJson>
 *   持锁模式: php inquiry_worker.php hold <cacheDir> <lockDir> <markerFile> <holdMs> <holdJobJson>
 */

use app\service\products\CacheInquiryStore;
use app\service\products\InquiryConflictException;
use app\service\products\MockInquiryService;
use yii\caching\FileCache;

require dirname(__DIR__, 2) . '/_bootstrap.php';
Yii::setAlias('@app', dirname(__DIR__, 3));

$mode = $argv[1];
$cacheDir = $argv[2];
$lockDir = $argv[3];

$yiiCache = new FileCache(['cachePath' => $cacheDir, 'gcProbability' => 0]);
$store = new CacheInquiryStore($yiiCache, $lockDir);

if ($mode === 'hold') {
    $markerFile = $argv[4];
    $holdMs = (int) $argv[5];
    $job = json_decode($argv[6], true);
    $store->withExclusiveLock(function () use ($store, $markerFile, $holdMs, $job) {
        file_put_contents($markerFile, 'locked');
        usleep($holdMs * 1000);
        // 在临界区结束前写入幂等记录（模拟另一并发请求完成占位提交）
        $store->set('idem:' . $job['key'], [
            'response' => $job['response'],
            'recorded_at' => $job['now'],
        ], MockInquiryService::IDEMPOTENCY_TTL_SECONDS);
    });
    echo json_encode(['status' => 'held-ok']);
    exit(0);
}

$startFlag = $argv[4];
$job = json_decode($argv[5], true);

$deadline = microtime(true) + 10.0;
while (!is_file($startFlag)) {
    if (microtime(true) > $deadline) {
        fwrite(STDERR, "start flag timeout\n");
        exit(2);
    }
    usleep(2000);
}

$now = (int) $job['now'];
$service = new MockInquiryService(MockInquiryService::DEFAULT_PUBLIC_MPNS, $store, function () use ($now) {
    return $now;
});

try {
    $result = $service->createSyntheticResult($job['payload'], $job['key']);
    $replayed = !empty($result['replayed']);
    echo json_encode([
        'outcome' => $replayed ? 'replay' : 'created',
        'httpStatus' => $replayed ? 200 : 201,
        'lead_no' => $result['data']['lead_no'],
        'created_at' => $result['data']['created_at'],
        'data' => $result['data'],
    ]);
    exit(0);
} catch (InquiryConflictException $e) {
    echo json_encode([
        'outcome' => 'conflict',
        'httpStatus' => 409,
        'lead_no' => $e->leadNo,
        'created_at' => $e->createdAt,
    ]);
    exit(0);
} catch (\Throwable $e) {
    echo json_encode(['outcome' => 'error', 'error' => get_class($e) . ': ' . $e->getMessage()]);
    exit(1);
}
