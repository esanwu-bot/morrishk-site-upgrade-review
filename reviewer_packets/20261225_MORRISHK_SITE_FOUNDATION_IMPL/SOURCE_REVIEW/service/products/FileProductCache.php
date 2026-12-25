<?php

namespace app\service\products;

use yii\caching\Cache;

/**
 * 基于 Yii 本地 FileCache/Cache 组件的适配器（不引入新缓存服务、不连接数据库）。
 * 自身再做一次毫秒级 expires_ms 判断，到期即删，保证不回退旧数据。
 */
class FileProductCache implements ProductCache
{
    /** @var Cache */
    private $cache;

    public function __construct(Cache $cache)
    {
        $this->cache = $cache;
    }

    public function get(string $key): ?array
    {
        $raw = $this->cache->get('pc_' . sha1($key));
        if (!is_array($raw)) {
            return null;
        }
        if (microtime(true) * 1000 >= (float) $raw['expires_ms']) {
            $this->cache->delete('pc_' . sha1($key));
            return null;
        }
        return $raw['value'];
    }

    public function set(string $key, array $value, int $ttlSeconds, array $documentIds = []): void
    {
        if ($ttlSeconds <= 0) {
            return;
        }
        $this->cache->set('pc_' . sha1($key), [
            'value' => $value,
            'expires_ms' => microtime(true) * 1000 + $ttlSeconds * 1000,
            'doc_ids' => $documentIds,
        ], $ttlSeconds);

        foreach ($documentIds as $docId) {
            $idxKey = 'pcd_' . sha1($docId);
            $keys = $this->cache->get($idxKey);
            $keys = is_array($keys) ? $keys : [];
            if (!in_array($key, $keys, true)) {
                $keys[] = $key;
                $this->cache->set($idxKey, $keys, 86400);
            }
        }
    }

    public function invalidateDocument(string $documentId): void
    {
        $idxKey = 'pcd_' . sha1($documentId);
        $keys = $this->cache->get($idxKey);
        if (is_array($keys)) {
            foreach ($keys as $key) {
                $this->cache->delete('pc_' . sha1($key));
            }
        }
        $this->cache->delete($idxKey);
    }

    public function clear(): void
    {
        // 该组件指向独立缓存目录（@runtime/cache/api-product），只清理本缓存值
        $this->cache->flushValues();
    }

    public function acquireRefreshLock(string $key): ?string
    {
        $token = bin2hex(random_bytes(8));
        $lockKey = 'pcl_' . sha1($key);
        return $this->cache->add($lockKey, $token, 10) ? $token : null;
    }

    public function releaseRefreshLock(string $key, string $token): void
    {
        $lockKey = 'pcl_' . sha1($key);
        $current = $this->cache->get($lockKey);
        // compare-and-delete：只释放自己持有的锁，避免误删其他请求后来取得的新锁
        if (is_string($current) && hash_equals($current, $token)) {
            $this->cache->delete($lockKey);
        }
    }
}
