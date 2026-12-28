# RISKS_AND_OWNER_DECISIONS — 风险登记与独立 Owner 决策清单

## 0. 声明与基线

- 工单：`WO-MORRISHK-DSBIT-END-TO-END-INTEGRATION-ASSESSMENT-01`；评估日期：2026-12-28（UTC+8）。工单原文 `PROPOSED_NOT_APPROVED`。
- 仅只读盘点；未改代码/DB/OAuth/ACL/Scope、未上传/解析 PDF、未创建 Mock、未推送远程、未部署。
- 固定基线：Morrishk `MR-REV1`=`0146cee49adb88cf6cff203b5e8629358ea079a5`；Ds Bit Admin `DSB-T3`=`a97fda181a38a502976a3ec544e56c78bbaff1d2`（R1 `89259ba9388998f1360ad30240694439966dfea4`）；Parser `PARSER`=`55852f126d50971c67c42f0c2613ae585217adfd`；审核仓库 `REVIEW-HEAD`=`c3b6935e9cdc6008326e132580a7df536711217d`。
- **结论先行**：当前项目未达到“Morrishk 真实产品前台/后台 ↔ Ds Bit 真实产品主档 ↔ Parser/Evidence ↔ 人工审核 ↔ 正式发布”的端到端目标；卡点主要是契约未冻结/OAuth 未接入/真实 API 能力不足/正式参数模型缺失/批量能力缺失/Morrishk 仍为 Mock。需要 Owner 先做以下 **12 项独立决策**，再按 `IMPLEMENTATION_WORK_ORDER_PLAN.md` 分阶段授权。

## 1. 风险登记（按严重度）

| 编号 | 风险 | 严重度 | 证据/现状 | 影响 | 建议控制（PROPOSED，需决策） |
|---|---|---|---|---|---|
| R-01 | 用 Mock/合成数据误证明端到端连通 | 高 | Morrishk 前台/后台全是 Mock/旧数据；Ds Bit `product.read` 连隔离合成库；T3 单 PDF 是 `SYNTHETIC_TEST_DATA`；V101 是 fixture | 虚假结论、错误对外发布、违反“Mock 不证明链路” | 验收矩阵强制标注数据性质；真实链路验收必须使用 Owner 授权的真实数据；禁止把 `SYNTHETIC_TEST_DATA`/`TEST_FIXTURE_UNVERIFIED_PROVENANCE` 写成正式数据 |
| R-02 | 候选契约与实现的安全语义冲突 | 高 | 候选 opaque Token + 16 操作 + 20 错误码 + 404；实际 RS256 JWT + 1 端点 + 4 错误码 + D-28 固定 403；Session B `CONFIRMED_AUTHORIZATION=0/75` | 返工、越权、信息泄露（existence oracle）、调用方错误处理不一致 | WO-INT-01 冻结前不实施；逐项记录 Owner 选择；Reviewer 验证安全语义与测试矩阵 |
| R-03 | 把本地模拟 OIDC/本地 Keycloak 实验当作真实认证 | 高 | Admin `auth.py` 注释明确无 Keycloak 连接/secret/磁盘密钥；`oidc/login-url` 返回 `local_simulated_oidc`；`src/icpdf/api` 无 Token 签发端点 | 生产鉴权缺口、客户端无法获得 Token、审计主体不可信 | WO-INT-03 独立授权与验收；本地/dev/生产 issuer/Realm/Client 分清；不得输出 secret |
| R-04 | 权限职责分离不足/旧后台安全缺口 | 高 | Ds Bit R3/R4 禁止同账号（`permissions.py`）；Morrishk 旧 `AdminController` 只校验登录、`ProductController` 关闭 CSRF、无细粒度角色 | 未授权写入、审核与发布串权、CSRF 风险 | 将旧后台安全整改独立立项（WO-INT-09）；保留 R3/R4 分离；不把 R5 后台只读角色等同于 `product.read` scope |
| R-05 | 把候选审核记录当作正式参数审批/自动发布 | 高 | `ArtifactReviewRecord` 只追加记录、`auto_published=false`、`formal_parameter_count_unchanged`；无 Formal Parameter 表/API；Parser `FormalParameterSet` 为空 by design | 误发布未经审批参数、审计不实、错误业务决策 | WO-INT-02/06 先建 Formal 模型/审批流/发布事件；审核 `CONFIRMED` 不得自动发布；显示“候选/隔离/正式”三态 |
| R-06 | 把 Admin 内部接口暴露为 Business API | 高 | Admin 有 `/api/products`、`/api/parser-runs/{id}/evidence/{id}` 等；但基于本地会话 R1–R5，不是 OAuth scope；`/api/business-api/*` 是内部适配/预览，默认 transport fail-closed | 绕过 scope/audience、后台会话泄露给 Morrishk、权限面扩大 | WO-INT-04/05 只按冻结外部契约实现；禁止直接反代 Admin 内部接口；独立安全评审 |
| R-07 | 十份 PDF 数据来源/许可/版本语义未定 | 高 | T1 报告要求 D1–D4 Owner 确认；10 份 PDF 未生成/未解析；默认各自独立文档，PDF-010 默认独立不伪造历史版本；Layer 1 之外未授权 | 未授权数据写入、错误版本合并、版权/合规风险、批次失败 | Owner 逐份确认来源/许可/归属/数据性质；默认 10 个独立文档；PDF-010 不伪造版本；独立批量工单 |
| R-08 | 批量上传/解析无生产能力导致部分失败/重复/覆盖 | 高 | 仅单文档/单版本/单文件上传/单 Parser Run 子进程；无 batch/队列/幂等/重试/部分失败对账 | 重复数据、部分结果不一致、无法重跑、操作不可审计 | WO-INT-08 先设计 batch 状态机/幂等/失败注入/批次 Manifest；验收覆盖部分失败与重跑；不修改 Stage B-1 固定基线 |
| R-09 | 跨系统对象错误映射/身份冲突 | 高 | 无共享产品 ID/Brand 表/MPN 全局唯一；Mock `SYNQ-*` 与 `product_business_key` 非同一空间；`pbk1/uid` 仅双 CONFIRMED 非 null | 错配产品、多品牌同 MPN 冲突、错误合并证据 | `CROSS_SYSTEM_DATA_MAPPING.md` 作为唯一映射基线；禁止名称相等即映射；主体键确认以 Ds Bit 身份双确认为准；Discovery 阶段单独验证 |
| R-10 | 真实主档空数据（当前 `products=0`）被误判为接口故障 | 中 | 上一工单验证 8091 `/api/products` 返回 200/items=[]/total=0；页面明确空态；DB products=0 | 误改接口/错误回退 Mock/伪造演示数据 | 保持空态显示；产品/身份录入另获授权；验收时区分“无数据”与“接口故障”；不得制造演示产品 |
| R-11 | 外部 Evidence 泄露内部路径/敏感 PDF/未发布数据 | 高 | Evidence 仅 Admin 内部查看；候选 `product.evidence.read` 未冻结；Parser `evidence.json` 含来源定位 | 敏感文件路径/草稿/测试数据进入公开前台；审计缺失 | WO-INT-01 决定公开边界；WO-INT-05 做字段白名单/脱敏/发布可见性/审计；负向越权测试 |
| R-12 | 修改已验收基线或未经授权迁移/ACL/OAuth | 高 | R1/T3/Parser 固定提交与交付已验收；本工单明确禁止改代码/DB/migration/OAuth/ACL/远程 push | 破坏固定证据链、历史验收失效、无法复核 | 后续每项工单新分支/新 commit/固定基线；任何 Schema/ACL/OAuth/批量写入需独立书面授权与 Reviewer 复核 |
| R-13 | 单 PDF 实验结果被外推为生产/批量能力 | 中 | Stage B-1 manifest `limitations` 明确不支持多 PDF/批量/生产、无 S3/PG 写入；本地 PDF 根与本地 PG；Admin 本地模拟 OIDC | 过早生产承诺、性能/存储/审计缺口 | 报告与 UI 显式展示限制；生产部署/对象存储/生产密钥需单独 Owner 决策与工单 |
| R-14 | 单人/多角色项目中的复核独立性披露不足 | 中 | 用户偏好要求严格区分技术决策、责任方确认、Reviewer 核验、Owner 决策与实际实施；不得把自检写成双人复核 | 治理误导、验收证据效力弱 | 每个交付固定提交送独立 Reviewer；若由同一人兼任多角色，明确披露角色组合，不虚构成独立多人复核 |
| R-15 | 证据与状态过期/漂移 | 中 | 本次盘点未重新启动服务/查 DB/跑 Parser；引用上一工单与 T3 交付包；其他工作线可能改变文件/进程 | 结论与当前环境不一致 | 实施前重新核验 git HEAD/status、服务 PID/端口、DB 计数、交付包 SHA；交付前生成 SHA256 清单 |

## 2. 需要独立 Owner 决策的清单（12 项）

> 下列问题均需 Owner 明确回答/批准；技术建议不能替代 Owner 批准；Reviewer 只复核固定材料，不替 Owner 决策。

### D-01 — Business API 唯一契约与 Token/安全语义

- **需决定**：
  1. 采用候选 v1 架构（opaque Token、16 操作、统一 envelope）还是沿用/扩展现有 RS256 JWT `product.read` 路线，或混合；
  2. Token 签发归属（Keycloak/独立认证服务/API）、audience/realm 方案；
  3. 未找到资源保持 D-28 的 403 existence-hiding，还是改候选的 404；
  4. `evidence.read` 能力最终 scope 命名（候选为 `product.evidence.read`）；
  5. 错误码/分页/ETag/限流/幂等/correlation ID 契约。
- **为什么阻断**：当前契约 `CANDIDATE_NOT_FROZEN`、75 个 scope×endpoint 组合 0 确认；与本地实现存在 7 项以上实质分歧。不做此决定，WO-INT-04/05/07 无法实施。
- **建议**：先完成 WO-INT-01 决策包，冻结后再启动实现；不要按未冻结候选写远端/生产代码。
- **依据**：`DSBIT_API_INTEGRATION_AUDIT.md §2`；`API_GAP_AND_PERMISSION_MATRIX.md §2.1, §4`；`REVIEW-HEAD: 12_.../API_CONTRACT_CANDIDATE_v1.md:1-19,190-203`；`DSB-T3: src/icpdf/api/*`。

### D-02 — 是否批准下一阶段仅进入 Phase 0（WO-INT-01/02）

- **需决定**：是否批准先做契约冻结准备与 Formal/Evidence 数据模型设计（不改代码/DB/OAuth/ACL），还是授权更广实施。
- **建议**：仅批准 Phase 0 设计/决策工单；完成契约冻结与 Formal 模型后，再分别批准 WO-INT-03 至 WO-INT-08。
- **依据**：`IMPLEMENTATION_WORK_ORDER_PLAN.md §1-2`；本工单只读约束。

### D-03 — 真实 Keycloak/OAuth Client Credentials 与 Scope 授权

- **需决定**：是否批准独立工单执行真实 Keycloak Realm/Client/Service Account/Scope 注册；Morrishk 最小 scope 集是否采用 `product.read product.category.read product.evidence.read product.version.read`（是否加 `product.publish.read`）；API 是否只接受该 Client；密钥保管/轮换责任人。
- **为什么阻断**：实际无 Token 端点/无真实 Keycloak 连接；Session B 正式可执行授权 0/75；Morrishk 无 OAuth Client。
- **建议**：WO-INT-03 独立授权，仅本地/测试环境先行；生产/预发另批。
- **依据**：`DSBIT_API_INTEGRATION_AUDIT.md §3.1, §4`；`API_GAP_AND_PERMISSION_MATRIX.md §4`；`REVIEW-HEAD: 27_.../SCOPE_AUTHORIZATION_READINESS.md:1-55`；`12_.../Ds Bit...md:399-454`。

### D-04 — 对外产品/Evidence 可见性范围

- **需决定**：对外 API 是否只暴露已发布/已审核产品；草稿、待审核、暂停/撤回、候选参数、隔离参数、审核中 Evidence 是否完全不可见；Evidence 字段（文件路径/摘要/页码/原文片段）公开级别与脱敏规则；是否需要按租户/Client 限域。
- **建议**：仅暴露已发布正式数据；候选/隔离/未发布/合成测试数据不出对外 API；Evidence 采用白名单字段和发布可见性。
- **依据**：`DSBIT_API_INTEGRATION_AUDIT.md §2.2`；`DSBIT_PDF_PIPELINE_AUDIT.md §4`；`API_GAP_AND_PERMISSION_MATRIX.md §2`；`R-11`。

### D-05 — Formal Parameter 模型、审批流与发布权限

- **需决定**：是否批准设计并实施 Formal Parameter/FormalParameterSet 数据模型；R3 审核→Formal 草案→R4 发布的状态机；多人会签/驳回后重审/撤回/回滚/版本规则；R3/R4 分离如何执行；Product lifecycle L1–L8 与 Formal 版本如何衔接；是否保留 `ArtifactReviewRecord` 作为审计层。
- **为什么阻断**：当前 Formal 层完全缺失，`auto_published=false`、`formal_parameter_count=0`；不能把人工审核称为正式审批。
- **建议**：先 WO-INT-02 设计，后独立迁移/实施工单 WO-INT-06；不自动发布；不合并 R3/R4。
- **依据**：`DSBIT_PDF_PIPELINE_AUDIT.md §4`；`END_TO_END_SEQUENCE.md §2.3`；`DSB-T3: models.py:296-356,435-488；service.py:2930-3048,3169-3300`。

### D-06 — 十份 PDF 的来源、归属与批量授权（T1 D1–D4）

- **需决定**：10 份 PDF 的真实来源/许可/数据性质（真实资料 vs 合成）；是否批准生成/入库/解析；默认各自独立文档与 PDF-010 独立不伪造历史版本的规则是否确认；是否允许读取文件、上传、批量解析；是否同意 T1 的 D1–D4。
- **为什么阻断**：T1 已要求 D1–D4 确认；Layer 2/T2–T6 未授权；当前只有单 PDF 能力；不能用合成数据冒充真实业务文件。
- **建议**：逐份建立清单（文件名/SHA/来源/许可/文档归属）；确认后单独批准 WO-INT-08；默认 10 独立文档。
- **依据**：`DSBIT_PDF_PIPELINE_AUDIT.md §5`；`CHAT-PDF10: admin_pdf10_validation/T1_ADMIN_AUDIT_REPORT.md:138-161`；`layer1_db_infrastructure_20261228/LAYER1_IMPLEMENTATION_REPORT.md:3-21,97-108`。

### D-07 — 是否建设批量导入/Parser 生产编排能力及范围

- **需决定**：是否批准 WO-INT-08 范围（batch 状态机、批量上传、队列/并发/重试、批次 Manifest、失败恢复、批次 UI/审计）；是否允许新增后台任务表/worker/对象存储（对象存储另议）；是否仍需保持本地 Stage B-1 算法固定。
- **建议**：批准设计先行，再批准隔离环境 10 份验证；不修改 Stage B-1 固定基线；生产部署单独决策。
- **依据**：`DSBIT_PDF_PIPELINE_AUDIT.md §5 B-01–B-10`；`IMPLEMENTATION_WORK_ORDER_PLAN.md WO-INT-08`。

### D-08 — Morrishk 与 Ds Bit 的后台功能边界（保留/迁移）

- **需决定**：Morrishk 后台产品管理/上传/审核/发布功能是保留在 Ds Bit Admin，还是经 Business API 在 Morrishk 重建；旧 Yii2 后台是改造还是下线；旧后台 `ProductController` CSRF 关闭、`AdminController` 仅 `roles=['@']`、CKFinder PDF 字段由哪个工单负责整改；旧 MySQL `snsii_*` 数据是否需要迁移/只读保留。
- **建议**：优先让 Ds Bit Admin 作为产品主档/解析/审核权威源；Morrishk 只经批准 API 读取已发布数据；旧后台安全整改独立评估，不默认复用。
- **依据**：`MORRISHK_ADMIN_PRODUCT_AUDIT.md`；`MR-OLD: modules/ejadmin/controllers/ProductController.php:30；commands/AdminController.php:35-57；views/product/form.php:95,127-128`；`API_GAP_AND_PERMISSION_MATRIX.md §3.1, §4.3`。

### D-09 — Morrishk 前台 Mock 淘汰与真实 Provider 范围

- **需决定**：是否批准 WO-INT-07 将 `MockProductQueryProvider`/旧 mock 仓库替换为真实 Ds Bit Provider/BFF 代理；旧页面与新 `product-finder` 是否统一走真实 API；失败时保持 fail-closed（不静默回退 Mock）是否确认；`product-finder` 前台展示 Evidence/版本/参数的哪些字段。
- **建议**：分阶段替换；先真实产品列表/详情，再 Evidence/版本；Mock 仅保留为显式测试模式；生产默认 fail-closed。
- **依据**：`MORRISHK_FRONTEND_PRODUCT_AUDIT.md`；`MR-REV1: ProductServiceFactory.php:18-43；DisabledDsBitProductProvider.php:10-14；config/api.php:94-98；frontend/src/lib/api/client.ts:33-34,197-268`；`IMPLEMENTATION_WORK_ORDER_PLAN.md WO-INT-07`。

### D-10 — 真实产品主档数据由谁录入/确认

- **需决定**：在架构/API 完成后，谁负责在 Ds Bit Admin 创建 Product/ProductIdentity、确认 Brand/MPN、关联 Document；首批真实产品数据从何而来；是否允许导入既有产品数据（另立工单）；是否禁止自动由 PDF 候选生成 Product。
- **当前事实**：`dsbit_admin_local` 的 `products=0/product_identities=0`；管理员可在 Admin 本地建草稿，但任何数据录入都需明确授权；不能把 10 个 PDF 测试运行当成真实产品记录。
- **建议**：在真实 API 与 Formal 模型就绪前不录真实数据；先定数据责任人和验收清单；不自动创建 Product。
- **依据**：`CHAT-PREV: WORK_ORDER_EXECUTION_REPORT.md；POSTGRESQL_READONLY_CHECK.md`；`DSBIT_PDF_PIPELINE_AUDIT.md §3.2, §5 B-07`。

### D-11 — 数据迁移/Schema/ACL 变更的独立授权与备份恢复

- **需决定**：若 WO-INT-02/05/06/08 需要新 Schema/索引/ACL/角色/迁移，是否批准独立 migration 工单；是否要求执行前备份/恢复演练/只读审计；谁执行与复核；是否允许对 `dsbit_admin_local` 做变更（当前仅 Layer 1 与 T2-R1/T3 已落地，不得自动扩展）。
- **建议**：每个 Schema/ACL 变更单独立项，先只读复核 SQL/迁移，再由 Owner 授权执行；保留回滚与备份验证；禁止在本盘点工单执行。
- **依据**：`DSB-T3: admin/migrations/0002*,0003*`；`CHAT-PDF10: LAYER1_IMPLEMENTATION_REPORT.md:97-108`；用户偏好：技术决策/责任方/Reviewer 核验/实际实施分离。

### D-12 — 生产部署、存储、密钥与远程推送的边界

- **需决定**：是否以及何时把本地 8091/本地 PG/本地 PDF 根升级到持久服务、对象存储、生产/预发部署、远程 push；由谁负责部署/安全/密钥托管；是否允许生产真实数据。
- **当前事实**：`src/icpdf/api` 明确 local-only/not production；Admin 本地模拟 OIDC；Parser 限制明确不支持 production；所有报告只证明本地。
- **建议**：本阶段不批准生产部署/远程 push/对象存储；端到端本地验收通过后单独立项。
- **依据**：`DSB-T3: src/icpdf/api/server.py:1-45`；`PARSER: orchestrator.py:669-674`；`admin/src/dsbit_admin/auth.py:1-10`；`API_GAP_AND_PERMISSION_MATRIX.md §4.1`。

## 3. 工单验收问题的直接回答（风险/决策视角）

- **哪些产品功能真实可用？** Morrishk 旧页面/旧后台：无真实 Ds Bit 产品数据，产品功能为 Mock/旧 MySQL 字段；Ds Bit Admin：本地产品主档 CRUD/生命周期/身份/文档/单 PDF Parser Run/产物/人工审核记录真实可用（但 `products=0`，无正式参数）；`product.read` 仅隔离合成库单文档读取可用，不能作为生产真实产品 API。
- **哪些仍为 Mock/旧数据？** Morrishk 前台全部 Mock TS/TS+PHP fixture（`SYNQ-*`、`SYNBRAND-*`）；旧 Yii2 `/api/v1` 5 条路由由 `MockProductViewRepository` 提供 Mock；旧后台 `snsii_*` 旧 MySQL 数据；新 `product-finder` 仍 Mock Provider；T3 单 PDF/ V101 为合成/fixture 数据。
- **能否通过已批准 API 读真实主档？** 否：无已冻结/批准外部 API，无真实 Token 客户端，无真实主档数据。
- **哪些读取接口已实现？** 外部仅 `GET /product/read/{document_id}`（隔离、8 字段）；无 search/list/evidence/version/status/formal。Admin 内部有 products/documents/parser-runs/results/evidence 查看和审核记录，不是对外 API。
- **PDF 产物如何进入产品数据关联链路？** 目前只到 Document/Version（手工登记/上传）→ Parser Run→产物/候选/Evidence→后台查看；Product 需手工 link 已有文档；不自动创建产品；Formal 参数/审批/外部发布断链。
- **人工审核如何进入正式参数审批？** 不能；只追加审核记录，`auto_published=false`，无 Formal Parameter 表/状态机/API。
- **十份 PDF 批量导入缺什么？** B-01–B-10：批量登记/上传、批量队列调度、批次 Manifest/幂等/部分失败重试、批次 UI、来源/许可/性质确认、产品关联、正式参数发布链、生产存储/认证/部署、容量测试等。
- **需要哪些独立 Owner 决策？** D-01 至 D-12（见 §2）。
- **下一阶段工单范围/依赖/验收条件？** 见 `IMPLEMENTATION_WORK_ORDER_PLAN.md` WO-INT-01 至 WO-INT-10；当前建议只启动 Phase 0（WO-INT-01、WO-INT-02）。

## 4. 本次盘点的限制与未验证披露

1. 本次仅只读代码/文档/已有交付证据；未启动/停止 8091、未启动 `src/icpdf/api`、未查询 `dsbit_admin_local`/`icpdf_wp02_test`、未运行 Parser、未调用浏览器/API、未改任何配置/DB/ACL。
2. 未重新验证上一工单/T3 交付包的 SHA256 或当前运行进程状态；相关事实引用 `CHAT-PREV` 与 `T3-DELIVERY` 已固定证据，实施前须重新预检。
3. 未连接 Morrishk 旧 MySQL，未验证旧后台线上数据与当前运行状态；其结论仅来自固定提交代码/文档。
4. 未验证 Keycloak 独立部署/Realm 现状；只确认代码中无真实 Keycloak 连接/Token 端点/客户端密钥，不推断外部实例不存在或不健康。
5. 候选设计文档中的操作/错误码/Scope 均为 `CANDIDATE_NOT_FROZEN`/`PROPOSED`，本报告没有将其作为已实现或已冻结契约。
6. 本报告不构成任何授权、状态变更、契约冻结、数据写入、发布或部署；最终由独立 Reviewer 复核后交 Owner 决定是否接受本盘点及是否批准后续工单。