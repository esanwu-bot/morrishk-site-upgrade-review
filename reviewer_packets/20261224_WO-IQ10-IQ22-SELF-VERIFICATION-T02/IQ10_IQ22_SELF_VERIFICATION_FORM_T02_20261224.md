# IQ-10 / IQ-22 单人自核实确认表（T02 空白模板）

- **状态：** `BLANK_TEMPLATE_PENDING_SELF_VERIFICATION`
- **日期：** 2026-12-24（Asia/Shanghai）
- **对应子工单：** `WO-IQ10-IQ22-SELF-VERIFICATION-T02`（`OWNER_ACCEPTED`，基线 `c3b53b0`；由 `wuxiaoxian` 本人填写）
- **用途：** 由 `wuxiaoxian` 本人分别以 `OWNER` / `OPS` / `SECURITY` 角色核实 IQ-10 / IQ-22 共 14 项的实际状态并签署，作为 Q10c 最终生效前置书面材料。
- **重要：**
  - 本表必须由本人依据实际核实结果填写，执行侧不得代填、代签或推定确认；
  - 本人兼任 `OWNER` / `OPS` / `SECURITY` 角色时，须勾选 `SINGLE_PERSON_ROLE_COMBINATION`，不得表述为独立双人交叉确认；
  - `Actual State` 只记录实际现状，不填写预期或设计目标；设计决定不能作为已部署证据；
  - 未建设或未实施的项如实填写 `NOT_IMPLEMENTED`，对应 `Confirmation = NOT_CONFIRMED`；
  - 无原始证据的项填写 `EVIDENCE_MISSING`，不得以文字声明代替原始证据；
  - `Independent Review` 栏由独立 Reviewer 填写，自核实人不得预填 `PASS`。

## 1. 字段定义

| 字段 | 取值 / 要求 |
|---|---|
| `Responsible Person` | 实际责任人；本 T02 下为 `wuxiaoxian` |
| `Role` | `OWNER` / `OPS` / `SECURITY`（可多选并逐项标明） |
| `Actual State` | `IMPLEMENTED` / `PARTIAL` / `NOT_IMPLEMENTED` / `UNKNOWN`（只填实际现状） |
| `Confirmation` | `CONFIRMED` / `NOT_CONFIRMED` / `UNABLE_TO_CONFIRM` |
| `Confirmation Basis` | `DIRECTLY_VERIFIED`（本人直接核验）/ `SYSTEM_RECORD_REVIEWED`（查看系统原始记录）/ `THIRD_PARTY_CONFIRMED`（依据其他责任方确认）/ `DESIGN_ONLY`（仅确认设计，未确认实际部署） |
| `Evidence IDs` | 对应原始证据编号，例如 `EV-IQ10-02-001`；无证据填 `EVIDENCE_MISSING` |
| `Evidence Date` | 证据产生或采集时间 |
| `Environment` | `PROD` / `STAGING` / `LOCAL` / `ALL` |
| `Independent Review` | `PENDING` / `PASS` / `INSUFFICIENT_EVIDENCE`（Reviewer 填写） |
| `Conflict Disclosure` | `SINGLE_PERSON_ROLE_COMBINATION` / `SEPARATE_PERSONS` |

> `CONFIRMED` 仅表示本人确认该事项的实际状态符合要求；最终是否计入 `EVIDENCE_VERIFIED` 及是否更新责任矩阵，取决于独立 Reviewer 的证据核验和 Owner 后续决定。`DESIGN_ONLY` 不得作为部署事实填写为 `CONFIRMED`。

## 2. WP-A：IQ-10 域名、DNS 与 TLS

| 编号 | 实际核实问题（填写实际现状，不填预期） | Actual State | Confirmation | Confirmation Basis | 责任角色 | Evidence IDs / `EVIDENCE_MISSING` | Evidence Date | Environment | 说明 |
|---|---|---|---|---|---|---|---|---|---|
| IQ10-01 | 根域 `0668xgwl.com` 控制权归属及 DNS 管理责任方是谁？是否具备受控添加/修改 `api-dsbit`、`auth-dsbit`、`staging.*` 子域记录的能力与流程？ |  |  |  | `OPS` + `SECURITY` |  |  |  |  |
| IQ10-02 | 生产 API/AS 主机名 `api-dsbit.0668xgwl.com`、`auth-dsbit.0668xgwl.com` 是否已配置并解析？实际 issuer 是否与 Q10c 技术值一致？ |  |  |  | `OPS` |  |  | `PROD` |  |
| IQ10-03 | 预发 API/AS 主机名 `staging.api-dsbit.0668xgwl.com`、`staging.auth-dsbit.0668xgwl.com` 是否已配置并解析？实际 issuer 是否与 Q10c 技术值一致？ |  |  |  | `OPS` |  |  | `STAGING` |  |
| IQ10-04 | 本地环境是否仅使用 `http://localhost:8000` 与 `http://localhost:8080/realms/dsbit-business-api`，且不用于生产/预发？ |  |  |  | `OPS` |  |  | `LOCAL` |  |
| IQ10-05 | 是否确认不复用 G0 `dsb.0668xgwl.com`，未配置别名或重定向到新 API/AS？ |  |  |  | `OPS` + `SECURITY` |  |  | `ALL` |  |
| IQ10-06 | 生产、预发、本地是否分别使用独立 Keycloak 实例、独立认证数据库、独立客户端与签名密钥？实际部署位置与拓扑是什么？ |  |  |  | `OPS` + `SECURITY` |  |  | `PROD` / `STAGING` / `LOCAL` | 区分规划设计 / 已部署事实 |
| IQ10-07 | 各环境 TLS 证书签发、续期、私钥保管与维护责任方是谁？生产/预发是否强制 HTTPS，本地是否仅回环 HTTP？ |  |  |  | `OPS` + `SECURITY` |  |  | `PROD` / `STAGING` / `LOCAL` | 不得提交私钥或敏感凭据 |

## 3. WP-B：IQ-22 网络入口与访问控制

| 编号 | 实际核实问题（填写实际现状，不填预期） | Actual State | Confirmation | Confirmation Basis | 责任角色 | Evidence IDs / `EVIDENCE_MISSING` | Evidence Date | Environment | 说明 |
|---|---|---|---|---|---|---|---|---|---|
| IQ22-01 | 生产、预发是否采用选项 A（公网 HTTPS + IP 白名单 + 限流）？方案选择记录及 B/C 是否仍可选的理由 |  |  |  | `OPS` + `SECURITY` |  |  | `PROD` / `STAGING` | 须形成明确方案选择记录 |
| IQ22-02 | 生产、预发各自的公网入口及白名单源 IP/CIDR 是什么？ |  |  |  | `OPS` + `SECURITY` |  |  | `PROD` / `STAGING` | 可引用受控记录编号 |
| IQ22-03 | 谁维护 IP 白名单？变更申请、审批、实施与验证流程是什么？ |  |  |  | `OPS` |  |  | `PROD` / `STAGING` |  |
| IQ22-04 | 网络访问限制与限流由谁负责、使用什么机制、如何变更？ |  |  |  | `OPS` + `SECURITY` |  |  | `PROD` / `STAGING` | **不裁定 Q12 配额数值** |
| IQ22-05 | 网络访问限制、白名单与限流的安全责任方是谁？ |  |  |  | `SECURITY` |  |  | `ALL` |  |
| IQ22-06 | B（专线/VPN）与 C（同机内网）是否正式排除？若未排除，后续条件是什么？ |  |  |  | `OPS` + `SECURITY` |  |  | `PROD` / `STAGING` | 与 IQ22-01 方案选择记录一致 |
| IQ22-07 | 入口访问、白名单拒绝、限流、证书状态监控/日志与核验分别由谁负责？ |  |  |  | `OPS` + `SECURITY` |  |  | `PROD` / `STAGING` |  |

## 4. 确认与签署

- **Responsible Person：** ____________________
- **Role：** `[ ] OWNER`　`[ ] OPS`　`[ ] SECURITY`
- **Authority（履行该职责的依据）：** ________________________________________________
- **Confirmation Date：** ____________________
- **Conflict Disclosure：** `[ ] SINGLE_PERSON_ROLE_COMBINATION（本人兼任多个角色，非独立双人交叉确认）`　`[ ] SEPARATE_PERSONS`
- **Signature：** ____________________

### 4.1 独立复核（由 Reviewer 填写，自核实人不得填写）

- **Independent Review：** `[ ] PENDING`　`[ ] PASS`　`[ ] INSUFFICIENT_EVIDENCE`
- **Reviewer：** ____________________
- **Review Date：** ____________________
- **无法直接访问的机器、平台或环境披露：** ________________________________________________
- **复核说明：** ________________________________________________

## 5. 补充说明

____________________________________________________________________________________

____________________________________________________________________________________

> 本表当前为空白模板。T02 已获 Owner 接受（`OWNER_ACCEPTED`，基线 `c3b53b0`）；由 `wuxiaoxian` 本人填写并签署，执行侧不得代填。签署仅证明确认人作出了该确认，不能自动证明技术事实正确；事实是否成立仍须由 Reviewer 核验原始证据。所有项目在取得证据核验结果及 Owner 决定前，继续保持 `PENDING_CONFIRMATION`。