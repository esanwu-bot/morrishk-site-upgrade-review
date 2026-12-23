# Owner 实施授权记录：WO_OD_Q3A_04（Admin API 安全加固）

- **记录编号：** `OWNER_IMPLEMENTATION_AUTHORIZATION_OD_Q3A_04_20261223`
- **授权日期：** 2026-12-23
- **Owner：** `wuxiaoxian`（依据既有 Owner 决策签署身份；本记录为执行方登记）
- **授权方式：** Owner 在本轮会话中明确指令“授权实施”，并指定唯一环境标识 `ENV-Q3A-04-ISOLATED-01`；执行方据此登记，不另附独立签字页。
- **授权状态：** `AUTHORIZED`
- **工单状态：** `WO_OD_Q3A_04: IN_PROGRESS`（首轮实施、R-G1～R-G4 修订提交 `87dc34f8` 及 `WO-04-R1` G4 生命周期闭合自检已提交，待独立 Reviewer 复核；不宣称独立验收通过）
- **复核基线：** `dad92fa7a53cbb8e9dadd4bbb4e035548b98b359`（修订前基线）；`87dc34f8f0bb07b79b4a5832d98d93caafeb1f31`（R1 收尾前基线）；均保留在 `review/20261223-od-q3a-04-implementation` 历史中；未创建 PR
- **授权环境：** `ENV-Q3A-04-ISOLATED-01`（唯一指定隔离非生产环境）
- **工单：** `WO_OD_Q3A_04_ADMIN_API_HARDENING_20261223`

> 本记录只登记 Owner 对 `WO_OD_Q3A_04` 的隔离非生产实施授权，不改变冻结设计、Owner 决策记录、`OD-Q3A-02`、`Q5`/`Q8c`、生产部署或正式登记状态。

## 1. 授权内容

| 字段 | 授权内容 |
|---|---|
| 工单 | `WO_OD_Q3A_04` |
| 环境 | `ENV-Q3A-04-ISOLATED-01` |
| 授权范围 | `WP-01`～`WP-05`：Admin API 网络隔离、mTLS 代理与 RBAC、私钥响应清洗、审计与责任控制、G1～G4 验收与证据收集 |
| 允许操作 | 在隔离非生产环境搭建 public/admin 双进程与 Unix socket；部署 mTLS 代理；配置实验室 CA、服务端证书与角色客户端证书；使用专用测试密钥与合成测试数据；执行 G1～G4 自检并收集证据 |
| 密钥限制 | 仅允许专用测试密钥；禁止接触、读取、导出、轮换、删除或复用任何生产密钥；测试结束后清理测试密钥并留证 |
| 数据限制 | 仅使用合成测试数据；不复制生产数据库、生产流量或真实用户数据 |
| 授权操作窗口（UTC+8） | 2026-12-23 14:00–18:00；首轮实际证据采集 14:02–14:17；修订轮实际证据采集 15:08–15:17；`WO-04-R1` G4 闭合操作 15:25:52（统一使用本窗口） |
| 验收边界 | G1～G4 分别提供可复核证据；未通过的 Gate 不得标记为通过；关键 Gate 失败即停止后续验收 |
| T-12 | `NOT_RUN / EXTERNAL_DEPENDENCY`，不纳入本工单执行授权，不计入本工单测试完成率或验收通过结果 |
| 授权期限 | 至本工单 G1～G4 证据经独立 Reviewer 复核并提交 Owner 决策为止；如需延长操作窗口，须 Owner 单独确认 |

## 2. 明确排除

以下事项不在本次授权内，也不得由本次授权推定：

- 生产环境变更、生产 Hydra 部署；
- 真实生产密钥的创建、读取、导出、轮换、删除；
- KMS/HSM 采购、生产接入、部署或实验室 HSM 评估；
- `Q5`、`Q8c` 实施；
- `WO_OD_Q3A_05`、`WO_OD_Q3A_06` 及后续生命周期/删除闸门实施；
- `T-12` 执行；
- AS 最终选型或最终批准；
- 正式登记变更、生产网络/DNS/Nginx/TLS/身份体系/日志平台变更。

## 3. 执行前置条件与已满足情况

Owner 授权要求执行方先完成环境准备并提交可复核证据；未满足前置条件不得开始技术实施。执行方登记的实际状态如下：

| 前置条件 | 状态 | 说明 |
|---|---|---|
| 环境实例、Hydra 部署及版本清单 | 已完成 | `ENV-Q3A-04-ISOLATED-01`；Hydra v2.3.0（Git `ee8c339...`，SQLite） |
| 网络隔离、Admin API 无公网/TCP 暴露 | 已完成 | public `127.0.0.1:4444`；proxy `127.0.0.1:8443`；Admin 仅 `/run/odq3a04/admin.sock`；无 4445 TCP |
| Unix socket 权限及代理身份访问控制 | 已完成（修订，Reviewer 对 `87dc34f8` 判定“证据支持通过”） | 共享 `hydra-svc` 已删除；`hydra-admin` uid 999 仅运行 admin，`hydra-public` uid 998 仅运行 public；`proxy-svc` 是 `proxy-clients` 唯一成员；admin socket `0660 root:proxy-clients`，父目录 `0711 root:root`；`hydra-admin`/`hydra-public`/`user`/`probe-unpriv` 直连均被拒绝；`hydra-public` admin socket inode 匹配 0 |
| 专用测试密钥和合成测试数据清单 | 已完成（修订，G4 闭合后复核） | 仅合成 key；每项测试后删除；最终 `hydra_jwk=0`、`hydra_client=0`；无 core、无临时残留 |
| 执行人员权限、操作窗口及停止条件 | 已完成（修订） | 统一操作窗口 `14:00–18:00`；修订证据采集 `15:08–15:17`；`WO-04-R1` 审计闭合 15:25:52；见 `evidence/env/execution_controls.txt` |
| 环境准备与核验报告 | 已完成（R1 收尾提交，待复核） | `WO_OD_Q3A_04_ENV_PREP_AND_VERIFICATION_REPORT_20261223.md`；G4 最终 `dangling_pre=[]`、审计 218 行 |

> 说明：执行方在完成环境准备后已产生 G1～G4 自检证据；这些证据和本授权登记均须提交独立 Reviewer 复核。环境准备完成不等于 G1～G4 已被独立验收，也不等于生产或后续工单获得授权。

## 4. 执行与验收要求

1. 仅可在 `ENV-Q3A-04-ISOLATED-01` 操作；所有测试使用专用测试密钥与合成数据。
2. G1～G4 必须分别提交可复核证据；任何关键 Gate 失败必须停止、记录根因、修复并复测。
3. 审计存储不可用、写入失败、确认超时或完整性校验失败时，强制审计的敏感管理操作必须拒绝执行或停止后续操作，不得静默降级。
4. `T-12` 保持 `NOT_RUN / EXTERNAL_DEPENDENCY`；不得以简化测试替代或改写其原始定义。
5. 测试密钥使用后删除并记录；不得将原始私钥响应、Token、client secret 或真实用户数据写入日志、缓存、临时文件或报告。
6. 不得修改已冻结的 `OD_Q3A_03_ADMIN_API_AND_KEY_MANAGEMENT_DESIGN_20261223.md`、`OWNER_DECISION_OD_Q3A_03_20261223.md`、设计工单、审核仓库冻结包或 PR #4。

## 5. 停止与撤销条件

出现以下任一情形，立即停止实施与测试并保留证据：

- G1～G4 任一关键 Gate 失败且不能在授权范围内修复；
- 出现非回环管理面暴露、Admin TCP 端口或未授权本地进程可访问 Admin socket；
- 接触或疑似接触生产密钥、生产环境、真实用户数据；
- 范围扩张到 KMS/HSM、`Q5`/`Q8c`、`T-12`、生产部署或正式登记变更；
- 审计失败无法解释或无法确认敏感操作已可靠记录；
- Owner 或独立 Reviewer 要求停止或撤销授权。

Owner 可随时撤销本授权；撤销后不得继续实施，已产生证据保留供复核。

## 6. 状态记录

| 项目 | 状态 |
|---|---|
| `WO_OD_Q3A_03` | `DESIGN_COMPLETED` |
| `OD-Q3A-03` | `OWNER_DECIDED / SIGNED` |
| `WO_OD_Q3A_04` | `IN_PROGRESS` |
| `REVIEWER_WORK_ORDER_REVIEW` | `PASS` |
| `OWNER_IMPLEMENTATION_AUTHORIZATION` | `AUTHORIZED` |
| `REVIEWER_IMPLEMENTATION_EVIDENCE_REVIEW` | `CHANGES_REQUIRED`（基线 `dad92fa`；提交 `87dc34f8` G4 待整改）；R1 收尾后 `PENDING` 独立复核 |
| `REVIEWER_IMPLEMENTATION_EVIDENCE_REVIEW.REVISION_BASELINE` | `dad92fa7a53cbb8e9dadd4bbb4e035548b98b359`（修订前）；`87dc34f8f0bb07b79b4a5832d98d93caafeb1f31`（R1 收尾前） |
| `G1`～`G3` 独立验收 | Reviewer 判断“证据支持通过”（未环境复测）；待最终汇总确认，不登记为已通过 |
| `G4` 独立验收 | 自检已闭合（`dangling_pre=[]`），独立状态待复核；不登记为已通过 |
| `OWNER_IMPLEMENTATION_AUTHORIZATION.ENV` | `ENV-Q3A-04-ISOLATED-01` |
| `WO_OD_Q3A_05` | `NOT_ISSUED` |
| `WO_OD_Q3A_06` | `NOT_ISSUED` |
| `OD-Q3A-02` | `OPEN` |
| `T-12` | `NOT_RUN / EXTERNAL_DEPENDENCY` |
| `PRODUCTION_DEPLOYMENT` | `NOT_GRANTED` |
| `Q5_IMPLEMENTATION` | `NOT_GRANTED` |
| `Q8c_IMPLEMENTATION` | `NOT_GRANTED` |
| `FORMAL_REGISTRATION_CHANGE` | `NOT_GRANTED` |
| `KMS_HSM` | `NOT_GRANTED` |

## 7. 关联交付物

- `WO_OD_Q3A_04_ENV_PREP_AND_VERIFICATION_REPORT_20261223.md`（R1 收尾 SHA-256 `C99C2FB2DE9D81870E7305B8A1AC7986A39CFCB32625BCB5498C7A33AD85E9A4`；前版 `87dc34f8` 报告 `6A94CC2B...` 保留在 Git 历史）
- `WO_OD_Q3A_04_R1_EVIDENCE_20261223.zip`（SHA-256 `16FABC6ED684A9895F2938489DCF39245AFCF029877D1D3BDA4501ACB9E4268C`；前两轮 zip 保留在 Git 历史与实验室目录）
- 证据清单：`evidence/SHA256SUMS.txt`（27 项；SHA-256 `53B9EE98213FCD952A9AE2F76FB9DEAE6411951F2FD2D715D7DCF5278BE83BB1`）
- 实验室证据目录：`/home/user/Doubao/chats/38461371714362370/od_q3a_04_lab/evidence/`

> 下一步：将 R1 收尾提交、更新后的报告、工单与审核包交独立 Reviewer 复核 G4 闭合（`dangling_pre=[]`、seq 218 终结记录）及 53 项原始字节哈希；Reviewer 新结论出具前，不宣称独立验收通过，不创建 PR，不启动 `WO_OD_Q3A_05` 或任何生产/KMS/HSM 活动。另请 Reviewer 注意：本轮审计为独立 UID append-only sink，**不是内核 WORM**；F3 终结记录为恢复后 root 经 sink 追加的对账记录；Owner 告警为隔离实验室接收端点，不是生产通知系统。