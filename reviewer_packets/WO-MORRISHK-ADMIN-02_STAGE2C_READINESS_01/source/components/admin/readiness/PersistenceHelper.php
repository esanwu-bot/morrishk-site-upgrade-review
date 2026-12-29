<?php

namespace app\components\admin\readiness;

/**
 * PHP 7.4-compatible append-only JSONL persistence helper for Admin audit.
 *
 * Design properties:
 * - one JSON object per line, UTF-8, newline terminated;
 * - every record carries a SHA-256 checksum over canonical JSON payload;
 * - all appends, scans and rotations share one bounded flock;
 * - secrets/tokens/full Evidence payload keys are rejected;
 * - failed or partial writes are truncated back when possible and always
 *   reported as PersistenceException (never false success);
 * - scan fails closed on incomplete/corrupt lines.
 *
 * Durability note: PHP 7.4.3 has no fsync() function. When fsync() exists it is
 * called; otherwise the helper relies on fflush() + read-back verification and
 * records this runtime limitation in the readiness report.
 */
class PersistenceHelper
{
    const SCHEMA = 'morrishk.admin.audit.v1';
    const ACTIVE_FILE = 'audit.jsonl';
    const LOCK_FILE = 'audit.lock';

    private $auditDir;
    private $lockWaitMs;
    private $fsyncUsed = false;

    private static $allowedEvents = [
        'pending_commit',
        'committed',
        'failed',
        'recovery_unresolved',
        'manual_resolution',
    ];

    private static $forbiddenKeyPattern = '/^(password|passwd|pwd|secret|token|access_token|refresh_token|api_key|private_key|credential|credentials|cookie|authorization|evidence|full_evidence)$/i';

    public function __construct($auditDir, $options = [])
    {
        $this->auditDir = rtrim((string) $auditDir, "/\\");
        $this->lockWaitMs = isset($options['lock_wait_ms']) ? (int) $options['lock_wait_ms'] : 5000;
        $createDir = !array_key_exists('create_dir', $options) || (bool) $options['create_dir'];
        $initialize = !array_key_exists('initialize', $options) || (bool) $options['initialize'];

        if ($createDir && !is_dir($this->auditDir)) {
            if (!@mkdir($this->auditDir, 0700, true) && !is_dir($this->auditDir)) {
                throw new PersistenceException('Unable to create audit directory: ' . $this->auditDir);
            }
        }
        if ($initialize && is_dir($this->auditDir)) {
            $active = $this->activeFile();
            if (!file_exists($active)) {
                $fh = @fopen($active, 'c+b');
                if (!is_resource($fh)) {
                    throw new PersistenceException('Unable to initialize audit file: ' . $active);
                }
                fclose($fh);
            }
        }
    }

    public function auditDirectory()
    {
        return $this->auditDir;
    }

    public function activeFile()
    {
        return $this->auditDir . DIRECTORY_SEPARATOR . self::ACTIVE_FILE;
    }

    public function lockFile()
    {
        return $this->auditDir . DIRECTORY_SEPARATOR . self::LOCK_FILE;
    }

    public function fsyncUsed()
    {
        return $this->fsyncUsed;
    }

    /**
     * Append one complete audit record.
     *
     * @param array $record
     * @return array persisted record including schema/record_id/recorded_at/record_sha256
     */
    public function append(array $record)
    {
        $record = $this->prepareRecord($record);
        $this->assertSafeRecord($record);
        $this->validateRecord($record, true);

        $line = $this->encodeRecord($record) . "\n";
        $lock = ProcessLock::acquire($this->lockFile(), $this->lockWaitMs);
        $fh = null;
        $beforeSize = null;
        try {
            $active = $this->activeFile();
            $fh = @fopen($active, 'c+b');
            if (!is_resource($fh)) {
                throw new PersistenceException('Unable to open audit file for append: ' . $active);
            }
            if (!flock($fh, LOCK_EX)) {
                throw new PersistenceException('Unable to lock audit file for append.');
            }
            if (fseek($fh, 0, SEEK_END) !== 0) {
                throw new PersistenceException('Unable to seek audit file end.');
            }
            $beforeSize = ftell($fh);
            if ($beforeSize === false) {
                throw new PersistenceException('Unable to determine audit file offset.');
            }

            $written = @fwrite($fh, $line);
            if ($written === false || $written !== strlen($line)) {
                $this->bestEffortTruncate($fh, $beforeSize);
                throw new PersistenceException(
                    'Audit append incomplete: expected ' . strlen($line) . ' bytes, wrote ' . var_export($written, true)
                );
            }
            if (!@fflush($fh)) {
                $this->bestEffortTruncate($fh, $beforeSize);
                throw new PersistenceException('Audit append fflush failed.');
            }
            if (function_exists('fsync')) {
                @fsync($fh);
                $this->fsyncUsed = true;
            }

            // Read-back verification under the same lock prevents false success.
            if (!@fflush($fh) || fseek($fh, $beforeSize, SEEK_SET) !== 0) {
                $this->bestEffortTruncate($fh, $beforeSize);
                throw new PersistenceException('Audit append read-back seek failed.');
            }
            $readBack = '';
            while (!feof($fh)) {
                $chunk = fread($fh, 8192);
                if ($chunk === false) {
                    break;
                }
                $readBack .= $chunk;
            }
            if ($readBack !== $line) {
                $this->bestEffortTruncate($fh, $beforeSize);
                throw new PersistenceException('Audit append read-back verification mismatch.');
            }

            flock($fh, LOCK_UN);
            fclose($fh);
            $fh = null;
            return $record;
        } catch (PersistenceException $e) {
            throw $e;
        } catch (\Throwable $e) {
            if (is_resource($fh)) {
                if ($beforeSize !== null) {
                    $this->bestEffortTruncate($fh, $beforeSize);
                }
            }
            throw new PersistenceException('Audit append failed: ' . $e->getMessage(), $e);
        } finally {
            if (is_resource($fh)) {
                @flock($fh, LOCK_UN);
                @fclose($fh);
            }
            $lock->release();
        }
    }

    /**
     * Scan all retained audit files (rotated numeric parts then active).
     * Fails closed on missing active file, unreadable path, missing newline,
     * invalid JSON or checksum mismatch.
     *
     * @return array
     */
    public function readAll()
    {
        $lock = ProcessLock::acquire($this->lockFile(), $this->lockWaitMs);
        try {
            if (!is_dir($this->auditDir)) {
                throw new CorruptAuditException('Audit directory is missing: ' . $this->auditDir);
            }
            $active = $this->activeFile();
            if (!is_file($active)) {
                throw new CorruptAuditException('Active audit file is missing or not a regular file: ' . $active);
            }

            $rotated = [];
            $entries = @scandir($this->auditDir);
            if ($entries === false) {
                throw new CorruptAuditException('Unable to list audit directory.');
            }
            foreach ($entries as $entry) {
                if (preg_match('/^audit-([0-9]{6})\.jsonl$/', $entry, $m)) {
                    $rotated[(int) $m[1]] = $entry;
                }
            }
            ksort($rotated);
            $files = array_values($rotated);
            $files[] = self::ACTIVE_FILE;

            $records = [];
            foreach ($files as $file) {
                $path = $this->auditDir . DIRECTORY_SEPARATOR . $file;
                if (!is_file($path) || !is_readable($path)) {
                    throw new CorruptAuditException('Audit file is not readable: ' . $file);
                }
                $contents = @file_get_contents($path);
                if ($contents === false) {
                    throw new CorruptAuditException('Failed to read audit file: ' . $file);
                }
                if ($contents === '') {
                    continue;
                }
                if (substr($contents, -1) !== "\n") {
                    throw new CorruptAuditException('Incomplete audit line (missing newline) in ' . $file);
                }
                $lines = explode("\n", substr($contents, 0, -1));
                foreach ($lines as $idx => $line) {
                    if ($line === '') {
                        throw new CorruptAuditException('Empty audit line in ' . $file . ' at line ' . ($idx + 1));
                    }
                    $record = json_decode($line, true);
                    if (!is_array($record) || json_last_error() !== JSON_ERROR_NONE) {
                        throw new CorruptAuditException('Invalid JSON audit line in ' . $file . ' at line ' . ($idx + 1));
                    }
                    $this->verifyChecksum($record, $file, $idx + 1);
                    $this->assertSafeRecord($record);
                    $this->validateRecord($record, false);
                    $records[] = $record;
                }
            }
            return $records;
        } finally {
            $lock->release();
        }
    }

    /**
     * Rotate the active audit file into the next numbered file under the same
     * lock used by append and scan. Returns rotated file name or null if empty.
     *
     * @return string|null
     */
    public function rotate()
    {
        $lock = ProcessLock::acquire($this->lockFile(), $this->lockWaitMs);
        try {
            $active = $this->activeFile();
            if (!is_file($active)) {
                throw new PersistenceException('Active audit file is missing or not a regular file: ' . $active);
            }
            $size = @filesize($active);
            if ($size === false) {
                throw new PersistenceException('Unable to stat active audit file.');
            }
            if ($size === 0) {
                return null;
            }

            $max = 0;
            $entries = @scandir($this->auditDir);
            if ($entries === false) {
                throw new PersistenceException('Unable to list audit directory for rotation.');
            }
            foreach ($entries as $entry) {
                if (preg_match('/^audit-([0-9]{6})\.jsonl$/', $entry, $m)) {
                    $max = max($max, (int) $m[1]);
                }
            }
            $rotatedName = sprintf('audit-%06d.jsonl', $max + 1);
            $rotatedPath = $this->auditDir . DIRECTORY_SEPARATOR . $rotatedName;
            if (!@rename($active, $rotatedPath)) {
                throw new PersistenceException('Unable to rotate active audit file.');
            }
            $fh = @fopen($active, 'c+b');
            if (!is_resource($fh)) {
                // Try to restore the active file name to avoid silent data loss.
                @rename($rotatedPath, $active);
                throw new PersistenceException('Unable to recreate active audit file after rotation.');
            }
            fclose($fh);
            return $rotatedName;
        } finally {
            $lock->release();
        }
    }

    private function prepareRecord(array $record)
    {
        if (!isset($record['schema'])) {
            $record['schema'] = self::SCHEMA;
        }
        if (!isset($record['record_id'])) {
            $record['record_id'] = 'rec-' . bin2hex(random_bytes(8));
        }
        if (!isset($record['recorded_at'])) {
            $dt = new \DateTimeImmutable('now', new \DateTimeZone('UTC'));
            $record['recorded_at'] = $dt->format('Y-m-d\TH:i:s.u\Z');
        }
        unset($record['record_sha256']);
        return $record;
    }

    private function encodeRecord(array $record)
    {
        $payload = $record;
        unset($payload['record_sha256']);
        $record['record_sha256'] = hash('sha256', $this->canonicalJson($payload));
        return json_encode($record, JSON_UNESCAPED_UNICODE | JSON_UNESCAPED_SLASHES);
    }

    private function verifyChecksum(array $record, $file, $lineNo)
    {
        if (!isset($record['record_sha256']) || !is_string($record['record_sha256'])) {
            throw new CorruptAuditException('Missing record_sha256 in ' . $file . ' line ' . $lineNo);
        }
        $expected = $record['record_sha256'];
        $payload = $record;
        unset($payload['record_sha256']);
        $actual = hash('sha256', $this->canonicalJson($payload));
        if (!hash_equals($expected, $actual)) {
            throw new CorruptAuditException('Checksum mismatch in ' . $file . ' line ' . $lineNo);
        }
    }

    private function canonicalJson($value)
    {
        $normalized = $this->normalizeForCanonicalJson($value);
        return json_encode($normalized, JSON_UNESCAPED_UNICODE | JSON_UNESCAPED_SLASHES);
    }

    private function normalizeForCanonicalJson($value)
    {
        if (!is_array($value)) {
            return $value;
        }
        $isList = array_keys($value) === range(0, count($value) - 1);
        if (!$isList) {
            ksort($value);
        }
        foreach ($value as $k => $v) {
            $value[$k] = $this->normalizeForCanonicalJson($v);
        }
        return $value;
    }

    private function assertSafeRecord(array $record, $path = 'record')
    {
        foreach ($record as $key => $value) {
            if (is_string($key) && preg_match(self::$forbiddenKeyPattern, $key)) {
                throw new PersistenceException('Sensitive audit field is forbidden: ' . $path . '.' . $key);
            }
            if (is_array($value)) {
                $this->assertSafeRecord($value, $path . '.' . $key);
            }
        }
    }

    private function validateRecord(array $record, $forAppend)
    {
        if (!isset($record['schema']) || $record['schema'] !== self::SCHEMA) {
            throw new CorruptAuditException('Unsupported or missing audit schema.');
        }
        if (!isset($record['event']) || !in_array($record['event'], self::$allowedEvents, true)) {
            throw new CorruptAuditException('Invalid audit event.');
        }
        if (!isset($record['operation_id']) || !is_string($record['operation_id']) || $record['operation_id'] === '') {
            throw new CorruptAuditException('Missing operation_id.');
        }
        if (!isset($record['product_id']) || !is_int($record['product_id']) || $record['product_id'] <= 0) {
            throw new CorruptAuditException('Missing or invalid product_id.');
        }
        if (!isset($record['record_id']) || !is_string($record['record_id']) || $record['record_id'] === '') {
            throw new CorruptAuditException('Missing record_id.');
        }
        if (!isset($record['recorded_at']) || !is_string($record['recorded_at']) || $record['recorded_at'] === '') {
            throw new CorruptAuditException('Missing recorded_at.');
        }

        if ($record['event'] === 'pending_commit') {
            if (!isset($record['before_revision'], $record['expected_after_revision'])
                || !is_string($record['before_revision']) || !is_string($record['expected_after_revision'])
                || $record['before_revision'] === '' || $record['expected_after_revision'] === '') {
                throw new CorruptAuditException('pending_commit requires before_revision and expected_after_revision.');
            }
        } elseif ($record['event'] === 'recovery_unresolved') {
            if (!isset($record['current_revision']) || !is_string($record['current_revision'])) {
                throw new CorruptAuditException('recovery_unresolved requires current_revision.');
            }
        } elseif ($record['event'] === 'manual_resolution') {
            if (!isset($record['resolved_as']) || !in_array($record['resolved_as'], ['committed', 'failed'], true)) {
                throw new CorruptAuditException('manual_resolution requires resolved_as committed|failed.');
            }
            if (!isset($record['operator']) || !is_string($record['operator']) || trim($record['operator']) === '') {
                throw new CorruptAuditException('manual_resolution requires operator.');
            }
            if (!isset($record['reason']) || !is_string($record['reason']) || trim($record['reason']) === '') {
                throw new CorruptAuditException('manual_resolution requires reason.');
            }
            if (!isset($record['current_revision']) || !is_string($record['current_revision'])) {
                throw new CorruptAuditException('manual_resolution requires current_revision.');
            }
        }
    }

    private function bestEffortTruncate($fh, $size)
    {
        if (!is_resource($fh) || $size === null) {
            return;
        }
        @fflush($fh);
        @ftruncate($fh, $size);
        @fflush($fh);
    }
}