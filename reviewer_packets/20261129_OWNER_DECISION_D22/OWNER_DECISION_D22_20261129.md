# Owner Decision Record — D-22 PENDING_* 键隔离

| 项 | 值 |
|---|---|
| 文档编号 | MRH-DSBIT-SESSIONB-B1-OD-D22-001 |
| 状态 | **OWNER_DECIDED — RECORDED_FROM_CONVERSATION — NOT_REGISTERED** |
| DECISION_ID | NOT_GENERATED |
| 裁定时间 | 2026-11-29（Asia/Shanghai） |
| 依据 | `29_/OWNER_DECISION_REGISTER.md` D-22；D-05 裁定记录（commit `2a3edfb`）；D-21 裁定记录（commit `e6d557b`） |

---

## 1. 裁定内容

| 字段 | 内容 |
|---|---|
| Decision ID | D-22 |
| Original Decision Text | PENDING_* 键隔离 |
| Decision Options | A 主表占键；B 独立待确认队列 |
| **Owner Decision** | **B — 独立待确认队列** |

### Owner Decision Rationale（原文转录）

> 正式确认的决策方向：
> 1. `PENDING_*` 记录独立于正式产品身份主表存储。
> 2. 待确认阶段不生成正式 `product_uid` 或 `pbk1`。
> 3. 候选记录保留独立记录标识、来源证据及审核历史。
> 4. 候选通过确认流程后，重新执行 D-21 的正式唯一性检查，再进入正式身份主表。
> 5. 如果存在正式身份冲突，进入受控裁决，不得静默合并或覆盖。
> 6. 队列结构、迁移、事务、并发和失败恢复机制留待后续契约及验证确定。
> 
> （原文转录自 Owner 2026-11-29 书面裁定）

---

## 2. 与 D-05、D-21 的关系及对 D-04/D-06/D-07 的影响

| 关系 | 说明 |
|---|---|
| 承接 D-05（注册表 surrogate+自然键） | 独立待确认队列不生成正式 `product_uid`/`pbk1`，与 D-05 "surrogate 不得基于未确认信息签发"的原则一致 |
| 承接 D-21（仅 CONFIRMED+ACTIVE 占唯一键） | 候选通过确认流程后须重新执行 D-21 的正式唯一性检查，两者形成完整的"候选隔离→确认时检查"流程闭环 |
| 对 D-04/D-06/D-07 | 身份治理原则可据此继续闭环复核，**但不得据此推定 D-07 的旧 ID 映射细节已经解决**——队列结构、迁移、事务、并发、失败恢复机制仍留待后续契约确定 |

## 3. 效力边界

本裁定**仅解决 D-22 的存储结构方向**，明确排除以下事项：

1. 不预设队列结构、迁移、事务、并发、失败恢复机制的具体设计；
2. 不代表 D-07 旧 ID 映射细节已解决；
3. 不代表 29_ 其余 38 项（不含已裁定的 D-01~D-07、D-09、D-19、D-21、D-22）已裁定；
4. 不授权代码实现、建表、DDL、数据迁移或数据库写入；
5. 不改变 S2 `NOT_ISSUED`/B-1 `NOT_GRANTED`/`STORAGE_AUTHORIZATION NOT_GRANTED`/五道 Gate 现状；
6. 不构成 29_ `OWNER_DECISION_REGISTER.md` 权威登记表的正式登记——本记录是 `RECORDED_FROM_CONVERSATION`，尚未生成 `DECISION_ID`，回填 29_ 登记表需要另行操作，**且本次 Owner 明确要求不自动回填、不提交、不推送**。

## 4. 不变事项清单

1. D-01~D-07、D-09、D-19、D-21、D-22 已裁定；其余 38 项继续保持 `PENDING_OWNER`；
2. 29_ 权威登记表 `OWNER_DECISION_REGISTER.md` 原文件本次未被修改；本裁定记录为独立文件，是否、何时提交和回填，由 Owner 另行指示。

## 5. 后续建议（供参考，不构成裁定的一部分）

1. 本记录目前仅存在于本机磁盘，尚未提交到复核仓库；若需提交，请 Owner 另行指示；
2. 若后续决定提交并回填 29_ 登记表，建议在该表 D-22 行登记 `OWNER_DECIDED — B（独立待确认队列）`，并生成正式 `DECISION_ID`（如 `DEC-20261129-D22`）；
3. 按既定路线，下一项为 D-08（API 暴露 `pbk1_`/`product_uid`），该项依赖 D-07（部分闭环）。
