<?php

namespace app\service\products;

/**
 * 纯内存缓存（可注入时钟以便测试 TTL 与过期后不回退 stale）。
 * 锁为单进程内 owner-token 语义：取得后一直持有到显式按 token 释放，不因时间到期被他人抢占。
 */
class ArrayProductCache implements ProductCache
{
    /** @var array<string, array{value: array, expires_ms: float, doc_ids: array}> */
    private $entries = [];

    /** @var array<string, string> 锁 key → owner token */
    private $locks = [];

    /** @var callable */
    private $clockMs;

    public function __construct(?callable $clockMs = null)
    {
        $this->clockMs = $clockMs ?: function () {
            return microtime(true) * 1000;
        };
    }

    public function get(string $key): ?array
    {
        if (!isset($this->entries[$key])) {
            return null;
        }
        $entry = $this->entries[$key];
        if (($this->clockMs)() >= $entry['expires_ms']) {
            // 到期立即物理移除，杜绝 stale-if-error 复用
            unset($this->entries[$key]);
            return null;
        }
        return $entry['value'];
    }

    public function set(string $key, array $value, int $ttlSeconds, array $documentIds = []): void
    {
        if ($ttlSeconds <= 0) {
            return;
        }
        $this->entries[$key] = [
            'value' => $value,
            'expires_ms' => ($this->clockMs)() + $ttlSeconds * 1000,
            'doc_ids' => $documentIds,
        ];
    }

    public function invalidateDocument(string $documentId): void
    {
        foreach ($this->entries as $key => $entry) {
            if (in_array($documentId, $entry['doc_ids'], true)) {
                unset($this->entries[$key]);
            }
        }
    }

    public function clear(): void
    {
        $this->entries = [];
    }

    public function acquireRefreshLock(string $key): ?string
    {
        if (isset($this->locks[$key])) {
            return null;
        }
        $token = bin2hex(random_bytes(16));
        $this->locks[$key] = $token;
        return $token;
    }

    public function releaseRefreshLock(string $key, string $token): void
    {
        if (isset($this->locks[$key]) && $token !== '' && hash_equals($this->locks[$key], $token)) {
            unset($this->locks[$key]);
        }
    }
}
