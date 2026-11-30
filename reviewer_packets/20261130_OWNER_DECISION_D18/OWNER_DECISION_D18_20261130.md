# Owner Decision — D-18 Brand/MPN Alias 是否共用注册表

| 字段 | 内容 |
|---|---|
| Decision ID | D-18 |
| Source File / Section | `08_DECISION_REGISTER.md` §1.1早期复核新增决策（D-16…D-30）；`24_OWNER_SIGNOFF_PACKAGE.md` §2.7（`08` D-18；`01` §6.5、`02` §4.4） |
| Original Decision Text | Brand/MPN Alias 是否共用注册表 |
| Topic / Category | 技术；首期必需（身份） |
| Decision Options | A 共用；B 独立注册表 |
| Agent Recommendation（非Owner决定） | B |
| **Owner Decision** | **OWNER_DECIDED — B（Brand/MPN Alias使用独立注册表）** |
| DECISION_ID | DEC-20261130-D18 |
| 裁定时间 | 2026-11-30（对话记录） |

---

## 一、裁定内容

Brand Alias 与 MPN Alias 分别维护独立注册表，不共用同一张表。

## 二、裁定边界（原文转录）

1. Brand Alias与MPN Alias分别维护独立注册表，避免身份命名空间和治理规则混用；
2. Brand Alias遵循D-16的作用域规则及D-17的冲突人工裁决、历史名称和有效期规则；
3. MPN Alias遵循D-03已裁定的单一全局归一化规则；
4. 两者可以复用通用审计及治理机制，但不合并身份语义；
5. 本决定不授权数据库迁移、表结构实现、约束创建或生产数据写入。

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
| D-02（Brand规范化） | D-18的Dependencies之一，已裁定，不冲突 |
| D-03（MPN归一化=单一全局规则） | D-18的Dependencies之一，已裁定；本裁定第3条明确MPN Alias遵循D-03规则 |
| D-16（Brand Alias作用域） | 本裁定第2条明确Brand Alias遵循D-16的作用域规则 |
| D-17（Brand Alias冲突/历史名） | 本裁定第2条明确Brand Alias遵循D-17的冲突裁决/历史名/有效期规则 |

## 五、不变事项（效力边界重申）

本裁定**仅解决D-18一项的注册表拆分方向**，不构成：

1. 数据库迁移、表结构实现、约束创建或生产数据写入的授权；
2. 通用审计/治理机制的具体技术设计；
3. Business API实施授权、契约冻结（CONTRACT_FROZEN仍为NO）或生产部署授权；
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
