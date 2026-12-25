<?php

namespace app\service\products;

/**
 * 合成询盘的幂等/指纹记录存储端口。
 *
 * 本轮仅使用内存或本地缓存实现（不连接数据库、不写真实商机、不发邮件）；
 * 窗口过期由 MockInquiryService 依据注入时钟判定，存储 TTL 仅用于本地缓存清理。
 * withExclusiveLock 提供跨请求/跨进程互斥临界区，保证“读取幂等键 → 读取指纹 → 写入两条记录”整体原子。
 */
interface InquiryStore
{
    public function get(string $key): ?array;

    public function set(string $key, array $value, int $ttlSeconds): void;

    /**
     * 在存储级互斥锁内执行回调并返回其结果；同一实现的其他并发 withExclusiveLock 调用必须阻塞等待。
     * 临界区内只执行本地内存/缓存读写，禁止外部网络或数据库 I/O。
     *
     * @return mixed 回调返回值
     */
    public function withExclusiveLock(callable $callback);
}
