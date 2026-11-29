# Owner Decision Record — D-21 正式唯一约束适用状态

| 项 | 值 |
|---|---|
| 文档编号 | MRH-DSBIT-SESSIONB-B1-OD-D21-001 |
| 状态 | **OWNER_DECIDED — RECORDED_FROM_CONVERSATION — NOT_REGISTERED** |
| DECISION_ID | NOT_GENERATED |
| 裁定时间 | 2026-11-29（Asia/Shanghai） |
| 依据 | `29_/OWNER_DECISION_REGISTER.md` D-21；D-05 裁定记录（commit `2a3edfb`）；D-04/D-06/D-07 裁定记录（commit `f89a14b`/`4a10d72`/`ba22e78`，均因本裁定而可能闭环） |

---

## 1. 裁定内容

| 字段 | 内容 |
|---|---|
| Decision ID | D-21 |
| Original Decision Text | 正式唯一约束适用状态 |
| Decision Options | A 所有状态共享唯一约束；B 仅 CONFIRMED+ACTIVE |
| **Owner Decision** | **B — 仅 CONFIRMED+ACTIVE 参与正式业务自然键唯一性约束** |

### Owner Decision Rationale（原文转录）

> 选择 B：仅 CONFIRMED + ACTIVE 状态的正式产品身份参与业务自然键唯一性约束。候选、待确认、冲突及非 ACTIVE 状态不提前占用正式业务自然键。产品内部 Surrogate ID（product_uid）的唯一性独立于业务状态，持续保持唯一。旧 product_id 与 product_uid 的映射唯一性及历史治理另行定义，不由本决策自动推定。身份由候选状态转为 CONFIRMED + ACTIVE 时，必须执行原子性唯一性检查；发现冲突时进入受控裁决，不得静默覆盖、合并或删除历史身份。具体索引、DDL、分表、迁移及并发实现方案留待后续契约和验证确定。
> 
> （原文转录自 Owner 2026-11-29 书面裁定）

---

## 2. 三个必须附带的限制（裁定理由的具体展开，不是另行追加的新要求）

### 2.1 区分三种唯一性

| 对象 | 约束方向 |
|---|---|
| `product_uid`（D-05 的 surrogate） | 全生命周期唯一，不因业务状态改变 |
| 正式业务自然键（如 `mpn_norm, brand_norm, variant_key`） | 仅 `CONFIRMED+ACTIVE` 参与唯一性约束 |
| 旧 ID 映射（D-07） | 独立定义映射唯一性、历史保留和纠错规则，不由本决策自动推定 |

### 2.2 确认操作必须原子化

候选转为 `CONFIRMED+ACTIVE` 时，必须由数据库约束或等效事务级机制保证：两个相同自然键的候选不能同时成功成为 `CONFIRMED+ACTIVE`。不能先查询"当前没有重复"再在独立操作中写入确认状态（存在并发竞态风险）。

### 2.3 状态变更规则须明确

身份从 `ACTIVE` 转为 `INACTIVE` 后，原自然键按 B 的字面定义可以被另一个正式身份使用，但历史身份仍需保留；未来重新激活时必须重新进行唯一性检查。这一点须写入后续契约，不能留给实现人员自行猜测。

## 3. 对 D-04/D-05/D-06/D-07 的闭环影响

| 裁定项 | 闭环状态 | 说明 |
|---|---|---|
| D-04（MPN+Brand+variant_key） | **闭环**（原则层面） | 候选阶段可保留缺失/冲突/未确认的 variant 信息；只有 CONFIRMED+ACTIVE 身份参与自然键唯一性竞争；不得把未确认 variant 当正式身份键，不得静默合并 |
| D-05（注册表 surrogate+自然键） | **方向一致，继续有效** | `product_uid` 唯一性独立于业务状态；自然键未确认的记录可先存在于注册表，但不能冒充正式身份 |
| D-06（人工裁决+谱系+审计） | **闭环**（原则层面） | 候选冲突可以保留，不必为满足唯一约束提前删除记录；合并/拆分/纠错须设计事务顺序；回滚通过受控纠错/补偿性操作保留历史，而非删除旧身份 |
| D-07（旧ID+product_uid+映射） | **部分闭环** | 旧 `product_id` 与 `product_uid` 映射独立于自然键唯一性；`product_uid` 本身须保持稳定唯一；旧 ID 映射的唯一性/历史版本/纠错规则仍需单独定义（未完全闭环） |

**注**：以上"闭环"仅指原则/方向层面的确定，不代表具体索引、DDL、分表、迁移、并发实现方案已经确定——这些均明确留待后续契约和验证。

## 4. 效力边界

本裁定**仅解决 D-21 的状态层面唯一性原则**，明确排除以下事项：

1. 不预设 DDL、索引实现（如条件唯一索引）、分表方案的具体设计；
2. 不代表 D-04/D-05/D-06/D-07 的所有技术细节已自动闭环——仅解除这四项裁定中标注"待 D-21 闭环"的那部分依赖；
3. 不代表 29_ 其余 39 项（不含已裁定的 D-01~D-07、D-09、D-19、D-21）已裁定；
4. 不授权代码实现、建表、DDL、数据迁移或数据库写入；
5. 不改变 `STORAGE_AUTHORIZATION NOT_GRANTED`/S2 `NOT_ISSUED`/B-1 `NOT_GRANTED`/五道 Gate 现状；
6. 不构成 29_ `OWNER_DECISION_REGISTER.md` 权威登记表的正式登记——本记录是 `RECORDED_FROM_CONVERSATION`，尚未生成 `DECISION_ID`，回填 29_ 登记表需要另行操作。

## 5. 不变事项清单

1. D-01、D-02、D-03、D-04、D-05、D-06、D-07、D-09、D-19、D-21 已裁定；其余 39 项继续保持 `PENDING_OWNER`；
2. 29_ 权威登记表 `OWNER_DECISION_REGISTER.md` 原文件本次未被修改；本裁定记录为独立文件，与权威登记表的正式回填是两件事。

## 6. 后续建议（供参考，不构成裁定的一部分）

1. 若需将本裁定正式回填进 29_ `OWNER_DECISION_REGISTER.md`，建议在该表 D-21 行登记 `OWNER_DECIDED — B（仅CONFIRMED+ACTIVE占唯一键）`，并生成正式 `DECISION_ID`（如 `DEC-20261129-D21`）；同时建议在 D-04/D-05/D-06/D-07 的 Follow-up Action 中补注"D-21 已裁定，原则层面闭环"；
2. D-07 的旧 ID 映射唯一性/历史治理规则仍未完全闭环（见 §3），建议后续单独裁定或设计评审。
