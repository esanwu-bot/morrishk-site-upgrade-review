<?php

namespace app\service\products;

/**
 * 用例编排：缓存、单飞刷新、发布视图输出与数据源元数据。
 *
 * 安全不变量：
 * - 当配置选择 dsbit 或试图启用 DsBit 开关时（providerBlocked=true），在任何缓存读取之前立即
 *   fail-closed 抛 ProviderConfigException，绝不回退 Mock 缓存或 Mock 仓储；
 * - 只缓存成功公开结果；异常绝不写缓存；TTL 过期即由缓存适配器物理删除，无 stale-if-error。
 */
class ProductViewService
{
    const CACHE_TTL_SECONDS = 60;

    /** 并发等待单飞刷新结果的最长时间；超时 fail-closed 为 ProviderTimeoutException，不并发打上游 */
    const REFRESH_WAIT_TIMEOUT_MS = 5000;

    /** 并发等待期间轮询缓存的间隔 */
    const REFRESH_WAIT_INTERVAL_MS = 10;

    /** 刷新锁租约（秒）：须大于单次刷新最大执行预算，避免刷新未完成时锁过期 */
    const REFRESH_LEASE_TTL_SECONDS = 30;

    /** 单次刷新最大执行预算（毫秒）：超出即丢弃结果并 fail-closed，不写缓存 */
    const REFRESH_MAX_DURATION_MS = 20000;

    /** @var ProductViewRepository */
    private $repository;

    /** @var ProductCache */
    private $cache;

    /** @var string */
    private $configuredProvider;

    /** @var bool 配置层面的真实 Provider 禁用保护 */
    private $providerBlocked;

    /** @var int 等待并发刷新结果的超时（毫秒），默认 5000；测试可注入更短值 */
    private $refreshWaitTimeoutMs;

    /** @var int 等待期间轮询缓存/重试取锁的间隔（毫秒） */
    private $refreshWaitIntervalMs;

    /** @var int 单次刷新最大执行预算（毫秒） */
    private $refreshMaxDurationMs;

    /** @var float 当前刷新截止时间戳（微秒），非刷新阶段为 0 */
    private $refreshDeadlineAt = 0.0;

    public function __construct(
        ProductViewRepository $repository,
        ProductCache $cache,
        string $configuredProvider = 'mock',
        bool $providerBlocked = false,
        int $refreshWaitTimeoutMs = self::REFRESH_WAIT_TIMEOUT_MS,
        int $refreshWaitIntervalMs = self::REFRESH_WAIT_INTERVAL_MS,
        int $refreshMaxDurationMs = self::REFRESH_MAX_DURATION_MS
    ) {
        $this->repository = $repository;
        $this->cache = $cache;
        $this->configuredProvider = $configuredProvider;
        $this->providerBlocked = $providerBlocked;
        $this->refreshWaitTimeoutMs = $refreshWaitTimeoutMs > 0 ? $refreshWaitTimeoutMs : self::REFRESH_WAIT_TIMEOUT_MS;
        $this->refreshWaitIntervalMs = $refreshWaitIntervalMs > 0 ? $refreshWaitIntervalMs : self::REFRESH_WAIT_INTERVAL_MS;
        $this->refreshMaxDurationMs = $refreshMaxDurationMs > 0 ? $refreshMaxDurationMs : self::REFRESH_MAX_DURATION_MS;
    }

    private function assertProviderUsable(): void
    {
        if ($this->providerBlocked || $this->configuredProvider !== 'mock') {
            throw new ProviderConfigException('Selected product provider is disabled in this phase');
        }
    }

    private function baseDataSource(string $cacheStatus): array
    {
        return [
            'provider' => 'mock',
            'synthetic' => true,
            'fetched_at' => ProjectionBackedProductRepository::FIXED_FETCHED_AT,
            'mapping_version' => ProductMapper::MAPPING_VERSION,
            'publication_policy_version' => SyntheticPublicationPolicy::VERSION,
            'cache_status' => $cacheStatus,
        ];
    }

    /**
     * @throws ProviderException
     */
    public function search(array $query): array
    {
        $this->assertProviderUsable();
        $key = 'search:' . hash('sha256', json_encode($query, JSON_UNESCAPED_UNICODE));

        $cached = $this->cache->get($key);
        if ($cached !== null) {
            $cached['data_source']['cache_status'] = 'hit';
            return $cached;
        }

        $out = $this->refreshSingleFlight($key, function () use ($query, $key) {
            $result = $this->repository->searchPublic($query);

            $q = isset($query['q']) ? (string) $query['q'] : '';
            $items = [];
            foreach ($result['items'] as $view) {
                $row = $view->toSummary();
                $row['match_level'] = ProjectionBackedProductRepository::matchLevel($view->display->mpn, $q);
                $items[] = $row;
            }

            $out = [
                'data' => [
                    'items' => $items,
                    'total_estimate' => $result['total'],
                    'facets' => $result['facets'],
                ],
                'meta' => [
                    'match_level' => $result['match_level'],
                    'took_ms' => 0,
                    'cursor' => [
                        'next' => $result['cursor_next'],
                        'has_more' => $result['has_more'],
                    ],
                    'degraded' => false,
                ],
                'data_source' => $this->baseDataSource('miss'),
            ];

            // 只缓存已过滤后的公开数据；在预算与租约有效期内先写缓存再释放锁，等待中的并发请求可立即读到
            if ($this->isRefreshWithinBudget()) {
                $this->cache->set($key, $out, self::CACHE_TTL_SECONDS, []);
            }
            return $out;
        });
        return $out;
    }

    /**
     * @throws ProviderException
     */
    public function detail(string $mpn): ?array
    {
        $this->assertProviderUsable();
        $key = 'model:' . strtoupper(trim($mpn));

        $cached = $this->cache->get($key);
        if ($cached !== null) {
            $cached['data_source']['cache_status'] = 'hit';
            return $cached;
        }

        $out = $this->refreshSingleFlight($key, function () use ($mpn, $key) {
            $view = $this->repository->findPublicByMpn($mpn);
            if ($view === null) {
                // 未公开/不存在不缓存，也不泄露具体原因
                return null;
            }

            $out = [
                'data' => $view->toDetail(),
                'data_source' => array_merge($view->toDataSource(), ['cache_status' => 'miss']),
            ];
            if ($this->isRefreshWithinBudget()) {
                $this->cache->set($key, $out, self::CACHE_TTL_SECONDS, [$view->identity->documentId]);
            }
            return $out;
        });
        return $out;
    }

    /**
     * @throws ProviderException
     */
    public function home(string $locale, ?string $sectionsParam = null): array
    {
        $this->assertProviderUsable();
        $key = 'home:' . $locale . ':' . md5((string) $sectionsParam);

        $cached = $this->cache->get($key);
        if ($cached !== null) {
            $cached['data_source']['cache_status'] = 'hit';
            return $cached;
        }

        $out = $this->refreshSingleFlight($key, function () use ($locale, $sectionsParam, $key) {
            // 首页只从公开仓储读取推荐条目，未批准数据绝无可能进入分区
            $result = $this->repository->searchPublic(['limit' => 20, 'sort' => 'relevance']);
            $recommended = array_map(function (ProductView $v) {
                return $v->toSummary();
            }, $result['items']);

            $categories = [
                ['id' => 102, 'name' => 'Analog ICs', 'slug' => 'analog-ics', 'path' => '/categories/analog-ics'],
                ['id' => 101, 'name' => 'Microcontrollers (MCU)', 'slug' => 'microcontrollers', 'path' => '/categories/microcontrollers'],
                ['id' => 103, 'name' => 'Discrete semiconductors', 'slug' => 'discrete-semiconductors', 'path' => '/categories/discrete-semiconductors'],
                ['id' => 104, 'name' => 'Logic ICs', 'slug' => 'logic-ics', 'path' => '/categories/logic-ics'],
            ];

            $allSections = [
                [
                    'key' => 'banner',
                    'type' => 'banner',
                    'title' => 'Synthetic demo catalog',
                    'subtitle' => 'SYNTHETIC DATA / NOT LIVE DSBIT',
                    'order' => 1,
                    'empty' => false,
                    'items' => [[
                        'id' => 'synth-b1',
                        'title' => 'Synthetic parts for integration testing',
                        'subtitle' => 'SYNTHETIC DATA / NOT LIVE DSBIT',
                        'image_url' => '/mock/banner-search.svg',
                        'href' => '/search?q=SYNTH',
                        'sort' => 1,
                    ]],
                ],
                [
                    'key' => 'recommended',
                    'type' => 'model_list',
                    'title' => 'Recommended synthetic parts',
                    'subtitle' => 'SYNTHETIC DATA / NOT LIVE DSBIT',
                    'order' => 2,
                    'empty' => count($recommended) === 0,
                    'empty_reason' => count($recommended) === 0 ? 'no_data' : null,
                    'items' => $recommended,
                ],
                [
                    'key' => 'categories',
                    'type' => 'category_list',
                    'title' => 'Browse by category',
                    'order' => 3,
                    'empty' => false,
                    'items' => $categories,
                ],
                [
                    'key' => 'entry',
                    'type' => 'entry_list',
                    'title' => 'How we help',
                    'order' => 4,
                    'empty' => false,
                    'items' => [
                        ['key' => 'bom', 'title' => 'BOM sourcing', 'description' => 'Synthetic RFQ demo', 'href' => '/rfq', 'sort' => 1],
                        ['key' => 'search', 'title' => 'Search synthetic parts', 'description' => 'SYNTHETIC DATA / NOT LIVE DSBIT', 'href' => '/search', 'sort' => 2],
                    ],
                ],
            ];
            foreach ($allSections as $i => $sec) {
                if (array_key_exists('empty_reason', $sec) && $sec['empty_reason'] === null) {
                    unset($allSections[$i]['empty_reason']);
                }
            }

            $allowedKeys = ['banner', 'recommended', 'categories', 'entry'];
            if ($sectionsParam !== null && trim($sectionsParam) !== '') {
                $wanted = array_intersect(array_map('trim', explode(',', $sectionsParam)), $allowedKeys);
                $allSections = array_values(array_filter($allSections, function ($sec) use ($wanted) {
                    return in_array($sec['key'], $wanted, true);
                }));
            }

            $out = [
                'data' => [
                    'schema_version' => 1,
                    'locale' => $locale,
                    'generated_at' => ProjectionBackedProductRepository::FIXED_FETCHED_AT,
                    'sections' => $allSections,
                ],
                'data_source' => $this->baseDataSource('miss'),
            ];
            if ($this->isRefreshWithinBudget()) {
                $this->cache->set($key, $out, self::CACHE_TTL_SECONDS, []);
            }
            return $out;
        });
        return $out;
    }

    /**
     * 真正的 single-flight 刷新：
     * - 取得 owner token 的请求执行仓储读取并写缓存，finally 按 token 释放锁；
     * - 未取得锁的并发请求不调用仓储，轮询等待 leader 写入缓存（命中返回 hit）；
     *   若 leader 失败/返回不可缓存结果并释放锁，则重新竞争锁后自行刷新；
     * - 等待超过 REFRESH_WAIT_TIMEOUT_MS 仍无结果时 fail-closed 为 ProviderTimeoutException；
     * - 租约保护：锁租约默认 30s（REFRESH_LEASE_TTL_SECONDS）大于单次刷新最大执行预算默认 20s
     *   （REFRESH_MAX_DURATION_MS）；一旦刷新超过预算，结果不写缓存、不返回给调用方，按超时 fail-closed，
     *   避免租约到期锁被其他请求接管后，旧 owner 仍写入过期结果或并发重复刷新生效。
     *
     * @return array|null
     * @throws ProviderException
     */
    private function refreshSingleFlight(string $key, callable $refresh)
    {
        $token = $this->cache->acquireRefreshLock($key);
        if ($token === null) {
            $deadline = microtime(true) + $this->refreshWaitTimeoutMs / 1000;
            while (true) {
                $cached = $this->cache->get($key);
                if ($cached !== null) {
                    $cached['data_source']['cache_status'] = 'hit';
                    return $cached;
                }
                $token = $this->cache->acquireRefreshLock($key);
                if ($token !== null) {
                    break;
                }
                if (microtime(true) >= $deadline) {
                    throw new ProviderTimeoutException('Timed out waiting for concurrent refresh');
                }
                usleep($this->refreshWaitIntervalMs * 1000);
            }
        }
        $this->refreshDeadlineAt = microtime(true) + $this->refreshMaxDurationMs / 1000;
        try {
            $result = $refresh();
            if (!$this->isRefreshWithinBudget()) {
                throw new ProviderTimeoutException('Refresh exceeded max execution budget');
            }
            return $result;
        } finally {
            $this->refreshDeadlineAt = 0.0;
            $this->cache->releaseRefreshLock($key, $token);
        }
    }

    private function isRefreshWithinBudget(): bool
    {
        return $this->refreshDeadlineAt > 0.0 && microtime(true) <= $this->refreshDeadlineAt;
    }
}
