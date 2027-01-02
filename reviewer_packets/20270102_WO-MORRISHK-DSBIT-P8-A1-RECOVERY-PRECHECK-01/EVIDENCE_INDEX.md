# EVIDENCE INDEX — WO-MORRISHK-DSBIT-P8-A1-RECOVERY-PRECHECK-01

- 工单：`WO-MORRISHK-DSBIT-P8-A1-RECOVERY-PRECHECK-01`
- 方式：只读静态审查与元数据/哈希核对；不含 Secret/凭据内容；历史 PID/端口仅作历史证据。

## 1. 原始交付包证据

- 路径：`C:\Users\Administrator\Doubao\chats\2026-12-22\new-chat\DsBit-Keycloak-Local`
- Git HEAD：`abae2188601660bea2aa4eb02db6931755f76ee1`（分支 `review/20261225-keycloak-local-deploy-01`，工作区干净）
- 历史提交：`6721ff73a2f15245b92777e4eb4b36766c216673`（2026-12-25 13:14:13 原始交付）→ `abae218...`（2026-12-25 13:42:57 KCF-01～KCF-04 整改）
- TRAE 执行报告记载 SHA256SUMS.txt 39 项逐项实测 39/39 一致，状态 REPORTED；Doubao 独立复算其中 26 项，结果 CONFIRMED / 26_OF_26_MATCH；其余 13 项的独立哈希及处理方式为 NOT_VERIFIED。详见 DOUBAO_SHA256_VERIFICATION_SCOPE_CLARIFICATION.md。
- **补充说明引用（Doubao SHA256 核验口径）**：见 `DOUBAO_SHA256_VERIFICATION_SCOPE_CLARIFICATION.md`。Doubao 此前实际复算 26 项，结果 `CONFIRMED / 26_OF_26_MATCH`；其余 13 项为清单条目，此前未读取、未计算 SHA-256，其独立哈希及处理方式 `NOT_VERIFIED`；TRAE 报告的 39/39 属执行方报告结果，状态 `REPORTED`；两次核验针对同一目录、同一 HEAD、同一清单，差异源于核验策略；F: Secret/H2 不属于这 39 项且未重新读取（`NOT_VERIFIED`）。该引用不改写原执行结果，不改变 A1 `BLOCKED` 结论。
- 状态口径：26 项 `CONFIRMED / 26_OF_26_MATCH`；TRAE 39/39 `REPORTED`；13 项独立哈希及处理方式 `NOT_VERIFIED`；F: Secret/H2 未读取，`NOT_VERIFIED`；A1 实际恢复 `BLOCKED / NOT_GRANTED`；P9 `NOT_GRANTED`。

| 文件 | SHA256 | 状态/用途 |
|---|---|---|
| `scripts\common.ps1` | `ed8eecfe5661cb86dd075f7062d11021be78fb756ade5005f7649afc6e940ca9` | 已静态审查；`PASS_WITH_DISCLOSURE` |
| `scripts\start-keycloak.ps1` | `f0b2d9015a86fc35f240ceba9f3fc1b71e09011f82027de96996223a1c8ca7f1` | 已静态审查；`PASS_WITH_DISCLOSURE`（前置条件需补齐） |
| `scripts\stop-keycloak.ps1` | `9aab8f21852a2a1c2a7d0a16b7557990556e57e031215d28b72947e844d88d51` | 已静态审查；`BLOCKED`（缺 `pwsh.exe`） |
| `scripts\status-keycloak.ps1` | `7f2ace8fbcdf6ab3f89a1da17b43016609a6d197aa1bdec397c9be4da659950c` | 已静态审查；`PASS_WITH_DISCLOSURE` |
| `scripts\configure-keycloak.py` | `9cd4ca888b71c7ec600779f13b8287adccf56359c675f622f70a1ab768e00e61` | 已静态审查；变更型，A1 不应运行 |
| `scripts\backup-keycloak.ps1` | `40f88f1cf81d8e9e41df8dfbf3ec290c946d2cfa3e683fa79d8a35a4e594b82e` | 已静态审查；作为完整冷备份 `BLOCKED` |
| `scripts\restore-keycloak.ps1` | `914e4ed7ddf5789345ba00062705e206332bad1b38761fd7f99886c360f3a041` | 已静态审查；数据级恢复，`PASS_WITH_DISCLOSURE` |
| `config\keycloak-local-reference.conf` | 见 SHA256SUMS | 已读；运行参数参考 |
| `README.md`、`docs\deployment.md`、`docs\operations.md`、`docs\oauth2-configuration.md`、`docs\acceptance-report.md`、`docs\sensitive-scan.md` | 见 SHA256SUMS | 已读；部署/运维/验收/安全扫描说明 |
| `evidence\configuration_summary.json`、`KC-14_operations_backup_restore.json`、`KC-10_persistence.json`、`KCF-03_stale_pid_guard.json`、`version_and_download.json` | 见 SHA256SUMS | 已读；历史验收证据（非当前实测） |

未逐行审计：`scripts\acceptance-test.py`、`browser-admin-check.*`（仅哈希/元数据；非本工单重点恢复脚本）。

## 2. F: 实例只读元数据证据

- 原始元数据快照：`E:\workspace\.scratch\wo-morrishk-dsbit-p8-a1-recovery-precheck-01\f_inventory_raw.json`（本轮只读采集）。
- 关键事实：
  - `F:\DsBit-Keycloak\app\keycloak-26.8.4`：502 文件 / 190,781,099 B；`version.txt` 26 B，SHA256 `c4ef8d2c660040882a5bceae46b482f742d98e486c33b4f1e82cc12a0ec04eab`；`bin\kc.bat` 存在；`conf\keycloak.conf` 1,151 B，SHA256 `c0eafd9c9206908250f587940a4cce870251c53a56590a8263dc40068510e0d3`。
  - `data\keycloak\dsbit_auth.mv.db`：2,072,576 B，mtime 2026-12-25 13:48:29；`dsbit_auth.trace.db`：135,394 B，mtime 12:50:48；未读取 H2 内容。
  - `secrets\local-secrets.env`：386 B，mtime 13:40:32；ACL 仅 SYSTEM+Administrator；未读内容、未计算 SHA256。
  - `backups\keycloak-backup-acceptance.zip`：419,289 B，SHA256 `5bb906cb8482496584ba8ff6945ca971d90a42838d576d00527a005f73a650ad`，与 `.sha256` 一致；归档仅 H2/trace+manifest；manifest 记录 H2 2,076,672 B / sha256 `136d5784...`；备份早于当前 H2 最后写入。
  - `F:\DsBit-Keycloak\scripts`、`docs` 不存在。
  - `run\bootstrap.done` 0 B（12:34:21）；`run\keycloak.pid` 8 B（13:41:50，历史 stale PID）；`logs` 4 文件（仅元数据）。
  - 依赖：`JAVA_HOME=D:\Program Files (x86)\java\jdk-17.0.20.1+1`，`java.exe` 存在；`pwsh.exe` 不在 PATH，常见路径不存在；仅 Windows PowerShell 5.1。
  - 磁盘：F: 可用约 154.82 GB；H: 可用约 55.18 GB。
  - ACL：根/data/app/logs/run 及 `H:\backup\DsBit-Morrishk-Disaster-Recovery` 含 `Authenticated Users:(M)`/`BUILTIN\Users:(RX)`；`secrets`/`backups` 仅 SYSTEM+Administrator。

## 3. 历史恢复与决策证据（既有记录，本轮未重测）

| 证据 | 路径/标识 | 使用方式 |
|---|---|---|
| Issuer 根因 packet | 审核仓库 commit `9cfeabcdc0e5c277f4a97029307df70952e6b491`（`reviewer_packets/20270102_WO-MORRISHK-DSBIT-P8-ISSUER-ROOT-CAUSE-01/`） | D1 根因/D2 原始方案/D3 探测与备份记录；历史证据 |
| 恢复决策分析 packet | 审核仓库 commit `45a44a9`（分支 `review/20270102-wo-morrishk-dsbit-p8-issuer-baseline-recovery-decision-01`） | 前序结论：有条件首选 A1、恢复能力 `NOT_VERIFIED`、决策 `NOT_DECIDED` |
| 原交付验收记录 | `docs\acceptance-report.md`、`KC-14_operations_backup_restore.json`、`KC-10_persistence.json`、`KCF-03_stale_pid_guard.json` | 2026-12-25 历史 14 PASS；KC-14 历史备份/恢复 exit 0；KCF-03 stale PID 防护；**不代表当前能力已验证** |
| D3 终态记录 | 根因 packet D3：2027-01-02 18:21 三服务停止（Owner 确认关闭 TRAE） | 仅历史记录；本轮未做端口/进程检查 |
| 版本/下载记录 | `evidence\version_and_download.json` | Keycloak 26.8.4 ZIP 174,090,487 B、Temurin 17.0.20.1 等历史证据 |

## 4. 本轮交付文件与校验

- 工作目录：`E:\workspace\.scratch\wo-morrishk-dsbit-p8-a1-recovery-precheck-01\`
- 交付：`EXECUTION_REPORT.md`、`SCRIPT_STATIC_REVIEW.md`、`SCRIPT_RISK_REGISTER.md`、`F_INSTANCE_READ_ONLY_INVENTORY.md`、`COLD_BACKUP_PLAN.md`、`ROLLBACK_PLAN.md`、`OWNER_DECISION_REGISTER.md`、`EVIDENCE_INDEX.md`、`SHA256SUMS.txt`
- 补充归档：`DOUBAO_SHA256_VERIFICATION_SCOPE_CLARIFICATION.md`（工单 `WO-MORRISHK-DSBIT-P8-A1-PRECHECK-DOUBAO-CLARIFICATION-ARCHIVE-01`；仅文档归档，不改变 A1 `BLOCKED`）
- 审核包（如推送）：`reviewer_packets/20270102_WO-MORRISHK-DSBIT-P8-A1-RECOVERY-PRECHECK-01/`，分支 `review/20270102-wo-morrishk-dsbit-p8-a1-recovery-precheck-01`（仅审核仓库；不触碰业务仓库）。

## 5. 未执行/未验证清单

- 未执行任何脚本（含 dry-run）；未启动/停止/重启服务；未执行备份/恢复/解压/导入；
- 未读取 H2 内容、Secret 内容或凭据；未调用 Admin REST；未做 HTTP/Discovery/JWKS 探测；
- 未做当前端口/进程/服务检查（当前运行状态 `NOT_VERIFIED`）；
- 未修改 F:/E:/H: 任何文件、配置、ACL、环境变量；未修改业务代码/契约/Schema/业务仓库；未修改 xgPmSys；
- 未创建完整冷备份；未验证当前恢复能力；未进入 A1 实际恢复或 P9。
