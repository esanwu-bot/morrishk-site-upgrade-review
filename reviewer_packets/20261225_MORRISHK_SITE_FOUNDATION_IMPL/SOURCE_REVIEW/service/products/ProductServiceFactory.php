<?php

namespace app\service\products;

use app\service\dsbit\DisabledDsBitProductProvider;
use app\service\dsbit\DsBitProductProvider;
use Yii;
use yii\caching\Cache as YiiCache;

/**
 * 根据服务端参数装配产品应用服务；任何真实 Provider 配置都在此 fail-closed。
 */
class ProductServiceFactory
{
    /**
     * @return array{0: ProductViewService, 1: MockInquiryService, 2: DsBitProductProvider}
     */
    public static function create(array $params, YiiCache $yiiCache, ?ProductCache $cacheAdapter = null): array
    {
        $provider = isset($params['productDataProvider']) ? (string) $params['productDataProvider'] : 'mock';
        $dsbitFlag = !empty($params['dsbitReadEnabledFlag']);
        $scenario = isset($params['mockScenario']) ? (string) $params['mockScenario'] : 'normal';

        // 本期唯一上游 Provider 端口实现固定为禁用实现（选择 dsbit 时提供零 I/O 失败保护）
        $dsbitProvider = new DisabledDsBitProductProvider();

        // 互斥锁文件目录限定在本地 runtime 下（与缓存值分离，不接 Redis/DB）
        $runtimePath = Yii::$app !== null ? Yii::$app->getRuntimePath() : sys_get_temp_dir();
        $productLockDir = $runtimePath . DIRECTORY_SEPARATOR . 'product-locks';
        $inquiryLockDir = $runtimePath . DIRECTORY_SEPARATOR . 'inquiry-locks';

        // 非 mock provider 或试图打开真实读取开关时：绝不构造 Mock 仓储做替代，直接标记 blocked
        if ($provider !== 'mock' || $dsbitFlag) {
            $emptyStoreRepo = new MockProductViewRepository('normal');
            $service = new ProductViewService($emptyStoreRepo, new NullProductCache(), $provider, true);
            return [$service, new MockInquiryService(MockInquiryService::DEFAULT_PUBLIC_MPNS, new CacheInquiryStore($yiiCache, $inquiryLockDir)), $dsbitProvider];
        }

        $cache = $cacheAdapter ?: new FileProductCache($yiiCache, FileProductCache::DEFAULT_LEASE_REFERENCE_SECONDS, $productLockDir);
        $repository = new MockProductViewRepository($scenario);
        $service = new ProductViewService($repository, $cache, 'mock', false);
        return [$service, new MockInquiryService(MockInquiryService::DEFAULT_PUBLIC_MPNS, new CacheInquiryStore($yiiCache, $inquiryLockDir)), $dsbitProvider];
    }

    /**
     * 只装配产品视图服务（供 DI 单独延迟解析；未知场景在请求时以 503 fail-closed 而非入口崩溃）。
     */
    public static function createViewService(array $params, YiiCache $yiiCache, ?ProductCache $cacheAdapter = null): ProductViewService
    {
        return self::create($params, $yiiCache, $cacheAdapter)[0];
    }
}
