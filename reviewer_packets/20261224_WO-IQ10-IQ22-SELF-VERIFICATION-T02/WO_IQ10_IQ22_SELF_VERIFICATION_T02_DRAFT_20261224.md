# WO-IQ10-IQ22-SELF-VERIFICATION-T02 — IQ-10 / IQ-22 单人自核实与原始证据收集子工单（草案）

- **工单状态：** `OWNER_ACCEPTED`（已获 Owner 接受；原始提交基线 `c3b53b0`）
- **状态说明：** 本草案最初提交时状态为 `PROPOSED_NOT_APPROVED`（`c3b53b0`）；Owner 已于 2026-12-24 签署 `OWNER_ACCEPTED`（见 `OWNER_DECISION_WO_IQ10_IQ22_SELF_VERIFICATION_T02_20261224.md`），当前按 Owner 接受的范围开展单人自核实与证据收集。
- **日期：** 2026-12-24（Asia/Shanghai）
- **上级工单：** `WO-IQ10-IQ22-RQ-COLLECTION`（`OWNER_ACCEPTED`，原始接受基线 `e6fa7b9`；已复核收集包 `2f0d348`）
- **关系说明：** 本文件是在上级工单范围内提出的执行方式调整草案；不推翻上级工单，不修改已通过 Reviewer 复核的 6 文件冻结包。
- **目标：** 在真实组织规模为一人负责的前提下，由 Owner 本人分别以 `OWNER` / `OPS` / `SECURITY` 角色逐项核实 IQ-10、IQ-22 的实际状态并收集原始证据，再由独立 Reviewer 进行只读证据复核，为 Q10c 最终生效前置条件提供可核验材料。
- **核心原则：** 一个人可以承担多个职责，但不能把自己的设计决定当作基础设施已部署的证据，也不能把自我检查称为独立双人复核。

## 1. 背景与调整理由

- 上级工单 `WO-IQ10-IQ22-RQ-COLLECTION` 的书面确认流程要求由实际运维、安全责任方填写并签署确认表，执行侧不得代填、代签或推定确认；
- 本项目实际为单人负责，Owner、运维执行者、安全责任人等角色均由 `wuxiaoxian` 本人承担；继续要求 Owner 逐项“代替”运维/安全作确认，或虚构不同人员分别签字，都不符合事实；
- 因此拟以本子工单将执行方式明确为“单人角色组合自核实 + 独立 Reviewer 证据复核”，保留原工单“不代填、不代签、不推定确认”的边界，并增加 `SINGLE_PERSON_ROLE_COMBINATION` 披露要求；
- 本调整不产生任何新的实施授权，不改变 IQ-10 / IQ-22、Q10c、WP-02、`product.read` 的现有状态。

## 2. 角色与职责

| 角色 | 人员 / 主体 | 职责 | 边界 |
|---|---|---|---|
| Owner（工单接受与最终状态决定） | `wuxiaoxian` | 决定是否接受 T02；在证据复核后决定 IQ-10 / IQ-22 状态及 Q10c 是否具备最终生效条件 | 不代替执行侧填写证据或代写 Reviewer 结论 |
| 单人责任角色（`OWNER` / `OPS` / `SECURITY`） | `wuxiaoxian`（须在确认表中披露） | 逐项核实实际状态、填写确认表、签署并收集原始证据；对尚未建设项如实标记 | 须记录 `SINGLE_PERSON_ROLE_COMBINATION`；不得把设计决定写成已部署事实，不得将自检表述为独立双人交叉确认 |
| 执行支持 | 助手 / 执行侧 | 编制模板与工单草案；按 Owner 提交的材料整理证据登记表、计算 SHA-256、提交 Reviewer | 不代填、不代签、不推定确认，不补写未提供的实际状态或证据，不擅自将任何项目标为 `CONFIRMED` |
| 独立 Reviewer | 审核仓库指定的独立复核角色 | 只读复核确认表、原始证据、来源、时间、环境对应关系及 SHA-256 | 只对提交材料出具复核结论；无法直接访问的机器、平台或环境须明确披露；不代替 Owner 作状态决定 |

### 2.1 启动前提（全部满足后方可执行）

- [x] Owner 接受本 T02 工单，记录为 `OWNER_ACCEPTED`（2026-12-24，基线 `c3b53b0`）；
- [x] Owner 接受单人角色组合执行安排，由 `wuxiaoxian` 本人分别以 `OWNER` / `OPS` / `SECURITY` 角色自核实；正式确认表仍须在签署时填写 `SINGLE_PERSON_ROLE_COMBINATION` 披露，不因本决定自动视为已填写；
- [x] 证据两层存放规则已明确：原始证据仅保存在本地受控目录 `E:\project-evidence\dsbit\IQ10-IQ22\`，审核仓库仅提交脱敏副本至 `reviewer_packets/20261224_IQ10_IQ22_EVIDENCE_REVIEW/`；原始文件与脱敏副本分别计算 SHA-256（Owner 2026-12-24 确认，详见 `IQ10_IQ22_EVIDENCE_REGISTER_T02_20261224.md`）；
- [ ] 由 `wuxiaoxian` 本人在确认表中签署并填写 `SINGLE_PERSON_ROLE_COMBINATION` 披露（签署时填写，不自动视为已填写）。

> T02 已获 Owner 接受，证据两层存放规则已明确。在 `wuxiaoxian` 本人签署正式确认表并完成实际核实前，不提交确认表或证据材料，仅可准备自核实材料，执行侧不得代填、代签或推定确认。

## 3. 工作范围

仅限 IQ-10、IQ-22 共 14 项。`Q12` 具体限流配额、JWKS 故障外部响应契约、JWT 签名密钥责任等仍未决事项不在本工单裁定范围内。

### WP-A：IQ-10 基础设施与域名 / TLS 确认

| 编号 | 必须回答的实际问题 | 责任角色 | 建议原始证据 |
|---|---|---|---|
| IQ10-01 | 根域 `0668xgwl.com` 控制权归谁？DNS 管理责任方是谁？是否具备受控添加/修改 `api-dsbit`、`auth-dsbit`、`staging.*` 子域记录的能力与流程？ | `OPS` + `SECURITY` | DNS 管理平台记录、域名管理权或授权证明、DNS 变更流程 |
| IQ10-02 | 生产 API/AS 主机名 `api-dsbit.0668xgwl.com`、`auth-dsbit.0668xgwl.com` 是否已配置并解析？实际 issuer 是否与 Q10c 技术值一致？ | `OPS` | 权威 DNS 配置记录、实际解析查询结果（需说明配置来源）、TLS/入口核查记录 |
| IQ10-03 | 预发 API/AS 主机名 `staging.api-dsbit.0668xgwl.com`、`staging.auth-dsbit.0668xgwl.com` 是否已配置并解析？实际 issuer 是否与 Q10c 技术值一致？ | `OPS` | 权威 DNS 配置记录、实际解析查询结果（需说明配置来源）、TLS/入口核查记录 |
| IQ10-04 | 本地环境是否仅使用 `http://localhost:8000` 与 `http://localhost:8080/realms/dsbit-business-api`，且不用于生产/预发？ | `OPS` | 本地配置文件、启动配置、环境变量样例（脱敏） |
| IQ10-05 | 是否确认不复用 G0 `dsb.0668xgwl.com`，未配置别名或重定向到新 API/AS？ | `OPS` + `SECURITY` | Nginx / vhost 配置、路由配置核查结果 |
| IQ10-06 | 生产、预发、本地是否分别使用独立 Keycloak 实例、独立认证数据库、独立客户端与签名密钥？实际部署位置与拓扑是什么？ | `OPS` + `SECURITY` | 部署清单、实例清单、数据库实例标识、客户端隔离说明、拓扑记录；须区分“规划设计”与“已部署事实” |
| IQ10-07 | 各环境 TLS 证书签发、续期、私钥保管与维护责任方是谁？生产/预发是否强制 HTTPS，本地是否仅回环 HTTP？ | `OPS` + `SECURITY` | 证书链、公钥证书、有效期、续期策略、TLS 检测结果、密钥管理责任制度；**不得提交私钥或敏感凭据** |

### WP-B：IQ-22 网络入口与访问控制确认

| 编号 | 必须回答的实际问题 | 责任角色 | 建议原始证据 |
|---|---|---|---|
| IQ22-01 | 生产、预发是否采用选项 A（公网 HTTPS + IP 白名单 + 限流）？形成方案选择记录，并说明 B/C 是否仍可选及理由 | `OPS` + `SECURITY` | 网络架构、入口设计、正式方案选择或审批记录 |
| IQ22-02 | 生产、预发各自的公网入口及白名单源 IP/CIDR 是什么？ | `OPS` + `SECURITY` | 出口 IP 实际核验结果、网络配置、受控白名单记录（可引用受控编号） |
| IQ22-03 | 谁维护 IP 白名单？变更申请、审批、实施与验证流程是什么？ | `OPS` | 维护责任人记录、变更流程、审批记录 |
| IQ22-04 | 网络访问限制与限流由谁负责、使用什么机制、如何变更？**不裁定 Q12 配额数值** | `OPS` + `SECURITY` | 网关/防火墙配置、限流策略、运维说明 |
| IQ22-05 | 网络访问限制、白名单与限流的安全责任方是谁？ | `SECURITY` | 正式责任人确认、职责说明 |
| IQ22-06 | B（专线/VPN）与 C（同机内网）是否正式排除？若未排除，后续条件是什么？ | `OPS` + `SECURITY` | 网络架构评估、正式方案决策记录 |
| IQ22-07 | 入口访问、白名单拒绝、限流、证书状态监控/日志与核验分别由谁负责？ | `OPS` + `SECURITY` | 监控配置、日志样例、告警策略、责任分工记录 |

## 4. 执行步骤

1. **Owner 决定（已完成）：** Owner 已审阅本 T02 草案并记录 `OWNER_ACCEPTED`（2026-12-24，基线 `c3b53b0`），按本工单范围进入自核实准备；不得超出 T02 范围执行。
2. **单人自核实：** `wuxiaoxian` 分别以 `OWNER` / `OPS` / `SECURITY` 角色逐项核实实际状态，填写 `IQ10_IQ22_SELF_VERIFICATION_FORM_T02_20261224.md` 并签署，附原始证据或标记 `EVIDENCE_MISSING`；披露 `SINGLE_PERSON_ROLE_COMBINATION`。
3. **执行侧整理：** 仅根据 Owner 提交的材料整理 `IQ10_IQ22_EVIDENCE_REGISTER_T02_20261224.md`、证据目录清单和 SHA-256 清单，不代填事实、不修改确认结论、不推定确认。
4. **独立复核：** 独立 Reviewer 只读核验确认表、原始证据、来源、时间、环境对应关系、角色披露及 SHA-256，出具 `EVIDENCE_VERIFIED` 或 `EVIDENCE_INSUFFICIENT`；对无法直接访问的机器、平台或环境作披露。
5. **Owner 状态决定：** Owner 根据复核结果决定是否更新 IQ-10 / IQ-22 状态；执行侧仅记录 Owner 决定。未取得新决定前，所有项目保持 `PENDING_CONFIRMATION`。

## 5. 状态定义

| 状态 | 含义 |
|---|---|
| `PENDING_CONFIRMATION` | 尚无责任方确认；当前 14 项全部处于此状态 |
| `CONFIRMED_PENDING_EVIDENCE` | 已有责任方确认，但原始证据尚未经 Reviewer 核验 |
| `EVIDENCE_INSUFFICIENT` | 已提供材料，但不足以支持确认内容 |
| `EVIDENCE_VERIFIED` | Reviewer 已核验材料；仅表示证据支持所记录声明，不表示技术要求已满足或 Q10c 已生效 |
| `OWNER_DECIDED` | Owner 已根据证据核验结果作出后续状态决定 |
| `EFFECTIVE` | 满足既定生效条件；只能由 Owner 决定后记录，执行侧不得直接设置 |

- 自核实记录另设 `Actual State` 字段：`IMPLEMENTED` / `PARTIAL` / `NOT_IMPLEMENTED` / `UNKNOWN`；
- `NOT_IMPLEMENTED` 不得填写为 `CONFIRMED`，应如实记录为 `NOT_CONFIRMED` 并保留至 Owner 决策；
- 本 T02 不改变责任矩阵当前口径，执行前仍为 `OPS_SECURITY_CONFIRMED = 0`、`PENDING_CONFIRMATION = 14`。

## 6. 交付物

| 交付物 | 对应文件 | 当前状态 |
|---|---|---|
| T02 子工单草案 | `WO_IQ10_IQ22_SELF_VERIFICATION_T02_DRAFT_20261224.md` | `OWNER_ACCEPTED`（原始接受基线 `c3b53b0`） |
| Owner 决定记录 | `OWNER_DECISION_WO_IQ10_IQ22_SELF_VERIFICATION_T02_20261224.md` | `OWNER_ACCEPTED`（2026-12-24） |
| 单人自核实确认表模板 | `IQ10_IQ22_SELF_VERIFICATION_FORM_T02_20261224.md` | `BLANK_TEMPLATE` |
| 原始证据与脱敏审核副本登记表模板 | `IQ10_IQ22_EVIDENCE_REGISTER_T02_20261224.md` | `BLANK_TEMPLATE`（两层存放规则 `TWO_LAYER_RAW_LOCAL_REVIEW_REDACTED`） |
| SHA-256 清单 | `SHA256SUMS.txt` | 覆盖本 T02 包含 Owner 决定记录在内的 4 份文档 |
| 执行后材料（待产生） | 已填写确认表、脱敏证据包、证据登记表、更新后的责任矩阵与未解决事项清单 | 尚未产生 |
| 独立复核报告（待产生） | 审核仓库复核记录 | 由 Reviewer 出具，执行侧不代写 |

## 7. 权限边界与明确排除

- 不修改应用源码，不启动 WP-02，不进行真实认证实现或联调；
- 不创建 Keycloak 实例、数据库、realm、client、凭据或 JWT 签名密钥；
- 不修改 DNS、TLS、Nginx、网络路由、防火墙、白名单或限流配置；
- 不连接 AS，不部署，不进行真实认证测试；
- 不修改 `2f0d348` 已冻结的 6 文件收集包；如需变更，另行提交并重新复核；
- 不将 IQ-10 / IQ-22 从 `OPEN` 关闭，不将 Q10c 标为 `EFFECTIVE`，不将 `product.read` 标为 `READY`；
- 不虚构多部门、多人员签字，不将单人自核实表述为独立双人交叉确认；
- 原始证据仅保存在本地受控目录 `E:\project-evidence\dsbit\IQ10-IQ22\`，不提交审核仓库；审核仓库仅提交最小必要的脱敏副本至 `reviewer_packets/20261224_IQ10_IQ22_EVIDENCE_REVIEW/`；
- 不上传 TLS 私钥、JWT 签名私钥、`client_secret`、Token、密码、数据库连接凭据、管理后台会话信息，或包含无关个人信息/敏感网络信息的完整配置至审核仓库；如验证依赖敏感内容，仅提供脱敏后的配置结构、公开密钥或验证结果；
- 本 T02 仅确认自核实与证据收集范围，不构成任何实施授权。

## 8. 验收条件

1. Owner 已接受本 T02 并记录 `OWNER_ACCEPTED`；
2. 14 项均填写 `Actual State`、`Confirmation`、`Confirmation Basis`、责任角色、证据编号或 `EVIDENCE_MISSING`，并由 `wuxiaoxian` 披露角色组合后签署；
3. 证据登记表、证据目录和 SHA-256 清单完整，敏感材料已脱敏或仅保留受控引用；
4. 独立 Reviewer 完成只读复核并出具报告及披露；
5. Owner 根据复核结果决定 IQ-10 / IQ-22 状态及 Q10c 是否具备最终生效条件；未满足项继续保持原状态。

## 9. 当前状态记录

```text
T02_WORK_ORDER = OWNER_ACCEPTED
OWNER_ACCEPTANCE = ACCEPTED (2026-12-24; baseline c3b53b02ded005f439819f1620fa4c6dc9fa5e1d)
PARENT_WORK_ORDER = OWNER_ACCEPTED (baseline e6fa7b9; frozen package 2f0d348)
EVIDENCE_MANAGEMENT = TWO_LAYER_RAW_LOCAL_REVIEW_REDACTED
RAW_EVIDENCE_ROOT = E:\project-evidence\dsbit\IQ10-IQ22\ (local only; not in review repo)
REVIEW_COPY_ROOT = reviewer_packets/20261224_IQ10_IQ22_EVIDENCE_REVIEW/
SELF_VERIFICATION = PAUSED_BY_OWNER (2026-12-24; priority shifted to WP-02 implementation authorization)
IQ10-01 = OWNER_SELF_REPORTED (not evidence-verified; subdomain DNS config NOT_VERIFIED)
EVIDENCE_RECORDS = 0
CONFIRMED_ITEMS = 0 / 14
PENDING_CONFIRMATION = 14
OPS_SECURITY_CONFIRMED = 0
IQ-10 = OPEN
IQ-22 = OPEN
Q10c = OWNER_DECIDED (not EFFECTIVE)
WP-02 = NOT_AUTHORIZED / BLOCKED
product.read = NOT_READY
```

> 本文件为已获 Owner 接受的 T02 子工单草案（原始接受基线 `c3b53b0`）。Owner 接受仅确认单人自核实与证据收集范围，不构成 WP-02 或其他实施授权；在本人签署确认表、证据经独立复核及 Owner 作出后续决定前，14 项继续保持 `PENDING_CONFIRMATION`，IQ-10 / IQ-22 保持 `OPEN`，Q10c 不转为 `EFFECTIVE`。