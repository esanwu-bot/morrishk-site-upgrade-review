# P6 数据完整性发现 — product.read 重复记录与唯一性诊断

## 1. 查询逻辑与触发条件（已证实）

### 1.1 源码路径

- `src/icpdf/api/postgres_repository.py` L27-L54 `_READ_QUERY`：

```sql
SELECT d.document_id, i.product_uid, i.pbk1, i.brand_norm, i.mpn_norm,
       i.brand_status, i.mpn_status, d.document_version, d.normalizer_version
FROM product_read.product_documents AS d
JOIN product_read.product_identities AS i ON i.product_uid = d.product_uid
WHERE d.document_id = %s
UNION ALL
SELECT p.source_document_id, NULL AS product_uid, NULL AS pbk1, p.brand, p.mpn,
       p.brand_status, p.mpn_status, p.document_version, p.normalizer_version
FROM product_read.pending_product_records AS p
WHERE p.source_document_id = %s
LIMIT 2
```

- `postgres_repository.py` L111-L129 `get_by_document_id`：`SET TRANSACTION READ ONLY` 后 `fetchall()`；0 行 → `ProductNotFoundError`；`len(rows) > 1` → `ProductReadAmbiguityError("multiple product.read records match the requested document")`；1 行 → 正常映射。
- `repository.py` L39-L49：`ProductReadAmbiguityError(RuntimeError)`，docstring 明确由通用内部错误路径转成空 body 500，不泄漏记录数据。
- `handlers.py` L756-L772：无 `ProductReadAmbiguityError` 专用分支，落入 `except Exception` → `_internal_error_response()`（L300-L316）→ `Response(status_code=500)` 空 body。

### 1.2 触发条件的证明

- confirmed 分支：`product_documents.document_id` 为主键（`001_product_read_schema.sql` L26），对给定 `document_id` 至多返回 1 行；`product_identities.product_uid` 为主键（L8），JOIN 不放大行数。
- pending 分支：`pending_product_records.source_document_id` 为 `UNIQUE`（L44），对给定 `document_id` 至多返回 1 行。
- 两分支 `UNION ALL` 不合并重复，`LIMIT 2` 最多保留 2 行。因此：
  - 仅 confirmed 命中 → 1 行 → 200
  - 仅 pending 命中 → 1 行 → 200
  - 均未命中 → 0 行 → 403(b)
  - **两表同时命中同一 `document_id` → 2 行 → `ProductReadAmbiguityError` → 空 500**
- 查询没有任何状态过滤（pending 表也无“已转正/已取代/有效”状态列），也没有 confirmed 优先或去重逻辑。

## 2. Schema 约束、索引与缺失项（源码 + 数据库实测一致）

### 2.1 现有约束/索引（只读查询 Q5/Q6）

| 表 | 约束/索引 | 作用范围 |
|---|---|---|
| `product_identities` | PK `product_uid`；多个 CHECK（`pbk1 LIKE 'pbk1_%'`、brand/mpn/variant 非空、status 仅 `CONFIRMED`、时间顺序） | 表内主键唯一；**无 `pbk1` 唯一约束、无 `(brand_norm, mpn_norm, variant_key)` 唯一约束** |
| `product_documents` | PK `document_id`；FK `product_uid → product_identities(product_uid) ON DELETE RESTRICT`；普通索引 `product_documents_product_uid_idx`；CHECK 非空/时间 | 表内 `document_id` 唯一；同一 identity 允许多文档 |
| `pending_product_records` | PK `pending_id`；**UNIQUE `source_document_id`**；CHECK（非空、brand_status ∈ {CONFIRMED,PENDING_BRAND}、mpn_status ∈ {CONFIRMED,PENDING}、`pending_reasons` 为数组、时间顺序） | 表内 `source_document_id` 唯一 |
| 跨表 | **无** | 无触发器/视图/函数（Q7 返回 0 行），无跨表唯一约束，无 lifecycle/取代状态列 |

### 2.2 缺失项（客观事实）

1. 同一 `document_id` 在两个命名空间（`product_documents.document_id` 与 `pending_product_records.source_document_id`）之间没有排他约束或同步机制。
2. `pending_product_records` 无“是否仍有效/是否已转正/是否被取代”的状态列；仅有 `created_at` / `updated_at` 与 `pending_reasons`。
3. 查询层未定义“confirmed 与 pending 同时存在时如何取舍”的规则。
4. `pbk1` 无唯一约束是设计使然（Stage A §2.5：`pbk1` 由 `(mpn_norm, brand_norm)` 派生，不保证 variant 级唯一）；`product_uid` 才是 variant 级唯一标识。

## 3. 业务定义与唯一性判断依据

来源：Stage A 最小存储模型设计 v3（审核仓 commit `120349c`，`reviewer_packets/20261203_STAGE_A_MIN_STORAGE_MODEL_DESIGN/STAGE_A_MIN_STORAGE_MODEL_DESIGN_v3_20261203.md`）。

| 设计条款 | 内容 | 对本次诊断的含义 |
|---|---|---|
| §一 L29 | **不在范围**：身份谱系、API 审计存储、旧 `product_id` 映射表、**lifecycle 状态与任何业务自然键唯一约束**、Tenant/ACL/OAuth 存储 | 设计阶段明确未定义 lifecycle 与业务自然键唯一约束；跨表冲突处理规则不在既有设计内 |
| §2.1 L39 | `product_uid` 必须唯一 | 与 PK 一致 |
| §2.1 L49 | 明确不设 `lifecycle_status` 及任何 ACTIVE/INACTIVE 表达 | confirmed 侧无生命周期状态可区分历史/有效 |
| §2.3 L61-L67 | 仅 Brand、MPN、`variant_key` 均满足条件才允许写入对象1；未确认/不确定记录留在队列 | confirmed 记录是“已满足三元条件”的正式身份 |
| §2.5 L77-L84 | `pbk1` 不保证 variant 级唯一，不得承担唯一性约束 | 当前无 `pbk1` 唯一约束符合设计 |
| §三 L86-L106 | 对象2 独立待确认队列：“正式身份之外的待处理记录集合，与对象1逻辑独立（不同表、不同主键空间）”；`source_document_id` 为来源文档标识；明确不设 `product_uid`/`pbk1` | pending 行是待确认阶段的记录；与 confirmed 表无外键/状态关联 |
| §五 L142-L148 | 对象4 文档关联：关联主体 `product_uid` + `document_id`；**建立时机：仅当记录已进入对象1后建立；待确认阶段的文档关联留在对象2** | 业务上同一文档存在从“待确认（对象2）”到“已确认（对象1/对象4）”的阶段迁移可能；但设计**未规定迁移后旧 pending 行是删除、保留为历史还是打标** |

结论：业务设计能解释“为什么同一文档可能先后出现在两张表”，但**没有给出两表同时存在时的处理规则**；也无法从现有代码/数据证明真实系统迁移时是否保留旧 pending 行（`NOT_VERIFIED`）。

## 4. 只读数据核查结果（本地隔离测试库 `icpdf_wp02_test`，2027-01-02 快照）

### 4.1 环境与只读确认

- 数据库：`icpdf_wp02_test`（PostgreSQL 16.10，`127.0.0.1:5432`，`inet_server_addr=127.0.0.1/32`）
- 角色：`icpdf_wp02_test_role`（`rolsuper=false`、`rolcreatedb=false`、`rolcreaterole=false`、`rolcanlogin=true`）
- 事务只读：`conn.read_only=True` 后 `SHOW transaction_read_only = on`
- 角色权限披露：三表 `SELECT/INSERT/UPDATE/DELETE/TRUNCATE` 均为 `true`（表 owner），本次只读依赖会话设置

### 4.2 行数与同表重复（Q8/Q9）

| 检查项 | 结果 |
|---|---|
| `product_identities` 行数 | 3 |
| `product_documents` 行数 | 4 |
| `pending_product_records` 行数 | 4 |
| `product_documents` 内重复 `document_id` 组 | 0 |
| `pending_product_records` 内重复 `source_document_id` 组 | 0 |
| `product_identities` 重复 `pbk1` 组 | 0 |
| `product_identities` 重复 `(brand_norm, mpn_norm, variant_key)` 组 | 0 |
| 拥有多份文档的 identity 数 | 1（该 identity 有 2 份文档，属 WP04 合法“同身份多文档”场景） |

### 4.3 跨表重叠（Q10）

- `overlap_count = 1`
- 该条 `document_id` 的 SHA-256 前 12 位：`51cdb0dd9b9f`
- 与 `tests/wp04_product_read_fixtures.py` 中 `WP04_DOC_AMBIGUOUS`（`doc-wp04-conflict-001`）哈希前缀一致：`true`
- 冲突内容特征：`version_equal=false`、`normalizer_equal=true`、`brand_equal=false`、`mpn_equal=false`；pending 状态 `PENDING_BRAND / PENDING`；`pending_reasons=["SYNTHETIC_AMBIGUITY_FIXTURE"]`
- 判定：这是 WP04 夹具为测试 `ProductReadAmbiguityError` 路径刻意植入的合成冲突（`tests/wp04_product_read_fixtures.py` L21、L54-L60、L72-L76、L133-L150），**不是真实业务重复数据**。

### 4.4 分布与孤儿检查（Q11-Q16）

| 检查项 | 结果 |
|---|---|
| pending 有、confirmed 无 | 3 |
| confirmed 有、pending 无 | 3 |
| pending 状态分布 | `CONFIRMED/PENDING`:1；`PENDING_BRAND/CONFIRMED`:1；`PENDING_BRAND/PENDING`:2 |
| confirmed identity 状态分布 | `CONFIRMED/CONFIRMED`:3（受 CHECK 约束只能为该值） |
| 每 identity 文档数分布 | 1 份文档的 identity:2；2 份文档的 identity:1 |
| pending 原因分布 | `["BRAND_PENDING","MPN_PENDING"]`:1；`["BRAND_PENDING"]`:1；`["MPN_LOW_CONFIDENCE","MANUAL_REVIEW_REQUIRED"]`:1；`["SYNTHETIC_AMBIGUITY_FIXTURE"]`:1 |
| pending 中 brand 与 mpn 均 CONFIRMED 的行 | 0 |

## 5. 分类判定（对应工单工作内容 4）

| 分类 | 判定 | 依据 |
|---|---|---|
| 真实重复数据 | **隔离测试库：否（为合成夹具）**；**真实业务数据：NOT_VERIFIED** | 唯一重叠记录命中 WP04 合成夹具常量与 `SYNTHETIC_AMBIGUITY_FIXTURE` 原因；未授权访问真实数据 |
| 合法多状态记录 | **同一 identity 多文档：合法**；**同一 document_id 同时存在 confirmed+pending：是否合法 NOT_VERIFIED** | 设计允许同身份多文档（WP04 合法场景）；设计说明文档可从待确认阶段进入对象1，但未规定旧 pending 行保留/删除策略 |
| 查询条件缺陷 | **查询未按状态过滤（事实）；是否构成缺陷取决于缺失的业务规则，NOT_VERIFIED** | `_READ_QUERY` 无状态/优先级条件；pending 表也无状态字段可过滤 |
| 历史数据遗留 | **NOT_VERIFIED** | 无真实历史数据可查；模型无 lifecycle/取代标记，无法区分“历史遗留 pending”与“仍有效的待确认记录” |
| 唯一性规则缺失 | **是（模型层事实）** | 表内主键/唯一存在；跨表无排他规则；Stage A 明确将 lifecycle 与业务自然键唯一约束排除在范围外；是否新增需 Owner 决策 |

## 6. 影响范围

- 仅影响 `GET /product/read/{document_id}` 的仓储读取路径（`PostgresProductReadRepository.get_by_document_id`）。
- 命中冲突时：`ProductReadAmbiguityError` → `handlers.py` 通用内部错误 → HTTP 500 空 body（非 v4 契约响应，P5 已披露）→ Morrishk BFF 按 P4 行为映射为 502 `BFF_UPSTREAM_INTERNAL_ERROR`。
- 未重叠的文档：confirmed 或 pending 单命中仍返回 200；不存在文档仍返回 403(b)。
- 不涉及 `evidence.read`、批量/列表或写入接口（当前不存在）。

## 7. 结论

1. 在当前唯一授权的本地非生产库中，**不存在真实业务重复数据**；唯一跨表冲突是 WP04 合成夹具刻意构造，用于回归覆盖冲突 fail-closed 路径。
2. `ProductReadAmbiguityError` 的**触发条件已被源码、约束和数据三方面证实**：同一 `document_id` 同时命中 `product_documents` 与 `pending_product_records`。
3. **真实业务数据是否存在跨表重复、真实转正流程是否保留旧 pending 行、历史遗留情况，均无法从现有数据/代码证明，标记 `NOT_VERIFIED`**。
4. 当前模型缺少 lifecycle 状态与跨表排他规则，是潜在的治理缺口；但无证据表明现在需要改契约、改查询或加约束。
