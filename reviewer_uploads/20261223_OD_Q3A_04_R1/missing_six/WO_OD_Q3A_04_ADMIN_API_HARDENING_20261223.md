# 工单：OD-Q3A-04 Admin API 安全加固实施

- **工单编号：** `WO_OD_Q3A_04_ADMIN_API_HARDENING_20261223`
- **当前状态：** `IN_PROGRESS`（Owner 实施授权已授予；首轮实施与提交 `87dc34f8` 经 Reviewer `CHANGES_REQUIRED`；已按 `WO-04-R1` 完成 G4 审计生命周期闭合及字节校验材料，待独立 Reviewer 复核）
- **工单性质：** 实施范围定义、环境准备要求、操作边界和验收设计；实际实施受 Owner 单独授权约束
- **Reviewer 工单复核：** `PASS`（第二轮定点复核；R1～R3 均已关闭）
- **Reviewer 工单哈希核验：** `NOT_PERFORMED`（Reviewer 基于文本做内容复核，未取得原始文件独立计算 SHA-256）
- **Owner 实施授权：** `AUTHORIZED`（环境 `ENV-Q3A-04-ISOLATED-01`；范围 `WP-01`～`WP-05`；记录见 `OWNER_IMPLEMENTATION_AUTHORIZATION_OD_Q3A_04_20261223.md`）
- **Reviewer 实施证据复核：** 基线 `dad92fa` → `CHANGES_REQUIRED`；提交 `87dc34f8` → `CHANGES_REQUIRED`（G1～G3 证据支持通过；G4 `PENDING_REMEDIATION`）；R1 收尾提交 → `PENDING`（未独立通过）
- **修订记录：** 2026-12-23 按首轮工单复核 R1～R3 修订；记录 Owner 实施授权及首轮实施证据；按 Reviewer 对 `dad92fa` 的 `CHANGES_REQUIRED` 完成 R-G1～R-G4 修订（提交 `87dc34f8`）；按 Reviewer 对 `87dc34f8` 的 G4 意见完成 `WO-04-R1`（审计生命周期闭合、G4 最终状态重生成、审核包原始字节校验，未创建 PR、未扩大范围）。不改变冻结设计文档或 Owner 决策记录。
- **关联决策：** `OD-Q3A-03`（已签署：`OWNER_DECIDED` / `SIGNED`，签署人 `wuxiaoxian`，日期 `2026-12-23`）
- **关联设计：** `OD_Q3A_03_ADMIN_API_AND_KEY_MANAGEMENT_DESIGN_20261223.md`（Reviewer 内容复核 `PASS`；哈希核验 `PASS`；冻结提交 `8c2e2899c6c8da7d1f809ef9e12f12313c0d60ee`；SHA-256 `BE349C705780EE015E16E45E4705D85D1BAC6FCFF203497BD52F6E0F390DFDD3`）
- **前序工单：** `WO_OD_Q3A_03_ADMIN_API_AND_KEY_MANAGEMENT_DESIGN_20261223`（`DESIGN_COMPLETED`，设计交付物已归档）
- **实施环境：** `ENV-Q3A-04-ISOLATED-01`（唯一指定隔离非生产环境）
- **编制日期：** 2026-12-23

> 本工单已完成编制并通过 Reviewer 内容复核。2026-12-23 Owner 已在本轮会话中明确授权在 `ENV-Q3A-04-ISOLATED-01` 实施 `WP-01`～`WP-05`，实施授权记录见 `OWNER_IMPLEMENTATION_AUTHORIZATION_OD_Q3A_04_20261223.md`。当前 `IN_PROGRESS` 表示隔离实验室环境准备和自检已开展；不改变 `OD-Q3A-02: OPEN` 及生产、KMS/HSM、Q5/Q8c、正式登记等仍为 `NOT_GRANTED` 的状态。

## 1. 工单目标与当前阶段

### 1.1 目标

依据已签署的 `OD-Q3A-03`（特别是 `O3-D-01`、`O3-D-02`、`O3-D-04`）和已通过复核的 `OD-Q3A-03` 设计文档，编制 Admin API 安全加固的实施范围、环境与操作边界、责任控制及验收设计，为后续独立复核和 Owner 单独实施授权提供可审查工单。

### 1.2 工单编制阶段范围

本轮仅完成：

- 实施范围与排除项定义；
- 隔离环境前置条件和允许/禁止操作边界；
- 工作包拆分与交付物定义；
- G1～G4 验收关口、测试追溯和证据要求；
- 后续单独实施授权所需信息框架。

本轮不做：

- 不安装、启动或部署 Hydra；
- 不创建、读取、导出、轮换或删除真实密钥；
- 不搭建生产或预生产管理面、不修改生产网络/DNS/Nginx/TLS；
- 不部署代理、证书体系、日志管道或告警系统；
- 不执行任何 G1～G4 或 T-01～T-16 测试；
- 不创建或启动 `WO_OD_Q3A_05`、`WO_OD_Q3A_06` 及后续工单。

实际环境搭建、策略配置和测试执行，须在 Reviewer 完成工单独立复核、Owner 逐项确认环境/范围/操作限制并给出单独实施授权后另行启动。

## 2. 依据、前置条件与边界

### 2.1 已签署决策输入

- `O3-D-01`：接受 Admin API 目标部署基线——拆分 public/admin 进程、Admin 仅使用 Unix socket 且不开放 TCP 管理端口、强制 mTLS 代理进入管理面、默认拒绝并实施精确 RBAC。仅接受设计基线，不代表已实施、验证或授权部署。
- `O3-D-02`：采用代理响应清洗路线并列为强制验证项；默认阻断日常私钥读取；清洗异常、解析失败或无法确认响应完整性时 fail-closed；在 `T-08` 通过前不得视为有效控制，不得开放日常软件私钥管理权限。
- `O3-D-04`：实施顺序为先 `WO_OD_Q3A_04`、后 `WO_OD_Q3A_05`；顺序决策不等于实施授权，每份实施工单仍须单独授权。
- `O3-D-03`：授权隔离实验室技术评估，但不在本工单范围内，不能据此启动 HSM 实验室测试或采购。

### 2.2 前置条件

1. `OWNER_DECISION_OD_Q3A_03_20261223.md` 已签署并生效为 Owner 决策记录。
2. 设计文档已通过 Reviewer 内容复核与哈希核验，且冻结在提交 `8c2e289`；本工单只引用该设计，不修改其字节。
3. `WO_OD_Q3A_03` 已完成设计交付归档。
4. 本工单经 Reviewer 独立复核，并由 Owner 另行给出实施授权；授权中须明确环境、范围、操作限制和验收条件。
5. `OD-Q3A-02` 保持 `OPEN`；不基于本工单推定 Q5、Q8c 或生产授权。

## 3. 工作范围（五个工作包）

| 工作包 | 实施范围定义 | 主要交付物（实际实施授权后） | 对应设计依据 |
|---|---|---|---|
| `WP-01` Admin API 网络隔离 | 在隔离非生产环境中拆分 `hydra serve public` 与 `hydra serve admin`；Admin 仅监听受保护 Unix socket，不开放 TCP 管理端口；设置目录与 socket 权限；公网入口不配置任何 `/admin/*` 路由；不发布 4445；验证 public 进程不挂载 Admin socket；验证非授权本地进程及非代理身份无法访问 Admin socket | 隔离环境拓扑图、public/admin 启动与监听配置、socket 权限与父目录遍历权限配置、网络策略/端口快照、直连拒绝、本机 socket 越权访问拒绝与公开入口隔离测试记录 | §2.3、§2.5；`T-01`、`T-02`、`T-05`、`T-06`、`T-07` |
| `WP-02` mTLS 代理与 RBAC | 建立管理区强制 mTLS 认证代理；证书 SAN/SPIFFE 映射唯一主体；角色绑定与默认拒绝；按 v2.3.0 路由表生成精确白名单；路径规范化、异常头剥离、请求限制；认证/策略组件失败时 fail-closed | 代理配置与证书策略、角色—路径—方法矩阵、路由白名单、请求/响应策略、认证失败与越权负向测试记录 | §2.4、§2.5；`T-03`、`T-04`、`T-05`、`T-06` |
| `WP-03` 私钥响应清洗 | 默认阻断所有 `GET /admin/keys*`；对经单独批准的生成或更新操作实施严格响应清洗；代理按可信密钥处理组件管理；覆盖未知字段、嵌套 JWK、格式异常、部分/流式响应、超大响应、错误路径和清洗组件异常，任何不能确认已清洗的响应必须拒绝返回；禁止原始正文进入日志、缓存、临时文件、调试接口和核心转储 | 清洗规则与允许字段策略、异常矩阵、代理进程防护配置、原始响应与清洗响应对照（脱敏）、敏感字段扫描、失败注入与日志/转储检查记录 | §2.6、§2.7；`T-08`；`R-02` |
| `WP-04` 审计与责任控制 | 落实 `KM-2` 角色责任矩阵；建立与运维权限隔离的只追加/WORM 审计存储；敏感操作实时告警且 Owner 可见；JWT 签名密钥操作与 `client_secret` 轮换分账；按角色使用独立 mTLS 身份；强制审计的敏感管理操作在无法确认审计记录可靠落盘时拒绝执行或停止后续操作；如实记录 `wuxiaoxian` 兼任现实与残余风险，不宣称独立双人控制 | 审计事件清单与字段规范、日志/告警配置、权限分离验证、告警到达记录、分账审计样例、审计故障注入与恢复记录、Owner 抽查与残余风险披露材料 | §4.1～§4.3；`T-16`；`R-01`、`R-11` |
| `WP-05` 验收测试与证据 | 建立并执行 G1～G4 门槛测试；覆盖设计文档定义的 Admin API 相关测试；本工单范围内的测试均在经 Owner 单独授权的隔离非生产环境中、使用专用测试密钥执行并留存可复核证据；明确列为外部依赖的测试（包括 `T-12`）不属于本工单执行范围，按其原始定义及独立授权条件另行处理，不得计入本工单测试完成率或验收通过结果；失败项阻断后续阶段 | 验收测试矩阵、原始命令/配置/日志（脱敏）、证据 SHA-256、G1～G4 检查表、缺陷与复测记录、残余风险清单 | §6；G1～G4；`T-08`；其余见 §6 |

### 3.1 环境准备要求（仅定义，当前不执行）

- 仅使用与生产隔离的非生产环境；环境边界、主机/网络、证书、测试 RS 和日志设施需在 Owner 实施授权中明确。
- 不接入生产流量、不复制生产密钥或生产数据库；测试使用专用测试 key set，测试结束后销毁测试密钥并记录。
- 代理、证书、日志和监控组件仅使用测试配置；不进行生产网络、DNS、Nginx、TLS、身份体系或日志平台变更。
- 如需额外组件、软件包或云资源，先形成需求清单并取得授权；本工单不包含任何采购或生产接入。
- 所有敏感证据必须脱敏，不包含私钥 `d/p/q/dp/dq/qi/oth`、Token、client secret、完整证书或真实用户数据。

## 4. 明确排除

本工单不包含、也不得解释为授权以下事项：

- 生产环境变更及生产 Hydra 部署；
- 真实生产密钥的创建、读取、导出、轮换和删除；
- KMS/HSM 采购、生产接入和部署；
- `O3-D-03` 下的隔离实验室 HSM 评估实施（应另立独立工单并单独授权）；
- `Q5`、`Q8c` 实施；
- `WO_OD_Q3A_05` 的密钥生命周期、旧公钥删除闸门及备份恢复实施；
- AS 最终选型或 AS 最终批准；
- 生产部署、正式登记变更或其他未列明的环境/资源变更。

超出上述范围的需求必须停止并提交新的 Owner 决策或单独授权，不得以“实施便利”为由自行扩大。

## 5. 验收关口（G1～G4）

| 关口 | 必须提供的证据 | 不通过的处理 |
|---|---|---|
| `G1` 管理面不可绕过 | 代理入口及监听证明；Unix socket owner/group/mode 检查；使用非代理身份及未授权本地进程验证 Unix socket 访问被拒绝；验证只有授权代理进程具备连接权限；检查 socket 所在目录、父目录遍历权限及运行时权限变化；公网/业务网直连 Admin 端口失败记录；路径/头绕过测试；public 进程无 Admin socket 挂载证明；不得仅凭 socket 文件初始 owner/group/mode 判断管理面不可绕过 | 不得开放 Admin API；不得进入后续验收 |
| `G2` 身份与权限 | 无证书/错误 CA/过期或吊销证书拒绝记录；mTLS 主体映射；RBAC 正向与反向测试；默认拒绝与未知路由拒绝；认证/策略组件故障时 fail-closed 记录 | 不得授予任何管理操作权限；不得进入后续验收 |
| `G3` 私钥响应保护 | 原始响应与清洗响应对照；敏感字段扫描；未知字段、嵌套 JWK、格式异常、部分响应、流式/超大响应、错误路径及清洗组件故障注入结果；代理不记录/不缓存/不转储原始正文，调试接口、核心转储、临时文件检查；`T-08` 通过证据 | 不得开放软件密钥日常管理权限；不得将清洗视为有效控制；不得进入后续验收 |
| `G4` 审计与故障关闭 | 审计事件完整性与脱敏检查；敏感操作告警到达 Owner 通道记录；只追加/WORM 权限测试；异常请求与代理故障记录；对审计存储不可用、审计写入失败、写入确认超时及完整性校验失败进行故障注入；强制审计的敏感管理操作在无法确认审计记录可靠落盘时必须拒绝执行或停止后续操作，不得静默降级为无审计执行；验证故障恢复后能够识别操作中断、失败原因及审计缺口；日志、缓存、临时文件和崩溃转储检查；运维账号不能篡改日志的证明；保存失败注入证据和恢复记录 | 不得进入下一阶段验收；不得宣称补偿控制有效 |

### 5.1 验收测试追溯与原始定义

- **Admin API 主体测试：** 按设计文档 §6.2 的原始定义执行 `T-01`～`T-08`、`T-16`；`G1`～`G4` 是门槛汇总，不替代各测试的完整步骤和证据要求。
- **`T-08`：** 必须覆盖正常与异常响应、未知字段、嵌套 JWK、格式异常、部分/流式响应、超大响应、错误响应和清洗组件异常；任何不能确认已清洗的响应必须拒绝返回。未取得 `T-08` 通过证据前，`O3-D-02` 的代理清洗不得视为有效控制。
- **`T-12`：** 按设计文档原始定义保留在验收索引中（HSM 轮换冲突、先删旧后建新、失败注入、恢复路径）。其执行属于隔离 HSM 实验室范围，不属于本工单的 Admin API 隔离环境实施；本工单不得以简化测试替代或改写 `T-12`，也不得在无隔离 HSM 环境和单独授权时声称 `T-12` 通过。未执行时标记 `NOT_RUN / EXTERNAL_DEPENDENCY`，移交后续实验室工单；不得计入本工单测试完成率或验收通过结果。
- **`T-10`、`T-14`、`T-15`、`T-17`：** 属于密钥生命周期、RS 缓存遥测及删除闸门范围，由 `WO_OD_Q3A_05` 按设计文档原始定义承接；本工单不将其改写为 Admin API 验收项。
- **通过标准：** `G1`～`G4` 全部有可复核证据；关键测试失败必须停止、记录根因、修复并复测；无法修复的残余风险提交 Owner 明确接受，不得以文字弱化。
- **阶段限制：** 本工单通过只表示隔离环境中的 Admin API 安全加固及验收通过，不表示生产部署或 `WO_OD_Q3A_05` 已获授权。

## 6. 交付物（实际实施授权后）

1. 隔离环境拓扑、组件清单、配置快照和访问路径说明；
2. Admin 网络隔离、socket 权限及公开入口隔离配置与测试报告；
3. mTLS 代理、RBAC 策略、精确路由白名单与负向测试报告；
4. 私钥响应清洗设计、清洗规则、异常矩阵、代理信任边界防护及 `T-08` 验证报告；
5. 审计事件规范、告警配置、日志隔离、审计故障注入/恢复记录和兼任补偿控制验证材料；
6. `G1`～`G4` 验收检查表、测试矩阵、脱敏原始证据与 SHA-256、缺陷/复测清单；
7. 残余风险清单、未验证事项清单及后续 `WO_OD_Q3A_05` 交接建议。

本工单编制阶段当前交付物为本工单文本及状态记录；以上实施交付物须待单独授权后产生。

## 7. 完成标准与状态

### 7.1 编制阶段完成标准

- 五个工作包的范围、交付物和对应设计依据明确；
- 排除项、隔离环境要求、操作边界和单独授权要求明确；
- G1～G4 的证据要求、不通过处理及 `T-08`/`T-12` 原始口径追溯明确；
- 未启动任何技术实施，未创建或授权后续工单。

### 7.2 当前状态

`WO_OD_Q3A_04: IN_PROGRESS`  
`REVIEWER_WORK_ORDER_REVIEW: PASS`  
`REVIEWER_WORK_ORDER_HASH_VERIFICATION: NOT_PERFORMED`  
`OWNER_IMPLEMENTATION_AUTHORIZATION: AUTHORIZED`  
`OWNER_IMPLEMENTATION_AUTHORIZATION.ENV: ENV-Q3A-04-ISOLATED-01`  
`REVIEWER_IMPLEMENTATION_EVIDENCE_REVIEW: CHANGES_REQUIRED (baseline dad92fa; 87dc34f8 G4 pending) / PENDING (WO-04-R1)`
`WO_OD_Q3A_05: NOT_ISSUED`  
`WO_OD_Q3A_06: NOT_ISSUED`  
`OD-Q3A-02: OPEN`  
`T-12: NOT_RUN / EXTERNAL_DEPENDENCY`  
`AS_FINAL_APPROVAL: NOT_GRANTED`  
`Q5_IMPLEMENTATION: NOT_GRANTED`  
`Q8c_IMPLEMENTATION: NOT_GRANTED`  
`KMS_HSM: NOT_GRANTED`  
`PRODUCTION_DEPLOYMENT: NOT_GRANTED`  
`FORMAL_REGISTRATION_CHANGE: NOT_GRANTED`

### 7.3 实施启动前的授权门槛

本工单已完成 Reviewer 对范围、前置条件、授权边界和验收标准的独立内容复核，现交 Owner 决定是否授权实施。Owner 单独授权至少应明确：

- 授权环境及边界；
- 授权工作包与允许操作；
- 允许接触的测试数据/测试密钥范围；
- 操作窗口、变更审批与停止条件；
- 验收关口、证据要求和失败处理；
- 授权有效期及撤销条件。

在取得上述单独授权前，`OWNER_IMPLEMENTATION_AUTHORIZATION` 保持 `NOT_GRANTED`，不得开始任何实施或测试。

> 本节保留为授权前门槛说明。2026-12-23 Owner 已给出 `ENV-Q3A-04-ISOLATED-01` 实施授权，并已按授权开展环境准备与 G1～G4 自检；实际状态见 §7.2 与 §9。

## 8. Reviewer 复核与修订记录

- 首轮工单独立复核结论：`CHANGES_REQUIRED`（R1～R3）；确认未发现授权越界，工作包总体架构保持不变。
- `R1`：已修订 WP-05 及 §5.1，明确仅本工单范围内的测试使用经单独授权的隔离非生产环境和专用测试密钥；`T-12` 等外部依赖测试不属于本工单执行范围，不计入本工单测试完成率或验收通过结果。
- `R2`：已在 WP-01 与 G1 增加本机 Unix socket 绕过测试，覆盖非代理身份、未授权本地进程、授权代理独占连接、socket 目录及父目录遍历权限、运行时权限变化，并要求不得仅凭初始 owner/group/mode 判断不可绕过。
- `R3`：已在 WP-04 与 G4 增加审计存储不可用、写入失败、写入确认超时及完整性校验失败的故障注入要求；强制审计的敏感管理操作无法确认可靠落盘时必须拒绝执行或停止后续操作，不得静默降级为无审计执行，并保存失败注入证据和恢复记录。
- 第二轮定点复核结论：`PASS`；R1、R2、R3 均已关闭，未发现新的实质性范围、前置条件、授权边界或验收设计缺陷。该结论为内容复核，未对修订后文件做独立原始字节 SHA-256 核验。
- 本次修订与复核未修改冻结的 `WO_OD_Q3A_03` 设计交付物、Owner 决策记录、审核仓库、PR #4 或 PoC 冻结包；未启动任何环境搭建、代理部署、证书配置、测试密钥操作或 G1～G4 测试。
- 当前状态：`WO_OD_Q3A_04: REVIEWED`；`REVIEWER_WORK_ORDER_REVIEW: PASS`；`REVIEWER_WORK_ORDER_HASH_VERIFICATION: NOT_PERFORMED`；`OWNER_IMPLEMENTATION_AUTHORIZATION: NOT_GRANTED`。`REVIEWED` 仅表示工单编制内容通过独立内容复核，不等于 `IMPLEMENTATION_AUTHORIZED`，也不代表任何技术控制已实施或验证。
## 9. Owner 实施授权与隔离实验室执行记录（2026-12-23）

### 9.1 Owner 实施授权

- **授权记录：** `OWNER_IMPLEMENTATION_AUTHORIZATION_OD_Q3A_04_20261223.md`
- **授权状态：** `OWNER_IMPLEMENTATION_AUTHORIZATION: AUTHORIZED`
- **唯一环境：** `ENV-Q3A-04-ISOLATED-01`
- **授权范围：** `WP-01`～`WP-05`
- **授权方式：** Owner 在本轮会话中明确指令“授权实施”，并确认环境标识；执行方据此登记。
- **明确排除：** 生产部署及生产密钥操作、KMS/HSM 采购或生产接入、`Q5`/`Q8c`、`WO_OD_Q3A_05`/`WO_OD_Q3A_06`、`T-12`、正式登记变更、AS 最终批准。
- **验收边界：** G1～G4 分别提供可复核证据；未通过 Gate 不得标记通过；`T-12` 保持 `NOT_RUN / EXTERNAL_DEPENDENCY`，不计入本工单完成率或验收结果。

### 9.2 执行状态（执行方自检）

| 项目 | 执行方记录 |
|---|---|
| 环境 | `ENV-Q3A-04-ISOLATED-01`；Linux 云主机隔离实验室 |
| Hydra | v2.3.0（Git `ee8c339ddada3a42529c0416897abc32bad03bbb`；SQLite；public/admin 双进程、独立 UID） |
| Admin 监听 | `/run/odq3a04/admin.sock`（`0660 root:proxy-clients`，父目录 `0711 root:root`；仅 Unix socket；无 4445 TCP） |
| 服务身份 | `hydra-admin` uid 999、`hydra-public` uid 998、`proxy-svc` uid 997（唯一 `proxy-clients` 成员）、`audit-sink` uid 996、`owner-alert-svc` uid 995；`hydra-svc` 已删除 |
| 代理 | `127.0.0.1:8443`，强制 mTLS、每握手 CRL、角色 RBAC、路径校验、私钥响应清洗、独立审计/Owner sink、故障关闭 |
| R1 环境准备报告 | `WO_OD_Q3A_04_ENV_PREP_AND_VERIFICATION_REPORT_20261223.md`（R1 收尾 SHA-256 `C99C2FB2DE9D81870E7305B8A1AC7986A39CFCB32625BCB5498C7A33AD85E9A4`） |
| R1 证据包 | `WO_OD_Q3A_04_R1_EVIDENCE_20261223.zip`（SHA-256 `16FABC6ED684A9895F2938489DCF39245AFCF029877D1D3BDA4501ACB9E4268C`） |
| 证据清单 | `evidence/SHA256SUMS.txt`（27 项；SHA-256 `53B9EE98213FCD952A9AE2F76FB9DEAE6411951F2FD2D715D7DCF5278BE83BB1`） |
| G1～G4 自检 | G1～G3 证据被 Reviewer 判定“支持通过”（未环境复测）；G4 已按 `WO-04-R1` 闭合，自检 `dangling_pre=[]`；独立验收不登记为通过 |
| 测试密钥 | 已全部删除；最终 `hydra_jwk=0`、`hydra_client=0`；`proxy-tmp` 空、无 core |
| `T-12` | `NOT_RUN / EXTERNAL_DEPENDENCY` |
| 独立 Reviewer 实施证据复核 | `dad92fa`：`CHANGES_REQUIRED`；`87dc34f8`：`CHANGES_REQUIRED`（G4 待整改）；R1 收尾：`PENDING` |

### 9.3 边界与后续

- 第 8 节保留编制阶段与 R1～R3 修订历史；第 9 节不追溯改写该历史。
- 本次执行未修改冻结设计交付物、Owner 决策记录、审核仓库冻结包或 PR #4。
- 当前不启动 `WO_OD_Q3A_05`，不宣称生产、KMS/HSM、Q5/Q8c 或正式登记获得授权。
- 下一步：将 R1 收尾提交、授权记录、报告及审核包提交独立 Reviewer 复核 G4 闭合与 53 项原始字节哈希；Reviewer 结论出具前，`REVIEWER_IMPLEMENTATION_EVIDENCE_REVIEW` 保持 `PENDING`，不创建 PR。

### 9.4 Reviewer 首轮证据复核整改（R-G1～R-G4）

基线 `dad92fa7a53cbb8e9dadd4bbb4e035548b98b359` 的独立复核结论为 `CHANGES_REQUIRED`。修订轮处理如下：

| 编号 | 整改实现 | 本轮证据 | 自检状态 |
|---|---|---|---|
| `R-G1` | 删除 `hydra-svc`；`hydra-admin`/`hydra-public` 独立 UID；admin socket `root:proxy-clients 0660` + 父目录 `0711 root:root`；`proxy-svc` 为 `proxy-clients` 唯一成员；以 admin socket inode 关联 `/proc/<pid>/fd` 验证 public 0 匹配、admin 1 匹配 | `g1/g1_isolation.txt`、`g1_socket_access.txt`、`g1_tcp_denials.txt`、`g1_runtime_permission_drift.txt` | 待独立复核 |
| `R-G2` | 新增过期/吊销客户端证书与 CA 签名 CRL；每握手重新加载校验 CRL；补 policy 缺失/非法 JSON、CRL 损坏/缺失 fail-closed | `g2/g2_tls_negative.log`、`g2_subject_mapping.txt`、`g2_fail_closed.log`、`g2_matrix.log` | 待独立复核 |
| `R-G3` | 同一合成 key 的原始/清洗字段级对照（仅字段名，不保存私钥值）；6 模式 T-08 矩阵（含 chunked/partial/oversize/backend_error/嵌套/未知）；核心转储、调试接口、临时文件、日志扫描；`PR_SET_DUMPABLE=0`/`ulimit -c 0`/`GOTRACEBACK=none` | `g3/g3_raw_vs_cleaned.txt`、`g3_t08_matrix.txt`、`g3_runtime_hygiene.txt`、`g3_unit_tests.txt` | 待独立复核 |
| `R-G4` | 独立 `audit-sink`/`owner-alert-svc` 进程、UID、文件与 ack；`O_APPEND`+`fsync`+SHA-256 链；运维/代理账号读写/追加/删除全拒；Owner ack 与审计 request id 交叉核对；四类故障注入与中断识别报告；Owner 通道故障 fail-closed | `g4/g4_audit_permissions.txt`、`g4_audit_implementation.txt`、`g4_owner_alert_delivery.txt`、`g4_alert_failclosed.txt`、`g4_fault_injection.txt`、`g4_recovery_report.txt`、`g4_final_state.txt` | 待独立复核；**不宣称内核 WORM/生产通知** |
| 操作窗口/清理 | 统一操作窗口 `14:00–18:00`；修订证据采集 `15:08–15:17`；最终 DB 0、临时目录空、无 core、无残留 marker | `env/execution_controls.txt`、`g4/g4_final_state.txt` | 已核实 |

### 9.5 修订轮披露与残余边界

- **审计存储：** 当前为独立 UID 的 append-only 服务（`O_APPEND` + `fsync` + SHA-256 链 + 权限隔离），内核 `chattr +a` 在 overlayfs 不可用；不称 WORM，root/宿主机管理员是信任根。
- **Owner 告警：** `owner-alert-svc` 为隔离实验室本机接收/确认端点，不是生产分页、邮件或工单系统。
- **T-08/T-12：** T-08 覆盖由执行侧自检提交，最终按设计原始定义由 Reviewer 判断；T-12 保持 `NOT_RUN / EXTERNAL_DEPENDENCY`。
- **实验室偏差：** `--dev`、SQLite、单机回环、单执行操作员、break-glass 禁用、变更 ticket 仅校验格式；均不构成生产配置或独立双人控制。
- **未创建 PR：** 未创建 Pull Request，未启动 `WO_OD_Q3A_05`，未扩大原授权范围。

### 9.6 WO-04-R1 窄范围收尾（G4 生命周期闭合与包字节校验）

- **范围：** 仅闭合 F3 超时请求 `70932675f81a72fe` 的审计生命周期；未改代理/sink 源码，未新增安全子系统，未创建 PR，未启动 `WO_OD_Q3A_05`。
- **闭合记录：** 恢复后在审计链 seq 218 经 audit sink append 协议追加 `phase=result`、`decision=deny`、`reason=audit_ack_timeout_before_backend_dispatch`、`status=503`，通过 `event_id/request_id/original_pre_seq=207` 关联原 pre 记录；`closure_scope=WO-04-R1`、`closure_source=post_recovery_manual_reconciliation_via_audit_sink`、`closure_actor=root` 明示来源。
- **校验：** 追加前 `lines=217, hash=77b60147...`、`dangling_pre=["70932675f81a72fe"]`；追加后 `lines=218, hash=89ebedf1e70e062187fde928c5a0a7e64526f75eea3a524c2d7adf5b5ecd4bfe`、`integrity_ok=true`、`dangling_pre=[]`、`audit_seq_contiguous=True`；Owner 告警 144 行、hash `c032...` 未变；DB 0；runtime scans 0。
- **原始事实保留：** seq 207 pre、F3 503 超时记录、代理 `RECOVERY_GAP` 日志、Owner `recovery_gap` 告警（seq 134、140）均保留；`g4_recovery_report.txt` 保留原报告并在末尾追加 `WO-04-R1` addendum。
- **包完整性：** 审核包仍为 53 项；`PACKET_SHA256SUMS.txt`、`BUNDLE_SHA256SUMS.txt`、`evidence/SHA256SUMS.txt` 已重算并由执行侧本地逐字节校验（结果见报告 §9.1）；独立字节级核验仍待 Reviewer 完成。
