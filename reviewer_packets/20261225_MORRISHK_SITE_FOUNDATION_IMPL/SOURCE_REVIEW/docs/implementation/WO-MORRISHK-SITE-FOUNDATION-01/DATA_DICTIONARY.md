# 数据字典（WO-MORRISHK-SITE-FOUNDATION-01）

> 适用分支：`feat/20261225-morrishk-site-foundation-01`（基线 `ca9a5615fe24c5882eae6e8286b0073e8afe4524`）
> 上游契约：Ds Bit `product.read` v4（`CONTRACT_FROZEN`，仅作 synthetic fixture 结构参照，本轮不创建生产 HTTP Client）
> 公开 API 前缀：`/api/v1`

## 1. 上游 v4 结构（仅映射输入 / synthetic fixture）

`DsBitIdentitySnapshot::fromV4Array` 校验的必需字段：

| 字段 | 类型 | 规则 | 公开输出 |
|---|---|---|---|
| `uid` | `string \| null` | 两维均 `CONFIRMED` 时必须非空；否则必须为 `null` | 否（仅内部身份引用） |
| `pbk1` | `string \| null` | 同上 | 否（仅内部身份引用） |
| `brand` | `string` | 原样保存为 `brand_text` | 否（展示品牌由 Morrishk Display Data 提供） |
| `mpn` | `string` | 非空、原样保存；映射阶段要求与 Display Data 的 `mpn` 按 `strtoupper(trim())` 归一化后**非空且相等**，否则 `ProviderProtocolException` 拒绝形成公开视图（不参与多文档分组）；前端只 `encodeURIComponent`，不归一化 | 是（以 Display Data 的 MPN 输出） |
| `identity_status.brand_status` | `CONFIRMED \| PENDING_BRAND` | 独立保存；未知枚举协议错误 | 否 |
| `identity_status.mpn_status` | `CONFIRMED \| PENDING` | 独立保存；未知枚举协议错误 | 否 |
| `document_id` | `string` | 非空；仅单读/投影关联与内部去重 | **否**（禁止进入公开输出/页面/日志） |
| `document_version` | `string \| null` | 键必须存在，可为 `null` | 是（`ModelSummary` / `ModelDetail` / `SearchHit`；`null` 时页面显示“版本未提供”） |
| `normalizer_version` | `string` | 仅来源元数据，不当作产品版本 | 否 |

禁止字段：`lifecycle_status`、`lifecycle`（出现即 `ProviderProtocolException`，避免被误当作 ACTIVE 依据）。

## 2. 内部模型（`service/products/`）

| 对象 | 职责 | 关键字段 |
|---|---|---|
| `DsBitIdentitySnapshot` | 经校验的身份与文档元数据快照 | `uid`, `pbk1`, `brandText`, `mpnText`, `brandStatus`, `mpnStatus`, `documentId`, `documentVersion`, `normalizerVersion` |
| `MorrishkDisplayData` | 本站自有展示数据（不来自上游 DTO） | `mpn`, `slug`, `description`, `brand`（`BrandRef`）, `category`, `package`, `stock`, `price`, `status`, `synthetic`, `series`, `mountType`, `rohs`, `imageUrl`, `params`, `documents`, `docsState`, `alternatives` |
| `ProductView` | 聚合视图，只经 `toDataSource/toSummary/toDetail` 对外 | `identity`, `display`, `provider`, `synthetic`, `fetchedAt`, `mappingVersion`, `publicationPolicyVersion` |
| `ProductDataSourceMetadata` | 数据源元数据 | 见 §4 |
| `ProductCache`（`Array`/`File`/`Null` 适配器） | 公开视图缓存与单飞刷新锁 | `get/set/invalidateDocument/clear`；`acquireRefreshLock(key): ?string` 返回唯一 owner token（失败 `null`），`releaseRefreshLock(key, token)` 按 owner token 释放。`FileProductCache` 采用**执行生命周期持有式锁**：锁文件 `product-locks/<sha1>.lock`（永不 unlink）加 `flock(LOCK_EX|LOCK_NB)` 后句柄持续持有至释放或进程终止（OS 回收），不随墙钟租约到期转让；文件内 `lease_expires_at`（参考值 `DEFAULT_LEASE_REFERENCE_SECONDS=30`）仅为诊断元数据；`releaseRefreshLock` 只释放本实例持有且 token 匹配的句柄，其他实例或旧 token 释放为 no-op；`ArrayProductCache` 单进程内持有到显式按 token 释放；`REFRESH_MAX_DURATION_MS`（20s）仅为结果发布预算保护（超预算不写缓存、抛超时） |
| `InquiryStore`（`ArrayInquiryStore`/`CacheInquiryStore`） | 合成询盘幂等与业务指纹窗口存储（仅内存/本地缓存，非持久化） | `get(key): ?array`、`set(key, value, ttlSeconds)`、`withExclusiveLock(callable)` 跨进程互斥临界区；`CacheInquiryStore` 键为 `inq_`+sha1（不落邮箱/型号原文），互斥锁文件 `<lockDir>/inquiry-idem-mutex.lock` 通过 `flock(LOCK_EX|LOCK_NB)` 轮询获取（最长等待 3000ms，超时抛 `ProviderTimeoutException` fail-closed 为 503） |
| `InquiryConflictException` | 业务指纹 10 分钟窗口内重复提交异常 | `leadNo`, `createdAt`（供 409 响应 `data` 使用，不含原始请求内容） |

- `MorrishkDisplayData.status`：`active`（合成正常商品，带价格）、`inquiry_only`（纯询价，不输出 `price`）、`draft`（永不公开）。该字段不是 Ds Bit 生命周期。
- `MorrishkDisplayData.brand`：`BrandRef { id, name, slug }`，由本站品牌展示映射生成，不伪称上游字段。
- `ProductView.updated_at`（详情）只输出固定 `fetched_at`，不冒充上游权威更新时间。
- 映射版本：`ProductMapper::MAPPING_VERSION = 'v4-mapper-1.0'`；发布策略版本：`synthetic-20261225-v1`。

## 3. 公开 API 响应字段

统一 Envelope：`{ "code": 0, "message": "ok", "data": ..., "meta"?: ..., "data_source": {...}, "request_id": "req_<16hex>" }`。错误 Envelope：`{ "code": 50301|40401|40901|40001, "message": "...", "data": ... , "request_id": "..." }`。

### 3.1 `GET /api/v1/health`

| 字段 | 值 / 说明 |
|---|---|
| `status` | `ok` |
| `db` | `down`（未配置/未连接数据库） |
| `migration` | `not_applicable` |
| `version` | `1.0.0-phase1` |
| `db_configured` | `false` |
| `provider` | `mock` 或 `dsbit(disabled)`（非敏感摘要） |
| `data_source.cache_status` | `bypass` |

### 3.2 `GET /api/v1/home?locale=`

- `locale` 白名单：`en,zh,ja,de,es,id`，其他返回 400 `40001` + `data.fields.locale`。
- `data` 为现有 `HomePayload`（`schema_version`, `locale`, `generated_at`, `sections[]`）；分区 `key ∈ {banner, recommended, categories, entry}`，每个分区含 `type,title,subtitle,order,empty,items,empty_reason?`。
- `recommended` 分区的 `items` 为 `ModelSummary[]`（含 `document_version`）；嵌套条目同样经过发布过滤。

### 3.3 `GET /api/v1/search`

查询参数：`q`（≤120）、`brand[]` / `category` / `package`（重复参数按 form/explode 语义解析）、`stock`、`price_min` / `price_max`（≥0 且 min ≤ max）、`sort`、`limit`（1..50）、`cursor`（`^synth:\d+$`）。

| 位置 | 字段 |
|---|---|
| `data` | `items: SearchHit[]`（`ModelSummary` 字段 + `match_level`）、`total_estimate`、`facets` |
| `meta` | `match_level`、`took_ms`、`cursor: { next, has_more }`、`degraded: false` |
| `data_source` | 见 §4 |

`SearchHit` 含 `mpn, slug, description, brand, category?, package, stock, status, price?, document_version`（`document_version` 始终存在，可为 `null`）。空结果返回 200 + 空 `items`，Provider 故障返回 503 而非空列表。

### 3.4 `GET /api/v1/models/{mpn}`

- 路径参数由 Yii2 路由解码一次；MPN 原样匹配（大小写/空格/特殊字符由后端唯一处理）。
- 成功 `data` 为 `ModelDetail`：`ModelSummary` 字段 + `series, mount_type, rohs, image_url, params, documents, docs_state, alternatives, updated_at`。
- 未批准 / 不存在 / 多文档歧义统一 404 `40401 "Not found"`；`inquiry_only` 不返回 `price`，JSON-LD 不输出 `offers`。
- 公开详情不包含 `uid/pbk1/document_id`。

### 3.5 `POST /api/v1/inquiries`

- 请求头：`Idempotency-Key` 匹配 `^[A-Za-z0-9_-]{8,64}$`（缺失/非法 400）。
- 请求体校验：`email`（合法邮箱）、`company`（1..160）、`consent === true`、`honeypot` 必须为空、可选 `country`（2 位）、`lang`、`items`（1..500 项，每项 `mpn` 1..64、`qty` 整数 1..10000000，可选 `target_price`、`note`）；失败 400 `40001` + `data.fields`。
- 成功响应 `data`：`{ lead_no: "MR-261225-XXXXXX", status: "new", created_at: "2026-12-25T00:00:00Z", item_count, matched_count, query_token }`。
- 幂等与重复提交语义（`docs/phase1/03-api-contract.yaml` /inquiries）：
  - **首次提交**：HTTP `201`，`data` 为上述结构；
  - **同一 `Idempotency-Key` 在 24h 内重放**：HTTP `200`，返回首次结果（`lead_no` 等完全一致，`data_source.cache_status=bypass`）；同一 key 即使请求体不同也返回首次结果，不新建、不 409；
  - **不同 key 但业务指纹相同**：业务指纹 = `lower(trim(email))` + 型号集合（`upper(trim(mpn))` 去重排序，顺序不敏感）；首次提交后 10 分钟窗口内重复提交返回 HTTP `409`、`code=40901`、`message="Duplicate inquiry"`、`data={ lead_no, created_at }`（已有单号），不新建；
  - **窗口过期**：满 24h 后幂等键失效、满 10 分钟后指纹窗口失效，重新提交按新请求创建新 `lead_no`；
  - `lead_no` 由指纹 + 幂等键 + 提交时刻确定性派生（不使用随机数），`created_at` 固定 `2026-12-25T00:00:00Z`；时间窗口由注入时钟判定（默认 `time()`，测试可注入固定时钟）。
  - **并发语义（F-03 修正后）**：上述幂等判断、指纹判断与两条记录写入在 `InquiryStore::withExclusiveLock` 互斥临界区内整体原子执行；在本机同一互斥锁目录范围内，同一 key 并发提交（即使请求体不同）只新建 1 次（其余 200 重放首次结果），不同 key 同业务指纹并发提交只新建 1 次（其余 409 且 `lead_no` 指向赢家）；锁获取超时 fail-closed 返回 503，不并发双建。
- 仅 deterministic synthetic Mock：`matched_count` 只统计公开 MPN；幂等/指纹记录仅存于进程内存（`ArrayInquiryStore`）或既有本地缓存（`CacheInquiryStore`，键 `inq_`+sha1，值不含邮箱/型号原文），不持久化、不写真实商机、不发邮件、不接 DB/Redis；清理本地缓存即重置窗口。

## 4. `data_source`（ProductDataSourceMetadata）

| 字段 | 类型 | 说明 |
|---|---|---|
| `provider` | `string` | 首期固定 `mock` |
| `synthetic` | `boolean` | 固定 `true` |
| `fetched_at` | `string` | 固定 `2026-12-25T00:00:00Z` |
| `mapping_version` | `string` | `v4-mapper-1.0` |
| `publication_policy_version` | `string` | `synthetic-20261225-v1` |
| `cache_status` | `miss \| hit \| bypass` | `bypass` 用于 health 与未走缓存的响应 |

## 5. Synthetic fixtures（`MockFixtures`）

| 场景 ID | MPN / 触发 | 身份状态 | `document_version` | 展示状态 | 公开结果 |
|---|---|---|---|---|---|
| SYN-001 | `SYNTH-LM358-001` | CONFIRMED / CONFIRMED | `rev-synth-1.0` | `active`（含价格） | 首页推荐 / 列表 / 搜索 / 详情 |
| SYN-002 | `SYNTH-PEND-BOTH-002` | PENDING_BRAND / PENDING | `null` | `active` | 不公开（404 / 空结果） |
| SYN-003 | `SYNTH-PEND-BRAND-003` | PENDING_BRAND / CONFIRMED | `null` | `active` | 不公开 |
| SYN-004 | `SYNTH-PEND-MPN-004` | CONFIRMED / PENDING | `null` | `active` | 不公开 |
| SYN-005 | `SYNTH-OPTO-005` | CONFIRMED / CONFIRMED | `null` | `active`（缺图/缺 package） | 公开；显示“版本未提供”与缺图占位 |
| EXTRA-INQUIRY-SPECIAL | `SYNTH-SPECIAL+1/2` | CONFIRMED / CONFIRMED | `rev-B` | `inquiry_only`（无价格） | 公开；URL 编码 `%2B`/`%2F` 往返；JSON-LD 无 `offers` |
| SYN-006 | `MOCK_SCENARIO=empty` / 关键词 `SYNTH-NO-SUCH-PART-006` | — | — | — | 空结果（非 Provider 错误） |
| SYN-007 | `MOCK_SCENARIO=timeout` | — | — | — | 503 `50301`（correlation `corr-synth-007-timeout`，仅日志） |
| SYN-008 | `MOCK_SCENARIO=auth` | — | — | — | 503 `50301`（`corr-synth-008-auth`，不重试） |
| SYN-009 | `MOCK_SCENARIO=forbidden` | — | — | — | 503 `50301`（`corr-synth-009-forbidden`，不重试） |
| SYN-010 | `MOCK_SCENARIO=malformed` | — | — | — | 503 `50301`（`corr-synth-010-protocol`，不重试） |
| SYN-011 | `SYNTH-ILLEGAL-011` | PENDING_BRAND / PENDING，但 `uid/pbk1` 非空 | — | — | 映射前拒绝，不形成 ProductView、不缓存 |
| SYN-012 | `SYNTH-MULTIDOC-012`（两个 `document_id`） | CONFIRMED / CONFIRMED ×2 | `r1` / `r2` | `active` | 歧义 fail-closed，不随机选取 |
| SYN-013 | `POST /api/v1/inquiries` | — | — | — | 首次 201 / 同 key 24h 重放 200 / 同指纹不同 key 10min 内 409 `40901`；本机多进程并发下同样满足（互斥临界区原子占位）；不依赖产品 Provider 场景；无邮件/DB 副作用 |

## 6. 错误码与日志字段

| HTTP | `code` | 场景 | 对外 `message` |
|---|---|---|---|
| 400 | `40001` | 参数/请求体校验失败、非法 JSON | `Validation failed` |
| 404 | `40401` | 不存在 / 未批准 / 歧义 / 未定义路由 | `Not found` |
| 409 | `40901` | 不同 `Idempotency-Key` 但业务指纹在 10 分钟窗口内重复（`data` 含已有 `lead_no`/`created_at`） | `Duplicate inquiry` |
| 503 | `50301` | Provider 超时/认证/权限/协议/配置禁用 | `Service temporarily unavailable` |

日志（`ApiLogger`，JSONL `runtime/api/logs/api-audit.jsonl`）严格白名单字段：
`time, route, status, duration_ms, provider, cache_status, request_id, correlation_id, error_category`。
`correlation_id` 只写日志不对外返回；`request_id` 格式 `req_<16hex>` 并回填响应头 `X-Request-Id`；409 冲突日志 `error_category=duplicate_fingerprint`，不记录邮箱/型号/单号原文以外的请求内容。
禁止记录：URL/query 原始值、Token、凭证、原始上游响应、SQL、email/company 等询盘原文。
