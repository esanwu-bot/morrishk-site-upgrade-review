# Owner Decision Record — D-07 旧 `product_id=prod-doc` 兼容

| 项 | 值 |
|---|---|
| 文档编号 | MRH-DSBIT-SESSIONB-B1-OD-D07-001 |
| 状态 | **OWNER_DECIDED — RECORDED_FROM_CONVERSATION — NOT_REGISTERED** |
| DECISION_ID | NOT_GENERATED |
| 裁定时间 | 2026-11-29（Asia/Shanghai） |
| 依据 | `29_/OWNER_DECISION_REGISTER.md` D-07；D-05 裁定记录（commit `2a3edfb`）；D-06 裁定记录（commit `4a10d72`）；D-21（正式唯一约束适用状态，仍 `PENDING_OWNER`） |

---

## 1. 裁定内容

| 字段 | 内容 |
|---|---|
| Decision ID | D-07 |
| Original Decision Text | 旧 `product_id=prod-doc` 兼容 |
| Decision Options | A 破坏性替换；B 保留旧ID+新增product_uid+映射；C 仅视图层 |
| **Owner Decision** | **B — 保留旧 ID + 新增 product_uid + 持久化映射表（有条件）** |

### Owner Decision Rationale（原文转录）

> 本次确认正式采纳以下决策方向：
> 1. 保留既有 `product_id`，不破坏历史产物和现有客户端引用。
> 2. 新增 `product_uid`，承接 D-05 已裁定的内部 Surrogate ID 方向。
> 3. 通过持久化映射维护新旧 ID 对应关系，保证历史可追溯。
> 4. 映射冲突、身份不确定时不得静默建立正式映射。
> 5. 映射修正保留历史记录和审计轨迹。
> 6. 数据库约束、迁移策略、映射唯一性及异常处理细节，留待 D-21 和后续契约设计确定。
> 
> （原文转录自 Owner 2026-11-29 书面裁定）

---

## 2. 与 D-05、D-06、D-21 的依赖关系处理

| 已裁定（本次确定） | 未裁定（留待 D-21/后续契约设计） |
|---|---|
| 保留既有 `product_id`，不破坏历史产物和现有客户端引用 | 数据库约束、迁移策略的具体实现 |
| 新增 `product_uid`，承接 D-05 的 surrogate 方向 | 映射唯一性约束的具体设计 |
| 通过持久化映射维护新旧 ID 对应关系 | 异常处理细节 |
| 映射冲突/身份不确定时不得静默建立正式映射（承接 D-06 人工裁决原则） | — |
| 映射修正保留历史记录和审计轨迹（承接 D-06 谱系/审计原则） | — |

## 3. 效力边界

本裁定**仅解决 D-07 的架构方向**，明确排除以下事项：

1. 不代表 D-21（正式唯一约束适用状态）已裁定；
2. 不代表 29_ 其余 40 项（不含已裁定的 D-01/D-02/D-03/D-04/D-05/D-06/D-07/D-09/D-19）已裁定；
3. 不授权代码实现、建表、DDL、数据迁移或数据库写入；
4. 不改变 `STORAGE_AUTHORIZATION NOT_GRANTED`/S2 `NOT_ISSUED`/B-1 `NOT_GRANTED`/五道 Gate 现状；
5. 不构成 29_ `OWNER_DECISION_REGISTER.md` 权威登记表的正式登记——本记录是 `RECORDED_FROM_CONVERSATION`，尚未生成 `DECISION_ID`，回填 29_ 登记表需要另行操作，**且本次 Owner 明确要求不自动回填、不提交、不推送**。

## 4. 不变事项清单

1. D-01、D-02、D-03、D-04、D-05、D-06、D-07、D-09、D-19 已裁定（D-04/D-05/D-06/D-07 均为有条件裁定）；其余 40 项继续保持 `PENDING_OWNER`；
2. 29_ 权威登记表 `OWNER_DECISION_REGISTER.md` 原文件本次未被修改；本裁定记录为独立文件，是否、何时提交和回填，由 Owner 另行指示。

## 5. 后续建议（供参考，不构成裁定的一部分）

1. 本记录目前仅存在于本机磁盘，尚未提交到复核仓库；若需提交，请 Owner 另行指示；
2. 若后续决定提交并回填 29_ 登记表，建议在该表 D-07 行登记 `OWNER_DECIDED — B（保留旧ID+新增product_uid+映射，有条件）`，并生成正式 `DECISION_ID`（如 `DEC-20261129-D07`）；
3. D-07 的闭环同样依赖 D-21，与 D-06 共享同一依赖关系，建议后续统一评估 D-21 裁定后对 D-06/D-07 的影响。
