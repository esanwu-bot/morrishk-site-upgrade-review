# P6 脱敏只读查询证据

## 1. 连接与只读控制

| 项 | 值 |
|---|---|
| 实例 | 本地 PostgreSQL 16.10，`127.0.0.1:5432`（监听进程 PID 5016，仅回环地址） |
| 数据库 | `icpdf_wp02_test`（隔离合成测试库） |
| 角色 | `icpdf_wp02_test_role`（`rolsuper=false`、`rolcreatedb=false`、`rolcreaterole=false`、`rolcanlogin=true`） |
| 连接串来源 | 代码默认回环 trust 连接串（无密码段）；环境变量 `ICPDF_WP02_TEST_DATABASE_URL`、`ICPDF_PRODUCT_READ_DATABASE_URL` 均未设置；未读取任何 Secret/Token/口令文件 |
| 只读控制 | `psycopg.connect(...)` 后设置 `conn.read_only = True`；事务内 `SHOW transaction_read_only` 返回 `on` |
| 语句范围 | 仅 `SHOW` 与 `SELECT`（含 `pg_catalog` / `information_schema` 只读查询）；无 INSERT/UPDATE/DELETE/DDL/TRUNCATE/迁移/seed/reset |
| 数据快照时间 | 2027-01-02 约 15:05（Asia/Shanghai） |
| 原始输出 | `P6_QUERY_RAW_REDACTED.txt`（130 行，`EXIT_CODE=0`，无 traceback） |

## 2. 脱敏规则

- `document_id`：不输出原始值，仅输出 SHA-256 十六进制前 12 位；并附与 `WP04_DOC_AMBIGUOUS` 常量哈希前缀是否一致的布尔值。
- `uid` / `pbk1` / `brand` / `mpn`：不输出原始值；冲突行仅输出字段相等性布尔值（`brand_equal`、`mpn_equal`、`version_equal`、`normalizer_equal`）。
- 状态枚举（`brand_status`、`mpn_status`）、`pending_reasons` 类别标签与聚合计数：属于非敏感分类信息，保留用于诊断。
- 角色名、数据库名、版本字符串：本地测试环境标识，保留；不包含任何凭据。
- 未输出审计日志、Token、请求头或任何 Secret。

## 3. 查询清单与结果摘要

| 编号 | 目的 | 关键结果 |
|---|---|---|
| Q1 | 连接身份与只读状态 | `db=icpdf_wp02_test`、`usr=icpdf_wp02_test_role`、`srv_addr=127.0.0.1/32`、`tx_ro=on`、PostgreSQL 16.10 |
| Q2 | 角色属性 | 非 superuser、无 createdb/createrole，可登录 |
| Q3 | 当前角色表权限 | 三表 `sel/ins/upd/del/trunc` 均 `true`（表 owner；只读依赖会话设置，披露） |
| Q4 | `product_read` 列清单 | 三表列与迁移文件一致；`pending_product_records` 无 lifecycle/取代状态列；`product_identities` 无 `document_id` 列 |
| Q5 | 约束清单 | `product_identities` PK `product_uid`；`product_documents` PK `document_id` + FK `product_uid`；`pending_product_records` PK `pending_id` + `UNIQUE(source_document_id)`；仅 CHECK 约束，无跨表约束 |
| Q6 | 索引清单 | 仅 PK/UNIQUE 索引 + `product_documents_product_uid_idx`；无其他索引 |
| Q7 | 触发器/视图/函数 | 0 行 |
| Q8 | 行数 | `product_identities=3`、`product_documents=4`、`pending_product_records=4` |
| Q9 | 同表重复检查 | 全部为 0；仅 `identities_with_multi_documents=1`（合法同身份多文档） |
| Q10 | 跨表重叠 | `overlap_count=1`；哈希前缀 `51cdb0dd9b9f`，与 WP04 夹具常量一致；`brand_equal=false`、`mpn_equal=false`、`version_equal=false`、`normalizer_equal=true`；pending 状态 `PENDING_BRAND/PENDING`，原因 `["SYNTHETIC_AMBIGUITY_FIXTURE"]` |
| Q11 | 孤儿检查 | pending 无 confirmed：3；confirmed 无 pending：3 |
| Q12 | pending 状态分布 | `CONFIRMED/PENDING`:1、`PENDING_BRAND/CONFIRMED`:1、`PENDING_BRAND/PENDING`:2 |
| Q13 | confirmed identity 状态分布 | `CONFIRMED/CONFIRMED`:3 |
| Q14 | 每 identity 文档数 | 1 份：2 个 identity；2 份：1 个 identity |
| Q15 | pending 原因分布 | 4 种：`["BRAND_PENDING","MPN_PENDING"]`、`["BRAND_PENDING"]`、`["MPN_LOW_CONFIDENCE","MANUAL_REVIEW_REQUIRED"]`、`["SYNTHETIC_AMBIGUITY_FIXTURE"]` 各 1 |
| Q16 | pending 双 CONFIRMED 行 | 0 |

## 4. 关键只读 SQL（可复核）

### 4.1 跨表重叠（脱敏投影在客户端完成）

```sql
SELECT d.document_id,
       d.document_version IS NOT DISTINCT FROM p.document_version AS version_equal,
       d.normalizer_version = p.normalizer_version AS normalizer_equal,
       i.brand_norm = p.brand AS brand_equal,
       i.mpn_norm = p.mpn AS mpn_equal,
       p.brand_status, p.mpn_status, p.pending_reasons::text AS reasons
FROM product_read.product_documents AS d
JOIN product_read.product_identities AS i ON i.product_uid = d.product_uid
JOIN product_read.pending_product_records AS p ON p.source_document_id = d.document_id
ORDER BY d.document_id;
```

### 4.2 同表重复检查

```sql
SELECT 'documents_dup_document_id' AS check_name, count(*) AS n FROM
  (SELECT document_id FROM product_read.product_documents GROUP BY 1 HAVING count(*)>1) s
UNION ALL SELECT 'pending_dup_source_document_id', count(*) FROM
  (SELECT source_document_id FROM product_read.pending_product_records GROUP BY 1 HAVING count(*)>1) s
UNION ALL SELECT 'identities_dup_pbk1_groups', count(*) FROM
  (SELECT pbk1 FROM product_read.product_identities GROUP BY 1 HAVING count(*)>1) s
UNION ALL SELECT 'identities_dup_brand_mpn_variant_groups', count(*) FROM
  (SELECT brand_norm, mpn_norm, variant_key FROM product_read.product_identities GROUP BY 1,2,3 HAVING count(*)>1) s
UNION ALL SELECT 'identities_with_multi_documents', count(*) FROM
  (SELECT product_uid FROM product_read.product_documents GROUP BY 1 HAVING count(*)>1) s;
```

### 4.3 约束/索引清单

```sql
SELECT conrelid::regclass::text AS table_name, conname, contype,
       pg_get_constraintdef(oid) AS def
FROM pg_constraint
WHERE connamespace = 'product_read'::regnamespace
ORDER BY 1, 2;

SELECT tablename, indexname, indexdef
FROM pg_indexes
WHERE schemaname = 'product_read'
ORDER BY tablename, indexname;
```

## 5. 证据限制

- 仅代表本地隔离测试库在 2027-01-02 约 15:05 的快照；该库内容可能被后续测试运行重置或重种。
- 未连接、未查询任何生产/预发/真实数据源；关于真实数据重复性的结论为 `NOT_VERIFIED`。
- 查询未触发任何数据写入；原始输出见 `P6_QUERY_RAW_REDACTED.txt`，SHA-256 见 `SHA256SUMS.txt`。
