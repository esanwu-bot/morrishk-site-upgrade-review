# END_TO_END_SEQUENCE — 端到端时序、角色与关口

## 0. 声明与基线

- 工单：`WO-MORRISHK-DSBIT-END-TO-END-INTEGRATION-ASSESSMENT-01`；评估日期：2026-12-28（UTC+8）。工单原文 `PROPOSED_NOT_APPROVED`。
- 本文件分两部分：**§1 当前真实时序（AS-IS）** 来自固定提交代码/证据；**§2 目标提案（TO-BE）** 是 `PROPOSED / 未批准、非冻结契约`，只用于说明阶段依赖，不构成任何实现、写入、发布或 OAuth/Scope 授权。
- 角色边界遵循现有权限设计：R1 系统管理员、R2 产品管理员、R3 产品审核员、R4 发布管理员、R5 只读人员；R3 与 R4 禁止同账号合并（`R3_R4_SEPARATION_CONFLICT`）。Morrishk 侧角色尚未映射到 Ds Bit 身份。[DSB-T3: `admin/src/dsbit_admin/enums.py:8-13`；`permissions.py:11-103`；`validate_role_assignment` @ `permissions.py`]

| 引用代号 | 仓库 / 目录 | 分支 | Commit |
|---|---|---|---|
| `MR-REV1` | `E:\workspace\.scratch\morrishk-site-wo-product-query-rev1` | `feat/wo-web-product-query-local-01-rev1` | `0146cee49adb88cf6cff203b5e8629358ea079a5` |
| `DSB-T3` | `E:\workspace\.scratch\dsbit-admin-03-dev` | `feat/wo-admin-parser-run-review-01` | `a97fda181a38a502976a3ec544e56c78bbaff1d2` |
| `PARSER` | `E:\workspace\icpdf-extractor-stage-b1` | `feat/wo-stage-b1-single-pdf-e2e-20261227` | `55852f126d50971c67c42f0c2613ae585217adfd` |
| `REVIEW-HEAD` | `E:\workspace\独立站\morrishk-site-upgrade-review` | `review/20261127-f04-b5-v0-6` | `c3b6935e9cdc6008326e132580a7df536711217d` |
| `T3-DELIVERY` | `E:\workspace\独立站\morrishk-site-upgrade-review\reviewer_packets\20261228_WO-DSB-ADMIN-PARSER-RUN-AND-REVIEW-01\DELIVERY` | 非 Git 交付目录 | 固定提交构建 |
| `CHAT-PREV` | `C:\Users\Administrator\Doubao\chats\2026-12-22\new-chat\wo_admin_pg_startup_verify_20261228` | 非 Git 交付目录 | 上一工单已验证证据 |

## 1. AS-IS：当前真实端到端时序（单 PDF，仅 Ds Bit 本地闭环）

### 1.1 Ds Bit Admin / Parser 当前序列（已实现，本地/合成）

```mermaid
sequenceDiagram
    autonumber
    actor R2 as R2 产品管理员（浏览器）
    actor R3 as R3 产品审核员（浏览器）
    participant Admin as Ds Bit Admin（8091，本地）
    participant DB as PostgreSQL dsbit_admin_local
    participant Store as 本地 PDF 根目录 public/pdf
    participant Parser as icpdf-extractor Stage B-1 子进程
    participant FS as 运行目录（本地）

    R2->>Admin: POST /api/auth/local-login + 模拟 OIDC 回调
    Admin-->>R2: 本地会话 Cookie（非真实 Keycloak）
    R2->>Admin: POST /api/documents（document_id / version_id / SHA 声明）
    Admin->>DB: INSERT documents / document_versions
    R2->>Admin: POST /api/documents/{id}/versions/{vid}/source-pdf（单文件）
    Admin->>Admin: 校验 %PDF- 头尾、大小、SHA-256 与版本声明一致
    Admin->>Store: 保存 SOURCE_PDF
    Admin->>DB: 登记 SOURCE_PDF artifact（REGISTERED）
    Admin->>R2: 上传成功（不自动解析）
    R2->>Admin: POST /api/documents/{id}/versions/{vid}/parser-runs {requested_mpn}
    Admin->>Admin: 校验 R1/R2、版本 VALID、SOURCE_PDF 校验、无 active run
    Admin->>DB: INSERT parser_runs（PENDING）
    Admin-->>R2: 202 Accepted（异步后台单子进程）
    Admin->>Parser: python -m icpdf.cli stage-b1 --pdf <source> --mpn <mpn> --out <run_dir> --run-id <id>
    Parser->>FS: 写 raw/parse/domain/evidence/eval/parquet/duckdb + run_manifest.json
    Parser-->>Admin: 退出码 0 / 失败状态
    Admin->>Admin: 校验固定六类产物、Manifest SHA、阶段状态、计数、警告
    Admin->>DB: 登记 SOURCE_PDF/PARSE_JSON/PARSE_PARQUET/QC_REPORT/RUN_MANIFEST + DERIVED_PDF NOT_PRODUCED_BY_STAGE_B1；写 parser_runs、audit_events
    Admin-->>R2: parser-run 结果可查询（run_status/qc_status/counts）
    R2->>Admin: GET /api/parser-runs/{id}/results
    Admin->>DB: 读 parser_runs 与已登记解析产物
    Admin-->>R2: 候选参数/隔离参数/Evidence 摘要
    R3->>Admin: GET /api/parser-runs/{id}/evidence/{evidence_id}
    Admin-->>R3: Evidence 内容
    R3->>Admin: POST /api/parser-runs/{id}/reviews {target_type, target_id, decision, reason}
    Admin->>Admin: 校验 R3 review.act、目标属于该 run
    Admin->>DB: INSERT artifact_reviews（auto_published=false, formal_parameter_count unchanged）+ audit_events
    Admin-->>R3: 审核记录（不生成正式参数、不触发发布）
```

### 1.2 当前时序的硬事实与断点

| 步骤 | 实际行为 | 当前限制/断点 | 证据 |
|---|---|---|---|
| 认证 | 本地测试身份 + 模拟 OIDC 授权码回调 | 无 Keycloak 连接、无 client secret、无磁盘密钥；仅本地测试身份 | [DSB-T3: `admin/src/dsbit_admin/auth.py:1-10,80-130`；`app.py:209-255`] |
| 文档/版本登记 | R2 `doc.manage`；单条 API；SHA 必填 | 无批量登记/批次模型；单版本、单文档；`source_type=SYNTHETIC_TEST_DATA` 等数据性质字段由真实运行保留 | [DSB-T3: `service.py:925-1002`；`app.py:390-415`；T3-DELIVERY: `real_run/summary.json`] |
| 原始 PDF 上传 | 单文件 multipart；写 `public/pdf`；校验 SHA 必须与版本声明一致；已登记拒绝覆盖 | 无批量上传、对象存储、断点续传；不是生产存储 | [DSB-T3: `service.py:1296-1350`；`app.py:428-440`] |
| Parser Run | 202 后后台单子进程调用 Stage B-1；一个 `--pdf`；要求无 active run | 无任务队列/批量/并发/重试/取消；子进程 run 目录本地 | [DSB-T3: `service.py:1841-1935`；`parser_runner.py:1-17,63-111`；PARSER: `cli.py:77-105`] |
| 产物登记 | 六类产物：`SOURCE_PDF`、`PARSE_JSON`、`PARSE_PARQUET`、`QC_REPORT`、`RUN_MANIFEST` 及 `DERIVED_PDF` 占位 | `DERIVED_PDF` 永远是 `NOT_PRODUCED_BY_STAGE_B1`；无正式参数产物；Parquet/DuckDB 本地实验 | [DSB-T3: `service.py:1562,1592`；`enums.py:94-108`；PARSER: `orchestrator.py:669-674`] |
| 结果/Evidence 查看 | Admin 内部 `GET results` / `GET evidence/{evidence_id}` | 仅后台内部接口，非外部 Business API；无对外 `evidence.read` | [DSB-T3: `app.py:503-532`；`src/icpdf/api/repository.py:66-70`] |
| 人工审核 | R3 追加 `ArtifactReviewRecord`；`CONFIRMED/REJECTED/DEFERRED`；`auto_published=false` | **断点**：不创建/更新 Formal Parameter，不触发发布，不改变生命周期；无多人会签/驳回后重审状态机 | [DSB-T3: `service.py:2930-3048`；`models.py:435-488`] |
| 产品关联/发布 | R2 link 文档到已有 Product；`publish` 校验 identity CONFIRMED + ≥1 个 VALID 文档；外部 transport 默认未配置 fail-closed，仅本地投影 | **断点**：与候选审核/正式参数无关；`products=0` 当前无真实产品可关联；无生产发布 | [DSB-T3: `service.py:280-300,3169-3300`；`business_api.py:346-404`；`app.py:138-145`] |
| 对外 API | 本地 `GET /product/read/{document_id}`（隔离合成库） | 无搜索/列表/Evidence/版本/Token 端点；与 `dsbit_admin_local` 主档不是同一数据库 | [DSB-T3: `src/icpdf/api/handlers.py:560`；`repository.py:1-17,66-70`] |
| Morrishk | 前台/旧后台均 Mock/旧数据；`DisabledDsBitProductProvider` | **阻断**：无真实 Provider/HTTP Client/OAuth；无法调用 Ds Bit | [MR-REV1: `service/products/ProductServiceFactory.php:18-43`；`service/dsbit/DisabledDsBitProductProvider.php:10-14`；`service/products/query/MockProductQueryFixtures.php:6-16`] |

### 1.3 当前失败/异常路径（已实现或明确语义）

- **Parser 阶段失败**：Run 失败路径登记失败状态，不伪造产物；真实 T3 审核包已包含失败路径测试摘要。[DSB-T3: `parser_runner.py:63-111`；T3-DELIVERY: `IMPLEMENTATION_REPORT.md`]
- **QC 告警不降级**：`PASS_WITH_WARNINGS` 原样保留、告警项不丢弃；如 `unparseable_records`、`formal_parameters` 为空。[T3-DELIVERY: `real_run/run_manifest.json:26-31`]
- **隔离参数**：3 条 `quarantined_parameter_count` 保留隔离，不进入 formal；`formal_parameter_count=0`。[T3-DELIVERY: `real_run/summary.json`]
- **DERIVED_PDF**：保留 `NOT_PRODUCED_BY_STAGE_B1`，不显示为文件不存在错误，也不伪造。[DSB-T3: `service.py:1562,1592`]
- **审核不自动发布**：`auto_published=false`、`formal_parameter_count_unchanged=true`；审计 `audit_events` 记录前后计数。[DSB-T3: `service.py:2930-3048`]
- **发布 transport 未配置**：`_UnconfiguredTransport` fail-closed，不产生假上游成功；只有测试注入 transport 的本地投影。[DSB-T3: `app.py:138-145`；`business_api.py:128-172,346-404`]

## 2. TO-BE：目标提案时序（PROPOSED / 未批准 / 非冻结契约）

> 以下仅表示“如果要达到工单目标，建议的阶段顺序与依赖”。它不是已批准架构，不是冻结接口契约；每一步都必须由单独的实施工单、Owner 决策、Reviewer 复核与授权后才可执行。任何 OAuth/ACL/Scope 变更、正式参数模型、批量写入、自动发布、远程推送、生产部署均未获授权。

### 2.1 目标主流程（提案）

```mermaid
sequenceDiagram
    autonumber
    actor R2 as R2 产品管理员（Ds Bit Admin）
    actor R3 as R3 产品审核员（Ds Bit Admin）
    actor R4 as R4 发布管理员（Ds Bit Admin）
    participant Admin as Ds Bit Admin（TO-BE）
    participant Parser as Stage B-1 / 后续 Batch Parser（TO-BE）
    participant DB as Ds Bit PG（纳入 Formal 模型后）
    participant KC as Keycloak / OIDC（单独决策）
    participant API as Ds Bit Business API（冻结后）
    participant MR as Morrishk BFF + 前台/后台

    Note over KC,API: [PROPOSED] OAuth Client Credentials + 冻结契约 + scope 注册（当前未授权/未实现）
    Note over MR,API: [PROPOSED] Morrishk 真实 DsBitProductProvider + BFF 代理，不直连 DB/Filesystem

    R2->>Admin: 登记 Document/Version（单条或 [PROPOSED] 批量批次）
    R2->>Admin: 上传 SOURCE_PDF（单条或 [PROPOSED] 批次）
    R2->>Admin: 启动 Parser Run（单 PDF 或 [PROPOSED] 批量作业）
    Admin->>Parser: Stage B-1 单 PDF（当前已实现）
    Parser-->>Admin: 六类产物 + 候选/隔离参数/Evidence + 警告
    Admin->>DB: 登记产物/Parser Run 元数据（当前层）
    Note over Admin,DB: [PROPOSED] 持久化候选参数与 Evidence 索引（需新 Schema/迁移/授权）
    R2->>Admin: 查看结果/候选/Evidence
    R3->>Admin: 审核候选/Evidence（CONFIRMED/REJECTED/DEFERRED）
    Admin->>DB: 追加 ArtifactReviewRecord（当前层）
    Note over Admin,DB: [PROPOSED] 归集为 FormalParameterSet 草案/审批单（新模型/状态机，需 Owner 决策）
    R3->>Admin: [PROPOSED] 提交正式参数审批（R3）
    R4->>Admin: [PROPOSED] 发布正式参数/产品发布（R4）
    Admin->>DB: [PROPOSED] 写正式参数版本/发布事件/审计
    Admin->>API: [PROPOSED] 发布投影（需已冻结契约、幂等/回溯）
    MR->>API: [PROPOSED] OAuth Token（Client Credentials）+ GET /products/search|/{pbk}|/{pbk}/evidence|/{pbk}/versions
    API-->>MR: [PROPOSED] 统一响应/分页/ETag/错误码
    MR-->>R2: 前台/后台展示真实产品/参数/Evidence/版本/状态
```

### 2.2 提案步骤、状态、角色和关口

| 步骤 | 角色 | 动作/契约（全部 `PROPOSED`） | 依赖/关口 | 当前状态 | 证据/状态来源 |
|---|---|---|---|---|---|
| P0 | Owner | 冻结 Business API 契约、Scope 授权语义、Token 方案（JWT vs opaque）与受众模型 | 先解决候选 v1 与本地 `product.read` 的 7 项差异；解决 Session B `CONFIRMED_AUTHORIZATION=0/75` | `PROPOSED`，未冻结 | [REVIEW-HEAD: `API_CONTRACT_CANDIDATE_v1.md:1-19,190-203`；`SCOPE_AUTHORIZATION_READINESS.md:1-55`；`DSBIT_API_INTEGRATION_AUDIT.md §2.2`] |
| P1 | Owner + Reviewer | 确定 Formal Parameter/Evidence 数据模型与审核→发布状态机（含 R3/R4 分离、会签/驳回/回滚/撤回） | 须明确候选/隔离/证据/正式版本的持久化边界与迁移策略 | `ABSENT`，未设计冻结 | [DSB-T3: `models.py:296-356,435-488`；`service.py:2930-3048`] |
| P2 | R2（Admin） | 单 PDF 现有链路稳定运行与数据性质标注（`SYNTHETIC_TEST_DATA`、`TEST_FIXTURE_UNVERIFIED_PROVENANCE` 保留） | 不修改 Stage B-1 固定基线；不把测试数据当正式数据 | 现有单 PDF 本地链路已实现；真实数据未录入 | [PARSER: `orchestrator.py:669-674`；T3-DELIVERY: `real_run/run_manifest.json`；CHAT-PREV: `WORK_ORDER_EXECUTION_REPORT.md`] |
| P3 | Owner + R2 | 确认十份 PDF 的来源、许可、数据性质、文档/版本归属（默认独立文档，PDF-010 不伪造历史版本）；批准批量导入工单 | 先回答 B-01 至 B-10；先完成正式模型/数据治理再批量导入 | `PROPOSED`；T2–T6 未执行/未授权 | [CHAT-PDF10: `T1_ADMIN_AUDIT_REPORT.md:138-161`；`LAYER1_IMPLEMENTATION_REPORT.md:3-21,97-108`] |
| P4 | Admin/Parser 实施者 | 若批准：实现批量登记/上传、队列调度、批次 Manifest、部分失败恢复与重试、批次审计（独立工单） | 依 P1 正式参数模型与 P3 数据授权；不改变已验收 R1/T3 基线提交 | `ABSENT`；当前仅单 PDF | [DSB-T3: `service.py:1841-1935`；PARSER: `cli.py:77-105`] |
| P5 | R3/R4 | 若 P1 获批：候选/Evidence 审核→Formal 草案→审批→正式发布（R4），产出正式参数事件/版本 | 审核不能自动发布；保留 `CONFIRMED/REJECTED/DEFERRED` 记录；R3/R4 分离 | `ABSENT`；当前审核后无正式参数 | [DSB-T3: `service.py:2930-3048`；`permissions.py:53-72`] |
| P6 | Admin + Keycloak 运维/安全 | 若批准：注册 Client Credentials、Realm/Audience/Scope；Admin 或 API 对外发布投影；审计/限流/幂等 | 需独立 OAuth/ACL/Scope 授权；现有 Keycloak 本地部署不可外推为已接入 | `PROPOSED`；未授权修改 OAuth/ACL | [DSB-T3: `src/icpdf/api/auth.py:37-46`；`jwt_verifier.py:33-34`；`admin/src/dsbit_admin/auth.py:1-10`；REVIEW-HEAD: `Ds Bit...md:327-454`] |
| P7 | Morrishk 实施者 | 若 P6 可用：实现真实 `DsBitProductProvider`、OAuth Token 管理、BFF 代理、超时/重试/熔断、Evidence/版本 UI、后台发布入口 | 只能通过已批准 API；不得直连 Ds Bit PG、不得操作 Parser 文件存储；替代 Mock 前保持 fail-closed | `ABSENT`；当前只有 `DisabledDsBitProductProvider` | [MR-REV1: `ProductServiceFactory.php:18-43`；`DisabledDsBitProductProvider.php:10-14`；`config/api.php:94-98`；`ApiContract_Local.md`] |
| P8 | Owner + Reviewer | 端到端验收：真实产品主档（非空）→ 前台可见；候选→人工审核→Formal→发布链路可审计；Evidence 追溯；回滚/撤回；批量 10 份验收 | 需真实非合成数据授权；不能以 Mock/Synthetic 证明真实链路；独立 Reviewer 逐项复核 | `PROPOSED` | 工单 §6；[DSB-T3: `service.py:280-300,3169-3300`] |

### 2.3 目标状态机提案（未冻结）

```
Product.lifecycle（已实现，L1–L8）
  L1 草稿 → L2 待身份确认 → L3 待资料完善 → L4 待审核 → L5 审核通过 → L6 已发布 → L7 暂停公开 / L8 已撤回

ArtifactReviewRecord（已实现，只追加）
  CANDIDATE_PARAMETER | EVIDENCE × {CONFIRMED, REJECTED, DEFERRED}
  → auto_published=false；不改变 Product/Formal

[PROPOSED] Formal Parameter 审批（未实现）
  候选 + Evidence + QC
    → R3 审核（CONFIRMED/REJECTED/DEFERRED；多人会签规则待定）
    → FormalParameterSet 草案（待 Owner 设计）
    → R4 审批/发布（Publish Event + 版本）
    → 对外投影（Business API 只读）
    → 撤回/回滚/重新发布（待 Owner 设计）
```

### 2.4 提案中的异常路径（必须与主流程同时设计）

| 异常 | 提案行为（`PROPOSED`） | 依据的当前语义 |
|---|---|---|
| Parser 阶段失败 | 记录失败阶段/日志；不登记不存在产物；可重试需新 Run 或明确重试策略；批次状态标部分失败 | 当前单 PDF 失败路径已有；无批次状态 |
| QC `PASS_WITH_WARNINGS` | 不降级为 PASS；保留 warning 并在审核 UI 展示；发布是否要求零警告需 Owner 决策 | 当前原样保留 `PASS_WITH_WARNINGS` |
| `DERIVED_PDF` 缺失 | 保持 `NOT_PRODUCED_BY_STAGE_B1`；不得把展示空文件误报为可用；如未来需要派生 PDF，单独工单 | 当前占位语义已固定 |
| 隔离参数 | `quarantined_parameter_count` 隔离；不得直接进入 Formal；R3 可 `DEFERRED` | 当前 3 条隔离参数、0 formal |
| 审核拒绝/撤回 | 记录 `REJECTED`；Formal 草案不得发布；已发布 Formal 的撤回/回滚流程需独立设计 | 当前仅记录，无发布 |
| R3/R4 角色冲突 | 拒绝将 R3 与 R4 合并到同一账号；执行发布需 R4 | [DSB-T3: `permissions.py:75-103`] |
| 产品未双确认身份 | `product.read` 不返回 `uid/pbk1`；产品发布不满足 `CONFIRMED` 校验；不得伪造 | [DSB-T3: `src/icpdf/api/models.py:102-109`；`service.py:280-300`] |
| 未找到/无权 | 保持 D-28：`product.read` 未找到返回固定 403 existence-hiding；对外契约若改成 404 需 Owner 改判并冻结 | [DSB-T3: `src/icpdf/api/handlers.py:20-33`；`models.py:112-146`] |
| OAuth/Token 失效 | 返回 401/403 失败关闭；Morrishk 不静默回退 Mock；缓存/刷新策略另定 | [DSB-T3: `jwt_verifier.py:263-415`；`handlers.py:579-600`]；Morrishk fail-closed：`ProductServiceFactory.php:18-43` |
| 数据性质混用 | 真实数据与 synthetic/fixture 必须标注；不得把 `SYNTHETIC_TEST_DATA` 发布为正式产品 | 当前 V101/T3 标注已固定 |

## 3. 关键时序结论

1. **当前序列在“PDF 上传→Parser Run→产物登记→结果/Evidence 查看→审核记录”为止是通的（本地单 PDF）**；之后到“Formal 参数发布 / 外部 API / Morrishk 展示”全部断开。
2. **人工审核没有进入正式参数审批的根本原因不是 UI 或某个接口，而是数据模型/发布状态机/API 均未建立**：`artifact_reviews` 只是审计记录，`formal_parameter_count` 强制为 0，`Product.lifecycle.publish` 不读审核记录。
3. **十份 PDF 导入在 P0–P5 未被决策/授权前不能启动**；即使现在强行调用 10 次单 PDF 接口，也只能产生 10 个无产品关联、无 Formal、无外部可见的本地 Run/合成文档，不满足“正式产品数据”目标，且可能构成未授权批量操作/数据混入。
4. 以上 TO-BE 顺序、状态机和异常处理均是**提案**，必须经 Owner 决定是否采纳及另开工单；本工单不授权任何一步实施。