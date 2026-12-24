# WP-06-01 补充设计与实施准备完成报告

- **工单：** `WO-WP-06-01-SUPPLEMENTARY-DESIGN-01`
- **工单签发方：** Owner（wuxiaoxian）
- **日期：** 2026-12-24
- **工单状态目标：** `OWNER_REVIEW_READY`
- **WP-06-01 技术方案：** `NOT_APPROVED`
- **WP-06-01 实际实施状态：** `NOT_AUTHORIZED`

> 本报告用于提交 `OWNER_REVIEW_READY` 复核材料。`OWNER_REVIEW_READY` **仅表示本工单补充设计材料已准备完成并提交独立复核，不代表 Owner 已接受交付、批准技术方案、认可资源需求或授予任何实施授权**。本工单没有修改应用源码/数据库/资源/环境/凭据，也没有执行任何运行验证。

## 1. 执行摘要

按 `WO-WP-06-01-SUPPLEMENTARY-DESIGN-01` 完成四项补充工作并形成 6 份交付文件：

1. **WP-A：** 对应用基线 `96ec641…` 的 `product.read` 审计实现做只读核对，形成当前 D-15 单事件模型与 v1.3 目标架构的逐项映射；确认存在实质性集成缺口，并列出 5 项需 Owner 决定的集成设计问题。
2. **WP-B：** 整理 AP-04 证据状态、责任主体缺口、三类归档对象（A/B/C）确认范围和 Owner 决策选项；明确 180 天仅为草案值，AP-04 保持 `OPEN / EVIDENCE_MISSING`。
3. **WP-C：** 对 `RK-05`、`RK-06`、`RK-12`、`RK-13` 逐项分析影响、现有控制、剩余风险、缓解和验证条件；对 `UV-01`～`UV-08` 及 `RT-01`～`RT-11` 保持未验证；AP-05 保持 `OPEN / PENDING_OWNER_DECISION`，不代替 Owner 接受风险。
4. **WP-D：** 形成实施前置条件、技术方案补充章节、资源/容量/供应商/成本待核实项、14 项 `V-06-*` 验证计划、依赖/风险/回退/验收条件和 Owner 裁定问题清单。

**总体结论：** 补充设计材料可供 Owner 审阅和独立 Reviewer 复核，但当前仍不具备启动实施的条件；`WP-06-01` 保持 `NOT_APPROVED`，资源、环境、实施授权均未取得。

## 2. 固定基线与核对结果

| 基线项 | 固定值 | 核对结果 |
|---|---|---|
| 工单 | `WO-WP-06-01-SUPPLEMENTARY-DESIGN-01` | `OWNER_ISSUED`；本工单仅执行补充设计与实施准备 |
| 技术方案 v1.3 | commit `d5347d331ade79a0b28475ba07edf1b57a43b35a`，路径 `reviewer_packets/20261223_WP-06-01_INDEPENDENT_AUDIT_STORAGE_TECHNICAL_PLAN/` | 作为只读基线引用；未修改原始 v1.3 提交 |
| Owner 审批准备包 | commit `8d93be2a0ed907399b3a66e894ca31436ea25f5c` | 本工单审核分支的起点；未修改该固定提交 |
| 应用基线 | commit `96ec641547880910ec3989c3f797d666291e0067` | 仅用于只读源码核对；未修改应用仓库或该 worktree 文件 |
| 本工单审核分支 | `review/20261224-wp-06-01-supplementary-design` | 从 `8d93be2…` 切出；本工单新增 6 个文件均在该分支的 `reviewer_packets/20261224_WP-06-01_SUPPLEMENTARY_DESIGN/` 下 |
| 交付提交 | 以本审核分支的最终 HEAD 为准（由 Git 提交记录/交付消息提供） | 文件内不自引用自身提交哈希，避免哈希循环；基线提交与文件哈希均可独立复核 |
| 原始 v1.3 文件 SHA-256 | 技术方案 `8539650093c051a218513dc28487db1b4aaa065f4cd569475a31f4e45a9f24f9`；执行报告 `a2ed2b978613f96d59183d4754ea88c83601252de2c3934494c1315623bd3469`；`WP-06-01_SHA256SUMS.txt` `04b16eafae26e4159ad5808b4bc5707df330444aedc4a26e5ce669a600c33c83` | 沿用前序工单对固定 commit 的核验记录；本次未修改这些文件 |
| 审批准备包 R1 说明 | 另一分支 `review/20261224-wp-06-01-owner-approval` 当前 HEAD 为 `e6d33a5e03a7ec1586d00eb132ecf1e2b53b76fb`（文档交付状态同步提交） | 本工单按工单明确基线取 `8d93be2…`，不将该分支 R1 混入本工单固定基线；也不得据此改写 `8d93be2…` 或 `e6d33a5…` |

> 说明：应用基线 `96ec641…` 的只读 worktree 位于临时目录 `C:\Users\Administrator\AppData\Local\Temp\wp05-inspect-96ec641`；本工单不修改该目录，也不在应用主仓库执行写操作。

## 3. 实际修改范围

### 3.1 新增文件（仅审核仓库）

| 序号 | 文件名 | 对应工作范围 | 用途 |
|---:|---|---|---|
| 1 | `D15_AUDIT_COMPATIBILITY_MAPPING.md` | WP-A | 当前 D-15 / `product.read` 审计与 v1.3 目标架构的逐项映射、失败语义、参数边界、待决设计问题 |
| 2 | `AP04_RETENTION_POLICY_DECISION_BRIEF.md` | WP-B | AP-04 证据状态、三类归档对象、180 天草案边界、责任主体要求与 Owner 决策选项 |
| 3 | `AP05_RESIDUAL_RISK_DECISION_BRIEF.md` | WP-C | `RK-05/06/12/13`、`UV-01`～`UV-08` 及其他风险的处置材料、Owner 决策选项 |
| 4 | `WP06_IMPLEMENTATION_READINESS_CHECKLIST.md` | WP-D | 实施前置条件、技术方案补充章节、资源/容量/供应商/成本待核实项、验证/依赖/回退/验收 |
| 5 | `SUPPLEMENTARY_DESIGN_COMPLETION_REPORT.md` | 汇总 | 本报告：基线、文件清单、修改范围、验证方法、未完成事项、Owner 裁定问题 |
| 6 | `SHA256SUMS.txt` | 校验 | 上述 5 个交付文件的 SHA-256 清单（不含清单自身，避免自引用） |

### 3.2 未修改范围（明确声明）

- 未修改应用仓库（主仓库/worktree）任何源码、测试、配置、数据库结构或数据；主应用仓库 `E:\workspace\icpdf-extractor` 中既有的未提交项（`M tests/integration/test_product_read_request_validation.py`、`?? aq_product_read_review.patch`、`?? reviewer/p0_2_dc_decision_20261125/review_verdicts/iq01_independent_review/`）在本工单执行前后均存在，本工单未触碰；
- 未连接数据库、未执行 DDL、迁移、数据写入或查询；
- 未创建/读取/轮换真实凭据、密钥；未部署 Keycloak、未修改 OAuth/JWKS 配置；
- 未采购、开通、配置任何云资源、服务器、存储、数据库或网络；
- 未部署/启动 ACC、审计存储、日志归档或任何服务；
- 未执行部署、集成测试、压力测试、生产验证或审计数据迁移；
- 未接触真实业务数据、真实证据、生产审计记录或用户数据；
- 未修改 WP-06-01 v1.3 原始固定提交 `d5347d3…`、Owner 审批准备包固定提交 `8d93be2…` 或其后续 R1 提交 `e6d33a5…`；
- 未将 WP-06-01、WP-06-02 或任何其他工作包标记为已批准、已实施或已生效；
- 未将 AP-04/AP-05 标记为 `CLOSED`，未将任何 `UV`/`RT` 标为已验证/已执行。

## 4. 四项工作范围完成情况

### 4.1 WP-A：D-15 / `product.read` 兼容性映射

已完成：

- 读取固定应用基线 `96ec641…` 的 `audit.py`、`handlers.py`、`auth.py`、`jwt_verifier.py`、`app.py`、`server.py` 及 `test_product_read_audit.py`（只读；未重跑测试）。
- 逐项确认当前 `product.read` 事件字段、参数白名单、JSONL 写入行为、成功/拒绝/认证失败/授权失败/内部异常路径的审计发射与写入失败行为。
- 与 v1.3 §6、§7、§8 对照，确认当前**单事件模型**与 v1.3 **pre/终结 + ACC 全局 seq + 幂等 + 唯一闭合 + 恢复/冲突 + 独立 WORM** 模型存在实质差距，不能直接兼容。
- 明确 `evidence_id` 不在当前参数白名单，本工单不新增；记录 `document_id` 值不落审计。
- 提出 5 项需 Owner 决定的集成设计问题（§7.1～§7.5）：`product.read` 敏感操作分类、未配对拒绝事件模型、幂等键来源、非成功路径 fail-closed、客户端 IP/代理信任规则。

状态：`D15_AUDIT_COMPATIBILITY_MAPPING.md` 已形成；未修改应用代码、未做集成实施。

### 4.2 WP-B：AP-04 留存政策决策材料

已完成：

- 引用既有 `AP04_EVIDENCE_REGISTER.md` 结论：`AP-04: OPEN / EVIDENCE_MISSING`、`AP-04_COMPLIANCE_AUDIT_WRITTEN_BASIS: NOT_FOUND`、`AP-04_CLOSURE_READY: NO`。
- 明确 180 天仅为 v1.3 §11.2 草案值，不是已批准/生效政策，不得用于资源采购或生产保留承诺。
- 按 A（业务审计归档）、B（ACC 事务日志/闭合索引）、C（独立日志归档）三类对象整理需分别确认的责任主体、保留期、起算点、到期处置、法律保全、技术控制与适用性。
- 列出 Owner 决策选项 A/B/C/D（指定责任方并授权正式请求 / 阶段性技术假设但保留 AP-04 OPEN / 暂缓正式批准 / 拒绝或退回方案）及执行方建议。
- 说明既有请求草案仍为 `DRAFT / NOT_SENT`，当前无对外发送授权；未联系任何外部方。

状态：`AP04_RETENTION_POLICY_DECISION_BRIEF.md` 已形成；AP-04 保持 `OPEN / EVIDENCE_MISSING`。

### 4.3 WP-C：AP-05 残余风险决策材料

已完成：

- 对 `RK-05`（应用 VM root 提交前伪造/抑制/重放）、`RK-06`（平台超级管理员/组织根最终控制）、`RK-12`（ACC 可用性/单 leader/fencing/事务日志）、`RK-13`（Writer API 滥用/阻塞/DoS）逐项分析风险描述、影响、现有控制、剩余风险、缓解、验证条件和 Owner 决定事项。
- 使用工单指定状态枚举分列 `ACCEPTANCE_REQUIRED`、`OPEN`、`NOT_VERIFIED`；未将任何未验证事项写成 `MITIGATED` 或已验证。
- 对 `UV-01`～`UV-08` 列出当前 `NOT_VERIFIED / NOT_EXECUTED` 状态及后续关闭条件；补充 `RK-01`～`RK-04`、`RK-07`～`RK-11`、供应商锁定、权限越界/审计数据泄露等其他风险。
- 保留 AP-05 选项 1/2/3，列出逐项风险处置建议与执行方建议；不代替 Owner 接受风险。

状态：`AP05_RESIDUAL_RISK_DECISION_BRIEF.md` 已形成；AP-05 保持 `OPEN / PENDING_OWNER_DECISION`。

### 4.4 WP-D：实施准备与依赖清单

已完成：

- 汇总当前门槛状态（G-01～G-07、AP-04～AP-09、IP/RT、G4/WORM 状态）。
- 列出技术方案需补充/修订的 8 项内容（`TECH-01`～`TECH-08`），包括 D-15 适配、AP-04 政策值、AP-05 决定、供应商能力、资源/容量/成本、实施架构、应用侧改造和验证细化。
- 形成实施前置条件清单：Owner 决策/授权、外部/供应商书面确认、环境/网络/凭据边界、设计/验证前置；全部未打勾。
- 对 `RS-01`～`RS-10` 逐项列明用途、当前状态、待确认规格/容量依据、供应商能力/成本待核实项、责任与回收待定事项。
- 列明容量/费用待核实项，强调 v1.3 容量示例不是实测/承诺；无报价、币种、预算、配额确认。
- 列出 v1.3 §8 全部 14 项验证（`V-06-01-01`～`V-06-01-03`、`V-06-02-01`～`V-06-02-06`、`V-06-06-01`～`V-06-06-05`），均 `NOT_EXECUTED`，另列拟新增 D-15 验证 `TEST-D15-01`～`03` 为 `PLANNED / NOT_EXECUTED`。
- 列出依赖关系、主要风险、回退/停止条件、验收条件和 Owner 裁定问题。

状态：`WP06_IMPLEMENTATION_READINESS_CHECKLIST.md` 已形成；未启动任何实施准备操作（资源/环境/凭据/部署）。

## 5. 验证方法与结果

### 5.1 已执行的验证方法

| 验证项 | 方法 | 结果 |
|---|---|---|
| 分支与基线 | `git rev-parse --abbrev-ref HEAD`、`git rev-parse HEAD`、`git status --porcelain`、`git log` | 分支为 `review/20261224-wp-06-01-supplementary-design`，起点 HEAD 为 `8d93be2…`，工作树起始干净 |
| 应用基线 | 只读 worktree `git rev-parse HEAD`、`git status` | HEAD 为 `96ec641…`；未修改任何文件 |
| 文件范围 | `git status --porcelain`、`git diff --name-status <base>..HEAD`、`git diff --stat` | 仅新增 `reviewer_packets/20261224_WP-06-01_SUPPLEMENTARY_DESIGN/` 下 6 个文件；无修改/删除既有文件 |
| SHA-256 清单 | 使用 Python `hashlib.sha256` 对 5 个交付文件逐字节计算，与 `SHA256SUMS.txt` 比对 | 见 §5.2；全部匹配 |
| 文本编码 | 逐文件 UTF-8 严格解码 | 全部通过（无 BOM/非法字节） |
| 交叉引用/状态一致性 | 检查 6 份文件中的工单号、基线 commit、状态字段、AP-04/AP-05 状态、授权状态 | 状态一致：WP-06-01 `NOT_APPROVED`；AP-04 `OPEN`；AP-05 `OPEN`；资源/环境/实施均未授权 |
| 原始 v1.3 未修改 | 与固定 commit `d5347d3…` 比对文件哈希；检查本工单 diff 未涉及原路径 | 未改动原始 v1.3 交付包 |
| 应用代码未修改 | 只读 worktree 状态与主应用仓库工作树状态核对 | 只读 worktree `96ec641…` 状态干净；主应用仓库 HEAD 同为 `96ec641…`，仅有执行前已存在的未提交项，本工单未执行任何应用仓库写操作 |

### 5.2 SHA-256 清单

`SHA256SUMS.txt` 列出以下 5 个文件（清单本身不列入，以避免自引用）：

- `D15_AUDIT_COMPATIBILITY_MAPPING.md`
- `AP04_RETENTION_POLICY_DECISION_BRIEF.md`
- `AP05_RESIDUAL_RISK_DECISION_BRIEF.md`
- `WP06_IMPLEMENTATION_READINESS_CHECKLIST.md`
- `SUPPLEMENTARY_DESIGN_COMPLETION_REPORT.md`

校验方式：在交付目录内执行 Python 或 `sha256sum -c SHA256SUMS.txt`（Windows 可用 Python 校验），应得到 5 项 `OK`。本报告不内嵌各文件哈希，避免与清单重复维护；实际哈希以同提交的 `SHA256SUMS.txt` 为准。

### 5.3 未执行的验证

- 未在应用基线重跑 pytest 或集成测试；测试文件仅作为代码行为佐证；
- 未执行任何 v1.3 §8 的 `V-06-*` 验证、D-15 验证、故障注入、并发/压力测试、部署或生产验证；
- 未验证任何供应商能力、WORM 运行态、ACC、KMS、日志归档或权限分离；
- 未进行数据库连接/DDL/数据迁移验证。

## 6. 未完成事项与限制

| 事项 | 当前状态 | 说明/后续 |
|---|---|---|
| AP-04 正式书面政策 | `OPEN / EVIDENCE_MISSING` | 责任主体未指定；未授权发送请求；180 天仅草案；需 Owner 选择选项并取得正式书面依据 |
| AP-05 Owner 风险决定 | `OPEN / PENDING_OWNER_DECISION` | 未代替 Owner 接受 `RK-05/06/12/13` 或确认 `UV-01`～`UV-08` 后续门槛 |
| D-15 适配设计 | `OPEN` | 5 项 Owner 设计决定未作；接口契约、事件 schema、API 影响未定；未实施应用改造 |
| 技术方案正式批准 | `NOT_APPROVED`（当前建议 `DEFER`） | AP-04 未闭合、AP-05 未决、D-15 适配未补、供应商能力未确认 |
| 供应商能力确认 | `NOT_VERIFIED` | 无 Compliance Mode/WORM、条件写、版本读取、强一致、fencing 等书面证明 |
| 资源/容量/报价/配额 | `OPEN / NOT_GRANTED` | 无实测请求量、无正式报价/币种/预算/配额；无法给出确定规格或费用 |
| 环境/网络/IdP/KMS/break-glass/日志导出 | `OPEN / TBD` | 未指定隔离环境；未设计/验证；当前禁止配置 |
| 资源审批/环境准备/实施授权 | 全部未授权 | `NOT_GRANTED` / `NOT_AUTHORIZED`；技术方案/资源接受不自动产生授权 |
| 运行验证 | `NOT_PERFORMED / NOT_EXECUTED` | 14 项 `V-06-*`、`RT-01`～`RT-11`、D-15 验证均未执行 |
| G4 修复与 WORM 验证 | `NOT_ESTABLISHED` / `NOT_VERIFIED` | 不得宣称已修复或不可绕过 |
| 独立复核 | 待 Reviewer 执行 | 本文提交 `OWNER_REVIEW_READY`，等待独立复核；复核结论不视为 Owner 批准 |
| 交付文件自引用 commit | 未内嵌 | 交付固定 commit 由审核分支最终 HEAD 提供；文件内不写入自身提交哈希，避免循环 |

## 7. 需要 Owner 裁定的问题

1. **AP-04：** 是否指定合规/审计责任主体并授权发出正式确认请求？责任方、回复期限？是否采用阶段性技术保留假设（不关闭 AP-04）？
2. **AP-04 政策范围：** 三类归档对象 A/B/C 是否适用同一责任主体/期限？保留期、起算点、到期处置、法律保全、技术控制如何确定？
3. **AP-05：** 选择选项 1/2/3？对 `RK-05`、`RK-06`、`RK-12`、`RK-13` 逐项接受、附条件或不接受？对 `UV-01`～`UV-08` 及 `RT-01`～`RT-11` 的后续门槛要求？
4. **D-15 集成：** `product.read` 是否按敏感操作写 `pre`？认证/授权失败采用何种未配对拒绝事件模型？幂等键采用客户端提供、服务端派生还是不提供跨请求去重？非成功路径审计写失败是否 fail-closed？代理场景客户端 IP 如何取值？
5. **接口契约：** 是否批准因 D-15 集成导致的 API 契约/错误响应变更？由谁复核？
6. **技术方案：** 是否接受 v1.3 后续修订版作为技术设计基线（当前建议在 AP-04/AP-05/供应商能力明确前暂缓）？是否要求先取得供应商书证/报价？
7. **资源与预算：** 是否接受资源范围/规格/预算/币种/配额/区域/数据驻留/合同退出条款？是否另行启动资源审批（非资源配置授权）？
8. **环境与实施：** 是否指定隔离环境、时间窗口、数据边界，另行签发环境准备授权、应用侧改造授权与实施授权？

## 8. 交付状态

```text
WORK_ORDER: WO-WP-06-01-SUPPLEMENTARY-DESIGN-01
WORK_ORDER_STATUS: OWNER_REVIEW_READY
DELIVERY_REVIEW_STATUS: PENDING_INDEPENDENT_REVIEW
WP-06-01: NOT_APPROVED
WP-06-01_TECHNICAL_PLAN_APPROVAL: NOT_APPROVED
AP-04: OPEN / EVIDENCE_MISSING
AP-05: OPEN / PENDING_OWNER_DECISION
D15_INTEGRATION_DESIGN: PENDING_OWNER_DECISION
G-01 DESIGN_BASELINE_APPROVAL: PENDING_OWNER_DECISION / PENDING_EVIDENCE
G-04 RUNTIME_VALIDATION: NOT_VERIFIED / NOT_EXECUTED
G-05 RESOURCE_APPROVAL: NOT_GRANTED
G-06 EXTERNAL_PROVISIONING: NOT_AUTHORIZED
G-07 IMPLEMENTATION_AUTHORIZATION: NOT_GRANTED
OWNER_RESOURCE_APPROVAL: NOT_GRANTED
EXTERNAL_RESOURCE_PROVISIONING: NOT_AUTHORIZED
OWNER_IMPLEMENTATION_AUTHORIZATION: NOT_GRANTED
RUNTIME_VALIDATION: NOT_PERFORMED
G4_REMEDIATED: NOT_ESTABLISHED
WORM_RUNTIME_VERIFIED: NOT_VERIFIED
APPLICATION_CODE_MODIFIED: NO
DATABASE_MODIFIED: NO
RESOURCE_PROVISIONED: NO
CREDENTIALS_CREATED_OR_READ: NO
```

## 9. 交付文件与复核方式

交付目录（审核仓库分支 `review/20261224-wp-06-01-supplementary-design`）：

`reviewer_packets/20261224_WP-06-01_SUPPLEMENTARY_DESIGN/`

复核建议：

1. 以固定基线 commit `8d93be2…` 为 diff 起点，核对仅新增上述 6 个文件，无修改/删除；
2. 在交付目录按 `SHA256SUMS.txt` 独立重算 5 个文件哈希；
3. 重点复核 `D15_AUDIT_COMPATIBILITY_MAPPING.md` 的现状代码引用、5 项待决设计问题及未扩大 API/`evidence_id` 边界；
4. 复核 AP-04/AP-05 决策材料是否保持 `OPEN`、未替 Owner 接受或批准、180 天未写成生效政策；
5. 复核 readiness checklist 是否将未验证项、供应商能力、资源/成本均标为待确认，未出现既成事实；
6. 检查授权边界：资源、环境、实施均 `NOT_GRANTED`/`NOT_AUTHORIZED`，无代码/数据库/资源/凭据/部署操作。

最终原则保持不变：**先审查、再决策、再单独授权。**