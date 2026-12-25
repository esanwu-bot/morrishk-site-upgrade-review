<?php

namespace app\service\products;

use yii\caching\Cache;

/**
 * 基于 Yii 本地 FileCache/Cache 组件的适配器（不引入新缓存服务、不连接数据库）。
 * 自身再做一次毫秒级 expires_ms 判断，到期即删，保证不回退旧数据。
 *
 * 刷新锁（F-02 原子 compare-and-delete 修正）：
 * - 锁状态独立保存在 $lockDir 下的专用锁文件中（不放入 $cache，避免 flushValues 误清锁）；
 * - acquire 与 release 的全部“读取→比较→写入/清除”过程都在同一个 flock(LOCK_EX) 临界区内完成，且锁文件永不 unlink，
 *   因此不存在 get() 后、delete() 前锁过期并被新 owner 接管的 TOCTOU 竞态；
 * - 锁租约 $lockTtlSeconds 默认 30s，大于 ProductViewService 的刷新最大执行预算（20s）；
 *   若刷新超过预算，服务层不会把结果写入缓存且按超时 fail-closed，避免租约到期后被新 owner 接管还继续发布旧结果。
 */
class FileProductCache implements ProductCache
{
    /** 默认刷新锁租约（秒）：必须大于单次刷新最大执行预算 */
    const DEFAULT_LOCK_TTL_SECONDS = 30;

    /** @var Cache */
    private $cache;

    /** @var int 锁租约（秒） */
    private $lockTtlSeconds;

    /** @var string 锁文件目录 */
    private $lockDir;

    /** @var callable 返回秒级浮点时间的时钟（便于测试租约过期） */
    private $clock;

    public function __construct(
        Cache $cache,
        int $lockTtlSeconds = self::DEFAULT_LOCK_TTL_SECONDS,
        ?string $lockDir = null,
        ?callable $clock = null
    ) {
        $this->cache = $cache;
        $this->lockTtlSeconds = $lockTtlSeconds > 0 ? $lockTtlSeconds : self::DEFAULT_LOCK_TTL_SECONDS;
        $this->lockDir = $lockDir !== null && $lockDir !== ''
            ? $lockDir
            : sys_get_temp_dir() . DIRECTORY_SEPARATOR . 'morrishk-product-locks';
        if (!is_dir($this->lockDir)) {
            @mkdir($this->lockDir, 0777, true);
        }
        $this->clock = $clock ?: function () {
            return microtime(true);
        };
    }

    public function getLockTtlSeconds(): int
    {
        return $this->lockTtlSeconds;
    }

    public function getLockDir(): string
    {
        return $this->lockDir;
    }

    public function get(string $key): ?array
    {
        // 清除 PHP stat 缓存：跨进程等待者轮询时不能因负向缓存看不到 leader 刚写入的缓存文件
        clearstatcache();
        $raw = $this->cache->get('pc_' . sha1($key));
        if (!is_array($raw)) {
            return null;
        }
        if (microtime(true) * 1000 >= (float) $raw['expires_ms']) {
            $this->cache->delete('pc_' . sha1($key));
            return null;
        }
        return $raw['value'];
    }

    public function set(string $key, array $value, int $ttlSeconds, array $documentIds = []): void
    {
        if ($ttlSeconds <= 0) {
            return;
        }
        $this->cache->set('pc_' . sha1($key), [
            'value' => $value,
            'expires_ms' => microtime(true) * 1000 + $ttlSeconds * 1000,
            'doc_ids' => $documentIds,
        ], $ttlSeconds);

        foreach ($documentIds as $docId) {
            $idxKey = 'pcd_' . sha1($docId);
            $keys = $this->cache->get($idxKey);
            $keys = is_array($keys) ? $keys : [];
            if (!in_array($key, $keys, true)) {
                $keys[] = $key;
                $this->cache->set($idxKey, $keys, 86400);
            }
        }
    }

    public function invalidateDocument(string $documentId): void
    {
        $idxKey = 'pcd_' . sha1($documentId);
        $keys = $this->cache->get($idxKey);
        if (is_array($keys)) {
            foreach ($keys as $key) {
                $this->cache->delete('pc_' . sha1($key));
            }
        }
        $this->cache->delete($idxKey);
    }

    public function clear(): void
    {
        // 该组件指向独立缓存目录（@runtime/cache/api-product），只清理本缓存值，不清除进行中的刷新锁
        $this->cache->flushValues();
    }

    /** 打开锁文件并获取排他 flock 临界区句柄（短重试；Windows 下他人持锁时 fopen 也可能 Permission denied） */
    private function openCriticalSectionHandle(string $path, int $maxWaitMs = 1000)
    {
        $deadline = microtime(true) + $maxWaitMs / 1000;
        while (true) {
            clearstatcache();
            $fh = @fopen($path, 'c+');
            if ($fh !== false) {
                if (@flock($fh, LOCK_EX | LOCK_NB)) {
                    return $fh;
                }
                @fclose($fh);
            }
            if (microtime(true) >= $deadline) {
                return false;
            }
            usleep(2000);
        }
    }

    public function acquireRefreshLock(string $key): ?string
    {
        $path = $this->lockFilePath($key);
        // 临界区句柄只包住文件状态读写（正常微秒级），等待上限 1000ms；与文件内 30s 刷新租约无关
        $fh = $this->openCriticalSectionHandle($path, 1000);
        if ($fh === false) {
            return null;
        }
        try {
            $now = (float) call_user_func($this->clock);
            $state = $this->readLockState($fh);
            if ($state === null || $state['token'] === '' || $now >= $state['expires_at']) {
                $token = bin2hex(random_bytes(16));
                $this->writeLockState($fh, [
                    'token' => $token,
                    'expires_at' => $now + $this->lockTtlSeconds,
                ]);
                return $token;
            }
            return null;
        } finally {
            @flock($fh, LOCK_UN);
            @fclose($fh);
        }
    }

    public function releaseRefreshLock(string $key, string $token): void
    {
        if ($token === '') {
            return;
        }
        $path = $this->lockFilePath($key);
        // 释放进入同一临界区句柄协议；短重试等待其他临界区读写完成后原子 compare-and-delete
        $fh = $this->openCriticalSectionHandle($path, 1000);
        if ($fh === false) {
            return;
        }
        try {
            // 原子 compare-and-delete：钩子（仅测试子类覆盖）与读取、比较、清除均在同一 flock 临界区内完成
            $this->beforeReleaseCommit($key, $token);
            $state = $this->readLockState($fh);
            if ($state !== null && $state['token'] !== '' && hash_equals($state['token'], $token)) {
                $this->writeLockState($fh, ['token' => '', 'expires_at' => 0.0]);
            }
        } finally {
            @flock($fh, LOCK_UN);
            @fclose($fh);
        }
    }

    /**
     * 测试接缝：默认空实现。位于 release 的 flock 临界区内、读取锁状态之前，
     * 用于跨进程验证释放临界区与并发获取的互斥串行化。
     */
    protected function beforeReleaseCommit(string $key, string $token): void
    {
    }

    protected function lockFilePath(string $key): string
    {
        return $this->lockDir . DIRECTORY_SEPARATOR . sha1($key) . '.lock';
    }

    /** @return array{token: string, expires_at: float}|null */
    private function readLockState($fh): ?array
    {
        rewind($fh);
        $raw = stream_get_contents($fh);
        if (!is_string($raw) || $raw === '') {
            return null;
        }
        $decoded = json_decode($raw, true);
        if (!is_array($decoded) || !isset($decoded['token']) || !isset($decoded['expires_at']) || !is_string($decoded['token'])) {
            // 损坏内容视为空锁：后续释放比对仍按 token 严格匹配，不会误删持有人的锁
            return null;
        }
        return ['token' => $decoded['token'], 'expires_at' => (float) $decoded['expires_at']];
    }

    private function writeLockState($fh, array $state): void
    {
        $encoded = json_encode($state);
        rewind($fh);
        ftruncate($fh, 0);
        fwrite($fh, $encoded);
        fflush($fh);
    }
}
