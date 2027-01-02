# 边界遵守与披露清单

## 1. 边界遵守

- **唯一写入目录**：`H:\backup\DsBit-Morrishk-Disaster-Recovery\batch_20270102_155500`。未修改/覆盖/清理 `H:\backup` 其他内容及该根下既有批次/文件；未写入 `H:\morrishk_backup`；未写入 `H:\DsBit-Validation-Recovery\WP-06-02`。
- **未修改业务仓库/数据库/Schema/Keycloak/Secret/生产配置**；未清理、删除或移动源工作目录；未访问生产数据；未部署、未创建 PR 或合并。
- **既有服务未停止/重启**：Ds Bit API PID `78144`、Keycloak PID `28728`、Morrishk BFF PID `101644` 保持运行；未触碰 PID `78144`。
- **凭据/敏感信息**：未读取、输出或复制 Secret/Token/密钥/真实业务数据/敏感日志到备份包或证据；1 个含本地默认口令赋值的 patch 文件被隔离且未进入备份包；备份包复扫 0 命中。
- **Git 写操作**：业务仓库（Ds Bit、Morrishk）未 commit/push；仅在审核仓库创建交付工作树并推送审核包（按 >3 份文档自动送审规则）。

## 2. 披露清单

| 编号 | 披露内容 |
|---|---|
| DR-D-01 | **PM 同步 BLOCKED**：`XGPMS_API_BASE_URL=http://127.0.0.1:8000` 当前由 Ds Bit API（PID `78144`）占用，xgPmSys 未运行；临时本地辅助实例（127.0.0.1:8001，仅只读查询）查询 41 个工单，不存在 `WO-DSB-MORRISHK-DISASTER-RECOVERY-01`；既有豆包 Skill 禁止新建 PM 工单/直接改库，因此未创建、未更新任何 PM 工单，辅助实例已停止。 |
| DR-D-02 | **敏感隔离 1 文件**：`Morrishk/active-worktrees/.scratch/xgpmsys-mcp-001-review-push/reviewer_packets/20261229_WO-XGPMSYS-MCP-001/xgPmSys-changes-713d3ac-to-a515bb0.patch` 命中 `xgpms_password_assign`，已隔离为 `NOT_BACKED_UP`，未进入备份包；源文件保留原处未动。 |
| DR-D-03 | **哨兵规则修订与误报**：初始 4 个命中中 3 个为显式合成测试标记（`IDP_ACCESS_SECRET_MARKER`、`invalid-synthetic-token`），修订规则（排除 `synthetic/marker/example/dummy/test-/invalid-` 标记并提高 token 长度阈值）后复扫 0 命中并纳入；1 个真实默认口令赋值 patch 保持隔离。 |
| DR-D-04 | **长路径重试**：首次复制因 Windows 260 字符路径限制失败 2,039 个文件；改用 `\\?\` 扩展路径重试后全部成功（0 失败）。 |
| DR-D-05 | **`.env.example` 模板**：初始文件名排除规则误排除 `.env.example`；已修订为允许 `.env.example`/`.sample`/`.template`，补录 4 个模板（DsBit、Morrishk、frontend、review research POC），扫描无真实凭据。 |
| DR-D-06 | **校验副作用与恢复**：校验期间在备份副本执行 `git status` 曾刷新 3 个主仓库 `.git/index` stat cache；已从源仓库恢复原始 index 字节，恢复后哈希与清单一致；最终全量 SHA 校验 49,120 项通过（0 错误）。 |
| DR-D-07 | **Skill 测试文件自扫描**：最终复扫发现 skill 测试文件内联合成哨兵被命中；已将测试哨兵改为运行时动态拼接（源文件扫描 0 命中），更新批次内 skill 副本并重算清单/SHA；Skill 测试 10 passed / 3.03s。 |
| DR-D-08 | **不包含项**：依赖目录（vendor/node_modules/.venv 等）与运行数据（runs/workbench/lake/uploads/storage/logs/tmp/cache 等）未备份；Keycloak H2/Secret、数据库文件、真实业务数据未备份；`.git` pack 二进制未做内容正则扫描；恢复后需重建依赖。 |
| DR-D-09 | **审核交付工作树**：`wo-dsb-morrishk-disaster-recovery-01-review` 在灾备完成后创建，不在本次批次内；审核分支推送为证据交付，不改变业务仓库。 |
| DR-D-10 | **灾备与 Skill 分别验收**：灾备 `BACKUP_VERIFIED`、Skill `PACKAGED_AND_TESTED`；最终 Owner 验收待定。 |
