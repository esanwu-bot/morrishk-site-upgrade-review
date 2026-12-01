# Owner Decision — D-11 多文档/多版本关系

| 字段 | 内容 |
|---|---|
| Decision ID | D-11 |
| Source File / Section | `08_DECISION_REGISTER.md` §1决策总表；`24_OWNER_SIGNOFF_PACKAGE.md` §2.7（`08` D-11；`03` §6） |
| Original Decision Text | 多文档/多版本关系 |
| Topic / Category | 业务；首期必需（产品） |
| Decision Options | A 一产品一文档；B 产品多文档+版本关系；C 每版本独立产品 |
| Agent Recommendation（非Owner决定） | B |
| Dependencies（原文） | D-05——已裁定 |
| **Owner Decision** | **OWNER_DECIDED — B（产品多文档+版本关系）** |
| DECISION_ID | DEC-20261202-D11 |
| 裁定时间 | 2026-12-02（对话记录） |

---

## 一、裁定内容

一个产品业务身份可以关联多份文档。每份文档保留独立的`document_id`，但`document_id`不代表产品身份，也不得作为正式产品身份的替代键。

## 二、裁定边界（原文转录）

1. 一个产品业务身份可以关联多份文档；
2. 每份文档保留独立的`document_id`，但`document_id`不代表产品身份，也不得作为正式产品身份的替代键；
3. 产品业务身份沿用既有身份规则；
4. 文档版本与解析版本分别管理；只有存在可靠版本依据时，才建立明确的文档版本先后关系；
5. 版本信息缺失或冲突时，不自动推断版本顺序或覆盖已有文档；
6. 文档新增、替换或版本变化，不自动创建新的产品身份；
7. 本决策仅确定多文档与版本关系的业务原则，不构成数据库结构、版本排序算法或API的实施授权。

## 三、裁定性质说明

本裁定厘清了三个此前混淆的概念：①`document_id`（文档处理对象标识，与P0-2 FAIL根源相关——此前`product_id = prod-{document_id}`导致同一MPN两份PDF得到不同product_id）；②`(mpn_norm, brand_norm)`（产品业务身份，已由D-01/D-02/D-03/D-05裁定）；③文档版本/解析版本（文档内容本身的版本迭代，与产品身份变更是两件事）。本裁定明确三者不可混淆，`document_id`不得替代产品身份。

## 四、与既有裁定的关系

| 事项 | 关系 |
|---|---|
| D-01/D-02/D-03（Brand/MPN身份规则） | 本裁定"产品业务身份沿用既有身份规则"直接引用 |
| D-05（全局ID=注册表surrogate+自然键） | D-11原Dependencies，已裁定，不冲突 |
| D-21（唯一约束仅CONFIRMED+ACTIVE） | 本裁定"文档新增/替换/版本变化不自动创建新产品身份"与D-21的全局唯一身份原则一致，避免了选项C（每版本独立产品）与D-21的潜在冲突 |

## 五、不变事项（效力边界重申）

本裁定**仅解决D-11多文档/多版本关系的业务原则方向**，不构成：

1. 数据库结构（如document-product关联表）的实施授权；
2. 版本排序算法的具体技术设计；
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
