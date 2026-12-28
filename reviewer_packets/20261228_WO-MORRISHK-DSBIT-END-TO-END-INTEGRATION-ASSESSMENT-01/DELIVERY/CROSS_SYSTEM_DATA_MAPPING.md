# CROSS_SYSTEM_DATA_MAPPING — Morrishk ↔ Ds Bit 端到端数据映射

## 0. 评估基线与声明

- 工单：`WO-MORRISHK-DSBIT-END-TO-END-INTEGRATION-ASSESSMENT-01`；评估日期：2026-12-28（UTC+8）。
- 工单原文 `PROPOSED_NOT_APPROVED`；本报告仅只读盘点与映射分析，不构成代码实施、数据写入、批量导入、契约冻结或发布授权。
- 未改代码/DB/ACL/OAuth/Scope、未上传 PDF、未启动 Parser Run、未创建 Mock。

| 引用代号 | 仓库 / 目录 | 分支 | Commit |
|---|---|---|---|
| `MR-REV1` | `E:\workspace\.scratch\morrishk-site-wo-product-query-rev1` | `feat/wo-web-product-query-local-01-rev1` | `0146cee49adb88cf6cff203b5e8629358ea079a5` |
| `DSB-T3` | `E:\workspace\.scratch\dsbit-admin-03-dev` | `feat/wo-admin-parser-run-review-01` | `a97fda181a38a502976a3ec544e56c78bbaff1d2` |
| `PARSER` | `E:\workspace\icpdf-extractor-stage-b1` | `feat/wo-stage-b1-single-pdf-e2e-20261227` | `55852f126d50971c67c42f0c2613ae585217adfd` |
| `REVIEW-HEAD` | `E:\workspace\独立站\morrishk-site-upgrade-review` | `review/20261127-f04-b5-v0-6` | `c3b6935e9cdc6008326e132580a7df536711217d` |

## 1. 结论摘要

1. **当前没有一条“经批准 API + 真实主数据 + 两侧共享标识”的端到端实体映射成立。** 唯一成立的链路是“Ds Bit 内部的 Document → Version → Parser Run → 候选/Evidence/审核记录”本地后台链路；Morrishk 一侧全部产品数据仍为 Mock/合成数据；两侧没有共享产品 ID、品牌 ID、MPN 身份主键或 Datasheet ID。
2. **不能因名称相似就宣称映射成立**：例如 Morrishk 的 `Product`、`Brand`、`MPN`、`Datasheet` 是前端/旧后台的概念或 Mock 字段；Ds Bit 的 `Product`、`ProductIdentity`、`Document`、`DocumentVersion`、`ParserRun`、`ProductDocumentLink` 是 Admin 本地 `dsbit_admin_local` 中的不同对象；候选设计里的 `product_business_key`、`GET /products/{pbk}` 还未冻结/实现。[DSB-T3: `admin/src/dsbit_admin/models.py:296-356,392-427,511-519`；REVIEW-HEAD: `12_.../API_CONTRACT_CANDIDATE_v1.md:1-19,190-203`；MR-REV1: `service/products/query/MockProductQueryFixtures.php:6-16`]
3. **身份链路的关键缺口**：
   - Ds Bit 的产品身份确认是 `ProductIdentity.mpn_norm/brand_norm` + 人工确认状态；`mpn/brand` 不是全局主键；`product_business_key` 由双确认后衍生，`product.read` 的 `pbk1/uid` 仅在品牌与 MPN 都 CONFIRMED 时才非 null。
   - Morrishk Mock 的 `pbk`/`pbk1` 是自造的合成标识（如 `SYNQ-*`、`SYNBRAND-A/B/C`），不是 Ds Bit 实际生成/存储的业务键；不得当作已映射。
   - 当前 `product.read` 唯一入参是 `document_id`，不是 Morrishk 的 product key / MPN；没有调用方可直接按 Morrishk 商品定位 Ds Bit 产品。

## 2. 系统对象清单（映射前必须区分）

### 2.1 Morrishk 侧对象（当前真实状态）

| 对象 | 真实位置/代表 | 当前数据来源 | 验证状态 |
|---|---|---|---|
| 前台旧 `ProductRecord` / 新 `ProductQueryItem` | `MR-REV1: frontend/src/lib/api/types.ts`；`service/products/ProductQueryService.php` | 全部由 Mock repo/fixtures 提供；`SYNQ-*`/`SYNBRAND-*` 合成 | **MOCK**；真实 Provider 为 `DisabledDsBitProductProvider` |
| 前台 Brand | Mock query item 的 `brand` 字段 / fixture `SYNBRAND-A/B/C` | 合成字符串；无独立 Brand 聚合/注册表 | **MOCK，无实体表** |
| 前台 MPN | `MockProductQueryFixtures`、`MockProductViewRepository` | 合成 MPN；`normalized_identity` | **MOCK** |
| 前台 Datasheet / Datasheet Version | 前端 Mock datasheet 文件/字段；旧 Yii2 `Pdf` 文本框 | 静态或合成；无文档版本/哈希/版本状态 | **MOCK / 旧字段** |
| 前台参数/正式参数 | Mock item `parameters` 等 | 固定合成数组；不是正式产品参数 | **MOCK** |
| 旧后台 Product | `modules/ejadmin/models/SnSiiProduct.php:12-30` | 旧 MySQL `snsii_*`（本次未连接验证） | **旧系统数据，不能等同 Ds Bit** |
| 旧后台 PDF 字段 | `views/product/form.php:95,127-128` | `Pdf` 文本 + CKFinder | **非 Datasheet Version 模型** |
| 旧后台审核/发布/角色 | `AdminController.php:35-57` | 仅登录；无结构化审核流/细粒度 RBAC | **缺失** |

依据：`[MR-REV1: config/api.php:61-72,94-98,110-112；service/products/ProductServiceFactory.php:18-43；service/dsbit/DisabledDsBitProductProvider.php:10-14；service/products/query/MockProductQueryFixtures.php:6-16；frontend/src/lib/api/client.ts:33-34,197-268,282,350,410]`；旧后台依据：`[MR-OLD: E:\workspace\独立站\morrishk-site，分支 phase2/runtime-api-readiness-20261125，commit ca9a561...：modules/ejadmin/models/SnSiiProduct.php:12-30；views/product/form.php:95,127-128；commands/AdminController.php:35-57]`。

### 2.2 Ds Bit 侧对象（当前真实状态）

| 对象 | 本地持久化/代码 | 关键字段/标识 | 可用性 |
|---|---|---|---|
| Product Master | `dsbit_admin_local.products`；`models.py:296-310` | `product_id`, `lifecycle_stage(L1-L8)`, `product_label`, `description`, `current_identity_id`, `row_version`；**无品牌/MPN/参数/Evidence 字段** | Admin 内部；当前 `products=0` |
| Brand | 无独立 Brand 表/实体；只在 `ProductIdentity.brand_raw/brand_norm` | `brand_raw/brand_norm/identity_state` | 字段级；无 Brand Registry API/管理模块 |
| MPN | 无独立 MPN 表；`ProductIdentity.mpn_raw/mpn_norm` | `mpn_raw/mpn_norm/identity_state/product_business_key=None` | 字段级；候选 `product_business_key` 未实施 |
| Document | `documents` 表；`DocumentRecord` | `document_id`, `source_type`, `current_version_id` 等 | Admin 内部；当前有 2 条测试/合成文档 |
| Document Version | `document_versions` 表 | `version_id`, SHA-256, state(VALID...), source PDF artifact 关联 | Admin 内部；单版本/单 PDF |
| Parse Job | `parser_runs` 表 + `ParserRunRecord` | `parser_run_id`, `version_id`, `run_status`, `qc_status`, counts | Admin 内部；仅单 PDF；无批量 |
| Candidate Parameter | Stage B-1 `parse_result.json`/`domain_result.json`/`evidence.json` + Admin Run results | 候选/隔离参数；无 Formal DB 表；`formal_parameter_count=0` | 后台结果查看；无外部 API |
| Evidence | `evidence/evidence.json` + `ArtifactReviewRecord.target_type=EVIDENCE` | `evidence_id`；审核记录只追加 | Admin 内部鉴权查看；无外部 API |
| Formal Parameter | **不存在** | 无表/无模型/无发布 API；Parser 明确 by design 为空 | **ABSENT** |

依据：`[DSB-T3: admin/src/dsbit_admin/models.py:296-356,392-427,435-488；admin/migrations/0002_pdf_pipeline_artifacts.sql；0003_parser_run_review.sql；service.py:1841-1935,2930-3048,3169-3300；parser_run_plan.py:338-356]`。

### 2.3 关联键现状对照

| 关联键/标识 | Morrishk 当前 | Ds Bit 当前 | 是否可作为跨系统主键 |
|---|---|---|---|
| 产品业务键 | Mock `SYNQ-*` / 合成 `pbk` | `product_business_key` 设计上双确认后产生；实际 `ProductIdentity.product_business_key=None`；`product.read` 只在双 CONFIRMED 后返 `pbk1` | **否**；命名近似但非同一 ID 空间；且真实主档无产品记录 |
| 文档 ID | 无真实文档 ID；旧后台只有表单 PDF 字段 | `document_id`（`DOC-PR-...`） | **否**；Morrishk 不持有 |
| 版本 ID | 无版本模型 | `version_id`（`VER-...`） | **否** |
| Parser Run ID | 无 | `parser_run_id`（`ar-...`） | **否** |
| MPN 标准化值 | Mock MPN；无统一规则/服务调用 | `mpn_norm` 来自 `ProductIdentity` | 仅候选 join 字段；不能直接当主键（同 MPN 可多品牌/文档） |
| 品牌标准化值 | Mock `SYNBRAND-*` | `brand_norm` 来自 `ProductIdentity` | 仅候选 join 字段；无 Brand Registry |
| Document↔Product | 旧后台产品表隐式关联 PDF 字段 | `product_document_links` + `ProductDocumentLink` | **仅 Ds Bit 内部关系**，不可外推 Morrishk 已有该关系 |

## 3. 端到端数据映射表（工单要求核心表）

状态图例：`VERIFIED_LOCAL`＝源码/运行证据确定的 Ds Bit 内部关系；`PARTIAL`＝存在部分字段/内部实现但无外部 API；`DESIGN_ONLY`＝只在候选/设计文档；`ABSENT`＝无实现且无已冻结设计；`MOCK_ONLY`＝Morrishk 侧仅为 Mock/旧系统字段。

| Morrishk 对象 | Ds Bit 对象 | 关联方式（实际/待定） | API 能力（当前 / 候选） | 缺失项 | 证据 |
|---|---|---|---|---|---|
| Product（前台旧模型/新 `ProductQueryItem`/旧后台 `SnSiiProduct`） | Product Master（`Product`） | **未成立**。无共享 ID；Mock `SYNQ-*` 与 Ds Bit `product_id/product_business_key` 无映射；Ds Bit `product.read` 只能以 `document_id` 查询且返回 8 字段；真实 `products=0` | 当前：Admin 内部 `GET /api/products`、`GET /api/products/{id}`、`POST /api/products/{id}/actions/{action}`；外部 `GET /product/read/{document_id}` 返回部分身份字段（无 lifecycle/参数）；候选：`GET /products/search`、`GET /products/{pbk}`（未冻结） | 共享产品标识（`product_business_key` 未落地）；搜索/列表/分页；真实主档数据；后端 Provider/HTTP Client；冻结契约；OAuth Client；外部发布投影；参数/Evidence | [DSB-T3: `models.py:296-310`；`app.py:311-358`；`src/icpdf/api/models.py:57-95`；REVIEW-HEAD: `API_CONTRACT_CANDIDATE_v1.md:190-203`；MR-REV1: `service/products/query/MockProductQueryFixtures.php:6-16`；CHAT-PREV: `POSTGRESQL_READONLY_CHECK.md`] |
| Brand | Brand Registry（**不存在独立实体**；仅 `ProductIdentity.brand_raw/brand_norm`） | **未成立**。Morrishk 只有 Mock `brand` 字符串/`SYNBRAND-*`；Ds Bit 无 Brand 表/管理模块/品牌 API；旧后台也无 Brand 模块 | 当前：仅产品身份/`product.read` 响应中 `brand` 字符串；无 Brand 读取/列表/注册 API。候选 16 操作中无独立 Brand 资源端点（只有分类/产品/Evidence/版本/状态/Token） | Brand 注册表与唯一 ID；品牌标准化；品牌级 API；Morrishk/Ds Bit 品牌同步规则；候选契约中的品牌归属/映射未冻结 | [DSB-T3: `admin/src/dsbit_admin/models.py:312-330`；`src/icpdf/api/models.py:57-95`；REVIEW-HEAD: `API_CONTRACT_CANDIDATE_v1.md:190-203`；MR-REV1: `service/products/query/MockProductQueryFixtures.php:6-16`] |
| MPN | Product Identity（`ProductIdentity`） | **部分字段级**。Ds Bit 以 `mpn_raw/mpn_norm` + `identity_state(CONFIRMED等)` 标识；Morrishk Mock 只有字符串 MPN；无跨系统唯一键映射/查重 | 当前：Admin 内部 `/api/identities`、`/api/products/{id}/identity/submit`、`confirm/reject/adjudicate`；外部 `product.read` 以 `document_id` 查，不含按 MPN 查询。候选：`GET /products/search`（支持 `mpn`/`brand` 参数仅为候选） | MPN 唯一性/规范化跨系统规则；按 MPN 查询外部 API；真实 `ProductIdentity` 数据；双确认流程在 Morrishk 侧入口；候选搜索契约冻结 | [DSB-T3: `models.py:312-330`；`app.py:359-388`；`permissions.py:38-60`；REVIEW-HEAD: `API_CONTRACT_CANDIDATE_v1.md:190-203`；MR-REV1: `MockProductQueryFixtures.php:6-16`] |
| Datasheet | Document | **仅 Ds Bit 内部存在**。Admin 以 `documents/document_id`、`source_type` 管理；可经 `ProductDocumentLink` 关联内部 Product；Morrishk 无真实 Document 对象，旧后台仅 `Pdf` 文本框+CKFinder | 当前：Admin 内部 `GET/POST /api/documents`、`GET /api/documents/trace`、`POST .../source-pdf`（上传需 SHA 匹配）；外部 `product.read` 响应只含 `document_id/document_version`，无文档列表/下载 API。候选：无独立 Documents 列表端点（设计中有 Evidence/版本/分类端点，未冻结） | Datasheet 外部读取/列表 API；Morrishk Datasheet 模型与来源展示；SHA/来源展示；上传/版本调用权限；Document↔Product 外部映射契约；真实 Datasheet 数据 | [DSB-T3: `models.py:455-519`；`app.py:390-440`；`src/icpdf/api/models.py:57-95`；REVIEW-HEAD: `API_CONTRACT_CANDIDATE_v1.md:190-203`；MR-OLD: `views/product/form.php:95,127-128`] |
| Datasheet Version | Document Version | **仅 Ds Bit 内部存在**。`DocumentVersion` 有 SHA-256、state、SOURCE_PDF artifact、supersede/current 关系；Morrishk 无版本模型/历史 | 当前：Admin 内部 `POST /api/documents/{id}/versions`、`POST .../state`、`POST .../source-pdf`；外部 `product.read` 仅返回 `document_version`（可 null），无版本列表/差异 API。候选：`GET /products/{pbk}/versions`（scope `product.version.read`），未冻结/未实现 | Morrishk 版本对象与展示；外部版本列表/对比 API；版本选择/最新有效版本规则；候选 `product.version.read` scope 授权与冻结契约；人工审核/发布与版本状态联动 | [DSB-T3: `service.py:966-1053,1296-1350`；`models.py:455-509`；`src/icpdf/api/models.py:57-95`；REVIEW-HEAD: `API_CONTRACT_CANDIDATE_v1.md:190-203`；`Ds Bit ↔ Morrishk Business API Integration Design v1.md:399-454`] |
| Parse Job | Parser Run | **仅 Ds Bit 内部存在**。每次 `ParserRunRecord` 绑定一个 `version_id`、一个 `SOURCE_PDF`；单 PDF 子进程；无批量/队列；Morrishk 无 Parse Job 对象/触发入口 | 当前：Admin 内部 `GET /api/parser-runs`、`POST /api/documents/{id}/versions/{vid}/parser-runs`（R1/R2，202）、`GET /api/parser-runs/{id}`、`/results`；候选 16 操作中**无** Parser Run 查询/触发端点 | 外部 Parse Job API 与状态模型；批量调度/队列/重试；Morrishk 后台触发/进度 UI；权限/配额；跨系统 Job↔Document/Product 映射；生产存储；数据/任务授权 | [DSB-T3: `app.py:485-507`；`service.py:1841-1935`；`parser_runner.py:1-17,63-111`；PARSER: `cli.py:77-105`；REVIEW-HEAD: `API_CONTRACT_CANDIDATE_v1.md:190-203`；MR-DOCS: `IMPLEMENTATION_REPORT.md:14-18`] |
| Candidate Parameter | Candidate | **未映射**。Ds Bit 候选/隔离参数存在 Run 的 Parse/Domain/Evidence JSON 与 Admin results 响应；无正式 Candidate 数据表/外部 API；Morrishk Mock `parameters` 不是候选 | 当前：Admin 内部 `GET /api/parser-runs/{id}/results` 可查看候选/隔离项；无候选查询/确认 API给 Morrishk；候选文档提到产品详情/Evidence，但未定义 Candidate 独立操作或正式参数模型 | 候选参数持久化模型/ID；候选与正式参数分离的审批状态机；外部候选/Evidence API；Morrishk 人工审核界面/角色；来源追溯展示；批量导入能力；所有 Formal 层设计 | [T3-DELIVERY: `real_run/summary.json`；`real_run/run_manifest.json:26-31`；DSB-T3: `service.py:2812`；`parser_run_plan.py:338-356`；PARSER: `orchestrator.py:669-674`；MR-REV1: `MockProductQueryFixtures.php:6-16`] |
| Evidence | Evidence | **仅 Ds Bit 内部存在**。`evidence.json` 内 Evidence 对象，经 Parser Run 关联；`ArtifactReviewRecord` 可以 `target_type=EVIDENCE` 记录审核决定；无外部 evidence 读取 API；Morrishk 无 Evidence 模型/展示 | 当前：Admin 内部 `GET /api/parser-runs/{id}/results`、`GET /api/parser-runs/{id}/evidence/{evidence_id}`（后台会话+角色）；外部无路由（`repository.py:66-70` 明确排除 `evidence.read`）。候选：`GET /products/{pbk}/evidence` + scope `product.evidence.read`，未冻结/未实现 | 外部 Evidence 读取 API 与冻结契约；`product.evidence.read`（或工单称谓 `evidence.read`）scope/OAuth 授权；Morrishk 前台 Evidence 展示与来源组件；Evidence↔Document/Version/Candidate/正式参数关联契约；证据可见性/脱敏/审计；权限过滤 | [DSB-T3: `app.py:509-532`；`src/icpdf/api/repository.py:66-70`；`service.py:2930-3048`；REVIEW-HEAD: `API_CONTRACT_CANDIDATE_v1.md:190-203`；`Ds Bit...md:399-454`] |
| Formal Parameter | Formal Parameter | **ABSENT**。Ds Bit 无 Formal Parameter 表/模型/API/发布投影；Parser `FormalParameterSet` 为空（by design）；`ArtifactReviewRecord` 仅记录审核、`auto_published=false`、`formal_parameter_count unchanged`；Morrishk Mock parameters 不能当作正式参数 | 当前：无。Admin 内部也无 formal parameter CRUD/查询/发布 API；外部 `product.read` 不返回参数。候选设计提到“仅经审核/发布的正式数据”作为目标，但没有冻结的 Formal Parameter 契约/操作；不能把设计愿景当成已实现 | Formal Parameter Schema/版本/来源引用；R3 审核→R4 发布/会签/发布状态机；正式参数发布 API 与外部投影；回滚/撤回/审计；旧后台参数兼容；Owner 决策与实施授权 | [DSB-T3: `models.py:296-356,435-488`；`service.py:2930-3048,3169-3300`；`parser_run_plan.py:338-356`；T3-DELIVERY: `real_run/run_manifest.json:26-31`；PARSER: `orchestrator.py:669-674`；REVIEW-HEAD: `Ds Bit...md:327-454`] |

## 4. 关系链路图（现状）

```
Morrishk 前台（Next/browser）
  ├─ 旧页面 ── mock 文件（TS）── API_MODE=mock（默认）── 无真实 HTTP 产品请求
  └─ product-finder ── 同源 BFF /api/v1/products/query|detail ── ProductQueryService
                                                            └─ MockProductQueryProvider（SYNQ-*，SYNTHETIC）
                                                            └─ [阻断] DsBitProductProvider = DisabledDsBitProductProvider

Morrishk 旧后台（Yii2）
  ├─ AdminController 仅登录校验
  ├─ SnSiiProduct.snsii_*（旧 MySQL，未验证）
  └─ PDF 文本框 + CKFinder（无版本/SHA/审核）

Ds Bit Admin（8091 / dsbit_admin_local PG，本地）
  ├─ Product / ProductIdentity / Document / DocumentVersion
  ├─ Parser Run（单 PDF 子进程，202，R1/R2）
  │    └─ Stage B-1 raw→parse→domain→evidence→eval→parquet→duckdb
  │         └─ 16 candidates / 16 evidence / 3 quarantined / 0 formal（T3 单 PDF 示例）
  ├─ ArtifactReviewRecord（R3，只追加，auto_published=false）
  ├─ Product lifecycle publish（仅校验 CONFIRMED identity + VALID doc；与 formal 参数无关）
  └─ 内部适配 /api/business-api/*（_UnconfiguredTransport fail-closed / 本地预览，不是外部 API）

Ds Bit Business API（本地隔离）
  └─ GET /product/read/{document_id}（RS256 JWT，scope product.read，隔离合成 DB）
       └─ 没有 search/list/pbk/evidence/version/status/formal/Token 端点
```

## 5. 数据性质与不可混淆项

| 数据/语义 | 实际性质 | 禁止的错误说法 | 证据 |
|---|---|---|---|
| `DOC-V101-STAGEB1` | `TEST_FIXTURE_UNVERIFIED_PROVENANCE`，Stage B-1 固定 fixture | “真实业务 PDF 已入库/已正式解析” | [DSB-T3: `parser_run_plan.py`/T3 交付报告；CHAT-PREV: `POSTGRESQL_READONLY_CHECK.md`] |
| T3 `DOC-PR-REAL-20261228065200` | 合成测试 PDF（`source_type=SYNTHETIC_TEST_DATA`），单 PDF 真实 Run | “正式生产文档”或“真实客户数据” | [T3-DELIVERY: `real_run/summary.json`] |
| 候选参数/隔离参数 | 来自 Parser JSON；3 条 quarantine；不是正式参数 | “16 个正式参数已生成/已发布” | [T3-DELIVERY: `real_run/summary.json`；`run_manifest.json:26-31`] |
| 人工审核 `CONFIRMED` | 仅 `ArtifactReviewRecord` 记录；`auto_published=false` | “已进入正式参数审批/已自动发布” | [DSB-T3: `service.py:2930-3048`] |
| `DERIVED_PDF` | `NOT_PRODUCED_BY_STAGE_B1` 占位 | “派生 PDF 已生成” | [DSB-T3: `service.py:1562,1592`；`enums.py:94-108`] |
| Mock `SYNQ-*`/`SYNBRAND-*` | `MockProductQueryFixtures` 合成数据 | “已接入真实 Ds Bit 产品” | [MR-REV1: `MockProductQueryFixtures.php:6-16`] |
| `product.read` 响应 | 隔离合成 `icpdf_wp02_test` 库；`uid/pbk1` 仅双确认后非 null | “已读取 `dsbit_admin_local` 真实主档” | [DSB-T3: `src/icpdf/api/repository.py:1-17`；`models.py:57-109`] |
| Admin 8091 `products=0` | 本地 `dsbit_admin_local` 主档空表 | “接口故障/权限过滤造成空白” | [CHAT-PREV: `WORK_ORDER_EXECUTION_REPORT.md`；`PRODUCT_MASTER_API_CHECK.md`] |

## 6. 未验证与披露

1. 本次未对 Morrishk 旧 MySQL 数据做连接/行数核验，旧后台数据事实仅来自代码与固定文档；不能推断其线上数据量或可用性。
2. 本次未连接 `icpdf_wp02_test` 或 `dsbit_admin_local` 重新查询；Ds Bit 数据状态引用上一工单已验证证据与 T3 交付包。
3. 候选契约中的 `product_business_key`、`/products/{pbk}`、`/products/{pbk}/evidence`、`product.version.read`、`product.evidence.read` 等均为 `CANDIDATE_NOT_FROZEN` 或 `PROPOSED`，不是已实现能力；不得据此建立“已确定映射”。
4. 任何映射表落地（新增共享 ID、Brand Registry、Formal Parameter Schema、外部 Evidence/版本 API）均需独立 Owner 决策、契约冻结与实施授权，不在本工单范围。