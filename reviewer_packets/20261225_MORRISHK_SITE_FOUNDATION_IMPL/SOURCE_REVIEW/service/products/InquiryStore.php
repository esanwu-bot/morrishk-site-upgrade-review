<?php

namespace app\service\products;

/**
 * 合成询盘的幂等/指纹记录存储端口。
 *
 * 本轮仅使用内存或本地缓存实现（不连接数据库、不写真实商机、不发邮件）；
 * 窗口过期由 MockInquiryService 依据注入时钟判定，存储 TTL 仅用于本地缓存清理。
 */
interface InquiryStore
{
    public function get(string $key): ?array;

    public function set(string $key, array $value, int $ttlSeconds): void;
}
