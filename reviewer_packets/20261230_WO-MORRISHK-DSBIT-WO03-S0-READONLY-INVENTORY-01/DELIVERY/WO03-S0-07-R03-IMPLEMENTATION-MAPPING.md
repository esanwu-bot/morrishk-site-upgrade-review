# WO03-S0-07 — R03 API-01～API-04 字段与实现映射

| 字段 | 内容 |
|---|---|
| 文档编号 | `WO03-S0-07-R03-IMPLEMENTATION-MAPPING.md` |
| 执行工单 | `WO-MORRISHK-DSBIT-WO03-S0`（只读技术盘点） |
| 授权状态 | `OWNER_AUTHORIZED_LIMITED_SCOPE`（仅 S0；不实施、不修改合同） |
| 冻结合同基线 | Business API v1 R03 @ `e84940b0b5b98c395b1302c3e30cc76e0cfc9c39` |
| 检查日期 | 2026-12-30（Asia/Shanghai） |
| 证据来源 | 冻结合同文件；Ds Bit Admin 模型/服务/本地实库只读；Business API v4 源码；Morrishk foundation/rev1 源码 |

## 1. 基线状态说明（重要披露）

- 本映射以 Owner 合同冻结记录 `CONTRACT_FREEZE_DECISION_RECORD.md`、S0 授权单及冻结合同包为准：合同提交 `e84940b0b5b98c395b1302c3e30cc76e0cfc9c39`，状态 `OWNER_FROZEN`，审核 `PASS`，生效日 2026-12-30。
- 披露：固定在上述不可变提交内的 `WO03_FINAL_CONTRACT_CANDIDATE_API01-04_R03.md` 正文头部/尾部仍保留提交当时的文字“FINAL_CONTRACT_CANDIDATE_FOR_OWNER_REVIEW / NOT_FROZEN”“不是冻结合同”。该文件字节未被修改；S0 不重新解释或改写合同条款，状态判定采用 Owner 合同冻结决策记录与本次授权单。后续送审材料应知晓此文本状态标记与外部冻结决定并存的披露事实。
- R03 合同验收矩阵仍 `NOT_EXECUTED`；API-01～API-04 实现状态均为 `NOT_IMPLEMENTED`。

## 2. 总体实现状态

| 合同能力 | 状态 | 证据 |
|---|---|---|
| API-01 `GET /products` | `NOT_IMPLEMENTED` | v4 仅有 `/product/read/{document_id}`（`handlers.py`）；无 `/products` 路由 |
| API-02 `GET /products/{product_business_key}` | `NOT_IMPLEMENTED` | 同上；无 PBK 路径校验/查询 |
| API-03 `GET /products/{product_business_key}/documents` | `NOT_IMPLEMENTED` | 同上；无关联文档列表 |
| API-04 `GET /documents/{document_id}/versions` | `NOT_IMPLEMENTED` | 同上；无版本列表/历史参数 |
| v4 `GET /product/read/{document_id}` | 已存在（冻结 v4） | `handlers.py:560`；`ProductReadResponse` 8 字段；`product.read` |
| `product.catalog.read` Scope | `NOT_CONFIGURED` / `NOT_VERIFIED` | 源码仅常量 `product.read`；Keycloak 不可达 |
| `product.document.read` Scope | `NOT_CONFIGURED` / `NOT_VERIFIED` | 同上 |
| F-03 Admin BFF 独立 Client/allowlist | `NOT_IMPLEMENTED` / `BLOCKED`（运行态未验证） | 无 allowlist/Client 用途逻辑；无实际 Client 清单 |
| 统一错误 envelope 含 500/503/504 | `PARTIAL` | 400/401/403 有；500 空 body；404 默认；503/504 无 |
| 分页/筛选/游标绑定 | `NOT_IMPLEMENTED` | 无列表路由 |
| 默认 Mode R/no-store | `NOT_IMPLEMENTED` | 无 v1 路由；现有 BFF 缓存策略不符合真实链路要求 |

## 3. 字段到现有数据源映射

状态图例：`SOURCE_EXISTS` = 字段/数据在现有模型或实表存在，但 v1 API 未实现；`DERIVED` = 可由现有表派生；`MISSING` = 无可靠来源/需实施；`CONFLICT` = 现有模型与 R03 语义冲突；`PROHIBITED` = 现有库有但 R03 禁止对外。

### 3.1 产品公共字段（API-01 item 与 API-02 详情，10 字段）

| R03 字段 | 合同要求 | 现有数据源 | 状态 | 缺口/实现说明 |
|---|---|---|---|---|
| `product_business_key` | `prd_` + 26 位大写 Crockford Base32（首字符 `0`–`7`）；产品级永久不变；不从 MPN/内部 ID 派生 | `dsbit_admin.product_identities.product_business_key`（可空，部分唯一索引存在；无生成/回填） | `MISSING` | 需 D-02 生成器、产品级不可变绑定、历史回填；禁止使用 v4 `uid/pbk1` |
| `product_label` | Ds Bit 规范产品标签；不接受通用 `description` | `dsbit_admin.products.product_label` | `SOURCE_EXISTS` | 直接投影；排除 `products.description` |
| `brand` | 规范身份品牌，精确匹配 | `product_identities.brand_raw` / `brand_norm` | `SOURCE_EXISTS` | 需明确返回 raw 还是规范值、与 normalizer 一致；空值处理需定义 |
| `mpn` | 规范身份 MPN，精确匹配；首期不模糊/全文 | `product_identities.mpn_raw` / `mpn_norm` | `SOURCE_EXISTS` | 需明确规范字段与 `normalizer_version` 绑定 |
| `normalizer_version` | 与身份归一化语义一致，不得跨版本静默混用 | `product_identities.normalizer_version`（可空） | `SOURCE_EXISTS`（可空） | 需非空规则；空值/历史数据策略待实施设计 |
| `identity_status` | 对象 `{brand_status, mpn_status}`；无身份时 `null` | `product_identities.identity_state` 单枚举六值 | `CONFLICT` | 无法直接映射为两独立维度；需显式映射规则或数据结构补强 |
| `document_count` | 可见文档数 | `product_documents` 按 product_id 计数 | `DERIVED` | 需按可见性/关联过滤；当前 links=0 |
| `current_primary_document_id` | 最多一个有效 PRIMARY 关联，可空 | `product_documents` where `relation_role='PRIMARY'` | `DERIVED`（约束缺失） | 无每产品唯一 PRIMARY 约束；多 PRIMARY 时不得任选，应治理/失败关闭 |
| `updated_at` | RFC 3339 UTC `Z` | `products.updated_at`（以及身份/关联/版本变更时间） | `SOURCE_EXISTS` | 需定义产品更新时间是否随关联/版本变化更新 |
| `data_version` | 产品数据版本（如 `pv:3`），随身份/关联摘要变化 | 无直接列；仅有 `products.row_version` | `MISSING` | 需新增派生规则/字段；不能用无关缓存版本冒充 |

### 3.2 API-01 查询参数与分页

| 项 | R03 要求 | 现有能力 | 状态/缺口 |
|---|---|---|---|
| `mpn` | 可选，1–128，规范身份 MPN 精确匹配 | Admin 表有 mpn_norm；无 v1 查询 | 需参数校验与查询实现；重复/未知 query → 400 |
| `brand` | 可选，1–128，精确匹配 | Admin 表有 brand_norm/brand_raw | 同上 |
| AND 组合 | `mpn`+`brand` 可组合 AND | 无 | 需实现 |
| 排序 | `product_business_key ASC` | 无 | 需实现；PBK 为空/回填前数据需定义可见性/失败关闭 |
| 分页 | `limit` 默认 20，1–50；`cursor` opaque 且绑定 filter/sort；无 total；`page` 对象 | 无 | 需 cursor 编码/校验/绑定、非法 400 |
| 筛选范围 | 首期无分类/生命周期过滤；不泄露隐藏产品 | 无 | 需对象级可见性规则；合成/撤回状态不得泄露 |
| 集合不存在 | 200 可空 items | 无 | 需实现 |

### 3.3 API-03 产品关联文档字段（7 基础字段 + `current_version` 7 字段）

| R03 字段 | 合同要求 | 现有数据源 | 状态 | 缺口/实现说明 |
|---|---|---|---|---|
| `document_id` | opaque；Admin 生成/历史原值；不得用 Parser 内部 ID | `documents.document_id` | `SOURCE_EXISTS` | 现有值如 `DOC-V101-STAGEB1`、`DOC-PR-REAL-...` 原值保留；不得用 Parser Run/ID 替代 |
| `title` | 文档标题 | `documents.title` | `SOURCE_EXISTS` | 直接投影 |
| `source_type` | 来源类型 | `documents.source_type` | `SOURCE_EXISTS` | 原样保留 |
| `data_origin` | 来源语义（不得改写为真实业务） | `documents.data_origin`（三值 CHECK） | `SOURCE_EXISTS` | 原样投影 `SYNTHETIC_TEST_DATA`/`TEST_FIXTURE_UNVERIFIED_PROVENANCE`/`REAL_BUSINESS_DATA`（首期禁真实） |
| `synthetic_notice` | 可空提示 | `documents.synthetic_notice` | `SOURCE_EXISTS` | 原样投影 |
| `relation_role` | `PRIMARY`/`SUPPORTING`；排序 PRIMARY 优先 | `product_documents.relation_role`（CHECK） | `SOURCE_EXISTS` | 需排序与 `role` 过滤；PRIMARY 唯一性治理 |
| `linked_at` | 关联时间 | `product_documents.linked_at` | `SOURCE_EXISTS` | 转 RFC 3339 UTC `Z` |
| `current_version` | 对象或 `null`；仅来自 `current_version_id` 指向的当前有效版本 | `documents.current_version_id` + `document_versions` | `CONFLICT/DERIVED` | 实库存在 `current_version_id` 指向 `REGISTERED` 的文档；必须校验 `VALID` 且 `is_archived=false`，否则 503；无有效版本时 API-03 `current_version=null`（按合同 4.3/API-03） |
| `current_version.version_id` | Admin 不可变 opaque | `document_versions.version_id` | `SOURCE_EXISTS` | 直接投影；禁止暴露 Parser 内部 ID |
| `current_version.document_version` | 显示标签 | `document_versions.document_version` | `SOURCE_EXISTS` | 直接投影 |
| `current_version.is_current` | 恒 `true`（当返回 current_version 时） | 由当前指针有效派生 | `DERIVED` | API-03 仅返回有效当前版本，故恒 true |
| `current_version.version_state` | 期望 `VALID` | `document_versions.version_state` | `CONFLICT` | 当前模型六值含 `ARCHIVED`；API-03 current_version 必须为 `VALID` 且非归档 |
| `current_version.is_archived` | 恒 `false`（当返回 current_version 时） | 无独立列；现仅 `version_state='ARCHIVED'` | `MISSING/CONFLICT` | 无布尔列；需与 D-13 对齐实现投影映射/DDL 设计 |
| `current_version.registered_at` | RFC 3339 UTC | `document_versions.registered_at` | `SOURCE_EXISTS` | 转 UTC `Z` |
| `current_version.updated_at` | RFC 3339 UTC | `document_versions.changed_at` | `SOURCE_EXISTS` | 字段改名与时区转换 |
| API-03 排除字段 | 不返回 `current_parser_run_id`/`parse_status`/`qc_status`/`file_sha256`/路径/QC 正文/Evidence | 这些列均存在于 `document_versions` | `PROHIBITED` | 必须 DTO 白名单强制排除，测试断言 |

API-03 参数/分页：`role` 可选 `PRIMARY`/`SUPPORTING`（非法 400）；`limit` 20（1–50）；`cursor` opaque 且绑定 role/排序；排序 `relation_role`（PRIMARY 优先）+ `linked_at DESC` + `document_id ASC`；无 total；父产品不存在/不可见统一 403(b)；父存在但无关联文档 200 `items=[]` —— 当前全部 `NOT_IMPLEMENTED`。

### 3.4 API-04 文档版本字段（7 字段）

| R03 字段 | 合同要求 | 现有数据源 | 状态 | 缺口/实现说明 |
|---|---|---|---|---|
| `version_id` | Admin 不可变 opaque | `document_versions.version_id` | `SOURCE_EXISTS` | 投影；不可复用/覆盖 |
| `document_version` | 显示标签 | `document_versions.document_version` | `SOURCE_EXISTS` | 投影 |
| `is_current` | boolean；默认视图仅当前有效版本（最多 1 项） | `documents.current_version_id = version_id` 且状态 VALID/非归档 | `DERIVED` | 需显式有效版本解析；当前指针非 VALID 时 503，不返回不确定数据 |
| `version_state` | 五值 `REGISTERED/VALID/SUPERSEDED/WITHDRAWN/INVALIDATED` | `document_versions.version_state` 六值含 `ARCHIVED` | `CONFLICT` | `ARCHIVED` 不得写入 R03 `version_state`；需独立 `is_archived` 映射/DDL 设计 |
| `is_archived` | 独立布尔属性 | 无独立列 | `MISSING` | 与上同一治理项 |
| `registered_at` | RFC 3339 UTC | `document_versions.registered_at` | `SOURCE_EXISTS` | 转 UTC `Z` |
| `updated_at` | RFC 3339 UTC | `document_versions.changed_at` | `SOURCE_EXISTS` | 改名/时区转换 |
| API-04 排除字段 | 不返回 `file_sha256`（F-02）、`current_parser_run_id`/`parse_status`/`qc_status`（F-01）、`source_file`/路径/Evidence/Candidate/Review/Formal | 上述列均在实表存在 | `PROHIBITED` | DTO 白名单 + 负向测试强制排除 |

API-04 查询语义：

| 项 | R03 要求 | 现状 | 状态 |
|---|---|---|---|
| 默认 `include_history=false` | 所有调用方默认，仅返回当前有效版本，最多 1 项；无当前有效版本 200 `items=[]` | 无 API-04 | `NOT_IMPLEMENTED` |
| `include_history=true` | 仅服务端 allowlist 登记的独立 Admin BFF Client；返回全部保留版本（含 SUPERSEDED/WITHDRAWN/INVALIDATED/归档） | 无 Client allowlist/用途判定/路由 | `NOT_IMPLEMENTED` |
| 前台请求 `include_history=true` | 403(b) `FORBIDDEN`，无 challenge，不泄露历史 | 无 | `NOT_IMPLEMENTED` |
| Token 缺 Client 身份 claim | 401 `INVALID_TOKEN`（v4 `missing_azp` 可复用） | v4 有 `missing_azp`；v1 无 | `PARTIAL`（可复用验证器） |
| Token 有效非 Admin 用途 | 403(b) `FORBIDDEN`，无 challenge | 无 | `NOT_IMPLEMENTED` |
| 分页/排序 | `limit` 20（1–50）、opaque cursor 绑定 `include_history`；`is_current DESC, registered_at DESC, version_id DESC`；无 total | 无 | `NOT_IMPLEMENTED` |
| 文档不存在/不可见 | 403(b) 无 challenge；存在但无版本 200 `items=[]` | 无 | `NOT_IMPLEMENTED` |

## 4. 跨端点合同能力差距汇总

| 能力/决策 | R03 要求 | 现状 | 差距 |
|---|---|---|---|
| D-01 数据所有权 | API-01/02 只返回 Ds Bit 规范字段，不含 Morrishk 价格/库存/分类/本地 Description | v1 无；Morrishk Mock 有本地字段 | 实施 v1 白名单；Morrishk 本地字段不得混入 |
| D-02 PBK | 产品级 128-bit CSPRNG Crockford，`prd_` 固定 26 位，不可从 MPN/内部 ID 派生，可审计回填，与 v4 uid/pbk1 分离 | 列/唯一索引存在，无生成/回填；rev1 使用旧 `pbk1_` | `MISSING/CONFLICT` |
| D-03 读取投影 | Ds Bit 内部受控只读投影；白名单/一致性/审计；保留 v4 隔离 | 方案未选，S1 `NOT_GRANTED` | `OWNER_DECISION_REQUIRED`；建议见 S0-05 |
| D-04 标识 | document_id/version_id opaque；Parser ID 不对外 | Admin 已有 ID；v4 另有 document_id | v1 实施时字段边界明确；不得透传 Parser ID/字段 |
| D-05 主文档 | 每产品最多 1 个有效 PRIMARY；排序 PRIMARY 优先；Admin 独占 link/unlink；unlink 审计保留 | 关联表/审计存在；无 PRIMARY 单位约束/服务预检，links=0 | `MISSING` 约束治理 |
| D-06 范围 | 仅 API-01～04；不含上传/解析/Artifact/Evidence/Formal/Run 列表 | v1 全无；Parser 能力不在本合同 | 保持范围；不要复用 Admin Parser/Artifact 响应 |
| D-07 Scope | `product.catalog.read`（01/02）、`product.document.read`（03/04）；`product.read` 不用于 v1；精确无通配 | 仅 `product.read` | `NOT_IMPLEMENTED` |
| D-08 OAuth Client 隔离 | 按环境/用途隔离 Client，Secret 服务端，TTL≤300s，client_secret_basic 仅 token endpoint | 无 BFF Client/Secret 配置 | `NOT_IMPLEMENTED/NOT_VERIFIED` |
| D-13 版本模型 | 版本不可变、替换新建、旧版本保留、默认当前有效、Admin 历史只读、撤回/失效不自动提升、ARCHIVED 独立、正式来源 pin | 版本表/状态转换存在；`ARCHIVED` 混在枚举、无 `is_archived`、当前指针实测不一致 | `CONFLICT/MISSING` |
| D-14 错误合同 | 全端点 envelope+correlation_id；403(a)/403(b)；404/500/503/504；500 非空；内部可区分 | 400/401/403 基础有；500 空 body；404 默认；503/504 无 | `PARTIAL` |
| C-01 Description | API-01/02 无 `description`；保留 `product_label`；本地 Description 独立 | `products.description` 存在但 R03 排除；v1 无 | 实施时排除 |
| C-02 QC warnings | 原始 QC 保留；对外摘要仅 WO-04 API-05，不属于 WO-03 | 现 Admin 有 `qc_status` 等内部字段；对外排除 | 保持排除 |
| F-01 Parser/QC 字段 | API-01～04 不返回 `current_parser_run_id`/`parse_status`/`qc_status` | 实表有，v1 无 DTO | 实施时强制排除 |
| F-02 file_sha256 | API-04 不返回；内部保留 | 实表有 `file_sha256` | 实施时强制排除 |
| F-03 历史视图 | 独立 Admin BFF Client+服务端 allowlist；前台历史请求 403(b)；共用 Client fail-closed | 无 allowlist/Client 用途 | `NOT_IMPLEMENTED/BLOCKED` |
| F-04 键规范编码 | 首字符 `0`–`7`，26 位固定长度，大写 Crockford，拒绝小写/别名/省略前导零/超 128-bit | 无生成/校验器 | `NOT_IMPLEMENTED` |
| 通用错误/分页/缓存 | §6.1/6.2/6.3 全部契约 | v1 无；现有 v4 无分页/数据版本；BFF Mock 缓存 60s 与 Next 600s 不符合真实链路 | `NOT_IMPLEMENTED` |
| 测试矩阵 | 合同验收矩阵 `NOT_EXECUTED` | 未运行 R03 实施测试 | `NOT_EXECUTED`（S0 不运行实现测试） |

## 5. 结论

R03 API-01～API-04 目前全部未实现；字段层面已有产品、文档、版本、关联基础表可映射大部分内容，但关键缺口集中在：PBK 生成/回填与产品级不可变绑定、`identity_status` 两维映射、`data_version`、`current_primary_document_id` 唯一性、版本 `ARCHIVED`→五值+`is_archived` 对齐、当前有效版本一致性、F-03 独立 Admin Client allowlist、统一错误 envelope（尤其 500/503/504）与分页/缓存。任何实现均需在 S1/S2/S3/S4 独立授权后按冻结合同推进；S0 未修改任何代码、数据库或配置。
