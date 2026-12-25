<?php

namespace app\service\products;

class NullProductCache implements ProductCache
{
    public function get(string $key): ?array
    {
        return null;
    }

    public function set(string $key, array $value, int $ttlSeconds, array $documentIds = []): void
    {
    }

    public function invalidateDocument(string $documentId): void
    {
    }

    public function clear(): void
    {
    }

    public function acquireRefreshLock(string $key): ?string
    {
        // 无存储缓存仅用于禁用保护路径（服务在读取缓存前已 fail-closed）；仍返回唯一 token 保持契约完整
        return bin2hex(random_bytes(8));
    }

    public function releaseRefreshLock(string $key, string $token): void
    {
    }
}
