<?php

namespace app\service\products;

/**
 * 应用查询端口：只返回通过发布策略的公开条目。
 * Provider 故障必须抛 ProviderException，不得返回空列表或部分数据伪装正常。
 */
interface ProductViewRepository
{
    /**
     * 未找到或不可公开时返回 null；Provider 异常抛 ProviderException。
     */
    public function findPublicByMpn(string $mpn): ?ProductView;

    /**
     * 返回 ['items' => ProductView[], 'total' => int, 'facets' => array, 'match_level' => string, 'cursor_next' => ?string, 'has_more' => bool]。
     */
    public function searchPublic(array $query): array;
}
