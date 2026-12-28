# IMPLEMENTATION_WORK_ORDER_PLAN — 下一阶段实施工单规划（全部 PROPOSED）

## 0. 声明与总体结论

- 工单：`WO-MORRISHK-DSBIT-END-TO-END-INTEGRATION-ASSESSMENT-01`；评估日期：2026-12-28（UTC+8）。工单原文 `PROPOSED_NOT_APPROVED`。
- 本文件只给出下一阶段的**提案工单**，所有工单状态均为 `PROPOSED_NOT_APPROVED`、范围待 Owner 决定、验收条件需独立 Reviewer 复核；不构成实施、写入、导入、发布、OAuth/ACL 变更或部署授权。
- 当前事实基线：Morrishk `MR-REV1`（`0146cee49adb88cf6cff203b5e8629358ea079a5`）、Ds Bit Admin `DSB-T3`（`a97fda181a38a502976a3ec544e56c78bbaff1d2`，R1 `89259ba9388998f1360ad30240694439966dfea4`）、Parser `PARSER`（`55852f126d50971c67c42f0c2613ae585217adfd`）、审核设计 `REVIEW-HEAD`（`c3b6935e9cdc6008326e132580a7df536711217d`）。
- 本次盘点已经确认的阻断：外部 Business API 契约未冻结、OAuth Client Credentials/Keycloak 未接入、`product.read` 仅单文档隔离实现、无 Evidence 外部读取、无 Formal Parameter/正式参数审批/发布、无批量导入能力、Morrishk 无真实 Provider；必须按顺序先做决策/设计，再实施，最后验收。

## 1. 路线图与阶段依赖

| 阶段 | 工单 | 类型 | 核心目标 | 前置依赖 | 状态 |
|---|---|---|---|---|---|
| Phase 0 | WO-INT-01 | Owner 决策/契约冻结准备 | 冻结 Business API 契约、OAuth/Scope/安全语义 | 本盘点报告 | PROPOSED |
| Phase 0 | WO-INT-02 | 设计/Owner 决策 | Formal Parameter/Evidence/审核→发布数据模型与状态机 | WO-INT-01 | PROPOSED |
| Phase 1 | WO-INT-03 | 平台/安全实施 | Keycloak Client Credentials、Realm/Audience/Scope 注册与审计基线 | WO-INT-01（需单独授权） | PROPOSED |
| Phase 1 | WO-INT-04 | Ds Bit API 实施 | 按冻结契约实现/补齐真实 `product.read` 及分页/错误/鉴权 | WO-INT-01、WO-INT-03 | PROPOSED |
| Phase 2 | WO-INT-05 | Ds Bit Admin/API 实施 | Evidence 外部读取与追溯契约（`product.evidence.read` 等） | WO-INT-04 | PROPOSED |
| Phase 2 | WO-INT-06 | Ds Bit Admin 实施 | Formal Parameter 审批→发布实现（R3/R4 分离） | WO-INT-02、WO-INT-04 | PROPOSED |
| Phase 3 | WO-INT-07 | Morrishk 实施 | 真实 `DsBitProductProvider`、OAuth Token 管理、BFF 代理、前台真实读取 | WO-INT-04（读取）；Evidence UI 需 WO-INT-05 | PROPOSED |
| Phase 3 | WO-INT-08 | Ds Bit Admin/Parser 实施 | 批量导入/解析能力（10 份 PDF 批次） | WO-INT-02、WO-INT-06、数据来源/Owner 授权 | PROPOSED |
| Phase 4 | WO-INT-09 | Morrishk 后台实施 | 后台产品管理/审核角色接入与旧后台安全边界 | WO-INT-06、WO-INT-07、WO-INT-03 | PROPOSED |
| Phase 5 | WO-INT-10 | 独立验收 | 端到端真实数据验收、权限负向测试、独立 Reviewer 复核 | WO-INT-03 至 WO-INT-09 | PROPOSED |

> 阶段可并行调整，但**依赖不可跳过**：例如没有 WO-INT-01 的契约冻结，不能实施 WO-INT-04/07；没有 WO-INT-02 的 Formal 模型设计，不能做 WO-INT-06 或把审核记录伪装为正式参数；没有 WO-INT-03 的真实 OAuth，不能把本地模拟登录当作端到端认证。生产部署/对象存储/生产密钥托管不在本路线图任何工单内，需另行 Owner 决策。

## 2. 各工单建议范围与验收条件

### WO-INT-01 — Business API 契约冻结与安全语义 Owner 决策包

- **类型**：决策准备/契约冻结审查；**不直接改代码**。
- **目的**：解决候选 v1 与本地 `product.read` 的实质分歧，为后续实现提供唯一、冻结、可测试契约。
- **范围**：
  1. 逐项裁决 Token（JWT vs opaque）、Token 签发归属（Keycloak/API）、Client Credentials、Audience/Realm、Scope 命名（`product.evidence.read` vs `evidence.read`）。
  2. 裁决资源寻址（`document_id` vs `product_business_key` vs MPN+Brand）、列表/搜索/分页/详情/版本/状态/分类范围。
  3. 裁决错误契约（保留 D-28 的 403 existence-hiding 还是改 404）、correlation ID 响应头/体、错误码/限流/ETag/幂等。
  4. 逐项确认候选 Scope×Endpoint 授权（当前 `CONFIRMED_AUTHORIZATION=0/75`，正式可执行 `0/75`）；R-OA-05 与 SA-1 状态由 Owner 决定。
- **依赖**：本盘点 9 份文档；`REVIEW-HEAD` 候选契约/设计/Session B 状态；上一工单已验证本地 `product.read` 源码事实。
- **验收条件**：
  - 输出冻结版契约（若决定不冻结则明确未批准并停止后续实施）；
  - 每项分歧有 Owner 明确选择/签名/日期，不把建议模板当 Owner 批准；
  - Reviewer 复核：无未决 `BLOCKED_BY_DECISION` 项影响首期范围；Scope×Endpoint 组合已确认/明确拒绝；
  - 明确不修改代码/DB/OAuth/ACL，不改写 R1/T3 固定提交。
- **不授权**：修改 OAuth/ACL/Scope/Keycloak；冻结文档以外的隐式实施。

### WO-INT-02 — Formal Parameter、Evidence 与审核→发布数据模型设计

- **类型**：架构设计 + Schema/迁移草案；**不实施迁移**。
- **目的**：填补 Ds Bit 无 Formal Parameter 数据模型/审核发布状态机的空白。
- **范围**：
  1. Formal Parameter/FormalParameterSet 实体、版本、来源（Candidate/Evidence/QC）、字段/单位/置信度/隔离参数处理；
  2. ArtifactReviewRecord（R3）→ Formal 草案/会签/驳回重审→ R4 发布/撤回/回滚的状态机；
  3. Evidence 持久化/索引/对外脱敏字段与可见性；
  4. Product↔Formal↔Document/Version↔Evidence 关联与对外发布投影；
  5. 与 `TEST_FIXTURE_UNVERIFIED_PROVENANCE`、`SYNTHETIC_TEST_DATA`、`DERIVED_PDF NOT_PRODUCED`、`PASS_WITH_WARNINGS`、`quarantined_parameter_count` 的兼容语义；
  6. 新旧迁移边界与回滚/兼容策略（草案，不执行）。
- **依赖**：WO-INT-01 对对外读取/Evidence 契约范围的裁定；现有 `dsbit_admin_local` 15 表 schema 与 R1/T3 交付。
- **验收条件**：
  - 设计文档列出实体/表/索引/ACL 建议、状态机、API 映射、失败/回滚/审计规则；
  - Reviewer 复核无“审核自动发布”；R3/R4 分离约束写入设计；
  - Owner 对数据模型/是否新增 migration/是否仅后台内部先实现作出书面决定；
  - 不把设计方案写成已冻结实现或已批准迁移。
- **不授权**：执行任何 migration/DDL/回滚、写业务数据、修改 ACL/角色。

### WO-INT-03 — Keycloak OAuth Client Credentials 与 Scope 注册（真实认证接入）

- **类型**：平台/安全实施准备（需独立授权）。
- **目的**：让外部 API 有真实 Token 校验/签发路径，替代 Admin 模拟 OIDC 与无签发端现状。
- **范围**：
  1. 按 WO-INT-01 冻结方案配置 Realm/Issuer/Audience/Client/Scope/Service Account/密钥与轮换；
  2. 仅注册最小权限客户端与 scope；不开放写操作；
  3. 记录审计/告警/密钥保管方式，不输出 secret。
- **依赖**：WO-INT-01；现有本地 Keycloak 试验不得直接当作已联通；独立环境/凭据授权。
- **验收条件**：
  - 仅使用合成/测试账户完成正负向 Token/Scope 测试（无匹配 scope 403、过期/错误 issuer/audience 401、无 Token 401）；
  - 不在仓库/日志/报告中泄露密码、client secret、连接串或 Token；
  - Reviewer 复核权限最小化、Client 用途、Scope 绑定与授权记录；
  - 明确区分本地验证与生产部署，不宣称生产/预发就绪。
- **不授权**：修改生产/预发配置、扩大既有 scope、把 R1–R5 后台角色转为 OAuth 权限。

### WO-INT-04 — Ds Bit Business API 真实 `product.read` 与基础契约实现

- **类型**：Ds Bit API 实施；**依赖 WO-INT-01 + WO-INT-03**。
- **目的**：把本地隔离 `GET /product/read/{document_id}` 与冻结契约对齐（按裁决可能新增/迁移 search/详情/分页/错误/Token 校验）。
- **范围**：
  1. 实现冻结契约的首期 `product.read` 操作集合；
  2. 接入真实数据边界（按授权决定从 `dsbit_admin_local`/只读视图或发布投影读取，不直连/不跨库混用合成库）；
  3. 统一错误响应/分页/ETag/限流/幂等/correlation ID 按冻结契约；
  4. 保持 `uid/pbk1` 双 CONFIRMED 非 null 约束与 D-28 或 Owner 决定的新语义；
  5. 仅暴露已发布/符合可见性状态的记录（按 Owner 裁决）。
- **依赖**：WO-INT-01（冻结契约、D-28 裁决、数据范围）；WO-INT-03（真实 Token/test client）；真实主档数据/角色配置另需授权。
- **验收条件**：
  - 源码、commit、迁移无（若需要 schema/权限变更须另立工单获批）；测试覆盖 200/400/401/403/404（按裁决）/分页/空结果/权限过滤；
  - 证明读取来源为真实指定数据库/投影，不是 `icpdf_wp02_test` 合成替身；如仍只允许本地合成库则明确标注未完成真实数据目标；
  - 无敏感信息泄露；Reviewer 复核。
- **不授权**：修改 R1/T3 已验收代码及其历史提交（需基于新分支/新工单）；修改 OAuth/ACL；写产品数据；生产部署。

### WO-INT-05 — Evidence 读取与追溯 API

- **类型**：Ds Bit Admin/API 实施。
- **目的**：让授权调用方读取与产品/候选/正式参数关联的 Evidence；替代“仅有 Admin 内部 `/api/parser-runs/{id}/evidence/{id}`”。
- **范围**：
  1. 按冻结契约实现 `product.evidence.read`（或 Owner 最终命名）与分页/筛选/字段脱敏；
  2. 仅暴露已批准范围（候选/正式/审核状态/来源文件/定位信息按裁决）；
  3. 审计每个读取请求（调用方/scope/correlation ID）与可见性/权限过滤。
- **依赖**：WO-INT-01、WO-INT-04；Evidence 数据模型/索引可能依赖 WO-INT-02。
- **验收条件**：
  - 正向/负向权限测试；无 scope/跨产品越权返回拒绝；未发布/撤回产品按规则处理；
  - Evidence 可追溯回 Document/Version/Parser Run/候选（按契约字段）；
  - 不泄露文件系统路径/内部凭据；Reviewer 复核。
- **不授权**：修改现有 Parser 算法或 Stage B-1 固定基线；上传统计/批量导入。

### WO-INT-06 — Formal Parameter 审批与发布实施

- **类型**：Ds Bit Admin/DB 实施（高风险，需分层授权）。
- **目的**：真正打通“候选/Evidence → R3 审核 → 正式参数草案 → R4 发布 → 外部投影”。
- **范围**：
  1. 按 WO-INT-02 设计实施迁移/Schema/Repository/Service/API/UI；
  2. 保持 `ArtifactReviewRecord` 追加审计，不把审核等同于发布；
  3. R3/R4 分离、会签/驳回/撤回/回滚/版本与审计；
  4. 正式参数发布事件/投影供 WO-INT-04/05 读取。
- **依赖**：WO-INT-02 获批；WO-INT-03/04；单独 migration/ACL/数据授权。
- **验收条件**：
  - 每项状态迁移有测试；`auto_published=false` 语义保持；无 R3 账号可执行 R4 发布；
  - 候选/隔离/正式参数严格分离，3 条隔离参数不得直接成为正式参数；
  - 真实（或 Owner 指定测试）数据端到端可追溯；无 mock 数据冒充；
  - 独立 Reviewer 审计 migration/发布测试/失败回滚路径。
- **不授权**：任何未在独立工单中批准的 migration、ACL 改动、生产部署、批量数据导入。

### WO-INT-07 — Morrishk 真实 Ds Bit Provider、BFF 与前台产品/Evidence 读取

- **类型**：Morrishk 实施。
- **目的**：移除/替换 Mock 真实读取路径，打通 `product.find` 前台与 BFF 到 Ds Bit API。
- **范围**：
  1. 实现真实 `DsBitProductProvider`（HTTP Client、OAuth Client Credentials/Token 缓存刷新、超时/重试/熔断、scope 错误映射）；
  2. BFF `/api/v1/products/query`、`/products/detail/{key}` 接入真实 Provider；保留 fail-closed，不静默回退 Mock；
  3. 前台产品列表/搜索/详情/参数/Evidence/版本/来源展示按冻结 API 字段映射；缺失字段明确空状态/错误状态；
  4. 配置通过环境变量/秘密管理，不落库明文；测试用合成 API 响应，不修改 Ds Bit 数据；
  5. 旧页面 Mock 边界显式开关，默认安全。
- **依赖**：WO-INT-01/03/04；Evidence 展示依赖 WO-INT-05。
- **验收条件**：
  - 集成测试证明请求走真实 HTTP/合约，Provider 不可用时 fail-closed（不返回 Mock 假成功）；
  - 无 API 调用 Ds Bit PG/Filesystem；无密码/Token 输出；
  - 空数据库/无结果/403/401/超时/分页/字段缺失均有测试与 UI 状态；
  - Reviewer 复核契约字段映射、权限与错误边界。
- **不授权**：修改 Ds Bit DB/Parser/ACL；直接访问 Parser 文件存储；改写历史已验收提交；生产部署。

### WO-INT-08 — 十份 PDF 批量导入与批量 Parser 能力

- **类型**：Ds Bit Admin + Parser 编排实施（高范围，需独立 Owner 数据/批量授权）。
- **目的**：补齐十份 PDF 从上传/版本登记到单批次解析、追溯与审核前状态的**生产能力**；不自动正式发布。
- **范围**：
  1. Batch/批次实体与状态机（DRAFT→UPLOADING→PARSING→PARTIAL_FAILED/COMPLETED，具体待 WO-INT-02/新设计）；
  2. 批量文档/版本登记、批量/分文件夹上传（SHA 清单、幂等、重复检测、失败明细）；
  3. 批量 Parser Run 队列/并发上限/重试/取消/超时/失败隔离；复用 Stage B-1 单 PDF，不改解析算法/固定基线；
  4. 批次 Manifest、SHA-256 清单、部分失败恢复、批次审计/操作日志；
  5. 10 份 PDF 数据来源/许可/数据性质标注；默认各自独立文档；PDF-010 不伪造历史版本；
  6. 批次完成后仍须人工身份确认与后续 Formal 流程，不得自动生成正式产品/参数。
- **依赖**：WO-INT-02（数据模型/审核状态）；WO-INT-06 若需发布；Owner 对 10 份 PDF 来源/性质/数据写入的明确授权；T1 的 D1–D4 决策。
- **验收条件**：
  - 在隔离环境用 Owner 授权的 10 份输入完成整批，记录批次/每份状态/哈希/产物数/失败项；
  - 不制作/伪造缺失的 DERIVED_PDF；保留 `PASS_WITH_WARNINGS`/隔离参数/0 formal；
  - 失败注入测试：单份失败不影响其余、批次可对账/重跑且不重复写入；
  - 无未授权产品/正式参数写入；Reviewer 复核。
- **不授权**：当前阶段发起任何批量上传/解析；修改 R1/T3/Parser 固定基线；生产部署/对象存储未经单独决定。

### WO-INT-09 — Morrishk 后台产品管理与审核集成

- **类型**：Morrishk 后台 + 权限/安全实施。
- **目的**：明确后台哪些功能留在 Ds Bit Admin、哪些经 API 代理；解决旧 Yii2 后台角色/CSRF/PDF 字段缺口。
- **范围**：
  1. 后台产品列表/详情/状态/Evidence 只读接入（仅已批准 API，不直连 Ds Bit）；
  2. 是否允许 Morrishk 后台发起上传/解析/审核，需 WO-INT-01 决策；若允许，必须通过受控 API 与权限映射；
  3. 旧后台 `AdminController` 仅登录/`ProductController` CSRF 关闭/`Pdf`+CKFinder 等风险纳入独立安全整改工单或明确下线；
  4. 角色映射（Morrishk 运营/审核/发布 vs Ds Bit R2/R3/R4）；R3/R4 分离保持。
- **依赖**：WO-INT-03/04/05/06/07；安全整改若单独立项需 Owner 批准。
- **验收条件**：
  - 权限矩阵测试（未授权角色不能调用/越权）；CSRF/会话安全按批准范围修复或有明确风险接受记录；
  - 不出现后台直连 Ds Bit PG 或文件系统；
  - Reviewer 复核安全边界与用户角色。
- **不授权**：自行修改旧后台安全配置/用户数据；扩大 API scope；生产部署。

### WO-INT-10 — 端到端验收、安全与独立审查

- **类型**：验证/验收（不新增产品功能）。
- **目的**：用真实非 Mock 数据证明端到端链路，形成 Owner 决策依据。
- **范围**：
  1. 验证：真实 `products>0` 的 `product.read`/search/详情/Evidence/版本/状态；前台真实展示；审核→Formal→发布→撤回/回滚；批量 10 份验收；
  2. 负向：401/403/跨产品越权/无 scope/错误 audience/撤回不可见/未确认身份无 pbk/审核不自动发布/R3 不能发布；
  3. 审计/日志/Correlation ID/敏感信息脱敏检查；
  4. 独立 Reviewer 对固定提交/固定数据/固定契约复核，输出 PASS/PASS_WITH_DISCLOSURE/FAIL 与未验证披露。
- **依赖**：WO-INT-03 至 WO-INT-09 全部完成并获各自授权；真实数据授权。
- **验收条件**：
  - 验收证据包含 PID/commit/配置来源（脱敏）/HTTP 请求响应/UI 截图/DB 只读计数/SHA-256 清单；
  - 数据库记录数、API 返回数、页面展示数三者一致；
  - 所有 Mock/旧数据被明确标注或替换；未使用测试数据冒充真实数据；
  - Owner 验收并区分已授权、已执行、已验证与未验证；未获生产部署授权不得外推。
- **不授权**：任何新功能、数据写入、生产部署或远程 push；仅是验收与复核。

## 3. 对“下一阶段每份工单范围、依赖、验收条件”的直接回答

- **范围**：按上表 WO-INT-01 至 WO-INT-10；首期只应启动 WO-INT-01（Owner 契约/安全语义决策）和 WO-INT-02（Formal/Evidence 模型设计），二者为设计/决策型，不改代码/DB/OAuth。
- **依赖**：呈 DAG：`01 → 03 → 04 → {05, 06, 07}`；`02 → 06/08`；`04/05/06 → 07/09 → 10`；`08` 另依赖十份 PDF 来源/许可/数据写入授权。无依赖前置不得跳过。
- **验收条件**：每项工单均须有固定 commit、可复现证据、独立 Reviewer 复核、Owner 决定；涉及真实数据/批量写入/OAuth/ACL/生产部署的，单独取授权；不得以 Mock、合成数据或模拟 OIDC 证明端到端真实链路。

## 4. 明确不建议的状态与边界

1. **不要在 WO-INT-01/02 之前直接写 Morrishk 真实 Provider 或批量导入**：会导致按未冻结契约/无 Formal 模型返工或写入未授权数据。
2. **不要将 `product.read` 本地合成实现直接当作 Business API 交付**：它没有 search/列表/Evidence/Token，数据源也不是 `dsbit_admin_local`。
3. **不要把 T3 的 Admin 内部接口暴露给 Morrishk**：它们是后台会话+角色接口，不是 OAuth scope 控制的 Business API；暴露将绕开已设计的最小 scope 模型。
4. **不要把 10 份 PDF 的 T1/Layer1 当批量导入能力完成**：T2–T6/批量解析/批次模型均未实现；必须在独立工单中获批并验收。
5. **不要在未获授权下修改 R1/T3/Parser 固定基线或执行 migration/ACL/OAuth 变更**：后续实施如需改动，应新分支、新工单、固定提交、Reviewer 复核、Owner 授权。
6. **生产部署、对象存储、真实生产数据、远程 push 均不在任何当前/提案工单的默认授权内**；需单独 Owner 决策与部署计划。

## 5. 关联文档

- 现状与差距：`MORRISHK_FRONTEND_PRODUCT_AUDIT.md`、`MORRISHK_ADMIN_PRODUCT_AUDIT.md`、`DSBIT_API_INTEGRATION_AUDIT.md`、`DSBIT_PDF_PIPELINE_AUDIT.md`、`CROSS_SYSTEM_DATA_MAPPING.md`。
- 时序/权限/风险：`END_TO_END_SEQUENCE.md`、`API_GAP_AND_PERMISSION_MATRIX.md`、`RISKS_AND_OWNER_DECISIONS.md`。
- 本规划全部为 `PROPOSED`，不构成批准。