<?php

/**
 * 测试专用锁释放子进程：
 * 获取锁后调用 releaseRefreshLock，并在释放临界区内（flock 未释放、读取状态之前）暂停指定毫秒，
 * 用于验证父进程并发的 acquireRefreshLock 必须阻塞等待该临界区结束，证明释放与获取互斥原子。
 *
 * 用法: php lock_release_pause.php <cacheDir> <lockDir> <markerFile> <key> <pauseMs>
 */

use app\service\products\FileProductCache;
use yii\caching\FileCache;

require dirname(__DIR__, 2) . '/_bootstrap.php';
Yii::setAlias('@app', dirname(__DIR__, 3));

list(, $cacheDir, $lockDir, $markerFile, $key) = $argv;
$pauseMs = (int) $argv[5];

$yiiCache = new FileCache(['cachePath' => $cacheDir, 'gcProbability' => 0]);
$cache = new class($yiiCache, $lockDir, $markerFile, $pauseMs) extends FileProductCache {
    private $markerFile;
    private $pauseMs;

    public function __construct($yiiCache, string $lockDir, string $markerFile, int $pauseMs)
    {
        parent::__construct($yiiCache, 30, $lockDir);
        $this->markerFile = $markerFile;
        $this->pauseMs = $pauseMs;
    }

    protected function beforeReleaseCommit(string $key, string $token): void
    {
        file_put_contents($this->markerFile, $token);
        usleep($this->pauseMs * 1000);
    }
};

$token = $cache->acquireRefreshLock($key);
if ($token === null) {
    fwrite(STDERR, "could not acquire initial lock\n");
    exit(1);
}
$cache->releaseRefreshLock($key, $token);
echo json_encode(['released' => $token]);
exit(0);
