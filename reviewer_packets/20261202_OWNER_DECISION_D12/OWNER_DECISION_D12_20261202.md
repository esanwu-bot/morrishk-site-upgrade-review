# Owner Decision — D-12 未知/缺失 Brand

| 字段 | 内容 |
|---|---|
| Decision ID | D-12 |
| Source File / Section | `08_DECISION_REGISTER.md` §1决策总表；`24_OWNER_SIGNOFF_PACKAGE.md` §2.7（`08` D-12；`01` §5） |
| Original Decision Text | 未知/缺失 Brand |
| Topic / Category | 业务；首期必需（身份） |
| Decision Options | A 拒绝；B PENDING_BRAND；C 归入UNKNOWN产品 |
| Agent Recommendation（非Owner决定） | B |
| Dependencies（原文） | D-01——已裁定 |
| **Owner Decision** | **OWNER_DECIDED — B（PENDING_BRAND）** |
| DECISION_ID | DEC-20261202-D12 |
| 裁定时间 | 2026-12-02（对话记录） |

---

## 一、裁定内容

当PDF未能解析出Brand，或解析出的Brand无法通过权威Brand注册表及已批准别名映射确认时，将记录标记为`PENDING_BRAND`，进入待确认流程。

## 二、裁定边界（原文转录）

1. 系统保留原始输入、文档处理记录及相关证据，不因Brand缺失直接丢弃记录；
2. 不得自动创建或确认Brand，不得将记录归入统一的UNKNOWN产品；
3. Brand未确认前，不生成正式产品UID/PBK1，不建立正式产品身份关联；
4. 经授权人工确认Brand后，再按照既有产品身份规则继续处理；
5. `PENDING_BRAND`与MPN的`PENDING`分别表达Brand和MPN的待确认状态，不得相互替代；
6. 本决策仅确定未知/缺失Brand的业务处理原则，不构成待确认队列开发、数据库修改或API实施授权。

## 三、裁定性质说明

本裁定延续项目已反复确立的"信息不足先挂起、不丢弃、人工确认后转正式身份"机制，与D-20（低置信度MPN=PENDING+人工审核）、D-22（独立待确认队列，不生成正式uid/pbk1）方向一致，但本裁定特别强调`PENDING_BRAND`与MPN的`PENDING`是两个独立维度的待确认状态，不得混用替代。

## 四、与既有裁定的关系

| 事项 | 关系 |
|---|---|
| D-01（Brand权威来源=注册表+别名+证据） | D-12原Dependencies，已裁定，不冲突 |
| D-20（低置信度MPN=PENDING+人工审核） | 机制方向一致，但本裁定明确两个维度的PENDING不可相互替代 |
| D-22（独立待确认队列，不生成正式uid/pbk1） | 本裁定"Brand未确认前不生成正式产品UID/PBK1"与D-22机制一致 |

## 五、不变事项（效力边界重申）

本裁定**仅解决D-12未知/缺失Brand的业务处理原则方向**，不构成：

1. 待确认队列的具体技术设计或开发授权；
2. 数据库修改授权；
3. API实施授权；
4. Business API实施授权、契约冻结（CONTRACT_FROZEN仍为NO）或生产部署授权；
5. S2/B-1/`STORAGE_AUTHORIZATION`/五道Gate现状的改变；
6. `PRODUCT_READ_API_IMPLEMENTATION`状态的改变——仍为`NOT_AUTHORIZED`。

## 六、治理边界（重申）

| 项目 | 状态 |
|---|---|
| S2 | `NOT_ISSUED` |
| B-1 | `NOT_GRANTED` |
| `STORAGE_AUTHORIZATION` | `NOT_GRANTED` |
| 五道Gate | 全部`NO` |
| `PRODUCT_READ_API_IMPLEMENTATION` | `NOT_AUTHORIZED` |
| 29_登记表 Current Status | 维持`PROPOSED_NOT_APPROVED`不变 |

## 七、文件性质说明

本文件由执行方（AWS Quick）根据Owner在对话中给出的裁定原文整理存档。本文件不构成新的裁定，不改变上述裁定内容；如本文件表述与Owner原始裁定存在差异，以Owner原始裁定为准。本次对话中的Owner决定已经成立；登记文件回填和提交尚未确认完成，需另行回填29_登记表（治理工作树独立提交）。
