# WO-03 输入基线与 API-01～04 合同草案

| 字段 | 内容 |
|---|---|
| 关联工单 | `WO-MORRISHK-DSBIT-INTEGRATION-CONTRACT-SECURITY-01`（WO-02 合同安全设计）→ `WO-03` 合同冻结准备 |
| 文件 | `WO03_INPUT_BASELINE_AND_API01-04_CONTRACT_DRAFT.md` |
| 日期 | 2026-12-30 |
| 文档状态 | **CONTRACT_DRAFT_FOR_FREEZE_REVIEW / NOT_FROZEN** |
| `WO-03` 状态 | **`PROPOSED_NOT_APPROVED`**（不得据此启动编码/数据库/Keycloak 变更） |
| API v1 合同冻结 | `NOT_GRANTED`（须完成评审并获 Owner 独立批准） |
| 数据库投影及迁移 | `NOT_GRANTED` |
| OAuth / Keycloak / Scope 配置 | `NOT_GRANTED` |
| 性质 | WO-03 输入基线 + API-01～04 合同草案；仅设计/评审材料，不修改任何系统 |

## 0. 已确认的 Owner 决策与澄清

### 0.1 D-01～D-08 状态（`OWNER_DECIDED`，2026-12-30）

| 决策 | 已确认内容（摘要） | 对本合同的要求 |
|---|---|---|
| D-01 | Morrishk / Ds Bit 分层数据所有权；显式映射；不自动覆盖、不双向同步 | API-01/02 只返回 Ds Bit 规范产品字段；不返回 Morrishk 价格/库存/分类/本地 Description 等商业字段；Description 按 C-01 移除 |
| D-02 | Ds Bit 生成不可变 opaque `product_business_key`；历史受控回填；不使用 `PartNumber` 派生；不暴露 `PRD-...`；不与 v4 `uid/pbk1` 混用；格式（推荐 `prd_`+26 Crockford Base32）在合同冻结时固定 | 路径/响应中 key 为 opaque；不得校验 MPN 派生规则；不得暴露内部 ID；合同冻结时确认具体格式 |
| D-03 | Ds Bit 内部受控只读投影（架构原则）；白名单字段、数据版本/刷新/一致性/审计；保留 v4 隔离；Morrishk 不直连 DB、不复制凭据；具体 Schema/物化/服务层查询留给后续实施设计 | 本合同定义投影输出契约与一致性要求，不规定实现技术；实现设计需 WO-03 另行比较/授权 |
| D-04 | Ds Bit Admin 生成新 Document ID（不可变 opaque）；历史 ID 保留；Version ID 沿用 Admin；`document_version` 仅显示标签；Parser 内部 ID 不对外 | API-03/04 的 `document_id`/`version_id` 均按 opaque string；`document_version` 是显示标签；不得要求固定新 ID 前缀（格式需合同冻结确认） |
| D-05 | Ds Bit Admin 独占 link/unlink；每产品最多一个有效 PRIMARY；可有多个 SUPPORTING；同文档可多产品引用但每次关联审计；Morrishk 只读；unlink 保留审计历史；需历史查询时增加可查询关联历史 | API-03 依赖权威 link；排序/主文档唯一；不提供 link/unlink 写接口；关联历史查询不在 WO-03 必须范围 |
| D-06 | 分阶段：WO-03 API-01～04；WO-04 API-05～06 并补历史 Run 列表；WO-03 不做解析历史查询；WO-04 定义按版本查询 Run 的分页/排序/状态过滤；首期无上传/解析触发/内容/Evidence/Formal | 本文件仅定义 API-01～04；明确不包含 API-05/06/历史 Run/写接口 |
| D-07 | 保留 v4 `product.read` 语义；新增 `product.catalog.read`/`product.document.read`/`product.artifact.read`；首期不授权 `evidence.read`/Artifact Content/Candidate/Review/Formal；Document Version 继承 Document；精确匹配无通配 | API-01/02 使用 `product.catalog.read`；API-03/04 使用 `product.document.read`；不涉 `product.artifact.read`（WO-04）；不得扩展 `product.read` |
| D-08 | 按环境与实际 BFF 调用用途隔离 OAuth Client；开发/测试/生产隔离；前台 BFF 与 Admin BFF 按实际权限需求不同 Client；浏览器不持 Secret；不共享其他系统 Client；Secret 服务端密钥管理/轮换；TTL 建议 ≤300s、实际以安全评审/Keycloak 为准；沿用 Q10d；前台 Client 是 BFF 服务端身份 | API 合同只要求 Bearer JWT + Scope；token 由 Morrishk BFF 服务端获取，`client_secret_basic` 仅用于 token endpoint；不对浏览器暴露 token/Secret；Client/Keycloak 修改另行授权 |

### 0.2 合同澄清（R01）

- **C-01（Description）**：`WO02_CLARIFICATION_R01.md` 已确认首期 API-01/02 **移除 `description`**；仅返回 Ds Bit `product_label` 及规范身份字段；Morrishk 本地 `Description` 独立由本地管理/展示并标明来源，不自动覆盖；未来如返回 Ds Bit 描述须使用 `dsbit_description` 或带来源含义字段并经评审。
- **C-02（QC warnings）**：原始 QC 文件原样保留、哈希可追溯、不修改；未来 API-05 对外仅返回批准 warning `code`、`warning_count` 和安全处理的展示信息（如 `display_message`），不返回路径/内部结构/诊断细节。本文件 API-01～04 不返回 QC 报告正文，仅可能返回 `qc_status` 事实字段。

### 0.3 尚未决定、影响合同冻结的事项

| 编号 | 待决问题 | 当前状态 | 对 WO-03 合同影响 |
|---|---|---|---|
| D-13 | 文档版本替换/撤回/失效状态、历史版本可见性、正式来源 pin 规则 | `OWNER_DECISION_REQUIRED` | 决定 API-03 `current_version` 可见性、API-04 历史版本返回范围与排序；**WO-03 合同冻结前必须明确** |
| D-14 | 资源不存在/越权存在性策略（D-28 403(b) 或 404 等）与 v1 错误码集合 | `OWNER_DECISION_REQUIRED` | 决定 API-01～04 的 403/404/错误 envelope 合同；**WO-03 合同冻结前必须明确** |
| D-02 格式确认 | `prd_`+26 Crockford Base32 是否作为最终冻结格式 | 设计选择已确认，格式待合同冻结固定 | 合同冻结文本需固定/声明 opaque 格式与最大长度 |
| D-15 | foundation-wt 与 rev1 基线策略 | `OWNER_DECISION_REQUIRED` | 不阻断合同冻结，但阻断 WO-03 编码/前台分支建立前需明确 |
| D-16 | 真实数据启用门禁与合成标识/开关策略 | `OWNER_DECISION_REQUIRED` | 不阻断合同冻结，但阻断真实 Provider/真实数据验收 |
| D-09～D-12 | Artifact Metadata/Content、Evidence、Candidate/Review、Formal 模型 | `OWNER_DECISION_REQUIRED`（后续阶段） | 不影响 API-01～04；Evidence/Formal 首期明确不开放 |

## 1. WO-03 输入基线

### 1.1 固定交付与仓库基线

| 对象 | 基线与状态 |
|---|---|
| WO-02 设计交付 | 审核分支 `review/20261230-wo-morrishk-dsbit-integration-contract-security-01`，提交 `522ea06f90c1decd580450058cfcbc8bd85f4bd3`；Owner `OWNER_ACCEPTED_WITH_DISCLOSURE`；`PASS_WITH_DISCLOSURE` |
| D-01～D-08 | `OWNER_DECIDED`（2026-12-30，见 `D01-D08_OWNER_DECISION_RECORD.md`） |
| Handoff-01 | 审核分支 `review/20261230-wo-morrishk-dsbit-integration-handoff-01`，提交 `2cda0c6f7b4307488c0cc4e486e29b5881f19694`；`OWNER_ACCEPTED_WITH_DISCLOSURE` |
| Ds Bit Admin / API | `E:\workspace\.scratch\dsbit-admin-03-dev` @ `a97fda181a38a502976a3ec544e56c78bbaff1d2`（`feat/wo-admin-parser-run-review-01`，clean；未改动） |
| Parser Stage B-1 | `E:\workspace\icpdf-extractor-stage-b1` @ `55852f126d50971c67c42f0c2613ae585217adfd`（clean；未改动） |
| Morrishk foundation | `E:\workspace\独立站\morrishk-site-foundation-wt` @ `058d4c3111a7a7820ddec56d02197d5f1cdfab78`（既有未提交/未跟踪项保留未动） |
| Morrishk rev1 | `E:\workspace\.scratch\morrishk-site-wo-product-query-rev1` @ `0146cee49adb88cf6cff203b5e8629358ea0795`（clean；与 foundation 分叉于 `fd25ab5`；未合并） |

### 1.2 已核验的现状约束（不可假设已实现）

- Business API 当前仅有 v4 `GET /product/read/{document_id}`（`product.read`，8 字段）；本草案的 API-01～04 均是**新增合同草案、尚未实现**（`NOT_IMPLEMENTED`）。
- `dsbit_admin` 与 `product_read` 无数据桥接；D-03 已确认采用内部受控只读投影原则，但投影实现、数据库变更尚未设计/授权（`NOT_GRANTED`）。
- `product_business_key` 当前 `NULL/UNFROZEN_NOT_GENERATED`；历史产品回填流程尚未设计/实施（`NOT_STARTED`）。
- Morrishk 真实 `DsBitProductProvider` 未实现；`DisabledDsBitProductProvider` 调用即抛异常、零 I/O；`PRODUCT_DATA_PROVIDER` 默认 `mock`、`DSBIT_PRODUCT_READ_ENABLED` 默认关闭、fail-closed，不自动回退 Mock（`VERIFIED_FACT` @ `0146cee`）。
- Morrishk 本地产品 `PartNumber`、`PdfId`、`hasPdf` 不得作为 Ds Bit 身份/文档关联键；真实关联需显式映射（D-01/D-02）。
- `product_documents` 现状存在 `PRIMARY/SUPPORTING`、`linked_by/reason/linked_at`，但“每产品最多一个 active PRIMARY”需在 WO-03 实施中加业务约束/校验（D-05；当前无对外证明已有严格唯一约束）。
- 正式参数当前为 0；无 Formal Parameter 模型/表/API；WO-03 不触碰正式参数。
- 运行态真实 DB/Keycloak/生产环境未连接核验（`NOT_VERIFIED`）。

### 1.3 WO-03 目标与非目标

**WO-03 目标（合同范围）**：在合同冻结与独立实施授权后，建立 Morrishk 经服务端 BFF 只读获取 Ds Bit 产品列表/详情、产品关联文档、文档版本的受控链路；形成产品—文档—版本读取闭环；不等待 PDF 解析流水线后续阶段。

**WO-03 明确不包含**：

- API-05/06（Parser Run 摘要、六类 Artifact 元数据）—— WO-04；
- 历史 Parser Run 查询/分页/排序/状态过滤 —— WO-04 设计；
- PDF 上传、解析触发/取消/重跑、Artifact Content 下载；
- Evidence、Candidate、Review、Formal Parameter 对外接口/发布；
- 修改 Morrishk 本地商业字段/Description 自动同步、双向同步、自动用 `PartNumber` 绑定；
- 修改数据库、Keycloak/Scope/Client/Secret/ACL、生产部署或真实数据启用（均须独立授权）。

## 2. 数据投影与读取契约（D-01～D-05 落地，不含实现选型）

> D-03 仅决定采用“Ds Bit 内部受控只读投影”架构原则。以下为投影必须满足的**输出/安全/一致性要求**；具体采用独立 Schema、物化投影、服务层查询或其他方案由 WO-03 实施设计阶段比较并获授权，不在本文件指定。

### 2.1 投影内容白名单（WO-03 API-01～04）

| 逻辑投影 | 允许字段 | 明确排除 |
|---|---|---|
| Product 读取投影 | `product_business_key`（外部 opaque 键）、`product_label`、`description`（**已按 C-01 排除，不进入首期响应**）、`brand`、`mpn`、`normalizer_version`、`identity_status`（`brand_status` / `mpn_status` 独立对象）、`document_count`、`current_primary_document_id`、`updated_at`、`data_version` | 内部 `product_id`、`PRD-...`、v4 `uid/pbk1` 混用、价格/库存/分类/本地 Description/本地媒体、Evidence/Candidate/Review/Formal、存储/运行路径 |
| Product-Document 关联投影 | `document_id`、`title`、`source_type`、`data_origin`、`synthetic_notice`、`relation_role`（`PRIMARY`/`SUPPORTING`）、`linked_at`、当前版本摘要（`version_id`、`document_version`、`is_current`、`version_state`、`parse_status`、`qc_status`、`current_parser_run_id`、`registered_at`、`updated_at`） | 关联内部主键/link 内部 ID/`reason` 文本（如未来需要展示需单独白名单）、文件路径、内部 manifest、QC 报告正文、Evidence |
| Document / Version 读取投影 | `document_id`、`title`、`source_type`、`data_origin`、`synthetic_notice`（如适用）、`version_id`、`document_version`、`is_current`、`version_state`、`file_sha256`、`parse_status`、`qc_status`、`current_parser_run_id`、`registered_at`、`updated_at` | `source_file`/`source_origin_path`/`source_relpath`/`storage_relpath`、`run_dir`、内部 parser run ID（除非当前 summary 引用 `current_parser_run_id` 为对外可接受 opaque ID——见 03 原合同；不得暴露 `<run_id>-parse`）、Evidence/Candidate/Review/Formal |

### 2.2 关联与版本不变量

1. 产品关联文档由 Ds Bit Admin `product_documents` 唯一权威；每产品最多 1 个有效 `PRIMARY`，可有多个 `SUPPORTING`；同一文档可被多产品引用，每次关联有审计记录；`unlink` 历史审计保留（可查询关联历史不在 WO-03 必须范围，后续需要时另增）。
2. `document_id` 新值由 Ds Bit Admin 生成并保持不可变 opaque；历史 ID 原值保留不重编；`version_id` 沿用 Admin 生成机制；`document_version` 仅显示标签；Parser 内部 ID 不作为 Business API 资源 ID 暴露。
3. `Product → Document → Version` 查询以权威关联/版本关系校验；不得仅凭路径 ID 读取无关产品/文档。
4. `description` 不进入 API-01/02；Morrishk 本地商业字段由 Morrishk 本地 API 提供，前台若组合展示须标明 Ds Bit 来源字段与本地字段，不静默合并。
5. `source_type`、`data_origin`、`synthetic_notice` 原样保留来源语义（如 `SYNTHETIC_TEST_DATA`/`TEST_FIXTURE_UNVERIFIED_PROVENANCE` 不得改写为 `REAL_BUSINESS_DATA`）；首期不启用真实数据（D-16 未决），任何合成/固定样本必须可识别。
6. 所有投影字段必须带数据版本/更新时间（`data_version`/`updated_at`），支持 D-03 的刷新、一致性说明与审计；`product_read` v4 数据域保持隔离，不强行合并。

### 2.3 可追溯性/审计要求

- 投影查询由 Ds Bit 控制；业务 API 服务端验证 token/Scope/可见性后才访问投影。
- 字段白名单固定；不得直接序列化内部 ORM/dataclass；不得返回内部路径/DB schema/异常消息。
- 查询/关键错误审计遵循 WO-02 04/07 规则；不记录 token/secret/请求体/参数值/路径；成功审计保持 fail-closed。
- 数据库投影实现、刷新机制、索引、性能、回滚与迁移需在 WO-03 实施设计阶段单独评审并获数据库变更授权。

## 3. API-01～04 合同通用约定

### 3.1 认证、授权与调用边界

- 所有端点：`Authorization: Bearer <JWT>`；调用方为 Morrishk 服务端 BFF（不是浏览器直接调用 Ds Bit）；`client_secret_basic` 仅在 OAuth token endpoint 使用，Secret 仅存服务端密钥管理（D-08）。
- Scope：API-01/02 `product.catalog.read`；API-03/04 `product.document.read`；均精确匹配、不支持通配；`product.read` 仅保留给 v4，绝不用于本端点（D-07）。
- 复用 Q10d 验证约束（RS256、issuer 精确、audience `dsbit-business-api`、JWKS 派生/缓存/冷却、未知 kid 受控刷新、3s 超时、禁重定向、`azp`/claims、fail-closed）；Client/Scope 配置变更另需授权（D-08）。
- 数据域隔离：Morrishk 不得直连 PostgreSQL、不得访问 Admin 文件/对象存储、不得复制 DB 凭据；BFF 不把 Ds Bit token/Secret/内部路径转发给浏览器。

### 3.2 请求/响应/分页/错误通用规则

- 无请求 body；未声明 query 参数/重复单值/非法枚举/坏 cursor -> 400 `INVALID_REQUEST`。
- 成功详情响应为裸资源对象；列表响应为 `{"items":[],"page":{"limit":20,"has_more":false,"next_cursor":null}}`；无 `total`；`limit` 默认 20、范围 1–50；cursor 为 opaque 且绑定过滤/排序；不合法 -> 400。
- 稳定排序：产品按 `product_business_key ASC`；文档按 `relation_role`（PRIMARY 优先）+ `linked_at DESC` + `document_id ASC`；版本按 `is_current DESC` + `registered_at DESC` + `version_id DESC`。
- 错误 envelope（v1 草案）：`{"error":{"code","message","correlation_id"}}`，安全固定 message，不带内部路径/SQL/堆栈/DB 名；401 缺凭证/无效 token；403 scope 不足按 v4 兼容挑战语义；`D-14` 决定资源不存在/无权是 403(b) 还是 404/其他，**在 D-14 决定前本合同不得冻结**（下文以 `[D-14 PROVISIONAL]` 标注推荐 D-28）。
- 缓存首期默认 `Cache-Control: private, no-store`、Mode R（直读受控投影）；如启用短缓存需按 WO-02 07 的调用方隔离/TTL/失效规则并获评审；不缓存 4xx/5xx 或隐藏/越权结果；缓存不得绕过授权。
- 时间 RFC 3339 UTC（`Z`）；SHA-256 64 位小写 hex；`null` 显式返回。
- v1 内只增可选响应字段；删字段/改类型/改认证/Scope 须新主版本。v4 `GET /product/read/{document_id}` 本合同不改动其字段/错误/Scope。

### 3.3 统一错误语义（适用于以下端点）

| 场景 | HTTP/业务码（v1 草案） | 重试/调用方处理 | 备注 |
|---|---|---|---|
| 参数格式/坏 cursor/未知 query | 400 `INVALID_REQUEST` | 不重试，修正请求 | — |
| 缺凭证 / 无效 token | 401 `MISSING_CREDENTIALS` / `INVALID_TOKEN` | 缺凭证获取 token；过期按策略刷新一次；签名/aud/iss 错误不重试 | 沿用 v4/04 |
| 缺 Scope | 403(a) `FORBIDDEN` + `insufficient_scope` | 不重试，按授权流程申请 Scope | 精确匹配 |
| 资源不存在/不可见/跨产品越权 | `[D-14 PROVISIONAL]` 403(b) `FORBIDDEN`（D-28 推荐，无 challenge）；若 D-14 选 404 则对应 `RESOURCE_NOT_FOUND`/`RESOURCE_NOT_VISIBLE` | 不重试；不枚举 | **D-14 待决**；全端点一致 |
| 依赖/投影/DB 不可用 | 503 `DEPENDENCY_UNAVAILABLE` | GET 有界退避重试；不降级 Mock/空列表/直连 DB | 不返内部原因 |
| 上游超时 | 504 `UPSTREAM_TIMEOUT`（或 Ds Bit 自身查询超时 503） | 有界重试；告警 | — |
| 未预期服务端错误 | 500 `INTERNAL_ERROR`（v1 通用，不含路径/堆栈） | 记录 correlation_id，GET 至多有限一次重试并上报 | v4 500 保持现状不变 |

## 4. API-01 `GET /products`（产品列表/查询）

| 项目 | 合同内容 |
|---|---|
| 状态 | `DESIGN_PROPOSAL / NOT_FROZEN`；WO-03 实施范围（D-06）；尚未实现 |
| Method / Path | `GET /products` |
| Scope | `product.catalog.read`（新 Scope，D-07） |
| Path 参数 | 无 |
| Query 参数 | `mpn`（可选，1–128，对规范身份 MPN 精确匹配；首期不做模糊/全文；匹配归一化语义需与 `normalizer_version` 记录一致，不跨 normalizer 静默混用）；`brand`（可选，1–128，精确匹配）；`limit`（可选默认 20，1–50）；`cursor`（可选 opaque） |
| Request Schema | 无 body；未知/重复 query -> 400 `INVALID_REQUEST` |
| Response 200 | 列表 envelope；`items[]` 字段（白名单）：`product_business_key`、`product_label`、`brand`、`mpn`、`normalizer_version`、`identity_status`（`brand_status`/`mpn_status`，无身份时为 `null`）、`document_count`（可见文档数）、`current_primary_document_id`（可空，最多一个有效 PRIMARY）、`updated_at`、`data_version`。**不含 `description`（C-01）**、内部 `product_id`、Morrishk 本地字段 |
| Example 200 | 见下方示例（注意：无 `description`） |
| 分页语义 | cursor 分页，无 total；`limit`/`cursor` 非法 400；filter 绑定 cursor |
| 过滤条件 | `mpn`、`brand` 可组合 AND；首期无分类/生命周期过滤（分类未冻结；生命周期无权威枚举） |
| 资源不存在语义 | 集合查询 200（可空 items）；无匹配不是错误；不泄露隐藏产品是否存在 |
| 无权访问语义 | 缺/无效 token 401；缺 `product.catalog.read` 403(a)（带 insufficient_scope） |
| 依赖不可用语义 | 投影/DB 不可用 503 `DEPENDENCY_UNAVAILABLE`；超时 503/504；不返回空列表冒充成功 |
| 数据版本及缓存语义 | `Cache-Control: private, no-store`；响应含 item `data_version`；默认 Mode R；如启用短缓存需按调用方隔离、≤30s、版本失效、安全撤回立即失效 |
| 兼容性与版本策略 | v1 内仅增可选字段；改搜索匹配/排序/Scope 需新主版本；旧 v4 不受影响 |

**API-01 200 示例**：

```json
{
  "items": [
    {
      "product_business_key": "prd_01J...",
      "product_label": "Synthetic product label",
      "brand": "SYN-ABC",
      "mpn": "SYN-ABC-123",
      "normalizer_version": "p2-v1",
      "identity_status": {"brand_status": "CONFIRMED", "mpn_status": "CONFIRMED"},
      "document_count": 2,
      "current_primary_document_id": "doc_...",
      "updated_at": "2026-12-30T08:00:00Z",
      "data_version": "pv:3"
    }
  ],
  "page": {"limit": 20, "has_more": false, "next_cursor": null}
}
```

> 注：`product_business_key` 示例仅示意 opaque key，具体格式（推荐 `prd_`+26 Crockford Base32）在合同冻结时固定；不得暴露 `PRD-...` 内部主键。

## 5. API-02 `GET /products/{product_business_key}`（产品详情）

| 项目 | 合同内容 |
|---|---|
| 状态 | `DESIGN_PROPOSAL / NOT_FROZEN`；WO-03 实施范围；尚未实现 |
| Method / Path | `GET /products/{product_business_key}` |
| Scope | `product.catalog.read` |
| Path 参数 | `product_business_key`（opaque，1–128；不得暴露内部 `PRD-...`；不得按 `PartNumber` 自动生成/匹配） |
| Query 参数 | 无 |
| Request Schema | 无 body |
| Response 200 | 与 API-01 item 同白名单字段（产品单资源）：`product_business_key`、`product_label`、`brand`、`mpn`、`normalizer_version`、`identity_status`（对象或 `null`）、`document_count`、`current_primary_document_id`、`updated_at`、`data_version`；**不含 `description`（C-01）**；不含内部 `product_id`、商业字段、路径 |
| 分页语义 | 不适用（单资源） |
| 过滤条件 | 无 |
| 资源不存在语义 | `[D-14 PROVISIONAL]` 不存在/隐藏/不可见统一 403(b) `FORBIDDEN` 无 challenge（推荐 D-28）；不得区分存在但无权；D-14 决定后按最终策略 |
| 无权访问语义 | 401/403(a) 同上；跨产品/不可见对象按 D-14 统一策略，不泄露存在性 |
| 依赖不可用语义 | 503 `DEPENDENCY_UNAVAILABLE`；超时 503/504；不返内部路径/DB 错误 |
| 数据版本及缓存语义 | `Cache-Control: private, no-store`；`data_version` 随产品身份/关联摘要变化；默认 Mode R；不缓存隐藏/不可见结果 |
| 兼容性与版本策略 | 同 API-01；产品身份/文档关联变化通过 `data_version` 表达，不变更已发布 `product_business_key` |

**API-02 200 示例**：

```json
{
  "product_business_key": "prd_01J...",
  "product_label": "Synthetic product label",
  "brand": "SYN-ABC",
  "mpn": "SYN-ABC-123",
  "normalizer_version": "p2-v1",
  "identity_status": {"brand_status": "CONFIRMED", "mpn_status": "CONFIRMED"},
  "document_count": 2,
  "current_primary_document_id": "doc_...",
  "updated_at": "2026-12-30T08:00:00Z",
  "data_version": "pv:3"
}
```

## 6. API-03 `GET /products/{product_business_key}/documents`（产品关联文档）

| 项目 | 合同内容 |
|---|---|
| 状态 | `DESIGN_PROPOSAL / NOT_FROZEN`；WO-03 实施范围；尚未实现 |
| Method / Path | `GET /products/{product_business_key}/documents` |
| Scope | `product.document.read`（D-07） |
| Path 参数 | `product_business_key`（opaque） |
| Query 参数 | `role`（可选，`PRIMARY`/`SUPPORTING`；非法值 400）；`limit`（默认 20，1–50）；`cursor`（opaque） |
| Request Schema | 无 body |
| Response 200 | 列表 envelope；`items[]` 字段：`document_id`（opaque）、`title`、`source_type`、`data_origin`、`synthetic_notice`（可空）、`relation_role`（PRIMARY/SUPPORTING）、`linked_at`、`current_version`（对象或 `null`：`version_id`、`document_version`、`is_current`、`version_state`、`parse_status`、`qc_status`、`current_parser_run_id`、`registered_at`、`updated_at`）。不返回路径/内部 locator/QC 正文/Evidence；`qc_status` 原样保留 `PASS_WITH_WARNINGS`。每产品最多一个有效 PRIMARY（D-05），该项排序优先；若历史数据存在多个 PRIMARY，WO-03 实施前须只读核查并在合同/迁移中处理，不得默默显示不确定主文档 |
| 分页语义 | cursor 分页；无 total；filter/排序与 cursor 绑定；不返回被过滤对象计数 |
| 过滤条件 | `role` 可选；只返回调用方可访问/可见的关联文档；不可见对象不计入 items 且不泄露总数 |
| 资源不存在语义 | 父产品不存在/不可见 `[D-14 PROVISIONAL]` 403(b) `FORBIDDEN`；父产品存在但无关联文档 -> 200 `items=[]` |
| 无权访问语义 | 401/403(a)；父/子对象级校验失败按 D-14 统一；不得通过 document_id 猜测跨产品数据 |
| 依赖不可用语义 | 503 `DEPENDENCY_UNAVAILABLE`；不返回部分陈旧/不一致关联；如投影未就绪返 503，不以 Mock 代替 |
| 数据版本及缓存语义 | `Cache-Control: private, no-store`；模式 R；如后续启用缓存需按调用方隔离 ≤30s，link/版本/当前状态变化即失效；不被缓存绕过大权限 |
| 兼容性与版本策略 | v1 内只增可选响应字段；改可见性/PRIMARY 语义/排序需主版本；历史版本可见性按 D-13 最终规则 |

**API-03 200 示例**：

```json
{
  "items": [
    {
      "document_id": "doc_01J...",
      "title": "Synthetic datasheet",
      "source_type": "DATASHEET_SYNTHETIC",
      "data_origin": "SYNTHETIC_TEST_DATA",
      "synthetic_notice": "SYNTHETIC_TEST_DATA",
      "relation_role": "PRIMARY",
      "linked_at": "2026-12-29T10:00:00Z",
      "current_version": {
        "version_id": "VER-...",
        "document_version": "v1",
        "is_current": true,
        "version_state": "VALID",
        "parse_status": "COMPLETED",
        "qc_status": "PASS_WITH_WARNINGS",
        "current_parser_run_id": "ar-20261228T065201-18149555",
        "registered_at": "2026-12-29T10:00:00Z",
        "updated_at": "2026-12-29T10:05:00Z"
      }
    }
  ],
  "page": {"limit": 20, "has_more": false, "next_cursor": null}
}
```

## 7. API-04 `GET /documents/{document_id}/versions`（文档版本列表）

| 项目 | 合同内容 |
|---|---|
| 状态 | `DESIGN_PROPOSAL / NOT_FROZEN`；WO-03 实施范围；尚未实现 |
| Method / Path | `GET /documents/{document_id}/versions` |
| Scope | `product.document.read`（Document Version 继承 Document 权限，D-07，不额外拆 Scope） |
| Path 参数 | `document_id`（opaque；Ds Bit Admin 生成的新 ID；历史 ID 保留；不得暴露 Parser 内部 ID） |
| Query 参数 | `limit`（默认 20，1–50）；`cursor`（opaque）；首期无状态/时间过滤（若 D-13 需要再增合同字段/参数） |
| Request Schema | 无 body |
| Response 200 | 列表 envelope；`items[]` 字段：`version_id`（Admin 不可变 opaque）、`document_version`（显示标签）、`is_current`、`version_state`、`file_sha256`（64 hex）、`parse_status`、`qc_status`、`current_parser_run_id`（可空）；`registered_at`、`updated_at`。**不返回** `source_file`/`source_origin_path`/`source_relpath`/`storage_relpath` 等路径；不返回 Evidence/Candidate/Review/Formal |
| 分页语义 | cursor 分页；无 total；排序 `is_current DESC, registered_at DESC, version_id DESC`；cursor 绑定过滤 |
| 过滤条件 | 首期无额外过滤；历史/非当前版本是否返回按 D-13 最终规则（建议默认前台只看当前有效版本，历史摘要后台按需只读且标 `is_current=false`/状态；**D-13 未定前不得冻结此可见性规则**） |
| 资源不存在语义 | 文档不存在/不可见 `[D-14 PROVISIONAL]` 403(b) `FORBIDDEN`；无版本 -> 200 `items=[]` |
| 无权访问语义 | 401/403(a)；跨文档对象级校验失败按 D-14；不得因知道 document_id 即可读 |
| 依赖不可用语义 | 503 `DEPENDENCY_UNAVAILABLE`；超时 503/504 |
| 数据版本及缓存语义 | `Cache-Control: private, no-store`；版本记录不可变，`version_state/parse_status/qc_status/current_parser_run_id` 可能变化；默认 Mode R；如缓存仅短 TTL 且授权/状态变化安全失效 |
| 兼容性与版本策略 | v1 内可增可选字段；移字段/改版本可见性/改 Scope 需主版本；`version_id` 不可复用、不可改 |

**API-04 200 示例**：

```json
{
  "items": [
    {
      "version_id": "VER-...",
      "document_version": "v1",
      "is_current": true,
      "version_state": "VALID",
      "file_sha256": "e0a682d1d883232fa2af8101c222b60e1dd1712100c692934abf72c4dba3d55e",
      "parse_status": "COMPLETED",
      "qc_status": "PASS_WITH_WARNINGS",
      "current_parser_run_id": "ar-20261228T065201-18149555",
      "registered_at": "2026-12-29T10:00:00Z",
      "updated_at": "2026-12-29T10:05:00Z"
    }
  ],
  "page": {"limit": 20, "has_more": false, "next_cursor": null}
}
```

## 8. WO-03 合同冻结前检查清单

在 Business API v1 合同冻结评审前，建议逐项确认：

1. **D-13 文档版本可见性/替换/撤回/失效与历史版本策略**明确（否则 API-03/04 可见性语义不可冻结）。
2. **D-14 资源不存在/越权策略与 v1 错误码封闭集合**明确（否则 403/404/错误 envelope 不可冻结）。
3. **D-02 外部 key 最终格式**（推荐 `prd_`+26 Crockford Base32）在冻结文本中固定，或明确合同只承诺 opaque string 及长度。
4. **C-01 `description` 移除**已在合同文本生效；API-01/02 不再出现通用 `description`；`product_label` 标注为 Ds Bit 规范产品标签；未来如需 `dsbit_description` 另增变更。
5. **C-02 QC warnings 两层语义**已在未来 WO-04 API-05 合同要求中登记（本文件不定义 API-05）。
6. **API-01～04 范围边界**确认：不包含 API-05/06、历史 Run 列表、写/上传/解析/内容/Evidence/Formal；历史 Run 列表由 WO-04 设计（D-06）。
7. **D-03 投影要求**：白名单字段、数据版本/刷新/一致性/审计、v4 隔离、不直连 DB；具体投影实现方案在 WO-03 实施设计比较，不在合同冻结前擅自指定或实施。
8. **D-05 关联约束**：每产品最多一个有效 PRIMARY；历史数据多 PRIMARY 只读核查计划；unlink 审计保留。
9. **D-07/D-08**：三个新 Scope 的精确名称/映射；Client 按环境/实际 BFF 用途隔离；Q10d 约束；Keycloak/Scope 修改仍需独立授权。
10. **合同冻结不等于实施授权**：WO-03 工单仍 `PROPOSED_NOT_APPROVED`；数据库投影、源码、OAuth/Keycloak、真实数据启用均须独立 Owner 授权；D-15 在编码/前台分支建立前明确；D-16 在真实 Provider/真实数据验收前明确。

## 9. 参考证据索引

- WO-02 已接受交付：审核提交 `522ea06f90c1decd580450058cfcbc8bd85f4bd3` 中 `DELIVERY/01`～`09`、`REVIEW_REQUEST.md`、哈希记录。
- 本包 `D01-D08_OWNER_DECISION_RECORD.md`、`WO02_CLARIFICATION_R01.md`。
- 源码基线：Ds Bit `a97fda1`（`admin/src/dsbit_admin/models.py`、`service.py`、`permissions.py`；`src/icpdf/api/{models.py,handlers.py,auth.py,jwt_verifier.py}`；`migrations/001_product_read_schema.sql`）；Morrishk foundation `058d4c3`；rev1 `0146cee`；Parser Stage B-1 `55852f1`。
- 样本 Run `ar-20261228T065201-18149555`：`PASS_WITH_WARNINGS` 2 warnings、`DERIVED_PDF NOT_PRODUCED`、`formal_parameter_count=0`（仅作事实引用；WO-03 不返回这些字段，除 API-03/04 可返回 `qc_status` 事实值）。

> 本文件仅为 WO-03 合同冻结准备草案，不是冻结合同，不批准 WO-03 实施，不授权数据库/Keycloak/Scope/源码变更；所有 API-01～04 均为未实现设计建议，须下一次独立审核与 Owner 明确决策后推进。