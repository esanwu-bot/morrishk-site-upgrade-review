<?php

namespace app\service\products;

/**
 * 将 MPN 等批准键解析为唯一公开条目；同一 MPN 关联多个不同文档时 fail-closed。
 */
class ProductLocator
{
    public function normalizeMpn(string $mpn): string
    {
        return strtoupper(trim($mpn));
    }

    /**
     * 统计一组公开候选中同一 MPN 对应的不同 document_id 数量（歧义检测）。
     */
    public function countDistinctDocumentsForMpn(string $mpn, array $views): int
    {
        $needle = $this->normalizeMpn($mpn);
        $docs = [];
        foreach ($views as $view) {
            if ($view instanceof ProductView && $this->normalizeMpn($view->identity->mpnText) === $needle) {
                $docs[$view->identity->documentId] = true;
            }
        }
        return count($docs);
    }

    /**
     * 仅当候选恰好唯一对应一个文档时返回视图；0 个或多于 1 个文档均返回 null（不随机选记录）。
     */
    public function resolveUnique(string $mpn, array $views): ?ProductView
    {
        $needle = $this->normalizeMpn($mpn);
        $byDoc = [];
        foreach ($views as $view) {
            if ($view instanceof ProductView && $this->normalizeMpn($view->identity->mpnText) === $needle) {
                $byDoc[$view->identity->documentId] = $view;
            }
        }
        if (count($byDoc) !== 1) {
            return null;
        }
        return reset($byDoc);
    }
}
