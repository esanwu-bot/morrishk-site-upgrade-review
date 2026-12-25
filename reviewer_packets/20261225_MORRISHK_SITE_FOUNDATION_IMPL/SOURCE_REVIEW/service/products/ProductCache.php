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
     * 单飞刷新锁：成功返回唯一 owner token，已有持有者未释放时返回 null（绝不因时间/租约到期提前转让）。
     * 实现须保证互斥权覆盖持有者整个执行生命周期（FileProductCache 以持续持有的 OS flock 句柄实现，
     * 进程异常退出时由 OS 回收；ArrayProductCache 在单进程内持有到显式释放）。
     * 调用方不得在未取得锁时绕过单飞并发刷新。
     */
    public function acquireRefreshLock(string $key): ?string;

    /**
     * 按 owner token 释放：仅释放当前仍由该 token 持有的锁，错误 token 或旧 token 的迟到释放不得影响当前持有者。
     * FileProductCache 只释放本实例持有的句柄，不存在 get+delete 的 TOCTOU 竞态。
     */
    public function releaseRefreshLock(string $key, string $token): void;
}
