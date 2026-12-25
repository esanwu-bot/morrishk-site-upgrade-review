<?php

namespace app\service\products;

/**
 * 测试/进程内使用的最小内存实现；窗口过期由服务层按注入时钟判断。
 */
class ArrayInquiryStore implements InquiryStore
{
    /** @var array<string, array> */
    private $records = [];

    /** @var int 可重入深度（单进程内避免嵌套调用自锁） */
    private $lockDepth = 0;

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

    public function withExclusiveLock(callable $callback)
    {
        if ($this->lockDepth > 0) {
            $this->lockDepth++;
            try {
                return $callback();
            } finally {
                $this->lockDepth--;
            }
        }
        $this->lockDepth = 1;
        try {
            return $callback();
        } finally {
            $this->lockDepth = 0;
        }
    }
}
