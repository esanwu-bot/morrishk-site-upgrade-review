---
name: dsbit-morrishk-disaster-recovery
description: 对 DsBit / Morrishk 本地工作区执行可复核灾备：白名单目标路径、DRY_RUN 默认、逐次 Owner 授权、敏感信息哨兵扫描、Git/worktree/证据/交付包备份、SHA-256 清单与恢复索引。当用户要求“灾备 / Disaster Recovery / 备份 DsBit Morrishk 工作区 / 生成灾备包”时使用；不用于修改业务代码、数据库、Keycloak、服务或清理源数据。
---

# DsBit / Morrishk Disaster Recovery Skill

## 安全边界（硬性）

- **默认 `DRY_RUN`**：不传 `--mode execute` 只输出计划，不写任何文件。
- **每次真实执行必须获得当次 Owner 授权**：`--owner-authorization` 必须同时包含工单号 `WO-DSB-MORRISHK-DISASTER-RECOVERY-01` 与 `OWNER_AUTHORIZED_FOR_ONE_RUN`，否则脚本 `BLOCKED`。
- **目标路径白名单**：只允许 `--target-root H:\backup\DsBit-Morrishk-Disaster-Recovery`；拒绝 `H:\morrishk_backup`、`H:\DsBit-Validation-Recovery\WP-06-02` 以及任何逃逸路径。
- **不覆盖旧批次**：每次在目标根下新建 `batch_YYYYMMDD_HHMMSS`；若目录已存在立即 `BLOCKED`。
- **不删除/移动源数据、不清理旧备份、不修改业务仓库/数据库/Schema/Keycloak/Secret/生产配置、不启停服务**。
- **不备份** Secret/Token/密钥/真实业务数据/敏感日志；按文件名排除并在复制前后执行内容哨兵扫描；命中文件隔离且不纳入备份，目标零命中。
- **不把单次批次状态伪装成通用成功**：每次输出独立状态 `BACKUP_VERIFIED` 或 `BLOCKED`，并列出失败/隔离/漂移项。

## 输入参数

| 参数 | 说明 | 默认 |
|---|---|---|
| `--mode` | `dry-run` 或 `execute` | `dry-run` |
| `--target-root` | 白名单目标根目录 | `H:\backup\DsBit-Morrishk-Disaster-Recovery` |
| `--batch-id` | 批次目录名（必须不存在） | `batch_<本地时间>` |
| `--owner-authorization` | execute 必填：当次 Owner 授权声明 | 无 |
| `--skill-dir` | 随批次备份的 Skill 目录 | 当前 Skill 根目录 |

## 执行流程

1. **DRY_RUN 预检**：
   ```powershell
   python scripts/dr_backup.py --mode dry-run
   ```
   核对资产清单、预计文件数/字节数、敏感文件名排除计数与隔离命中（应为 0）。
2. **真实执行（须 Owner 当次授权）**：
   ```powershell
   python scripts/dr_backup.py --mode execute --batch-id batch_YYYYMMDD_HHMMSS `
     --owner-authorization "WO-DSB-MORRISHK-DISASTER-RECOVERY-01 OWNER_AUTHORIZED_FOR_ONE_RUN"
   ```
3. **复核**：检查退出码（0=`BACKUP_VERIFIED`，2=`BLOCKED`）与批次目录中的：
   - `BACKUP_MANIFEST.json`（资产、文件数、字节数、SHA-256、状态）
   - `SHA256SUMS.txt`（除自身外全部文件）
   - `SENSITIVE_SCAN_REPORT.md` / `.json`（零命中要求）
   - `GIT_AND_WORKTREE_STATE.json` / `.txt`
   - `RECOVERY_INDEX.md`、`RESTORE_GUIDE.md`、`BACKUP_EXECUTION_REPORT.md`
   - `skill/`（随包 Skill 源文件与测试）
4. **恢复**：仅按 `RESTORE_GUIDE.md` 在 Owner 另行授权的恢复目标执行；不得覆盖原工作区。

## 备份范围（可调整）

- 主仓库：`E:\workspace\icpdf-extractor`、`E:\workspace\独立站\morrishk-site`、`E:\workspace\独立站\morrishk-site-upgrade-review`。
- 活跃 linked worktrees：自动发现上述仓库在 `E:\workspace` 下存在且非 prunable 的工作树（排除 Temp/F 盘）。
- 证据与交付包：`.scratch` 下 P5–P8、product-read、Keycloak client、JWT claims、Q10c、product-query delivery/acceptance、xgpmsys sync 等精选目录。
- 当前工作文档：`d:\Documents\Trae-CN\temp_20261229_01` 顶层文件。
- 排除：`vendor/node_modules/.venv/runtime/runs/workbench/lake/uploads/storage/logs/tmp/cache` 等运行/重生成目录；`.env*`、`*.secret`、`*.pem`、`*.key`、`admin-password.txt`、`*.mv.db`、`*.sqlite`、`*.db`、`*.dump` 等敏感/数据文件；`workspace` 的 `.screenshots` 与 `skills` 目录。

## 失败处理

- 单文件复制失败：记录到 `failed_files` 与 `manifests/run_summary.json`，整体 `BLOCKED`，不得擅自扩大范围或改用其他盘符。
- 敏感命中：隔离文件（不复制），记录路径与命中模式，整体 `BLOCKED`，不得将命中文件纳入备份。
- 源漂移：复制前后文件数/字节数不一致的资产记入 `source_drift_assets`，整体 `BLOCKED`。
- 批次已存在/目标越界/缺少授权：立即 `BLOCKED`，不写任何文件。

## 测试

```powershell
python -m pytest -q tests/test_dr_backup.py
```

测试覆盖：DRY_RUN 不落盘、无授权拒绝、非白名单/禁止路径拒绝、覆盖旧批次拒绝、敏感文件/内容隔离、成功执行与 SHA 校验、失败场景不扩大范围。
