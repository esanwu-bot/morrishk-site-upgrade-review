# P8 Issuer 基线冲突根因核查报告（D1）

- 工单：`WO-MORRISHK-DSBIT-P8-ISSUER-ROOT-CAUSE-01`（`PROPOSED_NOT_APPROVED` → Owner 2027-01-02 授权 `OWNER_AUTHORIZED` 全部 §3 只读核查）
- 执行：ZCode（只读核查；未修改任何配置/数据/凭据，未启停任何服务）
- 核查时间：`2027-01-02 17:24 – 17:41 +08:00`
- 关联工单：`WO-MORRISHK-DSBIT-PRODUCT-READ-P8-LOCAL-INTEGRATION-FINAL-ACCEPTANCE-01`（P8，独立技术复核 `BLOCKED`）
- **技术交付结果：`PASS_WITH_DISCLOSURE`**（§3 七项核查全部完成、证据可追溯；存在已明示的 `NOT_VERIFIED` 细节项，见 §7）
- **本结果不自动代表 P8 解除阻塞**；P8 仍为 `BLOCKED / OWNER_ACCEPTANCE_PENDING`；P9 维持 `NOT_GRANTED`。

## 0. 根因结论（先读）

**根因已查明（非 `UNRESOLVED`）**：本机存在**两套相互独立的本地 Keycloak 部署**，且 Owner 冻结基线的 Realm 与实际运行的 Realm 分属两套部署——

1. **原部署（F:）**：`F:\DsBit-Keycloak`，2026-12-25 由 `WO-DSBIT-KEYCLOAK-LOCAL-DEPLOY-01`（Doubao 执行）交付，Realm 名 **`dsbit-business-api`（与 Q10a 基线一致）**，Issuer `http://127.0.0.1:8081/realms/dsbit-business-api`，H2 独立保存于 `F:\DsBit-Keycloak\data\keycloak\dsbit_auth.mv.db`，并通过 KC-01～KC-14 验收。**该 Realm 数据与备份至今完整在盘（本核查已核验备份哈希）。**
2. **第二部署（E:）**：`E:\workspace\keycloak-local`，2027-01-01 由 DsBit Admin OAuth 集成线（`WO-DSBIT-PRODUCTION-LOCAL-READINESS-01` 之 N 系列，TRAE CN 执行）全新安装（zip 保存于 01:40、首次启动 01:42:37），并在 **N2b 步骤（2027-01-01 08:42–08:49）创建了一个新 Realm，命名带 `-local` 后缀：`dsbit-business-api-local`**。`-local` 是该 Admin 集成线的实施命名选择，未发现其对照 Q10a 基线或经 Owner 对该命名的裁定（N2a/N2b 整体获 `OWNER_ACCEPTED_WITH_DISCLOSURE`，但验收对象是 Admin 线本地环境交付，不构成对 product-read Issuer 基线的变更）。
3. **扩散**：2027-01-01 之后所有本地运行核验（N6-C、product-read P1 环境基线、WO-KEYCLOAK-MORRISHK-CLIENT-01、P3/P4/P8）使用的都是运行中的 E: 实例，因而全部继承 `-local` Realm。
4. **误判（P8 冲突暴露的近因）**：P8 执行侧将 P4 执行期环境记录（`-local`）当作比对基线，未对 Owner 冻结 Issuer `…/realms/dsbit-business-api` 逐字符校验；审核仓历史 packet（`9035f75` JWT claims review）又将 product-read P1 阶段的 B-5"按实际 Realm 核验"决定过度表述为"`-local` 属 Owner 已接受偏差"，形成历史记录矛盾。Owner 的 P8 独立复核裁定基线不变 → P8 `BLOCKED`。

**一句话根因**：冻结基线 Realm 存在于未被使用的原部署（F:），而实际运行的第二部署（E:）在创建时自主使用了 `-local` 命名，product-read 执行链沿用该实例却始终未对照冻结基线核验。

## 1. 冻结基线与实际观测对照（§3.4，逐字符）

| 项 | 值 |
| --- | --- |
| Owner 冻结基线 Issuer | `http://127.0.0.1:8081/realms/dsbit-business-api` |
| 实际观测 Issuer（2027-01-02 17:24:55，运行实例 Discovery GET） | `http://127.0.0.1:8081/realms/dsbit-business-api-local` |
| 逐字符比对结果 | **不一致（`FALSE`）**——差异为 Realm 名后缀 `-local`（第 51 字符起），其余 50 字符逐字符相同 |
| 基线 Realm 存在性探测 | Discovery / Realm info / JWKS 三端点均 **HTTP 404** `{"error":"Realm does not exist"}`，无重定向 |
| 探测方式 | 仅公开 GET（`Accept: application/json`），禁跟随重定向；原始输出见 `P8_ROOT_CAUSE_EVIDENCE_D3.md` §1 与 `p8_raw_*` 存档 |

基线追溯（冻结依据，均已亲自读取核对）：
- **Q10a/Q10b**（2026-12-12 11:05，Owner）：realm=audience=**`dsbit-business-api`**；**Q10c（issuer）正式记录中仍为 `OPEN`**，未检索到任何 `OWNER_DECISION_*Q10*` 专项裁定（`E:\workspace\.scratch\q10cd_decision_briefs\Q10C_ISSUER_DECISION_BRIEF.md` L14-L16、L61、L195-L197）。本地 8081 专用 Issuer 值系 P1 基线（Owner 已确认）与 P8 复核裁定的冻结值。
- P1 基线（`P1_ENVIRONMENT_RUNTIME_BASELINE.md` L10-L15）预期 Issuer 与冻结值一致；本核查实测与之冲突，即本工单要查的冲突本身。

## 2. Realm 实际状态（§3.1）

| 检查 | 结果 | 证据 |
| --- | --- | --- |
| `master` | HTTP 200（对照实验，验证探测方法有效） | `p8_raw_disc_master.json` / `p8_raw_info_master.json` |
| `dsbit-business-api`（基线名） | 三端点全部 404 `Realm does not exist` | `P8_ROOT_CAUSE_EVIDENCE_D3.md` §1 |
| `dsbit-business-api-local` | 三端点 200；公开 Realm 元数据：`realm=dsbit-business-api-local`、token/account 服务路径均含 `-local`（`public_key` 字段为密钥材料，存档已脱敏，仅留 SHA-256 指纹） | `p8_raw_info_local.json` |
| `-local` Realm 运行配置 | id `96a4c015-a2cf-42b1-a365-3e72f24fee32`、enabled=true、sslRequired=none、bruteForceProtected=false（引用 TRAE `WO-KEYCLOAK-MORRISHK-CLIENT-01` Phase 0 预检记录，Admin REST 白名单 GET；**本核查未使用 Admin REST/凭据**） | `keycloak-morrishk-client-01-evidence\CLIENT_PREFLIGHT_REPORT.md` §3.1 |
| **完整 Realm 清单** | **`NOT_AVAILABLE`**：无 Admin 授权无法枚举全部 Realm；本核查仅对候选名（master / 基线名 / `-local`）做公开探测。根据下述来源（N2b 交付记录、n4 配置脚本、TRAE 预检），未见第四个业务 Realm 的任何记录，但**不构成完整清单** | — |

## 3. 配置来源与启动链路（§3.2、§3.3）

**结论：Realm 名不存在于任何配置文件、环境变量或启动参数——唯一来源是 H2 数据库内容（即曾通过 Admin API 创建）。**

| 检查项 | 结果 |
| --- | --- |
| `conf\keycloak.conf`（E: 实例） | 全部为注释掉的出厂默认值；无 hostname/realm/import/db-url 覆盖（原始内容见 D3 §3） |
| 安装目录内 realm 导入/初始化文件 | `find` 全目录无任何 `*realm*`/`*import*`/`*.json` 配置文件（`data/` 除外） |
| `bin\kc.bat` | `realm`/`import` 关键词计数 0（标准启动器） |
| 启动参数（当前运行实例 java PID 28728 完整命令行） | `start-dev --http-host 127.0.0.1 --http-port 8081 --db dev-file`——无 `--import-realm`、无 hostname/issuer 相关参数 |
| 环境变量（User/Machine 两级） | 无任何 `KC_*`/`KEYCLOAK*`/`REALM`/`ISSUER` 变量；当前 shell 环境同样无 |
| E: 部署的配置来源 | N 系列执行脚本通过 Keycloak Admin API 配置：`E:\workspace\.scratch\n4-evidence\n4a_setup.py` **第 4 行硬编码 `REALM = "dsbit-business-api-local"`**，第 37 行 `RP = f"/admin/realms/{REALM}"` |
| F: 原部署的配置来源 | 交付包 `scripts/configure-keycloak.py`（12,804 字节，Admin API 确定性配置，Realm `dsbit-business-api`，与 Q10a 一致）+ `docs/oauth2-configuration.md` |

## 4. 历史变更证据与时间线（§3.6）

### 4.1 完整时间线（均为已核验证据）

| 时间（+08:00） | 事件 | 证据来源 |
| --- | --- | --- |
| 2026-12-12 11:05 | **Owner Q10a/Q10b**：realm=audience=`dsbit-business-api`；Q10c issuer OPEN | `Q10C_ISSUER_DECISION_BRIEF.md` L15/L61/L195-197 |
| 2026-12-25 11:51–13:48 | **原部署（F:）交付**：Keycloak 26.8.4 @ `F:\DsBit-Keycloak`，H2 `data\keycloak\dsbit_auth.mv.db`，**Realm `dsbit-business-api`**（README/docs/configuration_summary/acceptance_results 一致；期间有 5 轮 failed-acceptance 存档与 R1 重试存档，H2 迁移失败已披露并修正） | Doubao 交付目录 `C:\Users\Administrator\Doubao\chats\2026-12-22\new-chat\DsBit-Keycloak-Local\`；F: 目录文件 mtime |
| 2026-12-25 13:41 | F: 验收备份 `keycloak-backup-acceptance.zip`（含 H2 与 trace 的 SHA-256 清单） | F: backups\backup_manifest.json |
| 2026-12-26→31 | DsBit 本地 readiness 阶段 A/B、12-31 生产本地部署试点（PostgreSQL，端口 8091-8093，**与 Keycloak 无关**——排除该试点为来源） | `wo-dsbit-production-local-readiness-01`、`wo-dsbit-production-local-deployment-pilot-01\LOCAL_PILOT_BASELINE.md` |
| 2027-01-01 01:40:00 | **E: 第二部署开始**：`keycloak-26.8.4.zip`（174MB）保存至 `E:\workspace\keycloak-local\` | 文件 mtime |
| 2027-01-01 01:42:37–47 | E: 首次启动：`data\`、`data\h2\` 目录创建；`keycloakdb.trace.db` 写入（137,950 字节） | 目录/文件 mtime |
| 2027-01-01 08:42:54 | N2a 完成尾段：永久管理员配置（`secrets\admin-password.txt` mtime；TRAE 记忆 L26：N2a"本地 Keycloak 26.8.4 安装启动完成，绑定 127.0.0.1:8081，使用本地 H2"，`OWNER_ACCEPTED_WITH_DISCLOSURE`） | secrets mtime + TRAE 项目记忆 L26 |
| **2027-01-01 08:49:08** | **N2b：`-local` Realm 创建**（同一时刻交付 `dsbit-business-bff.secret` 与 `dsbit-admin-bff.secret`；TRAE 记忆 L27："本地 Realm **dsbit-business-api-local**、两个独立 Confidential Client、三个 Optional Scope、Audience Mapper 配置完成，Secret 保存至 E:\workspace\keycloak-local\secrets\"，`OWNER_ACCEPTED_WITH_DISCLOSURE`） | secrets mtime + TRAE 项目记忆 L27 |
| 2027-01-01 09:37–10:32 | N4：在 `-local` Realm 内创建 `dsbit-admin-login` Client、登录流/OTP/审计配置（`n4a_setup.py` REALM 常量即 `-local`；`n4a_result.json` 记录 Client id 47871549…；`n4-test-user.txt` 10:13） | `n4-evidence\` 全套脚本与结果 |
| 2027-01-01 10:48:37 | 当日 E: 实例最后一次 H2 写入（此后实例停止；TRAE 记忆脚本记录此 mtime） | `update_kc_start_fail_memory.py` 内记录 |
| 2027-01-01 11:21–11:43 | N5 runtime config（`DS_PILOT_OIDC_ISSUER=http://127.0.0.1:8081/realms/dsbit-business-api-local`）交付并入审核仓——**审核仓中 `-local` 的最早提交 `6a1199a`** | 审核仓 pickaxe；TRAE 记忆 L31 |
| 2027-01-01 14:13–14:25 | N6-A2：DETACHED 单次启动尝试失败（0 字节日志、无监听），A2 在线期 PID 12032 于 14:25 退出 | `n6-a2-kc-start\`、TRAE 记忆 L38 |
| 2027-01-01 17:31 | N6-C 预检：Keycloak 未运行（8081 无监听） | `n6c_plan_preflight_readonly.json` |
| 2027-01-01 21:46–22:10 | N6-C 获授权启动一次（`start_keycloak_once.ps1`，Owner 桌面会话）并完成 A-11 只读复跑：**Discovery issuer = `…/realms/dsbit-business-api-local`**（首次形成 `-local` 的完整 OIDC 留档）；22:07:01 实例关闭（H2 最后写入） | `n6c-a11-readonly-rerun-logs\discovery.json`、`keycloak-startup.log`；审核仓 `fece542` |
| 2027-01-02 08:53–09:17 | product-read P0/P1：环境基线记录 Issuer 候选不一致；P1-A 两次启动尝试失败（cmd/包装进程消失；本 DIAG 线此前已证明为 ZCode 工具调用进程树清理机制，与 Keycloak 无关）；期间实测 H2 mtime 仍为 01-01 22:07:01（失败尝试未触碰数据） | `product-read-local-integration-evidence\` P0/P1/ P1A-DIAG 全套报告 |
| 2027-01-02 10:10–10:11 | ZCode 后台任务启动 E: 实例成功（java 41312，工单原参数）；阶段 D 按 Owner B-5 决策对实际 Realm `-local` 完成三项核验全 PASS（并明确记录与基线的偏差） | `P1A_VISIBLE_TERMINAL_START_REPORT.md`、`P1A_VISIBLE_TERMINAL_RUNTIME_EVIDENCE.md` |
| 2027-01-02 12:10:08 | ZCode 实例已止（10:16–12:10 间，无关停记录）；**TRAE CN 按 Owner 指示重启同一 E: 实例（java 28728，同参数）**，此后持续服务至今 | 进程链实测（java 28728 ← cmd ← powershell ← Trae CN.exe）；`CLIENT_PREFLIGHT_REPORT.md` L24 |
| 2027-01-02 12:12–12:37 | `WO-KEYCLOAK-MORRISHK-CLIENT-01`：在 `-local` Realm 中创建 `morrishk-product-read-local` Client、`product.read` Scope、Audience Mapper（`-local` 进入 product-read 专属配置） | `keycloak-morrishk-client-01-evidence\` 全套 |
| 2027-01-02 12:18 | 审核仓 `9035f75`（JWT claims review）写入"`-local` 属 Owner 已接受的 B-5 偏差"——**与 P8 复核裁定冲突的历史表述**（无 Owner 裁定文书支撑） | `dsbit-product-read-jwt-claims-review-01\JWT_CLAIMS_REVIEW_REPORT.md` L43/L184 |
| 2027-01-02 14:xx–15:35 | P3/P4/P8 执行链沿用 `-local`（P3 首次将其记为链路执行基线）；P8 独立复核发现 Issuer 基线冲突 → **P8 `BLOCKED`**；执行方撤回错误 PASS、提交书面说明（获 `OWNER_ACCEPTED_WITH_DISCLOSURE`，不构成追认） | `dsbit-product-read-p8-local-integration-final-acceptance-01\` 全套；审核仓 `eafd3a7`/`4561501`/`0868cee`/`42f57ed`/`fa5ed95` |
| 2027-01-02 17:24–17:41 | **本核查**（公开探测 + 全链溯源；期间 E: 实例在线） | 本报告 + D3 |
| 2027-01-02 18:21 | 终态复核：8081 无监听、三服务 PID（28728/78144/101644）均不在——**Owner 确认系本人关闭 TRAE 所致**（进程树随应用关闭回收，与本会话实测的托管机制一致）。证据不受影响；8081 现空闲，8081 归属待 Owner 决定 | D3 §2 终态补充 |

### 4.2 审核仓 pickaxe 结果

- `dsbit-business-api-local` 在审核仓全部分支的**最早出现提交 = `6a1199a`（2027-01-01 11:21:17，`20270101_WO-DSBIT-ADMIN-OAUTH-N5-RUNTIME-CONFIG` packet）**；更早的 N1–N4 证据未入审核仓（存在于 `.scratch` 与 TRAE 项目记忆）。
- 更早（2026-12-25）的 Keycloak 部署审核分支 `review/20261225-keycloak-local-deploy-01`（`abae218`）中的 realm 名为 `dsbit-business-api`（无 `-local`）。
- 审核仓 OAuth/Keycloak packet 全集：`20261230_WO-MORRISHK-DSBIT-INTEGRATION-CONTRACT-SECURITY-01`、`20261230_WO03-S0-READONLY-INVENTORY-01`、`20270101_WO-DSBIT-ADMIN-OAUTH-N5-RUNTIME-CONFIG`、`…N6-C-MINIMAL-PLAN`、`…N6-C-LOCAL-INTEGRATION-01`、`…N6-C-A11-READONLY`（-01/-RERUN-01/-RERUN-02）、`20270102_WO-DSBIT-PRODUCT-READ-JWT-CLAIMS-REVIEW-01`、`20270102_…-P3-LOCAL-E2E-01`（及 P4/P8）。

## 5. Discovery 与 JWKS 核查结果（§3.4、§3.5）

| 项 | 结果 |
| --- | --- |
| Discovery（`-local`） | HTTP 200，无重定向；`issuer`/`jwks_uri`/`authorization_endpoint`/`token_endpoint` 字段齐全；issuer 逐字符 = `http://127.0.0.1:8081/realms/dsbit-business-api-local`（≠ 冻结基线） |
| JWKS（`-local`） | 边界门槛（scheme=http、host=127.0.0.1、port=8081、路径=`/realms/dsbit-business-api-local/protocol/openid-connect/certs` 标准 certs 端点）全过后执行 GET：HTTP 200、无重定向、**2 把 RSA 密钥**（`sig/RS256` 与 `enc/RSA-OAEP` 各一，均有 `kid`）；**密钥材料未保存、未输出**（存档仅结构摘要 + Realm 公钥 SHA-256 指纹） |
| JWKS 与 Issuer 对应关系 | `jwks_uri` 与 issuer 同 Realm 同源，标准推导一致（`issuer + /protocol/openid-connect/certs`） |
| 基线 Realm（`dsbit-business-api`） | Discovery/Realm info/JWKS 全部 404——**基线 Realm 在当前实例不存在**，其 JWKS 一致性 `NOT_VERIFIED`（与 P8 复核记录一致） |

## 6. 根因判断与证据可信度

### 6.1 分层根因（引入 → 扩散 → 误判）

见 §0。三层均有直接证据：引入（N2b 创建记录 + `n4a_setup.py` REALM 常量 + secrets mtime 08:49:08）；扩散（N5/N6-C/P1/P3/P4/P8 全链条记录）；误判（P8 REV2 自认 + `9035f75` 历史表述与 Owner 裁定冲突，已由 TRAE 书面说明如实登记）。

### 6.2 证据可信度分级

| 级别 | 内容 |
| --- | --- |
| OBSERVED_FACT（本核查实测） | §1 全部探测结果；§3 配置/环境/启动参数检查；§4.1 全部文件 mtime；F: 数据在盘 + 备份 zip SHA-256 实测 = `5bb906cb…` 与 manifest 记录一致；当前实例进程链（TRAE 12:10 启动） |
| OBSERVED_FACT（历史证据转录，来源已亲自读取） | Q10a/Q10b/Q10c 记录；F: 原部署交付文档（realm=dsbit-business-api）；TRAE 项目记忆 N2a/N2b/N4/N5/N6 记录；`n4a_setup.py`/`n4a_result.json`；n6c discovery/jwks 留档；P8 冲突分析与书面说明；审核仓 pickaxe 提交序列 |
| REASONABLE_HYPOTHESIS（高置信、无直接操作记录） | ① `-local` Realm 的创建操作发生在 2027-01-01 08:42:54–08:49:08 窗口（依据：admin-password.txt mtime → bff secrets mtime + N2b 交付内容为 Realm+两 Client；Admin API 无操作审计日志，精确命令不可考）；② E: 首次启动（01:42）的实例曾短暂终止（与 TRAE 记忆 L36 记录的 Job 清理机制、本 DIAG 线 P1A-DIAG-03 的实测一致），后续于 08:4x 再次启动完成 N2a/N2b |
| NOT_VERIFIED | 见 §7 |

### 6.3 关键判断：原 Realm 是否存在、是否可恢复

- **`dsbit-business-api` Realm 从未存在于 E: 实例的 H2**（本核查：404；E: H2 为 2027-01-01 全新部署创建，首个业务 Realm 即 N2b 的 `-local`）——不存在"在 E: 上被改名/删除"的情形。
- **原 Realm 数据完整保存在 F: 部署**：`F:\DsBit-Keycloak\data\keycloak\dsbit_auth.mv.db`（2,072,576 字节，mtime 2026-12-25 13:48:29，此后无写入）+ 验收备份 zip（哈希核验通过，manifest 含备份内 H2/trace 的逐文件 SHA-256）+ 原部署自带的 start/stop/backup/restore 脚本与文档。**可恢复性：存在且良好**——恢复属配置操作，需 Owner 另行授权（见 D2）。

## 7. 未能读取或验证的项目（如实列出）

1. **E: 实例的完整 Realm 清单**：`NOT_AVAILABLE`（需 Admin REST/凭据，本工单未授权；本核查仅候选名公开探测）。
2. **`-local` Realm 创建的原始 Admin API 请求记录**：`NOT_VERIFIED`（Keycloak 无 Admin 操作审计留存；创建窗口由文件 mtime 推定，标注为 REASONABLE_HYPOTHESIS）。
3. **E: H2 文件内容级检查（`keycloakdb.mv.db` / `keycloakdb.trace.db`）**：未读取——trace.db 可佐证创建时间线，但属 Keycloak 数据库内部，按保守边界未触碰；如 Owner 同意可作为补充证据（只读、不连接、不修改）。
4. **N1/N2 工单原文**：未入审核仓（`.scratch` 无 n1/n2 目录）；N2a/N2b 的存在性与验收状态以 TRAE 项目记忆 L26-27 为准（该记忆是执行方记录，非 Owner 裁定原文）——`-local` 命名的决策过程无过程文档，`NOT_VERIFIED`。
5. **F: 原部署的 Secret 与 E: 的全部 Secret**：按边界仅列目录/文件名与 mtime，未读取内容。
6. **F: 实例可启动性**：未启动验证（本工单禁止启动/重启；且 8081 被 E: 实例占用，双实例并存需 Owner 先决）。
7. **前置工单（灾备/PM 同步）内容**：按 Owner 确认为完成，本核查未重复验证。

## 8. 四层区分（§3.7）

| 层 | 内容 | 状态 |
| --- | --- | --- |
| 实际运行状态 | E: 实例（TRAE 12:10 启动，java PID 28728）持续运行；Realm：`-local` + master；**基线 Realm 不存在（404）** | 实测（17:24–17:41） |
| 配置文件声明 | E: conf/env/启动参数中**无任何** Realm/Issuer/import 声明；Realm 名唯一载体是 H2 数据 | 实测 |
| 历史变更事实 | F: 原部署（12-25，`dsbit-business-api`）→ E: 第二部署 N2b（01-01 08:49，`dsbit-business-api-local`）→ N4/N5/N6-C/P1/P3/P4/P8 沿用 | Git/mtime/记忆/脚本 |
| Owner 已批准基线 | Q10a realm=`dsbit-business-api`（12-12）；P1 预期 Issuer；**P8 复核冻结 `http://127.0.0.1:8081/realms/dsbit-business-api`**；Q10c 全局 issuer 仍 OPEN | 决策记录 |

四层互不混同：运行状态与历史事实不因"一直在用"而获得基线地位；配置文件未声明不代表运行值合规；TRAE N2b 验收（Admin 线）不等于 product-read 基线变更。

## 9. 授权边界确认（本轮未做的事）

- 未修改、创建、删除或导入任何 Realm/Client/Scope/Mapper/用户；未修改 Issuer/Discovery/JWKS/应用环境配置；
- 未重启或停止 Keycloak（E: 实例 PID 28728 全程保持运行；ZCode 10:10 实例的终止非本轮操作，且早于本轮）；
- 未请求或刷新 Token；未读取任何 Secret/凭据（仅列文件名与 mtime）；
- 未访问或修改业务数据库；未连接任何 H2/PG；
- 未执行 Admin REST（TRAE 预检中的 Admin 记录仅作历史证据引用）；
- 未执行 P9 或任何后续集成；未认定 `-local` 为合法基线；未改变任何原始证据或历史记录（仅新增本核查文件与 p8_raw_* 只读存档，并对两份存档中的公钥字段做了脱敏处理，保留 SHA-256 指纹，见 D3 §5）；
- 未执行 Git 写入、PR/Merge；未执行 xgPmSys 同步。

—— D2（恢复方案）见 `P8_RECOVERY_OPTIONS_D2.md`；D3（证据包）见 `P8_ROOT_CAUSE_EVIDENCE_D3.md`。
