# WO-MORRISHK-DSBIT-WO03-S1-A 运行 / 迁移 / 回滚 / 审计手册

> 适用范围：Ds Bit Admin S1-A（本地领域代码与迁移脚本编制）。
> 本手册**不构成**数据库迁移、隔离库/真实库操作、只读角色创建、认证配置、部署或源仓库 Push 的授权。
> `S1-B1`、`S1-B2`、`S1-C`、`S1-D`、`S2～S5` 仍为 `NOT_GRANTED`；数据库依赖测试在 S1-A 中统一标记 `NOT_EXECUTED`。

## 1. S1-A 已实现范围

- 领域模块：`product_key.py`（`prd_` + 26 位 Crockford Base32 PBK）、`data_version.py`（事务 tracker）、`business_read/*`（内部只读服务层，不挂 HTTP 路由）、`tools/*`（preflight/回填/版本核对/审计校验/迁移门禁，默认 dry-run）。
- 模型/枚举/服务层/存储层：五值 `DocumentVersionState` + 独立 `is_archived`、PBK 不可变语义、软 unlink、当前版本指针清空不自动提升、统一锁顺序、`products.data_version` 追踪、旧 identity PBK 停用。
- 迁移/回滚 SQL（仅编制、未执行）：`0004A_s1_pbk_expand.sql`、`0005_s1_version_link_foundation.sql`、`0004B_s1_pbk_enforce.sql` 及各自 `.rollback.sql`。
- 配置与安全边界：`business_read/config.py` 只读 URL 角色必须为 `dsbit_business_read`（缺失或非该角色 fail-closed）；cursor/audit HMAC 必须 >=32 字节且非弱值/占位符；allowlist 重复或 Admin/BFF 共享 Client fail-closed。
- 历史边界（P2）：Admin 可读当前可见对象的版本历史（含归档）；已 unlink 的产品-文档关联历史仅内部审计保留，不进入 WO-03 Business API。

## 2. 本地无数据库检查命令（S1-A 允许执行）

```powershell
cd E:\workspace\.scratch\dsbit-admin-wo03-s1a\admin
& "D:\Program Files (x86)\python\Scripts\pytest.exe" tests -q -k "not postgres"
& "D:\Program Files (x86)\python\Scripts\pytest.exe" tests/test_wo03_s1_data_version.py tests/business_read -q
```

迁移 SQL 静态检查：

```powershell
& "D:\Program Files (x86)\python\Scripts\pytest.exe" tests/test_wo03_s1_migration.py -q
```

## 3. 数据库依赖测试状态

凡需要真实 PostgreSQL、`dsbit_admin_app`/`dsbit_business_read`/owner 连接、DDL/DML、ACL、复合外键或触发器实际执行的测试（包括 `tests/test_postgres_*`、S1-TEST-01 中 DB 触发器部分、S1-TEST-02 中复合 FK/并发部分、S1-TEST-03 中 CHECK/RESTRICT 实际约束、S1-TEST-08 全套、S1-TEST-09 中持久化并发部分）均为 `NOT_EXECUTED`，不得记为 PASS。后续执行归属 `S1-B1`（隔离库扩展阶段）或 `S1-B2`（收紧阶段），须另行 Owner 授权。

## 4. S1-B1 后续迁移顺序（未授权，仅手册）

1. 只读 preflight：在隔离测试库采集只读快照（不修复），`python -m dsbit_admin.tools.wo03_s1_preflight --snapshot-json <snapshot> --phase pre_expand`，全部通过且无冲突。
2. 在获准的隔离库执行 `0004A_s1_pbk_expand.sql`。脚本内 preflight 失败/冲突即 STOP 回滚；不改动 `0002/0003`。
3. 同阶段执行 `0005_s1_version_link_foundation.sql`：含 `ARCHIVED` 历史恢复（P1）与指针/关联 preflight；恢复规则：
   - 优先使用不可变 `version_id` 精确关联审计事件（`AUD-ADM-004`，before/after 含 `version_id`）；
   - 旧审计无 `version_id` 时，必须同一 `document_id` 下版本标签唯一、候选事件唯一、前态属于 `{WITHDRAWN, INVALIDATED}`；
   - 任一条件不满足即 STOP 并输出冲突；不猜测、不自动选候选。
4. 部署唯一新版 Admin 后执行 `S1-DATA-01` PBK 回填（默认 dry-run；`--execute` 需显式确认与正常写权限；事务内审计与更新同事务；只填 NULL；不复制旧 identity PBK；不绕过触发器）。
5. 回填验证（0 NULL / 0 duplicate / 格式合法 / 无 `ARCHIVED` / 指针一致）通过后，执行 `0004B_s1_pbk_enforce.sql`（`SET NOT NULL`）。未通过即停止，不执行。
6. 全程不得连接 `dsbit_admin_local` 基线库、生产/预发库或执行 `session_replication_role`/禁用触发器。

## 5. 回滚边界（不可逆约束）

- `0004A_s1_pbk_expand.rollback.sql`、`0005_s1_version_link_foundation.rollback.sql`、`0004B_s1_pbk_enforce.rollback.sql` 三个回滚脚本均无条件 fail-closed：事务内直接 `RAISE EXCEPTION 'S1_ROLLBACK_REFUSED_IRREVERSIBLE: ...'`，不执行任何结构回滚，不包含 `DROP TRIGGER`/`DROP INDEX`/`DROP COLUMN`/`ALTER TABLE`/`DELETE FROM`。
- **禁止**删除/重置/改写已分配或可能已暴露的 `product_business_key`；禁止撤销 PBK 不可变/必填触发器、CHECK 或唯一索引；禁止恢复 PBK 可空的旧状态。
- **禁止**删除/覆盖/破坏已形成的审计证据与 unlink 历史；`product_documents` 历史不得物理删除；父行外键保持 RESTRICT/NO ACTION。
- 保留 `0004A`/`0005`/`0004B` 的保护触发器、CHECK、唯一索引、unlink/归档保护结构与 `is_archived` 列；即使尚未出现 PBK、`data_version > 1`、归档/unlink 历史或恢复审计证据，脚本也始终拒绝回滚。
- 调用任一回滚脚本即失败并保留隔离库现场，记录 `FAILED_STOPPED`；不得强制恢复迁移前快照覆盖已分配 PBK、审计证据或历史数据。任何后续恢复方案须另行明确 Owner 授权，不能由脚本自动执行。
- 真实回滚执行仍为 `NOT_EXECUTED`；脚本中的无条件拒绝是静态防线，S1-B1 执行前仍需独立数据库备份与 Owner 批准。

## 6. 审计校验（本地 JSONL，非生产 WORM）

```powershell
$env:DSBIT_V1_AUDIT_HMAC_KEY = '<>=32字节高熵密钥，仅测试临时>'
python -m dsbit_admin.tools.wo03_s1_audit_verify --audit-dir <audit_dir>
```

- 校验 `seq` 连续性、`prev_hash`、`record_hash` 链与 HMAC；篡改、缺口、错密钥、IO/fsync 失败均为 fail-closed。
- JSONL 为 S1/S2 前本地测试/证据用途；生产 WORM/SIEM 留待独立授权（S2/S3），不得宣称生产不可篡改审计已实现。

## 7. 只读角色与配置边界（S1-C 归属）

- `DSBIT_V1_READ_DATABASE_URL` 只接受 `dsbit_business_read` 角色；拒绝 `postgres`、`dsbit_admin_owner`、`app`、`owner`、`product_read` 等。
- 角色创建、schema/表级 ACL、负向权限测试属于 `S1-C`，S1-A 未创建、未配置、未测试该角色；S2 对外暴露前必须完成 `S1-C`。
- S1-A 未写入真实配置、密钥、Keycloak/OAuth、正式 allowlist，未部署或对外暴露服务。

## 8. 已知实现限制（详见交付包 S1-A_REMAINING_GAPS.md）

- 写响应 DTO 不再在 flush 前构造：R2 新增事务内 `flush_data_versions()`，在 `product_detail()` 及文档/任务写响应投影前调用；写响应 `data_version/updated_at` 应与紧随 GET 一致，外层退出跳过已 flush 产品。R3 进一步修复嵌套事务回滚时外层 tracker flushed 标记恢复（嵌套层 flush → 回滚 → 外层提交不会漏增）。上述事务/投影语义已通过内存/假连接测试验证；真实 PostgreSQL 事务、锁与持久化端到端一致性仍待 `S1-B1` 隔离库验证。
- `0004A`、`0005`、`0004B` 三个回滚脚本均为 fail-closed：无条件 `RAISE EXCEPTION` 拒绝任何结构回滚，不删除/修改 PBK 不可变/必填触发器、CHECK/唯一约束、unlink 历史触发器/索引/字段或 `is_archived` 列，保留现场并记录 `FAILED_STOPPED`；真实回滚执行仍为 `NOT_EXECUTED`。
- PostgreSQL 存储层/迁移/回滚/DB 触发器测试全部未执行，属 `NOT_EXECUTED`，待 `S1-B1`/`S1-B2` 授权。
- C-02 仍待 Owner 确认，仅映射 CONFIRMED active，非 CONFIRMED 不输出、不猜测、不合并。
