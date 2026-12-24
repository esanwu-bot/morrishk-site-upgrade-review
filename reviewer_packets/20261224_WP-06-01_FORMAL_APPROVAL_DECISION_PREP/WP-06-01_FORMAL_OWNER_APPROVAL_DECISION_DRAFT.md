# WP-06-01 技术方案正式批准 Owner 决定（草案）

> **草案状态：仅供 Owner 审阅，不构成批准、不生效。**
> 当前：`OWNER_DECISION_STATUS: PENDING_EVIDENCE`，`EFFECTIVE_STATUS: DRAFT_NOT_EFFECTIVE`，`WP-06-01: NOT_APPROVED`。
> 因 `AP-04` 合规/审计书面保留期依据缺失，本草案**不满足 Option A 的实体生效条件**，不得签署为已生效批准，不得将 `WP-06-01` 登记为 `APPROVED`。
> 本草案不代填、不代签 Owner 决定。

## 1. 决定标识与签署栏

| 字段 | 内容 |
|---|---|
| 决定 ID（草案） | `OD-WP-06-01-FORMAL-APPROVAL-DRAFT-20261224`（最终编号以 Owner 正式决定为准） |
| 决定类型 | `WP-06-01` 技术设计基线正式批准决定（目标路径：Option A 有条件批准） |
| 决定日期 | **[待 Owner 填写]** |
| 签署人 / 确认人 | **[待 Owner 填写并签署/确认]** |
| 确认方式 | **[待 Owner 填写：会话确认 / 书面签署 / 其他可追溯方式]** |
| 决定状态 | `PENDING_EVIDENCE` |
| 生效状态 | `DRAFT_NOT_EFFECTIVE` |
| 当前方案状态 | `WP-06-01: NOT_APPROVED` |

## 2. 固定基线（只读，不得改写）

| 对象 | 固定值 |
|---|---|
| Repository | `esanwu-bot/morrishk-site-upgrade-review` |
| 技术方案 | `WP-06-01 Independent Audit Storage Technical Plan v1.3` |
| 技术方案 Branch | `review/20261223-wp-06-01-audit-storage-plan` |
| 技术方案 Commit | `d5347d331ade79a0b28475ba07edf1b57a43b35a` |
| 技术方案 Parent | `604a54e55a39f5d0e4520b96442a1af9d099b7e5` |
| R1 内容修订 Commit | `0997f49965afbc08ba3aec998a874d3c08122398` |
| R2 批准准备包 Commit | `6428dc820224e595415bfcf8d3428c8aca1ce98a` |
| R2 审核包目录 | `reviewer_packets/20261224_WP-06-01_APPROVAL_READINESS/` |
| R1 独立复核结论 | `PASS_WITH_DISCLOSURE`（`AP-03d`～`AP-03g` 仅文档设计复核） |
| R2 独立复核结论 | `PASS_WITH_DISCLOSURE`；R2 交付完整性 `PASS` |
| 前置文档交付接受 | `WO-WP-06-01-DOC-ACCEPTANCE: COMPLETED`；仅文档交付接受，不代表技术方案批准 |

### 固定技术方案文件核对

| 文件 | 字节数 | SHA-256 |
|---|---:|---|
| `WP-06-01_INDEPENDENT_AUDIT_STORAGE_TECHNICAL_PLAN_20261223.md`（v1.3） | 89,143 | `8539650093c051a218513dc28487db1b4aaa065f4cd569475a31f4e45a9f24f9` |
| `WP-06-01_EXECUTION_REPORT_20261223.md` | 13,071 | `a2ed2b978613f96d59183d4754ea88c83601252de2c3934494c1315623bd3469` |
| `WP-06-01_SHA256SUMS.txt` | 257 | `04b16eafae26e4159ad5808b4bc5707df330444aedc4a26e5ce669a600c33c83` |

### R2 批准准备包文件核对

| 文件 | 字节数 | SHA-256 |
|---|---:|---|
| `WP-06-01_APPROVAL_READINESS_REPORT.md` | 26,090 | `941c4ee25eb50f816c013c934a608ac89a08c2897c1bb86cc5f715b05335b03c` |
| `WP-06-01_APPROVAL_GATES_REGISTER.md` | 22,586 | `8c30f61ae8fa91fd9549c9668d8fb77e317b60bfba9a0bb35be653418c2e02bc` |
| `WP-06-01_OWNER_APPROVAL_DECISION_DRAFT.md` | 12,660 | `8300e6079646a29a5dec3374ae9682927b067cdcec5d4fb9984d123c961465ce` |
| `WP-06-01_APPROVAL_READINESS_SHA256SUMS.txt` | 352 | `1adc341fa646ea1af514676ab6dcbac34ac72d894fcdcb240ca7a59b00e4f984` |

## 3. Owner 选择 Option A 的记录

- **记录事实：** 在 R2 独立复核结论 `PASS_WITH_DISCLOSURE` 后，Owner 于 2026-12-24 在本会话中明确回复“选A”。
- **法律/治理性质：** 该回复仅记录 Owner 选择 **Option A 作为目标决策路径**，用于指示执行方准备正式批准决定材料；**不构成已生效的正式批准**，不替代本决定中的签署、日期和生效条件，也不豁免 `AP-04` 的 Category A 前置要求。
- **当前可实现性：** `AP-04` 合规/审计书面保留期依据尚未取得，Option A 的实体条件未满足；因此本草案保持 `PENDING_EVIDENCE`，`WP-06-01: NOT_APPROVED`。

## 4. 目标批准范围（仅在生效条件满足后适用）

若本决定按 Option A 正式签署并生效，批准范围**严格限于**：

- 批准 `WP-06-01 Independent Audit Storage Technical Plan v1.3`（commit `d5347d331ade79a0b28475ba07edf1b57a43b35a`）作为 `WO_WP-06-01` 技术设计基线；
- 接受独立 Reviewer 对 `AP-03a`～`AP-03c` 文档设计 `PASS`、对 `AP-03d`～`AP-03g` 文档设计 `PASS_WITH_DISCLOSURE` 的结论（仅限文档设计）；
- 允许在该设计基线基础上继续准备供应商能力确认、资源审批材料与后续实施授权申请；但不产生任何采购、开通、配置、测试、部署或源码修改权限。

**明确不属于批准范围：**

- 不批准供应商选择、采购、报价、预算或配额；
- 不授权创建、修改、配置或访问任何云资源、对象存储、ACC、KMS/HSM、数据库、VM、实验室或生产环境；
- 不授权配置凭据、密钥、证书或生产参数；
- 不授权修改源码、数据库结构、配置或技术方案 v1.3；
- 不授权执行 DDL、迁移、部署、测试、故障注入、恢复实验或生产操作；
- 不授权创建 PR、合并主分支或发布；
- 不关闭 `WO_OD_Q3A_04`、不启动 `WO_OD_Q3A_05`、不将 `G4` 标记为已修复、不将 WORM/Object Lock 标记为已验证。

## 5. AP-04 关闭依据与证据引用

- **当前状态：** `AP-04: OPEN / EVIDENCE_MISSING`；`AP-04_CLOSURE_READY: NO`。
- **证据登记：** 见 `WP-06-01_AP04_EVIDENCE_REGISTER.md`。本轮只读核查未发现合规/审计责任方出具的正式书面保留期政策或确认；v1.3 §11.2 的 180 天仅草案值，不是合规确认，不能作为关闭依据。
- **同案关闭要求：** `AP-04` 是 Category A，必须在同一份正式 Owner 决定中凭合规/审计责任方书面依据或确认关闭；不得先批准、后补办；不得仅凭自行选择或未说明依据的天数宣称合规。
- **待补字段（由 Owner 在取得有效书面依据后填写）：**
  - `AP-04_EVIDENCE_IDS`: **[待填写，指向 AP-04 Evidence Register 中补充的正式证据]**
  - `FORMAL_RETENTION_POLICY`: **[待填写：业务审计归档保留期 / 管理面与访问日志归档保留期 / 合规依据]**
  - `AP-04_COMPLIANCE_AUDIT_WRITTEN_BASIS`: **[待填写：责任方、文件/记录、日期、SHA-256、适用性说明]**
  - `AP-04_CLOSURE`: **[待填写：CLOSED / OPEN]**
- **若上述字段未填写或证据不足：** `AP-04` 保持 `OPEN`，Option A 不成立，应改选或保持 Option B（暂缓批准，`WP-06-01: NOT_APPROVED`）。

## 6. AP-05 残余风险接受或限制条件

- **当前状态：** `AP-05: OPEN / PENDING_OWNER_DECISION`。
- **决策材料：** 见 `WP-06-01_AP05_RESIDUAL_RISK_DECISION.md`。
- **须由 Owner 逐项明确：**
  - `RK-05`（应用 VM root 提交前伪造/抑制/重放）：**[接受 / 附条件 / 不接受]**
  - `RK-06`（平台超级管理员最终控制）：**[接受 / 附条件 / 不接受]**
  - `RK-12`（ACC 故障/fencing/事务日志风险）：**[接受 / 附条件 / 不接受]**
  - `RK-13`（Writer API 滥用/阻塞写入）：**[接受 / 附条件 / 不接受]**
  - `UV-01`～`UV-08`（ACC 事务与快照、对象存储版本/条件写、leader fencing、T1/T1-M 故障恢复、fail-closed、WORM/Object Lock 运行时、权限分离）：**[确认作为后续独立门槛保留]**
- **边界：** Owner 接受 `AP-05` 不等于风险已消除、能力已验证或 `G4` 已修复；`AP-06`～`AP-09`、`IP-01`～`IP-08`、`RT-01`～`RT-11` 仍为独立门槛。

## 7. 未验证事项与后续门槛（不随本决定关闭）

| 类别 | 当前状态 | 后续关闭要求 |
|---|---|---|
| `AP-03a`～`AP-03g` 文档设计 | 已获独立文档设计复核（仅文档设计） | 不得改写为运行验证通过；`AP-03d`～`AP-03g` 保留披露 |
| `UV-01`～`UV-08` / `RT-01`～`RT-11` 运行验证 | `NOT_VERIFIED / NOT_EXECUTED` | 获单独实施授权后，在 Owner 指定隔离环境与时间窗口执行 v1.3 §8 全部适用验证并提交独立 Reviewer 验收 |
| 供应商 Compliance Mode/WORM、对象版本/条件写、ACC 强一致/fencing 能力 | `NOT_VERIFIED` / 无供应商书证 | 资源审批/实施前取得供应商书面确认（`AP-06`、`IP-02`）；不合格不得降标准 |
| 正式报价、配额、预算 | `TBD` / `NOT_GRANTED` | Owner 另行书面资源批准（`AP-07`、`IP-01`） |
| 隔离环境、网络、IdP、KMS、break-glass、日志导出方案 | `TBD` / `OPEN` | 资源批准后编制实施设计并评审（`AP-08`、`IP-04`） |
| 独立实施授权 | `NOT_GRANTED` | Owner 在资源审批后另行签发，明确环境、范围、时间窗口、禁止事项、证据要求与到期撤销（`AP-09`、`IP-06`） |
| `WP-06-01` 运行验收 / `G4` / WORM 运行验证 | `RUNTIME_VALIDATION: NOT_PERFORMED`；`G4_REMEDIATED: NOT_ESTABLISHED`；`WORM_RUNTIME_VERIFIED: NOT_VERIFIED` | 全部运行验证与独立验收完成前不得宣称已修复或已通过 |

## 8. 决定生效条件（当前未满足）

本草案只有同时满足以下条件，才可由 Owner 正式签署/确认并生效：

1. **AP-04 书面依据到位：** `WP-06-01_AP04_EVIDENCE_REGISTER.md` 补充合规/审计责任方正式书面保留期政策或确认，覆盖期限、合规依据、数据类别/范围/系统边界、起算点、到期删除/归档/法律保全/例外与适用性，并记录来源、日期、责任方、SHA-256；
2. **AP-04 同案关闭：** Owner 在同一正式决定中明确选择正式保留期政策，并登记 `AP-04: CLOSED`；
3. **AP-05 明确处理：** Owner 对 `RK-05`、`RK-06`、`RK-12`、`RK-13` 逐项接受/附条件/不接受，并确认 `UV-01`～`UV-08` 与 `RT-01`～`RT-11` 为后续独立门槛；
4. **批准范围明确：** Owner 确认仅批准技术设计基线，不包含资源、外部资源配置或实施授权；
5. **签署信息完整：** Owner 填写决定日期、签署人/确认人、确认方式，并将 `OWNER_DECISION_STATUS` 更新为正式状态；在此之前保持 `PENDING_EVIDENCE` / `DRAFT_NOT_EFFECTIVE`。

**当前判定：第 1、2 项未满足（`AP-04` 证据缺失），故本草案不生效，`WP-06-01` 保持 `NOT_APPROVED`。**

## 9. 明确不包含的授权及后续授权签发

本决定（即使未来生效）不包含且不自动产生：

- `OWNER_RESOURCE_APPROVAL`（资源审批）：保持 `NOT_GRANTED`；
- `EXTERNAL_RESOURCE_PROVISIONING`（外部资源采购/开通/配置）：保持 `NOT_AUTHORIZED`；
- `OWNER_IMPLEMENTATION_AUTHORIZATION`（技术实施授权）：保持 `NOT_GRANTED`；
- 源码、配置、数据库、测试、故障注入、迁移、部署、环境访问、凭据/密钥/证书操作、PR/合并/发布：均未授权。

上述任一事项均须由 Owner **另行签发独立授权文件**，明确范围、环境、时间窗口、禁止事项、证据要求与撤销条件；不得借用本设计基线批准作为实施授权。

## 10. 签署栏（空白，不得代签）

```text
WORK_ORDER: WO-WP-06-01-FORMAL-APPROVAL-DECISION-PREP
DECISION_ID: OD-WP-06-01-FORMAL-APPROVAL-DRAFT-20261224
FIXED_TECH_PLAN_COMMIT: d5347d331ade79a0b28475ba07edf1b57a43b35a
FIXED_APPROVAL_PACK_COMMIT: 6428dc820224e595415bfcf8d3428c8aca1ce98a
OWNER_DECISION_PATH: A (target path only; not effective formal approval)
OWNER_DECISION_STATUS: PENDING_EVIDENCE
OWNER_DECISION_PATH_RECORD: 2026-12-24 Owner replied "选A" after R2 review; path selection only
OWNER_FORMAL_APPROVAL_DECISION: [待 Owner 在 AP-04 证据补齐后填写]
OWNER_APPROVAL_SCOPE: [待 Owner 填写：仅 WP-06-01 v1.3 技术设计基线]
OWNER_APPROVAL_CONDITIONS: [待 Owner 填写]
AP-04_STATUS: OPEN / EVIDENCE_MISSING
AP-04_EVIDENCE_IDS: [待填写]
FORMAL_RETENTION_POLICY: [待填写]
AP-04_COMPLIANCE_AUDIT_WRITTEN_BASIS: [待填写]
AP-04_CLOSURE: [待填写：CLOSED / OPEN]
AP-05_STATUS: OPEN / PENDING_OWNER_DECISION
OWNER_AP05_DECISION: [待填写]
AP-05_CLOSURE: [待填写：CLOSED / OPEN]
WP-06-01: NOT_APPROVED
OWNER_RESOURCE_APPROVAL: NOT_GRANTED
EXTERNAL_RESOURCE_PROVISIONING: NOT_AUTHORIZED
OWNER_IMPLEMENTATION_AUTHORIZATION: NOT_GRANTED
RUNTIME_VALIDATION: NOT_PERFORMED
G4_REMEDIATED: NOT_ESTABLISHED
WORM_RUNTIME_VERIFIED: NOT_VERIFIED
OWNER_DECISION_DATE: [待 Owner 填写]
OWNER_SIGNER: [待 Owner 填写]
OWNER_CONFIRMATION_MODE: [待 Owner 填写]
EFFECTIVE_STATUS: DRAFT_NOT_EFFECTIVE
```