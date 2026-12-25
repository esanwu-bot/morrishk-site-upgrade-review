<?php

namespace app\service\products;

/**
 * 确定性 synthetic Mock 询盘：不写真实商机、不发邮件、不连接数据库、不依赖随机数。
 *
 * 契约语义（docs/phase1/03-api-contract.yaml /inquiries）：
 * - 同一 Idempotency-Key 在 24h 内重放：返回首次结果（HTTP 200 + 相同 lead_no），不重新计算；
 * - 业务指纹（规范化邮箱 + 型号集合）在 10 分钟窗口内重复（不同幂等键）：抛 InquiryConflictException（HTTP 409 + 已有 lead_no）；
 * - 时间窗口由注入时钟判定（默认 time()，测试可注入固定时钟）；lead_no/created_at 仍为确定性 synthetic 值。
 *
 * 并发保证（F-03 修正）：上述“读幂等键 → 读指纹 → 写幂等记录与指纹记录”全部在 InquiryStore::withExclusiveLock
 * 互斥临界区内原子完成。因此在本地单节点缓存/文件锁范围内，同 key 并发（含不同请求体）只会有 1 个请求新建（201），
 * 其余重放首次结果（200）；不同 key 同业务指纹并发只会有 1 个请求新建，其余收到 409 与已有 lead_no。
 * 存储仅使用进程内内存或既有本地缓存（InquiryStore），不形成真实业务持久化；非跨机分布式锁（不在本轮范围）。
 */
class MockInquiryService
{
    const DEFAULT_PUBLIC_MPNS = [
        'SYNTH-LM358-001',
        'SYNTH-OPTO-005',
        'SYNTH-SPECIAL+1/2',
    ];

    /** 幂等键重放窗口：24 小时 */
    const IDEMPOTENCY_TTL_SECONDS = 86400;

    /** 业务指纹重复窗口：10 分钟 */
    const FINGERPRINT_WINDOW_SECONDS = 600;

    /** @var string[] */
    private $publicMpns;

    /** @var InquiryStore */
    private $store;

    /** @var callable */
    private $clock;

    public function __construct(
        array $publicMpns = self::DEFAULT_PUBLIC_MPNS,
        ?InquiryStore $store = null,
        ?callable $clock = null
    ) {
        $this->publicMpns = array_map('strtoupper', $publicMpns);
        $this->store = $store ?: new ArrayInquiryStore();
        $this->clock = $clock ?: function () {
            return time();
        };
    }

    /**
     * @return array{data: array, replayed: bool}
     * @throws InquiryConflictException 业务指纹在 10 分钟窗口内重复
     */
    public function createSyntheticResult(array $payload, string $idempotencyKey): array
    {
        // 互斥临界区：占位/去重判断与写入必须整体原子，避免并发请求同时读到空记录后双建
        return $this->store->withExclusiveLock(function () use ($payload, $idempotencyKey) {
            $now = (int) call_user_func($this->clock);

            // 1) 同一 Idempotency-Key 在 24h 内重放：原样返回首次结果，不比较请求体
            $idemKey = 'idem:' . $idempotencyKey;
            $existing = $this->store->get($idemKey);
            if (is_array($existing)
                && isset($existing['recorded_at'], $existing['response'])
                && is_array($existing['response'])
                && ($now - (int) $existing['recorded_at']) < self::IDEMPOTENCY_TTL_SECONDS
            ) {
                return ['data' => $existing['response'], 'replayed' => true];
            }

            // 2) 业务指纹：规范化邮箱 + 型号集合（去重、排序，顺序不敏感）
            $email = strtolower(trim((string) ($payload['email'] ?? '')));
            $items = isset($payload['items']) && is_array($payload['items']) ? $payload['items'] : [];
            $mpns = [];
            foreach ($items as $item) {
                if (is_array($item) && isset($item['mpn']) && is_string($item['mpn'])) {
                    $mpns[] = $item['mpn'];
                }
            }
            $normalizedSet = array_values(array_unique(array_map(function ($mpn) {
                return strtoupper(trim($mpn));
            }, $mpns)));
            sort($normalizedSet, SORT_STRING);
            $fingerprint = hash('sha256', $email . '|' . implode(',', $normalizedSet));

            $fpKey = 'fp:' . $fingerprint;
            $fpRecord = $this->store->get($fpKey);
            if (is_array($fpRecord)
                && isset($fpRecord['recorded_at'], $fpRecord['lead_no'])
                && ($now - (int) $fpRecord['recorded_at']) < self::FINGERPRINT_WINDOW_SECONDS
            ) {
                $createdAt = isset($fpRecord['created_at'])
                    ? (string) $fpRecord['created_at']
                    : ProjectionBackedProductRepository::FIXED_FETCHED_AT;
                throw new InquiryConflictException((string) $fpRecord['lead_no'], $createdAt);
            }

            // 3) 新建确定性 synthetic 结果并立即占位写入两条记录（仍在同一互斥临界区内）
            //    lead_no 由指纹 + 幂等键 + 提交时刻确定性派生（不使用随机数），窗口过期后重新提交得到新 lead_no
            $digest = hash('sha256', $fingerprint . '|' . $idempotencyKey . '|' . $now);
            $suffix = str_pad((string) (hexdec(substr($digest, 0, 6)) % 1000000), 6, '0', STR_PAD_LEFT);

            $matched = 0;
            foreach ($mpns as $mpn) {
                // 仅精确对照固定公开 MPN；未公开型号绝不计入匹配成功
                if (in_array(strtoupper(trim($mpn)), $this->publicMpns, true)) {
                    $matched++;
                }
            }

            $response = [
                'lead_no' => 'MR-261225-' . $suffix,
                'status' => 'new',
                'created_at' => ProjectionBackedProductRepository::FIXED_FETCHED_AT,
                'item_count' => count($mpns),
                'matched_count' => $matched,
                'query_token' => 'synth-qtoken-' . substr($digest, 6, 16),
            ];

            $this->store->set($idemKey, ['response' => $response, 'recorded_at' => $now], self::IDEMPOTENCY_TTL_SECONDS);
            $this->store->set($fpKey, [
                'lead_no' => $response['lead_no'],
                'created_at' => $response['created_at'],
                'recorded_at' => $now,
            ], self::FINGERPRINT_WINDOW_SECONDS);

            return ['data' => $response, 'replayed' => false];
        });
    }

    /**
     * 兼容旧调用：只返回响应数据（重放与新建均返回首次/新建结果）。
     */
    public function createSynthetic(array $payload, string $idempotencyKey): array
    {
        $result = $this->createSyntheticResult($payload, $idempotencyKey);
        return $result['data'];
    }
}
