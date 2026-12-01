# Owner Decision — D-29 单租户假设

| 字段 | 内容 |
|---|---|
| Decision ID | D-29 |
| Source File / Section | `08_DECISION_REGISTER.md` §1.1早期复核新增决策（D-16…D-30）；`24_OWNER_SIGNOFF_PACKAGE.md` §2.7（`08` D-29；`10` §1） |
| Original Decision Text | 单租户假设 |
| Topic / Category | 业务+技术；首期必需（策略） |
| Decision Options | A 明确单租户；B 直接多租户；C 首期单Tenant+Site/Client预留 |
| Agent Recommendation（非Owner决定） | C（Morrishk-first） |
| **Owner Decision** | **OWNER_DECIDED — A（明确单租户，不预留多租户扩展空间）** |
| DECISION_ID | DEC-20261201-D29 |
| 裁定时间 | 2026-12-01（对话记录） |

---

## 一、裁定内容

Ds Bit当前阶段仅服务Morrishk，按单租户业务架构设计，不预留多租户、Site多站点及相关扩展模型。

## 二、裁定边界（原文转录）

1. Ds Bit当前阶段仅服务Morrishk，按单租户业务架构设计；
2. 不预留多租户、Site多站点及相关扩展模型；
3. OAuth Client身份仅用于识别和授权Morrishk调用方，不因此建立Tenant/Site抽象；
4. D-16保留未来TENANT Alias的方向性裁定不变，但不要求当前建立Tenant模型；
5. 未来出现真实多租户或多站点需求时，重新评估并履行相应治理决策；
6. 不构成API实现、数据库迁移或生产部署授权。

## 三、口径冲突消除说明

本裁定选择A（明确单租户），而非Agent原推荐的C（首期单Tenant+Site/Client预留）。原因：`MORRISHK_DSBIT_MIN_INTEGRATION_SCOPE_v2_20261201.md`（commit `e399950`）§6已答复"确认仅服务Morrishk，不预留多租户扩展空间"，与选项C"预留Site/Client扩展位"的表述存在措辞差异。Owner本次裁定明确选择A，与Scope v2 §6的答复统一，不再保留C中"预留扩展位"的设计，消除此前的口径不一致。

## 四、建议登记字段

| 字段 | 值 |
|---|---|
| Owner Decision | ACCEPT_A |
| Implementation Authorization | NOT_GRANTED |
| Verification | PENDING |

**说明**：本文件沿用29_登记表既有口径——`Current Status`字段表示规范/架构批准口径，本次裁定不改变`Current Status`，回填时维持`PROPOSED_NOT_APPROVED`不变。

## 五、与既有裁定的关系

| 事项 | 关系 |
|---|---|
| D-08（API双字段暴露=uid主pbk1兼容） | D-29的Dependencies之一，已裁定，不冲突 |
| D-09（16操作/75矩阵修订范围=A不改路径） | D-29的Dependencies之一，已裁定，不冲突 |
| D-16（Brand Alias作用域=GLOBAL+TENANT并存，有条件） | 本裁定第4条明确"D-16保留未来TENANT Alias的方向性裁定不变，但不要求当前建立Tenant模型"——与D-16原裁定中"TENANT实际启用依赖Tenant模型完成"的限制条件一致，是对该限制的进一步确认，非推翻 |
| `MORRISHK_DSBIT_MIN_INTEGRATION_SCOPE_v2`（commit `e399950`）§6 | 口径统一，均为"确认仅服务Morrishk，不预留多租户扩展空间" |

## 六、不变事项（效力边界重申）

本裁定**仅解决D-29单租户假设的方向**，不构成：

1. API实现、数据库迁移或生产部署授权；
2. 对D-16已裁定内容的推翻或修改——D-16仍维持GLOBAL+TENANT并存、方向性、有条件的原裁定；
3. Business API实施授权、契约冻结（CONTRACT_FROZEN仍为NO）或生产部署授权；
4. S2/B-1/`STORAGE_AUTHORIZATION`/五道Gate现状的改变。

## 七、治理边界（重申）

| 项目 | 状态 |
|---|---|
| S2 | `NOT_ISSUED` |
| B-1 | `NOT_GRANTED` |
| `STORAGE_AUTHORIZATION` | `NOT_GRANTED` |
| 五道Gate | 全部`NO` |
| 29_登记表 Current Status | 维持`PROPOSED_NOT_APPROVED`不变 |

## 八、文件性质说明

本文件由执行方（AWS Quick）根据Owner在对话中给出的裁定原文整理存档。本文件不构成新的裁定，不改变上述裁定内容；如本文件表述与Owner原始裁定存在差异，以Owner原始裁定为准。
