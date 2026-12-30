# 03 — Business API 资源模型及接口合同草案

| 字段 | 内容 |
|---|---|
| 工单 | `WO-MORRISHK-DSBIT-INTEGRATION-CONTRACT-SECURITY-01` |
| 文件 | `03-business-api-contract-draft.md` |
| 日期 | 2026-12-30 |
| 合同状态 | **CANDIDATE_DRAFT_NOT_FROZEN / NOT_APPROVED**；不是现行合同变更，不修改 `product.read` v4 |
| 基线提交 | Ds Bit API/Admin `a97fda181a38a502976a3ec544e56c78bbaff1d2`；Handoff-01 `2cda0c6f7b4307488c0cc4e486e29b5881f19694`；Morrishk rev1 `0146cee49adb88cf6cff203b5e8629358ea079a5` |

> 本文件所有新增端点、字段、Scope、错误码、缓存与版本策略均为 `DESIGN_PROPOSAL`（部分依赖 `OWNER_DECISION_REQUIRED`），不是已实现接口，也不得描述为已冻结合同。

## 1. 现有基线：唯一已冻结合同接口（`VERIFIED_FACT`）

### 1.1 `GET /product/read/{document_id}`（v4）

- **状态**：`CONTRACT_FROZEN`，实现于 `src/icpdf/api/handlers.py`、`models.py`、`auth.py`、`postgres_repository.py` @ `a97fda1`；本工单不修改。
- **认证**：`Authorization: Bearer <JWT>`；要求 scope `product.read`；Issuer/Audience/JWKS 约束见 04。
- **路径参数**：`document_id`（1–128 字符）。
- **响应 200**：严格 8 字段，`extra=forbid`／输出边界再校验：
  - `uid: string|null`
  - `pbk1: string|null`
  - `brand: string`
  - `mpn: string`
  - `identity_status: {brand_status, mpn_status}`
  - `document_id: string`
  - `document_version: string|null`（字段必须存在，可为 null）
  - `normalizer_version: string`
- **约束**：`uid/pbk1` 仅在两个身份维度均 `CONFIRMED` 时非空；不含 `lifecycle_status`、分类、路径、Evidence、正式参数。
- **错误 400/401/403**：`{"error":{"code","message","correlation_id"}}`；`code` 严格限于 `FORBIDDEN` / `MISSING_CREDENTIALS` / `INVALID_TOKEN` / `INVALID_REQUEST`。403(b) 资源不存在/不可见采用 D-28 隐藏存在性并**无** `WWW-Authenticate`；403(a) scope 不足带 `insufficient_scope`。
- **500**：当前为 EMPTY body，且文档明确**未定义为合同响应**（`handlers.py` 注释第 50–61 行）；本设计不得把空 body 伪装成 v1 错误合同。
- **数据域**：独立 `product_read` schema，不是 `dsbit_admin`；与 Admin 无桥接；没有列表、搜索、版本、解析、产物、Evidence、正式参数接口。
- **源码/测试证据**：`src/icpdf/api/models.py`（`ProductReadResponse`、`ErrorDetail` 注释）、`handlers.py` 路由与认证/错误处理注释、`migrations/001_product_read_schema.sql`。

### 1.2 当前没有的能力（`VERIFIED_FACT`）

- 无对外 OAuth token 签发端点（`client_secret_basic` 属于外部授权服务器/Keycloak 约定，不是 Business API 自身路由）。
- 无 `products` 列表/搜索、产品详情、产品文档、版本、Parser Run、Artifact、QC、Candidate、Evidence、Review、Formal Parameter 读取端点。
- 无对外写端点、无产品/文档 Redis 或 HTTP 缓存合同、无 429/503/504 统一合同错误语义。
- Admin 内部 `/api/business-api/product-read/{document_id}` 与 `/search-preview` 是 Admin 本地预览端点，不是外部 Business API（`admin/src/dsbit_admin/app.py` @ `a97fda1`）。

## 2. 新合同草案的通用约定（`DESIGN_PROPOSAL`）

### 2.1 版本与路径

- 新端点为本设计提议的 **Business API v1 candidate**；与现有 v4 `GET /product/read/{document_id}` 并存，不改动 v4 路径、字段、错误码或 Scope 语义。
- 新端点路径按资源划分为 `/products...`、`/documents...`、`/parser-runs...`；所有路径均无内部存储路径含义。
- 新 v1 错误模型独立于 v4 四码封闭集合；未来冻结时须建立独立合同文件/测试，不得向 v4 `ErrorDetail` 增加 code。
- 兼容性：v1 内新增可选响应字段视为向后兼容（客户端必须忽略未知字段）；删除字段、改类型、改含义、改认证/Scope 必须升主版本或新路径前缀，并重新冻结合同。

### 2.2 认证与请求约定

- 所有端点使用 `Authorization: Bearer <JWT>`；业务调用方在 Keycloak token endpoint 使用 `client_secret_basic` 获取短期 access token；**不得把 client secret 发到 Business API**。
- 请求无 body；GET 之外的写方法不属于首期。未声明 query 参数 -> 400 `INVALID_REQUEST`；重复单值参数 -> 400 `INVALID_REQUEST`。
- ID 参数一律按 opaque string 处理，长度 1–128，必须 URL 编码；不得从 ID 解析类型/路径。成功响应和错误响应均不返回内部路径、SQL、堆栈、子进程参数、token 或 Header。
- 时间使用 RFC 3339 UTC（`Z`）；SHA-256 为 64 位小写 hex；`null` 必须显式返回（不用缺字段表示 null），除非字段定义为可选省略。

### 2.3 分页、过滤与排序

- 列表统一返回：
  ```json
  {"items": [], "page": {"limit": 20, "has_more": false, "next_cursor": null}}
  ```
- `limit` 默认 20、范围 1–50；`cursor` 为服务端生成的 opaque URL-safe 字符串；cursor 绑定排序与过滤条件，参数被改动或不合法 -> 400 `INVALID_REQUEST`；不返回 total（避免昂贵 count 与跨页不一致）。
- 默认只返回当前调用方可见、未撤回/未删除、符合数据域白名单的记录；跨产品/跨文档不存在或不可见统一按 D-28 隐藏存在性（具体状态码见 07 与 D-14）。
- 排序稳定且唯一（以资源 ID 打破并列）：产品按 `product_business_key ASC`；文档按 `relation_role`（PRIMARY 优先）+ `linked_at DESC` + `document_id ASC`；版本按 `is_current DESC` + `registered_at DESC` + `version_id DESC`；Run/Artifact 按创建时间/ID 排序。

### 2.4 统一错误结构（仅 v1 新端点）

```json
{"error": {"code": "INVALID_REQUEST", "message": "Request parameter is invalid", "correlation_id": "uuid4"}}
```

- 状态码/业务码全集、可重试性、脱敏规则见 `07-error-cache-consistency-model.md`。
- 成功 200 响应为裸资源对象/列表对象（与 v4 的裸对象风格一致），不包 `data` 层；错误才包 `error`。
- 401/403 的 `WWW-Authenticate` 与 v4 保持同类语义：认证缺失/非法返回 401；scope 不足返回 403(a) + `insufficient_scope`；资源不存在/不可见返回 403(b) 无 challenge（推荐沿用 D-28，D-14）。

### 2.5 缓存与数据版本

- 所有 v1 响应建议 `Cache-Control: private, no-store`（至少对授权相关与正式参数/审核状态）；若后续引入 HTTP 缓存，仅允许服务端/网关短缓存并遵守 07 的 TTL 与失效规则。
- 可变资源建议带 `data_version`（不透明字符串，如 `product:{row_version}`/`run:{updated_at}:{status}`），并要求客户端/中间缓存只以 `data_version` 校验新鲜度；详见 07。

## 3. 资源评估矩阵与首期范围

| 资源 | 现有能力（事实） | 首期建议 | 端点草案 | 建议 Scope | 说明 |
|---|---|---|---|---|---|
| Product | v4 单文档读取仅给身份快照；无列表/详情 | **纳入首期** | API-01 `/products`；API-02 `/products/{product_business_key}` | `product.catalog.read`（新） | 需先冻结 D-02 外部键与 D-03 桥接 |
| Document | 无外部接口 | **纳入首期** | API-03 `/products/{product_business_key}/documents` | `product.document.read`（新） | 只返回关联文档摘要，不接受写操作 |
| Document Version | 无外部接口 | **纳入首期** | API-04 `/documents/{document_id}/versions` | `product.document.read`（继承） | 当前版本/历史版本只读；历史可见性 D-13 |
| Parser Run | 无外部接口 | **纳入首期（WO-04 交付依赖）** | API-05 `/parser-runs/{parser_run_id}` | `product.document.read` | 仅摘要，不暴露内部命令/路径/错误栈 |
| Artifact | 无外部接口 | **纳入首期但只开放元数据** | API-06 `/parser-runs/{parser_run_id}/artifacts` | `product.artifact.read`（新） | 内容读取不在首期（D-09） |
| QC | 仅内部字段/文件 | **摘要随 API-05**；详细报告为 Artifact content | API-05 内 `qc_summary`；不单独建端点 | `product.document.read` | `PASS_WITH_WARNINGS` 原样保留；详细报告暂不开放 |
| Candidate | 仅内部 JSON/审核目标 | **首期不开放** | 未来候选摘要（未冻结，见 §4.8） | `product.candidate.read`（未来候选） | 避免与 Candidate/Formal 混淆；D-11 |
| Evidence | 仅内部 JSON/Manifest | **首期不开放** | 未来（未冻结） | `evidence.read`（独立，未授权） | 工单明确首期不引入 |
| Review | 仅 Admin 内部审核记录 | **首期不开放** | 未来摘要（未冻结） | `product.review.read`（未来候选） | 审核人/备注/快照可能敏感；D-11 |
| Formal Parameter | **不存在模型/表/API** | **首期不开放** | 未来只读已发布（未冻结） | `product.formal.read`（未来候选） | 依赖 D-12 与另行正式参数工单 |
| Artifact Content | 无 | **首期不开放** | 未来内容下载（未冻结） | `product.artifact.content.read`（未来独立） | 必须与 metadata 权限分离；D-09 |

## 4. 首期拟议 API 合同

### 4.0 API-00（现有，保留不改）`GET /product/read/{document_id}`

- 见 §1.1；**不纳入新 v1 Scope/错误码改造范围**。本报告仅声明其现状与冻结边界。

---

### 4.1 API-01 `GET /products`

- **状态**：`DESIGN_PROPOSAL`，尚未实现、未冻结；依赖 D-02/D-03/D-06/D-07。
- **Method / Path**：`GET /products`
- **Scope**：`product.catalog.read`（新 Scope，不能假定现有 `product.read` 自动扩展；理由见 04）
- **Path 参数**：无。
- **Query 参数**：
  - `mpn`（可选，1–128）：对产品规范身份 MPN 的精确匹配（首期不做模糊/全文搜索；匹配前是否归一化由实现按既有 normalizer 版本记录在响应 `normalizer_version`；避免跨 normalizer 静默混用）。
  - `brand`（可选，1–128）：对规范品牌精确匹配。
  - `limit`（可选，默认 20，1–50）。
  - `cursor`（可选，opaque）。
- **Request Schema**：无 body；未声明参数/重复单值 -> 400。
- **Response 200**：
  ```json
  {
    "items": [
      {
        "product_business_key": "prd_...",
        "product_label": "Synthetic product label",
        "description": null,
        "brand": "SYN-ABC",
        "mpn": "SYN-ABC-123",
        "normalizer_version": "p2-v1",
        "identity_status": {
          "brand_status": "CONFIRMED",
          "mpn_status": "CONFIRMED"
        },
        "document_count": 2,
        "current_primary_document_id": "doc_...",
        "updated_at": "2026-12-30T08:00:00Z",
        "data_version": "pv:3"
      }
    ],
    "page": {"limit": 20, "has_more": false, "next_cursor": null}
  }
  ```
  - 字段为建议白名单；`identity_status` 无身份时为 `null`（不伪造 CONFIRMED）；`normalizer_version` 无身份时为 `null`；`document_count` 为可见文档数，不含 inaccessible 计数泄露。
  - 列表只返回当前调用方可读且未被撤销/隐藏的产品；不得返回内部 `product_id`、SQL/存储路径、Morrishk 商业字段。
- **分页语义**：cursor 分页，无 total；`limit`/`cursor` 不合法 -> 400 `INVALID_REQUEST`；翻转/篡改 cursor -> 400。
- **过滤条件**：`mpn`、`brand` 可组合 AND；首期无分类/生命周期过滤（分类未冻结，见 01）。
- **资源不存在语义**：集合查询始终 200（可空 items）；无匹配不构成错误；不暴露隐藏产品是否存在。
- **无权访问语义**：缺 token/无效 -> 401；缺 `product.catalog.read` -> 403(a) `insufficient_scope`。
- **依赖不可用语义**：桥接/只读投影/DB 不可用 -> 503 `DEPENDENCY_UNAVAILABLE`（不含内部原因）；超时 -> 503/504（见 07）。
- **数据版本及缓存语义**：响应 `Cache-Control: private, no-store`；如客户端缓存，以 `data_version` 校验；不缓存空结果超过 30 秒（若未来启用服务端缓存）。
- **兼容性与版本策略**：v1 内只增可选响应字段；改变搜索匹配语义/移除字段/改 Scope 必须新主版本。

---

### 4.2 API-02 `GET /products/{product_business_key}`

- **状态**：`DESIGN_PROPOSAL`；依赖 D-02/D-03/D-06/D-07。
- **Method / Path**：`GET /products/{product_business_key}`
- **Scope**：`product.catalog.read`
- **Path 参数**：`product_business_key`（opaque，1–128；建议格式见 02；不得暴露内部 `PRD-` 主键）。
- **Query 参数**：无。
- **Request Schema**：无 body。
- **Response 200**：
  ```json
  {
    "product_business_key": "prd_...",
    "product_label": "Synthetic product label",
    "description": null,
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
- **分页语义**：不适用（单资源）。
- **过滤条件**：无。
- **资源不存在语义**：不存在/已隐藏/不可见统一 403(b) `FORBIDDEN` 无 challenge（推荐 D-28；如 Owner 选择 404 则见 D-14）；不得区分“存在但无权”。
- **无权访问语义**：401/403(a) 同上；越权产品（存在但调用方不可见）统一 403(b)。
- **依赖不可用语义**：503 `DEPENDENCY_UNAVAILABLE`；超时 504/503 不泄露内部路径。
- **数据版本及缓存语义**：`Cache-Control: private, no-store`；建议响应 `ETag` 可选（基于 `data_version`），仅当未来 Owner 同意缓存时启用；当前草案不要求实现 ETag。
- **兼容性与版本策略**：同 API-01；产品身份变更通过新的 `data_version` 表现，不得改变既有 `product_business_key`。

---

### 4.3 API-03 `GET /products/{product_business_key}/documents`

- **状态**：`DESIGN_PROPOSAL`；依赖 D-01/D-02/D-05/D-06/D-13。
- **Method / Path**：`GET /products/{product_business_key}/documents`
- **Scope**：`product.document.read`（新）
- **Path 参数**：`product_business_key`（opaque）。
- **Query 参数**：
  - `role`（可选，`PRIMARY|SUPPORTING`）；非法值 400。
  - `limit`（默认 20，1–50）；`cursor`（opaque）。
- **Request Schema**：无 body。
- **Response 200**：
  ```json
  {
    "items": [
      {
        "document_id": "doc_...",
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
  - `current_version` 可为 `null`（文档无当前有效版本/版本均撤回）；`qc_status` 保持原值，`PASS_WITH_WARNINGS` 不得改写为 `PASS`；`data_origin` 保留 Admin 原枚举（含 `TEST_FIXTURE_UNVERIFIED_PROVENANCE`），不得把合成/未验证标成 `REAL_BUSINESS_DATA`。
- **分页语义**：cursor 分页，过滤条件绑定 cursor；无 total。
- **过滤条件**：`role` 可选；只返回当前调用方可见的关联文档，不可见文档不计入 items 且不泄露总数。
- **资源不存在语义**：父产品不存在/不可见 -> 403(b) `FORBIDDEN`；父产品存在但无关联文档 -> 200 `items=[]`。
- **无权访问语义**：401/403(a)/403(b) 同上。
- **依赖不可用语义**：503 `DEPENDENCY_UNAVAILABLE`；若投影尚未同步（未来缓存场景）返回已提交一致快照或 503，不返回部分陈旧结果。
- **数据版本及缓存语义**：`Cache-Control: private, no-store`；每个 item/`current_version` 带稳定版本来源；建议列表响应含 `data_version`（由产品 link/版本/Run 最新更新时间组合），未来缓存只允许 ≤30 秒且按 `data_version` 失效。
- **兼容性与版本策略**：v1 内响应白名单可增添可选字段；移除 `current_version` 字段/改变可见性语义须主版本升级。

---

### 4.4 API-04 `GET /documents/{document_id}/versions`

- **状态**：`DESIGN_PROPOSAL`；依赖 D-04/D-06/D-13。
- **Method / Path**：`GET /documents/{document_id}/versions`
- **Scope**：`product.document.read`（继承 Document 权限，见 04）
- **Path 参数**：`document_id`（opaque，1–128）。
- **Query 参数**：`limit`（默认 20，1–50）；`cursor`（opaque）；首期不提供按状态/时间过滤（保持最小合同；Owner D-13 若需历史可见性过滤再增）。
- **Request Schema**：无 body。
- **Response 200**：
  ```json
  {
    "items": [
      {
        "version_id": "VER-...",
        "document_version": "v1",
        "is_current": true,
        "version_state": "VALID",
        "file_sha256": "e0a682d1...",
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
  - `file_sha256` 是完整性元数据，不含 `source_file`、`source_origin_path`、`source_relpath` 等路径字段；`is_current` 按 `documents.current_version_id` 计算；历史版本可见性遵循 D-13。
- **分页语义**：cursor 分页；无 total。
- **过滤条件**：首期无额外过滤；可见性由文档读取权限与 D-13 决定。
- **资源不存在语义**：文档不存在/不可见 -> 403(b) `FORBIDDEN`（不区分存在性）；无版本 -> 200 `items=[]`（理论上不存在，但按空集合处理）。
- **无权访问语义**：401/403(a)/403(b)。
- **依赖不可用语义**：503 `DEPENDENCY_UNAVAILABLE`。
- **数据版本及缓存语义**：版本记录不可变；`version_state/parse_status/qc_status/current_parser_run_id` 随解析/状态变化；响应 `no-store`，若客户端缓存历史版本记录可按 `version_id+updated_at` 短缓存，当前状态不得陈列为最新。
- **兼容性与版本策略**：同 v1 规则；`version_id` 一旦发布不可复用/不可改。

---

### 4.5 API-05 `GET /parser-runs/{parser_run_id}`

- **状态**：`DESIGN_PROPOSAL`；依赖 WO-04 实现与 D-06，当前仅 Admin 内部有 Run 记录。
- **Method / Path**：`GET /parser-runs/{parser_run_id}`
- **Scope**：`product.document.read`
- **Path 参数**：`parser_run_id`（opaque；当前格式 `ar-YYYYMMDDTHHMMSS-8hex`）。
- **Query 参数**：无。
- **Request Schema**：无 body。
- **Response 200**：
  ```json
  {
    "parser_run_id": "ar-20261228T065201-18149555",
    "document_id": "doc_...",
    "version_id": "VER-...",
    "run_status": "COMPLETED",
    "failed_stage": null,
    "qc_summary": {
      "status": "PASS_WITH_WARNINGS",
      "warning_count": 2,
      "warnings": [
        {"code": "ROW_GROUP_SKIPPED", "message": "p001-t01/p001-t01-r01 skipped: no_numeric_value_role_candidate"}
      ]
    },
    "counts": {
      "page_count": 4,
      "table_count": 2,
      "candidate_count": 16,
      "evidence_count": 16,
      "quarantined_parameter_count": 3,
      "formal_parameter_count": 0
    },
    "parser_version": "stage-b1-...",
    "requested_mpn": "SYN-ABC-123",
    "started_at": "2026-12-28T06:52:01Z",
    "finished_at": "2026-12-28T06:55:00Z",
    "updated_at": "2026-12-28T06:55:00Z",
    "data_version": "run:COMPLETED:2026-12-28T06:55:00Z"
  }
  ```
  - `qc_summary.warnings` 必须保留原 warning 的数量与语义；若原始 warning 文本含路径/敏感信息，服务端必须脱敏后输出（原始报告仅作为受控 Artifact 内容，不在首期开放）；不得把 `PASS_WITH_WARNINGS` 改成 `PASS`。
  - `formal_parameter_count` 当前样本为 0；它是事实计数，不代表可发布/已验证数量。
  - `counts` 缺失值用 `null`（不要用 0 冒充未计算）；`failed_stage` 只返回当前枚举（raw/parse/domain/evidence/eval/parquet/duckdb），`error_code` 可返回稳定安全码；**不返回** `run_dir`、`run_manifest_relpath`、`parse_result_relpath`、`qc_report_relpath`、`error_message` 原始文本、子进程参数或堆栈。
- **分页语义**：单资源不适用。
- **过滤条件**：无。
- **资源不存在语义**：Run 不存在/不可见 -> 403(b) `FORBIDDEN`。
- **无权访问语义**：401/403(a)/403(b)。
- **依赖不可用语义**：503 `DEPENDENCY_UNAVAILABLE`；若 Run 状态更新延迟，按存储状态返回并带 `updated_at`，不自行推测完成。
- **数据版本及缓存语义**：状态可能从 QUEUED→RUNNING→COMPLETED/FAILED 变化；客户端轮询建议 ≥2 秒间隔、终态后停止；不得长期缓存活跃 Run；`no-store`。
- **兼容性与版本策略**：v1 内新增可选字段允许；`run_status` 枚举若扩展须主版本升级；历史 Run 状态语义不可重写（失败 Run 不改成成功）。

---

### 4.6 API-06 `GET /parser-runs/{parser_run_id}/artifacts`

- **状态**：`DESIGN_PROPOSAL`；依赖 WO-04 及 D-09；六类实现现状见 05。
- **Method / Path**：`GET /parser-runs/{parser_run_id}/artifacts`
- **Scope**：`product.artifact.read`（新；与 Artifact Content 权限分离）
- **Path 参数**：`parser_run_id`（opaque）。
- **Query 参数**：
  - `artifact_type`（可选，枚举六类之一，重复多值暂不支持；非法值 400）。
  - `verify`（可选布尔，默认 `false`）：`false` 时不得把登记元数据描述为“当前文件存在/哈希通过”；`true` 时服务端对返回的 `REGISTERED` 产物执行有界的存在性与 SHA-256 校验（不返回内容/路径），并在 `integrity.state` 返回校验结果；`NOT_PRODUCED` 永远 `NOT_APPLICABLE`。
  - `limit`（默认 20，1–50）；`cursor`（opaque）。
- **Request Schema**：无 body。
- **Response 200**：
  ```json
  {
    "items": [
      {
        "artifact_id": "ART-...",
        "artifact_type": "QC_REPORT",
        "artifact_status": "REGISTERED",
        "status_reason": null,
        "mime_type": "application/json",
        "size_bytes": 1234,
        "sha256": "49a0c982...",
        "created_at": "2026-12-28T06:55:00Z",
        "manifest_role": null,
        "schema_version": "eval-qc-v1",
        "record_count": null,
        "integrity": {
          "state": "NOT_CHECKED",
          "verified_at": null
        }
      },
      {
        "artifact_id": "ART-...",
        "artifact_type": "DERIVED_PDF",
        "artifact_status": "NOT_PRODUCED",
        "status_reason": "NOT_PRODUCED_BY_STAGE_B1",
        "mime_type": null,
        "size_bytes": null,
        "sha256": null,
        "created_at": "2026-12-28T06:55:00Z",
        "manifest_role": null,
        "schema_version": null,
        "record_count": null,
        "integrity": {"state": "NOT_APPLICABLE", "verified_at": null}
      }
    ],
    "page": {"limit": 20, "has_more": false, "next_cursor": null}
  }
  ```
  - `artifact_status` 对外统一为 `REGISTERED|NOT_PRODUCED`；内部 `NOT_PRODUCED_BY_STAGE_B1` 以 `status_reason` 保留来源，不伪造文件/哈希/大小。
  - `manifest_role` 仅 `RUN_MANIFEST` 使用：`ROOT`/`INTERNAL`（用于区分根 manifest 与 parser 内部 manifest；当前样本有 2 个 manifest）；其他类型 `null`。
  - `integrity.state` 取值：`NOT_CHECKED`（`verify=false` 时默认，不对文件现状作保证）、`VERIFIED`、`FILE_MISSING`、`HASH_MISMATCH`、`NOT_APPLICABLE`（`NOT_PRODUCED`）。`verify=true` 的结果也**不得**包含本地路径或原始异常文本；同时记录服务端安全审计并触发告警（不通过响应泄露内部布局）。
- **分页语义**：cursor 分页；无 total。`verify=true` 可能与分页/超时交互：建议对每页最多 50 个做有界验证并设置服务端总时限，超时返回 503/504（07），不返回半真半假的完整性结论。
- **过滤条件**：`artifact_type` 可选；仅返回属于该 Run 且调用方可见的 Artifact；不得通过过滤推断其他资产存在。
- **资源不存在语义**：Run 不存在/不可见 -> 403(b) `FORBIDDEN`；Run 存在但无 Artifact -> 200 `items=[]`（正常实现至少包含登记记录；空列表不伪造成功）。
- **无权访问语义**：401/403(a)/403(b)；仅有 `product.document.read` 无 `product.artifact.read` -> 403(a)。
- **依赖不可用语义**：只读投影/DB/存储校验不可用 -> 503 `DEPENDENCY_UNAVAILABLE`；`verify=true` 超时 -> 504 `UPSTREAM_TIMEOUT`（07）。
- **数据版本及缓存语义**：Artifact 元数据不可变（除校验状态补充/审计），`no-store`；`verify=true` 不得缓存在共享缓存。
- **兼容性与版本策略**：v1 内可增加可选字段；若增加 Artifact Content 端点必须为独立路径/Scope 与新合同版本，不能把内容塞入本响应。

---

### 4.7 暂不纳入首期的未来端点（仅评估，`NOT_IN_CONTRACT`）

以下端点**不是**本工单拟议首期合同，不得据此实施；列出仅为资源覆盖评估与 09 后续拆分：

| 未来候选 | 资源 | 可能 Scope（均未授权/未冻结） | 说明/依赖 |
|---|---|---|---|
| `GET /parser-runs/{parser_run_id}/candidates` | Candidate 摘要 | `product.candidate.read`（候选，未授权） | 尚无独立 Candidate 模型/对外接口；D-11；不得自动带出 Evidence |
| `GET /parser-runs/{parser_run_id}/evidence` | Evidence | `evidence.read`（独立，本工单 NOT_GRANTED） | 工单明确首期不引入；需独立安全/数据最小化设计；D-10 |
| `GET /parser-runs/{parser_run_id}/reviews` | Review 摘要 | `product.review.read`（候选，未授权） | 审核人、审核备注、快照需最小化；R3/R4 职责与 D-11/D-12 |
| `GET /products/{product_business_key}/formal-parameters` | 正式参数（仅已发布） | `product.formal.read`（候选，未授权） | 当前无 Formal Parameter 模型/表/API；D-12；须独立正式参数工单 |
| `GET /parser-runs/{parser_run_id}/artifacts/{artifact_id}/content` | Artifact 内容 | `product.artifact.content.read`（候选，未授权） | 与 metadata 权限分离；必须重新校验文件存在/哈希并防路径泄露；D-09；首期不开放 |

- 对上述资源，首期可以只通过 01/02 内部数据模型（仅授权 Admin）与后续设计评估，不得在 Morrishk 侧用本地上传/直连/复制的 Mock 数据冒充已集成。

## 5. 首期最小集合与遗留边界

- **首期拟议最小读取集合**：API-01、API-02、API-03、API-04、API-05、API-06 共 6 个只读端点；无写端点、无内容下载、无 Evidence、无 Review/Formal 外部接口。
- **不构成已批准实现**：这 6 个端点均依赖 D-03 数据桥接与 D-04/D-05/D-02 标识/关联规则先获 Owner 批准；若 Owner 选择更小的首期（例如仅 API-01～04，API-05/06 延后到 WO-04），按 `09` 的依赖拆分执行。
- **对 v4 的严格兼容性**：不得向 v4 响应增加字段、扩充错误码或改变 `product.read` 作用域；新 v1 Scope 与 v4 Scope 的授权矩阵见 `04-oauth-scope-security-matrix.md`。
- **所有 source 引用**：`admin/src/dsbit_admin/models.py`（`DocumentRecord.data_origin`、`DocumentVersion`、`ParserRunRecord`、`DocumentArtifact` 字段）@ `a97fda1`；`src/icpdf/api/{models.py,handlers.py,postgres_repository.py}` 及 `migrations/001_product_read_schema.sql` @ `a97fda1`；样本 manifest 23/23、2 条 manifest、`DERIVED_PDF NOT_PRODUCED`、`PASS_WITH_WARNINGS` 2 warnings 见 Handoff-01 03/05 @ `2cda0c6`。

> 本文件为合同草案，不冻结 API 合同；任何字段/路径/Scope 的最终确定必须经 Owner 审议与独立合同冻结流程。