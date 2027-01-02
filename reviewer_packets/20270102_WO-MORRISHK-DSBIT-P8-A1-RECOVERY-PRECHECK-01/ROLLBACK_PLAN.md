# ROLLBACK PLAN — A1 恢复失败回滚方案设计

- 工单：`WO-MORRISHK-DSBIT-P8-A1-RECOVERY-PRECHECK-01`
- 性质：设计文档；**本工单未执行任何恢复/回滚/启停/端口检查**
- 目标基线：`http://127.0.0.1:8081/realms/dsbit-business-api`（不得以 `dsbit-business-api-local` 替代）
- 原则：**脚本存在 ≠ 恢复能力已验证**；历史 KC-14 成功仅为历史证据；当前恢复能力 `NOT_VERIFIED`。

## 1. 回滚步骤分类说明

| 分类 | 含义 |
|---|---|
| **A. 已有文件/历史记录支持** | 有脚本/文档/历史验收记录证明曾存在或曾执行，但当前未重新验证 |
| **B. 仅理论设计、尚未验证** | 本工单设计的安全步骤，未执行/未演练 |
| **C. 必须另行授权才能执行** | 涉及停止/启动/写 H:/复制 Secret/修改 ACL/调用 Admin REST/恢复等，均不在本工单授权内 |

## 2. 完整失败回滚路径（10 项要求）

### 2.1 恢复前保护 F: 原始数据（B + C）

1. 在**任何**启动/恢复动作前，先按 `COLD_BACKUP_PLAN.md` 完成完整冷备份并验证（app + 活动 H2/trace + 交付包固定提交 + `bootstrap.done` + 独立 Secret 受限副本 + 文件级 SHA256 清单）；未完成不得开始 A1。
2. 保留 `F:\DsBit-Keycloak\data\keycloak` 原始目录不动；冷备份只读复制，不在源目录写临时文件。
3. 记录恢复前状态：H2 大小/mtime/SHA256、`secrets` 元数据/ACL（不读内容）、app/package 哈希、历史 stale PID 文件存在性（不作为当前进程证据）。
4. 保留历史 `pre-restore-*` 与旧 acceptance zip 不删除、不覆盖；明确它们**不是**本次恢复前的完整冷备份。

### 2.2 确认目标进程与文件无并发写入（A 部分 + C）

1. 执行前在授权窗口检查 F: home 的 Java/launcher 进程（命令行归属校验）、8081 监听归属、H2 文件锁；本轮禁止检查，当前状态 `NOT_VERIFIED`。
2. 如需停止 F:：必须使用修复/确认后的优雅停止路径（`pwsh.exe` 可用，SR-01）；要求输出 `sent_ctrl_c_pid`、`closed_launcher_pid`，不得出现 `graceful_shutdown_incomplete_fallback_force=true`。
3. 若仅发生强制终止：中止后续步骤，不把当前 H2 当作一致状态；保留现场并上报 Owner。
4. 停止后等待并两次检查 `dsbit_auth.mv.db` 大小/mtime 稳定、无 Java 进程、无 8081 F: 监听；确认无其他进程（E:/脚本/备份）写入 F: 数据目录。
5. 启动/恢复期间不并发运行 `backup-keycloak.ps1`、`restore-keycloak.ps1`、`configure-keycloak.py`、`start-keycloak.ps1` 多次调用。

### 2.3 隔离失败恢复产生的数据（B + C）

1. 任何失败启动/失败恢复后的 `data\keycloak` 不直接覆盖原始冷备份；移动到带时间戳的隔离目录（如 `data\keycloak.recovery-failed-<timestamp>` 或保留脚本生成的 `keycloak.pre-restore-<timestamp>`），目录 ACL 限制为 SYSTEM+Administrator。
2. 保留失败目录与日志（日志仅受限读取，不输出 Secret），记录失败时间、步骤、退出码、错误摘要；不删除失败现场。
3. 若失败发生在 `restore-keycloak.ps1` 的“移动旧 data → 复制恢复数据”之间，保留 `pre-restore` 目录，不重复覆盖；按 §2.4 处理。
4. 不在 F: 内保留未受控的多份 H2 副本；历史备份目录保持原位不动。

### 2.4 恢复原始 H2 与配置（A + B + C）

**已有文件/历史记录支持（A）**：
- `docs/operations.md` 提供手工回滚：停止 Keycloak → 将恢复后/失败 data 移走 → 将 `data\keycloak.pre-restore-<ts>` 改回 `data\keycloak` → 启动；历史 KC-14 曾验证 restore 后健康/Realm/Client/Token 正常。
- `restore-keycloak.ps1` 会保留 pre-restore 目录；`backup-keycloak.ps1` 生成的 zip 有外层 SHA256 与 manifest。

**仅理论设计、尚未验证（B）**：
1. 停止并确认无 F: Java（§2.2，需先解决 SR-01）；
2. 若当前 data 为失败状态：移动/重命名隔离，不删除；
3. 从已验证冷备份恢复：
   - 复制冷备份的 `data\keycloak\dsbit_auth.mv.db` 与 `trace.db` 到 `data\keycloak`（保持目录 ACL/权限；先校验副本 SHA256 与冷备份清单一致）；
   - 如 `app\keycloak-26.8.4` 未被修改则保持原位；若被修改/损坏，从冷备份 app 恢复并校验版本/哈希；
   - 如 `secrets\local-secrets.env` 缺失/损坏且获授权，从独立受限 Secret 备份恢复（保持 ACL，校验内存哈希，不输出值）；若原位完整且 ACL 正常，不覆盖；
   - 保留 `run\bootstrap.done`；**不要恢复 stale `run\keycloak.pid`**（启动脚本会自行处理）；
   - 恢复交付包脚本/配置（如 F: 无 scripts/docs，继续从已校验交付包运行；不擅自复制到 F: 除非 Owner 授权）。
4. 校验恢复后的 `data\keycloak` 哈希与冷备份一致；确认无残留锁文件/临时文件；检查 Secret ACL（仅元数据/ACL，不读值）。
5. 按 §2.5/2.6 启动并验证；若启动失败，重复隔离并回到上一份已验证冷备份/原始 pre-restore，不进入二次破坏。

**必须另行授权（C）**：停止/启动、移动/复制 data、复制 Secret、修改 ACL、恢复 app、任何 Admin REST/Token 验证。

### 2.5 验证 Keycloak 启动后的数据与 Realm（A 部分历史 + B/C 当前）

- 启动后检查：F: Java 进程命令行包含 `F:\DsBit-Keycloak\app\keycloak-26.8.4`；8081 监听 PID 属于该 Java；无 E: 实例占用；启动脚本输出 ready 且无绑定错误（注意 start 脚本可能因其他实例 8081 误报 ready，需独立核对 PID/命令行）。
- 健康端点（历史脚本路径 `/health/ready`）为 UP；检查 `logs\keycloak.stdout.log`/`stderr.log`（仅错误摘要，不输出 Secret；日志中可能含环境信息，按受控方式查看）。
- Realm/Client/数据验证：需在另行授权窗口读取/验证；至少确认基线 Realm 存在、issuer 正确、JWKS/Client/Scope/Audience 与历史基线一致；历史验收口径见 `docs/acceptance-report.md` KC-01～KC-14。
- 不得以 master Discovery ready 或历史 KC 记录代替当前基线验证；P8 最终验收仍需另行复验。

### 2.6 验证 Discovery Issuer 严格等于 Owner 基线（B/C）

- 获准窗口内请求：`GET http://127.0.0.1:8081/realms/dsbit-business-api/.well-known/openid-configuration`，要求 HTTP 200 且响应 JSON `issuer` **逐字符**等于 `http://127.0.0.1:8081/realms/dsbit-business-api`；
- 禁止接受 `http://127.0.0.1:8081/realms/dsbit-business-api-local` 或任何尾斜杠/主机名差异；
- 若返回 404/`Realm does not exist` 或 issuer 不符：判定恢复未通过，进入失败隔离/回滚；
- 本工单未执行该探测（禁止 HTTP 探测）。

### 2.7 验证 JWKS、Client、Scope、Audience（B/C）

- JWKS：`GET /realms/dsbit-business-api/protocol/openid-connect/certs` 返回 200，结构与历史基线一致（历史记录 2×RSA：sig RS256 / enc RSA-OAEP，kid 可对应）；公钥输出按既有脱敏规则处理；
- Client/Scope/Audience：
  - 历史基线：Realm `dsbit-business-api`；合成 Client `dsbit-local-synthetic-client`；Scope `product.read`、`evidence.read`；Audience Mapper `dsbit-audience` 固定 `aud=dsbit-business-api`；TTL 270s；`Full scope allowed` 偏差披露；
  - 验证需 Admin REST 或已有受控验证脚本（另行授权；本工单禁止 Admin REST）；可对照 `evidence/configuration_summary.json` 与 KC 验收记录；
  - Token 闭环（iss/aud/exp/kid/RS256）需授权窗口与受控 Secret 使用，不在本工单执行；不得把 Token 值写入报告。

### 2.8 8081 端口占用与 E: 后续实例冲突处理（A/B/C）

1. 启动 F: 前必须确认 8081 无监听或仅由 F: 自身监听；检查监听 PID 命令行归属（需授权检查）；**不得仅凭 start 脚本 ready 判断**（SR-04 误报风险）。
2. 若 E: 实例（`E:\workspace\keycloak-local`，`-local`）仍占用 8081：**不得擅自停止 E:**；由 Owner 决定并授权停止 E: 或另排端口/实例；停止 E: 也需先确认 E: 自身优雅停止方式（E: 部署目录无运维脚本，需另行方案）。
3. 启动 F: 后验证：F: Java PID 存在且命令行含 F: home；8081 监听 OwningProcess 等于该 Java PID；基线 Discovery issuer 正确；若 F: 子进程因端口绑定失败退出而脚本误报 ready，立即停止/上报，不进行后续验收。
4. 回滚时如 E: 被停止，恢复 E: 原状需 Owner 授权并验证 E: `-local` 服务；不得把 F: 数据与 E: 数据混用或覆盖。

### 2.9 Secret 缺失、ACL 异常与启动失败处理（B/C）

- **Secret 缺失/异常**：只做存在性/大小/mtime/ACL 检查（不读值）；若 ACL 过宽，`Assert-KeycloakSecretAcl` 会阻止启动；需 Owner 授权修复 ACL 或从独立受限 Secret 备份恢复；不得自行打印/重置/重建 Secret，不得用 bootstrap 绕过原 Admin 凭据（除非 Owner 单独授权并评估 H2 影响）。
- **ACL 异常**：记录 `icacls` 摘要；不擅自修改；按 Owner 授权恢复为 SYSTEM+Administrator；检查 `secrets` 目录与文件均受限。
- **启动失败**：保留失败现场（日志/进程/PID/文件哈希）；若曾启动并写入 H2，停止后隔离失败 data；恢复 pre-recovery data（§2.4）；确认 8081 释放；上报错误摘要（脱敏）。
- **禁止**：为排除启动失败而运行 `configure-keycloak.py`、删除/重建 Realm、修改 H2、清空 data、重置 Secret、关闭 ACL 校验或强制跳过 stop 校验。

### 2.10 确保失败时不破坏原始 F: 数据（B/C）

1. 原始 `F:\DsBit-Keycloak\data\keycloak` 在恢复前已完成完整冷备份并验证；冷备份目录只读/受限，绝不被恢复流程覆盖；
2. 所有对活动数据的变更先“移走/保留”再替换，不直接删除原目录；保留 pre-restore/失败隔离目录直至 Owner 确认；
3. 停止失败/强制回退/端口冲突/启动失败时立即停止推进，优先保留现场而非反复重试；
4. 不在源目录内运行解压/恢复；不将旧 acceptance zip 作为唯一回滚点；不覆盖历史备份；
5. 任何失败均记录证据（时间、步骤、退出码、文件元数据/哈希、日志摘要），不包含 Secret 明文。

## 3. 回滚步骤分类汇总表

| 步骤 | 分类 | 依据/说明 | 授权要求 |
|---|---|---|---|
| 完整冷备份（app+data+package+secrets 分离） | B（方案）/ C（执行） | 本工单设计；未执行；旧 zip 不完整 | 需 Owner 授权写入 H: 与 Secret 处理 |
| 停止 F: 并确认无并发写入 | A（脚本/历史）/ C（当前执行） | `stop-keycloak.ps1` 存在；KC-14 历史成功；当前 `pwsh.exe` 缺失，优雅关闭 `BLOCKED` | 需授权执行；先修复/确认 pwsh |
| 移动失败 data 到隔离目录 | B（理论）/ 部分 A（restore 脚本 pre-restore 机制） | `restore-keycloak.ps1` 有 pre-restore 移动逻辑；失败路径未验证 | 需授权 |
| 从冷备份恢复 H2/trace | B（完整备份恢复）/ A（restore-keycloak.ps1 数据恢复历史） | 脚本仅支持 H2 ZIP；完整冷备份恢复流程未执行 | 需授权 |
| 恢复 secrets/app/package/bootstrap.done | B | restore 脚本不覆盖；方案设计 | 需授权；Secret 操作严格受控 |
| 启动 F: 并确认 PID/端口归属 | A（start 脚本/历史 KC-14）/ B（防误报校验） | start 脚本存在；历史成功；当前端口状态未验证 | 需授权启动 |
| 基线 Discovery issuer 逐字符校验 | B/C | 历史 D3 曾探测 404/`-local`；当前禁止探测 | 需授权 HTTP 探测 |
| JWKS/Client/Scope/Audience/Token 验证 | B/C | 历史验收有记录；当前禁止 Admin REST/Token 探测 | 需授权 |
| 失败时恢复 pre-restore/冷备份 | B | 手工步骤见 `operations.md`；失败路径未验证 | 需授权 |
| 8081 冲突/E: 实例处置 | B/C | 当前状态未验证；E: 停止方式未审计 | 需 Owner 决定并授权 |

## 4. 回滚完成判定与停止条件

- 回滚成功判定：F: 数据哈希与已验证冷备份一致（或恢复到 pre-recovery 状态）；F: 优雅停止/启动正常；无端口冲突；基线 Discovery issuer 逐字符正确；Realm/Client/Scope/Audience/JWKS 验证通过（在授权窗口）；无 Secret/ACL 异常。
- 若任何一步无法满足：保持停止状态，保留现场与隔离数据，不重复尝试破坏性操作，上报 Owner；最终状态 `BLOCKED`，不得声称恢复能力已验证。
- 本工单在完成静态审查与方案设计后停止；不执行回滚、不写备份、不启停服务、不进入 A1 或 P9。
