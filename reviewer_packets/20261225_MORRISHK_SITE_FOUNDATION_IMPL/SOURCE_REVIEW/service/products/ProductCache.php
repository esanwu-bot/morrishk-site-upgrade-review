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
     * 单飞锁：成功返回唯一 owner token，失败（已有刷新在进行且租约未到期）返回 null。
     * 锁带有租约（lease）上限，防止持锁进程崩溃后永久死锁；租约须大于单次刷新最大执行预算。
     * 调用方不得在未取得锁时绕过单飞并发刷新。
     */
    public function acquireRefreshLock(string $key): ?string;

    /**
     * 原子 compare-and-delete：仅当当前锁仍由该 owner token 持有时才清除。
     * 读取、比较、清除必须在同一原子临界区内完成，确保过期旧 owner 的迟到释放不会误删新 owner 的锁。
     */
    public function releaseRefreshLock(string $key, string $token): void;
}
