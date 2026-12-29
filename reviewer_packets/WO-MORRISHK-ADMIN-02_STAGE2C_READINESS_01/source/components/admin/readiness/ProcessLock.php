<?php

namespace app\components\admin\readiness;

/**
 * Bounded cross-process file lock (flock) for readiness verification.
 *
 * The lock is advisory coordination only; pending state is always derived from
 * the append-only audit JSONL, never from lock-file presence.
 */
class ProcessLock
{
    private $handle;
    private $path;

    private function __construct($handle, $path)
    {
        $this->handle = $handle;
        $this->path = $path;
    }

    public static function acquire($path, $timeoutMs = 5000)
    {
        $dir = dirname($path);
        if (!is_dir($dir) && !@mkdir($dir, 0700, true)) {
            throw new LockTimeoutException('Unable to create lock directory: ' . $dir);
        }
        $handle = @fopen($path, 'c+');
        if (!is_resource($handle)) {
            throw new LockTimeoutException('Unable to open lock file: ' . $path);
        }

        $timeoutMs = max(0, (int) $timeoutMs);
        $deadline = microtime(true) + ($timeoutMs / 1000.0);
        do {
            if (flock($handle, LOCK_EX | LOCK_NB)) {
                return new self($handle, $path);
            }
            usleep(20000);
        } while (microtime(true) < $deadline);

        fclose($handle);
        throw new LockTimeoutException('Timed out waiting for lock: ' . $path);
    }

    public function release()
    {
        if (is_resource($this->handle)) {
            flock($this->handle, LOCK_UN);
            fclose($this->handle);
        }
        $this->handle = null;
    }

    public function __destruct()
    {
        $this->release();
    }
}