# DR 执行报告 — WO-DSB-MORRISHK-DISASTER-RECOVERY-01

| 项 | 内容 |
|---|---|
| 工单 | `WO-DSB-MORRISHK-DISASTER-RECOVERY-01` |
| 授权 | `OWNER_AUTHORIZED_FOR_ONE_RUN`（本次单次执行） |
| 执行日期 | 2027-01-02（Asia/Shanghai） |
| 灾备批次目录 | `H:\backup\DsBit-Morrishk-Disaster-Recovery\batch_20270102_155500` |
| 灾备状态 | **`BACKUP_VERIFIED`** |
| Skill 状态 | **`PACKAGED_AND_TESTED`**（测试 10 passed / 3.03s） |
| PM 同步 | **`BLOCKED`**（详见 `DR_PM_SYNC_REPORT.md`） |
| 最终 Owner 验收 | 待提交证据后决定 |

## 1. 灾备结果（与“文件已复制”区分）

- 资产数：**106**（DsBit 13、Morrishk 73、evidence 19、workspace 1；其中 Git 仓库/工作树 86 个）
- 备份文件数（不含 `BACKUP_MANIFEST.json` 与 `SHA256SUMS.txt`）：**49,119**
- 备份总字节数：**2,637,425,202 bytes（2,515.25 MB）**
- SHA-256 清单条目：**49,120**（覆盖批次目录除 `SHA256SUMS.txt` 自身外全部文件，含 manifest）
- 独立全量校验：`verify_sha256.py` 逐条重算 **49,120** 项，`errors=[]`，`all_ok=true`
- 复制失败：**0**（首次因 Windows 260 字符路径限制失败 2,039 个文件，改用 `\\?\` 扩展路径后全部重试成功）
- 源漂移：**0**
- 敏感文件名排除：初始计数 105（其中 4 个 `.env.example` 模板经规则修订后纳入备份）
- 敏感内容隔离（`NOT_BACKED_UP`）：**1** 个文件，未进入备份包
- 复制后备份包复扫命中：**0**（目标零命中）
- 抽样/完整性验证：SHA 全量校验通过；主仓库 HEAD/分支与源一致；批内 skill 测试文件/报告可读取

### 交付物（批次目录顶层）

| 文件 | 说明 |
|---|---|
| `BACKUP_MANIFEST.json` | 资产、49,119 文件逐项 size/sha256、状态、重试/隔离/校验记录（约 12.8MB） |
| `SHA256SUMS.txt` | 49,120 行 SHA-256 清单（含 manifest，不含自身） |
| `SENSITIVE_SCAN_REPORT.md` / `.json` | 敏感哨兵扫描报告（隔离 1、复扫 0） |
| `GIT_AND_WORKTREE_STATE.json` / `.txt` | 86 个 Git 仓库/工作树 branch/HEAD/status/未提交 diff 摘要 |
| `RECOVERY_INDEX.md` | 资产索引与恢复入口 |
| `RESTORE_GUIDE.md` | 恢复步骤、校验前置、worktree 修复、边界 |
| `BACKUP_EXECUTION_REPORT.md` / `BACKUP_LOG.txt` | 执行结果与边界 |
| `skill/dsbit-morrishk-disaster-recovery/` | 可复用 Skill 源文件（`SKILL.md`、`scripts/dr_backup.py`、`tests/test_dr_backup.py`、`TEST_REPORT.md`） |
| `DsBit/`、`Morrishk/`、`evidence/`、`workspace/` | 仓库/工作树、证据/交付包、当前工作文档 |

## 2. 灾备范围

- **主仓库**：`E:\workspace\icpdf-extractor`、`E:\workspace\独立站\morrishk-site`、`E:\workspace\独立站\morrishk-site-upgrade-review`（含 `.git` 完整元数据与未提交/未跟踪工作）。
- **活跃 linked worktrees**：自动发现上述仓库在 `E:\workspace` 下存在且非 prunable 的工作树（83 个；含 P5–P8 审核工作树、product-query 工作树等），排除 Temp/F 盘。
- **证据与交付包（19 个 `.scratch` 目录）**：P5–P8、product-read P1/P3/P4、Keycloak client 证据、JWT claims review、Q10c brief、product-query delivery/acceptance/check、xgpmsys sync 证据、n6b-evidence。
- **当前工作文档**：`d:\Documents\Trae-CN\temp_20261229_01` 顶层工作文件（不含 `.screenshots`、`skills` 目录）。
- **非敏感配置模板**：4 个 `.env.example`（DsBit、Morrishk、frontend、review research POC）已纳入，均为占位模板，经扫描无真实凭据。
- **排除**：`vendor/node_modules/.venv/runtime/runs/workbench/lake/uploads/storage/logs/tmp/cache` 等可重生成/运行数据目录；`*.secret`、`*.pem`、`*.key`、`*.mv.db`、`*.sqlite`、`*.db`、`*.dump` 等敏感/数据文件；Keycloak H2/Secret 目录、数据库、真实业务数据与敏感日志均未纳入。

## 3. 边界遵守

- 唯一写入目录：`H:\backup\DsBit-Morrishk-Disaster-Recovery\batch_20270102_155500`；未覆盖/清理该根下既有目录与文件；未写入 `H:\morrishk_backup`、`H:\DsBit-Validation-Recovery\WP-06-02` 或 `H:\backup` 其他位置。
- 未修改业务仓库、数据库、Schema、Keycloak、Secret、生产配置；未清理/删除/移动任何源目录。
- 既有服务未停止/重启：Ds Bit API PID `78144`、Keycloak PID `28728`、Morrishk BFF PID `101644` 均保持运行。
- 未访问生产数据；未部署、未创建 PR 或合并。
- 未读取/输出/复制 Secret/Token/密钥到证据或备份包；唯一被识别为含本地默认口令赋值的 patch 文件已隔离且未纳入备份。

## 4. 关键披露（详见 `DR_BOUNDARY_AND_DISCLOSURES.md`）

1. **PM 同步 BLOCKED**：xgPmSys 未在 8000 运行（被 Ds Bit API 占用）；临时本地只读辅助实例（8001）查询 41 个工单，不存在 `WO-DSB-MORRISHK-DISASTER-RECOVERY-01`；既有豆包 Skill 不允许新建 PM 工单或直接改库，未写入任何 PM 记录。辅助实例已停止。
2. **敏感隔离 1 文件**：`xgpmsys-mcp-001-review-push/.../xgPmSys-changes-713d3ac-to-a515bb0.patch` 含 `XGPMS_DEFAULT_PASSWORD=` 本地默认口令赋值，已隔离为 `NOT_BACKED_UP`，未进入备份包；备份包复扫 0 命中。
3. **长路径重试**：首次复制因 Windows 260 字符路径限制失败 2,039 个文件；改用 `\\?\` 扩展路径后全部成功（0 失败）。
4. **验证副作用与恢复**：校验期间在备份副本上执行 `git status` 曾刷新 3 个主仓库 `.git/index` 的 stat cache；已从源仓库恢复原始 index 字节，恢复后哈希与清单一致，最终全量 SHA 校验 49,120 项全部通过（0 错误）。
5. **哨兵规则**：初始 4 个命中中 3 个为显式合成测试标记（`IDP_ACCESS_SECRET_MARKER`、`invalid-synthetic-token`），修订规则后复扫为 0 并纳入；1 个真实默认口令赋值 patch 保持隔离。`.git` pack 二进制未做内容正则扫描。
6. **不包含项**：依赖目录（vendor/node_modules/.venv 等）与运行数据（runs/workbench/lake 等）未备份；Keycloak 数据/Secret、数据库、真实业务数据未备份；恢复代码后需重建依赖。
7. **审核工作树**：用于本次交付的 `wo-dsb-morrishk-disaster-recovery-01-review` 工作树在灾备完成后创建，不在本次批次内。
8. **测试结果独立验收**：灾备 `BACKUP_VERIFIED` 与 Skill `PACKAGED_AND_TESTED` 分别验收，互不替代。
