# Owner Decision — D-15 审计与审批角色（当前Morrishk首期简化审计方案）

| 字段 | 内容 |
|---|---|
| Decision ID | D-15 |
| Source File / Section | `08_DECISION_REGISTER.md` §1决策总表；`24_OWNER_SIGNOFF_PACKAGE.md` §2.7（`08` D-15；`08` §1.4） |
| Original Decision Text | 审计与审批角色 |
| Topic / Category | 安全/治理；首期必需（治理） |
| Decision Options | A 执行者自审；B 执行/批准分离+审计；C 无审批 |
| Dependencies（原文） | D-05、D-06——均已裁定 |
| **Owner Decision** | **OWNER_DECIDED — 确认当前Morrishk首期简化审计方案（范围限定，非完整审批角色矩阵裁定）** |
| DECISION_ID | DEC-20261202-D15 |
| 裁定时间 | 2026-12-02（对话记录） |

---

## 一、裁定内容

确认当前Morrishk首期只读对接采用`MORRISHK_DSBIT_MIN_INTEGRATION_SCOPE_v2`（复核仓库commit `e399950`）§4所定义的简化审计方案。

## 二、裁定边界（原文转录）

1. 确认当前Morrishk首期只读对接采用Scope v2 §4所定义的简化审计方案；
2. 审计记录由Ds Bit侧负责存储，覆盖调用方与时间、Endpoint、受控请求参数、结果摘要、客户端IP/网络来源，并使用Correlation ID进行关联追踪；
3. 审计记录不得包含client_secret、Token或完整Evidence；
4. 当前阶段采用12个月保留期限，期满后按适用政策删除或归档；
5. 本决定仅确认当前Morrishk首期对接的审计范围，不批准完整审批角色矩阵，不构成审计功能的开发、部署、删除或归档实施授权；
6. D-15其余完整角色及审批治理设计继续保持OPEN，后续按实际业务需要另行审议。

## 三、裁定性质说明

本裁定属于"可确认式裁定"——其内容直接沿用`MORRISHK_DSBIT_MIN_INTEGRATION_SCOPE_v2`§4已有的审计方案答复（Ds Bit侧存储、12个月保留、四项审计字段、client_secret/Token/完整Evidence不记录等），本次裁定是将该既有方案正式确认为D-15在"当前Morrishk首期"范围内的书面裁定，**不是对D-15完整审批角色矩阵的裁定**，也不是新的设计工作。

## 四、建议登记字段

| 字段 | 值 |
|---|---|
| Owner Decision | 确认（当前Morrishk首期简化审计方案） |
| Implementation Authorization | NOT_GRANTED |
| Verification | PENDING |

**说明**：本文件沿用29_登记表既有口径——`Current Status`字段表示规范/架构批准口径，本次裁定不改变`Current Status`，回填时维持`PROPOSED_NOT_APPROVED`不变。

## 五、与Scope v2及既有裁定的关系

| 事项 | 关系 |
|---|---|
| `MORRISHK_DSBIT_MIN_INTEGRATION_SCOPE_v2`（commit `e399950`）§4 | 本裁定直接确认§4已有的审计方案答复，范围限定为Morrishk首期对接 |
| D-05（全局ID=注册表surrogate+自然键） | D-15原Dependencies之一，已裁定，不冲突 |
| D-06（合并/拆分/冲突=人工裁决+谱系+审计） | D-15原Dependencies之一，已裁定，不冲突 |
| `20261202_D24_D49_OPEN_27_CLASSIFICATION`（commit `4711801`） | 该分析材料已将D-15标注为"可确认式裁定（范围限定为简化方案确认，非完整矩阵）"，本裁定与该建议一致 |

## 六、不变事项（效力边界重申）

本裁定**仅解决D-15当前Morrishk首期审计范围的确认**，不构成：

1. 完整审批角色矩阵的裁定或授权推定——该部分继续保持OPEN；
2. 审计功能的开发、部署、删除或归档实施授权；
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

本文件由执行方（AWS Quick）根据Owner在对话中给出的裁定原文整理存档。本文件不构成新的裁定，不改变上述裁定内容；如本文件表述与Owner原始裁定存在差异，以Owner原始裁定为准。本次对话中的Owner决定已经成立；登记文件回填和提交尚未确认完成，需另行回填29_登记表（治理工作树独立提交）。
