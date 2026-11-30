# Owner Decision — D-23 合并/拆分/normalizer 历史键

| 字段 | 内容 |
|---|---|
| Decision ID | D-23 |
| Source File / Section | `08_DECISION_REGISTER.md` §1.1早期复核新增决策（D-16…D-30）；`24_OWNER_SIGNOFF_PACKAGE.md` §2.7（`08` D-23；`04` §5） |
| Original Decision Text | 合并/拆分/normalizer 历史键 |
| Topic / Category | 数据迁移；首期必需（兼容） |
| Decision Options | A 删除旧键；B 复用旧键；C alias+谱系保留 |
| Agent Recommendation（非Owner决定） | C |
| **Owner Decision** | **OWNER_DECIDED — C（alias+谱系保留）** |
| DECISION_ID | DEC-20261130-D23 |
| 裁定时间 | 2026-11-30（对话记录） |

---

## 一、裁定内容

合并/拆分或normalizer规则升版产生的历史键，不删除、不复用于其他身份，转为alias保留并保留谱系记录。

## 二、裁定边界

1. 历史键（合并/拆分产生的旧键，或normalizer规则升版前的旧归一化结果）转为alias保留，不物理删除；
2. 历史键不得复用于其他身份，避免错并风险；
3. 保留谱系记录，可追溯历史键与当前正式身份之间的关联路径；
4. 本裁定方向与D-06（合并/拆分/冲突=人工裁决+谱系+审计）、D-07补充裁定（旧ID映射治理：单值解析/多对一合并/拆分保留谱系/AMBIGUOUS保护/人工纠错）的既定原则一致，不产生新的矛盾规则；
5. 存储/查询复杂度由此产生的具体技术方案本次不裁定，留待后续设计；
6. 本决定不构成实现、数据库迁移、表结构创建或生产数据写入的授权。

## 三、建议登记字段

| 字段 | 值 |
|---|---|
| Owner Decision | ACCEPT_C |
| Implementation Authorization | NOT_GRANTED |
| Verification | PENDING |

**说明**：本文件沿用29_登记表既有口径——`Current Status`字段表示规范/架构批准口径（独立于Owner裁定维度），本次裁定不改变`Current Status`，回填时维持`PROPOSED_NOT_APPROVED`不变，仅填写`Owner Decision`字段。

## 四、与既有裁定的关系

| 事项 | 关系 |
|---|---|
| D-05（全局ID=注册表surrogate+自然键） | D-23的Dependencies之一，已裁定，不冲突 |
| D-06（合并/拆分/冲突=人工裁决+谱系+审计） | D-23的Dependencies之一，已裁定；本裁定延续其"谱系保留"原则 |
| D-07补充裁定（旧ID映射治理规则） | 方向一致：单值解析/多对一合并/拆分保留谱系/AMBIGUOUS保护/人工纠错，均与本裁定"alias+谱系保留"方向吻合，不冲突 |

## 五、不变事项（效力边界重申）

本裁定**仅解决D-23一项的历史键处理方向**，不构成：

1. alias存储结构、谱系记录表设计、查询复杂度优化方案的具体技术设计；
2. Business API实施授权、契约冻结（CONTRACT_FROZEN仍为NO，本项标注"是/待契约评审"）或生产部署授权；
3. 数据库迁移、表结构创建或生产数据写入的授权；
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
