<?php

namespace app\service\products;

/**
 * 业务指纹（邮箱 + 型号集合）在 10 分钟窗口内重复提交时抛出。
 * 仅携带已有 lead_no / created_at 供 409 响应使用，不含原始邮箱或型号列表。
 */
class InquiryConflictException extends \RuntimeException
{
    /** @var string */
    public $leadNo;

    /** @var string */
    public $createdAt;

    public function __construct(string $leadNo, string $createdAt)
    {
        parent::__construct('Duplicate inquiry fingerprint');
        $this->leadNo = $leadNo;
        $this->createdAt = $createdAt;
    }
}
