# 工单草案：WO_OD_Q3A_06-WP-06-02 审计主体标识与可追溯性文档/字段规范（计划阶段）

- **草案编号：** `WO_OD_Q3A_06-WP-06-02-PLAN`
- **草案状态：** `DRAFT_ONLY`
- **发出状态：** `NOT_ISSUED`
- **授权状态：** `NOT_AUTHORIZED`
- **当前是否可执行：** `NO`（待 Owner 接受并授权文档阶段）
- **日期：** 2026-12-24（Asia/Shanghai）
- **母工单：** `WO_OD_Q3A_06`（`CONTENT_REVIEWED`；`OWNER_IMPLEMENTATION_AUTHORIZATION: NOT_GRANTED`）
- **关联工作包：** `WP-06-02` 审计主体标识与可追溯性
- **前序已完成/已接受输入：**
  - `WO_OD_Q3A_06` §3 `WP-06-02` 与 `T-06-03`
  - `WO_OD_Q3A_06` §3.1、§5.1、§6 G2/G4 对应字段与追溯要求
  - `WP-06-01` 技术方案 v1.3 文档已由 Owner 接受（固定 commit `d5347d331ade79a0b28475ba07edf1b57a43b35a`），但 `WP-06-01: NOT_APPROVED`，本草案不引用其保留期政策或供应商资源结论
- **AP-04 依赖：** `NONE`（不依赖甲方服务政策、保留期、外部资源或供应商回复）
- **AP-05 依赖：** `NONE`（本阶段不要求 Owner 接受 WP-06-01 的残余风险）
- **实施环境：** `NOT_ASSIGNED`
- **操作时间窗口：** `NOT_AUTHORIZED`（本轮仅补草案，不进入执行）
- **外部资源开通授权：** `NOT_GRANTED`

> 本文件是 `WO-NEXT-FUNCTION-FLOW-01` 提交的**下一项可执行功能工单草案**，仅用于供 Owner 决定是否接受并授权进入文档/字段规范阶段。它不是已发出工单，不授权源码修改、配置变更、测试、数据库/凭据操作、环境运行、部署、PR 或外部联系；也不代表 `WP-06-02` 已获实施授权或 `WP-06-01` 已获正式批准。

## 1. 选择此任务的原因

1. `WO_OD_Q3A_06` 中 `WP-06-02` 直接处理审计主体标识与可追溯性，是 `WP-06-03` 生命周期闭合与 G2/G4 证据的前置基础。
2. 本阶段只需形成字段规范、主体/证书/RBAC 映射矩阵与追溯测试设计，不依赖：
   - `AP-04` 审计保留期政策或甲方服务政策；
   - `WP-06-01` 的外部对象存储、供应商能力、报价或资源审批；
   - 生产环境、数据库、凭据、KMS/HSM 或部署操作。
3. 因此它适合作为 `AP-04` 暂缓期间的首个候选功能工单，不需要为了推进它而重新启动 `AP-04` 的外部确认流程。
4. 当前仍无有效授权覆盖该文档阶段，因此本草案不直接执行，先提交 Owner 决定。

## 2. 目标与交付物

### 2.1 目标

产出一份可独立复核、可直接约束后续 `WP-06-02` 实现与测试的审计主体标识与可追溯性规范，至少覆盖：

1. 统一审计事件 schema 与字段语义；
2. 服务端可信标识与客户端提供关联信息的区分；
3. 认证主体、证书身份、角色与 RBAC 映射；
4. 正向/负向请求、提前返回路径和恢复事件的追溯字段；
5. 跨代理、后端、审计 sink 的关联规则；
6. 敏感信息禁记与脱敏边界；
7. 与 `WP-06-03` 生命周期/恢复字段的接口关系；
8. `T-06-03` 测试矩阵设计（仅设计，不执行）。

### 2.2 交付物（文档阶段）

| 交付物 | 要求 |
|---|---|
| `WP-06-02_AUDIT_SUBJECT_IDENTITY_AND_TRACEABILITY_SPECIFICATION_20261224.md` | 审计事件字段规范、主体/证书/RBAC 映射矩阵、客户端/服务端标识规则、跨组件关联规则、敏感信息禁记规则、WP-06-03 接口关系与 `T-06-03` 测试设计 |
| `WP-06-02_REVIEWER_REVIEW_CHECKLIST.md` | 将验收标准逐条映射到规范章节与待验证项的 Reviewer 定点复核表 |
| `WP-06-02_SHA256SUMS.txt` | 文档阶段交付文件原始字节 SHA-256 清单 |

### 2.3 必须明确的字段与规则

规范至少包含以下字段或其等价定义，并逐项说明来源、生成方、可信级别和用途：

- `event_id`
- 服务端生成的 `request_id` / correlation ID
- `seq`
- 时间戳（含时区）
- `phase`
- 认证主体（mTLS subject/SAN/SPIFFE，如适用）
- 证书 `issuer`
- 证书 `serial number` 或 `certificate fingerprint`
- 证书有效期
- 角色
- 实际认证主体与 RBAC 映射结果
- 代理身份
- 源地址/连接标识
- HTTP 方法、路径、操作对象
- 决策、原因
- 后端状态、结果状态
- `original_pre_seq`
- `closure_actor` / `closure_source`（仅恢复或人工闭合时）
- `recovery_event_id`（如与 WP-06-03 恢复事件衔接）

规则要求：

- 不得直接信任客户端自行提供的 `request_id`、主体、角色或关联字段。
- 必须区分 `client_request_id`（客户端提供，仅作关联参考）与服务端可信 `service_request_id`。
- 不得在审计事件、日志、缓存、临时文件或转储中记录私钥、Token、client secret 或完整敏感正文。
- 字段应支持同一请求的 `pre` / 终结 / 恢复事件通过可信标识与 `seq` 关联，且不改变 `WP-06-03` 的单一终结处置语义。
- 不将 `WP-06-01` 的未验证设计当作已验证运行能力；本规范仅定义字段与追溯关系。

## 3. 明确排除

本草案/文档阶段不授权、也不得解释为授权：

- 修改 `src/proxy`、`src/sinks`、Hydra 或其他源码、配置或测试；
- 访问或修改数据库、执行 DDL/迁移/真实数据操作；
- 创建、读取、导出、轮换或删除密钥、证书、Token、client secret；
- 启动实验室、连接现有 `ENV-Q3A-04-ISOLATED-01`、执行测试或采集运行态审计文件；
- 生产部署、服务重启、网络/DNS/TLS/防火墙变更；
- 采购或开通云资源、对象存储、KMS/HSM 或外部服务；
- 创建 PR、合并代码、关闭 `WO_OD_Q3A_04` 或启动 `WO_OD_Q3A_05`；
- 发送 `AP-04` 请求或联系甲方。

## 4. 文档阶段验收标准（供 Reviewer 定点复核）

1. 字段覆盖 `WO_OD_Q3A_06` §3 `WP-06-02` 与 `T-06-03` 的全部明确要求；
2. 明确区分客户端提供的关联信息与服务端可信标识，并定义拒绝信任客户端 request ID 的规则；
3. 明确证书 `issuer`、`serial`/`fingerprint`、有效期、认证主体与 RBAC 映射结果；
4. 覆盖认证成功/失败、无证书、错误 CA、过期/吊销证书、未知路由、默认拒绝、代理/策略组件失败等负向路径的字段记录；
5. 定义与 `WP-06-03` 的 `pre`、终结状态、恢复字段、`original_pre_seq`、`closure_actor`/`closure_source`、`recovery_event_id` 的接口关系，不产生第二个有效终结处置；
6. 定义敏感信息禁记清单与审计/日志脱敏验证要求；
7. 给出 `T-06-03` 正向/负向测试矩阵及每项预期证据，但明确本阶段不执行测试；
8. 所有状态保持 `DRAFT / NOT_AUTHORIZED`，不得将文档规范写成已实现或已通过验证；
9. 文档字节/SHA-256/UTF-8 与提交范围可独立核验。

## 5. 前置条件与 Owner 决定字段

进入文档阶段前需具备：

1. 独立 Reviewer 对本草案进行内容复核（如 Owner 要求）；
2. Owner 明确接受本草案并授权进入 `WP-06-02` 文档/字段规范阶段；
3. 文档阶段不涉及源码工作树，但 Owner 应确认该阶段仅产出文档，不触及原冻结候选 `2a249906ae9da06db70b67fe512ea5082c97b320` 或任何受保护环境；
4. 若 Owner 后续希望进入实现阶段，须另案明确：
   - 可写源码仓库、分支/基线与工作树位置；
   - 隔离环境标识与边界；
   - 授权工作包与操作时间窗口（含时区）；
   - 测试数据、测试密钥与证书边界；
   - 禁止操作；
   - 证据保存要求、验收标准、授权到期与撤销条件。

Owner 决定字段（当前留空，执行方不得代填）：

```text
WORK_ORDER_DRAFT: WO_OD_Q3A_06-WP-06-02-PLAN
OWNER_WORK_ORDER_ACCEPTANCE: [待 Owner 填写：ACCEPTED / REJECTED / 暂缓]
OWNER_DOC_PHASE_AUTHORIZATION: [待 Owner 填写：GRANTED / NOT_GRANTED]
OWNER_IMPLEMENTATION_AUTHORIZATION: NOT_GRANTED
OWNER_ENVIRONMENT_ASSIGNMENT: NOT_ASSIGNED
OWNER_OPERATION_WINDOW: NOT_AUTHORIZED
REVIEWER_PLAN_REVIEW: PENDING
```

## 6. 当前草案状态

```text
WORK_ORDER_DRAFT: WO_OD_Q3A_06-WP-06-02-PLAN
DRAFT_STATUS: DRAFT_ONLY
ISSUED_STATUS: NOT_ISSUED
AUTHORIZATION_STATUS: NOT_AUTHORIZED
EXECUTABLE_NOW: NO
AP-04_DEPENDENCY: NONE
AP-05_DEPENDENCY: NONE
EXTERNAL_RESOURCE_DEPENDENCY: NONE
SOURCE_CODE_CHANGES: NOT_AUTHORIZED
CONFIG_CHANGES: NOT_AUTHORIZED
TEST_EXECUTION: NOT_AUTHORIZED
ENVIRONMENT_ACCESS: NOT_AUTHORIZED
PR_CREATION: NOT_AUTHORIZED
NEXT_ACTION: SUBMIT_TO_OWNER_AND_REVIEWER_FOR_DECISION
```
