# WO_OD_Q3A_04 环境准备与核验报告（隔离实验室自检）

- **报告编号：** `WO_OD_Q3A_04_ENV_PREP_VERIFY_20261223`
- **工单：** `WO_OD_Q3A_04_ADMIN_API_HARDENING_20261223`
- **授权环境：** `ENV-Q3A-04-ISOLATED-01`
- **报告日期：** 2026-12-23
- **报告状态：** `ENV_PREP_COMPLETED / SELF_TEST_G1_G4_PASS / PENDING_INDEPENDENT_REVIEW`
- **执行方：** 实验室执行侧（Linux 云主机 `vm`，OS 用户 `user` 及受限服务账户）
- **Owner 实施授权：** `AUTHORIZED`（见 `OWNER_IMPLEMENTATION_AUTHORIZATION_OD_Q3A_04_20261223.md`）
- **独立 Reviewer 实施证据复核：** `PENDING`
- **T-12：** `NOT_RUN / EXTERNAL_DEPENDENCY`
- **生产部署 / 生产密钥 / KMS-HSM / Q5 / Q8c / 正式登记变更：** `NOT_GRANTED`
- **实验室根目录：** `/home/user/Doubao/chats/38461371714362370/od_q3a_04_lab`
- **证据目录：** 上述根目录下 `evidence/`；校验清单 `evidence/SHA256SUMS.txt`

> 本报告是执行侧在 `ENV-Q3A-04-ISOLATED-01` 中完成环境准备和 G1～G4 自检后形成的证据包说明，不是独立 Reviewer 的验收结论。所有“通过”均指执行侧自检结果，最终是否通过由独立 Reviewer 复核并提交 Owner 决策。

## 1. 授权与执行边界

### 1.1 Owner 授权输入

Owner 在本轮会话中明确指令“授权实施”，并指定唯一环境标识 `ENV-Q3A-04-ISOLATED-01`。执行方据此登记实施授权，范围为 `WP-01`～`WP-05`，仅限隔离非生产环境、专用测试密钥和合成测试数据。

| 项目 | 记录 |
|---|---|
| 工单 | `WO_OD_Q3A_04` |
| 环境 | `ENV-Q3A-04-ISOLATED-01` |
| 授权范围 | `WP-01`～`WP-05`：管理面隔离、mTLS 代理与 RBAC、私钥响应清洗、审计与故障关闭、G1～G4 验收证据 |
| 授权操作窗口（UTC+8） | 2026-12-23 14:00–18:00；实际证据采集 14:02–14:17 |
| 授权记录 | `OWNER_IMPLEMENTATION_AUTHORIZATION_OD_Q3A_04_20261223.md` |
| 执行方权限 | 实验室 OS 用户 `user` 可免密 sudo；服务账户 `hydra-svc`、`proxy-svc`、`probe-unpriv` 均为 nologin 账户 |
| 停止条件 | G1～G4 任一失败、出现非回环管理面暴露、接触生产密钥/生产环境、范围扩张到 KMS/HSM/Q5/Q8c/T-12、审计不可解释失败、Owner/Reviewer 要求停止 |
| 撤销条件 | Owner 可随时撤销；撤销后立即停止测试并保留证据 |

### 1.2 未修改的冻结对象

本报告对应的实施仅修改隔离实验室文件和本工单状态，未修改：

- 冻结设计 `OD_Q3A_03_ADMIN_API_AND_KEY_MANAGEMENT_DESIGN_20261223.md`（SHA-256 `BE349C705780EE015E16E45E4705D85D1BAC6FCFF203497BD52F6E0F390DFDD3`）；
- `OWNER_DECISION_OD_Q3A_03_20261223.md`；
- 设计工单 `WO_OD_Q3A_03`、`OD-Q3A-02` 记录、审核仓库既有冻结包、PR #4。

### 1.3 明确排除

本次未执行、也未声称通过：

- 生产部署、生产密钥操作、生产网络/DNS/Nginx/TLS/身份体系变更；
- KMS/HSM 采购、生产接入或实验室 HSM 测试；
- `Q5`、`Q8c` 实施；
- `WO_OD_Q3A_05`、`WO_OD_Q3A_06` 实施；
- `T-12`（HSM 轮换冲突、先删旧后建新、失败注入、恢复路径）；
- 正式登记变更或 AS 最终批准。

## 2. 环境清单

详细脱敏清单见 `evidence/env/env_inventory.txt`、`cert_inventory.txt`、`db_inventory.txt`。

| 项目 | 结果 |
|---|---|
| 环境标识 | `ENV-Q3A-04-ISOLATED-01`（`ENV_ID` 文件一致） |
| 主机 | Linux x86_64，Ubuntu 22.04.5 LTS，内核 6.6.95.bck.4-rc6 |
| Hydra | v2.3.0；Git 提交 `ee8c339ddada3a42529c0416897abc32bad03bbb`；SQLite 模式 |
| Hydra 二进制 SHA-256 | `ad8f868815383d3d47663ce59234d9a602e22b24bb53c8d487c171cd097469d9` |
| Go 工具链 | go1.23.0 linux/amd64 |
| 代理二进制 | `$LAB/bin/od-mtls-proxy`；SHA-256 `81849eeeca6da8fc8a6ea8b1c33bb5ca63831781bb87f0f6487f4d11fd785efc`（当前自检构建） |
| 代理源码 SHA-256 | `6f9c0adafeae6f7a97120f132efa0bbb30c1a22e913edab943d56f72f1cf1a02` |
| 配置 SHA-256 | `2a34c1006f212f3cd7a9961a8c2543b8857b0106ca745836f06f87e9fe8c8b0a` |
| SQLite 数据库 SHA-256 | `588557ce8ab29f7a663d7367e5e61840d4424699cd6cbfe327a6828a1661193b` |
| 服务账户 | `hydra-svc` uid 1235/gid 1236；`proxy-svc` uid 1236/gid 1237；`probe-unpriv` uid 1237/gid 1238（不在 `hydra-admin`） |
| 管理组 | `hydra-admin` gid 1235，成员 `hydra-svc`、`proxy-svc` |
| public 监听 | `127.0.0.1:4444`（仅回环；无 4445 TCP） |
| Admin 监听 | `/run/odq3a04/admin.sock`（Unix socket；`srw-rw---- hydra-svc:hydra-admin`；目录 `0750`） |
| 代理监听 | `127.0.0.1:8443`（mTLS，强制客户端证书） |
| 证书体系 | 实验室 CA；服务端 SAN `127.0.0.1` / `localhost`；角色证书含 `CN` + `URI:spiffe://od-q3a-04-isolated-01/role/<role>`；另有 `unknown-role` 与 wrong-CA 负向证书 |
| 代理运行时证书 | `$LAB/certs/proxy-runtime`（`0700 proxy-svc:proxy-svc`），`server.key` 为 `0600 proxy-svc:proxy-svc` |
| 数据库测试数据 | `hydra_jwk` 0 行；`hydra_client` 0 行；OAuth2 表均为 0 行（`networks` 1 行、`schema_migration` 212 行） |

### 2.1 环境偏差与披露

1. **`--dev` 启动参数：** 实验室 issuer 为 `http://127.0.0.1:4444`，Hydra v2.3.0 在非 TLS issuer 下需要 `--dev` 才能启动；因此 public/admin 均以 `--dev` 运行。该配置仅用于隔离实验室，不构成生产配置；生产不得沿用 `--dev`。
2. **Admin socket 路径调整：** 原计划使用 `$LAB/run/admin.sock`。实际发现该宿主文件系统（`hpvs_fs`）对补充组遍历存在不一致现象，导致 `proxy-svc` 虽在 `hydra-admin` 组内仍无法稳定访问 `$LAB/run`。将运行时 socket 移到 `/run/odq3a04/admin.sock`（`0750 hydra-svc:hydra-admin`）后，组权限在本地运行文件系统上稳定生效；G1 证据均针对最终路径 `/run/odq3a04/admin.sock`。这是实验室环境适配，不是生产路径决策。
3. **代理证书副本：** 代理使用 `certs/proxy-runtime` 下的服务端证书/CA 副本和 `0600` 私钥；原始 CA 私钥与客户端私钥仍由执行用户持有（`0600`）。未将生产证书或生产私钥带入实验室。
4. **网络隔离实现方式：** 未新增主机防火墙规则；隔离依靠 public/proxy 仅绑定 `127.0.0.1`、Admin 仅 Unix socket、无非回环监听。证据显示非回环主机地址访问 4444/8443 均 connection refused。生产环境仍需独立网络控制与防火墙基线。
5. **审计存储性质：** 实验室使用追加打开 + 文件权限 + SHA-256 哈希链 + 启动完整性校验，不等同于内核级 WORM/独立审计存储。生产 WORM 与运维不可篡改证明仍需在后续部署中验证；本报告明确不宣称已具备生产 WORM。
6. **Owner 告警通道：** 实验室以 `alerts.jsonl`（`0640 proxy-svc:user`）模拟 Owner 可见告警；不是实际分页/邮件/工单通道。
7. **Break-glass：** 实验室默认策略禁用 `break-glass` 角色（默认拒绝），未实现或测试真实破玻璃流程。
8. **测试密钥：** 所有 key 为合成测试 key；结束前已删除，数据库 `hydra_jwk=0`。未接触生产密钥、KMS 或 HSM。

## 3. 实施摘要

### WP-01 管理面隔离

- 拆分 `hydra serve public` 与 `hydra serve admin` 两个进程；public 仅 `127.0.0.1:4444`，admin 仅 `/run/odq3a04/admin.sock`，不监听 4445 TCP。
- public 进程文件描述符检查：`/proc/<public_pid>/fd` 中未发现 `admin.sock`/`odq3a04`（见 `g1_isolation.txt`）。
- socket 目录 `0750 hydra-svc:hydra-admin`，socket `0660 hydra-svc:hydra-admin`；`proxy-svc` 可连接，`probe-unpriv` 与普通 `user` 连接被拒绝。
- 运行时权限漂移自检：将 socket 临时改为 `0600` 或目录去掉执行位后，代理到后端返回 502；恢复后返回 200。该测试验证权限变化会被内核连接检查生效，不构成持续权限监控。

### WP-02 mTLS 代理与 RBAC

- 代理监听 `127.0.0.1:8443`，TLS 要求并验证客户端证书；从证书 `CN` + SPIFFE URI 映射角色；未知角色/无证书/错误 CA 均拒绝。
- 角色白名单：
  - `monitor-reader`：仅 `GET /version`、`/health/alive`、`/health/ready`；
  - `client-admin`：仅 `/admin/clients` 及单段 `/admin/clients/{id}` 的 GET/POST/PUT/DELETE；
  - `key-custodian`：仅 `POST /admin/keys/{set}`（`hydra.openid.id-token`、`hydra.jwt.access-token`）；
  - `key-deletion-operator`：仅 `DELETE /admin/keys/{set}/{kid}`，且必须携带格式有效的 `X-Change-Ticket`；
  - `break-glass`：实验室默认禁用；其他一律默认拒绝。
- 路径校验拒绝 `..`、百分号编码、`//`、`?`、`;`、控制字符；不信任 `X-Forwarded-*`/`X-Admin` 等外部头。

### WP-03 私钥响应清洗

- 默认阻断所有 `GET /admin/keys*`；只有 `key-custodian` 的 `POST /admin/keys/{set}` 可返回清洗后的 key set。
- 清洗严格：顶层只允许 `keys`；每个 JWK 只允许 `use/kty/kid/alg/x5c/n/e/crv/x/y`；删除 `d/p/q/dp/dq/qi/oth/k`；未知字段、类型错误、缺失必要字段、空集合、截断/部分/格式异常、嵌套未知对象均 fail-closed。
- 代理缓冲后端响应并限制最大字节数（默认 8 MiB；故障注入实例 50 字节）；超过限制或读取不完整返回 502，不转发任何正文。
- 原始后端响应不写日志、不写临时文件、不进审计；审计只记录请求元数据与 `cleaned` 标志。

### WP-04 审计与故障关闭

- 审计事件为 JSONL，字段包含 `ts/event_id/env/role/method/path/decision/reason/status/request_id` 等；敏感事件写入 `alerts.jsonl`（模拟 Owner 可见）。
- 审计日志采用 SHA-256 哈希链：每条事件含 `seq`、`prev_hash`、`hash`；启动时逐行校验，发现篡改/权限错误即进入 degraded，敏感操作 503。
- 审计写入使用追加打开 + `fsync` + 可配置确认超时（默认 2s；故障注入 1ns）；存储不可用、写入失败、确认超时、完整性失败时拒绝后续敏感操作并写失败告警/日志，不静默降级。
- 当前主要审计：57 行，最后 seq 57，哈希链校验通过，最后 hash `b9e321008f1e1b9dfc02929ebd13825a8c023d0e5545361f2dd9af5651a15ea2`；未发现私钥字段键。

### WP-05 验收与证据

- 已执行 G1～G4 自检及 T-08 相关清洗验证；未执行 T-12；未开始 WO_OD_Q3A_05。
- 证据文件 SHA-256 清单：`evidence/SHA256SUMS.txt`（当前 40 个文件，不含清单自身；评审时以清单重算为准）。

## 4. G1 管理面不可绕过：自检结果

| 检查 | 结果 | 证据 |
|---|---|---|
| public/admin 拆分、监听快照 | PASS：仅 `127.0.0.1:4444` 与 `127.0.0.1:8443`；无 4445 TCP；Unix socket `/run/odq3a04/admin.sock` | `evidence/g1/g1_isolation.txt` |
| socket owner/group/mode | PASS：`srw-rw---- hydra-svc:hydra-admin 660`；目录 `drwxr-x--- hydra-svc:hydra-admin 750` | `g1_isolation.txt` |
| 非授权本地进程访问 | PASS：`probe-unpriv` 连接失败；目录遍历失败；普通 `user` 连接失败 | `g1_socket_access.txt` |
| 授权代理访问 | PASS：`proxy-svc` 直连 `/version` 返回 200；代理转发 monitor `/version` 返回 200 | `g1_socket_access.txt` |
| 直连 Admin TCP | PASS：`127.0.0.1:4445` connection refused | `g1_tcp_denials.txt` |
| 公网/业务网入口 | PASS：public 4444 的 `/admin/keys/...` 返回 404；主机 IP 的 4444/8443 均 refused | `g1_tcp_denials.txt` |
| public 进程无 Admin socket 挂载 | PASS：public PID fd 扫描 NONE | `g1_isolation.txt` |
| 运行时权限变化 | PASS（受控自检）：socket 改 0600 后代理 502；目录去掉 x 后 502；恢复 0660/0750 后 200 | `g1_runtime_permission_drift.txt` |
| 路径/头绕过 | PASS：`..`、编码、双斜杠、query、分号均 400；伪造头仍 403 | `evidence/g2/g2_matrix.log` |

说明：G1 没有持续权限变化监控；运行时权限测试是执行侧手动限制后恢复，用来证明内核连接检查生效，不等同于生产监控能力。

## 5. G2 身份与权限：自检结果

| 测试 | 期望 | 实际 | 结果 |
|---|---|---|---|
| 无客户端证书 | TLS 拒绝 | `tlsv13 alert certificate required`，HTTP 000 | PASS |
| wrong-CA 客户端证书 | TLS 拒绝 | `tlsv1 alert unknown ca`，HTTP 000 | PASS |
| unknown-role 访问 `/version` | 403 | 403 `unknown role` | PASS |
| break-glass 访问 `/version` | 403 | 403 `break-glass disabled in lab default policy` | PASS |
| monitor-reader `/version` | 200 | 200 `v2.3.0` | PASS |
| monitor-reader `/admin/clients`、`/admin/keys/...` | 403 | 403 | PASS |
| 伪造 `X-Forwarded-User`/`X-Admin`/`X-Client-Cert` | 403 | 403 | PASS |
| client-admin `/admin/clients` | 200 | 200 `[]` | PASS |
| client-admin `/admin/keys/...` | 403 | 403 | PASS |
| key-custodian `GET /admin/keys/...` | 403 | 403 | PASS |
| key-custodian `DELETE ...` | 403 | 403 | PASS |
| key-deletion-operator 无 ticket DELETE | 403 | 403 | PASS |
| key-deletion-operator 带 ticket DELETE | 204 | 204 | PASS |
| 路径 `..`/编码/`//`/query/分号 | 400 | 400 `invalid_path` | PASS |
| 直连 public 4444 `/admin/keys/...` | 404 | 404 | PASS |

证书与私钥权限：服务端 `server.key` 600 `proxy-svc`；客户端角色 key 600 `user`；CA key 600 `user`；证书链 `openssl verify` OK。详见 `evidence/g2/`。

## 6. G3 私钥响应保护：自检结果

| 检查 | 结果 | 证据 |
|---|---|---|
| 后端原始响应基线 | 直接 Admin socket `POST` 返回 JWK 字段含 `d,dp,dq,p,q,qi`（原始正文未保存） | `evidence/g3/raw_baseline_fields.txt` |
| 代理清洗响应 | 201；顶层仅 `keys`；JWK 字段为 `alg,e,kid,kty,n,use`；`x-response-cleaned: true`；无私钥字段 | `g3/key_create_status.txt`、`key_create_headers.txt`、`key_create_check.txt`、`key_create_response.json` |
| 未知字段/嵌套 JWK | fail-closed 拒绝（单元测试） | `evidence/go-unit-tests.log` |
| 格式异常/部分/截断/空集合/缺失字段 | fail-closed 拒绝（单元测试 + 集成错误路径） | `go-unit-tests.log`、`g3/backend_error_path.txt` |
| 超大响应 | 50 字节限制实例返回 502 `backend_response_too_large_or_unreadable`；未转发正文；清理后数据库 0 key | `g3/oversize_response_path.txt`、`oversize_fault_proxy.log` |
| 后端错误响应 | Hydra 400 被代理映射为 502 `backend_error_response_not_forwarded`，不转发错误正文 | `g3/backend_error_path.txt` |
| 删除与清理 | 带 ticket DELETE 返回 204；`odq3a04-proxy-test-key-002`、`odq3a04-test-key-001`、`odq3a04-g3-raw-baseline-001`、`odq3a04-g3-oversize-001` 均已删除；最终 `hydra_jwk=0` | `g3/delete_with_ticket.txt`、`delete_prior_test_key.txt`、`delete_raw_baseline.txt`、`g3/oversize_response_path.txt`、`final_state.txt` |
| 原始正文不落日志/缓存/临时文件 | 代理审计只记录元数据；未发现私钥字段键；未写原始响应文件 | `g4/audit_summary.txt`、`g3/raw_baseline_fields.txt` |

说明：T-08 的完整原始定义仍以冻结设计文档为准；本报告给出执行侧覆盖证据，不替代独立 Reviewer 对 T-08 的复核。流式响应在代理中被完整缓冲后才清洗；代理不提供流式透传路径，截断/部分响应在单元测试中拒绝。

## 7. G4 审计与故障关闭：自检结果

| 检查 | 结果 | 证据 |
|---|---|---|
| 审计事件完整性/哈希链 | PASS：57 行，seq 1–57，链校验通过 | `g4/audit_summary.txt`、`g4/audit_chain_verify_final.txt` |
| 脱敏检查 | PASS：审计/告警均未发现 `d/p/q/dp/dq/qi/oth/k` 私钥字段键 | `g4/audit_summary.txt` |
| 权限 | 审计/告警 `0640 proxy-svc:user`；目录 `2770 proxy-svc:user`（Owner 可读、运行账户可写；非内核 WORM） | `g4/audit_permissions.txt` |
| 告警可见性 | `alerts.jsonl` 记录敏感允许/拒绝事件；故障注入有 `audit_failure` 告警 | `g4/alerts_tail.txt`、`g4/g4_*` |
| 审计存储不可用 | 503 `audit_unavailable`；key 未创建；告警含 `no such file or directory` | `g4/g4_audit_storage_unavailable.txt`、`g4_storage_fault_proxy.log` |
| 审计写入失败 | 503；key 未创建；告警含 `permission denied` | `g4/g4_audit_write_failure.txt`、`g4_write_failure_proxy.log` |
| 写入确认超时 | 1ns 注入下 503；key 未创建；告警 `audit_write_confirmation_timeout` | `g4/g4_audit_timeout.txt`、`g4_timeout_fault_proxy.log` |
| 完整性校验失败 | 篡改第 50 行后启动即 `audit line 50 hash mismatch`；敏感操作 503；key 未创建；告警 `integrity_check_failed` | `g4/g4_audit_integrity_failure.txt`、`g4_integrity_fault_proxy.log` |
| 故障恢复 | 主代理恢复正常 200；审计链保持有效；故障实例进程已停止 | `final_state.txt`、`g4/audit_chain_verify_final.txt` |

所有故障注入均验证“未创建 key”与“无审计不执行”。需要 Reviewer 注意：审计为文件级追加 + 哈希链，不是生产 WORM；`alerts.jsonl` 是实验室 Owner 可见模拟，不是实际通知渠道。

## 8. 验收关口汇总

| 关口 | 执行侧自检 | 主要证据 | 待独立复核事项 |
|---|---|---|---|
| G1 | PASS（隔离实验室） | `evidence/g1/*`、`final_state.txt` | 复核路径、socket 访问、运行时权限、监听与 public fd 证据 |
| G2 | PASS | `evidence/g2/*` | 复核证书链、负向 TLS、RBAC 矩阵、路径/头绕过 |
| G3 | PASS（T-08 覆盖证据） | `evidence/g3/*`、`go-unit-tests.log` | 复核原始/清洗对照、未知/嵌套/截断/超大/错误路径、T-08 定义映射 |
| G4 | PASS（文件级审计与故障注入） | `evidence/g4/*`、`g4/*` | 复核哈希链、故障注入、恢复记录、Owner 可见性；确认生产 WORM 为后续要求 |

**执行侧结论：** G1～G4 在 `ENV-Q3A-04-ISOLATED-01` 自检通过；`T-12` 保持 `NOT_RUN / EXTERNAL_DEPENDENCY`，不计入本工单测试完成率或验收通过结果。最终验收状态待独立 Reviewer 复核。

## 9. 测试追溯（按工单 §5.1）

| 测试 | 本报告覆盖 | 状态 |
|---|---|---|
| `T-01`～`T-02`、`T-05`～`T-07` | G1 隔离、socket 权限、直连拒绝、public 入口隔离、运行时权限 | 自检覆盖，待 Reviewer 按原始定义复核 |
| `T-03`～`T-06` | G2 mTLS、证书负向、RBAC 正反向、路径/头绕过、默认拒绝 | 自检覆盖，待 Reviewer 按原始定义复核 |
| `T-08` | G3 原始/清洗对照、未知/嵌套/截断/超大/错误路径、fail-closed | 自检覆盖，待 Reviewer 按原始定义复核 |
| `T-16` | G4 审计哈希链、告警、故障注入、恢复记录 | 自检覆盖，待 Reviewer 按原始定义复核 |
| `T-12` | HSM 轮换冲突等 | `NOT_RUN / EXTERNAL_DEPENDENCY` |
| `T-10`、`T-14`、`T-15`、`T-17` | 后续生命周期/缓存/删除闸门 | `NOT_IN_SCOPE`，移交 `WO_OD_Q3A_05` |

## 10. 缺陷、修复与残余风险

### 10.1 自检中发现并修复的缺陷

1. **client-admin 基础路径授权过严：** 初版 `authorize` 对 `/admin/clients` 误判为子路径而返回 403；已修复为精确匹配基础路径或单段子路径，并重跑 G2 矩阵，`client-admin GET /admin/clients` 返回 200。该修复未扩大角色到 `/admin/keys`。
2. **清理器缺失必需字段校验：** 初版对缺失 RSA `n/e` 或 EC `crv/x/y` 未报错；已修复为类型断言后校验必需字段，并增加单元测试；`go test` 全部通过。
3. **代理后端 keep-alive 影响权限漂移测试：** 初版复用 Unix socket 连接，目录去掉执行位后旧连接仍可用；已关闭后端 keep-alive，运行时权限变化测试重新执行并得到预期 502/200。
4. **审计超时后可能留下无结果的前置事件：** 写入确认超时后 goroutine 可能仍落盘 pre 事件；当前通过 degraded 标记、失败告警（`audit_failure`）和 stderr 日志标识操作中断，不再执行后续敏感操作。此行为已在超时故障注入证据中展示；生产应使用具备原子事务/独立审计服务的存储，避免此类模糊窗口。
5. **首次代理启动因宿主文件系统补充组遍历问题失败：** 已将 Admin runtime socket 移至 `/run/odq3a04`，并让代理使用专属运行时证书目录；最终 G1 证据基于调整后环境。

### 10.2 残余风险与未决项

- 独立 Reviewer 尚未对证据包做字节级哈希核验与内容复核；本报告不能替代该复核。
- 实验室使用 `--dev`、SQLite、单机回环、文件级审计和模拟 Owner 告警，不具备生产高可用、WORM、真实告警与独立运维分权。
- 未执行 HSM 相关 T-12；未验证密钥轮换/旧公钥删除/备份恢复（WO_OD_Q3A_05）。
- 未验证生产 KMS/HSM、生产证书、生产网络策略或生产数据库。
- 真实 `break-glass` 流程未启用/未验证。
- 审计超时后的“pre 事件可能存在但无 result”窗口需要在生产审计设计中处理；当前以 fail-closed 和告警暴露，不作为生产最终设计。
- 测试 key 已清理；`hydra_jwk=0`、`hydra_client=0`；实验室数据库仅保留 schema 与 `networks` 记录。
- 当前实验室进程仍在运行供 Reviewer 复核（public 6799、admin 6800、proxy 7952；以最新 `final_state.txt` 为准），后续由 Owner/Reviewer 决定保留或销毁。

## 11. 证据索引与校验

- 证据根：`/home/user/Doubao/chats/38461371714362370/od_q3a_04_lab/evidence/`
- 校验清单：`evidence/SHA256SUMS.txt`
- 关键文件：
  - `evidence/env/env_inventory.txt`
  - `evidence/env/cert_inventory.txt`
  - `evidence/env/db_inventory.txt`
  - `evidence/g1/g1_isolation.txt`
  - `evidence/g1/g1_tcp_denials.txt`
  - `evidence/g1/g1_socket_access.txt`
  - `evidence/g1/g1_runtime_permission_drift.txt`
  - `evidence/g2/g2_matrix.log`
  - `evidence/g2/g2_tls_negative.log`
  - `evidence/g2/g2_cert_permissions.log`
  - `evidence/g3/key_create_check.txt`
  - `evidence/g3/raw_baseline_fields.txt`
  - `evidence/g3/oversize_response_path.txt`
  - `evidence/g4/audit_summary.txt`
  - `evidence/g4/audit_chain_verify_final.txt`
  - `evidence/g4/g4_audit_storage_unavailable.txt`
  - `evidence/g4/g4_audit_write_failure.txt`
  - `evidence/g4/g4_audit_timeout.txt`
  - `evidence/g4/g4_audit_integrity_failure.txt`
  - `evidence/final_state.txt`
- 最终审计：57 行，最后 hash `b9e321008f1e1b9dfc02929ebd13825a8c023d0e5545361f2dd9af5651a15ea2`，链校验通过。
- 最终数据库：`hydra_jwk=0`，`hydra_client=0`。

## 12. 提交独立 Reviewer 的复核请求

建议 Reviewer 按以下顺序复核：

1. 核验 `evidence/SHA256SUMS.txt` 与证据文件字节；
2. 复核 Owner 授权记录与环境标识 `ENV-Q3A-04-ISOLATED-01` 的边界；
3. 复核 G1 的监听、socket 权限、非授权访问、public fd 与运行时权限证据；
4. 复核 G2 的证书负向、RBAC 正反向、路径/头绕过；
5. 复核 G3 的原始/清洗字段对照、未知/嵌套/截断/超大/错误路径及 T-08 原始定义映射；
6. 复核 G4 的哈希链、四类故障注入、恢复记录与 Owner 可见性；
7. 对实验室偏差（`--dev`、文件级审计、模拟告警、非生产路径）是否影响 G1～G4 接受作出独立判断。

在 Reviewer 出具结论前，不将本报告表述为独立验收通过，不启动 `WO_OD_Q3A_05`，不扩大生产/Q5/Q8c/KMS/HSM 授权。
