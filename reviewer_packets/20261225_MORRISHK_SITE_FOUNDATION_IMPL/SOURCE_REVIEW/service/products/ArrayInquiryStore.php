<?php

namespace app\service\products;

/**
 * 测试/进程内使用的最小内存实现；窗口过期由服务层按注入时钟判断。
 */
class ArrayInquiryStore implements InquiryStore
{
    /** @var array<string, array> */
    private $records = [];

    public function get(string $key): ?array
    {
        return isset($this->records[$key]) ? $this->records[$key] : null;
    }

    public function set(string $key, array $value, int $ttlSeconds): void
    {
        if ($ttlSeconds <= 0) {
            return;
        }
        $this->records[$key] = $value;
    }
}
