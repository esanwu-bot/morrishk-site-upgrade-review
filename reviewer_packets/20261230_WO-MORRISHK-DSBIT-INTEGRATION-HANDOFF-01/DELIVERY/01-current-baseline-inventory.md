# 01 — 现有代码与交付基线清单

| 字段 | 内容 |
|---|---|
| 工单 | `WO-MORRISHK-DSBIT-INTEGRATION-HANDOFF-01`（Morrishk 产品管理 ↔ Ds Bit PDF 解析生产流水线集成衔接准备） |
| 报告日期 | 2026-12-30（Asia/Shanghai） |
| 执行性质 | 只读技术核查与实施计划编制；本轮按用户“启动新工单”指令执行 WP-01～WP-07，原工单全部禁止事项保持有效 |
| 执行方式 | 源码/文档/既有证据只读检查；Git 元数据与文件 SHA-256 只读核验；**未启动服务、未连接任何数据库、未执行测试、未调用 API、未上传 PDF、未触发 Parser、未修改源码/配置/权限/合同、未部署、未提交或推送** |
| 工单模板状态 | `PROPOSED_NOT_APPROVED`；实施授权 `NOT_GRANTED`；生产数据访问 `NOT_GRANTED`；代码修改·数据库修改·API 合同冻结·部署·远程 Push `NOT_GRANTED` |

## 0. 证据口径

本系列报告统一使用以下证据等级，避免把历史文档或推断写成当前运行事实：

- **已由代码证实**：本轮直接读取固定提交源码或本地文件确认。
- **已由测试证实（历史）**：测试代码存在且历史交付文档声明通过，本轮未重跑；只能说明历史验证记录，不等于当前运行态。
- **仅文档声明**：来自历史交付报告/验收记录，未在本轮独立复核原始运行。
- **Agent 推断或建议**：基于代码结构提出的设计判断或后续建议，不是现有能力。
- **尚未验证**：需要运行态、数据库或环境检查才能确认，本轮未执行。
- **权限或环境阻断**：工单禁止或当前环境无法访问（如生产库、真实 OAuth、真实凭证）。

## 1. 固定基线

| 对象 | 路径 | 分支 / 提交 | 工作区状态 | 说明 / 证据等级 |
|---|---|---|---|---|
| Morrishk 主工作树（管理后台 Stage 2-C） | `E:\workspace\独立站\morrishk-site-foundation-wt` | `feat/20261229-wo-morrishk-admin-02-stage2c-product-write`；HEAD `058d4c3111a7a7820ddec56d02197d5f1cdfab78` | 非干净：`admin/src/pages/LoginPage.tsx`、`tools/admin-api/setup-test-db.php` 已修改；`docs/implementation/WO-MORRISHK-ADMIN-02/`、`tests/admin-ui/` 等未跟踪 | 当前 Stage 2-C UI 入口候选基线；已接受但含既有未提交改动，不得清理或提交（已由代码/Git 元数据证实） |
| Morrishk 产品查询前端 worktree | `E:\workspace\.scratch\morrishk-site-wo-product-query-rev1` | `feat/wo-web-product-query-local-01-rev1`；HEAD `0146cee49adb88cf6cff203b5e8629358ea079a5` | 干净 | 含 `product-finder` 与 `/api/v1/products/query`、`/api/v1/products/detail/{key}` 本地合成实现；与主工作树在 `fd25ab5` 分叉，尚未合并（已由代码/Git 元数据证实） |
| Morrishk 历史前端 worktree（非本次主基线） | `E:\workspace\.scratch\morrishk-site-wo-product-query` | `feat/wo-web-product-query-local-01`；HEAD `3283f66fb3658906805e063758fecf248f0cf98b` | 干净 | 历史 R0 版本；当前 rev1 为后续修复版本（已由 Git 元数据证实） |
| Ds Bit Admin / API 工作树 | `E:\workspace\.scratch\dsbit-admin-03-dev` | `feat/wo-admin-parser-run-review-01`；HEAD `a97fda181a38a502976a3ec544e56c78bbaff1d2` | 干净 | 含 admin 0002/0003 迁移、真实单 PDF Parser Run/审核链路、`product.read` v4 本地实现与测试（已由代码/Git 元数据证实） |
| Parser Stage B-1 固定基线 | `E:\workspace\icpdf-extractor-stage-b1` | `feat/wo-stage-b1-single-pdf-e2e-20261227`；HEAD `55852f126d50971c67c42f0c2613ae585217adfd` | 干净 | 当前样本 `run_manifest.json` 的 `implementation_commit` 与之一致（已由文件内容证实） |
| 审核仓库 | `E:\workspace\独立站\morrishk-site-upgrade-review` | 当前分支 `review/20261229-wo-morrishk-admin-02-stage2c-readiness`；HEAD `ca9a777638f6f0826e1be419521ae0835cc92fa5` | 存在大量既有未提交/未跟踪项 | 本轮仅读取既有包，不提交、不切换分支、不清理工作区（已由 Git 元数据证实） |

### 1.1 Morrishk 已接受的历史基线（不得被本工单改写）

| 基线 | 记录 | 证据等级 |
|---|---|---|
| Stage 2-A 设计基线 | `39441be`，`OWNER_ACCEPTED_WITH_DISCLOSURE` | 仅文档/上下文声明 |
| Stage 2-B 只读产品管理 | `88ca9ef2ab4295b59c7a369f80a71bea8b3b69dd`，`OWNER_ACCEPTED_WITH_DISCLOSURE` | 仅文档/上下文声明 |
| Stage 2-C R5 | `ab7acbc7282c4c1a6411aa341e05b3e80fe1a116`，已接受 | 已由 Git 历史证实该提交存在；接受状态仅文档声明 |
| Stage 2-C UI 入口候选 | `058d4c3111a7a7820ddec56d02197d5f1cdfab78` | 已由 Git 元数据证实 |
| Stage 2-C UI 自动化 | `RUN20261230B`：16 passed / 0 failed / 0 skipped，160.15s；`OWNER_ACCEPTED_WITH_DISCLOSURE`；人工现场验收 `DEFERRED/NOT_TESTED`；本地写凭据限制 `OPEN` | 仅历史报告声明；本轮未重跑，不扩大 Stage 2-C |

相关报告与证据位于 `E:\workspace\独立站\morrishk-site-foundation-wt\docs\implementation\WO-MORRISHK-ADMIN-02\Stage2C-UI自动化测试报告.md` 与 `evidence\ui-automation-20261230\`；本轮未修改。

### 1.2 历史集成准备材料（只读复用，不代表已冻结或已批准）

| 材料 | 位置/记录 | 当前效力 |
|---|---|---|
| 端到端集成盘点 `WO-MORRISHK-DSBIT-END-TO-END-INTEGRATION-ASSESSMENT-01` | 审核仓库 `reviewer_packets\20261228_WO-MORRISHK-DSBIT-END-TO-END-INTEGRATION-ASSESSMENT-01\DELIVERY\`（9 份报告 + `SHA256SUMS.txt`） | 仅作为历史只读盘点参考；历史结论是 Morrishk 仍为 Mock/Synthetic、真实 Provider 未启用、候选合同未冻结、历史授权核对 75 项中 0/75；该历史工单保持 `PROPOSED_NOT_APPROVED` |
| `WO-INT-01` 契约与安全语义决策包 | 审核仓库 `reviewer_packets\WO-INT-01\`、`WO-INT-01_POST_REVIEW\`；验收记录见 `WO-INT-01_OWNER_ACCEPTANCE_RECORD.md` | 交付包 `OWNER_ACCEPTED_WITH_DISCLOSURE`（固定提交 `66af832453322776ae1002ac3cce59980a175c6a`）；D-INT-01～12 全部 `NOT_DECIDED`；契约状态 `CONTRACT_PROPOSED`；后续实施授权 `NOT_GRANTED` |

**结论**：历史盘点与 `WO-INT-01` 的交付包接受不等于真实集成能力、契约冻结或实施授权；本工单继续沿用“不修改、不部署、不发布、不接触生产数据”的边界。

## 2. 当前系统能力清单

### 2.1 Morrishk 前台公开 API（Yii2 `/api/v1`）

- 路由仅包含：`GET health`、`GET home`、`GET search`、`GET models/<mpn>`、`POST inquiries`（`config/api.php`，已由代码证实）。
- 产品数据源：`PRODUCT_DATA_PROVIDER` 默认 `mock`，`DSBIT_PRODUCT_READ_ENABLED` 默认关闭；`ProductServiceFactory::create()` 中任何非 `mock` Provider 或打开 DsBit 开关都会返回 blocked 的 `ProductViewService`，不构造替代 Mock 仓储，也不产生网络 I/O（`service/products/ProductServiceFactory.php`，已由代码证实）。
- 唯一 Ds Bit Provider 实现是 `DisabledDsBitProductProvider`，调用即抛 `ProviderConfigException`，零 I/O（`service/dsbit/DisabledDsBitProductProvider.php`，已由代码证实）。
- `DsBitProductProvider` 接口只有 `readByDocumentId(string $documentId): array`，注释明确当前阶段无真实 HTTP 实现（`service/dsbit/DsBitProductProvider.php`，已由代码证实）。
- 代码中存在 `ProductMapper`、`DsBitIdentitySnapshot` 等把 v4 单文档数据映射到本地产品视图的单元，但没有真实 OAuth Client、Token 缓存、HTTP 传输或真实 Provider 实现（已由代码证实；未发现这些组件）。
- 当前状态判断：**Morrishk 的真实 Ds Bit 集成能力为 `NOT_IMPLEMENTED`；现有可运行产品能力均为本地 Mock/Synthetic，不能当作真实集成证据**。

### 2.2 Morrishk 前台产品查询（rev1 worktree，独立于阶段 2-C 主工作树）

- 路由新增 `GET /api/v1/products/query` 与 `GET /api/v1/products/detail/<key>`（`controllers/api/v1/ProductQueryController.php`，rev1 已由代码证实）。
- `ProductQueryController` 强制 `assertMockProviderOnly(productDataProvider, dsbitReadEnabledFlag)`；只提供本地 Mock/Synthetic 查询，不接收浏览器切换 Provider 的参数（已由代码证实）。
- 前端 `product-finder` 为 Server Action → Next.js 服务端请求本地 Yii BFF 的链路；显示 `SyntheticDataNotice`，页面设置 `robots: noindex,nofollow`（已由代码证实）。
- 查询结果字段：`product_business_key`、`mpn`、`brand`、`brand_key`、`summary`、`attributes`、`documents_count`、`identity_state`、`data_origin`；详情含 `primary_doc_ref` 与 `documents[{ref, version, label, type}]`（`frontend/src/lib/api/client.ts`，rev1 已由代码证实）。这些均为本地合成数据字段，不是 Ds Bit Business API 响应字段。
- **基线风险**：主工作树 `058d4c3` 的 `frontend` 不包含 `product-finder` 相关文件，且与 rev1 从 `fd25ab5` 分叉；后续实现前必须明确统一基线，不能默认单个 worktree 已包含全部前台能力（已由 Git 差异证实）。

### 2.3 Morrishk 管理后台（Stage 2-C，React SPA + `/api/admin`）

- 路由：认证 `csrf/login/me/logout`；产品 `GET products/form-options`、`POST products`、`GET products`、`GET products/<id>`、`PATCH products/<id>`（`config/admin-api.php`，已由代码证实）。
- 管理 API 使用独立 Session Cookie 与 CSRF Header；权限由 `product.read` / `product.create` / `product.update` 控制；没有产品删除、PDF 上传、解析启动、审核或正式参数发布路由（已由代码证实）。
- 页面：产品列表、详情、新增、编辑；详情只读展示 `id/partNumber/partUrl/md5/bigCat/smallCat/mid/description/quantity/inStock/unitPrice/isPut/lifecycle/rohs/dataAttr/priceNew/image/pdf` 标记与 `revision`；其中 `imgId/hasImage`、`pdfId/hasPdf` 是 Morrishk 本地产品字段/媒体标记，**不是 Ds Bit 的 `document_id`、`SOURCE_PDF` 或解析产物状态**（已由代码证实）。
- 管理 API 数据来自 Morrishk 本地管理数据库（`config/admin-db.php` 配置），不是 Ds Bit 数据库；后台没有 Document Version、Parser Run、Candidate/Evidence/QC/Review/Formal Parameter 数据模型（已由代码证实）。

### 2.4 Ds Bit Admin 内部管理能力

- 内部管理 API（均依赖 Ds Bit Admin 登录 Principal，不是对外 Business API）：文档登记/版本/状态、SOURCE_PDF 上传、六类产物 trace/verify/content、Stage B-1 导入、Parser Run 列表/启动/详情/结果/Evidence 详情、review 列表/创建、产品-文档 link/unlink、对账、审计、Business API 本地检查预览（`admin/src/dsbit_admin/app.py`，已由代码证实）。
- 权限矩阵（`permissions.py`，已由代码证实）：
  - `doc.read`：R1～R5 全部角色可读取文档/产物/结果；
  - `doc.manage`：仅 R2（上传/文档管理）；
  - `parser.run.start`：R1、R2；
  - `review.act`：仅 R3；
  - `lifecycle.publish_act`：仅 R4；
  - R3 与 R4 不可合并在同一账号（`validate_role_assignment` 明确冲突）；
  - `product.read_admin` 等为内部产品权限，和外部 `product.read` 不是同名或同一授权体系。
- Admin 身份为本地模拟登录/OIDC 框架（`auth.py`），不是已部署的真实 Keycloak (仅代码/文档声明，运行态未验证)。

### 2.5 Ds Bit Business API（对外合同实现面）

- 当前外部路由只有 1 条：`GET /product/read/{document_id}`，只要求 `product.read` scope（`src/icpdf/api/handlers.py`、`auth.py`，已由代码证实）。
- 认证实现：`Authorization: Bearer` + RS256 JWT + 固定 `aud=dsbit-business-api` + issuer/JWKS 校验（`jwt_verifier.py`）；缺失/无效凭证分别按 v4 返回 401，scope 不足返回 403(a)，资源不存在统一 403(b) 隐藏存在性（已由代码证实）。
- 200 响应严格为 v3/v4 冻结的 8 个字段：`uid`、`pbk1`、`brand`、`mpn`、`identity_status{brand_status,mpn_status}`、`document_id`、`document_version`、`normalizer_version`；`uid/pbk1` 仅当两个身份维度均 CONFIRMED 时可非 null；`document_version` 必须出现可为 null；无 `lifecycle_status`、无 Evidence/Artifact/Formal Parameter/内部路径字段（`models.py`，已由代码证实）。
- 数据源：只读 PostgreSQL Repository，固定使用本地 loopback、隔离测试数据库 `icpdf_wp02_test`，每次 `SET TRANSACTION READ ONLY`；查询 `product_read.product_documents/product_identities/pending_product_records`；与 Ds Bit Admin 的 `dsbit_admin` 数据库不是同一数据源，**没有 Admin 产品/文档/产物数据到 Business API 的桥接/同步实现**（`postgres_repository.py`、`001_product_read_schema.sql`，已由代码证实）。
- 无列表/搜索/文档关联/版本/解析/Evidence/Formal Parameter API，也无 `POST /oauth/token` 或 token 签发端点（已由代码证实）。
- 本地服务入口强制 `127.0.0.1`，不构成本工单下的部署能力（`config.py`、`server.py`，已由代码证实）。
- Admin 内部另有 `/api/business-api/product-read/{document_id}` 与 `/api/business-api/search-preview`，需要 Admin 登录，是本地协调/预览接口，不是对外 Business API，也不是 Morrishk 可调用的接口（`app.py`，已由代码证实）。

### 2.6 Parser Stage B-1 与当前样本 Run

- 固定基线：`E:\workspace\icpdf-extractor-stage-b1` HEAD `55852f1`；当前样本位于 `E:\workspace\.scratch\dsbit-admin-03-dev\public\pdf\runs\ar-20261228T065201-18149555\output\ar-20261228T065201-18149555\`。
- 样本根 `run_manifest.json`（文件 SHA-256 `f1f31a030da12d31b49743cc175a8ed4c4982f65c53557cbdfe11ff30c98d02c`）：
  - `implementation_commit=55852f1…`，`run_status=COMPLETED`，`qc_status=PASS_WITH_WARNINGS`，`failed_stage=null`；
  - `page_count=1`、`table_count=1`、`candidate_count=16`、`evidence_count=16`、`quarantined_parameter_count=3`、`formal_parameter_count=0`；
  - `warnings=2`：`unparseable_records`（`skipped_groups=2`）与 `formal_parameters`（Stage B-1 按设计为空）；
  - 文件核验：根 manifest 列出的 **23/23** 个文件 SHA-256 与大小均匹配；输出目录物理文件 24 个（含根 manifest）；被分类器排除 3 个（execution.log、page PNG、重复 source.pdf）。
- 当前样本 `requested_mpn=SYN-ABC-123`，`document_id=doc-e0a682d1d883`（Parser 输出内的文档 ID）；该 ID 不是 Admin 中通过 `POST /api/documents` 建立的文档主键，也不是 Morrishk 产品 ID；不得直接混用（已由样本文件与 Admin 代码证实）。
- 历史 Stage B-1 固定交付曾披露“8 个 partial tables、4 个 deferred/skipped boundary groups、87 个隔离参数、0 个正式参数”，该披露文本仍出现在 Ds Bit Admin 的 Stage B-1 展示代码中（`service.py` 约 1175–1178 行）；**它是历史固定包披露，不是本次单页样本的实测计数**；本轮未重跑 Parser（已由代码证实披露文本；历史固定包事实仅文档声明）。

## 3. 当前能力差距总览

| 差距 | 现状 | 证据等级 |
|---|---|---|
| Morrishk 真实 Provider | 只有 `DisabledDsBitProductProvider`；mock 外部选项 fail-closed | 已由代码证实 |
| 前台基线 | `foundation-wt`（058d4c3）与 `product-query-rev1`（0146cee）分叉；后者含合成 `product-finder`，前者无 | 已由 Git 差异证实 |
| Business API 与 Admin 数据源 | `product.read` 只读隔离 `icpdf_wp02_test.product_read`；Admin 使用 `dsbit_admin`；无桥接 | 已由代码证实 |
| Business API 产品查询面 | 只有按 `document_id` 单文档读取；无列表/搜索/详情/文档关联/版本/解析/产物接口 | 已由代码证实 |
| 六类产物外部接口 | 控制台内部有 trace/verify/content；外部 Business API 完全未暴露 | 已由代码证实 |
| 候选/Evidence/正式参数 | 候选参数从 `domain_result.json` 现场读取；Evidence 从 `evidence.json` 现场读取；审核 append-only；无 formal parameter 存储/发布接口 | 已由代码证实 |
| OAuth / Keycloak / 真实凭证 | 只有验证侧框架/本地 JWKS 测试；没有真实 Client 注册、签发/缓存或生产接入授权 | 已由代码证实；运行态/授权被环境与权限阻断 |
| 数据库运行态 | 未连接任何数据库，无法确认当前 `dsbit_admin_local` 中样本行/文件登记实态 | 尚未验证（工单未要求/不允许连接生产） |
| 正式参数发布 | 不存在正式参数表、发布状态机或发布 API；`formal_parameter_count` 被强制为 0；审核 CONFIRMED 不自动发布 | 已由代码证实 |

## 4. 本工单结论（WP-01）

1. 当前可复用的真实资产是 **Ds Bit Admin 内部单 PDF 解析/六类产物/审核链** 与 **Ds Bit `product.read` v4 单文档读取实现**；两者之间尚未打通，且都不等于 Morrishk 已接入真实 Ds Bit。
2. Morrishk 当前的真实集成能力为 **`NOT_IMPLEMENTED`**；前台 `product-finder` 与主工作树管理后台均为本地 Mock/Synthetic 或本地管理库实现，不可作为真实集成验收依据。
3. 本工单后续报告只提出契约、数据模型、UI 与验收方案；任何代码、数据库、OAuth/Scope/ACL、合同冻结、真实数据、部署或远端推送动作仍需独立工作单和明确 Owner 授权。