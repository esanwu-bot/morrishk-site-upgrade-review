<?php

namespace app\service\products;

use yii\caching\Cache;

/**
 * 基于 Yii 本地 FileCache/Cache 组件的适配器（不引入新缓存服务、不连接数据库）。
 * 自身再做一次毫秒级 expires_ms 判断，到期即删，保证不回退旧数据。
 *
 * 刷新互斥锁（F-02 执行生命周期锁）：
 * - 锁所有权绑定在进程持有的 OS flock(LOCK_EX) 文件句柄上，贯穿「仓储读取 → 结果过滤 → 写缓存 → 释放锁」全过程；
 * - 锁文件中的 lease_expires_at 仅为诊断展示用的参考时间（$leaseReferenceSeconds），绝不参与加锁/抢锁判定：
 *   即使刷新执行时间超过该参考租约边界，只要持有进程仍在执行并持有句柄，其他进程就无法取得锁；
 * - 互斥权只在两种情况下结束：① 持有者在 finally 中调用 releaseRefreshLock（比对实例持有的 owner token 后 LOCK_UN + fclose）；
 *   ② 持有进程异常终止/被杀死/退出，由操作系统自动关闭句柄并回收 flock（无需等待任何租约 TTL）；
 * - 锁文件永不 unlink（所有进程始终打开同一 inode，避免 unlink 后新旧 inode 分离）；
 * - releaseRefreshLock 只操作本实例 $heldLocks 中句柄且 token 匹配的记录，因此旧 token 的迟到释放对当前持有者严格无影响。
 */
class FileProductCache implements ProductCache
{
    /** 参考租约（秒）：仅写入锁文件供诊断观察「执行已越过参考租约边界」，不用于抢锁或释放锁 */
    const DEFAULT_LEASE_REFERENCE_SECONDS = 30;

    /** fopen 遇到瞬时共享冲突时的短重试上限（毫秒）；真正锁占用判定由非阻塞 flock 立即返回 */
    const LOCK_OPEN_RETRY_MS = 50;

    /** @var Cache */
    private $cache;

    /** @var string 锁文件目录 */
    private $lockDir;

    /** @var int 参考租约（秒），仅用于诊断元数据 */
    private $leaseReferenceSeconds;

    /**
     * 本实例当前持有的刷新锁句柄
     * @var array<string, array{token: string, handle: resource}>
     */
    private $heldLocks = [];

    public function __construct(
        Cache $cache,
        int $leaseReferenceSeconds = self::DEFAULT_LEASE_REFERENCE_SECONDS,
        ?string $lockDir = null
    ) {
        $this->cache = $cache;
        $this->leaseReferenceSeconds = $leaseReferenceSeconds > 0 ? $leaseReferenceSeconds : self::DEFAULT_LEASE_REFERENCE_SECONDS;
        $this->lockDir = $lockDir !== null && $lockDir !== ''
            ? $lockDir
            : sys_get_temp_dir() . DIRECTORY_SEPARATOR . 'morrishk-product-locks';
        if (!is_dir($this->lockDir)) {
            @mkdir($this->lockDir, 0777, true);
        }
    }

    public function __destruct()
    {
        // 兜底释放仍持有的句柄（正常路径均由 ProductViewService 在 finally 中按 token 显式释放）
        foreach (array_keys($this->heldLocks) as $key) {
            $entry = $this->heldLocks[$key];
            $this->releaseRefreshLock($key, $entry['token']);
        }
    }

    public function getLeaseReferenceSeconds(): int
    {
        return $this->leaseReferenceSeconds;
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

    /**
     * 获取执行生命周期刷新锁：非阻塞 flock 一旦成功即持续持有该文件句柄，直到 releaseRefreshLock 或进程终止。
     * 锁是否可获取只看 OS flock 占用状态，与参考租约时间无关。
     */
    public function acquireRefreshLock(string $key): ?string
    {
        if (isset($this->heldLocks[$key])) {
            return null;
        }
        $path = $this->lockFilePath($key);
        $deadline = microtime(true) + self::LOCK_OPEN_RETRY_MS / 1000;
        while (true) {
            clearstatcache();
            // Windows 下另一进程刚打开/持有文件时，fopen 可能短暂 Permission denied：仅对 fopen 失败做 50ms 有界重试
            $fh = @fopen($path, 'c+');
            if ($fh !== false) {
                if (!@flock($fh, LOCK_EX | LOCK_NB)) {
                    @fclose($fh);
                    return null;
                }
                $token = bin2hex(random_bytes(16));
                // 元数据中的 lease_expires_at 仅供诊断读取，任何进程都不会据此抢锁
                $now = microtime(true);
                $this->writeLockState($fh, [
                    'token' => $token,
                    'pid' => function_exists('getmypid') ? getmypid() : 0,
                    'acquired_at' => $now,
                    'lease_expires_at' => $now + $this->leaseReferenceSeconds,
                ]);
                // 关键：不执行 flock(LOCK_UN)、不 fclose($fh)，持续持有 OS 排他锁直到显式释放或进程退出
                $this->heldLocks[$key] = ['token' => $token, 'handle' => $fh];
                return $token;
            }
            if (microtime(true) >= $deadline) {
                return null;
            }
            usleep(2000);
        }
    }

    /**
     * 释放本实例持有的刷新锁：只释放与实例记录 token 匹配的句柄，随后 LOCK_UN 并关闭句柄。
     * 非持有者、旧 token、其他实例的 token 调用均为严格 no-op，不可能释放当前持有者的锁。
     */
    public function releaseRefreshLock(string $key, string $token): void
    {
        if ($token === '' || !isset($this->heldLocks[$key])) {
            return;
        }
        $held = $this->heldLocks[$key];
        if (!hash_equals($held['token'], $token)) {
            return;
        }
        $fh = $held['handle'];
        if (is_resource($fh)) {
            // 测试接缝：仍在持有 OS flock 的情况下执行（验证释放窗口内其他进程同样无法获取锁）
            $this->beforeReleaseCommit($key, $token);
            $this->writeLockState($fh, ['token' => '', 'released_at' => microtime(true)]);
            @flock($fh, LOCK_UN);
            @fclose($fh);
        }
        unset($this->heldLocks[$key]);
    }

    /**
     * 测试接缝：默认空实现。在持有者释放自身句柄（LOCK_UN/fclose）之前调用。
     */
    protected function beforeReleaseCommit(string $key, string $token): void
    {
    }

    protected function lockFilePath(string $key): string
    {
        return $this->lockDir . DIRECTORY_SEPARATOR . sha1($key) . '.lock';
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
