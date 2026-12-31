# S1-D 只读证据整理边界报告

| 字段 | 内容 |
|---|---|
| 报告日期 | 2026-12-31（Asia/Shanghai） |
| 工作名称 | `WO-MORRISHK-DSBIT-WO03-S1-D` 只读交付证据包整理准备 |
| 阶段状态 | `S1-D: NOT_GRANTED`（未改变授权状态；本包仅为 Owner 指示下的证据整理准备） |
| 本地包目录 | `E:\workspace\.scratch\wo-morrishk-dsbit-wo03-s1d-evidence-package-01` |
| 审核包目录 | 审核仓库 `esanwu-bot/morrishk-site-upgrade-review`，`reviewer_packets/20261231_WO-MORRISHK-DSBIT-WO03-S1-D_READONLY_EVIDENCE_PACKAGE`（独立新增审核提交，不修改既有目录） |

## 1. 本次实际执行的操作

1. 编写并运行本地只读核验脚本 `00_s1d_evidence_verify.py`：
   - 读取审核仓库 9 个审核包分支的 `git rev-parse`、`git log`、`git diff --name-status` 及目录内文件；
   - 复算各包根 `SHA256SUMS.txt`；
   - 复算 7 个本地证据集合清单；
   - 记录源码 worktree 的 HEAD、父提交与工作区状态。
2. 生成结构化核验结果 `01_s1d_evidence_inventory_and_hash_verification.json`。
3. 读取既有报告与清单，编写 S1-D 汇总文档 `00`～`07` 及 `08_SHA256SUMS.txt`。
4. 将本包作为独立审核包提交到审核仓库的新分支/提交，不改写既有审核提交与审核包（审核提交本身见审核仓库新增提交记录）。

## 2. 明确未执行的操作

| 操作 | 状态 |
|---|---|
| 连接 PostgreSQL 或任何数据库 | 未执行 |
| 执行 SQL、GRANT/REVOKE、DDL/DML、迁移、回滚、角色创建/修改 | 未执行 |
| 修改 `pg_hba.conf`、`postgresql.conf`、凭据或连接配置 | 未执行 |
| 修改 `dsbit_admin_local` 或隔离测试库任何数据/结构 | 未执行 |
| 修改业务源码仓库、源码提交、worktree 文件 | 未执行（仅只读 Git 查询） |
| 重跑 pytest、compileall、数据库验证、只读核查脚本 | 未执行（仅引用既有报告） |
| 修改既有审核包或既有审核提交 | 未执行（新包仅新增独立目录） |
| 变更 `S1-C-B`/`S1-C-C`/`S1-C-D`/`S1-D`/`S2–S5` 授权状态 | 未执行 |
| 启动 S2、OAuth/Keycloak/Scope/Client、Morrishk 业务代码修改、部署/外部网络开放 | 未执行 |

## 3. 核验结论

- 审核仓库 9 个审核提交均为相对父提交仅新增（0 修改/0 删除），父子关系线性连续，全部包根清单校验通过。
- 本地 7 个证据集合 SHA-256 清单全部通过：S1-A R3 `15/15`、S1-B1 `68/68`、S1-B2 `50/50`、S1-B2 LR `22/22`、S1-C-A 原始 `12/12`、补充 01 `13/13`、补充 02 `9/9`。
- 源码 worktree `E:\workspace\.scratch\dsbit-admin-wo03-s1a` 位于 `feat/wo-morrishk-dsbit-wo03-s1a` HEAD `35a8e8c6fe96869fb3b886d0abaa67945f903160`，工作区干净。
- 未发现需由本次整理修正的既有哈希失败；已保留所有遗留披露，并将 S1-C-A 状态保留为等待 Owner 最终验收。

## 4. 边界声明

本包不构成 `S1-C-B` 执行授权、`S1-D` 阶段验收、`S2–S5` 启动或任何数据库/认证/配置变更授权。审核完成后，S1-C-A 最终验收、S1-D 是否正式立项及 S2 启动条件由 Owner 另行决定。
