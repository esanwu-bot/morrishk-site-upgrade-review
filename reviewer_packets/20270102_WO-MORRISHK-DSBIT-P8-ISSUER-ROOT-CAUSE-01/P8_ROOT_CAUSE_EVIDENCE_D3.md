# P8 根因核查证据包（D3）

- 工单：`WO-MORRISHK-DSBIT-P8-ISSUER-ROOT-CAUSE-01`
- 采集窗口：`2027-01-02 17:24:55 – 17:41 +08:00`（另有注明者除外）
- 性质：全部为只读采集（公开 GET、文件元数据/内容读取、git 历史查询、进程信息查询）；未修改任何系统状态；采集期间 Keycloak（E: 实例，java PID 28728）保持运行
- 探测脚本：`E:\workspace\zcode-handler\WO-XGPMSYS-SYNC-001\tools\p8_public_probes.sh`（仅公开 GET；JWKS 仅存结构摘要）

## 1. 公开端点探测原始输出（§3.1/3.4/3.5，2027-01-02T17:24:55+08:00）

```
P8_PROBES_TS=2027-01-02T17:24:55+08:00
GET http://127.0.0.1:8081/realms/master/.well-known/openid-configuration
  HTTP=200  redirect=none  bytes=6580      -> p8_raw_disc_master.json
GET http://127.0.0.1:8081/realms/dsbit-business-api/.well-known/openid-configuration
  HTTP=404  redirect=none  bytes=32
  body_head: {"error":"Realm does not exist"}
GET http://127.0.0.1:8081/realms/dsbit-business-api-local/.well-known/openid-configuration
  HTTP=200  redirect=none  bytes=7077      -> p8_raw_disc_local.json
GET http://127.0.0.1:8081/realms/master
  HTTP=200  redirect=none  bytes=590       -> p8_raw_info_master.json
GET http://127.0.0.1:8081/realms/dsbit-business-api
  HTTP=404  redirect=none  bytes=32
  body_head: {"error":"Realm does not exist"}
GET http://127.0.0.1:8081/realms/dsbit-business-api-local
  HTTP=200  redirect=none  bytes=644       -> p8_raw_info_local.json
GET http://127.0.0.1:8081/realms/dsbit-business-api-local/protocol/openid-connect/certs
  HTTP=200  redirect=none  bytes=3013     -> p8_raw_jwks_local.summary.json（仅结构摘要）
GET http://127.0.0.1:8081/realms/dsbit-business-api/protocol/openid-connect/certs
  HTTP=404  redirect=none  bytes=32
  body_head: {"error":"Realm does not exist"}

ISSUER_ACTUAL = 'http://127.0.0.1:8081/realms/dsbit-business-api-local'
ISSUER==EXPECTED(-local): True
ISSUER==FROZEN_BASELINE  : False
JWKS_URI = http://127.0.0.1:8081/realms/dsbit-business-api-local/protocol/openid-connect/certs
```

JWKS 结构摘要（密钥材料未保存）：

```
key_count=2
 - kty=RSA use=sig alg=RS256 kid_present=TRUE
 - kty=RSA use=enc alg=RSA-OAEP kid_present=TRUE
```

**脱敏记录**：`p8_raw_info_master.json` / `p8_raw_info_local.json` 原始响应含 `public_key` 字段（Realm 公钥材料）。采集后按本会话一贯证据边界（自 P1 阶段 D 起"不落盘任何密钥材料"）对该字段做了脱敏：原值替换为占位符，仅保留其 SHA-256 指纹供溯源比对——

| 文件 | Realm | public_key SHA-256 指纹（对原值计算） |
| --- | --- | --- |
| `p8_raw_info_master.json` | master | `0738e1c2a9c9606a30fb836ed719a2659e82c75dd0b61455127b2560fb2e21e3` |
| `p8_raw_info_local.json` | dsbit-business-api-local | `372686166f0a10b6e351ff228534b87d3a2d287882b3d473bde344c0004f0c48` |

Discovery 存档（`p8_raw_disc_*.json`）仅含端点 URL 等公开元数据，无密钥材料，未脱敏。

## 2. 运行实例与进程链（§3.3，2027-01-02T17:34:13+08:00）

```
netstat: TCP 127.0.0.1:8081 LISTENING  属主 PID 28728
java 28728 created=2027/1/2 12:10:08  完整命令行要点：
  "D:\Program Files (x86)\java\jdk-17.0.20.1+1\bin\java" ... -Dkc.home.dir="E:/workspace/keycloak-local/keycloak-26.8.4/bin/.."
  ... io.quarkus.bootstrap.runner.QuarkusEntryPoint  start-dev --http-host 127.0.0.1 --http-port 8081 --db dev-file
父进程链：
  java(28728, 12:10:08) ← cmd(61584: kc.bat start-dev --http-host=127.0.0.1 --http-port=8081 --db=dev-file, 12:10:08)
  ← powershell(28808, "-NoLogo -NoProfile -NonInteractive -ExecutionPolicy Bypass -Command $utf8NoBom=[System.…", 12:10:05)
  ← Trae CN.exe(13460, --type=utility --utility-sub-type=basil.mojom.NativeExtensionService, 08:40:12)
  ← Trae CN.exe(10704, 主进程, 08:39:24) ← explorer.exe(6520)
```

- 即：**当前实例由 TRAE CN 于 12:10:08 启动**（TRAE `CLIENT_PREFLIGHT_REPORT.md` L24 记载"按 Owner 指示启动本地 Keycloak 一次以恢复运行"）。
- ZCode 早间实例（java 41312，10:10 启动，最后一次存活确认 10:16:58）已不存在；其后台任务日志（`keycloak-p1a-start.console.log` 快照源文件）无任何关停/错误记录；8081 由 TRAE 实例持续占用至今（12:10 → 17:41，贯穿 client-01 12:12–12:37、P3 14:xx、P4 14:47、P8 15:23–15:35、灾备批次 15:55 与本核查 17:24——TRAE 项目记忆 L73 记载灾备批次"既有服务 PID 78144/28728/101644 未触碰"，与本核查实测互证）。
- **终态补充（2027-01-02 18:21:44–18:22:06 复核）**：`127.0.0.1:8081` 已无监听（Discovery 连接被拒，HTTP 000）；PID 28728 / 78144 / 101644 均已不存在；TRAE 进程亦已不在。**Owner 随后确认系其本人关闭 TRAE 所致**——三服务均为 TRAE（java 28728 ← Trae CN.exe utility 13460）进程树成员，应用关闭时随进程树回收，与本报告 §2 及 P1A-DIAG-03 线实测的进程托管/清理机制一致。本核查期间（17:24–17:41）实例一直在线，全部公开探测结果有效；该终态不影响任何已采集证据，并使 D2 方案 A1 的 8081 端口冲突前提消失（8081 现空闲，8081 归属仍待 Owner 决定）。
- 环境变量：User/Machine 两级均无 `KC_*`/`KEYCLOAK*`/`REALM`/`ISSUER` 变量；当前 shell 亦无。

## 3. 配置来源与文件时间线（§3.2/3.3）

### 3.1 E: 实例 `conf\keycloak.conf`（全注释默认值，无任何生效项）

关键内容（全文 1,151 字节）：`#db=postgres`、`#db-username=keycloak`、`#db-password=password`、`#https-certificate-*`、`#proxy=reencrypt`、`#hostname=myhostname` 等全部带 `#` 前缀；无 realm/import 项。

### 3.2 keycloak-local（E:）非 lib 文件时间线要点

```
keycloak-26.8.4.zip                          174,090,487 B   2027-01-01 01:40:00
bin\kc.bat（及全部 bin 文件）                  原压缩包内时间   2026-12-21 07:53:02（zip 内部时间戳，非解包时间）
data\                                        2027-01-01 01:42:37
data\h2\                                     2027-01-01 01:42:39
data\h2\keycloakdb.trace.db                  137,950 B       2027-01-01 01:42:47（内容未读取）
keycloak-26.8.4\（安装目录 mtime）             2027-01-01 08:48:18
secrets\admin-password.txt                   32 B            2027-01-01 08:42:54
secrets\dsbit-admin-bff.secret               86 B            2027-01-01 08:49:08
secrets\dsbit-business-bff.secret            86 B            2027-01-01 08:49:08
secrets\dsbit-admin-login.secret             86 B            2027-01-01 09:42:15
secrets\n4-test-user.txt                     138 B           2027-01-01 10:13:01
（以上 Secret 仅记录名称/mtime，内容未读取）
```

### 3.3 E: 目录内 realm/import/JSON 配置检索

`find /e/workspace/keycloak-local ( -iname *realm* -o -iname *import* -o -iname *.json )` → 除 `version.txt` 等安装件外**无命中**（`data\` 内 H2 除外）；`kc.bat` 中 `realm|import` 关键词计数 0。

### 3.4 N 系列执行脚本（`.scratch\n4-evidence\`，2027-01-01 09:37–10:32）

- `n4a_setup.py:4` → `REALM = "dsbit-business-api-local"`；`n4a_setup.py:37` → `RP = f"/admin/realms/{REALM}"`（Admin API 配置 `-local` Realm 内对象）。
- `n4a_result.json`：Client `dsbit-admin-login`（id `47871549-3b6b-4b4c-b00f-2544bda7ac5e`，PKCE S256，自定义 `dsbit-admin-auth-flow`/`dsbit-admin-loa1` 认证流）。
- `n6c_plan_preflight_readonly.json`（01-01 17:31）：当时 8081 未运行（两 Realm Discovery 均 URLError）；记录 `dsbit-admin-login.secret`（09:42:15）与 `n4-test-user.txt`（10:13:01）存在。
- `update_kc_start_fail_memory.py`：记录 2027-01-01 N6-A2 DETACHED 单次启动失败后 **H2 mtime 仍为 10:48:37**；并指向 TRAE 项目记忆路径。
- `start_kc_once.py`：N6-A2 的单次启动脚本（DETACHED_PROCESS，与 P1-A 失败同模式）。

### 3.5 TRAE 项目记忆（`C:\Users\Administrator\.trae-cn\memory\projects\-d-Documents-Trae-CN-temp-20261229-01--p2-67dbb8b14186d6cc0513\project_memory.md`，36,961 B，mtime 2027-01-02 17:18:46）

关键行（脱敏后）：
- L26 **N2a**：`OWNER_ACCEPTED_WITH_DISCLOSURE`，本地 Keycloak 26.8.4 安装启动完成，绑定 127.0.0.1:8081，使用本地 H2 开发数据库；
- L27 **N2b**：`OWNER_ACCEPTED_WITH_DISCLOSURE`，本地 **Realm dsbit-business-api-local**、两个独立 Confidential Client（dsbit-business-bff、dsbit-admin-bff）、三个 Optional Scope、Audience Mapper 配置完成，Secret 保存至 `E:\workspace\keycloak-local\secrets\`；
- L36 运维经验：`Start-Process` 子进程在 Shell 退出时被 Job 回收（与本核查 P1A-DIAG-03 线实测一致）；
- L30/L31 N4/N5 验收与 commit 链；L38/L44-L47 N6-C 计划与实施；L69-L72 P8 执行/复核/书面说明；L73 灾备批次（服务 PID 未触碰）。

### 3.6 审核仓 pickaxe（仓库根 `E:\workspace\独立站\morrishk-site-upgrade-review`）

- `-S"dsbit-business-api-local"` 最早提交：**`6a1199a` 2027-01-01 11:21:17**（`20270101_WO-DSBIT-ADMIN-OAUTH-N5-RUNTIME-CONFIG`）；此后依次 `893fa12`(11:29) → N6-C plan `8df269f`/`6b54ed0`/`1be86f8`/`3eed5f6`(17:43–17:56) → N6-C 执行 `30ccf41`(20:06) → A11 `e9e875a`(21:38)/`45dd11c`(21:57)/`fece542`(22:10) → `9035f75`(01-02 12:18 JWT claims) → P3 `eafd3a7`(14:37) → P4 `4561501`(14:43) → P8 `0868cee`/`42f57ed`/`fa5ed95`(15:27–15:35)。
- `-S"realms/dsbit-business-api"` 亦命中 P8/P4/P3 packet（基线 URL 的书面出现）；原 2026-12-25 Keycloak 部署审核分支（`review/20261225-keycloak-local-deploy-01 @ abae218`）中 realm 名为 `dsbit-business-api`（无 `-local`）。

## 4. F: 原部署数据与备份核验（只读，2027-01-02T17:3x）

```
F:\DsBit-Keycloak\data\keycloak\dsbit_auth.mv.db        2,072,576 B  mtime 2026-12-25 13:48:29（此后无写入）
F:\DsBit-Keycloak\data\keycloak\dsbit_auth.trace.db      135,394 B  mtime 2026-12-25 12:50:48
F:\DsBit-Keycloak\data\keycloak.pre-restore-*（4 组 R1 重试前快照，12:15–13:41）
F:\DsBit-Keycloak\backups\keycloak-backup-acceptance.zip  419,289 B  2026-12-25 13:41
  实测 SHA-256 = 5bb906cb8482496584ba8ff6945ca971d90a42838d576d00527a005f73a650ad
  与 keycloak-backup-acceptance.zip.sha256 记录值一致（注：记录文件为 CRLF 行尾，sha256sum -c 因 $'\r' 报错，改以直读比对，结果一致）
F:\DsBit-Keycloak\backups\keycloak-backup-acceptance\backup_manifest.json：
  backup_label=acceptance  created_at=2026-12-25T13:41:18+08:00  keycloak_version=26.8.4
  source_data_dir=F:\DsBit-Keycloak\data\keycloak
  files: keycloak/dsbit_auth.mv.db (2,076,672 B, sha256 136d5784…) / keycloak/dsbit_auth.trace.db (135,394 B, sha256 0c3ac5b2…)
  note: Auth database backup only; secrets kept separately under F:\DsBit-Keycloak\secrets（本核查未读取）
F:\DsBit-Keycloak\app\keycloak-26.8.4（完整安装）、run\（acceptance 运行日志与 bootstrap.done）、logs\、
  5 组 failed-acceptance-archive + archive-r0/r1 存档（12-25 12:55–13:41）
```

原交付包（`C:\Users\Administrator\Doubao\chats\2026-12-22\new-chat\DsBit-Keycloak-Local\`）关键件：`README.md`（Realm `dsbit-business-api`、本地 Issuer `http://127.0.0.1:8081/realms/dsbit-business-api`）、`docs\deployment.md` L84-L93（Realm=Q10a 一致；本地专用 Issuer 偏差已单列待 Owner）、`docs\oauth2-configuration.md`、`evidence\configuration_summary.json`、`evidence\acceptance_results.json`（含 iss/aud 实测）、`scripts\configure-keycloak.py`（12,804 B）、KC-01～KC-14 证据文件。

## 5. 本证据包文件 SHA-256

见 `SHA256SUMS.txt`（覆盖本目录全部交付文件，不含其自身）。P8 新增文件：

| 文件 | 内容 |
| --- | --- |
| `P8_ISSUER_ROOT_CAUSE_D1_REPORT.md` | D1 根因核查报告 |
| `P8_RECOVERY_OPTIONS_D2.md` | D2 恢复方案 |
| `P8_ROOT_CAUSE_EVIDENCE_D3.md` | 本文件 |
| `p8_raw_disc_master.json` / `p8_raw_disc_local.json` | Discovery 公开响应原文 |
| `p8_raw_info_master.json` / `p8_raw_info_local.json` | Realm 公开元数据（public_key 已脱敏，留 SHA-256 指纹） |
| `p8_raw_jwks_local.summary.json` | JWKS 结构摘要（无密钥材料） |

## 6. 命令与检查范围记录（摘要）

1. 公开 GET 探测 8 次（3 个候选 Realm × Discovery/Realm info/JWKS，master 为对照）——`tools/p8_public_probes.sh`；
2. 进程/命令行/环境变量查询（PowerShell `Win32_Process`、`[Environment]::GetEnvironmentVariables`、bash `env`）；
3. 文件系统只读列举/读取（keycloak-local、.scratch、Doubao 交付目录、F:\DsBit-Keycloak、TRAE 项目记忆）；
4. git 只读查询（`log --all -S` pickaxe ×2、历史文件名归并；审核仓 `E:\workspace\独立站\morrishk-site-upgrade-review`）；
5. 哈希计算与比对（F: 备份 zip；证据目录 SHA256SUMS）；
6. 未连接任何数据库、未发送任何 POST、未使用任何凭据。

## 7. 未完成事项与边界保留

1. E: 实例完整 Realm 清单：`NOT_AVAILABLE`（无 Admin REST 授权，仅候选名探测）；
2. `-local` 创建的原始 Admin API 请求：`NOT_VERIFIED`（无操作审计；窗口由 mtime 推定，已在 D1 §6.2 标注为 REASONABLE_HYPOTHESIS）；
3. E: H2 文件内容（mv.db/trace.db）：未读取（Keycloak 数据库内部，保守边界；如 Owner 同意可作补充证据）；
4. N1/N2 工单原文：未入审核仓，以 TRAE 项目记忆 L26-27 为主要记录（执行方记录性质）；
5. F: 实例未启动验证（本工单禁止；8081 归属需 Owner 先决）；
6. 全部 Secret 内容未读取（仅文件名/mtime）；
7. 前置灾备/PM 同步内容未重复验证（Owner 已确认完成）。
