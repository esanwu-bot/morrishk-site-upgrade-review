# Owner Decision Record — D-08 API 暴露 `pbk1_`/`product_uid`

| 项 | 值 |
|---|---|
| 文档编号 | MRH-DSBIT-SESSIONB-B1-OD-D08-001 |
| 状态 | **OWNER_DECIDED — RECORDED_FROM_CONVERSATION — NOT_REGISTERED** |
| DECISION_ID | NOT_GENERATED |
| 裁定时间 | 2026-11-29（Asia/Shanghai） |
| 依据 | `29_/OWNER_DECISION_REGISTER.md` D-08；D-07 裁定记录（commit `ba22e78`，部分闭环）；D-22 裁定记录（本机未提交，独立待确认队列） |

---

## 1. 裁定内容

| 字段 | 内容 |
|---|---|
| Decision ID | D-08 |
| Original Decision Text | API 暴露 `pbk1_`/`product_uid` |
| Decision Options | A 仅 pbk1；B 仅 uid；C 双字段（uid 主、pbk 兼容） |
| **Owner Decision** | **C — 双字段（uid 主、pbk 兼容）** |

### Owner Decision Rationale（原文转录）

> 选择 C：API 同时暴露稳定产品标识 `uid`（对应 `product_uid`）和业务自然键 `pbk1`。`uid` 作为主要产品资源标识，保持稳定，不随业务自然键纠错或变更而改变；`pbk1` 作为业务身份及查询兼容字段，不替代 `uid` 的资源标识职责。PENDING_* 候选记录不生成正式 `uid`/`pbk1`。旧 `product_id` 的历史兼容和映射解析独立遵循 D-07，不能由本决策推定其映射细节已经闭环。具体 API DTO、字段路径、请求响应语义及 75 矩阵须在 Contract Freeze 前完成评审。本裁定仅确认 API 标识暴露方向，不构成 Business API 实现授权。
> 
> （原文转录自 Owner 2026-11-29 书面裁定）

---

## 2. 与 D-05、D-07、D-21、D-22 的关系

| 关系 | 说明 |
|---|---|
| 承接 D-05（surrogate+自然键） | `uid` 对应 D-05 裁定的 surrogate，`pbk1` 对应业务自然键，职责分离在 API 层面延续 |
| 承接 D-07（旧ID+product_uid+映射，部分闭环） | 旧 `product_id` 的历史兼容和映射解析独立遵循 D-07；**不得由本决策推定 D-07 映射细节已闭环** |
| 承接 D-22（独立待确认队列） | PENDING_* 候选记录不生成正式 `uid`/`pbk1`，与 D-22 "待确认阶段不生成正式标识"的原则一致 |
| 承接 D-21（仅CONFIRMED+ACTIVE占唯一键） | 只有通过正式唯一性检查的身份才能暴露稳定的 `uid`/`pbk1` |

## 3. 效力边界

本裁定**仅确认 API 标识暴露方向**，明确排除以下事项：

1. 不构成 Business API 实现授权；
2. 不构成 Contract Freeze——具体 API DTO、字段路径、请求响应语义及 75 矩阵须在 Contract Freeze 前完成评审（`CONTRACT_FROZEN=NO` 不变）；
3. 不代表 D-07 旧 ID 映射细节已经闭环；
4. 不代表 29_ 其余 37 项（不含已裁定的 D-01~D-09、D-19、D-21、D-22）已裁定；
5. 不授权代码实现、建表、DDL、数据迁移或数据库写入；
6. 不改变 S2 `NOT_ISSUED`/B-1 `NOT_GRANTED`/`STORAGE_AUTHORIZATION NOT_GRANTED`/五道 Gate 现状；
7. 不构成 29_ `OWNER_DECISION_REGISTER.md` 权威登记表的正式登记——本记录是 `RECORDED_FROM_CONVERSATION`，尚未生成 `DECISION_ID`。

## 4. 不变事项清单

1. D-01~D-09、D-19、D-21、D-22 已裁定（D-22 本机未提交）；其余 37 项继续保持 `PENDING_OWNER`；
2. 29_ 权威登记表 `OWNER_DECISION_REGISTER.md` 原文件本次未被修改；本裁定记录为独立文件，与权威登记表的正式回填是两件事。

## 5. 后续建议（供参考，不构成裁定的一部分）

1. 若需正式回填，建议在 29_ 登记表 D-08 行登记 `OWNER_DECIDED — C（双字段，uid主pbk兼容）`，并生成正式 `DECISION_ID`（如 `DEC-20261129-D08`）；
2. 按既定路线，下一步是"回看 D-04 至 D-07 的闭环条件，特别检查 D-07 尚未解决的旧 ID 映射细节"，随后进行 S2 申请可行性评估。
