# Reviewer Request — WO-DSB-ADMIN-PDF-10-DOCUMENTS-INGESTION-01 Layer 1 Read-Only ACL Follow-up v3 (Offline Draft)

- 提交日期：2026-12-28
- 工单：`WO-DSB-ADMIN-PDF-10-DOCUMENTS-INGESTION-01`
- 补充核查任务：`WO-DSB-ADMIN-PDF-10-DOCUMENTS-INGESTION-01-LAYER1-READONLY-ACL-FOLLOWUP`
- 任务状态：`PROPOSED_NOT_APPROVED`（仅离线准备修订版，未连接 PostgreSQL、未执行 SQL、未修改数据库或配置）
- 审核仓库分支：`review/20261228-wo-dsb-admin-pdf-10-documents-ingestion-01-layer1-readonly-acl-followup-v3`
- 父提交：`55714558b5db8774249fc0d55214665455c57a5a`（v2 复核提交，本分支不修改 v2 包内容）
- 本次新增包目录：

`reviewer_packets/20261228_WO-DSB-ADMIN-PDF-10-DOCUMENTS-INGESTION-01-LAYER1-READONLY-ACL-FOLLOWUP-v3/`

## 1. 固定审核材料

包含：

- `WO-DSB-ADMIN-PDF-10-LAYER1-READONLY-ACL-FOLLOWUP-v3.sql`
- `SHA256SUMS-WO-DSB-ADMIN-PDF-10-LAYER1-READONLY-ACL-FOLLOWUP-v3.txt`
- `REVISION_NOTES_AND_STATIC_CHECK_v3.md`
- `.gitattributes`（`* -text`，保持文件字节不被 Git 规范化）

文件哈希（离线本地计算，等待 Reviewer 从固定提交独立复算）：

- SQL v3：`4c9ce8b3ea8eecd2bc5ec29766ed3c8645c63044e81c52ad5b30622c5c4e87f5`（17,719 字节，466 行）
- 清单文件：`7b26d2c0584f0061d86fabba14685da644603caf212e2017a8c5a03ef5b763f0`

v2 保持未修改：SQL v2 SHA-256 `a5e6eafc6a30109decf36c66ac2f6366b7b60eb3248a2e6882e0d2c7ad1c7c24`。

## 2. v3 仅修正 F-02 与 F-03

1. **F-02 角色成员关系完整性**：
   - 保留 `3a` 直接成员关系与 `admin_option` / `inherit_option` / `set_option` 查询；
   - 新增 `3b` 递归成员路径查询，覆盖两个方向：
     - `target_role_is_member_of_others`：目标角色直接或间接被授予其他角色（`target -> ... -> granted_role`）；
     - `other_roles_are_members_of_target`：其他角色直接或间接成为目标角色成员（`member_role -> ... -> target`）；
   - 使用 `path_oids` 防止环，输出 `target_role`、`direction`、`depth` 与 `membership_path`。
2. **F-03 分区索引统计**：
   - `5a` 对象汇总同时包含 `relkind = 'i'`（普通索引）与 `relkind = 'I'`（分区索引），并分别标记为 `index` / `partitioned index`；
   - 两者均计入 `object_count` 与 `non_expected_owner_count`。
3. **披露澄清（仅注释/标题）**：
   - 说明 `acl_source = 'stored_acl'` 仅表示目录 ACL 字段非 NULL，不能证明授权来源是人工 `GRANT` 还是创建对象时应用的默认权限；
   - 第 8 节标题与注释明确默认权限查询仅覆盖三个目标角色，不代表检查集群全部角色；
   - `pg_authid` 查询仍为 DBA-only 且仅返回 `password_is_null` 布尔值；
   - `pg_hba.conf`、`postgresql.conf`、SSL 配置和本机备份继续明确为 SQL 范围外的独立本机只读核查。

## 3. 请独立复核的重点

1. **固定提交与哈希**：从本分支固定提交读取 v3 文件，独立复算 SQL v3 SHA-256，并与清单和 v2 未修改声明核对。
2. **差异最小化**：确认相对 v2 仅对 F-02（递归成员关系查询）和 F-03（分区索引 `I`）及披露注释进行修改，不改变原有只读逻辑。
3. **只读属性**：确认仍有 `BEGIN TRANSACTION READ ONLY`、`dsbit_admin_local` 断言、`ON_ERROR_STOP`、最终 `ROLLBACK`；无 GRANT/REVOKE/DDL/DML/角色创建/配置修改。
4. **动态 SQL**：确认唯一 `\gexec` 仍仅生成只读 `SELECT` 或 `SELECT COUNT(*)`，使用 `%L`/`%I` 转义。
5. **边界**：确认 v3 仅为离线准备修订版，不代表已执行验证，也不构成 Owner 接受或执行授权。

## 4. 当前治理状态

- v2：`REVIEWED_WITH_DISCLOSURE`，仍为离线准备版本。
- v3：**离线准备修订版，待 Reviewer 复核，尚未冻结为执行版本**。
- 只读补充核查任务：`PROPOSED_NOT_APPROVED`。
- 数据库连接及 SQL 执行：`NOT_GRANTED`。
- ACL 变更：`NOT_GRANTED`。
- Layer 2：`NOT_GRANTED`。
- 整体 10-PDF 工单：`PROPOSED_NOT_APPROVED`；Stage B-1 继续冻结于 `55852f126d50971c67c42f0c2613ae585217adfd`。