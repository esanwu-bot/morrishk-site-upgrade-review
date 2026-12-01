# Owner Decision — D-28 404/403 存在性泄露策略

| 字段 | 内容 |
|---|---|
| Decision ID | D-28 |
| Source File / Section | `08_DECISION_REGISTER.md` §1.1早期复核新增决策（D-16…D-30）；`24_OWNER_SIGNOFF_PACKAGE.md` §2.7（`08` D-28；`06` §8.7） |
| Original Decision Text | 404/403 存在性泄露策略 |
| Topic / Category | 安全；首期必需（API） |
| Decision Options | A 一律404；B 一律403；C 按可见性分级 |
| Agent Recommendation（非Owner决定） | C（需安全评审） |
| Dependencies（原文） | D-24、D-34——**均未裁定** |
| **Owner Decision** | **OWNER_DECIDED — B（一律403，阶段性简化，不依赖D-24/D-34）** |
| DECISION_ID | DEC-20261201-D28 |
| 裁定时间 | 2026-12-01（对话记录） |

---

## 一、裁定内容

当前单租户对接阶段，Morrishk调用`product.read`/`evidence.read`时，无权限、资源不存在、越权访问等情形统一返回403（资源可能存在但无权限），不区分404/403以防止枚举探测。

## 二、裁定边界

1. 本裁定**不依赖**D-24（全局产品跨租户共享）、D-34（Resource Access Policy与allow/deny语义）——这两项均未裁定，本裁定刻意绕开该依赖，采用阶段性简化方案；
2. "一律403"是当前单租户、两个只读scope（product.read/evidence.read）场景下的简化选择，**不代表否定Agent原推荐的C（按可见性分级）方向**——完整的可见性分级逻辑留待D-24/D-34正式裁定后重新评估；
3. 本裁定仅适用于Morrishk↔Ds Bit最小对接场景（见`20261201_MORRISHK_DSBIT_MIN_INTEGRATION_SCOPE_v2`），不代表Business API全局错误处理策略已最终确定；
4. 本决定不构成API实现授权、契约冻结（CONTRACT_FROZEN仍为NO）或生产部署授权。

## 三、建议登记字段

| 字段 | 值 |
|---|---|
| Owner Decision | ACCEPT_B |
| Implementation Authorization | NOT_GRANTED |
| Verification | PENDING |

**说明**：本文件沿用29_登记表既有口径——`Current Status`字段表示规范/架构批准口径，本次裁定不改变`Current Status`，回填时维持`PROPOSED_NOT_APPROVED`不变。

## 四、与Scope v2的关系

本裁定直接对应 `MORRISHK_DSBIT_MIN_INTEGRATION_SCOPE_v2_20261201.md`（commit `e399950`）§7.1"必须裁定"清单中的D-28项，解决了该文件指出的"§2特别注意（不得伪装PENDING为CONFIRMED）无法落地为具体API行为"的缺口——现在有了明确的错误响应策略（一律403）。

## 五、与既有裁定的关系

| 事项 | 关系 |
|---|---|
| D-24（全局产品跨租户共享） | D-28原Dependencies之一，仍`PENDING_OWNER`；本裁定刻意不依赖其结果 |
| D-34（Resource Access Policy） | 同上，仍`PENDING_OWNER`；本裁定刻意不依赖其结果 |

## 六、治理边界（重申）

| 项目 | 状态 |
|---|---|
| S2 | `NOT_ISSUED` |
| B-1 | `NOT_GRANTED` |
| `STORAGE_AUTHORIZATION` | `NOT_GRANTED` |
| 五道Gate | 全部`NO` |
| 29_登记表 Current Status | 维持`PROPOSED_NOT_APPROVED`不变 |

## 七、文件性质说明

本文件由执行方（AWS Quick）根据Owner在对话中给出的裁定原文整理存档。本文件不构成新的裁定，不改变上述裁定内容；如本文件表述与Owner原始裁定存在差异，以Owner原始裁定为准。
