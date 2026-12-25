<?php

/**
 * 测试专用锁释放子进程：
 * 获取锁后调用 releaseRefreshLock，并在释放方法内（自身 OS flock 句柄尚未 LOCK_UN/fclose 前）暂停指定毫秒，
 * 用于验证释放窗口内父进程并发的非阻塞 acquireRefreshLock 仍然拿不到锁，直到子进程真正释放句柄。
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
