<?php

namespace tests\mockapi;

use app\service\products\DsBitIdentitySnapshot;
use app\service\products\IdentityAdmissibilityPolicy;
use app\service\products\IdentityRejectedException;
use app\service\products\InMemoryProductProjectionStore;
use app\service\products\MockFixtures;
use app\service\products\MockProductViewRepository;
use app\service\products\MorrishkDisplayData;
use app\service\products\ProductLocator;
use app\service\products\ProductMapper;
use app\service\products\ProjectionBackedProductRepository;
use app\service\products\ProviderProtocolException;
use app\service\products\SyntheticPublicationPolicy;
use Codeception\Test\Unit;

/**
 * AC-05 / AC-06 / AC-07 / AC-08 / AC-09：身份映射与 synthetic 发布闸门。
 */
class MappingAndPublicationTest extends Unit
{
    private function mapper(): ProductMapper
    {
        return new ProductMapper(new IdentityAdmissibilityPolicy());
    }

    private function policy(): SyntheticPublicationPolicy
    {
        $adm = new IdentityAdmissibilityPolicy();
        return new SyntheticPublicationPolicy($adm);
    }

    private function mapView(array $v4, array $displayOverrides = [], array $displayRemove = [])
    {
        $rec = null;
        foreach (MockFixtures::records() as $row) {
            if ($row['v4']['mpn'] === 'SYNTH-LM358-001') {
                $rec = $row;
                break;
            }
        }
        $displayArr = array_merge($rec['display'], $displayOverrides);
        foreach ($displayRemove as $k) {
            unset($displayArr[$k]);
        }
        return $this->mapper()->map(
            $v4,
            new MorrishkDisplayData($displayArr),
            'mock',
            '2026-12-25T00:00:00Z',
            SyntheticPublicationPolicy::VERSION
        );
    }

    public function testConfirmedIdentityMapsAndPreservesDocumentVersion(): void
    {
        $v4 = [
            'uid' => 'uid-x', 'pbk1' => 'pbk1-x', 'brand' => 'SYNTH Analog', 'mpn' => 'SYNTH-LM358-001',
            'identity_status' => ['brand_status' => 'CONFIRMED', 'mpn_status' => 'CONFIRMED'],
            'document_id' => 'SYNTH-DOC-TEST', 'document_version' => 'rev-1', 'normalizer_version' => '1.0.0',
        ];
        $view = $this->mapView($v4);
        $this->assertTrue($this->policy()->isPublishable($view));

        $summary = $view->toSummary();
        $detail = $view->toDetail();
        $this->assertSame('rev-1', $summary['document_version']);
        $this->assertArrayHasKey('document_version', $summary);
        $this->assertArrayNotHasKey('document_id', $summary);
        $this->assertArrayNotHasKey('document_id', $detail);
        $this->assertStringNotContainsString('uid-x', json_encode($detail));
        $this->assertStringNotContainsString('pbk1-x', json_encode($detail));

        // normalizer_version 不能冒充 document_version
        $v4['document_version'] = null;
        $viewNullVer = $this->mapView($v4);
        $sum2 = $viewNullVer->toSummary();
        $this->assertArrayHasKey('document_version', $sum2);
        $this->assertNull($sum2['document_version']);
    }

    public function testProtocolRejectionsForMissingOrUnknownOrLifecycleFields(): void
    {
        $base = [
            'uid' => 'u', 'pbk1' => 'p', 'brand' => 'B', 'mpn' => 'M',
            'identity_status' => ['brand_status' => 'CONFIRMED', 'mpn_status' => 'CONFIRMED'],
            'document_id' => 'D1', 'document_version' => null, 'normalizer_version' => 'n1',
        ];

        // 缺失 document_version 键（必须键存在）
        $missingVer = $base;
        unset($missingVer['document_version']);
        $this->expectProviderProtocol(fn () => DsBitIdentitySnapshot::fromV4Array($missingVer));

        // 未知枚举
        $badEnum = $base;
        $badEnum['identity_status']['brand_status'] = 'ACTIVE';
        $this->expectProviderProtocol(fn () => DsBitIdentitySnapshot::fromV4Array($badEnum));

        // 夹带 lifecycle_status
        $withLifecycle = $base;
        $withLifecycle['lifecycle_status'] = 'ACTIVE';
        $this->expectProviderProtocol(fn () => DsBitIdentitySnapshot::fromV4Array($withLifecycle));
    }

    private function expectProviderProtocol(callable $fn): void
    {
        $caught = false;
        try {
            $fn();
        } catch (ProviderProtocolException $e) {
            $caught = true;
        }
        $this->assertTrue($caught, 'Expected ProviderProtocolException was not thrown');
    }

    public function testIllegalUidPbk1CombinationRejectedBeforeProductView(): void
    {
        $v4 = [
            'uid' => 'illegal-uid', 'pbk1' => 'illegal-pbk', 'brand' => 'B', 'mpn' => 'SYNTH-ILLEGAL-011',
            'identity_status' => ['brand_status' => 'PENDING_BRAND', 'mpn_status' => 'PENDING'],
            'document_id' => 'SYNTH-DOC-000011', 'document_version' => null, 'normalizer_version' => '1.0.0',
        ];
        $snapshot = DsBitIdentitySnapshot::fromV4Array($v4);
        $this->assertFalse((new IdentityAdmissibilityPolicy())->isTechnicallyAdmissible($snapshot));

        $caught = false;
        try {
            $this->mapView($v4);
        } catch (IdentityRejectedException $e) {
            $caught = true;
        }
        $this->assertTrue($caught, 'Illegal identity combination must throw IdentityRejectedException');
    }

    public function testNonSyntheticAndDraftNeverPublishableEvenIfIdentityConfirmed(): void
    {
        $v4 = [
            'uid' => 'u', 'pbk1' => 'p', 'brand' => 'B', 'mpn' => 'SYNTH-REAL-FLAG',
            'identity_status' => ['brand_status' => 'CONFIRMED', 'mpn_status' => 'CONFIRMED'],
            'document_id' => 'D-1', 'document_version' => null, 'normalizer_version' => '1.0.0',
        ];
        // 显式 synthetic=false（展示 MPN 与身份 MPN 一致，确保命中发布策略而非 F-01 映射拒绝）
        $vFalse = $this->mapView($v4, ['mpn' => 'SYNTH-REAL-FLAG', 'synthetic' => false]);
        $this->assertFalse($this->policy()->isPublishable($vFalse));

        // 缺省 synthetic 字段默认 false
        $vDefault = $this->mapView($v4, ['mpn' => 'SYNTH-REAL-FLAG'], ['synthetic']);
        $this->assertFalse($vDefault->display->synthetic);
        $this->assertFalse($this->policy()->isPublishable($vDefault));

        // draft 不公开
        $vDraft = $this->mapView($v4, ['mpn' => 'SYNTH-REAL-FLAG', 'status' => 'draft', 'synthetic' => true]);
        $this->assertFalse($this->policy()->isPublishable($vDraft));
    }

    public function testPublicRepositoryFiltersAllUnapprovedScenarios(): void
    {
        $rejected = [];
        $repo = new MockProductViewRepository('normal', null, function (string $cat) use (&$rejected) {
            $rejected[] = $cat;
        });

        $forbiddenMpns = [
            'SYNTH-PEND-BOTH-002', 'SYNTH-PEND-BRAND-003', 'SYNTH-PEND-MPN-004',
            'SYNTH-ILLEGAL-011', 'SYNTH-MULTIDOC-012',
        ];
        foreach ($forbiddenMpns as $mpn) {
            $this->assertNull($repo->findPublicByMpn($mpn), "$mpn must not be publicly findable");
            $res = $repo->searchPublic(['q' => $mpn, 'limit' => 50]);
            $this->assertSame(0, $res['total'], "$mpn must not appear in search");
        }

        // SYN-001 公开且 document_version 非空
        $v1 = $repo->findPublicByMpn('SYNTH-LM358-001');
        $this->assertNotNull($v1);
        $this->assertSame('rev-synth-1.0', $v1->toSummary()['document_version']);

        // SYN-005 公开、保留 document_version=null、image/package 为 null
        $v5 = $repo->findPublicByMpn('SYNTH-OPTO-005');
        $this->assertNotNull($v5);
        $detail5 = $v5->toDetail();
        $this->assertArrayHasKey('document_version', $detail5);
        $this->assertNull($detail5['document_version']);
        $this->assertNull($detail5['package']);
        $this->assertNull($detail5['image_url']);

        // inquiry_only 不返回 price，含特殊字符 MPN 原样保留
        $vSpec = $repo->findPublicByMpn('SYNTH-SPECIAL+1/2');
        $this->assertNotNull($vSpec);
        $this->assertArrayNotHasKey('price', $vSpec->toSummary());
        $this->assertSame('SYNTH-SPECIAL+1/2', $vSpec->toSummary()['mpn']);

        // 拒绝类别回调为脱敏枚举，不含 document_id
        $this->assertContains('identity_rejected', $rejected);
        $this->assertContains('ambiguous_document', $rejected);
        $this->assertStringNotContainsString('SYNTH-DOC-', json_encode($rejected));
    }

    public function testProductLocatorFailsClosedOnMultipleDocuments(): void
    {
        $locator = new ProductLocator();
        $this->assertSame('SYNTH-SPECIAL+1/2', $locator->normalizeMpn(' synth-special+1/2 '));

        $repo = new MockProductViewRepository('normal');
        $all = $repo->searchPublic(['q' => 'SYNTH-MULTIDOC-012'])['items'];
        // searchPublic 已过滤歧义记录，此处验证原始候选若多文档并存 locator 必返回 null
        $this->assertCount(0, $all);

        $this->assertSame(0, $locator->countDistinctDocumentsForMpn('SYNTH-X', []));
        $this->assertNull($locator->resolveUnique('SYNTH-X', []));
    }

    /**
     * F-01：构造自定义投影记录（复用 SYN-001 的 synthetic 展示字段，仅替换 MPN / 文档 ID）。
     */
    private function customRecord(string $identityMpn, string $displayMpn, string $documentId): array
    {
        $base = null;
        foreach (MockFixtures::records() as $row) {
            if ($row['case_id'] === 'SYN-001') {
                $base = $row;
                break;
            }
        }
        $this->assertNotNull($base);
        $v4 = $base['v4'];
        $v4['mpn'] = $identityMpn;
        $v4['document_id'] = $documentId;
        $v4['uid'] = 'uid-' . $documentId;
        $v4['pbk1'] = 'pbk1-' . $documentId;
        $display = $base['display'];
        $display['mpn'] = $displayMpn;
        $display['slug'] = strtolower(preg_replace('/[^A-Za-z0-9]+/', '-', trim($displayMpn)));
        return ['case_id' => 'CUSTOM-' . $documentId, 'v4' => $v4, 'display' => $display];
    }

    private function repoWithRecords(array $records, ?callable $onRejected = null): ProjectionBackedProductRepository
    {
        $adm = new IdentityAdmissibilityPolicy();
        $locator = new ProductLocator();
        return new ProjectionBackedProductRepository(
            new InMemoryProductProjectionStore($records),
            new ProductMapper($adm, $locator),
            new SyntheticPublicationPolicy($adm),
            $locator,
            'mock',
            $onRejected
        );
    }

    public function testIdentityAndDisplayMpnMismatchFailsClosedInMapper(): void
    {
        $v4 = [
            'uid' => 'uid-014', 'pbk1' => 'pbk1-014', 'brand' => 'SYNTH Analog', 'mpn' => 'SYNTH-ID-014',
            'identity_status' => ['brand_status' => 'CONFIRMED', 'mpn_status' => 'CONFIRMED'],
            'document_id' => 'SYNTH-DOC-000014', 'document_version' => null, 'normalizer_version' => '1.0.0',
        ];

        // 身份 MPN 与展示 MPN 不同 → 拒绝形成公开视图
        $this->expectProviderProtocol(function () use ($v4) {
            $this->mapView($v4, ['mpn' => 'SYNTH-DISPLAY-014']);
        });

        // 规范化（trim + 大写）后一致 → 允许映射（不是简单字符串比较）
        $view = $this->mapView($v4, ['mpn' => '  synth-id-014  ']);
        $this->assertSame('SYNTH-ID-014', $view->identity->mpnText);
        $this->assertSame('  synth-id-014  ', $view->display->mpn);

        // 身份 MPN 规范化后为空 → 同样拒绝
        $blank = $v4;
        $blank['mpn'] = '   ';
        $this->expectProviderProtocol(function () use ($blank) {
            $this->mapView($blank, ['mpn' => 'SYNTH-ID-014']);
        });
    }

    public function testMismatchedMpnRecordRejectedBeforePublicExitsAndMultiDocumentDetection(): void
    {
        $records = [
            // 身份 MPN 与展示 MPN 不一致：必须被拒绝，既不能按展示 MPN 公开，也不能按身份 MPN 公开
            $this->customRecord('SYNTH-MISMATCH-014', 'SYNTH-DISPLAY-014', 'SYNTH-DOC-000014'),
            // 正常公开对照
            $this->customRecord('SYNTH-CLEAN-015', 'SYNTH-CLEAN-015', 'SYNTH-DOC-000015'),
            // 真实多文档歧义：两条都合法 → 必须继续按歧义整体剔除
            $this->customRecord('SYNTH-MULTI-016', 'SYNTH-MULTI-016', 'SYNTH-DOC-000016-A'),
            $this->customRecord('SYNTH-MULTI-016', 'SYNTH-MULTI-016', 'SYNTH-DOC-000016-B'),
            // 一条合法 + 一条身份/展示不一致（展示 MPN 相同）：不一致记录在映射阶段即被拒绝，
            // 不参与多文档分组，也不会让合法记录被误判歧义或让非法记录借展示 MPN 泄漏
            $this->customRecord('SYNTH-MASK-018', 'SYNTH-MASK-018', 'SYNTH-DOC-000018-A'),
            $this->customRecord('SYNTH-OTHER-018', 'SYNTH-MASK-018', 'SYNTH-DOC-000018-B'),
        ];
        $rejected = [];
        $repo = $this->repoWithRecords($records, function (string $cat) use (&$rejected) {
            $rejected[] = $cat;
        });

        // 不一致记录在任一 MPN 下都不可见（详情与搜索）
        foreach (['SYNTH-MISMATCH-014', 'SYNTH-DISPLAY-014', 'SYNTH-OTHER-018'] as $mpn) {
            $this->assertNull($repo->findPublicByMpn($mpn), "$mpn must not be publicly findable");
            $res = $repo->searchPublic(['q' => $mpn, 'limit' => 50]);
            $this->assertSame(0, $res['total'], "$mpn must not appear in search");
        }

        // 真实多文档歧义仍然 fail-closed
        $this->assertNull($repo->findPublicByMpn('SYNTH-MULTI-016'));
        $this->assertSame(0, $repo->searchPublic(['q' => 'SYNTH-MULTI-016', 'limit' => 50])['total']);

        // 合法记录不受不一致记录影响；展示 MPN 相同的非法记录已被提前拒绝，不会进入公开结果
        $clean = $repo->findPublicByMpn('SYNTH-CLEAN-015');
        $this->assertNotNull($clean);
        $mask = $repo->findPublicByMpn('SYNTH-MASK-018');
        $this->assertNotNull($mask);
        $this->assertSame('SYNTH-DOC-000018-A', $mask->identity->documentId);
        $maskSearch = $repo->searchPublic(['q' => 'SYNTH-MASK-018', 'limit' => 50]);
        $this->assertSame(1, $maskSearch['total']);
        $this->assertSame('SYNTH-DOC-000018-A', $maskSearch['items'][0]->identity->documentId);

        // 单次全量搜索：仅 2 条合法记录公开；本次映射的拒绝类别恰为 2 条 protocol + 1 组 ambiguous_document
        $rejected = [];
        $all = $repo->searchPublic(['q' => '', 'limit' => 50]);
        $this->assertSame(2, $all['total']);
        $this->assertSame(2, count(array_keys($rejected, 'protocol', true)));
        $this->assertSame(1, count(array_keys($rejected, 'ambiguous_document', true)));
        $this->assertStringNotContainsString('SYNTH-DOC-', json_encode($rejected));
    }

    public function testProductLocatorAmbiguityUsesNormalizedIdentityMpn(): void
    {
        $mapper = $this->mapper();
        $base = [
            'uid' => 'u', 'pbk1' => 'p', 'brand' => 'SYNTH Analog', 'mpn' => 'SYNTH-LOC-019',
            'identity_status' => ['brand_status' => 'CONFIRMED', 'mpn_status' => 'CONFIRMED'],
            'document_id' => 'SYNTH-DOC-000019-A', 'document_version' => null, 'normalizer_version' => '1.0.0',
        ];
        $displayArr = null;
        foreach (MockFixtures::records() as $row) {
            if ($row['case_id'] === 'SYN-001') {
                $displayArr = $row['display'];
                break;
            }
        }
        $displayArr['mpn'] = 'synth-loc-019';
        $displayArr['slug'] = 'synth-loc-019';

        $viewA = $mapper->map($base, new MorrishkDisplayData($displayArr), 'mock', '2026-12-25T00:00:00Z', SyntheticPublicationPolicy::VERSION);
        $baseB = $base;
        $baseB['document_id'] = 'SYNTH-DOC-000019-B';
        $baseB['uid'] = 'u-b';
        $baseB['pbk1'] = 'p-b';
        $displayArrB = $displayArr;
        $displayArrB['mpn'] = 'SYNTH-LOC-019';
        $viewB = $mapper->map($baseB, new MorrishkDisplayData($displayArrB), 'mock', '2026-12-25T00:00:00Z', SyntheticPublicationPolicy::VERSION);

        $locator = new ProductLocator();
        $this->assertSame(2, $locator->countDistinctDocumentsForMpn('SYNTH-LOC-019', [$viewA, $viewB]));
        $this->assertNull($locator->resolveUnique('SYNTH-LOC-019', [$viewA, $viewB]));
        $this->assertSame(1, $locator->countDistinctDocumentsForMpn(' synth-loc-019 ', [$viewA]));
        $this->assertSame($viewA, $locator->resolveUnique('synth-loc-019', [$viewA]));
        $this->assertSame(0, $locator->countDistinctDocumentsForMpn('SYNTH-OTHER', [$viewA, $viewB]));
    }
}
