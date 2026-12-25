<?php

namespace app\service\products;

/**
 * 产品公开数据缓存端口。只缓存已通过发布策略的数据，绝不缓存异常或未批准记录。
 */
interface ProductCache
{
    public function get(string $key): ?array;

    public function set(string $key, array $value, int $ttlSeconds, array $documentIds = []): void;

    public function invalidateDocument(string $documentId): void;

    public function clear(): void;

    /**
     * 单飞锁：成功返回唯一 owner token，失败（已有刷新在进行）返回 null。
     * 调用方不得在未取得锁时绕过单飞并发刷新。
     */
    public function acquireRefreshLock(string $key): ?string;

    /**
     * 仅当当前锁仍由该 owner token 持有时才释放，避免误释放其他请求后来取得的锁。
     */
    public function releaseRefreshLock(string $key, string $token): void;
}
