# WO_OD_Q3A_04 环境准备与核验报告（隔离实验室自检，R1 收尾修订）

- **报告编号：** `WO_OD_Q3A_04_ENV_PREP_VERIFY_20261223`
- **工单：** `WO_OD_Q3A_04_ADMIN_API_HARDENING_20261223`
- **授权环境：** `ENV-Q3A-04-ISOLATED-01`
- **报告日期：** 2026-12-23
- **报告版本：** R1 收尾修订（针对独立 Reviewer 对提交 `87dc34f8` 的 G4 生命周期闭合意见 `WO-04-R1`；保留 `dad92fa` 作为修订前基线与 `87dc34f8` 作为本轮复核前基线）
- **执行侧状态：** `IN_PROGRESS / WO_04_R1_SELF_CHECK_SUBMITTED / PENDING_INDEPENDENT_RE_REVIEW`
- **Owner 实施授权：** `AUTHORIZED`（见 `OWNER_IMPLEMENTATION_AUTHORIZATION_OD_Q3A_04_20261223.md`，范围未扩大）
- **独立 Reviewer 实施证据复核（基线 dad92fa）：** `CHANGES_REQUIRED`（R-G1、R-G2、R-G3、R-G4）
- **独立 Reviewer 实施证据复核（提交 87dc34f8）：** `CHANGES_REQUIRED`（G1～G3 证据支持通过但未进入环境复测；G4 待整改 `WO-04-R1`）
- **独立 Reviewer 实施证据复核（本次 R1 收尾提交）：** `PENDING`（不得由执行侧自行标记通过）
- **T-12：** `NOT_RUN / EXTERNAL_DEPENDENCY`
- **生产部署 / 生产密钥 / KMS-HSM / Q5 / Q8c / 正式登记变更：** `NOT_GRANTED`
- **实验室根目录：** `/home/user/Doubao/chats/38461371714362370/od_q3a_04_lab`
- **证据目录：** 上述根目录下 `evidence/`；校验清单 `evidence/SHA256SUMS.txt`

> 本报告是执行侧在 `ENV-Q3A-04-ISOLATED-01` 中完成 R1 收尾后的说明，不是独立 Reviewer 的验收结论。所有“通过”均指执行侧自检；`G4` 闭合与包完整性最终结论由独立 Reviewer 复核并提交 Owner 决定。

## 1. 修订摘要与状态边界

### 1.1 本轮输入

独立 Reviewer 在基线提交 `dad92fa` 上给出 `REVIEWER_IMPLEMENTATION_EVIDENCE_REVIEW: CHANGES_REQUIRED`，主要问题：

- **R-G1：** 原 Admin socket 为 `srw-rw---- hydra-svc:hydra-admin`，public/admin Hydra 共用 `hydra-svc`，public 身份也可访问；且原 FD 检查仅搜索路径字符串，未用 socket inode 关联。
- **R-G2：** 缺过期/吊销证书拒绝测试，以及认证/策略组件故障时 fail-closed 证据。
- **R-G3：** 缺同 key 的原始/清洗字段级对照、流式/部分响应、清洗故障注入、核心转储/调试接口/临时文件检查；且不得保存私钥正文。
- **R-G4：** 原文件级追加+哈希链不是 WORM、`alerts.jsonl` 只是本地模拟、未证明运维账号不可篡改、未证明 Owner 通道到达；四类审计故障注入不能替代缺失项。
- **其他：** 操作窗口记录不一致（14:00–18:00 与 14:00–15:00）；`R-CLEAN` 清理证据待核实。

独立 Reviewer 随后读取提交 `87dc34f8` 并给出第二次 `CHANGES_REQUIRED`：

- **G1～G3：** 证据支持通过（仅基于提交材料，不代表 Reviewer 进入环境重新执行测试）。
- **G4：** 故障注入覆盖较完整，但 F3 超时请求 `70932675f81a72fe` 的 pre 记录（seq 207）在恢复后仍为 `dangling_pre`，操作生命周期未闭合。
- **边界确认：** 审计不是 WORM，不要求 WO-04 临时建设 WORM；Owner 告警不是生产通知系统，不并入本轮；两者均维持原披露。
- **完整性：** 清单与报告索引对应，但 Reviewer 未对 53 项原始字节全部重算 SHA-256，要求执行方先形成可独立复核的字节校验材料；不将清单一致性表述为独立字节核验通过。
- **后续注意事项（不并入本轮）：** 代理仅对 Hydra key 创建响应执行私钥字段清洗；client-admin 创建/更新客户端响应可能回显 `client_secret`，需在 WO-04 收尾后由 Owner 另行决定授权角色、一次性凭据交付与日志保护规则，本轮不擅自扩大实现范围。

### 1.2 本轮（WO-04-R1）提交范围与边界

- 窄范围收尾：仅闭合 F3 审计生命周期、重新生成 G4 最终状态证据、对审核包文件进行原始字节 SHA-256 校验，并更新报告与清单。
- 基于同一审核分支 `review/20261223-od-q3a-04-implementation` 新增提交；**保留 `dad92fa`（修订前基线）与 `87dc34f8`（本轮复核前基线），不创建 PR**。
- 未修改冻结设计 `OD_Q3A_03_ADMIN_API_AND_KEY_MANAGEMENT_DESIGN_20261223.md`、`OWNER_DECISION_OD_Q3A_03_20261223.md`、设计工单、PR #4 或既有冻结包。
- 操作窗口保持 **2026-12-23 14:00–18:00（Asia/Shanghai）**；本轮收尾操作时间 15:20–15:35 前后，落在窗口内；实验室服务未重启，PIDs 未变化。
- 未执行生产部署、生产密钥操作、KMS/HSM、Q5/Q8c、`WO_OD_Q3A_05`/`WO_OD_Q3A_06`、`T-12` 或正式登记变更；未修改代理/sink 源码，未新增安全子系统。
- 收尾操作前后均未调用代理后端；审计文件在追加前已备份（`archive_revision_87dc34f/audit.jsonl.pre_closure`，SHA-256 `8f77750dbbe654495f20bc9d0f934e8dff78466f839b62f85c0941e76be5d6fc`），数据库维持 `hydra_jwk=0`、`hydra_client=0`。

### 1.3 状态记录（提交独立复核前）

| 项目 | 状态 |
|---|---|
| `WO_OD_Q3A_04` | `IN_PROGRESS` |
| `OWNER_IMPLEMENTATION_AUTHORIZATION` | `AUTHORIZED`（不扩大原范围） |
| `REVIEWER_IMPLEMENTATION_EVIDENCE_REVIEW`（基线 dad92fa） | `CHANGES_REQUIRED` |
| `REVIEWER_IMPLEMENTATION_EVIDENCE_REVIEW`（提交 87dc34f8） | `CHANGES_REQUIRED`（G1～G3 证据支持通过；G4 `PENDING_REMEDIATION`） |
| `REVIEWER_IMPLEMENTATION_EVIDENCE_REVIEW`（R1 收尾提交） | `PENDING` |
| `G1`～`G3`（独立验收） | 待最终汇总确认，不登记为已通过 |
| `G4`（独立验收） | 自检已闭合，待独立复核；独立状态不登记为已通过 |
| `T-12` | `NOT_RUN / EXTERNAL_DEPENDENCY` |
| `WO_OD_Q3A_05` / `WO_OD_Q3A_06` | `NOT_ISSUED` |
| `OD-Q3A-02` | `OPEN` |
| 生产 / KMS-HSM / Q5 / Q8c / 正式登记 | `NOT_GRANTED` |

## 2. 环境与实现变更

### 2.1 身份与权限重构（R-G1 核心）

共享 `hydra-svc` 身份已删除，改为最小权限的独立服务身份，且仅 `proxy-svc` 属于 `proxy-clients`：

| 身份 | UID/GID | 成员组 | 用途 |
|---|---|---|---|
| `hydra-admin` | 999 / 999 | `hydra-admin`, `hydra-config`(997), `hydra-db`(996) | 仅运行 `hydra serve admin`，创建 `admin.sock` |
| `hydra-public` | 998 / 998 | `hydra-public`, `hydra-config`, `hydra-db` | 仅运行 `hydra serve public` |
| `proxy-svc` | 997 / 995 | `proxy-svc`, `proxy-clients`(994) | 唯一可访问 Admin socket 的代理进程 |
| `audit-sink` | 996 / 993 | 仅自身 | 独立审计存储服务进程（唯一可写 `audit.jsonl`） |
| `owner-alert-svc` | 995 / 992 | 仅自身 | 独立 Owner 告警接收服务（唯一可写 `owner_alerts.jsonl`） |
| `probe-unpriv` | 994 / 991 | 仅自身 | 未授权进程访问测试 |
| `user` | 1234 / 1234 | 仅自身 | 普通运维测试账号 |
| `hydra-svc` | — | — | **不存在（ABSENT）** |

- `/run/odq3a04`：`0711 root:root`；`admin.sock`：`0660 root:proxy-clients`。
- 启动顺序：`hydra-admin` 创建 socket → root 将 socket 交给 `root:proxy-clients` 并把父目录改为 `0711 root:root` → 启动 `audit-sink`、`owner-alert-svc` 并由 root 交 socket → 启动 `proxy-svc` → 启动 `hydra-public`。admin 进程只保留已打开的监听 fd，不再拥有路径访问权限。
- 运行时目录：`/run/odq3a04/audit` 为 `0710 audit-sink:proxy-clients`，`audit.sock` `0660 root:proxy-clients`；`/run/odq3a04/owner` 为 `0710 owner-alert-svc:proxy-clients`，`owner-alerts.sock` `0660 root:proxy-clients`。
- 部署配置：`/etc/odq3a04` `0711 root:root`；`/etc/odq3a04/proxy` `0750 root:proxy-svc`、文件 `0440`；`/etc/odq3a04/hydra` `0750 root:hydra-config`、`hydra.yaml` `0640 root:hydra-config`。
- 数据目录：`/var/lib/odq3a04/audit` `0700 audit-sink`、`audit.jsonl` `0600 audit-sink`；`/var/lib/odq3a04/owner` `0700 owner-alert-svc`、`owner_alerts.jsonl` `0600 owner-alert-svc`；`/var/lib/odq3a04/proxy-tmp` `0700 proxy-svc`；`/var/lib/odq3a04/hydra` `2770 root:hydra-db`。

### 2.2 代理与存储实现变更

- 代理 `src/proxy/main.go` 重写/加固：
  - 必填 `--client-crl`、`--policy-file`、`--audit-socket`、`--alert-socket`；不再读写由普通用户拥有的实验室路径，运行时只读 `/etc/odq3a04/proxy` 的 root-owned 副本。
  - TLS 每次握手通过 `GetConfigForClient` 重新加载并验证 CRL（CA 签名、ThisUpdate/NextUpdate），`VerifyPeerCertificate` 检查吊销序列号；CRL 缺失/损坏/过期即握手失败。
  - RBAC 每次请求读取 policy 文件，默认 deny；policy 缺失/非法 JSON/非法规则返回 503 `policy_unavailable`（fail-closed）。
  - `PR_SET_DUMPABLE=0`、`ulimit -c 0`、`GOTRACEBACK=none`、`TMPDIR=/var/lib/odq3a04/proxy-tmp`；启动日志记录 `coredump policy: PR_SET_DUMPABLE=0`。
  - 敏感操作顺序：同步 pre audit → pre Owner alert（任一失败 503 且不调用后端）→ 后端 → 清洗 → post audit → post alert → 才向客户端写响应；post audit 失败返回 503 `audit_unavailable_after_execution` 并进入 degraded。
  - 启动时调用 audit sink `verify`，发现 `dangling_pre` 记录 `RECOVERY_GAP` 并向 Owner sink 发 `recovery_gap` 告警。
- 新增 `src/sinks/main.go`（`od-sinks`，`audit-sink` / `owner-alert-sink` 两种模式）：
  - JSONL Unix socket 协议，`SO_PEERCRED` 仅允许 `proxy-svc` uid 或 root；只支持 `append`/`verify`，其他 op 返回 `unknown op`。
  - 独立 UID 进程持有数据文件，`O_APPEND` 打开 + `fsync` + SHA-256 哈希链；启动逐行校验 `seq/prev_hash/hash`，损坏时记录 `INTEGRITY_CHECK_FAILED` 并拒绝后续 append/verify。
  - 审计与 Owner 告警为两个独立进程、独立 UID、独立文件、独立 ack。
- 新增 `src/certtool/main.go`（`od-certtool`）生成过期客户端证书（`certs/clients/expired-client.crt`，2026-12-21～2026-12-22）、吊销客户端证书（序列号 `4B4B47171880C034F7762246580E9F`）及 CA 签名 CRL `certs/client-crl.pem`（NextUpdate 2026-12-30）。
- 新增 `config/rbac-policy.json`；`config/hydra.yaml` 使用非引号十进制 socket mode `0600`，DSN 指向 `/var/lib/odq3a04/hydra/hydra.sqlite`。
- 新增/更新脚本：`scripts/start_lab.sh`、`auditctl.py`（verify）、`raw_admin.py`（仅打印字段名）、`fields_only.py`、`fake_backend.py`（T-08 合成标记与故障模式）、`collect_env.sh`/`collect_g1.sh`/`collect_g2.sh`/`collect_g3.sh`/`collect_g3_hygiene.sh`/`collect_g4.sh`（证据采集）。

### 2.3 构建与哈希

| 对象 | SHA-256 |
|---|---|
| Hydra binary（沿用） | `ad8f868815383d3d47663ce59234d9a602e22b24bb53c8d487c171cd097469d9` |
| `od-mtls-proxy` binary | `a2a80a19ed5ed159ccb684f21cbb3d496ca114443dc8d6d1d142c6b52db848c9` |
| `od-sinks` binary | `3bd6803a7712b9894058ea964e4bf6a2a7f97494662176f03810af80a4a3d5d5` |
| `od-certtool` binary | `460db59c16ed1f91dbb748eda2b4c6e558cae4a56fcac7f5bdd29111a4def0d7` |
| `src/proxy/main.go` | `9bc5b00d361d66a17e0f6667869e4491507916e64cc5ab515d17da12a93058c5` |
| `src/proxy/main_test.go` | `b5a52b514336b6411aed7587883c14deac3febea76c2b84341eceee5e0facbdb` |
| `src/sinks/main.go` | `a3883fdfed798526ece36369fc8b72bc86bbbb4bd471ef18413696cc3553f44c` |
| `src/certtool/main.go` | `c0a2ee0e4ca5f29e5652dfc31086ded25e9990d830af5fcc5db4faf97cfd639d` |
| `config/rbac-policy.json` | `e7b716c5669096e7f8b74dde53fc2f71e3fe9e9f3cc04051ed62380286fe1f13` |
| `config/hydra.yaml` | `bcd6f6111dd7557a9174b69a4e16fc3cadc3d4f46f26e349508d93f574d72ae4` |
| `scripts/start_lab.sh` | `8afb2ded227819b7ad62855eda5bff052f8da9dcf43bf23fcba61f17281eadee` |

完整 source/config/script 清单见 `evidence/env/SOURCE_SHA256SUMS.txt`；二进制/配置清单见 `evidence/env/env_inventory.txt`。

## 3. R-G1～R-G4 整改对照

| 编号 | 原问题 | 本轮整改 | 主要证据 | 执行侧自检 |
|---|---|---|---|---|
| `R-G1` | socket 允许 public 同身份访问；FD 检查仅搜路径字符串 | 删除 `hydra-svc`；拆分 `hydra-admin`/`hydra-public`；socket `root:proxy-clients 0660` + 父目录 `0711 root:root`；仅 `proxy-svc` 在 `proxy-clients`；用 `/proc/net/unix` inode 关联 `/proc/<pid>/fd` | `g1/g1_isolation.txt`、`g1_socket_access.txt`、`g1_tcp_denials.txt`、`g1_runtime_permission_drift.txt` | 自检通过，待独立复核 |
| `R-G2` | 缺过期/吊销与认证/策略故障 fail-closed | 增加过期/吊销证书与 CA 签名 CRL；CRL 每次握手校验；增加 policy 缺失/非法 JSON、CRL 损坏/缺失测试 | `g2/g2_tls_negative.log`、`g2_subject_mapping.txt`、`g2_fail_closed.log`、`g2_matrix.log` | 自检通过，待独立复核 |
| `R-G3` | 原始/清洗对照不足；缺流式/部分/故障注入/转储检查 | 同一 key 的原始字段级对照（不保存私钥值）；chunked/嵌套/未知/截断/超大/后端错误 6 模式；核心转储、调试接口、临时文件、日志扫描 | `g3/g3_raw_vs_cleaned.txt`、`g3_t08_matrix.txt`、`g3_runtime_hygiene.txt`、`g3_unit_tests.txt`、`key_create_headers.txt`、`key_create_response.json` | 自检通过，待独立复核 |
| `R-G4` | 非 WORM；Owner 告警本地模拟；未证明防篡改 | 独立 UID `audit-sink` 与 `owner-alert-svc`；独立文件 `0700/0600`；O_APPEND+fsync+哈希链；无权限账号读写/追加/删除测试；敏感操作 Owner ack 与 request id 交叉核对；四类故障注入与恢复缺口报告 | `g4/g4_audit_permissions.txt`、`g4_audit_implementation.txt`、`g4_owner_alert_delivery.txt`、`g4_alert_failclosed.txt`、`g4_fault_injection.txt`、`g4_recovery_report.txt`、`g4_final_state.txt` | 自检通过；**不宣称内核 WORM / 生产 Owner 通知** |
| 窗口/清理 | 窗口记录不一致；`R-CLEAN` 待核实 | 统一 `14:00–18:00`；每次故障后 DB 计数为 0；清理测试 key；最终 DB 0、临时目录空、无 core | `env/execution_controls.txt`、`g4_final_state.txt` | 已核实 |

## 4. G1 管理面不可绕过：自检结果

| 检查 | 实际结果 | 证据 |
|---|---|---|
| 独立服务身份 | `hydra-admin` uid 999、`hydra-public` uid 998、`proxy-svc` uid 997；`hydra-svc` ABSENT；`proxy-clients` 仅成员 `proxy-svc` | `env/env_inventory.txt`、`g1/g1_isolation.txt` |
| socket/父目录权限 | `/run/odq3a04` `0711 root:root`；`admin.sock` `0660 root:proxy-clients` | `g1/g1_isolation.txt` |
| 直接 socket 访问 | `proxy-svc` exit 0 返回 `{"version":"v2.3.0"}`；`hydra-admin`、`hydra-public`、`user`、`probe-unpriv` 均 exit 7 无法连接 | `g1/g1_socket_access.txt` |
| public 无 Admin socket FD | `/proc/net/unix` admin inode 与 `/proc/<pid>/fd` 关联：`hydra-admin` 匹配 1（fd=7，监听方）；`hydra-public` 0；`proxy-svc` 0（按请求短连接）；`audit-sink`/`owner-alert-svc` 0 | `g1/g1_isolation.txt` |
| TCP 暴露 | 仅 `127.0.0.1:4444`（public Hydra）与 `127.0.0.1:8443`（proxy）；无 4445；非回环 IP 4444/8443/4445 均 connection refused | `g1/g1_tcp_denials.txt` |
| 运行时权限漂移 | `chmod 0600 admin.sock` → 代理 502 `backend_unavailable`，恢复 0660 → 200；`chmod 0700 /run/odq3a04` → 代理 503 `audit_unavailable` 并进入 auditDegraded，恢复 0711 后需重启（已记录重启 PIDs） | `g1/g1_runtime_permission_drift.txt`、`g2/g2_post_restart_check.txt` |
| 路径/头绕过 | `%2e%2e`、`..%2f`、`//`、`;`、`/debug/pprof/` 等均 400 `invalid_path`；伪造 `X-SPIFFE-Role` 仍 403 | `g2/g2_matrix.log` |

说明：`proxy-svc` 对 Admin socket 按请求建立短连接，静态快照时无持久 fd，因此 inode 匹配数为 0；其访问能力由直接连接测试与经代理请求成功证明，不能据静态 fd 为 0 推断其无权限。

## 5. G2 身份与权限：自检结果

| 测试 | 实际结果 | 证据 |
|---|---|---|
| 有效 monitor 证书 | 200 `{"version":"v2.3.0"}` | `g2/g2_tls_negative.log` |
| 无客户端证书 | TLS 握手失败，HTTP 000；代理日志 `client didn't provide a certificate` | 同上 |
| 错误 CA 证书 | TLS 握手失败；代理日志 `certificate signed by unknown authority` | 同上 |
| 过期证书（2026-12-21～22） | TLS 握手失败；日志 `certificate has expired or is not yet valid` | 同上、`g2_subject_mapping.txt` |
| 吊销证书（CRL 含序列号 `4B4B...8E9F`） | TLS 握手失败；日志 `client certificate revoked` | 同上 |
| CRL 损坏/缺失 | 证书有效请求也握手失败（curl exit 35）；日志 `client CRL unavailable or invalid: invalid CRL PEM` / `no such file or directory`；恢复 CRL 后 200 | `g2/g2_fail_closed.log` |
| policy 缺失/非法 JSON | 503 `policy_unavailable`；恢复后 200；未使用重启掩盖 | `g2/g2_fail_closed.log` |
| RBAC 正向 | monitor `/version`、`/health/alive` 200；client-admin `/admin/clients` 200；key-custodian POST 创建 key 201（清洗） | `g2/g2_matrix.log` |
| RBAC 反向 | monitor `/admin/clients` 403；client-admin keys 403；custodian GET 403；unknown-role 403；break-glass 403；伪造头 403 | 同上 |
| 删除操作 ticket | 无 ticket 与非法格式 ticket 403；`CHG-G2-RBAC-001` DELETE 204 | 同上 |
| 清理 | G2 key 删除后 `hydra_jwk=0`、`hydra_client=0` | 同上 |

说明：`X-Change-Ticket` 由代理校验必填与格式 `^[A-Z0-9_-]{4,64}$`；本实验室未接入外部变更审批系统，不宣称 ticket 值语义已由第三方核验。

## 6. G3 私钥响应保护与 T-08：自检结果

| 检查 | 实际结果 | 证据 |
|---|---|---|
| 同一合成 key 原始/清洗对照 | raw Admin socket POST：body 3218 字节，字段 `alg,d,dp,dq,e,kid,kty,n,p,q,qi,use`，私钥字段 `d,dp,dq,p,q,qi` 存在（仅记录字段名，不保存值）；经代理 POST 同 kid：201，779 字节，字段 `alg,e,kid,kty,n,use`，私钥字段 `NONE`，匹配数 0；响应头 `cache-control: no-store`、`x-response-cleaned: true` | `g3/g3_raw_vs_cleaned.txt`、`key_create_headers.txt`、`key_create_response.json` |
| T-08 响应模式矩阵 | `chunked_valid`（合法分块含私钥字段）→ 201 仅公共字段；`nested`、`unknown` → 502 `response_cleaning_failed_closed`；`partial`、`oversize`（> 2048 字节）→ 502 `backend_response_too_large_or_unreadable`；`backend_error`（500 + 私钥正文）→ 502 `backend_error_response_not_forwarded`；全部模式 marker/私钥字段命中 0 | `g3/g3_t08_matrix.txt` |
| 单元测试 | `go test -v ./...`：清洗去私钥、fail-closed、路径、RBAC、非法 policy、嵌套/截断 6 项 PASS；`go vet` 通过 | `g3/g3_unit_tests.txt` |
| 核心转储/调试接口/临时文件 | `PR_SET_DUMPABLE=0` 启动日志、`Max core file size 0`、`CoreDumping 0`、`GOTRACEBACK=none`；core 文件 0；`proxy-tmp` 0 项；`/tmp` 无 odq3a04 残留；`/debug/pprof/*`、`/debug/vars`、`/metrics` 400，`/admin/debug` 403 | `g3/g3_runtime_hygiene.txt` |
| 日志/审计脱敏 | 审计/告警/代理日志中私钥字段键模式匹配 0、合成 marker 匹配 0；源码 `respBody` 仅内存变量，无日志打印 | 同上 |
| 清理 | 对照 key 创建后删除 204；DB 0 | `g3/g3_raw_vs_cleaned.txt` |

说明：原始/清洗对照证据中保留了清洗后的公钥 `n` 值（属于可公开字段），未保存原始私钥正文或私钥值；私有字段仅以字段名及长度/字节数形式记录。

## 7. G4 审计、Owner 告警与故障关闭：自检结果

### 7.1 存储权限与防篡改边界

| 检查 | 实际结果 | 证据 |
|---|---|---|
| 独立审计存储 | `audit.jsonl` `0600 audit-sink:audit-sink`，目录 `0700`；仅 `audit-sink` 可读写；`owner_alerts.jsonl` `0600 owner-alert-svc`，目录 `0700` | `g4/g4_audit_permissions.txt`、`g4_final_state.txt` |
| 运维/代理账号篡改测试 | `proxy-svc`、`hydra-admin`、`hydra-public`、`owner-alert-svc`、`user`、`probe-unpriv` 对 `audit.jsonl`：read=NO/write=NO，追加 rc=2、unlink rc=1；对 `owner_alerts.jsonl` 同理（`audit-sink` 对 owner 文件也拒绝）；`audit-sink` 与 `owner-alert-svc` 互相不可读对方文件 | `g4/g4_audit_permissions.txt` |
| 只追加实现 | sink 仅接受 `append`/`verify`，`{"op":"overwrite"}` 返回 `{"ok":false,"error":"unknown op"}`；源码 `os.OpenFile(..., os.O_WRONLY|os.O_CREATE|os.O_APPEND, 0600)` + `f.Sync()` + SHA-256 hash chain | `g4/g4_audit_permissions.txt`、`g4/g4_audit_implementation.txt` |
| 链可观测性 | 敏感 create/delete 后审计从 184 行增至 188 行，verify `integrity_ok=true`，seq 连续 | `g4/g4_audit_permissions.txt` |
| 内核 WORM 可用性 | `chattr +a` 在 overlayfs 上返回 `Operation not permitted`；本实验室**不宣称内核/WORM 不可变**；采用“独立 UID append-only sink + O_APPEND/fsync + 哈希链 + 权限隔离”；root/宿主机管理员仍是信任根 | 同上 |
| 管道解耦 | 代理只向 Unix socket 发送审计事件，不直接写审计文件；Owner 告警走独立 `owner-alert-svc` 进程与独立 ack | `g4/g4_audit_implementation.txt`、`g4_owner_alert_delivery.txt` |

### 7.2 Owner 告警到达与通道故障

- 敏感操作 request id `2ccd6d0d...`（create）与 `88a7d2e1...`（delete）：审计 pre/result 4 条、Owner 告警 pre/result 4 条、代理日志 `OWNER_ALERT_ACK` 4 条一一对应；Owner verify `integrity_ok=true`（见 `g4/g4_owner_alert_delivery.txt`）。
- 停止 `owner-alert-svc` 后：敏感 create 返回 503 `owner_alert_unavailable`，未调用后端，DB 0；审计记录 pre + post deny `reason=owner_alert_unavailable`；恢复重启后 create/delete 201/204（见 `g4/g4_alert_failclosed.txt`）。
- 说明：Owner 通道是隔离实验室本机 Unix socket + `owner_alerts.jsonl` 接收/确认端点，**不是生产分页/邮件/工单通知系统**；不能据此宣称生产告警到达或独立双人控制。

### 7.3 四类审计故障注入与恢复识别

| 故障 | 注入方式 | 结果 | 恢复后 |
|---|---|---|---|
| F1 存储不可用 | 停止 `audit-sink` | 503 `audit_unavailable`；DB 0；Owner `audit_failure` 记录 reason `connect: no such file or directory` | 重启后 verify 通过；恢复 key create/delete 201/204 |
| F2 写入失败 | `chmod 0400 audit.jsonl`（sink 运行中） | 503 `audit_unavailable`；DB 0；sink 日志 `open ... permission denied`；Owner alert 记录 | 恢复 0600/重启；verify 通过；恢复操作 201/204 |
| F3 确认超时 | `SIGSTOP audit-sink`；代理 `--audit-timeout=2s` | 约 2168ms 后 503 `audit_unavailable`；DB 0；sink 恢复后 pre 事件落盘，verify 报 `dangling_pre=["70932675f81a72fe"]`；重启日志 `RECOVERY_GAP` 并发送 Owner `recovery_gap` 告警 | 重启后识别该中断操作；后续恢复操作 201/204；F3 中断请求的生命周期由 §7.4 的 seq 218 终结记录闭合 |
| F4 完整性失败 | root 篡改 `audit.jsonl` 第 1 行 seq→999 并重启 | sink 日志 `INTEGRITY_CHECK_FAILED ... line 1 sequence mismatch`；代理启动 verify 失败并进入 degraded；敏感请求 503 `audit_unavailable`；DB 0；Owner alert `request_id=startup` reason `startup_audit_verify_failed: line 1 sequence mismatch` | 从 pre-tamper 备份恢复（owner audit-sink 0600）并重启；verify `integrity_ok=true`；恢复操作 201/204 |

- 恢复报告 `g4/g4_recovery_report.txt` 保留 F1～F4 原始事实：audit seq 1–215 连续无缺号（`audit_seq_contiguous=True`）；F3 的 pre seq=207 无 result，下一链序号 208 属于后续恢复操作；F1/F2/F4 未写入 pre 事件但均通过 Owner `audit_failure` 告警与代理日志记录失败原因；F4 启动告警与篡改检测对应。R1 收尾追加记录见 §7.4。
- R1 收尾后的最终状态（`g4/g4_final_state.txt`，快照生成期间未发起新的代理请求）：审计 218 行，最后 hash `89ebedf1e70e062187fde928c5a0a7e64526f75eea3a524c2d7adf5b5ecd4bfe`，verify `ok=true, integrity_ok=true`，`dangling_pre=[]`（空列表在 JSON 中按 `omitempty` 省略）；Owner 告警仍为 144 行（F3 `recovery_gap` 告警完好），最后 hash `c032d43eb8555e5fb2bc6e2123073213fcfb7714d02474ddfb09c08a6f1b85ab`，verify `integrity_ok=true`；DB `hydra_jwk=0, hydra_client=0`；core 0、`proxy-tmp` 空、`/tmp` 无 odq3a04 残留、runtime 私钥字段键 0、synthetic marker 0。

### 7.4 WO-04-R1 审计生命周期闭合（F3）

- **问题：** 提交 `87dc34f8` 的最终审计链保留 `dangling_pre=["70932675f81a72fe"]`。该请求 pre 记录（seq 207）最终写入，但代理因 2s 确认超时返回 503 且未调用后端，未写入 result，导致操作生命周期语义未闭合。
- **收尾操作：** 2026-12-23 15:25:52（Asia/Shanghai），在恢复后的审计链上，以 root 身份经审计 sink Unix socket 的 `append` 协议追加一条终结记录；未直接改写审计文件、未修改 seq 207、未重启服务、未调用代理/后端。
- **终结记录字段（seq 218）：** `phase=result`、`decision=deny`、`reason=audit_ack_timeout_before_backend_dispatch`、`status=503`、`request_id=70932675f81a72fe`、`event_id=70932675f81a72fe`、`original_pre_seq=207`、`reconciled=true`、`closure_scope=WO-04-R1`、`closure_source=post_recovery_manual_reconciliation_via_audit_sink`、`closure_actor=root`、`method=POST`、`path=/admin/keys/hydra.openid.id-token`、`prev_hash=77b6014785131d391c362f204b5cd47e38b6eac3b874c6c4961f08d35258f466`、`hash=89ebedf1e70e062187fde928c5a0a7e64526f75eea3a524c2d7adf5b5ecd4bfe`。
- **追加前后校验：**
  - 追加前：`lines=217, seq=217, integrity_ok=true, dangling_pre=["70932675f81a72fe"]`，hash `77b6014785131d391c362f204b5cd47e38b6eac3b874c6c4961f08d35258f466`。
  - sink 响应：`{"ok":true,"seq":218,"hash":"89ebedf1e70e062187fde928c5a0a7e64526f75eea3a524c2d7adf5b5ecd4bfe"}`。
  - 追加后：`lines=218, seq=218, integrity_ok=true`，`dangling_pre=[]`，`audit_seq_contiguous_after_closure=True`，`missing_seq=[]`。
- **原始事实保留：** seq 207 pre 记录、503 `audit_unavailable` 超时响应、代理 `RECOVERY_GAP dangling_pre=70932675f81a72fe` 日志、Owner `recovery_gap` 告警（owner seq 134、140）均未删除或改写；Owner 告警仍为 144 行。
- **如实说明：** 该 result 记录是恢复后由 root 经 sink 手工追加的对账/终结记录，不是超时代理请求自身写入；其哈希由 sink 按同一 `O_APPEND`+`fsync`+SHA-256 链规则封装。字段 `closure_source` 与 `closure_actor` 显式标注来源，避免将其误读为代理在超时当刻写出的结果。证据见 `g4/g4_recovery_report.txt` 末尾 addendum 与 `g4/g4_final_state.txt`。

## 8. 残余风险、偏差与未完成项

1. **内核 WORM 未实现/未验证：** overlayfs 不支持 `chattr +a`；本轮提供独立 UID append-only sink + O_APPEND/fsync + 哈希链 + 权限隔离，不将其称为 WORM。root/宿主机管理员仍是信任根；生产若要求硬件/内核 WORM，需另行部署并验证（不在本工单授权内）。
2. **Owner 告警为实验室接收端点：** `owner-alert-svc` 是隔离环境内独立进程/文件/ack，不是生产通知渠道；生产分页/工单到达需后续接入并验证。
3. **`--dev` 与 SQLite：** 实验室 issuer 为 http 回环，Hydra 需 `--dev` 启动；SQLite 单机；不构成生产配置。
4. **单执行操作员：** 实验室由单一执行方操作（可 root）；`wuxiaoxian` 兼任现实未改变，不宣称独立双人控制。
5. **T-08 边界：** 合成 fake backend 验证了流式/分块、嵌套、未知字段、截断、超大、错误响应与清洗 fail-closed；实际 Hydra 的响应正文未保存私钥正文；独立 Reviewer 需按设计原始定义判断覆盖是否充分。
6. **T-12：** 保持 `NOT_RUN / EXTERNAL_DEPENDENCY`，由具备独立 HSM 环境和单独授权的后续工单处理；本工单不计入完成率或验收结果。
7. **后续生命周期：** `T-10/T-14/T-15/T-17`、旧公钥删除闸门、备份恢复属于 `WO_OD_Q3A_05`，本轮未执行。
8. **变更 ticket：** 仅校验必填与格式，不接入外部变更审批系统。
9. **路径漂移测试副作用：** G1 的 `chmod 0700 /run/odq3a04` 会同时阻断审计/告警 socket，导致代理进入 auditDegraded；已记录重启后的 PIDs 与恢复检查，未将漂移后的失败请求伪装为成功。
10. **清理：** 测试 key 全部删除；最终 DB 0；`proxy-tmp` 空；无 core dump；`/tmp` 无 odq3a04 残留。实验室服务当前仍运行（PIDs 见 `g4_final_state.txt`），供 Reviewer/后续处理，不代表生产运行。
11. **后续注意事项（不并入 WO-04，不擅自扩大实现）：** Go 代理当前只对 Hydra key 创建响应执行私钥字段清洗；client-admin 的客户端创建/更新响应按普通响应转发，Hydra 文档提示创建客户端或设置新 `client_secret` 时响应可能回显该 secret。生产化前需由 Owner 明确授权角色、一次性凭据交付与日志保护规则；本轮未修改代理源码，未新增该能力。
12. **审计闭合的信任边界：** F3 终结记录由 root 经 sink 协议追加，属于恢复后的对账操作；root/宿主机管理员仍是信任根。它闭合了操作生命周期语义，不改变“审计不是内核 WORM、root 可追加/管理存储”的既有披露。

## 9. 证据索引与校验

- 证据根：`/home/user/Doubao/chats/38461371714362370/od_q3a_04_lab/evidence/`
- 证据清单：`evidence/SHA256SUMS.txt`（27 个证据文件，不含清单自身；清单 SHA-256 `53B9EE98213FCD952A9AE2F76FB9DEAE6411951F2FD2D715D7DCF5278BE83BB1`）
- R1 证据包：`WO_OD_Q3A_04_R1_EVIDENCE_20261223.zip`（46 个文件，SHA-256 `16FABC6ED684A9895F2938489DCF39245AFCF029877D1D3BDA4501ACB9E4268C`；包含更新后的 `evidence/`、`BUNDLE_SHA256SUMS.txt`、源码/配置/脚本）
- 关键更新证据：
  - `evidence/g4/g4_final_state.txt`（SHA-256 `82F3E5941C6D828A2B775F851B1AA6CF7AD0A5D029CBCB62E7B5631F9195391D`）：218 行审计、hash `89eb...`、`dangling_pre=[]`、DB 0。
  - `evidence/g4/g4_recovery_report.txt`（SHA-256 `1197A25A698C36E09E92A91483462D1D7EAABF709B6AA654CC24993FB73A162D`）：保留 F1～F4 原始记录，末尾追加 WO-04-R1 闭合 addendum。
- 关键证据：
  - `evidence/env/env_inventory.txt`、`cert_inventory.txt`、`execution_controls.txt`、`db_inventory.txt`、`SOURCE_SHA256SUMS.txt`
  - `evidence/g1/g1_isolation.txt`、`g1_socket_access.txt`、`g1_tcp_denials.txt`、`g1_runtime_permission_drift.txt`
  - `evidence/g2/g2_post_restart_check.txt`、`g2_tls_negative.log`、`g2_subject_mapping.txt`、`g2_fail_closed.log`、`g2_matrix.log`
  - `evidence/g3/g3_raw_vs_cleaned.txt`、`key_create_headers.txt`、`key_create_response.json`、`g3_t08_matrix.txt`、`g3_runtime_hygiene.txt`、`g3_unit_tests.txt`
  - `evidence/g4/g4_audit_permissions.txt`、`g4_audit_implementation.txt`、`g4_owner_alert_delivery.txt`、`g4_alert_failclosed.txt`、`g4_fault_injection.txt`、`g4_recovery_report.txt`、`g4_final_state.txt`
- 审核仓库包：`reviewer_packets/20261223_OD_Q3A_04_IMPLEMENTATION_EVIDENCE_REVIEW/`（R1 收尾提交；包清单见 `PACKET_SHA256SUMS.txt`，53 项）。
- 基线保留：`dad92fa7a53cbb8e9dadd4bbb4e035548b98b359` 为修订前基线；`87dc34f8f0bb07b79b4a5832d98d93caafeb1f31` 为本轮复核前基线（完整保留在分支历史中）；R1 收尾未创建 PR。

### 9.1 执行侧本地字节重算记录（不替代独立核验）

- 审核包 `PACKET_SHA256SUMS.txt`：53 项逐文件原始字节重算，与清单 0 不一致；其中顶层 7 项（`.gitattributes`、`BUNDLE_SHA256SUMS.txt`、报告、请求、工单、授权记录、R1 zip）、`evidence/` 28 项（27 个证据文件 + `SHA256SUMS.txt`）、`scripts/` 11 项、`src/` 5 项（含 `src/proxy/go.mod`）、`config/` 2 项（`PACKET_SHA256SUMS.txt` 自身不计入清单）。
- `BUNDLE_SHA256SUMS.txt`（包内/R1 zip 内）：45 个被列入文件的原始字节重算，0 不一致；R1 zip 共 46 个文件（含清单自身）。
- `evidence/SHA256SUMS.txt`：27 个证据文件原始字节重算，0 不一致。
- 上述重算由执行侧在 Windows 本地完成，仅证明当前工作副本与清单自洽；**不构成 Reviewer 的独立字节级核验**，独立 Reviewer 仍需自行重算。

## 10. 提交独立 Reviewer 的复核请求

建议 Reviewer 按以下顺序复核 WO-04-R1 收尾提交：

1. 核对 R1 提交相对 `87dc34f8` 的差异仅限 `evidence/g4/g4_final_state.txt`、`evidence/g4/g4_recovery_report.txt`、`evidence/SHA256SUMS.txt`、`PACKET_SHA256SUMS.txt`、R1 证据包及报告/请求/工单/授权记录；未改源码、未改冻结设计。
2. 复核 G4 闭合：seq 207 pre 记录未变；seq 218 终结记录关联同一 request id，`phase=result`、`decision=deny`、`reason=audit_ack_timeout_before_backend_dispatch`、`status=503`；`closure_source`/`closure_actor` 明示为恢复后 root 经 sink 追加；verify `integrity_ok=true`、`dangling_pre=[]`；Owner `recovery_gap` 告警保留。
3. 复核 G4 最终状态：218 行、hash `89eb...`；Owner 144 行 hash `c032...`；DB 0；runtime scans 0（`/tmp` 无 odq3a04 残留）。
4. 独立重算审核包 53 项原始字节 SHA-256（或在本轮材料基础上完成独立字节级核验），并核对 `PACKET_SHA256SUMS.txt`、`BUNDLE_SHA256SUMS.txt`、`evidence/SHA256SUMS.txt` 与 R1 zip；执行侧本地重算记录见报告 §9.1，仅供对照，不声称为独立核验。
5. 对 G1～G3 维持“证据支持通过”但未进入环境复测的边界；对 G4 给出是否关闭意见；对 `T-12: NOT_RUN / EXTERNAL_DEPENDENCY`、未创建 PR、未启动 `WO_OD_Q3A_05`、未扩大授权继续确认。
6. 将“client-admin 创建/更新响应可能回显 client_secret”保留为后续 Owner 决策事项，不并入本轮。

在 Reviewer 出具新结论前，`REVIEWER_IMPLEMENTATION_EVIDENCE_REVIEW` 保持 `PENDING`，不将本报告表述为独立验收通过，不创建 PR，不启动 `WO_OD_Q3A_05`，不扩大生产/Q5/Q8c/KMS/HSM/正式登记授权。