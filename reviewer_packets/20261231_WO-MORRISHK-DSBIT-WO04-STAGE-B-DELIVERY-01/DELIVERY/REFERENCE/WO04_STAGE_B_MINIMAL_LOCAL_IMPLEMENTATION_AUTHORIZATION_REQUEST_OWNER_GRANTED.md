# WO-04 阶段 B 最小本地实施授权申请

| 字段 | 内容 |
|---|---|
| 申请编号 | `WO-MORRISHK-DSBIT-WO04-STAGE-B-LOCAL-AUTHORIZATION-REQUEST-01` |
| 所属工单 | `WO-MORRISHK-DSBIT-WO03-WO04-LOCAL-IMPLEMENTATION-01` v1.0 |
| 申请日期 | 2026-12-31（Asia/Shanghai） |
| 申请状态 | `OWNER_GRANTED`（2026-12-31，Owner 正式批准） |
| 当前授权状态 | 阶段 B 最小本地实施 `OWNER_GRANTED`；真实环境、Push/Merge、部署仍 `NOT_GRANTED` |
| 请求范围 | 阶段 B 最小范围本地只读实现：API-05、API-06、Parser Run 历史列表 |
| 合同基准 | `WO04_CONTRACT_SUPPLEMENT_v1.0-rc2-REV1_OWNER_QC_WARNING_DECIDED.md`，版本 `v1.0-rc2-REV1`，`OWNER_FROZEN`（2026-12-31），SHA-256 `048CBA3D3BFE84B2AB945304CB5E620E56FD914DE6254BC239744FC44860CB45` |
| 阶段 A 状态 | `OWNER_ACCEPTED_WITH_DISCLOSURE`（仅接受阶段 A 只读准备检查及交付材料） |
| 已有 S2 基线 | 业务源码分支 `feat/wo-morrishk-dsbit-wo03-s2-api01-04`，提交 `5d7444646ca5a8b0efdbf0f9560aa6e4b0552117`，状态 `OWNER_ACCEPTED_WITH_DISCLOSURE` |
| R03 基线 | 提交 `e84940b0b5b98c395b1302c3e30cc76e0cfc9c39`，`OWNER_FROZEN`；API-01～04 合同不修改 |

## 1. 申请目的

基于 WO-04 阶段 A 验收结果和已冻结合同 `v1.0-rc2-REV1`，申请启动阶段 B **最小范围本地只读实现**授权，仅完成以下三项本地接口实现、DTO、只读查询、分页、权限、错误处理、本地合成数据及必要自动化测试：

1. API-05 Parser Run 摘要；
2. API-06 六类 Artifact 元数据；
3. Parser Run 历史列表查询。

本申请本身不构成实施授权，也不构成任何真实环境或部署授权。在 Owner 对阶段 B 作出明确授权前，阶段 B 保持 `NOT_GRANTED`，不得修改业务源码、新增测试、连接数据库或启动实现。

## 2. 请求授权的具体范围

### 2.1 API-05：Parser Run 摘要

- 端点：`GET /parser-runs/{parser_run_id}`；
- Scope：`product.document.read`；
- 响应字段：`parser_run_id`、`document_id`、`version_id`、`run_status`（`QUEUED|RUNNING|COMPLETED|FAILED`）、`parser_version`（可空）、`started_at`、`finished_at`、`qc_summary`（可空）；
- 排除字段：`requested_mpn`、`failed_stage`、`counts`、`run_dir`、`run_metadata`、原始 `error_message`、内部路径/主键/Parser commit/指纹、`updated_at`、`data_version`；
- 无请求体；不接受未定义 Query 参数；
- QC Warning 方案 A：`qc_summary` 的 `warnings` 固定返回 `[]`，不透传原始 warning 内容；`warning_count` 仅在来源可信且 warning 列表确认完整时返回统计值，否则返回 `null`；不新增 API 字段，不建立首期 warning code/message 白名单。

### 2.2 API-06：六类 Artifact 元数据

- 端点：`GET /parser-runs/{parser_run_id}/artifacts`；
- Scope：`product.artifact.read`；
- Query：`artifact_type`（六类精确匹配，可选）、`limit`（默认 20，范围 1–50）、`cursor`；
- 拒绝 `verify`、自定义排序及未定义参数（400 `INVALID_REQUEST`）；
- 公开字段仅限 11 个：`artifact_id`、`artifact_type`、`artifact_status`、`document_id`、`version_id`、`parser_run_id`（可空外部 opaque）、`file_size_bytes`、`media_type`、`schema_version`、`record_count`、`created_at`；
- 六类枚举：`SOURCE_PDF`、`DERIVED_PDF`、`PARSE_JSON`、`PARSE_PARQUET`、`QC_REPORT`、`RUN_MANIFEST`；
- 三值状态原值：`REGISTERED`、`NOT_PRODUCED_BY_STAGE_B1`、`NOT_PRODUCED`；
- 不公开 `file_sha256`、`manifest_role`、`file_id`、`original_filename`、`source_relpath`、`source_origin_path`、`storage_relpath`、`source_artifact_id`、`created_by`、内部 ORM/数据库主键、错误/存储细节、下载 URL 或文件内容；
- 无 `parser_run_id` 的版本级 Artifact 首期不纳入 API-06；
- Owner 附加约束：API-06 返回的每个 Artifact 必须具有非空 `parser_run_id`，且必须与请求的外部 Run ID 一致；版本级 `parser_run_id=null` Artifact 必须排除；
- 排序固定：`created_at ASC, artifact_type ASC, artifact_id ASC`。

### 2.3 Parser Run 历史列表

- 端点：`GET /document-versions/{version_id}/parser-runs`；
- Scope：`product.document.read`；
- 调用方：仅服务端身份已验证且列入 allowlist 的 Admin BFF；普通 BFF 返回 403(b)（无 challenge）；
- Query：`limit`（默认 20，范围 1–50）、`cursor`、可选 `run_status`（精确枚举）；
- 无 `total`，无其他过滤或排序；
- 列表项字段：`parser_run_id`、`version_id`、`run_status`、`parser_version`、`started_at`、`finished_at`、`qc_summary`；
- 排序固定：`started_at DESC NULLS LAST, parser_run_id DESC`；cursor 绑定排序版本和查询条件。

### 2.4 通用合同要求

- 普通 BFF 调用 API-05/API-06 仅当前有效版本：`version_id == current_version_id`、`version_state=VALID`、`is_archived=false`；普通 BFF 读取历史/归档版本返回 403(b)；
- Admin BFF 经身份验证与服务端 allowlist 可只读查看有权查看的保留历史（含 `ARCHIVED`），但仍须满足 `L6 + SYNCED + CONFIRMED-active` 三闸门及 active 产品-文档关联；不可见/已解绑文档不因 Admin 身份可见；历史查询不改变当前版本指针、不恢复旧版本；
- Parser Run 外部 ID：`pr_` + 32 位小写十六进制随机值（128-bit），仅服务端映射，唯一不可变，不复用内部 `ar-...`，大小写敏感，不接受别名或归一化；本地合成测试使用测试映射；
- 分页 envelope：`{"items":[],"page":{"limit":20,"has_more":false,"next_cursor":null}}`；cursor 不透明、不可构造，绑定端点、资源 ID、过滤条件及排序版本；非法/过期/不匹配返回 400 `INVALID_REQUEST`；
- 错误映射与 R03 对齐：400 `INVALID_REQUEST`；401 `MISSING_CREDENTIALS` / `INVALID_TOKEN`；403(a) `FORBIDDEN` + `insufficient_scope` challenge；403(b) `FORBIDDEN` 无 challenge；503 `DEPENDENCY_UNAVAILABLE`；504 `UPSTREAM_TIMEOUT`；404 `ROUTE_NOT_FOUND`；500 `INTERNAL_ERROR`；统一错误 envelope 含 `correlation_id`，`Cache-Control: private, no-store`；不通过空数组、计数、cursor 或错误详情泄露资源存在性；
- 审计仅记录必要访问审计（API 类型、Client Identity、目标外部资源 ID、结果、correlation_id），不记录文件内容、Token、Client Secret、内部路径或不必要完整元数据；不改变现有 S2 审计策略。

## 3. 拟实施方式与最小文件边界

拟以已验收 S2 提交 `5d7444646ca5a8b0efdbf0f9560aa6e4b0552117` 为父基线，在本地新建实施分支进行开发；不推送业务源仓库、不合并主分支。按阶段 A 报告的最小文件建议，拟仅新增以下 6 个文件，**不修改已验收 S2 既有文件**：

| 文件 | 类型 | 职责 |
|---|---|---|
| `admin/src/dsbit_admin/business_read/wo04_models.py` | 新增 | API-05、API-06、历史列表严格 DTO 与枚举白名单；不含 FastAPI；不直接序列化内部 ORM 行 |
| `admin/src/dsbit_admin/business_read/wo04_reader.py` | 新增 | 只读适配层：包装注入 store/reader，暴露产品/身份/关联/文档读取及 `get_parser_run`、`list_parser_runs`、`list_artifacts` 等只读方法；无写入、无数据库连接 |
| `admin/src/dsbit_admin/business_read/wo04_service.py` | 新增 | 复用 `ProductCatalogReadService` 的 settings/audit/cursor/visibility helper；实现 API-05、API-06、历史列表本地只读逻辑与可见性校验 |
| `admin/src/dsbit_admin/business_api_v1_local_wo04.py` | 新增 | 复用 S2 本地 app 工厂/认证/错误 envelope/cursor 解析 helper，注册 API-05、API-06、历史列表本地路由；不修改 `business_api_v1_local.py`，不挂载生产 `app.py` |
| `admin/tests/wo04_helpers.py` | 新增 | 合成数据 fixture：六类 Artifact、三种状态、Run 历史、当前/历史/归档版本、隐藏/解绑文档、异常关联、Admin/普通 BFF 合成 token |
| `admin/tests/business_read/test_wo04_local_api.py` | 新增 | HTTP 契约、字段白名单、分页/排序/过滤、权限与不可见资源、错误 envelope、`correlation_id`、只读边界及 API-01～04 回归 smoke |

明确不修改：`admin/src/dsbit_admin/app.py`、认证核心、v4 API、已验收的 `business_api_v1_local.py` 现有 API-01～04 行为、`service.py` 及既有 DTO 行为、任何业务源仓库远端分支。若实施中确需追加 `store_reader.py` / `repository.py` 的只读代理方法，应先向 Owner 说明并取得明确同意，不自行扩大文件范围。

## 4. 测试与交付要求

1. API-05：合法摘要、字段白名单、排除字段、QC Warning 方案 A（`warnings=[]`、`warning_count` 可信完整时统计否则 `null`）、未知/隐藏/不可见资源、非法参数及 `correlation_id`、不泄露内部字段。
2. API-06：六类 Artifact、三值状态、11 字段白名单、`artifact_type` 过滤、分页/固定排序、cursor 边界、拒绝 `verify` 及未知参数、403(a)/403(b) 区分、不返回内容/下载/存储细节、版本级 `parser_run_id=null` Artifact 不纳入 API-06。
3. Parser Run 历史列表：仅已验证且 allowlist Admin BFF 可访问、普通 BFF 403(b)、当前/历史/归档版本访问规则、三闸门与 active 关联、隐藏/解绑文档不泄露、`run_status` 过滤、固定排序、分页/cursor 绑定、查询前后存储快照一致。
4. 回归与工程验证：API-01～04 原有测试、`tests/business_read` 回归、完整非 PostgreSQL 测试套件、`compileall`；保留原始日志与退出码。
5. 测试数据与运行时边界：仅本地合成数据与本地合成 token/verifier；不连接真实 PostgreSQL、不发起网络请求、不读取真实文件系统 Artifact 内容、不使用真实认证配置；不得将本地合成结果表述为真实数据库或生产集成结果。
6. 完成后交付：实施摘要、合同映射、测试报告及原始日志、只读/认证边界报告、披露与未关闭事项、SHA-256 清单及审核包；完成后状态为 `COMPLETED_PENDING_OWNER_REVIEW`，不得自行登记 Owner 验收结论。

## 5. 明确不授权事项

本次申请不包含、未获授权且不得实施：

- 真实 PostgreSQL 连接、数据库结构/数据修改、迁移、角色/ACL/`pg_hba.conf` 或只读角色变更；
- OAuth/Keycloak、JWKS、Issuer、Audience、真实 Scope、生产 Allowlist 或真实认证配置修改；
- 真实 Ds Bit Business API 联调、真实 Artifact 存储/文件系统访问、网络请求或运行时验证；
- API-05、API-06、Parser Run 历史列表以外的接口实现，或修改已冻结的 R03 API-01～04 合同与已验收行为；
- S1-C-B / S1-C-C / S1-C-D、S3～S5、正式参数发布、候选数据或业务写入能力；
- 业务源码仓库远程 Push/Merge、生产或预生产配置修改、部署、发布。

## 6. 请求 Owner 决定

请 Owner 明确是否批准本阶段 B 最小本地实施授权申请：

- **批准**：授权阶段 B 仅在本地实现 API-05、API-06、Parser Run 历史列表，使用合成数据、复用 S2 结构并编写必要自动化测试；不自动包含第 5 节任何排除项；
- **不批准 / 调整范围**：阶段 B 保持 `NOT_GRANTED`，不进行实施。

在 Owner 明确批准前，本申请状态为 `REQUESTED_PENDING_OWNER_APPROVAL`，阶段 B 保持 `NOT_GRANTED`，Agent 不修改业务源码、不新增测试、不连接数据库、不执行任何真实环境操作。

## 7. Owner 决定与实施边界记录（2026-12-31）

Owner 已正式回复 `OWNER_GRANTED`，批准 WO-04 阶段 B 最小本地实施，授权范围为 API-05、API-06、Parser Run 历史列表，仅使用本地合成数据、DTO、只读查询、分页、权限、错误处理及必要自动化测试。Owner 同时明确以下实施约束：

1. 以已验收 S2 提交 `5d7444646ca5a8b0efdbf0f9560aa6e4b0552117` 为基线；
2. 原则上仅新增申请列明的 6 个文件，不修改已验收 S2 既有文件；
3. API-06 返回的每个 Artifact 必须具有非空 `parser_run_id`，且与请求的外部 Run ID 一致；版本级 `parser_run_id=null` Artifact 必须排除；
4. 如必须修改已有文件或新增第 7 个文件，暂停并提交原因，等待 Owner 单独确认；
5. 完成后交付测试原始日志、合同映射、边界披露及 SHA-256 清单，状态为 `COMPLETED_PENDING_OWNER_REVIEW`，不自行登记 Owner 验收；
6. 真实 PostgreSQL/ACL/Role、OAuth/Keycloak、真实 API 联调、业务源仓库 Push/Merge、部署继续保持 `NOT_GRANTED`。

本次本地实施已按上述范围完成，交付材料见 `WO04_STAGE_B_...` 交付包；不改变阶段 A 已验收记录和既有 S1/S2 验收结果。
