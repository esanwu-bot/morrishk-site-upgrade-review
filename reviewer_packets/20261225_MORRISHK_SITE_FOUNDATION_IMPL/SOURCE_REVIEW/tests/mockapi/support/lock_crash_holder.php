<?php

/**
 * 测试专用持锁进程：取得锁并写入 marker 后 sleep 挂起，供父进程强制终止（kill）以验证
 * 操作系统在进程退出时自动回收 flock，无需等待任何参考租约 TTL 到期。
 *
 * 用法: php lock_crash_holder.php <cacheDir> <lockDir> <markerFile> <key> <leaseRefSeconds>
 */

use app\service\products\FileProductCache;
use yii\caching\FileCache;

require dirname(__DIR__, 2) . '/_bootstrap.php';
Yii::setAlias('@app', dirname(__DIR__, 3));

list(, $cacheDir, $lockDir, $markerFile, $key) = $argv;
$leaseRef = isset($argv[5]) ? (int) $argv[5] : 30;

$cache = new FileProductCache(new FileCache(['cachePath' => $cacheDir, 'gcProbability' => 0]), $leaseRef, $lockDir);
$token = $cache->acquireRefreshLock($key);
if ($token === null) {
    fwrite(STDERR, "could not acquire lock\n");
    exit(1);
}
file_put_contents($markerFile, json_encode(['token' => $token, 'pid' => getmypid()]));
sleep(30);
echo json_encode(['released_at_end' => true]);
