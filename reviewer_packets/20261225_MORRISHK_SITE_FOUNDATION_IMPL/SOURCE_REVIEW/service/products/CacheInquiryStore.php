<?php

namespace app\service\products;

use yii\caching\Cache as YiiCache;

/**
 * 基于既有本地缓存组件的合成询盘幂等存储（键名只保存哈希，不落邮箱/型号原文）。
 * 不引入 Redis/DB/第三方服务；缓存值只包含 synthetic 响应与窗口时间戳。
 *
 * 并发保护（F-03 修正）：
 * - 记录值仍存于注入的 Yii 本地缓存（FileCache / ArrayCache）；
 * - withExclusiveLock 通过专用互斥锁文件上的 flock(LOCK_EX | LOCK_NB) 轮询实现跨进程互斥临界区，
 *   把“读幂等键 → 读指纹 → 写幂等记录 + 写指纹记录”整体包在同一临界区内，消除并发同时读到空记录而双建的竞争；
 * - 锁文件只存放空内容（flock 内核锁语义，不依赖文件内容），锁文件不 unlink，避免 inode 复用竞态；
 * - 超过锁等待上限仍未取得互斥锁时抛 ProviderTimeoutException（fail-closed，由 API 映射为 503，绝不双建）。
 */
class CacheInquiryStore implements InquiryStore
{
    /** 等待互斥锁的最长时间（毫秒） */
    const LOCK_WAIT_TIMEOUT_MS = 3000;

    /** 互斥锁轮询间隔（毫秒） */
    const LOCK_WAIT_INTERVAL_MS = 5;

    /** @var YiiCache */
    private $cache;

    /** @var string 互斥锁文件目录 */
    private $lockDir;

    /** @var int 可重入深度（同进程同实例嵌套调用直接复用外层临界区） */
    private $lockDepth = 0;

    /** @var int 互斥锁最长等待毫秒数 */
    private $lockWaitTimeoutMs;

    public function __construct(YiiCache $cache, ?string $lockDir = null, int $lockWaitTimeoutMs = self::LOCK_WAIT_TIMEOUT_MS)
    {
        $this->cache = $cache;
        $this->lockDir = $lockDir !== null && $lockDir !== ''
            ? $lockDir
            : sys_get_temp_dir() . DIRECTORY_SEPARATOR . 'morrishk-inquiry-locks';
        if (!is_dir($this->lockDir)) {
            @mkdir($this->lockDir, 0777, true);
        }
        $this->lockWaitTimeoutMs = $lockWaitTimeoutMs > 0 ? $lockWaitTimeoutMs : self::LOCK_WAIT_TIMEOUT_MS;
    }

    public function get(string $key): ?array
    {
        $value = $this->cache->get('inq_' . sha1($key));
        return is_array($value) ? $value : null;
    }

    public function set(string $key, array $value, int $ttlSeconds): void
    {
        if ($ttlSeconds <= 0) {
            return;
        }
        $this->cache->set('inq_' . sha1($key), $value, $ttlSeconds);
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

        $mutexPath = $this->lockDir . DIRECTORY_SEPARATOR . 'inquiry-idem-mutex.lock';
        $deadline = microtime(true) + $this->lockWaitTimeoutMs / 1000;
        $acquired = false;
        $fh = false;
        // 注意：Windows 下其他进程持有 flock 时 fopen 可能直接返回 Permission denied，
        // 因此 fopen 与 flock 必须放在同一个有界非阻塞重试循环内（失败即视为锁忙稍后重试）。
        while (!$acquired) {
            clearstatcache();
            $fh = @fopen($mutexPath, 'c+');
            if ($fh !== false) {
                if (@flock($fh, LOCK_EX | LOCK_NB)) {
                    $acquired = true;
                    break;
                }
                @fclose($fh);
            }
            if (microtime(true) >= $deadline) {
                throw new ProviderTimeoutException('Timed out acquiring inquiry idempotency lock');
            }
            usleep(self::LOCK_WAIT_INTERVAL_MS * 1000);
        }

        $this->lockDepth = 1;
        try {
            return $callback();
        } finally {
            $this->lockDepth = 0;
            @flock($fh, LOCK_UN);
            @fclose($fh);
        }
    }

    public function getLockDir(): string
    {
        return $this->lockDir;
    }
}
