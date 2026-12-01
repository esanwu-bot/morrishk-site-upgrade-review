# Owner Decision — D-41 Tenant Assertion 模型与首期 Morrishk 可提交范围

| 字段 | 内容 |
|---|---|
| Decision ID | D-41 |
| Source File / Section | `08_DECISION_REGISTER.md` §1.2.1 R2.1/R2.2定点修订新增决策（D-41…D-49）；`24_OWNER_SIGNOFF_PACKAGE.md` §2.7（`08` D-41；`03` §4.4；`06` §8.11） |
| Original Decision Text | Tenant Assertion 模型与首期 Morrishk 可提交范围 |
| Topic / Category | 业务+治理；首期必需（治理） |
| Decision Options | A 客户确认即写全局；B 客户断言仅本租户+四角色审批链；C 不允许客户提交 |
| Agent Recommendation（非Owner决定） | B |
| Dependencies（原文） | D-15、D-24、D-27——**全部未裁定** |
| **Owner Decision** | **OWNER_DECIDED — C（当前阶段不允许客户提交Tenant Assertion）** |
| DECISION_ID | DEC-20261201-D41 |
| 裁定时间 | 2026-12-01（对话记录） |

---

## 一、裁定内容

Morrishk首期Business API仅开放product.read和evidence.read两个只读scope，不提供Tenant Assertion提交、产品身份修改或确认类写操作。

## 二、裁定边界（原文转录）

1. Morrishk首期Business API仅开放`product.read`和`evidence.read`；
2. 不提供Tenant Assertion提交、产品身份修改或确认类写操作；
3. 不建立当前阶段的客户断言提交及审批机制；
4. 不允许Morrishk通过API提交客户断言或直接影响全局产品身份；
5. 本决定仅限定当前Morrishk对接范围，不永久禁止未来其他业务场景提交客户断言；
6. 将来如需开放写操作，须先完成D-15、D-24、D-27等依赖决策，并另行取得Owner授权。

## 三、依赖缺口处理说明

**重要**：D-41原始Dependencies为D-15（审计与审批角色）、D-24（全局产品跨租户共享）、D-27（客户确认与全局治理），**三项均仍为`PENDING_OWNER`**。D-41的本次裁定是对"当前阶段Morrishk对接范围"这一具体、有限问题的裁定（直接对应`MORRISHK_DSBIT_MIN_INTEGRATION_SCOPE_v2`§2"写操作不开放"的既定事实），**不等于D-15/D-24/D-27这三项依赖已经关闭**。将来若要开放写操作，必须先完成这三项依赖的正式裁定。

## 四、建议登记字段

| 字段 | 值 |
|---|---|
| Owner Decision | ACCEPT_C |
| Implementation Authorization | NOT_GRANTED |
| Verification | PENDING |

**说明**：本文件沿用29_登记表既有口径——`Current Status`字段表示规范/架构批准口径，本次裁定不改变`Current Status`，回填时维持`PROPOSED_NOT_APPROVED`不变。

## 五、与Scope v2及既有裁定的关系

| 事项 | 关系 |
|---|---|
| `MORRISHK_DSBIT_MIN_INTEGRATION_SCOPE_v2`（commit `e399950`）§2 | 本裁定与§2"写操作不开放"的既定事实一致，是对该事实在D-41原题上的正式确认 |
| D-15、D-24、D-27 | D-41的原Dependencies，均仍`PENDING_OWNER`，本裁定不改变其状态，也不构成对它们的实质裁定 |
| D-20（低置信度MPN=PENDING+人工审核） | 身份确认流程本身已由D-20裁定为Ds Bit内部人工审核，与D-41"不允许客户提交"方向一致，不冲突 |

## 六、不变事项（效力边界重申）

本裁定**仅解决D-41当前阶段Morrishk对接范围的方向**，不构成：

1. 对D-15、D-24、D-27任一项的实质裁定或授权推定；
2. API实现、数据库迁移或生产部署授权；
3. Business API实施授权、契约冻结（CONTRACT_FROZEN仍为NO）或生产部署授权；
4. S2/B-1/`STORAGE_AUTHORIZATION`/五道Gate现状的改变；
5. 对未来其他业务场景提交客户断言的永久禁止——仅限定当前Morrishk对接范围。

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
