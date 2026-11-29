# Owner Decision Record — D-02 Brand 规范化/别名/合并/更名

| 项 | 值 |
|---|---|
| 文档编号 | MRH-DSBIT-SESSIONB-B1-OD-D02-001 |
| 状态 | **OWNER_DECIDED — RECORDED_FROM_CONVERSATION — NOT_REGISTERED** |
| DECISION_ID | NOT_GENERATED |
| 裁定时间 | 2026-11-29（Asia/Shanghai） |
| 依据 | `29_/OWNER_DECISION_REGISTER.md` D-02（§105-125 行）；裁定请求材料 `reviewer_packets/20261129_OWNER_DECISION_REQUEST_D01_D02_D03/OWNER_DECISION_REQUEST_D01_D02_D03_20261129.md`（commit `3706b30`）；D-01 裁定记录（commit `47bc6f9`） |

---

## 1. 裁定内容

| 字段 | 内容 |
|---|---|
| Decision ID | D-02 |
| Original Decision Text | Brand 规范化/别名/合并/更名 |
| Decision Options | A 简单大写去空格；B 注册表别名+更名映射；C 全人工 |
| **Owner Decision** | **B — 注册表别名 + 更名映射** |

### Owner Decision Rationale（原文转录）

> 本次 Owner 决策范围：
> - 采用 Brand 注册表别名及更名映射机制。
> - 已批准的别名映射可以用于自动归一。
> - 新别名、映射冲突及证据不足的情况进入人工审核。
> - 保留历史名称及映射依据，不因更名覆盖历史记录。
> - 禁止仅凭字符串相似度自动合并不同 Brand。

---

## 2. 对既有设计草案的约束落实

Owner 的五条决策范围，对照 Phase 1 设计草案 1（`PHASE1_DESIGN_01_BUSINESS_KEY_GLOBAL_ID.md`）的 `ProductIdentity` 模型与草案 2（`PHASE1_DESIGN_02_PRODUCT_MASTER_LIFECYCLE.md`）的 `ProductAlias` 实体逐项映射：

| Owner 决策范围 | 对 `brand_norm`/`ProductAlias` 实现的约束 |
|---|---|
| 1. 采用注册表别名+更名映射机制 | `brand_norm` 的计算必须经过注册表别名查找这一步，不能是纯字符串算法（如仅 casefold/NFKC）单独得出最终结果 |
| 2. 已批准别名映射可用于自动归一 | 仅"已批准"状态的别名记录可以被归一化函数自动引用；未批准的别名候选不得被自动采用 |
| 3. 新别名/冲突/证据不足进入人工审核 | 归一化函数遇到未登记别名、或别名映射存在冲突、或证据不足时，必须将结果标记为需人工审核（这与 D-01 裁定的"未登记/证据不足/冲突保持未验证"原则一致），不得自行猜测或跳过 |
| 4. 保留历史名称及映射依据，不因更名覆盖历史记录 | `ProductAlias`/别名表的设计须为 append-only 或等效的历史保留机制；更名操作新增映射记录，不得删除或覆盖旧名称的历史映射 |
| 5. 禁止仅凭字符串相似度自动合并不同 Brand | 任何别名/合并逻辑不得设计为"相似度阈值超过某值即自动判定同一品牌"；相似度计算（如有）至多作为人工审核的辅助排序依据，不能替代注册表登记依据 |

与 D-01 裁定（commit `47bc6f9`）的承接关系：D-01 已确立"别名映射须可追溯，禁止仅凭字符串相似度自动合并"的原则；D-02 本次裁定（选 B）在此基础上进一步明确了"已批准别名可自动归一，新别名/冲突/证据不足须人工审核"的具体操作边界，两次裁定方向一致，不存在冲突。

---

## 3. 效力边界

本裁定**仅解决 D-02 的业务方向**，明确排除以下事项：

1. 不代表 D-03（MPN 归一化规则）已裁定——D-03 仍按既定顺序排在 D-02 之后，等待 D-02 正式记录完成后再推进；
2. 不授权任何代码实施；
3. 不授权任何数据库表创建、迁移或数据写入；
4. 不改变 S2 有限实施授权现状（`NOT_ISSUED`）；
5. 不改变 B-1 执行授权现状（`NOT_GRANTED`）；
6. 不改变五道 Gate（`ARCHITECTURE_APPROVED`/`CONTRACT_FROZEN`/`P0_2_CLOSED`/`BUSINESS_API_IMPLEMENTATION_AUTHORIZED`/`PRODUCTION_READY`）现状，继续全部 `NO`；
7. 不构成 29_ `OWNER_DECISION_REGISTER.md` 权威登记表的正式登记——本记录是 `RECORDED_FROM_CONVERSATION`，尚未生成 `DECISION_ID`，回填 29_ 登记表需要另行操作（见 §4）；
8. "正式决策记录及规范效力"（Owner 原话）仍需按既定流程完成，本文件本身不自动构成该流程的终点。

## 4. 不变事项清单

1. D-01、D-02 已裁定；D-03 及其余 47 项 29_ 登记项继续保持 `PENDING_OWNER`；
2. Phase 1 设计草案 1-5、Phase 0 盘点、既有 B5 冻结记录（commit `f469e1d`）均不受本裁定影响，不需要因本裁定重新修订；
3. 29_ 权威登记表 `OWNER_DECISION_REGISTER.md` 原文件本次未被修改；本裁定记录为独立文件，与权威登记表的正式回填是两件事；
4. 裁定顺序维持 Owner 既定安排：D-01、D-02 已裁定，下一项为 D-03，不提前处理。

## 5. 后续建议（供参考，不构成裁定的一部分）

1. 若需将本裁定正式回填进 29_ `OWNER_DECISION_REGISTER.md`，建议在该表 D-02 行的 `Owner Decision`/`Owner Decision Rationale`/`Follow-up Action` 字段中登记，并生成正式 `DECISION_ID`；该操作由 Owner 决定是否、何时进行，执行方不自行修改权威登记表；
2. 下一步可推进 D-03（MPN 归一化规则）的实质裁定；裁定材料 §3 已就 D-03 与已冻结 B5 规则的关系给出厘清问题，建议 Owner 裁定时一并说明。
