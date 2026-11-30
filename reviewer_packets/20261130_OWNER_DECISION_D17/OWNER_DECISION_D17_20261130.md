# Owner Decision — D-17 Brand Alias 冲突/历史名

| 字段 | 内容 |
|---|---|
| Decision ID | D-17 |
| Source File / Section | `08_DECISION_REGISTER.md` §1.1早期复核新增决策（D-16…D-30）；`24_OWNER_SIGNOFF_PACKAGE.md` §2.7（`08` D-17；`01` §6.5.1） |
| Original Decision Text | Brand Alias 冲突/历史名 |
| Topic / Category | 业务；首期必需（身份） |
| Decision Options | A 后写覆盖；B 冲突挂起+人工+有效期；C 取最高频 |
| Agent Recommendation（非Owner决定） | B |
| **Owner Decision** | **OWNER_DECIDED — B（冲突挂起+人工裁决+有效期，保留历史名）** |
| DECISION_ID | DEC-20261130-D17 |
| 裁定时间 | 2026-11-30（对话记录） |

---

## 一、裁定内容

Brand Alias发生冲突时，不自动覆盖既有映射，进入待裁决状态，由授权人员依据证据人工裁决；保留历史别名、有效期及变更记录。

## 二、裁定边界（原文转录）

1. Brand Alias冲突时进入待裁决状态，不自动覆盖既有映射；
2. 由授权人员依据证据人工裁决；
3. 保留历史别名、有效期及变更记录；
4. 明确GLOBAL/TENANT作用域；租户私有别名不得自动扩散为全局别名；
5. 未裁决的冲突不得作为自动确认Brand身份的依据；
6. 不构成实现、生产数据写入或Tenant功能启用授权。

## 三、建议登记字段

| 字段 | 值 |
|---|---|
| Owner Decision | ACCEPT_B |
| Implementation Authorization | NOT_GRANTED |
| Verification | PENDING |

**说明**：本文件沿用29_登记表既有口径——`Current Status`字段表示规范/架构批准口径（独立于Owner裁定维度），本次裁定不改变`Current Status`，回填时维持`PROPOSED_NOT_APPROVED`不变，仅填写`Owner Decision`字段。

## 四、与既有裁定的关系

| 事项 | 关系 |
|---|---|
| D-02（Brand规范化） | D-17的Dependencies之一，已裁定，不冲突 |
| D-16（Brand Alias作用域=GLOBAL+TENANT，有条件） | D-17的Dependencies之一，已裁定；本裁定第4条进一步明确"租户私有别名不得自动扩散为全局别名"，与D-16的限制一致 |

## 五、不变事项（效力边界重申）

本裁定**仅解决D-17一项的冲突处理与历史名保留规则方向**，不构成：

1. 具体人工裁决流程、授权人员资格、证据标准的技术设计；
2. Business API实施授权、契约冻结（CONTRACT_FROZEN仍为NO）或生产部署授权；
3. Tenant功能启用授权（与D-16一致，TENANT维度仍依赖Tenant模型完成）；
4. S2/B-1/`STORAGE_AUTHORIZATION`/五道Gate现状的改变。

## 六、治理边界（重申）

| 项目 | 状态 |
|---|---|
| S2 | `NOT_ISSUED` |
| B-1 | `NOT_GRANTED` |
| `STORAGE_AUTHORIZATION` | `NOT_GRANTED` |
| 五道Gate | 全部`NO` |
| 29_登记表 Current Status | 维持`PROPOSED_NOT_APPROVED`不变 |

## 七、文件性质说明

本文件由执行方（AWS Quick）根据Owner在对话中给出的裁定原文整理存档。本文件不构成新的裁定，不改变上述裁定内容；如本文件表述与Owner原始裁定存在差异，以Owner原始裁定为准。本次对话中的Owner决定已经成立；登记文件回填和提交尚未确认完成，需另行回填29_登记表（治理工作树独立提交）。
