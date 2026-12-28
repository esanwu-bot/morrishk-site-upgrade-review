# Reviewer Request — WO-DSB-ADMIN-PDF-10-DOCUMENTS-INGESTION-01 Layer 1 Read-Only ACL Follow-up v4 (Offline Draft)

- 提交日期：2026-12-28
- 工单：`WO-DSB-ADMIN-PDF-10-DOCUMENTS-INGESTION-01`
- 补充核查任务：`WO-DSB-ADMIN-PDF-10-DOCUMENTS-INGESTION-01-LAYER1-READONLY-ACL-FOLLOWUP`
- 任务状态：`PROPOSED_NOT_APPROVED`（仅离线准备修订版，未连接 PostgreSQL、未执行 SQL、未修改数据库或配置）
- 审核仓库分支：`review/20261228-wo-dsb-admin-pdf-10-documents-ingestion-01-layer1-readonly-acl-followup-v4`
- 父提交：`003ef74500d3e0f69b910522719475224640d49b`（v3 固定提交，本分支不修改 v3 包内容）
- 本次新增包目录：

`reviewer_packets/20261228_WO-DSB-ADMIN-PDF-10-DOCUMENTS-INGESTION-01-LAYER1-READONLY-ACL-FOLLOWUP-v4/`

## 1. 固定审核材料

包含：

- `WO-DSB-ADMIN-PDF-10-LAYER1-READONLY-ACL-FOLLOWUP-v4.sql`
- `SHA256SUMS-WO-DSB-ADMIN-PDF-10-LAYER1-READONLY-ACL-FOLLOWUP-v4.txt`
- `REVISION_NOTES_AND_STATIC_CHECK_v4.md`
- `.gitattributes`（`* -text`，保持文件字节不被 Git 规范化）

文件哈希（离线本地计算，等待 Reviewer 从固定提交独立复算）：

- SQL v4：`a67ddf2ddb2d6ef6a323ef528e669eb02185196e3dadf515350463ee312d8c46`（17,844 字节，467 行）
- 清单文件：`7264441508e7a78900a0a229d3879adae8a6508e40feaf74504c1863f7381174`

v3 保持未修改：SQL v3 SHA-256 `4c9ce8b3ea8eecd2bc5ec29766ed3c8645c63044e81c52ad5b30622c5c4e87f5`。

## 2. 背景：v3 执行结果 FAILED_STOPPED

- 固定 v3（commit `003ef745...`）在 Owner 授权下执行，执行前哈希匹配，SQL 未修改。
- psql 退出码 3；脚本仅执行到 `3a`，`3b` 查询解析阶段报错：
  `ERROR: syntax error at or near "current_role"`
  （`current_role` 为 PostgreSQL 保留关键字，不能作为未引用的 CTE 列名）。
- `3b`–`11` 未执行；事务处于 `READ ONLY`，会话终止后事务中止/回滚，未发生写入。
- 本次失败不构成完整 ACL 核查；v3 执行授权不自动延伸到 v4。

## 3. v4 仅做最小执行修复

1. 仅将 `3b` 的递归 CTE 列名 `current_role` 改为非保留名称 `current_role_name`（`out_paths`、`in_paths` 两处列名）。
2. 对递归路径中的角色名称显式使用 `::text`：
   - `out_paths` 锚点 `t.role_name::text`、递归项 `granted_role.rolname::text`；
   - `in_paths` 锚点 `t.role_name::text`、`member_role.rolname::text`；递归项 `member_role.rolname::text`。
3. 仅更新版本头注释。
4. 未改动其他 SQL 查询、权限逻辑、执行保护、事务控制或核查范围。

## 4. 请独立复核的重点

1. **固定提交与哈希**：从本分支固定 Commit 读取 v4 文件，独立复算 SQL v4 SHA-256 并核对清单及 v3 未修改声明。
2. **最小差异**：确认相对 v3 仅有 `current_role` → `current_role_name`、相关角色名称 `::text` 显式转换及版本注释变化。
3. **只读属性**：确认仍有 `ON_ERROR_STOP`、`dsbit_admin_local` 断言、`BEGIN TRANSACTION READ ONLY`、最终 `ROLLBACK`；无写入、DDL、DML、权限或配置修改。
4. **动态 SQL**：确认唯一 `\gexec` 仍仅生成只读 `SELECT` / `SELECT COUNT(*)`，`%L` / `%I` 转义保持。
5. **边界**：确认 v4 仅为离线修订，未连接 PostgreSQL、未执行 SQL；v4 执行需另行 Owner 授权。

## 5. 当前治理状态

- v3 SQL：`REVIEWED_WITH_DISCLOSURE`，执行结果 `FAILED_STOPPED`，保留不变。
- v4 SQL：**离线修订版，待 Reviewer 复核，尚未执行**。
- 只读补充核查任务：`PROPOSED_NOT_APPROVED`。
- v4 执行授权：`NOT_GRANTED`。
- ACL 变更：`NOT_GRANTED`。
- Layer 2：`NOT_GRANTED`。
- 整体 10-PDF 工单：`PROPOSED_NOT_APPROVED`；Stage B-1 继续冻结于 `55852f126d50971c67c42f0c2613ae585217adfd`。