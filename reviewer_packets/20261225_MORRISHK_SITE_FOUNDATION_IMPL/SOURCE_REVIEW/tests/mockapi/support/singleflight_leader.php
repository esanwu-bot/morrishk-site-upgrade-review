<?php

/**
 * 测试专用 single-flight leader 进程：
 * 取得 FileProductCache 刷新锁后阻塞在仓储读取（可控阻塞仓储），
 * 供父进程验证并发等待者不重复调用仓储、只消费 leader 写入的缓存结果。
 *
 * 用法: php singleflight_leader.php <cacheDir> <markerFile> <sleepMs> <queryJson> [<lockDir>] [<leaseRefSeconds>] [<budgetMs>] [<statsFile>]
 */

use app\service\products\FileProductCache;
use app\service\products\MockProductViewRepository;
use app\service\products\ProductView;
use app\service\products\ProductViewRepository;
use app\service\products\ProductViewService;
use yii\caching\FileCache;

require dirname(__DIR__, 2) . '/_bootstrap.php';
Yii::setAlias('@app', dirname(__DIR__, 3));

list(, $cacheDir, $markerFile, $sleepMs, $queryJson) = $argv;
$lockDir = isset($argv[5]) && $argv[5] !== '' ? $argv[5] : null;
$sleepMs = (int) $sleepMs;
$query = json_decode($queryJson, true);
$leaseRefSeconds = isset($argv[6]) && (int) $argv[6] > 0 ? (int) $argv[6] : 30;
$budgetMs = isset($argv[7]) && (int) $argv[7] > 0 ? (int) $argv[7] : ProductViewService::REFRESH_MAX_DURATION_MS;
$statsFile = isset($argv[8]) ? (string) $argv[8] : '';

/**
 * 测试共享并发统计（独立于被测锁文件的 flock 临界区，记录同时处于仓储中的活跃执行数与时间戳）
 */
function repoStatsEnter(string $statsFile): void
{
    if ($statsFile === '') {
        return;
    }
    $fh = fopen($statsFile . '.mutex', 'c+');
    flock($fh, LOCK_EX);
    $s = is_file($statsFile) ? json_decode((string) file_get_contents($statsFile), true) : null;
    if (!is_array($s)) {
        $s = ['active' => 0, 'max_active' => 0, 'total_calls' => 0];
    }
    $s['active']++;
    $s['total_calls']++;
    $s['max_active'] = max($s['max_active'], $s['active']);
    file_put_contents($statsFile, json_encode($s));
    flock($fh, LOCK_UN);
    fclose($fh);
}

function repoStatsLeave(string $statsFile): void
{
    if ($statsFile === '') {
        return;
    }
    $fh = fopen($statsFile . '.mutex', 'c+');
    flock($fh, LOCK_EX);
    $s = is_file($statsFile) ? json_decode((string) file_get_contents($statsFile), true) : ['active' => 1];
    $s['active'] = max(0, (int) $s['active'] - 1);
    file_put_contents($statsFile, json_encode($s));
    flock($fh, LOCK_UN);
    fclose($fh);
}

$yiiCache = new FileCache(['cachePath' => $cacheDir, 'gcProbability' => 0]);
$cache = new FileProductCache($yiiCache, $leaseRefSeconds, $lockDir);
$inner = new MockProductViewRepository('normal');

$blocking = new class($inner, $markerFile, $sleepMs, $statsFile, $lockDir) implements ProductViewRepository {
    private $inner;
    private $markerFile;
    private $sleepMs;
    private $statsFile;
    private $lockDir;
    public $enterAt = 0.0;
    public $exitAt = 0.0;
    public $leaseExpiresAt = 0.0;

    public function __construct(ProductViewRepository $inner, string $markerFile, int $sleepMs, string $statsFile, ?string $lockDir)
    {
        $this->inner = $inner;
        $this->markerFile = $markerFile;
        $this->sleepMs = $sleepMs;
        $this->statsFile = $statsFile;
        $this->lockDir = $lockDir !== null ? $lockDir : sys_get_temp_dir() . DIRECTORY_SEPARATOR . 'morrishk-product-locks';
    }

    public function findPublicByMpn(string $mpn): ?ProductView
    {
        return $this->inner->findPublicByMpn($mpn);
    }

    public function searchPublic(array $query): array
    {
        // 进入仓储即代表 leader 已取得刷新锁；读取锁文件内记录的真实参考租约到期时间（仅诊断用）
        $this->enterAt = microtime(true);
        foreach (glob($this->lockDir . DIRECTORY_SEPARATOR . '*.lock') ?: [] as $lf) {
            $meta = json_decode((string) file_get_contents($lf), true);
            if (is_array($meta) && isset($meta['lease_expires_at']) && (int) ($meta['pid'] ?? 0) === getmypid()) {
                $this->leaseExpiresAt = (float) $meta['lease_expires_at'];
            }
        }
        file_put_contents($this->markerFile, 'leader-in-repository');
        repoStatsEnter($this->statsFile);
        try {
            usleep($this->sleepMs * 1000);
            return $this->inner->searchPublic($query);
        } finally {
            repoStatsLeave($this->statsFile);
            $this->exitAt = microtime(true);
        }
    }
};

$service = new ProductViewService($blocking, $cache, 'mock', false, 8000, 10, $budgetMs);
try {
    $out = $service->search($query);
    echo json_encode([
        'cache_status' => $out['data_source']['cache_status'],
        'total' => $out['data']['total_estimate'],
        'items' => count($out['data']['items']),
        'enter_at' => $blocking->enterAt,
        'exit_at' => $blocking->exitAt,
        'lease_expires_at' => $blocking->leaseExpiresAt,
    ]);
} catch (\app\service\products\ProviderTimeoutException $e) {
    echo json_encode([
        'error' => 'timeout',
        'message' => $e->getMessage(),
        'enter_at' => $blocking->enterAt,
        'exit_at' => $blocking->exitAt,
        'lease_expires_at' => $blocking->leaseExpiresAt,
    ]);
}
