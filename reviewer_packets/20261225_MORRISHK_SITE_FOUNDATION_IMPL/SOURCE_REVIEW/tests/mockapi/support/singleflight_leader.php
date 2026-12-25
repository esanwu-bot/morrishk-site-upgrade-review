<?php

/**
 * 测试专用 single-flight leader 进程：
 * 取得 FileProductCache 刷新锁后阻塞在仓储读取（可控阻塞仓储），
 * 供父进程验证并发等待者不重复调用仓储、只消费 leader 写入的缓存结果。
 *
 * 用法: php singleflight_leader.php <cacheDir> <markerFile> <sleepMs> <queryJson> [<lockDir>]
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

$yiiCache = new FileCache(['cachePath' => $cacheDir, 'gcProbability' => 0]);
$cache = new FileProductCache($yiiCache, 30, $lockDir);
$inner = new MockProductViewRepository('normal');

$blocking = new class($inner, $markerFile, $sleepMs) implements ProductViewRepository {
    private $inner;
    private $markerFile;
    private $sleepMs;

    public function __construct(ProductViewRepository $inner, string $markerFile, int $sleepMs)
    {
        $this->inner = $inner;
        $this->markerFile = $markerFile;
        $this->sleepMs = $sleepMs;
    }

    public function findPublicByMpn(string $mpn): ?ProductView
    {
        return $this->inner->findPublicByMpn($mpn);
    }

    public function searchPublic(array $query): array
    {
        // 进入仓储即代表 leader 已取得刷新锁；随后阻塞模拟慢速上游读取
        file_put_contents($this->markerFile, 'leader-in-repository');
        usleep($this->sleepMs * 1000);
        return $this->inner->searchPublic($query);
    }
};

$service = new ProductViewService($blocking, $cache, 'mock', false, 5000, 10);
$out = $service->search($query);
echo json_encode([
    'cache_status' => $out['data_source']['cache_status'],
    'total' => $out['data']['total_estimate'],
    'items' => count($out['data']['items']),
]);
