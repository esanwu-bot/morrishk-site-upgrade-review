# 独立 Reviewer 复核请求：WO_OD_Q3A_04 修订实施证据（R-G1～R-G4）

- **请求编号：** `REVIEW_REQ_OD_Q3A_04_REVISION_20261223`
- **请求日期：** 2026-12-23
- **工单：** `WO_OD_Q3A_04_ADMIN_API_HARDENING_20261223`
- **环境：** `ENV-Q3A-04-ISOLATED-01`
- **审核分支：** `review/20261223-od-q3a-04-implementation`（**未创建 PR**）
- **复核基线：** `dad92fa7a53cbb8e9dadd4bbb4e035548b98b359`（首轮独立复核结论 `CHANGES_REQUIRED`）
- **请求复核类型：** 修订实施证据复核（针对基线 `dad92fa` 的 R-G1～R-G4；非工单编制复核）
- **当前状态：** `WO_OD_Q3A_04: IN_PROGRESS`；`OWNER_IMPLEMENTATION_AUTHORIZATION: AUTHORIZED`（不扩大范围）；`REVIEWER_IMPLEMENTATION_EVIDENCE_REVIEW: PENDING`（基线为 `CHANGES_REQUIRED`）
- **期望 Reviewer 结论：** 对修订提交逐项给出 `PASS` 或 `CHANGES_REQUIRED`，并明确 G1～G4 是否可关闭

## 1. 提交文件与 SHA-256（修订版）

| 文件 | SHA-256 |
|---|---|
| `WO_OD_Q3A_04_ADMIN_API_HARDENING_20261223.md` | `7B1C8C0537702BC98059EE89BFF5B37002EEBB99A8D85ED0EF5041DBB80E298E` |
| `OWNER_IMPLEMENTATION_AUTHORIZATION_OD_Q3A_04_20261223.md` | `E98FE82D4868C2AD5D5CFD2C41657882EA798BDB743024F8E2406598C6D81EF7` |
| `WO_OD_Q3A_04_ENV_PREP_AND_VERIFICATION_REPORT_20261223.md` | `6A94CC2B7ACCC9B654D67A48F5C7D4F3ECCAEF03BBE4434052284C0EEDAFF689` |
| `WO_OD_Q3A_04_REVISION_EVIDENCE_20261223.zip` | `1627B8884466BEB87CCAA4CE7E5B950F7B6ED504D7C1C7B94753E3DC73109D8D` |
| `evidence/SHA256SUMS.txt`（包内） | `E47F131E185072694D62A02C558F537783E285D88AEBF75518959390A2E7EF6A` |
| `src/proxy/main.go` | `9bc5b00d361d66a17e0f6667869e4491507916e64cc5ab515d17da12a93058c5` |
| `src/proxy/main_test.go` | `b5a52b514336b6411aed7587883c14deac3febea76c2b84341eceee5e0facbdb` |
| `src/sinks/main.go` | `a3883fdfed798526ece36369fc8b72bc86bbbb4bd471ef18413696cc3553f44c` |
| `src/certtool/main.go` | `c0a2ee0e4ca5f29e5652dfc31086ded25e9990d830af5fcc5db4faf97cfd639d` |
| `config/rbac-policy.json` | `e7b716c5669096e7f8b74dde53fc2f71e3fe9e9f3cc04051ed62380286fe1f13` |
| `config/hydra.yaml` | `bcd6f6111dd7557a9174b69a4e16fc3cadc3d4f46f26e349508d93f574d72ae4` |
| `scripts/start_lab.sh` | `8afb2ded227819b7ad62855eda5bff052f8da9dcf43bf23fcba61f17281eadee` |

审核分包根目录：`reviewer_packets/20261223_OD_Q3A_04_IMPLEMENTATION_EVIDENCE_REVIEW/`。包内同时保留 `PACKET_SHA256SUMS.txt`（由仓库内 `tooling/review_packet.py` 或等效流程重算）；`WO_OD_Q3A_04_REVISION_EVIDENCE_20261223.zip` 内包含完整 `evidence/`、源码、配置与脚本。基线 `dad92fa` 原件保留在 Git 历史及实验室 `archive_dad92fa/`。

## 2. 针对 R-G1～R-G4 的修订说明

### R-G1：Admin socket 代理独占（`CHANGES_REQUIRED` → 修订）

- 删除共享 `hydra-svc`；`hydra-admin`（uid 999）仅运行 `hydra serve admin`，`hydra-public`（uid 998）仅运行 `hydra serve public`，`proxy-svc`（uid 997）是 `proxy-clients`（gid 994）唯一成员。
- `/run/odq3a04` 为 `0711 root:root`；`admin.sock` 由 root 交给 `root:proxy-clients 0660`。admin 进程仅保留已打开的监听 fd，不再具备路径访问权限。
- 证据：
  - `evidence/g1/g1_isolation.txt`：`/proc/net/unix` admin socket inode 与各进程 `/proc/<pid>/fd` 关联；`hydra-admin` 匹配 1（fd=7，监听方），`hydra-public` 0，`proxy-svc` 0（按请求短连接），`audit-sink`/`owner-alert-svc` 0。
  - `evidence/g1/g1_socket_access.txt`：`proxy-svc` 直连 exit 0 返回 `{"version":"v2.3.0"}`；`hydra-admin`、`hydra-public`、`user`、`probe-unpriv` 均 exit 7 无法连接。
  - `evidence/g1/g1_tcp_denials.txt`：仅 `127.0.0.1:4444` 与 `127.0.0.1:8443` 监听；非回环 IP 4444/8443/4445 均 connection refused。
  - `evidence/g1/g1_runtime_permission_drift.txt`：`chmod 0600 admin.sock` 后代理 502 `backend_unavailable`，恢复 0660 后 200；父目录 `0700` 后因审计/告警路径被阻断，pre-audit fail-closed 返回 503 `audit_unavailable` 并进入 auditDegraded，恢复 0711 后仍 503，脚本记录已重启（重启后 PIDs 与恢复检查见 `g2/g2_post_restart_check.txt`）。

### R-G2：证书与策略故障负向测试（补证）

- 新增 `od-certtool` 生成过期客户端证书（2026-12-21～22）与 CA 签名 CRL（吊销序列号 `4B4B47171880C034F7762246580E9F`，NextUpdate 2026-12-30）。
- 代理每次 TLS 握手通过 `GetConfigForClient` 重读并校验 CRL，`VerifyPeerCertificate` 检查吊销序列。
- 证据：
  - `evidence/g2/g2_tls_negative.log`：无证书、错误 CA、过期证书、吊销证书均 TLS 握手失败（HTTP 000）；代理日志分别 `client didn't provide a certificate`、`certificate signed by unknown authority`、`certificate has expired or is not yet valid`、`client certificate revoked`。
  - `evidence/g2/g2_subject_mapping.txt`：三组客户端证书 subject/序列映射。
  - `evidence/g2/g2_fail_closed.log`：CRL 改为 `BROKEN-CRL` 或删除后，有效证书请求也握手失败；恢复 CRL 后 200；RBAC policy 缺失/非法 JSON 返回 503 `policy_unavailable`，恢复后 200。
  - `evidence/g2/g2_matrix.log`：完整正向/反向 RBAC、路径规范化、伪造头拒绝、变更 ticket 校验及 DB 清理。

### R-G3：T-08 完整证据（补证，不保存私钥正文）

- 证据：
  - `evidence/g3/g3_raw_vs_cleaned.txt`：同一合成 key `odq3a04-g3-pair-001`，经 raw Admin socket POST 返回 body 3218 字节、字段 `alg,d,dp,dq,e,kid,kty,n,p,q,qi,use`，私钥字段 `d,dp,dq,p,q,qi` 存在（仅记录字段名与长度，不输出/保存私钥值）；经 proxy POST 同 kid 返回 201、body 779 字节、字段 `alg,e,kid,kty,n,use`，私钥字段命中 `NONE`；响应头 `cache-control: no-store`、`x-response-cleaned: true`、`x-request-id: 6763052946748018`；两侧 DELETE 均 204，DB 0。
  - `evidence/g3/key_create_response.json`、`key_create_headers.txt`：清洗后响应样本与头。
  - `evidence/g3/g3_t08_matrix.txt`：6 种模式——`chunked_valid` 201 仅公共字段；`nested`/`unknown` 502 `response_cleaning_failed_closed`；`partial`/`oversize` 502 `backend_response_too_large_or_unreadable`；`backend_error` 502 `backend_error_response_not_forwarded`；marker 与私钥字段命中 0，临时 8453 监听与日志均 0，DB 0。
  - `evidence/g3/g3_unit_tests.txt`：proxy 单测 6 项 PASS、`go vet` 无输出。
  - `evidence/g3/g3_runtime_hygiene.txt`：`GOTRACEBACK=none`、`TMPDIR=/var/lib/odq3a04/proxy-tmp`、`Max core file size 0`、`CoreDumping 0`、启动日志 `coredump policy: PR_SET_DUMPABLE=0`；core 文件 0；`proxy-tmp` 空；`/tmp` 无 odq3a04 残留；`/debug/pprof/`、`/debug/vars`、`/metrics` 均 400，`/admin/debug` 403；runtime 私有字段键匹配 0、synthetic marker 0；`respBody` 仅内存变量。
  - 源码：`src/proxy/main.go` 的白名单字段、`io.LimitReader` 上限与错误码分支。

### R-G4：审计存储、Owner 告警与故障关闭（补证并如实披露边界）

- 新增独立进程 `od-sinks`：
  - `audit-sink`（uid 996）独占 `/var/lib/odq3a04/audit`（`0700`）与 `audit.jsonl`（`0600`）；
  - `owner-alert-svc`（uid 995）独占 `/var/lib/odq3a04/owner`（`0700`）与 `owner_alerts.jsonl`（`0600`）；
  - 两者为独立 Unix socket（`0660 root:proxy-clients`），`SO_PEERCRED` 仅允许 `proxy-svc` 或 root；仅支持 `append`/`verify`，其他 op 返回 `unknown op`。
- 证据：
  - `evidence/g4/g4_audit_permissions.txt`：权限矩阵；`proxy-svc`/`hydra-admin`/`hydra-public`/`user`/`probe-unpriv`/另一 sink 对两类文件均 read=NO、write=NO，追加 rc=2、unlink rc=1 均 Permission denied；sink 协议 `overwrite` 被拒绝；`chattr +a` 在 overlayfs 返回 `Operation not permitted`，因此**明确不宣称内核 WORM**，只声明独立 UID sink + `O_APPEND` + `fsync` + SHA-256 链，root/主机管理员仍是信任根；敏感 create/delete 后审计 184→188 行且 verify `integrity_ok:true`。
  - `evidence/g4/g4_audit_implementation.txt`：`O_APPEND`、`f.Sync()`、哈希链和协议处理源码摘录。
  - `evidence/g4/g4_owner_alert_delivery.txt`：敏感 create（request id `2ccd6d0dfdd0a73c`）201、delete（`88a7d2e1075a1940`）204；Owner 记录 114→118 行，4 条匹配 pre/result；hash 与 proxy 日志 `OWNER_ALERT_ACK` 一致；audit/owner verify 均 `integrity_ok:true`；注明这是隔离实验室 Owner Unix socket 接收端，不是生产通知系统。
  - `evidence/g4/g4_alert_failclosed.txt`：停 `owner-alert-svc` 后 create 返回 503 `owner_alert_unavailable`、DB 0、audit pre+post deny；重启后恢复 201/204。
  - `evidence/g4/g4_fault_injection.txt`：四类故障 F1 停 audit sink、F2 `chmod 0400 audit.jsonl`、F3 `SIGSTOP` 确认超时（2.168s 返回 503）、F4 篡改审计第 1 行 seq 后重启；全部 DB 0；恢复后 verify/操作正常。
  - `evidence/g4/g4_recovery_report.txt`：audit seq 1–215 连续；`dangling_pre=["70932675f81a72fe"]`（F3 中断操作）；F1/F2/F4 通过 Owner `audit_failure` 告警与代理日志记录失败原因；F4 启动完整性告警已补注；最终以 `g4_final_state.txt` 为准。
  - `evidence/g4/g4_final_state.txt`：audit 217 行 hash `77b6014785131d391c362f204b5cd47e38b6eac3b874c6c4961f08d35258f466`；owner 144 行 hash `c032d43eb8555e5fb2bc6e2123073213fcfb7714d02474ddfb09c08a6f1b85ab`；DB `hydra_jwk=0 hydra_client=0`；core 0、proxy-tmp 0、`/tmp` 残留 0、runtime 私钥键 0、marker 0。
- 边界披露：内核 WORM 不可用，不将当前实现改称 WORM；Owner 通道是隔离实验室接收/确认端点，不是生产分页/邮件/工单系统；`X-Change-Ticket` 仅校验必填与格式，未接外部审批系统；`--dev`、SQLite、单执行操作员为实验室偏差。

### 操作窗口与清理

- 统一操作窗口 `2026-12-23 14:00–18:00 Asia/Shanghai`（`evidence/env/execution_controls.txt`）；首轮实际采集 14:02–14:17，修订轮实际采集 15:08–15:17，均在窗口内。
- 最终 DB 0、`proxy-tmp` 空、无 core、`/tmp` 无残留。

## 3. 请求复核范围与输出

1. 复核修订提交与基线 `dad92fa` 的差异是否仅限本工单授权范围，并说明是否保持基线历史。
2. 逐项复核 R-G1～R-G4 是否关闭；逐项给出 `R-G1`、`R-G2`、`R-G3`、`R-G4` 结论。
3. 独立判断 G1～G4 是否满足工单 §5 验收要求；对 `--dev`、应用层 append-only（非内核 WORM）、实验室 Owner 端点、单执行操作员等偏差给出 `R-DEV` 接受/不接受意见。
4. 核实 `T-12: NOT_RUN / EXTERNAL_DEPENDENCY`；核实未创建 PR、未启动 `WO_OD_Q3A_05`、未扩大生产/KMS/HSM/Q5/Q8c/正式登记授权。
5. 给出最终 `REVIEWER_IMPLEMENTATION_EVIDENCE_REVIEW` 建议状态（`PASS` / `CHANGES_REQUIRED`）及下一步建议。

## 4. 执行方声明

- 本次修订为执行方在隔离实验室的自检与整改，不构成独立验收结论；在 Reviewer 给出新结论前 `G1`～`G4` 不登记为独立通过。
- 未修改冻结设计 `OD_Q3A_03_ADMIN_API_AND_KEY_MANAGEMENT_DESIGN_20261223.md`（SHA-256 `BE349C705780EE015E16E45E4705D85D1BAC6FCFF203497BD52F6E0F390DFDD3`）或 `OWNER_DECISION_OD_Q3A_03_20261223.md`（`27F3F9BC14778A0C4E2AB7011E440F78901002198DA7B797A76817D34EAA5062`）。
- 未创建 PR；未启动 `WO_OD_Q3A_05`；生产部署、生产密钥、KMS/HSM、`Q5`/`Q8c`、正式登记变更继续 `NOT_GRANTED`。