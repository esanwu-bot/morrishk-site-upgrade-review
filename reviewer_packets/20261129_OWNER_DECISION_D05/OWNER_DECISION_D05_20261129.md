# Owner Decision Record — D-05 全局 ID 方案

| 项 | 值 |
|---|---|
| 文档编号 | MRH-DSBIT-SESSIONB-B1-OD-D05-001 |
| 状态 | **OWNER_DECIDED — RECORDED_FROM_CONVERSATION — NOT_REGISTERED** |
| DECISION_ID | NOT_GENERATED |
| 裁定时间 | 2026-11-29（Asia/Shanghai） |
| 依据 | `29_/OWNER_DECISION_REGISTER.md` D-05；D-04 裁定记录（commit `f89a14b`）；IQ-01 产品身份权威裁定（`14_phase0_authority_adjudication/IQ01_PRODUCT_IDENTITY_ADJUDICATION.md`，2026-11-17 `DECIDED` 但未签署/未验收，仅作背景参考，不构成约束） |

---

## 0. 裁定前的核查说明

本次裁定前进行了两项核查：

1. **D-05 原始材料确认**：29_ 登记表 D-05 原文已逐字核对（Decision Options A 自然键直接作主键；B 内容哈希；C 注册表 surrogate+自然键；D 旧自增 ID；Agent Recommendation C；Dependencies D-04）；
2. **IQ-01 权威关系核查**：`14_phase0_authority_adjudication` 体系与 29_ 登记表互不引用，是两套独立建立的裁定记录；IQ-01（"产品身份权威与 ID 空间"）2026-11-17 裁定为"其他（E）：废弃 doc-id 跨系统主键，采用 MPN+Brand 为统一跨系统产品业务身份"，但经核查 `27_sessionb_phase3_freeze_signoff_readiness/IQ_SIGNOFF_REGISTER.md`（2026-11-21）确认 IQ-01 **已签署 0/3，独立验收完成 0/3**，该登记表 §3 第 4 条明确"三项 DECIDED 在签署与验收完成前，仍不能作为契约冻结或生产实现的依据"。本次裁定据此将 IQ-01 列为**背景参考，不作为约束**，与 D-05 的裁定选择（C，含注册表）不构成冲突处理，因为 IQ-01 本身未生效。

## 1. 裁定内容

| 字段 | 内容 |
|---|---|
| Decision ID | D-05 |
| Original Decision Text | 全局 ID 方案 |
| Decision Options | A 自然键直接作主键；B 内容哈希；C 注册表 surrogate+自然键；D 旧自增 ID |
| **Owner Decision** | **C — 注册表 surrogate + 自然键** |

### Owner Decision Rationale（原文转录）

> 选择注册表 surrogate + 自然键，将 Ds Bit 内部身份标识与产品业务身份分离。
> 
> 1. 保持内部身份稳定性：内部 Global ID 作为身份实体的稳定关联标识，不直接依赖 MPN、Brand 或 Variant 字符串；业务身份信息变化时，不应因此直接改变内部 ID。
> 2. 支持身份生命周期治理：注册表结构能够为未来的身份合并、拆分、历史映射和审计提供明确载体，避免自然键直接承担所有内部关系引用职责。
> 3. 保持业务身份语义明确：自然键负责表达产品业务身份，内部 surrogate 负责稳定关联。二者职责分离，避免把内部技术主键误认为跨系统业务身份。
> 4. 处理 D-04 尚未闭环的依赖：本次仅确定 Global ID 的架构方向，不预设 `variant_key` 的生成算法、字段来源或厂商规则。上述事项须按 D-04 后续裁定及契约定义完成。在这些条件完成前，不得基于未确认的 Variant 信息签发或确认正式产品身份；可使用的临时候选标识不得冒充正式 Global ID。
> 5. 明确生成与冲突控制方向：建议正式 Global ID 采用不透明、不可变的 UUIDv7 surrogate，由身份注册服务生成，并通过数据库唯一性约束和事务机制处理并发及冲突。具体生成库、数据库约束、幂等和迁移方案须在后续契约与验证中确定。
> 6. 控制实施授权边界：本次裁定只确定技术方案方向，不构成注册表建表、DDL、迁移、数据库写入或存储授权。`STORAGE_AUTHORIZATION` 继续保持 `NOT_GRANTED`；实际实施仍须取得相应独立授权。
> 
> （原文转录自 Owner 2026-11-29 书面裁定）

---

## 2. 对 D-04 未闭环依赖的处理（裁定理由第 4 条的具体界定）

| 已裁定（本次确定） | 未裁定（留待后续） |
|---|---|
| Global ID 架构方向：surrogate（UUIDv7 候选）+ 自然键并存，职责分离 | `variant_key` 的具体生成算法、字段来源、厂商规则（D-04 自身未闭环部分） |
| 原则：surrogate 不直接依赖业务字段，业务字段变化不应改变 surrogate | UUIDv7 的具体生成库、数据库唯一性约束实现方式、幂等/并发处理的技术细节 |
| 原则：未确认 Variant 信息不得用于签发或确认正式身份；临时候选标识不得冒充正式 Global ID | 注册表的数据模型细节（与 Phase 1 设计草案 2 `ProductMaster` 的整合方式） |

## 3. 对既有设计草案的约束落实

| 对象 | 落实方式 |
|---|---|
| Phase 1 设计草案 1 §4 "Global Product ID 设计方向" | 该节此前标注为"设计草案，非最终"；本次裁定确认架构方向为选项 C（注册表 surrogate），草案中"对 product_business_key 做稳定映射"的候选思路需要在后续设计中明确 surrogate 与 business_key 的关系（surrogate 不等于 business_key，两者职责分离） |
| Phase 1 设计草案 2 `ProductMaster.global_product_id` | 字段设计方向与本次裁定一致（`global_product_id` 即对应本次的 surrogate 概念），具体生成规则待后续设计 |

## 4. 效力边界

本裁定**仅解决 D-05 的架构方向**，明确排除以下事项：

1. 不授权任何数据库表创建、迁移或数据写入；`STORAGE_AUTHORIZATION` 继续 `NOT_GRANTED`；
2. 不代表 D-04 的 `variant_key` 具体算法已经确定；
3. 不构成对 B5 冻结规范（commit `f469e1d`）或 IQ-01（未签署，仅背景参考）的修改或正式回应；
4. 不代表 29_ 其余 42 项（不含已裁定的 D-01/D-02/D-03/D-04/D-05/D-09/D-19）已裁定；
5. 不授权任何代码实施；
6. 不改变 S2 `NOT_ISSUED`/B-1 `NOT_GRANTED`/五道 Gate 现状；
7. 不构成 29_ `OWNER_DECISION_REGISTER.md` 权威登记表的正式登记——本记录是 `RECORDED_FROM_CONVERSATION`，尚未生成 `DECISION_ID`，回填 29_ 登记表需要另行操作。

## 5. 不变事项清单

1. D-01、D-02、D-03、D-04、D-05、D-09、D-19 已裁定；其余 42 项继续保持 `PENDING_OWNER`；
2. IQ-01（14_ 体系）的签署/验收状态不受本次裁定影响，仍为 0/3；
3. 29_ 权威登记表 `OWNER_DECISION_REGISTER.md` 原文件本次未被修改；本裁定记录为独立文件，与权威登记表的正式回填是两件事。

## 6. 后续建议（供参考，不构成裁定的一部分）

1. 若需将本裁定正式回填进 29_ `OWNER_DECISION_REGISTER.md`，建议在该表 D-05 行登记 `OWNER_DECIDED — C（注册表 surrogate+自然键）`，并生成正式 `DECISION_ID`（如 `DEC-20261129-D05`）；
2. D-05 依赖链的下一项是 **D-06**（合并/拆分/冲突裁决），29_ 登记表记录其 `Dependencies` 为 D-05、D-21，建议按此顺序继续推进；
3. 建议后续在设计 surrogate 具体方案时，同步明确其与已裁定 D-01/D-02/D-03 的 `product_business_key`（B5 冻结公式产出）之间的关系——两者均不得相互替代，分别承担"内部稳定关联"与"跨系统业务身份"的职责。
