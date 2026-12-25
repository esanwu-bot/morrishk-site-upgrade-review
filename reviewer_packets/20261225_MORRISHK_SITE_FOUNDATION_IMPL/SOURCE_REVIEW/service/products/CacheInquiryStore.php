<?php

namespace app\service\products;

use yii\caching\Cache as YiiCache;

/**
 * 基于既有本地缓存组件的合成询盘幂等存储（键名只保存哈希，不落邮箱/型号原文）。
 * 不引入 Redis/DB/第三方服务；缓存值只包含 synthetic 响应与窗口时间戳。
 */
class CacheInquiryStore implements InquiryStore
{
    /** @var YiiCache */
    private $cache;

    public function __construct(YiiCache $cache)
    {
        $this->cache = $cache;
    }

    public function get(string $key): ?array
    {
        $value = $this->cache->get('inq_' . sha1($key));
        return is_array($value) ? $value : null;
    }

    public function set(string $key, array $value, int $ttlSeconds): void
    {
        if ($ttlSeconds <= 0) {
            return;
        }
        $this->cache->set('inq_' . sha1($key), $value, $ttlSeconds);
    }
}
