# 迁移、备份与回滚方案（设计草案，未执行）

- 工单：`WO-DSB-ADMIN-PDF-10-DOCUMENTS-INGESTION-01`
- 对应设计：`POSTGRESQL_16_SCHEMA_DESIGN.md`、`POSTGRESQL_16_DDL_DRAFT.sql`
- 当前状态：**仅方案设计；未创建数据库、未创建角色、未执行 DDL/迁移、未执行备份或恢复、未修改 Admin 代码。**
- 阶段约束：T1 授权范围仅为只读审计和数据库设计；以下所有写操作均需后续单独授权。

## 1. 迁移前现状与迁移含义

1. **当前 Admin 无数据库持久化**：`InMemoryAdminStore` 纯内存，进程重启数据丢失；仓库无 `.db/.sqlite/.duckdb` 文件；本 T1 未读取/导出运行中进程内存中的临时状态（未登录写入/读取接口）。因此**不存在需要从旧数据库迁移到 PostgreSQL 的历史数据**。
2. **当前 PostgreSQL 16 集群是共享本地集群**：已存在 `icpdf_wp02_test`（`product_read` schema，owner `icpdf_wp02_test_role`）、`inquiry_agent`、`post163`、`tradeprocure`、`ytt`、`postgres`。本次迁移不得写入、修改或删除这些既有数据库/角色。
3. **迁移目标**：新建独立本地数据库 `dsbit_admin_local`，按 DDL 草案创建 `dsbit_admin` schema；未来由 Admin PostgreSQL 适配器持久化用户、文档/版本、Parser Run、Evidence manifest 引用、产品/工作流/审计等实体；本次 10 PDF 工单（获批后）只写入文档/版本/Parser Run/Evidence 相关数据，不创建产品主档。
4. **迁移类型**：
   - 代码/配置迁移：`InMemoryAdminStore` 默认实现保留，未来增加 `PostgresAdminStore` 与本地 DSN 配置开关；
   - 数据结构迁移：新库从空 schema 创建（Greenfield），不是对既有业务库做 schema 改造；
   - 数据迁移：仅未来 T4 将 10 份合成文档元数据写入；无旧库数据回填要求。

## 2. 迁移阶段与授权门槛（未来执行）

| 阶段 | 内容 | 需额外授权 | 当前状态 |
|---|---|---|---|
| M0 基线冻结 | 固定 Admin/Stage B-1 commit；确认 Admin repo clean；备份当前只读审计证据与配置摘要 | T1 已做只读核对 | 已完成只读检查 |
| M1 角色/数据库创建 | 执行未来 bootstrap：创建 `dsbit_admin_owner/app/ro`、`dsbit_admin_local`（UTF8/C/C）并设置密码；先备份集群既有 DB 元数据/逻辑备份（见 §3） | **CREATE ROLE / CREATE DATABASE 授权** | 未授权、未执行 |
| M2 DDL 应用 | 受控本地 DBA 登录账户（本地开发环境为 `postgres`）连接 `dsbit_admin_local`；执行 `SET ROLE dsbit_admin_owner;` 并核对 `current_user=dsbit_admin_owner`、`session_user=<DBA登录>` 后，在单一事务中执行 `POSTGRESQL_16_DDL_DRAFT.sql`；记录 psql 输出、对象数量、对象 owner 与权限校验 | **DDL 执行授权** | 未授权、未执行 |
| M3 Admin 代码适配 | 实现 `PostgresAdminStore`、模型增量字段、DSN 白名单配置、事务/乐观锁/审计适配；保留内存模式与现有测试 | **Admin 代码修改授权** | 未授权、未执行 |
| M4 Admin 集成验证 | 在独立测试库（建议 `dsbit_admin_local_test` 或经授权后使用 `dsbit_admin_local` 的隔离环境）运行迁移/约束/重启持久化测试；不得复用 `icpdf_wp02_test` | **测试库写入/创建授权** | 未授权、未执行 |
| M5 T4 数据写入 | 在 T2/T3 完成后，通过 Admin API/适配器写入 10 份合成文档、版本、Run/Evidence 引用；同一事务写入审计 | **PDF 生成、解析、Admin 写入授权** | 未授权、未执行 |
| M6 备份/恢复验收 | 对 `dsbit_admin_local` 做 `pg_dump -Fc`，在独立临时恢复库做恢复校验（不覆盖原库），核对行数与外键/视图 | **恢复测试库创建授权** | 未授权、未执行 |

## 3. 备份方案（未来执行）

### 3.1 迁移前集群保护

由于集群被多个本地项目共享，任何集群级操作（创建角色/数据库）前：

1. 记录只读基线：`psql -X -c "SELECT version();"`、`pg_database`、`pg_roles`、`pg_hba_file_rules`（如权限允许）并保存到未来审计包 `backup/pre_*.txt`。
2. 对共享集群中**既有数据库**做逻辑备份（不修改它们；备份文件保存在未来工作目录 `backup/`，不提交密码）：
   ```powershell
   & 'D:\Program Files (x86)\PostgreSQL\16\bin\pg_dumpall.exe' `
     -h 127.0.0.1 -p 5432 -U postgres `
     --globals-only -f backup\pre_globals.sql
   ```
   并对需要保护的既有库（如 `icpdf_wp02_test`）做自定义格式备份：
   ```powershell
   & 'D:\Program Files (x86)\PostgreSQL\16\bin\pg_dump.exe' `
     -h 127.0.0.1 -p 5432 -U postgres -Fc -d icpdf_wp02_test `
     -f backup\pre_icpdf_wp02_test.dump
   ```
   > 说明：T1 不执行这些命令；未来执行前需明确备份目录、空间和授权。备份文件可能含测试数据，按本地受控目录保存，不进入公开/远程仓库。
3. 当前集群 `pg_hba.conf` 为 loopback trust，且无 `pgpass`；未来若启用密码，备份命令需通过受控环境变量/交互输入，不把密码写入脚本或证据文件。

### 3.2 新库备份

`dsbit_admin_local` 创建并写入数据后：
- 逻辑备份（推荐，本地开发）：
  ```powershell
  & 'D:\Program Files (x86)\PostgreSQL\16\bin\pg_dump.exe' `
    -h 127.0.0.1 -p 5432 -U postgres -Fc -d dsbit_admin_local `
    -f backup\dsbit_admin_local_YYYYMMDDTHHMMSSZ.dump
  ```
- 备份校验：`pg_restore --list <dump>` 检查对象清单；计算 dump SHA-256；记录到证据目录。
- 恢复验证（必须恢复到**独立临时库**，不得覆盖原库）：
  ```powershell
  # 仅在未来授权创建临时库后执行
  createdb.exe -h 127.0.0.1 -p 5432 -U postgres dsbit_admin_local_restore_check
  pg_restore.exe -h 127.0.0.1 -p 5432 -U postgres -d dsbit_admin_local_restore_check --no-owner --role=dsbit_admin_owner backup\dsbit_admin_local_<timestamp>.dump
  # 只读比对行数/视图/约束后，按授权清理临时库
  ```
- 保留策略：当前未决定；不虚构保留天数。至少在本工单验收证据中保存迁移前/写入后 dump 及其 SHA-256；是否长期保留由 Owner 决定。

## 4. DDL 应用与校验步骤（未来授权后）

1. 确认连接目标仅 `127.0.0.1:5432/dsbit_admin_local`，并使用受控本地 DBA 登录账户连接（本地开发环境当前为 `postgres`）。**不得使用 `-U dsbit_admin_owner` 直接登录**：`dsbit_admin_owner` 是 NOLOGIN 角色，只作为 schema owner 被切换使用。
2. 在 psql 会话中先切换并核对身份（`SET ROLE` 为会话级设置，`-c` 必须位于 `-f` 之前且在同一连接会话执行）：
   ```sql
   SET ROLE dsbit_admin_owner;
   SELECT current_user, session_user, current_database(), current_setting('transaction_read_only');
   -- 期望：current_user = dsbit_admin_owner；
   --       session_user = 受控本地 DBA 登录账户（本地开发环境为 postgres）；
   --       current_database = dsbit_admin_local；transaction_read_only = off（仅授权 DDL 窗口）。
   ```
3. 以 `ON_ERROR_STOP=1` 执行单一事务 DDL（草案文件已包含 `BEGIN; ... COMMIT;`）：
   ```powershell
   psql.exe -w -X -h 127.0.0.1 -p 5432 -U postgres -d dsbit_admin_local `
     -v ON_ERROR_STOP=1 -c "SET ROLE dsbit_admin_owner;" `
     -f database\migrations\0001_dsbit_admin_schema.sql
   ```
   > 本地开发环境的 DBA 登录账户是 `postgres`；若未来更换为其他受控登录账户，执行前须单独授权并确认其具备 `SET ROLE dsbit_admin_owner` 的事实权限（显式角色成员关系或受管超级用户），同时更新本步骤与证据。Admin 应用运行时始终使用 `dsbit_admin_app`，不使用该 DBA 登录或 `dsbit_admin_owner`。
4. 事务失败时 PostgreSQL 自动回滚整个 DDL 块；修复草案并经再次授权后重跑，不得手工 `DROP` 既有共享库对象。
5. 成功后只读校验：
   - 核对所有对象 owner 为 `dsbit_admin_owner`：
     ```sql
     SELECT n.nspname, c.relname, c.relkind, pg_get_userbyid(c.relowner) AS owner
     FROM pg_class c
     JOIN pg_namespace n ON n.oid = c.relnamespace
     WHERE n.nspname = 'dsbit_admin'
       AND c.relkind IN ('r','v','m','S')
     ORDER BY c.relkind, c.relname;
     -- 期望：所有表/视图/序列 owner 均为 dsbit_admin_owner。
     ```
   - `\dt dsbit_admin.*`、`\dv dsbit_admin.*`、`\d+ dsbit_admin.documents` 等对象数量；
   - 检查 `schema_migrations` 插入相应版本记录（迁移 runner 或手工同事务插入，需设计确认）；
   - 检查 `has_schema_privilege('dsbit_admin_app','dsbit_admin','USAGE')` 为 true，且 `has_schema_privilege('dsbit_admin_app','dsbit_admin','CREATE')` 为 false；
   - 检查 `audit_events`：`dsbit_admin_app` 的 `SELECT`/`INSERT` 为 true，`UPDATE`/`DELETE` 为 false；检查 `schema_migrations`：`dsbit_admin_app` 的 `SELECT` 为 true，`INSERT`/`UPDATE`/`DELETE` 为 false；
   - 检查默认权限：查询 `pg_default_acl`，确认 `dsbit_admin_owner` 在 `dsbit_admin` schema 下对未来表仅默认授予 `dsbit_admin_app`/`dsbit_admin_ro` `SELECT`，默认不授予 `INSERT/UPDATE/DELETE`；后续新增普通业务表必须由迁移显式补 DML 授权，审计表/迁移账本不得继承写权限；
   - 检查 `documents`/`document_versions`/`parser_runs` 复合外键与 `v_document_version_trace` 可查询（表为空时验证视图可执行）。

## 5. Admin 代码迁移顺序与回滚策略（未来授权后）

### 5.1 推荐实施顺序

1. 新增迁移文件与数据库备份/恢复脚本（只新增，不改变默认启动行为）。
2. 在 `models.py` 增加可选追溯字段，运行现有 Admin 测试回归（应保持既有 W1–W8 通过）。
3. 新增 `PostgresAdminStore` 单元/PG 集成测试；通过本地 DSN 开关接入 `run_local.py`；默认仍保持 `InMemoryAdminStore`（或无 DSN 时 fail-closed，二选一需 Owner/Reviewer 确认）。
4. 在独立测试环境验证：空库 → 建表 → 文档登记/版本追加/状态流转/审计/幂等 → 进程重启后数据仍在 → 产品/身份/关联既有行为无回归。
5. 最后按获授权范围写入 10 份文档并执行 T5 页面验证。

### 5.2 回滚策略

| 场景 | 回滚动作 | 影响/注意 |
|---|---|---|
| DDL 执行失败（事务内） | PostgreSQL 自动回滚本次事务；保留错误日志；不重试未授权操作 | `CREATE DATABASE`/`CREATE ROLE` 在 DDL 文件外，需另行记录并谨慎处理 |
| DDL 已成功但尚未写入业务数据 | 经显式回滚授权后，在**仅限 `dsbit_admin_local`** 执行 `DROP SCHEMA dsbit_admin CASCADE;`（或按授权删除该新库）；不得触碰既有库 | 当前无数据，回滚成本低；所有操作留审计日志 |
| Admin 代码适配上线后异常 | 回退 Admin 代码到上一个固定 commit，重新启用 `InMemoryAdminStore`；保留 PG 数据不删除，供排障/审计 | 旧内存模式无持久数据；PG 数据不会自动转为内存；不自动双写 |
| 写入 10 文档过程中部分失败 | 以每份文档事务边界回滚该文档写入；失败样本保留 `parse_status=FAILED` 与原因（若已成功登记）；不插入 Mock | 需在 T4 实现中明确事务粒度与幂等键；不能留下半写入文档/版本 |
| 备份恢复演练失败 | 不影响原 `dsbit_admin_local`；仅删除/重建临时恢复库（需授权） | 记录失败原因和日志，不宣称恢复通过 |
| 数据误写/损坏 | 停止写入，保留当前库与 dump；按 Owner 授权从最近校验通过的 dump 恢复到独立新库，核对后切换 | 不覆盖原库；未定义 RPO/RTO，不虚构指标 |

### 5.3 回滚 SQL 草案（仅未来授权后使用，不得现在执行）

```sql
-- 仅针对新建的 dsbit_admin_local；执行前确认 current_database() = 'dsbit_admin_local'
-- 且已获显式回滚授权；不得在其它既有数据库执行。
-- DROP SCHEMA IF EXISTS dsbit_admin CASCADE;
```

> 数据库/角色层面的删除涉及集群级对象；必须由 Owner 明确授权后按独立清单执行（例如确认无其它对象依赖后 `DROP DATABASE dsbit_admin_local;`、`DROP ROLE dsbit_admin_app, dsbit_admin_ro, dsbit_admin_owner;`）。本 T1 不执行。

## 6. 风险清单

| 风险 | 说明 | 缓解/控制 |
|---|---|---|
| 共享本地 PG 集群误操作 | 同集群有 `icpdf_wp02_test` 等其它项目数据库；误连接/误 DDL 可能影响其他项目 | 使用独立 `dsbit_admin_local`；未来应用 DSN 白名单仅允许 loopback + 指定库；DDL 前确认 `current_database()`；操作前备份既有库 |
| 本地认证宽松/无 TLS | `pg_hba.conf` 对 loopback 所有用户 trust，`ssl=off`；任何本机进程可尝试以 postgres 连接 | 仅限本地隔离开发；不改动现有 pg_hba（未授权）；不暴露 5432 到外部；未来生产安全不在本工单范围 |
| 超级用户使用 | 当前只读审计使用 `postgres` 超级用户；未来应用若误用 postgres 会放大风险 | 未来应用只用 `dsbit_admin_app`，禁止在应用 DSN/日志中使用 postgres 或 owner 账户；DDL 授权窗口仅允许受控本地 DBA 登录（本地为 postgres）连接 `dsbit_admin_local`，通过 `SET ROLE dsbit_admin_owner` 执行并校验对象 owner，执行后不保留应用连接 |
| 默认权限/审计表权限漂移 | `ALTER DEFAULT PRIVILEGES` 对未来表生效；若默认授予 app 全 DML，未来审计表或迁移账本可能继承 UPDATE/DELETE | 默认权限仅授予 `dsbit_admin_app`/`dsbit_admin_ro` `SELECT`，不默认授予 DML；每个前向迁移必须显式授予普通业务表所需 DML；`audit_events` 仅允许 `SELECT/INSERT`、`schema_migrations` 仅允许 `SELECT`，并在每次迁移验收中查询 `pg_default_acl` 与表权限 |
| `dsbit_admin_owner` 为 NOLOGIN | `NOLOGIN` owner 不能直接作为 `psql -U` 登录账户；若迁移说明与之矛盾会导致 DDL 无法执行或误用错误账户 | 迁移和 DDL 文件统一为：受控本地 DBA 登录连接，`SET ROLE dsbit_admin_owner`，核对 `current_user=dsbit_admin_owner` 且 `session_user=<DBA>`，验证对象 owner；禁止将 owner 作为应用或登录账户 |
| 无持久化现状与内存数据 | 当前运行中 Admin 数据全在内存；重启即丢失；没有历史数据可迁移 | 未来适配器上线后重新登记合成文档；不把运行中内存猜测写入 PG；不伪造迁移数据 |
| 模型/接口兼容 | 现有 Pydantic `extra="forbid"`，新增可选字段必须保持旧请求兼容；文档版本 `VALID` 与 `parse_status` 语义不同 | 采用默认值可选字段、保留旧字段名；回归全部 W1–W8 测试；新增 PG 测试；文档/版本/接口 mapping 评审 |
| 外键/延迟约束复杂度 | `current_version_id` 与 `current_parser_run_id` 互指，需事务内先插后更新 | 使用 `DEFERRABLE INITIALLY DEFERRED` 约束；适配器以单事务写入；增加约束失败测试 |
| Evidence 泄漏/模型膨胀 | 现有 Admin 明确无 `/evidence`、无 Evidence 内容；设计容易误把 evidence JSON 入库 | 只存 `evidence_manifests` 摘要与路径/SHA；不增加 `/evidence`；Evidence 文件保留在交付包/Run 目录 |
| 复合 FK 与数据清理 | `ON DELETE RESTRICT` 防止误删历史 | 本地无删除接口；测试应验证历史不可被静默级联删除 |
| 备份/恢复未验证 | 本 T1 未执行任何备份或恢复演练 | 未来授权后按 §3 执行并保留 dump/hash/恢复日志；未验证前不宣称可恢复 |
| 迁移文件与代码不同步 | DDL 草案未来可能和适配器/模型字段不一致 | 将 DDL 纳入版本化 `database/migrations/`；以 schema 校验测试和迁移账本 `schema_migrations` 固定版本；每次变更需 Reviewer 复核 |
| 本地环境依赖 | Admin 目前无 PostgreSQL 驱动；未来新增 `psycopg` 需安装与许可 | 在 `pyproject.toml` 作为可选本地依赖声明；未来安装需在授权实施阶段执行并记录版本 |
| 配置/路径安全 | 原始 PDF 路径、run_dir、evidence 路径可能含本地敏感信息或路径穿越 | 数据库只存受控相对路径；应用层校验路径前缀与规范化；不把 Evidence/PDF 暴露为公开接口 |
| 时间/时区一致性 | Python UTC datetime 与 PostgreSQL 时区 | 全部 `timestamptz` 并显式 UTC；迁移/测试核对时区偏移 |

## 7. 未来验收核对项（供 T1 复核和后续阶段使用）

1. 迁移前只读基线与授权记录完整，无越权写操作。
2. 新库/角色/DDL 执行日志可复核，且未触碰既有数据库。
3. `schema_migrations`、对象清单、权限矩阵符合设计。
4. Admin 内存模式回归通过；新增 PG 适配器测试通过；重启后文档仍可查询。
5. 10 份文档成功/失败状态真实，Evidence 只存引用不存内容，产品主档无自动写入。
6. 备份 dump 可恢复至独立临时库，行数/约束/视图核对一致；回滚路径可执行且不触碰其它库。

> 本方案未执行任何步骤；当前仅完成 T1 只读审计与设计。