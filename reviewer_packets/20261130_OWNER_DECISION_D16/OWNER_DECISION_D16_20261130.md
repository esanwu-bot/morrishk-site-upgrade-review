# Owner Decision — D-16 Brand Alias 作用域

| 字段 | 内容 |
|---|---|
| Decision ID | D-16 |
| Source File / Section | `08_DECISION_REGISTER.md` §1.1早期复核新增决策（D-16…D-30）；`24_OWNER_SIGNOFF_PACKAGE.md` §2.7（`08` D-16；`01` §6.5） |
| Original Decision Text | Brand Alias 作用域 |
| Topic / Category | 安全/租户隔离；首期必需（身份） |
| Decision Options | A 仅GLOBAL；B 仅TENANT；C GLOBAL+TENANT |
| Agent Recommendation（非Owner决定） | C |
| **Owner Decision** | **OWNER_DECIDED — C（GLOBAL+TENANT并存，方向性裁定，有条件）** |
| DECISION_ID | DEC-20261130-D16 |
| 裁定时间 | 2026-11-30（对话记录） |

---

## 一、裁定内容

保留GLOBAL全局Brand Alias；保留未来TENANT私有Brand Alias的设计方向；两者并存。

## 二、裁定限制（原文转录）

1. **保留GLOBAL全局Brand Alias**；
2. **保留未来TENANT私有Brand Alias的设计方向**；
3. **TENANT实际启用依赖Tenant模型、租户隔离及ACL治理完成**——即本次裁定只确立方向，不代表Tenant模型（D-24~D-49体系）已经裁定或建立；
4. **租户私有别名不得泄露给其他租户，也不得覆盖GLOBAL别名的全局含义**；
5. **不构成**建立Tenant模型、租户级功能实现、Business API实现、契约冻结或生产部署授权；
6. **V-71～V-107仍未执行，不得标记为PASS**。

## 三、裁定性质说明

本裁定是**方向性、有条件**的裁定——确立"GLOBAL+TENANT并存"作为Brand Alias作用域的设计方向，但TENANT维度的具体实现、生效条件、与Tenant/ACL治理体系（D-24~D-49，目前全部未裁定）的衔接细节，均留待后续处理，不在本次裁定范围内。

## 四、建议登记状态

| 字段 | 值 |
|---|---|
| Owner Decision | ACCEPT_C |
| Owner Decision Rationale | 接受上述方向性裁定及全部限制 |
| Implementation Authorization | NOT_GRANTED |
| Verification | PENDING |
| Follow-up | 更新08/24签署栏及29_决策登记 |

## 五、与既有裁定的关系

| 事项 | 关系 |
|---|---|
| D-02（Brand规范化=注册表别名+更名映射） | D-16的Dependencies，已裁定，不冲突 |
| D-24~D-49（Tenant/ACL/OAuth体系） | 全部未裁定；D-16的TENANT部分实际生效依赖该体系完成，本次裁定不预设其结果 |

## 六、不变事项（效力边界重申）

本裁定**仅解决D-16一项的作用域方向**，不构成：

1. Tenant模型的建立或批准；
2. 租户级功能的实现授权；
3. Business API实施授权、契约冻结（CONTRACT_FROZEN仍为NO）或生产部署授权；
4. V-71~V-107测试向量的执行或通过认定；
5. S2/B-1/`STORAGE_AUTHORIZATION`/五道Gate现状的改变。

## 七、治理边界（重申）

| 项目 | 状态 |
|---|---|
| S2 | `NOT_ISSUED` |
| B-1 | `NOT_GRANTED` |
| `STORAGE_AUTHORIZATION` | `NOT_GRANTED` |
| 五道Gate | 全部`NO` |
| 29_登记表 Current Status | 维持`PROPOSED_NOT_APPROVED`不变 |

## 八、文件性质说明

本文件由执行方（AWS Quick）根据Owner在对话中给出的裁定原文整理存档。本文件不构成新的裁定，不改变上述裁定内容；如本文件表述与Owner原始裁定存在差异，以Owner原始裁定为准。本次对话中的Owner确认已经成立；本文件写入复核仓库后，仍需另行回填29_登记表（治理工作树独立提交）才能视为归档完成。
