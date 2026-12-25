<?php

namespace app\service\products;

/**
 * 将 v4 契约数组 + Morrishk Display Data 映射为内部 ProductView。
 * 不直接输出到页面，也不透传 document_id。
 */
class ProductMapper
{
    const MAPPING_VERSION = 'v4-mapper-1.0';

    /** @var IdentityAdmissibilityPolicy */
    private $admissibility;

    /** @var ProductLocator */
    private $locator;

    public function __construct(IdentityAdmissibilityPolicy $admissibility, ?ProductLocator $locator = null)
    {
        $this->admissibility = $admissibility;
        $this->locator = $locator ?: new ProductLocator();
    }

    /**
     * @throws ProviderProtocolException 结构/字段不合法，或身份 MPN 与展示 MPN 规范化值不一致
     * @throws IdentityRejectedException uid/pbk1 与身份状态非法组合（在生成 ProductView 前拒绝）
     */
    public function map(
        array $v4Data,
        MorrishkDisplayData $display,
        string $provider,
        string $fetchedAt,
        string $policyVersion
    ): ProductView {
        $snapshot = DsBitIdentitySnapshot::fromV4Array($v4Data);
        $this->admissibility->assertLegal($snapshot);

        // 身份 MPN 与展示 MPN 必须一致（按后端唯一归一化规则），否则拒绝形成公开视图：
        // 防止搜索结果（按 display->mpn）与详情定位（按 identity->mpnText）及多文档检测使用不同键。
        $identityMpn = $this->locator->normalizeMpn($snapshot->mpnText);
        $displayMpn = $this->locator->normalizeMpn($display->mpn);
        if ($identityMpn === '' || $identityMpn !== $displayMpn) {
            throw new ProviderProtocolException('Identity mpn does not match display mpn');
        }

        return new ProductView(
            $snapshot,
            $display,
            $provider,
            $display->synthetic,
            $fetchedAt,
            self::MAPPING_VERSION,
            $policyVersion
        );
    }
}
