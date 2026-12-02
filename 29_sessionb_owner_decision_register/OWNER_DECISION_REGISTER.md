# D-01 至 D-49 Owner Decision Register
| 项 | 值 |
|---|---|
| 文档编号 | MRH-DSBIT-SESSIONB-ODR-001 |
| 版本 | v1.0-OWNER-DECISION-PREP |
| 日期 | 2026-11-25 |
| 状态 | **OWNER_DECISION_PREPARATION**（不是架构批准、契约冻结或实施授权） |
| 权威来源 | `08_DECISION_REGISTER.md`（v2.6-R2.2.4，D-01…D-49 主表）；`24_OWNER_SIGNOFF_PACKAGE.md`（v1.1-SIGNOFF-R2.2.10-F，推荐依据/影响） |
| 基线 | 分支 `docs/sessionb-product-identity-global-id-design`，审核提交 `051cafee6b294988b94775cdcc88c7d467e87a93`，远端 HEAD `bfe5ea753c67f8a97bec524671b48cc5e72ab1b1` |
| 当前正式状态 | 全部 49 项 `Current Status` 仍为 `PROPOSED_NOT_APPROVED`（规范/架构批准口径不变）；Owner Decision：D-01~D-23/D-28/D-29/D-41 已 `OWNER_DECIDED`（D-04/D-07 各含一份补充裁定，不生成新 `DECISION_ID`；D-19 为“由 D-03 覆盖”处置），其余 23 项仍 `PENDING_OWNER`（本行末次更新 2026-12-02，见 §4 变更记录） |
| 数量 | 49 项；已找到权威来源 49/49；OWNER_DECIDED 26（D-01~D-23/D-28/D-29/D-41）；OPEN 23；NOT_READY 49（`Current Status` 未变，均未达到实施/签署就绪） |

> **边界：** 本表是 Owner 决策支持材料。Agent Recommendation 只供参考；Owner Decision 未填写前不得视为批准。Reviewer 文档复核通过、技术测试通过、PROPOSED 字样均不等于 Owner 已批准。

## 1. 来源与状态口径

| 项 | 说明 |
|---|---|
| 主来源 | `08_DECISION_REGISTER.md` §1、§1.1、§1.2、§1.2.1、§1.3、§1.4、§3 |
| 辅助来源 | `24_OWNER_SIGNOFF_PACKAGE.md` §2.1–§2.7；`03/04/06/07/10` 为实现/契约/测试影响依据 |
| 版本冲突 | 未发现；08 与 24 的 49 项推荐逐项一致（程序比对 49/49） |
| 主来源优先级 | 决策原文/选项以 08 为准；24 用于推荐依据、影响范围与签署上下文 |
| 当前状态 | `PROPOSED_NOT_APPROVED`（沿用仓库正式状态） |
| Owner Decision | `PENDING_OWNER`（未裁定）；不使用 `OWNER_DECIDED` 除非 Owner 明确书面裁定 |
| OPEN / NOT_READY | 49 项均未 Owner 裁定（OPEN）；49 项均未达到实施/签署就绪（NOT_READY），因为 Owner 决定与实现级证据仍缺 |

## 2. 决策总表

| ID | 类别 | 首期分类 | 原始决策问题 | Agent 推荐 | 当前状态 | Owner Decision |
|---|---|---|---|---|---|---|
| D-01 | 业务 | 首期必需（身份） | Brand 权威来源与注册表 | B | PROPOSED_NOT_APPROVED | OWNER_DECIDED — B |
| D-02 | 业务 + 技术 | 首期必需（身份） | Brand 规范化/别名/合并/更名 | B | PROPOSED_NOT_APPROVED | OWNER_DECIDED — B |
| D-03 | 技术 | 首期必需（身份） | MPN 归一化规则 | B | PROPOSED_NOT_APPROVED | OWNER_DECIDED — A |
| D-04 | 业务 + 技术 | 首期必需（身份） | 变体/封装/版本是否进入身份键 | B（variant_state 三态） | PROPOSED_NOT_APPROVED | OWNER_DECIDED — B（有条件） |
| D-05 | 技术 | 首期必需（身份） | 全局 ID 方案 | C | PROPOSED_NOT_APPROVED | OWNER_DECIDED — C（UUIDv7候选，条件依赖D-04） |
| D-06 | 业务 + 技术 | 首期必需（身份） | 合并/拆分/冲突裁决 | B | PROPOSED_NOT_APPROVED | OWNER_DECIDED — B（条件依赖D-21） |
| D-07 | 数据迁移 | 首期必需（兼容） | 旧 `product_id=prod-doc` 兼容 | B | PROPOSED_NOT_APPROVED | OWNER_DECIDED — B（条件依赖D-21） |
| D-08 | 技术（API） | 首期必需（API） | API 暴露 `pbk1_`/`product_uid` | C | PROPOSED_NOT_APPROVED | OWNER_DECIDED — C（uid主pbk兼容） |
| D-09 | 技术（API） | 首期必需（API） | 16 操作/75 矩阵修订范围 | B/C 组合，待契约评审 | PROPOSED_NOT_APPROVED | OWNER_DECIDED — A |
| D-10 | 数据迁移 | 首期必需（迁移） | 迁移/幂等/并发/回滚 | B | PROPOSED_NOT_APPROVED | OWNER_DECIDED — B（分阶段+双读+回滚开关） |
| D-11 | 业务 | 首期必需（产品） | 多文档/多版本关系 | B | PROPOSED_NOT_APPROVED | OWNER_DECIDED — B |
| D-12 | 业务 | 首期必需（身份） | 未知/缺失 Brand | B | PROPOSED_NOT_APPROVED | OWNER_DECIDED — B（PENDING_BRAND） |
| D-13 | 业务 | 首期必需（身份） | Brand 别名冲突 | B | PROPOSED_NOT_APPROVED | OWNER_DECIDED — 由D-17覆盖，不单独选A/B/C |
| D-14 | 业务 | 首期必需（身份） | 身份数据来源优先级 | B | PROPOSED_NOT_APPROVED | OWNER_DECIDED — B |
| D-15 | 安全/治理 | 首期必需（治理） | 审计与审批角色 | B | PROPOSED_NOT_APPROVED | OWNER_DECIDED — 当前Morrishk首期简化审计方案（范围限定） |
| D-16 | 安全/租户隔离 | 首期必需（身份） | Brand Alias 作用域 | C | PROPOSED_NOT_APPROVED | OWNER_DECIDED — C（有条件） |
| D-17 | 业务 | 首期必需（身份） | Brand Alias 冲突/历史名 | B | PROPOSED_NOT_APPROVED | OWNER_DECIDED — B |
| D-18 | 技术 | 首期必需（身份） | Brand/MPN Alias 是否共用注册表 | B | PROPOSED_NOT_APPROVED | OWNER_DECIDED — B |
| D-19 | 技术 | 首期必需（身份） | MPN Profile 治理 | B | PROPOSED_NOT_APPROVED | OWNER_DECIDED — 由 D-03 覆盖 |
| D-20 | 技术 + 业务 | 首期必需（身份） | 低置信度 MPN 能否正式确认 | C | PROPOSED_NOT_APPROVED | OWNER_DECIDED — C |
| D-21 | 技术（DB） | 首期必需（DB） | 正式唯一约束适用状态 | B | PROPOSED_NOT_APPROVED | OWNER_DECIDED — B（仅CONFIRMED+ACTIVE） |
| D-22 | 技术（DB） | 首期必需（DB） | PENDING_* 键隔离 | B | PROPOSED_NOT_APPROVED | OWNER_DECIDED — B（独立待确认队列） |
| D-23 | 数据迁移 | 首期必需（兼容） | 合并/拆分/normalizer 历史键 | C | PROPOSED_NOT_APPROVED | OWNER_DECIDED — C |
| D-24 | 安全/租户隔离 | 首期必需（访问） | 全局产品跨租户共享 | C | PROPOSED_NOT_APPROVED | PENDING_OWNER |
| D-25 | 安全/租户隔离 | 首期必需（tenant-only） | Tenant/Organization/ACL 模型 | A（Organization 延后） | PROPOSED_NOT_APPROVED | PENDING_OWNER |
| D-26 | 安全/租户隔离 | 首期必需（私有数据） | 私有 PDF/解析/证据边界 | B | PROPOSED_NOT_APPROVED | PENDING_OWNER |
| D-27 | 安全/租户隔离 | 首期必需（治理） | 客户确认与全局治理 | B | PROPOSED_NOT_APPROVED | PENDING_OWNER |
| D-28 | 安全 | 首期必需（API） | 404/403 存在性泄露策略 | C（需安全评审） | PROPOSED_NOT_APPROVED | OWNER_DECIDED — B（阶段性简化） |
| D-29 | 业务 + 技术 | 首期必需（策略） | 单租户假设 | C（Morrishk-first） | PROPOSED_NOT_APPROVED | OWNER_DECIDED — A（明确单租户） |
| D-30 | 安全/租户隔离 | 首期必需（授权） | OAuth Scope 与 Tenant ACL 组合 | C（四因子） | PROPOSED_NOT_APPROVED | PENDING_OWNER |
| D-31 | 安全/租户隔离 | 首期必需 | Tenant/Site/OAuth Client 首期边界 | B | PROPOSED_NOT_APPROVED | PENDING_OWNER |
| D-32 | 安全/租户隔离 | 首期必需 | Site-to-Tenant Binding 与 OAuth Client 绑定 | B | PROPOSED_NOT_APPROVED | PENDING_OWNER |
| D-33 | 安全/租户隔离 | 首期必需 | Tenant Product Access 模型与访问级别 | B | PROPOSED_NOT_APPROVED | PENDING_OWNER |
| D-34 | 安全/租户隔离 | 首期必需 | Resource Access Policy 与 allow/deny 语义 | B | PROPOSED_NOT_APPROVED | PENDING_OWNER |
| D-35 | 业务 + 架构 | 明确延后 | Organization Tree | A | PROPOSED_NOT_APPROVED | PENDING_OWNER |
| D-36 | 安全/架构 | 明确延后 | 复杂权限继承（角色/策略树） | A | PROPOSED_NOT_APPROVED | PENDING_OWNER |
| D-37 | 商业/架构 | 明确延后 | 计费/订阅 | A（外部系统另行评估） | PROPOSED_NOT_APPROVED | PENDING_OWNER |
| D-38 | 安全/租户隔离 | 明确延后 | 跨租户协作/共享 | A | PROPOSED_NOT_APPROVED | PENDING_OWNER |
| D-39 | 架构 | 架构预留（多 Site 不启用） | 多 Site 运营 | C | PROPOSED_NOT_APPROVED | PENDING_OWNER |
| D-40 | 安全/运维 | 架构预留（仅自有 client） | 第三方 OAuth Client / 多客户端治理 | A（C 为预留方向） | PROPOSED_NOT_APPROVED | PENDING_OWNER |
| D-41 | 业务 + 治理 | 首期必需（治理） | Tenant Assertion 模型与首期 Morrishk 可提交范围 | B | PROPOSED_NOT_APPROVED | OWNER_DECIDED — C（当前阶段不允许） |
| D-42 | 安全/治理 | 首期必需（治理） | Global Identity Adjudication 角色、执行/批准分离与首期承担方 | B | PROPOSED_NOT_APPROVED | PENDING_OWNER |
| D-43 | 安全/租户隔离 | 首期必需（归属） | Global/Tenant/Site 三类归属与全局审计归属 | B | PROPOSED_NOT_APPROVED | PENDING_OWNER |
| D-44 | 技术（DB） | 首期必需（身份） | Brand Alias / MPN Alias 唯一约束与有效期 | B | PROPOSED_NOT_APPROVED | PENDING_OWNER |
| D-45 | 安全/租户隔离 | 首期必需（授权） | OAuth Token 可信上下文与 Client/Site 状态变化处理 | B | PROPOSED_NOT_APPROVED | PENDING_OWNER |
| D-46 | 安全/租户隔离 | 首期必需（证据） | 首期 Evidence visibility 范围 | B | PROPOSED_NOT_APPROVED | PENDING_OWNER |
| D-47 | 安全/治理 | 首期必需（身份） | 稳定主体标识与角色域互斥 | B | PROPOSED_NOT_APPROVED | PENDING_OWNER |
| D-48 | 安全/治理 | 首期必需（审批） | 审批状态字段一致性与两阶段事务 | B | PROPOSED_NOT_APPROVED | PENDING_OWNER |
| D-49 | 安全/治理 | 首期必需（身份写入） | Global Product 唯一写入入口 | B | PROPOSED_NOT_APPROVED | PENDING_OWNER |

## 3. 逐项登记

### D-01 Brand 权威来源与注册表

| 字段 | 内容 |
|---|---|
| Decision ID | D-01 |
| Source File / Section | `08_DECISION_REGISTER.md` §1 决策总表；`24_OWNER_SIGNOFF_PACKAGE.md` §2.7（`08` D-01；`01`） |
| Original Decision Text | Brand 权威来源与注册表 |
| Topic / Category | 业务；首期必需（身份） |
| Current Status | PROPOSED_NOT_APPROVED |
| Decision Options | A 自由文本；B 注册表+别名+证据；C 直接用 PDF metadata |
| Agent Recommendation | B（Agent 推荐，非 Owner 决定） |
| Recommendation Rationale | 08：可追溯、可合并、可审计；24 §2.7：注册表+别名+证据可追溯、可合并、可审计（出处：`08` D-01；`01`）。 |
| Evidence Required | Owner 书面裁定；08 原文/选项；24 §2.7 推荐依据/影响/出处。 |
| Contract Impact | 首期契约：否/间接；08 影响范围：Brand/产品/API。 |
| Implementation Gate Impact | Business API 实现前必须 Owner 决定；当前 BUSINESS_API_IMPLEMENTATION_AUTHORIZED=NO；P0_2_CLOSED=NO。 |
| Dependencies | D-14 |
| Risks / Open Questions | 需要治理与人工维护 |
| Owner Decision Question | 请 Owner 在以下选项中裁定：A 自由文本；B 注册表+别名+证据；C 直接用 PDF metadata；明确采纳/修改/驳回，并记录理由。Agent 推荐不是 Owner 决定。 |
| Owner Decision | OWNER_DECIDED — B（注册表+别名+证据） |
| DECISION_ID | DEC-20261129-D01 |
| Owner Decision Rationale | 裁定原则：1. Brand 注册表作为权威来源。2. PDF 文本及 PDF metadata 仅作为输入证据，不直接构成可信 Brand。3. 别名映射必须有可追溯依据，不允许仅凭字符串相似度自动合并。4. 未登记、证据不足或存在冲突的 Brand 保持未验证状态，不得据此确认 Product Identity。5. 初期注册表覆盖率不足可以接受，不得为提高覆盖率而降低可信判定标准。（原文转录自 Owner 2026-11-29 书面裁定） |
| Follow-up Action | 本裁定仅解决 D-01 业务方向，不授权代码实施、数据库创建或写入，不改变 S2 `NOT_ISSUED`/B-1 `NOT_GRANTED`/五道 Gate 现状；裁定记录见 `reviewer_packets/20261129_OWNER_DECISION_D01/OWNER_DECISION_D01_20261129.md`（复核仓库 commit `47bc6f9`）；本行回填时间 2026-11-29。 |

### D-02 Brand 规范化/别名/合并/更名

| 字段 | 内容 |
|---|---|
| Decision ID | D-02 |
| Source File / Section | `08_DECISION_REGISTER.md` §1 决策总表；`24_OWNER_SIGNOFF_PACKAGE.md` §2.7（`08` D-02；`01`） |
| Original Decision Text | Brand 规范化/别名/合并/更名 |
| Topic / Category | 业务 + 技术；首期必需（身份） |
| Current Status | PROPOSED_NOT_APPROVED |
| Decision Options | A 简单大写去空格；B 注册表别名+更名映射；C 全人工 |
| Agent Recommendation | B（Agent 推荐，非 Owner 决定） |
| Recommendation Rationale | 08：解决 TI/Texas Instruments 等；保留历史；24 §2.7：别名/更名映射解决同义与历史名（出处：`08` D-02；`01`）。 |
| Evidence Required | Owner 书面裁定；08 原文/选项；24 §2.7 推荐依据/影响/出处。 |
| Contract Impact | 首期契约：否/间接；08 影响范围：Brand 键、产品合并。 |
| Implementation Gate Impact | Business API 实现前必须 Owner 决定；当前 BUSINESS_API_IMPLEMENTATION_AUTHORIZED=NO；P0_2_CLOSED=NO。 |
| Dependencies | D-01 |
| Risks / Open Questions | 别名冲突/治理成本 |
| Owner Decision Question | 请 Owner 在以下选项中裁定：A 简单大写去空格；B 注册表别名+更名映射；C 全人工；明确采纳/修改/驳回，并记录理由。Agent 推荐不是 Owner 决定。 |
| Owner Decision | OWNER_DECIDED — B（注册表别名+更名映射） |
| DECISION_ID | DEC-20261129-D02 |
| Owner Decision Rationale | 本次 Owner 决策范围：采用 Brand 注册表别名及更名映射机制；已批准的别名映射可以用于自动归一；新别名、映射冲突及证据不足的情况进入人工审核；保留历史名称及映射依据，不因更名覆盖历史记录；禁止仅凭字符串相似度自动合并不同 Brand。（原文转录自 Owner 2026-11-29 书面裁定） |
| Follow-up Action | 本裁定仅解决 D-02 业务方向，不代表代码实现、建表、数据库写入或存储授权，不改变 S2 `NOT_ISSUED`/B-1 `NOT_GRANTED`/其他未决授权状态；裁定记录见 `reviewer_packets/20261129_OWNER_DECISION_D02/OWNER_DECISION_D02_20261129.md`（复核仓库 commit `88beb6d`）；本行回填时间 2026-11-29。 |

### D-03 MPN 归一化规则

| 字段 | 内容 |
|---|---|
| Decision ID | D-03 |
| Source File / Section | `08_DECISION_REGISTER.md` §1 决策总表；`24_OWNER_SIGNOFF_PACKAGE.md` §2.7（`08` D-03；`02`） |
| Original Decision Text | MPN 归一化规则 |
| Topic / Category | 技术；首期必需（身份） |
| Current Status | PROPOSED_NOT_APPROVED |
| Decision Options | A 单一全局规则；B 通用+按 Brand/厂商 profile+版本；C 全人工 |
| Agent Recommendation | B（Agent 推荐，非 Owner 决定） |
| Recommendation Rationale | 08：厂商差异大；可测试/可复算；24 §2.7：厂商差异需 profile 版本化，可测试复算（出处：`08` D-03；`02`）。 |
| Evidence Required | Owner 书面裁定；08 原文/选项；24 §2.7 推荐依据/影响/出处。 |
| Contract Impact | 首期契约：否/间接；08 影响范围：MPN 键、身份、API。 |
| Implementation Gate Impact | Business API 实现前必须 Owner 决定；当前 BUSINESS_API_IMPLEMENTATION_AUTHORIZED=NO；P0_2_CLOSED=NO。 |
| Dependencies | D-02 |
| Risks / Open Questions | profile 维护；规则版本迁移 |
| Owner Decision Question | 请 Owner 在以下选项中裁定：A 单一全局规则；B 通用+按 Brand/厂商 profile+版本；C 全人工；明确采纳/修改/驳回，并记录理由。Agent 推荐不是 Owner 决定。 |
| Owner Decision | OWNER_DECIDED — A（单一全局规则，确认 B5 v0.8.1 已足够） |
| DECISION_ID | DEC-20261129-D03 |
| Owner Decision Rationale | 为什么选 A：1. 保持已冻结规则的一致性：避免 Product Identity 再建立一套与 B5 不一致的基础归一化规则。2. 降低实现复杂度：直接复用已有规范，不必在第一阶段引入厂商规则库及其维护机制。3. 避免过早引入厂商特例：目前没有充分依据证明必须为每个厂商建立独立规则。4. 保留后续扩展空间：如果真实数据证明某些厂商存在业务编码差异，再提出独立的厂商扩展规则，经过 Owner 决策后纳入。（原文转录自 Owner 2026-11-29 书面裁定） |
| Follow-up Action | 本裁定确认 B5 v0.8.1（commit `f469e1d`，算法版本 `b5-min-v0.2`）即为 MPN 归一化的完整规则，不引入厂商 profile 层；不构成对 B5 冻结状态的修改，不构成对厂商差异问题的永久封闭（未来可依据真实数据另行提出并经 Owner 重新裁定）；不授权代码实施、数据库创建或写入；不改变 S2 `NOT_ISSUED`/B-1 `NOT_GRANTED`/五道 Gate 现状；裁定记录见 `reviewer_packets/20261129_OWNER_DECISION_D03/OWNER_DECISION_D03_20261129.md`（复核仓库 commit `c782256`）；本行回填时间 2026-11-29。 |

### D-04 变体/封装/版本是否进入身份键

| 字段 | 内容 |
|---|---|
| Decision ID | D-04 |
| Source File / Section | `08_DECISION_REGISTER.md` §1 决策总表；`24_OWNER_SIGNOFF_PACKAGE.md` §2.7（`08` D-04；`03` §3.1） |
| Original Decision Text | 变体/封装/版本是否进入身份键 |
| Topic / Category | 业务 + 技术；首期必需（身份） |
| Current Status | PROPOSED_NOT_APPROVED |
| Decision Options | A 仅 MPN+Brand；B +variant_key；C 全部独立产品 |
| Agent Recommendation | B（variant_state 三态）（Agent 推荐，非 Owner 决定） |
| Recommendation Rationale | 08：避免变体误合并/误拆分；禁止 NULL 语义；24 §2.7：variant_state 三态避免变体误合并/误拆分（出处：`08` D-04；`03` §3.1）。 |
| Evidence Required | Owner 书面裁定；08 原文/选项；24 §2.7 推荐依据/影响/出处。 |
| Contract Impact | 首期契约：否/间接；08 影响范围：自然键/产品数/API。 |
| Implementation Gate Impact | Business API 实现前必须 Owner 决定；当前 BUSINESS_API_IMPLEMENTATION_AUTHORIZED=NO；P0_2_CLOSED=NO。 |
| Dependencies | D-03、D-19 |
| Risks / Open Questions | 变体定义不清导致边界争议 |
| Owner Decision Question | 请 Owner 在以下选项中裁定：A 仅 MPN+Brand；B +variant_key；C 全部独立产品；明确采纳/修改/驳回，并记录理由。Agent 推荐不是 Owner 决定。 |
| Owner Decision | OWNER_DECIDED — B（MPN+Brand+variant_key，有条件采用） |
| DECISION_ID | DEC-20261129-D04 |
| Owner Decision Rationale | 为什么选 B：1. 避免身份误合并：相同 MPN、相同 Brand，不一定代表封装或版本完全相同，仅用 MPN+Brand 可能把业务上不同的产品变体合并。2. 保留产品关联关系：不同封装可以是不同的产品身份，同时仍关联到同一基础芯片或产品系列。3. 避免过度拆分：全部独立产品缺少合理的产品归属关系，不利于跨文档查询和产品治理。4. 三态设计更稳妥：variant_state 区分已确认/待确认/不适用，避免把 NULL 当成隐含的身份匹配规则。有条件边界：variant_key 的具体生成规则依赖 D-19；D-19 已处理为“由 D-03 覆盖”（见该裁定记录），但 variant_key 算法本身（可验证属性、缺失/冲突/未确认信息处理、避免误合并与误拆分）仍需 D-04 自身范围内另行解决，不因 D-19 的处理而自动确定。（原文转录自 Owner 2026-11-29 书面裁定） |
| Follow-up Action | 本裁定仅确定身份键结构方向为“MPN+Brand+variant_key”，不确定 variant_key 的完整生成算法；不授权代码实施、数据库创建或写入；不改变 S2 `NOT_ISSUED`/B-1 `NOT_GRANTED`/五道 Gate 现状；裁定记录见 `reviewer_packets/20261129_OWNER_DECISION_D04/OWNER_DECISION_D04_20261129.md`（复核仓库 commit `f89a14b`）；本行回填时间 2026-11-29。 D-21 已裁定（commit `e6d557b`），本项“有条件”依赖在原则层面闭环；variant_key 具体生成算法仍待另行解决。 补充裁定（commit `cdddde9`）已确定 Variant 识别治理原则（属性三分类：身份区分属性/描述属性/待确认属性；证据驱动字段来源；CONFIRMED/PENDING/NOT_APPLICABLE 三态语义；Base Product 与 Variant 概念分离），不生成新 DECISION_ID，沿用 `DEC-20261129-D04`；具体属性清单与生成算法仍待技术方案提出，交 Owner 审核。 |

### D-05 全局 ID 方案

| 字段 | 内容 |
|---|---|
| Decision ID | D-05 |
| Source File / Section | `08_DECISION_REGISTER.md` §1 决策总表；`24_OWNER_SIGNOFF_PACKAGE.md` §2.7（`08` D-05；`04`） |
| Original Decision Text | 全局 ID 方案 |
| Topic / Category | 技术；首期必需（身份） |
| Current Status | PROPOSED_NOT_APPROVED |
| Decision Options | A 自然键直接作主键；B 内容哈希；C 注册表 surrogate+自然键；D 旧自增 ID |
| Agent Recommendation | C（Agent 推荐，非 Owner 决定） |
| Recommendation Rationale | 08：稳定、可合并/拆分/审计；24 §2.7：surrogate 稳定，支持合并/拆分/审计（出处：`08` D-05；`04`）。 |
| Evidence Required | Owner 书面裁定；08 原文/选项；24 §2.7 推荐依据/影响/出处；DDL/约束/迁移/并发验证（V-71…V-107 未执行）；OpenAPI/75 矩阵评审。 |
| Contract Impact | 首期契约：是/待契约评审；08 影响范围：全局 ID/DB/API。 |
| Implementation Gate Impact | Business API 实现前必须 Owner 决定；当前 BUSINESS_API_IMPLEMENTATION_AUTHORIZED=NO；P0_2_CLOSED=NO。 Contract Freeze 前需契约/75 矩阵评审；CONTRACT_FROZEN=NO。 |
| Dependencies | D-04 |
| Risks / Open Questions | 需要注册表/迁移 |
| Owner Decision Question | 请 Owner 在以下选项中裁定：A 自然键直接作主键；B 内容哈希；C 注册表 surrogate+自然键；D 旧自增 ID；明确采纳/修改/驳回，并记录理由。Agent 推荐不是 Owner 决定。 |
| Owner Decision | OWNER_DECIDED — C（注册表 surrogate + 自然键） |
| DECISION_ID | DEC-20261129-D05 |
| Owner Decision Rationale | 选择注册表 surrogate + 自然键，将 Ds Bit 内部身份标识与产品业务身份分离。1. 保持内部身份稳定性：内部 Global ID 作为身份实体的稳定关联标识，不直接依赖 MPN、Brand 或 Variant 字符串；业务身份信息变化时，不应因此直接改变内部 ID。2. 支持身份生命周期治理：注册表结构能够为未来的身份合并、拆分、历史映射和审计提供明确载体，避免自然键直接承担所有内部关系引用职责。3. 保持业务身份语义明确：自然键负责表达产品业务身份，内部 surrogate 负责稳定关联，二者职责分离。4. 处理 D-04 尚未闭环的依赖：本次仅确定 Global ID 的架构方向，不预设 variant_key 的生成算法、字段来源或厂商规则；在这些条件完成前，不得基于未确认的 Variant 信息签发或确认正式产品身份，临时候选标识不得冒充正式 Global ID。5. 建议正式 Global ID 采用不透明、不可变的 UUIDv7 surrogate，由身份注册服务生成，通过数据库唯一性约束和事务机制处理并发及冲突；具体生成库、约束、幂等和迁移方案须在后续契约与验证中确定。6. 本次裁定只确定技术方案方向，不构成注册表建表、DDL、迁移、数据库写入或存储授权。（原文转录自 Owner 2026-11-29 书面裁定） |
| Follow-up Action | 本裁定仅确定 Global ID 架构方向为 surrogate（UUIDv7 候选）+ 自然键并存；不代表 D-04 的 variant_key 具体算法已经确定；`STORAGE_AUTHORIZATION` 继续 `NOT_GRANTED`；不授权代码实施、数据库创建或写入；不改变 S2 `NOT_ISSUED`/B-1 `NOT_GRANTED`/五道 Gate 现状；裁定记录见 `reviewer_packets/20261129_OWNER_DECISION_D05/OWNER_DECISION_D05_20261129.md`（复核仓库 commit `2a3edfb`）；本行回填时间 2026-11-29。 |

### D-06 合并/拆分/冲突裁决

| 字段 | 内容 |
|---|---|
| Decision ID | D-06 |
| Source File / Section | `08_DECISION_REGISTER.md` §1 决策总表；`24_OWNER_SIGNOFF_PACKAGE.md` §2.7（`08` D-06；`04` §6） |
| Original Decision Text | 合并/拆分/冲突裁决 |
| Topic / Category | 业务 + 技术；首期必需（身份） |
| Current Status | PROPOSED_NOT_APPROVED |
| Decision Options | A 自动合并；B 人工裁决+谱系+审计；C 不合并 |
| Agent Recommendation | B（Agent 推荐，非 Owner 决定） |
| Recommendation Rationale | 08：避免静默错并；可回滚；24 §2.7：人工裁决+谱系+审计，避免静默错并（出处：`08` D-06；`04` §6）。 |
| Evidence Required | Owner 书面裁定；08 原文/选项；24 §2.7 推荐依据/影响/出处。 |
| Contract Impact | 首期契约：否/间接；08 影响范围：产品身份/审计。 |
| Implementation Gate Impact | Business API 实现前必须 Owner 决定；当前 BUSINESS_API_IMPLEMENTATION_AUTHORIZED=NO；P0_2_CLOSED=NO。 |
| Dependencies | D-05、D-21 |
| Risks / Open Questions | 裁决人力/时效 |
| Owner Decision Question | 请 Owner 在以下选项中裁定：A 自动合并；B 人工裁决+谱系+审计；C 不合并；明确采纳/修改/驳回，并记录理由。Agent 推荐不是 Owner 决定。 |
| Owner Decision | OWNER_DECIDED — B（人工裁决+谱系+审计） |
| DECISION_ID | DEC-20261129-D06 |
| Owner Decision Rationale | 采纳 B，要求产品身份的合并、拆分及相关冲突裁决均经过人工确认，不允许系统自动改变正式产品身份关系。所有合并、拆分及冲突裁决必须保留完整身份谱系和审计轨迹，包括变更前后的身份记录、来源关系、裁决依据、裁决人、裁决时间及变更结果。不得通过覆盖或删除历史身份记录实现合并或拆分。应具备受控纠错和回滚能力，确保身份关系变更可追溯、可审计。本决定承接 D-05 已裁定的注册表 Surrogate + 自然键方向，不改变既有 Surrogate ID 的稳定性原则。本决定不预设 D-21「正式唯一约束适用状态」的裁定结果；唯一约束的具体适用范围、冲突处理及其与合并/拆分流程的协调机制，待 D-21 闭环后另行确定，不构成对 D-21 任何选项的预先批准。选择 B 是为了优先避免静默错并，保证产品身份关系变更的准确性、可追溯性和可纠正性，接受人工裁决带来的处理成本和时效影响。（原文转录自 Owner 2026-11-29 书面裁定） |
| Follow-up Action | 本决定仅裁定业务与技术方向，不授权代码实现、数据库建表或迁移、数据库写入、存储操作、Business API 实现或生产操作；S2 `NOT_ISSUED`/B-1 `NOT_GRANTED`/`STORAGE_AUTHORIZATION NOT_GRANTED`/五道 Gate 现状不变；裁定记录见 `reviewer_packets/20261129_OWNER_DECISION_D06/OWNER_DECISION_D06_20261129.md`（复核仓库 commit `4a10d72`）；本行回填时间 2026-11-29。 D-21 已裁定（commit `e6d557b`），本项“有条件”依赖在原则层面闭环。 |

### D-07 旧 `product_id=prod-doc` 兼容

| 字段 | 内容 |
|---|---|
| Decision ID | D-07 |
| Source File / Section | `08_DECISION_REGISTER.md` §1 决策总表；`24_OWNER_SIGNOFF_PACKAGE.md` §2.7（`08` D-07；`05`） |
| Original Decision Text | 旧 `product_id=prod-doc` 兼容 |
| Topic / Category | 数据迁移；首期必需（兼容） |
| Current Status | PROPOSED_NOT_APPROVED |
| Decision Options | A 破坏性替换；B 保留旧 ID+新增 product_uid+映射；C 仅视图层 |
| Agent Recommendation | B（Agent 推荐，非 Owner 决定） |
| Recommendation Rationale | 08：兼容旧产物/客户端、可回滚；24 §2.7：保留旧 ID+新增 uid+映射，兼容且可回滚（出处：`08` D-07；`05`）。 |
| Evidence Required | Owner 书面裁定；08 原文/选项；24 §2.7 推荐依据/影响/出处；OpenAPI/75 矩阵评审。 |
| Contract Impact | 首期契约：是/待契约评审；08 影响范围：Parser/Repository/API。 |
| Implementation Gate Impact | Business API 实现前必须 Owner 决定；当前 BUSINESS_API_IMPLEMENTATION_AUTHORIZED=NO；P0_2_CLOSED=NO。 Contract Freeze 前需契约/75 矩阵评审；CONTRACT_FROZEN=NO。 |
| Dependencies | D-05、D-06 |
| Risks / Open Questions | 双读/迁移复杂度 |
| Owner Decision Question | 请 Owner 在以下选项中裁定：A 破坏性替换；B 保留旧 ID+新增 product_uid+映射；C 仅视图层；明确采纳/修改/驳回，并记录理由。Agent 推荐不是 Owner 决定。 |
| Owner Decision | OWNER_DECIDED — B（保留旧ID+新增product_uid+持久化映射表） |
| DECISION_ID | DEC-20261129-D07 |
| Owner Decision Rationale | 本次确认正式采纳以下决策方向：1. 保留既有 product_id，不破坏历史产物和现有客户端引用。2. 新增 product_uid，承接 D-05 已裁定的内部 Surrogate ID 方向。3. 通过持久化映射维护新旧 ID 对应关系，保证历史可追溯。4. 映射冲突、身份不确定时不得静默建立正式映射。5. 映射修正保留历史记录和审计轨迹。6. 数据库约束、迁移策略、映射唯一性及异常处理细节，留待 D-21 和后续契约设计确定。（原文转录自 Owner 2026-11-29 书面裁定） |
| Follow-up Action | 本裁定不授权代码实现、建表、DDL、数据迁移或数据库写入；`STORAGE_AUTHORIZATION` 继续 `NOT_GRANTED`；不改变 S2 `NOT_ISSUED`/B-1 `NOT_GRANTED`/五道 Gate 现状；裁定记录见 `reviewer_packets/20261129_OWNER_DECISION_D07/OWNER_DECISION_D07_20261129.md`（复核仓库 commit `ba22e78`）；本行回填时间 2026-11-29。 D-21 已裁定（commit `e6d557b`），本项“部分闭环”：旧ID映射的唯一性/历史版本/纠错规则仍需单独定义，尚未完全解决。 补充裁定（commit `bc4c4e2`）已确定映射治理规则（旧ID→UID 单值解析；UID←旧ID 多对一，支持合并；拆分场景区分"解析映射"与"身份谱系"，无法确定唯一目标时标记 AMBIGUOUS，不得任意选择；纠错须人工裁决+保留原映射/依据/操作者/时间；不得静默覆盖或删除历史），不生成新 DECISION_ID，沿用 `DEC-20261129-D07`；D-07 状态更新为"原则+映射治理规则均闭环，数据库约束/迁移策略/并发处理等实施细节仍待定"。 |

### D-08 API 暴露 `pbk1_`/`product_uid`

| 字段 | 内容 |
|---|---|
| Decision ID | D-08 |
| Source File / Section | `08_DECISION_REGISTER.md` §1 决策总表；`24_OWNER_SIGNOFF_PACKAGE.md` §2.7（`08` D-08；`06` §1） |
| Original Decision Text | API 暴露 `pbk1_`/`product_uid` |
| Topic / Category | 技术（API）；首期必需（API） |
| Current Status | PROPOSED_NOT_APPROVED |
| Decision Options | A 仅 pbk1；B 仅 uid；C 双字段（uid 主、pbk 兼容） |
| Agent Recommendation | C（Agent 推荐，非 Owner 决定） |
| Recommendation Rationale | 08：稳定主键+自然键兼容；24 §2.7：uid 主、pbk 兼容，稳定主键与自然键并存（出处：`08` D-08；`06` §1）。 |
| Evidence Required | Owner 书面裁定；08 原文/选项；24 §2.7 推荐依据/影响/出处；OpenAPI/75 矩阵评审。 |
| Contract Impact | 首期契约：是/待契约评审；08 影响范围：16 操作/75 矩阵。 |
| Implementation Gate Impact | Business API 实现前必须 Owner 决定；当前 BUSINESS_API_IMPLEMENTATION_AUTHORIZED=NO；P0_2_CLOSED=NO。 Contract Freeze 前需契约/75 矩阵评审；CONTRACT_FROZEN=NO。 |
| Dependencies | D-07 |
| Risks / Open Questions | DTO/路径变更；不兼容风险 |
| Owner Decision Question | 请 Owner 在以下选项中裁定：A 仅 pbk1；B 仅 uid；C 双字段（uid 主、pbk 兼容）；明确采纳/修改/驳回，并记录理由。Agent 推荐不是 Owner 决定。 |
| Owner Decision | OWNER_DECIDED — C（双字段，uid主、pbk1兼容） |
| DECISION_ID | DEC-20261129-D08 |
| Owner Decision Rationale | 选择 C：API 同时暴露稳定产品标识 uid（对应 product_uid）和业务自然键 pbk1。uid 作为主要产品资源标识，保持稳定，不随业务自然键纠错或变更而改变；pbk1 作为业务身份及查询兼容字段，不替代 uid 的资源标识职责。PENDING_* 候选记录不生成正式 uid/pbk1。旧 product_id 的历史兼容和映射解析独立遵循 D-07，不能由本决策推定其映射细节已经闭环。具体 API DTO、字段路径、请求响应语义及 75 矩阵须在 Contract Freeze 前完成评审。本裁定仅确认 API 标识暴露方向，不构成 Business API 实现授权。（原文转录自 Owner 2026-11-29 书面裁定） |
| Follow-up Action | 本裁定不构成 Business API 实现授权，不构成 Contract Freeze（CONTRACT_FROZEN=NO 不变）；不代表 D-07 旧ID映射细节已闭环；不授权代码实现/建表/迁移/写入；不改变 S2 `NOT_ISSUED`/B-1 `NOT_GRANTED`/五道 Gate 现状；裁定记录见 `reviewer_packets/20261129_OWNER_DECISION_D08/OWNER_DECISION_D08_20261129.md`（复核仓库 commit `b5e4357`）；本行回填时间 2026-11-29。 |

### D-09 16 操作/75 矩阵修订范围

| 字段 | 内容 |
|---|---|
| Decision ID | D-09 |
| Source File / Section | `08_DECISION_REGISTER.md` §1 决策总表；`24_OWNER_SIGNOFF_PACKAGE.md` §2.7（`08` D-09；`06` §9） |
| Original Decision Text | 16 操作/75 矩阵修订范围 |
| Topic / Category | 技术（API）；首期必需（API） |
| Current Status | PROPOSED_NOT_APPROVED |
| Decision Options | A 不改路径；B 改路径参数；C 新增身份管理操作 |
| Agent Recommendation | B/C 组合，待契约评审（Agent 推荐，非 Owner 决定） |
| Recommendation Rationale | 08：身份语义需显式；24 §2.7：身份语义需显式，路径/DTO 需契约评审（出处：`08` D-09；`06` §9）。 |
| Evidence Required | Owner 书面裁定；08 原文/选项；24 §2.7 推荐依据/影响/出处；OpenAPI/75 矩阵评审。 |
| Contract Impact | 首期契约：是/待契约评审；08 影响范围：OpenAPI/75 矩阵。 |
| Implementation Gate Impact | Business API 实现前必须 Owner 决定；当前 BUSINESS_API_IMPLEMENTATION_AUTHORIZED=NO；P0_2_CLOSED=NO。 Contract Freeze 前需契约/75 矩阵评审；CONTRACT_FROZEN=NO。 |
| Dependencies | D-08 |
| Risks / Open Questions | 契约线形变更/版本化 |
| Owner Decision Question | 请 Owner 在以下选项中裁定：A 不改路径；B 改路径参数；C 新增身份管理操作；明确采纳/修改/驳回，并记录理由。Agent 推荐不是 Owner 决定。 |
| Owner Decision | OWNER_DECIDED — A（不改路径） |
| DECISION_ID | DEC-20261129-D09 |
| Owner Decision Rationale | 保持 API 面最小化，现有路径足够承载。（原文转录自 Owner 2026-11-29 书面裁定） |
| Follow-up Action | 本裁定仅确定 API 操作集/路径结构层面不作改动，不预设依赖项 D-08（仍 `PENDING_OWNER`）的裁定结果；不授权代码实施、数据库创建或写入；不改变 S2 `NOT_ISSUED`/B-1 `NOT_GRANTED`/五道 Gate 现状（`CONTRACT_FROZEN` 仍 `NO`，契约/75 矩阵评审仍需单独进行）；裁定记录见 `reviewer_packets/20261129_OWNER_DECISION_D09/OWNER_DECISION_D09_20261129.md`（复核仓库 commit `cac3f9e`）；本行回填时间 2026-11-29。 |

### D-10 迁移/幂等/并发/回滚

| 字段 | 内容 |
|---|---|
| Decision ID | D-10 |
| Source File / Section | `08_DECISION_REGISTER.md` §1 决策总表；`24_OWNER_SIGNOFF_PACKAGE.md` §2.7（`08` D-10；`05` §6-§8） |
| Original Decision Text | 迁移/幂等/并发/回滚 |
| Topic / Category | 数据迁移；首期必需（迁移） |
| Current Status | PROPOSED_NOT_APPROVED |
| Decision Options | A 一次性迁移；B 分阶段+双读+回滚开关；C 不迁移 |
| Agent Recommendation | B（Agent 推荐，非 Owner 决定） |
| Recommendation Rationale | 08：降低生产风险；24 §2.7：分阶段+双读+回滚开关降低生产风险（出处：`08` D-10；`05` §6-§8）。 |
| Evidence Required | Owner 书面裁定；08 原文/选项；24 §2.7 推荐依据/影响/出处；OpenAPI/75 矩阵评审。 |
| Contract Impact | 首期契约：是/待契约评审；08 影响范围：DB/API/运维。 |
| Implementation Gate Impact | Business API 实现前必须 Owner 决定；当前 BUSINESS_API_IMPLEMENTATION_AUTHORIZED=NO；P0_2_CLOSED=NO。 Contract Freeze 前需契约/75 矩阵评审；CONTRACT_FROZEN=NO。 |
| Dependencies | D-07、D-08、D-09 |
| Risks / Open Questions | 迁移窗口/一致性 |
| Owner Decision Question | 请 Owner 在以下选项中裁定：A 一次性迁移；B 分阶段+双读+回滚开关；C 不迁移；明确采纳/修改/驳回，并记录理由。Agent 推荐不是 Owner 决定。 |
| Owner Decision | OWNER_DECIDED — B（分阶段迁移+双读验证+回滚开关） |
| DECISION_ID | DEC-20261129-D10 |
| Owner Decision Rationale | 采纳分阶段迁移、双读一致性验证及回滚开关的方向，以降低身份数据迁移对数据库、API 和现有客户端的生产风险。迁移过程应明确各阶段的写入权威、幂等机制、并发冲突处理、数据一致性验收标准和回滚条件。双读用于验证新旧数据路径的一致性，不构成双写授权。身份映射不确定或处于 AMBIGUOUS 状态的数据不得自动迁移为确定映射。具体迁移窗口、事务边界、数据结构、回滚机制及执行步骤留待后续契约设计与验证。五项补充约束：1. 分阶段迁移须有明确进入条件和验收标准。2. 双读验证不等于允许无约束双写。3. 每阶段须有单一写入权威。4. 幂等与并发冲突须可检测可恢复，不得静默覆盖。5. 回滚开关须明确触发条件及回滚后读写路径，不能把配置开关等同于完成数据回滚。（原文转录自 Owner 2026-11-29 书面裁定） |
| Follow-up Action | 本裁定仅确定迁移治理方向，不批准数据库DDL/迁移、不批准新旧系统双写、不批准 API 实现或 Contract Freeze、不批准生产切换或回滚操作；AMBIGUOUS 映射（见D-07补充裁定）与 D-22 待确认候选不得自动迁移为正式身份；不改变 S2 `NOT_ISSUED`/B-1 `NOT_GRANTED`/`STORAGE_AUTHORIZATION NOT_GRANTED`/五道 Gate 现状；裁定记录见 `reviewer_packets/20261129_OWNER_DECISION_D10/OWNER_DECISION_D10_20261129.md`（复核仓库 commit `5ad583d`）；本行回填时间 2026-11-29。 |

### D-11 多文档/多版本关系

| 字段 | 内容 |
|---|---|
| Decision ID | D-11 |
| Source File / Section | `08_DECISION_REGISTER.md` §1 决策总表；`24_OWNER_SIGNOFF_PACKAGE.md` §2.7（`08` D-11；`03` §6） |
| Original Decision Text | 多文档/多版本关系 |
| Topic / Category | 业务；首期必需（产品） |
| Current Status | PROPOSED_NOT_APPROVED |
| Decision Options | A 一产品一文档；B 产品多文档+版本关系；C 每版本独立产品 |
| Agent Recommendation | B（Agent 推荐，非 Owner 决定） |
| Recommendation Rationale | 08：同产品多 datasheet 是常态；24 §2.7：同产品多 datasheet 是常态（出处：`08` D-11；`03` §6）。 |
| Evidence Required | Owner 书面裁定；08 原文/选项；24 §2.7 推荐依据/影响/出处。 |
| Contract Impact | 首期契约：否/间接；08 影响范围：产品/文档/API。 |
| Implementation Gate Impact | Business API 实现前必须 Owner 决定；当前 BUSINESS_API_IMPLEMENTATION_AUTHORIZED=NO；P0_2_CLOSED=NO。 |
| Dependencies | D-05 |
| Risks / Open Questions | 版本语义/排序 |
| Owner Decision Question | 请 Owner 在以下选项中裁定：A 一产品一文档；B 产品多文档+版本关系；C 每版本独立产品；明确采纳/修改/驳回，并记录理由。Agent 推荐不是 Owner 决定。 |
| Owner Decision | OWNER_DECIDED — B（产品多文档+版本关系） |
| DECISION_ID | DEC-20261202-D11 |
| Owner Decision Rationale | 裁定内容：一个产品业务身份可以关联多份文档。每份文档保留独立的document_id，但document_id不代表产品身份，也不得作为正式产品身份的替代键。裁定边界：1. 产品业务身份沿用既有身份规则。2. 文档版本与解析版本分别管理；只有存在可靠版本依据时，才建立明确的文档版本先后关系。3. 版本信息缺失或冲突时，不自动推断版本顺序或覆盖已有文档。4. 文档新增、替换或版本变化，不自动创建新的产品身份。5. 本决策仅确定多文档与版本关系的业务原则，不构成数据库结构、版本排序算法或API的实施授权。（原文转录自Owner 2026-12-02书面裁定） |
| Follow-up Action | 本裁定厘清document_id/产品业务身份/文档版本三者不可混淆；不授权代码实施、数据库创建或写入，不改变S2 `NOT_ISSUED`/B-1 `NOT_GRANTED`/`PRODUCT_READ_API_IMPLEMENTATION NOT_AUTHORIZED`/五道Gate现状；裁定记录见 `reviewer_packets/20261202_OWNER_DECISION_D11/OWNER_DECISION_D11_20261202.md`（复核仓库commit `de89bf6`）；本行回填时间2026-12-02。 |

### D-12 未知/缺失 Brand

| 字段 | 内容 |
|---|---|
| Decision ID | D-12 |
| Source File / Section | `08_DECISION_REGISTER.md` §1 决策总表；`24_OWNER_SIGNOFF_PACKAGE.md` §2.7（`08` D-12；`01` §5） |
| Original Decision Text | 未知/缺失 Brand |
| Topic / Category | 业务；首期必需（身份） |
| Current Status | PROPOSED_NOT_APPROVED |
| Decision Options | A 拒绝；B PENDING_BRAND；C 归入 UNKNOWN 产品 |
| Agent Recommendation | B（Agent 推荐，非 Owner 决定） |
| Recommendation Rationale | 08：不丢数据、不误合并；24 §2.7：未知 Brand 不丢数据、不误合并（出处：`08` D-12；`01` §5）。 |
| Evidence Required | Owner 书面裁定；08 原文/选项；24 §2.7 推荐依据/影响/出处。 |
| Contract Impact | 首期契约：否/间接；08 影响范围：身份状态/API。 |
| Implementation Gate Impact | Business API 实现前必须 Owner 决定；当前 BUSINESS_API_IMPLEMENTATION_AUTHORIZED=NO；P0_2_CLOSED=NO。 |
| Dependencies | D-01 |
| Risks / Open Questions | 待确认队列积压 |
| Owner Decision Question | 请 Owner 在以下选项中裁定：A 拒绝；B PENDING_BRAND；C 归入 UNKNOWN 产品；明确采纳/修改/驳回，并记录理由。Agent 推荐不是 Owner 决定。 |
| Owner Decision | OWNER_DECIDED — B（PENDING_BRAND） |
| DECISION_ID | DEC-20261202-D12 |
| Owner Decision Rationale | 裁定内容：当PDF未能解析出Brand，或解析出的Brand无法通过权威Brand注册表及已批准别名映射确认时，将记录标记为PENDING_BRAND，进入待确认流程。裁定边界：1. 系统保留原始输入、文档处理记录及相关证据，不因Brand缺失直接丢弃记录。2. 不得自动创建或确认Brand，不得将记录归入统一的UNKNOWN产品。3. Brand未确认前，不生成正式产品UID/PBK1，不建立正式产品身份关联。4. 经授权人工确认Brand后，再按照既有产品身份规则继续处理。5. PENDING_BRAND与MPN的PENDING分别表达Brand和MPN的待确认状态，不得相互替代。6. 本决策仅确定未知/缺失Brand的业务处理原则，不构成待确认队列开发、数据库修改或API实施授权。（原文转录自Owner 2026-12-02书面裁定） |
| Follow-up Action | 本裁定延续D-20/D-22已确立的"信息不足先挂起不丢弃"机制，特别强调PENDING_BRAND与MPN的PENDING是两个独立维度不可替代；不授权代码实施、数据库创建或写入，不改变S2 `NOT_ISSUED`/B-1 `NOT_GRANTED`/`PRODUCT_READ_API_IMPLEMENTATION NOT_AUTHORIZED`/五道Gate现状；裁定记录见 `reviewer_packets/20261202_OWNER_DECISION_D12/OWNER_DECISION_D12_20261202.md`（复核仓库commit `4061daf`）；本行回填时间2026-12-02。此项完成后，D-11~D-13身份主链遗留项全部处理完毕。 |

### D-13 Brand 别名冲突

| 字段 | 内容 |
|---|---|
| Decision ID | D-13 |
| Source File / Section | `08_DECISION_REGISTER.md` §1 决策总表；`24_OWNER_SIGNOFF_PACKAGE.md` §2.7（`08` D-13；`01` §6） |
| Original Decision Text | Brand 别名冲突 |
| Topic / Category | 业务；首期必需（身份） |
| Current Status | PROPOSED_NOT_APPROVED |
| Decision Options | A 后写覆盖；B 冲突挂起+人工裁决；C 取最高频 |
| Agent Recommendation | B（Agent 推荐，非 Owner 决定） |
| Recommendation Rationale | 08：避免静默错并；24 §2.7：别名冲突人工裁决，避免静默错并（出处：`08` D-13；`01` §6）。 |
| Evidence Required | Owner 书面裁定；08 原文/选项；24 §2.7 推荐依据/影响/出处。 |
| Contract Impact | 首期契约：否/间接；08 影响范围：Brand/产品。 |
| Implementation Gate Impact | Business API 实现前必须 Owner 决定；当前 BUSINESS_API_IMPLEMENTATION_AUTHORIZED=NO；P0_2_CLOSED=NO。 |
| Dependencies | D-02 |
| Risks / Open Questions | 裁决时效 |
| Owner Decision Question | 请 Owner 在以下选项中裁定：A 后写覆盖；B 冲突挂起+人工裁决；C 取最高频；明确采纳/修改/驳回，并记录理由。Agent 推荐不是 Owner 决定。 |
| Owner Decision | OWNER_DECIDED — 由D-17覆盖，不单独选A/B/C（COVERED_BY_D-17） |
| DECISION_ID | 不生成新编号（沿用处置惯例，类似D-19由D-03覆盖） |
| Owner Decision Rationale | D-13与D-17在Brand Alias冲突处理原则上属于重复登记。D-17已由Owner裁定为冲突挂起、人工裁决、保留历史别名及有效期，并禁止自动覆盖和最高频自动选择。因此D-13不再独立进行A/B/C裁定，其决策内容由D-17覆盖。此处理不扩大D-17的适用范围，也不构成额外实施授权。（原文转录自Owner 2026-12-02书面裁定） |
| Follow-up Action | 本处置仅解决D-13与D-17的重复登记关系，不对D-17内容做任何修改或扩大解释，不授权代码实施、数据库创建或写入，不改变S2 `NOT_ISSUED`/B-1 `NOT_GRANTED`/五道Gate现状；裁定记录见 `reviewer_packets/20261202_OWNER_DECISION_D13_COVERED_BY_D17/OWNER_DECISION_D13_COVERED_BY_D17_20261202.md`（复核仓库commit `226ebf0`）；本行回填时间2026-12-02。 |

### D-14 身份数据来源优先级

| 字段 | 内容 |
|---|---|
| Decision ID | D-14 |
| Source File / Section | `08_DECISION_REGISTER.md` §1 决策总表；`24_OWNER_SIGNOFF_PACKAGE.md` §2.7（`08` D-14；`01` §7） |
| Original Decision Text | 身份数据来源优先级 |
| Topic / Category | 业务；首期必需（身份） |
| Current Status | PROPOSED_NOT_APPROVED |
| Decision Options | A 解析优先；B 客户主数据优先+解析证据；C 人工优先 |
| Agent Recommendation | B（Agent 推荐，非 Owner 决定） |
| Recommendation Rationale | 08：客户权威+可追溯；24 §2.7：客户主数据优先+解析证据，权威可追溯（出处：`08` D-14；`01` §7）。 |
| Evidence Required | Owner 书面裁定；08 原文/选项；24 §2.7 推荐依据/影响/出处。 |
| Contract Impact | 首期契约：否/间接；08 影响范围：Brand/MPN/产品。 |
| Implementation Gate Impact | Business API 实现前必须 Owner 决定；当前 BUSINESS_API_IMPLEMENTATION_AUTHORIZED=NO；P0_2_CLOSED=NO。 |
| Dependencies | 无（来源优先级为本组起点） |
| Risks / Open Questions | 源冲突 |
| Owner Decision Question | 请 Owner 在以下选项中裁定：A 解析优先；B 客户主数据优先+解析证据；C 人工优先；明确采纳/修改/驳回，并记录理由。Agent 推荐不是 Owner 决定。 |
| Owner Decision | OWNER_DECIDED — B（客户主数据优先+解析证据） |
| DECISION_ID | DEC-20261130-D14 |
| Owner Decision Rationale | 裁定原则：1. 客户提供的主数据作为身份数据的权威来源，避免PDF解析误差直接覆盖客户确认的数据。2. 解析结果保留作为可追溯证据，用于发现客户数据与文档内容之间的差异，不作为权威来源。3. 与24_§2.7"客户主数据优先+解析证据"的既有设计方向一致。4. 执行B所需的可追溯要求（客户主数据原始值、PDF解析值、差异记录、数据来源和版本、后续人工确认或纠正记录）本次裁定未作具体设计，留待后续技术方案阶段处理。（原文转录自Owner 2026-11-30书面裁定） |
| Follow-up Action | 本裁定仅解决D-14身份数据来源优先级方向，不授权代码实施、数据库创建或写入，不改变S2 `NOT_ISSUED`/B-1 `NOT_GRANTED`/五道Gate现状；裁定记录见 `reviewer_packets/20261130_OWNER_DECISION_D14/OWNER_DECISION_D14_20261130.md`（复核仓库commit `82c8faf`）；本行回填时间2026-11-30。 |

### D-15 审计与审批角色

| 字段 | 内容 |
|---|---|
| Decision ID | D-15 |
| Source File / Section | `08_DECISION_REGISTER.md` §1 决策总表；`24_OWNER_SIGNOFF_PACKAGE.md` §2.7（`08` D-15；`08` §1.4） |
| Original Decision Text | 审计与审批角色 |
| Topic / Category | 安全/治理；首期必需（治理） |
| Current Status | PROPOSED_NOT_APPROVED |
| Decision Options | A 执行者自审；B 执行/批准分离+审计；C 无审批 |
| Agent Recommendation | B（Agent 推荐，非 Owner 决定） |
| Recommendation Rationale | 08：合并/拆分需问责；24 §2.7：执行/批准分离+审计，合并拆分可问责（出处：`08` D-15；`08` §1.4）。 |
| Evidence Required | Owner 书面裁定；08 原文/选项；24 §2.7 推荐依据/影响/出处；授权/审计/负向测试（V-71…V-107 未执行）。 |
| Contract Impact | 首期契约：否/间接；08 影响范围：治理/审计。 |
| Implementation Gate Impact | Business API 实现前必须 Owner 决定；当前 BUSINESS_API_IMPLEMENTATION_AUTHORIZED=NO；P0_2_CLOSED=NO。 |
| Dependencies | D-05、D-06 |
| Risks / Open Questions | 流程成本 |
| Owner Decision Question | 请 Owner 在以下选项中裁定：A 执行者自审；B 执行/批准分离+审计；C 无审批；明确采纳/修改/驳回，并记录理由。Agent 推荐不是 Owner 决定。 |
| Owner Decision | OWNER_DECIDED — 当前Morrishk首期简化审计方案（范围限定，非完整审批角色矩阵裁定） |
| DECISION_ID | DEC-20261202-D15 |
| Owner Decision Rationale | 裁定内容：确认当前Morrishk首期只读对接采用`MORRISHK_DSBIT_MIN_INTEGRATION_SCOPE_v2`（复核仓库commit `e399950`）§4所定义的简化审计方案。裁定边界：1. 审计记录由Ds Bit侧负责存储，覆盖调用方与时间、Endpoint、受控请求参数、结果摘要、客户端IP/网络来源，并使用Correlation ID进行关联追踪。2. 审计记录不得包含client_secret、Token或完整Evidence。3. 当前阶段采用12个月保留期限，期满后按适用政策删除或归档。4. 本决定仅确认当前Morrishk首期对接的审计范围，不批准完整审批角色矩阵，不构成审计功能的开发、部署、删除或归档实施授权。5. D-15其余完整角色及审批治理设计继续保持OPEN，后续按实际业务需要另行审议。（原文转录自Owner 2026-12-02书面裁定） |
| Follow-up Action | 本裁定对应`20261202_D24_D49_OPEN_27_CLASSIFICATION`（commit `4711801`）中标注的"可确认式裁定（范围限定为简化方案确认，非完整矩阵）"；不授权审计功能开发/部署/删除/归档实施，不改变S2 `NOT_ISSUED`/B-1 `NOT_GRANTED`/五道Gate现状；裁定记录见 `reviewer_packets/20261202_OWNER_DECISION_D15/OWNER_DECISION_D15_20261202.md`（复核仓库commit `d5eca45`）；本行回填时间2026-12-02。 |

### D-16 Brand Alias 作用域

| 字段 | 内容 |
|---|---|
| Decision ID | D-16 |
| Source File / Section | `08_DECISION_REGISTER.md` §1.1 早期复核新增决策（D-16…D-30）；`24_OWNER_SIGNOFF_PACKAGE.md` §2.7（`08` D-16；`01` §6.5） |
| Original Decision Text | Brand Alias 作用域 |
| Topic / Category | 安全/租户隔离；首期必需（身份） |
| Current Status | PROPOSED_NOT_APPROVED |
| Decision Options | A 仅 GLOBAL；B 仅 TENANT；C GLOBAL+TENANT |
| Agent Recommendation | C（Agent 推荐，非 Owner 决定） |
| Recommendation Rationale | 24 §2.7：全局+租户别名并存，满足租户私有叫法（出处：`08` D-16；`01` §6.5）。 |
| Evidence Required | Owner 书面裁定；08 原文/选项；24 §2.7 推荐依据/影响/出处；授权/审计/负向测试（V-71…V-107 未执行）。 |
| Contract Impact | 首期契约：否/间接；08 影响范围：Brand/产品/API。 |
| Implementation Gate Impact | Business API 实现前必须 Owner 决定；当前 BUSINESS_API_IMPLEMENTATION_AUTHORIZED=NO；P0_2_CLOSED=NO。 |
| Dependencies | D-02 |
| Risks / Open Questions | 租户别名泄露/覆盖全局 |
| Owner Decision Question | 请 Owner 在以下选项中裁定：A 仅 GLOBAL；B 仅 TENANT；C GLOBAL+TENANT；明确采纳/修改/驳回，并记录理由。Agent 推荐不是 Owner 决定。 |
| Owner Decision | OWNER_DECIDED — C（GLOBAL+TENANT并存，方向性裁定，有条件） |
| DECISION_ID | DEC-20261130-D16 |
| Owner Decision Rationale | 裁定内容：保留GLOBAL全局Brand Alias；保留未来TENANT私有Brand Alias的设计方向；两者并存。裁定限制：1. TENANT实际启用依赖Tenant模型、租户隔离及ACL治理完成（D-24~D-49全未裁定）。2. 租户私有别名不得泄露给其他租户，也不得覆盖GLOBAL别名的全局含义。3. 不构成建立Tenant模型、租户级功能实现、Business API实现、契约冻结或生产部署授权。4. V-71～V-107仍未执行，不得标记为PASS。（原文转录自Owner 2026-11-30书面裁定） |
| Follow-up Action | 本裁定为方向性、有条件裁定，仅确立作用域设计方向，TENANT维度具体实现留待Tenant/ACL治理体系（D-24~D-49）完成后处理；不授权代码实施、数据库创建或写入，不改变S2 `NOT_ISSUED`/B-1 `NOT_GRANTED`/五道Gate现状；裁定记录见 `reviewer_packets/20261130_OWNER_DECISION_D16/OWNER_DECISION_D16_20261130.md`（复核仓库commit `a0cf149`）；本行回填时间2026-11-30。 |

### D-17 Brand Alias 冲突/历史名

| 字段 | 内容 |
|---|---|
| Decision ID | D-17 |
| Source File / Section | `08_DECISION_REGISTER.md` §1.1 早期复核新增决策（D-16…D-30）；`24_OWNER_SIGNOFF_PACKAGE.md` §2.7（`08` D-17；`01` §6.5.1） |
| Original Decision Text | Brand Alias 冲突/历史名 |
| Topic / Category | 业务；首期必需（身份） |
| Current Status | PROPOSED_NOT_APPROVED |
| Decision Options | A 后写覆盖；B 冲突挂起+人工+有效期；C 取最高频 |
| Agent Recommendation | B（Agent 推荐，非 Owner 决定） |
| Recommendation Rationale | 24 §2.7：冲突挂起+人工+有效期，保留历史名（出处：`08` D-17；`01` §6.5.1）。 |
| Evidence Required | Owner 书面裁定；08 原文/选项；24 §2.7 推荐依据/影响/出处；授权/审计/负向测试（V-71…V-107 未执行）。 |
| Contract Impact | 首期契约：否/间接；08 影响范围：Brand/产品。 |
| Implementation Gate Impact | Business API 实现前必须 Owner 决定；当前 BUSINESS_API_IMPLEMENTATION_AUTHORIZED=NO；P0_2_CLOSED=NO。 |
| Dependencies | D-02、D-16 |
| Risks / Open Questions | 旧名断链/错并 |
| Owner Decision Question | 请 Owner 在以下选项中裁定：A 后写覆盖；B 冲突挂起+人工+有效期；C 取最高频；明确采纳/修改/驳回，并记录理由。Agent 推荐不是 Owner 决定。 |
| Owner Decision | OWNER_DECIDED — B（冲突挂起+人工裁决+有效期，保留历史名） |
| DECISION_ID | DEC-20261130-D17 |
| Owner Decision Rationale | 裁定内容：Brand Alias发生冲突时，不自动覆盖既有映射，进入待裁决状态，由授权人员依据证据人工裁决；保留历史别名、有效期及变更记录。裁定边界：1. Brand Alias冲突时进入待裁决状态，不自动覆盖既有映射。2. 由授权人员依据证据人工裁决。3. 保留历史别名、有效期及变更记录。4. 明确GLOBAL/TENANT作用域；租户私有别名不得自动扩散为全局别名（与D-16一致）。5. 未裁决的冲突不得作为自动确认Brand身份的依据。6. 不构成实现、生产数据写入或Tenant功能启用授权。（原文转录自Owner 2026-11-30书面裁定） |
| Follow-up Action | 本裁定仅解决D-17冲突处理与历史名保留规则方向，不授权代码实施、数据库创建或写入，不改变S2 `NOT_ISSUED`/B-1 `NOT_GRANTED`/五道Gate现状；裁定记录见 `reviewer_packets/20261130_OWNER_DECISION_D17/OWNER_DECISION_D17_20261130.md`（复核仓库commit `261d4b2`）；本行回填时间2026-11-30。 |

### D-18 Brand/MPN Alias 是否共用注册表

| 字段 | 内容 |
|---|---|
| Decision ID | D-18 |
| Source File / Section | `08_DECISION_REGISTER.md` §1.1 早期复核新增决策（D-16…D-30）；`24_OWNER_SIGNOFF_PACKAGE.md` §2.7（`08` D-18；`01` §6.5、`02` §4.4） |
| Original Decision Text | Brand/MPN Alias 是否共用注册表 |
| Topic / Category | 技术；首期必需（身份） |
| Current Status | PROPOSED_NOT_APPROVED |
| Decision Options | A 共用；B 独立注册表 |
| Agent Recommendation | B（Agent 推荐，非 Owner 决定） |
| Recommendation Rationale | 24 §2.7：独立注册表避免命名空间冲突（出处：`08` D-18；`01` §6.5、`02` §4.4）。 |
| Evidence Required | Owner 书面裁定；08 原文/选项；24 §2.7 推荐依据/影响/出处。 |
| Contract Impact | 首期契约：否/间接；08 影响范围：Brand/MPN/身份。 |
| Implementation Gate Impact | Business API 实现前必须 Owner 决定；当前 BUSINESS_API_IMPLEMENTATION_AUTHORIZED=NO；P0_2_CLOSED=NO。 |
| Dependencies | D-02、D-03 |
| Risks / Open Questions | 命名冲突/维护复杂 |
| Owner Decision Question | 请 Owner 在以下选项中裁定：A 共用；B 独立注册表；明确采纳/修改/驳回，并记录理由。Agent 推荐不是 Owner 决定。 |
| Owner Decision | OWNER_DECIDED — B（Brand/MPN Alias使用独立注册表） |
| DECISION_ID | DEC-20261130-D18 |
| Owner Decision Rationale | 裁定内容：Brand Alias与MPN Alias分别维护独立注册表，不共用同一张表。裁定边界：1. Brand Alias与MPN Alias分别维护独立注册表，避免身份命名空间和治理规则混用。2. Brand Alias遵循D-16的作用域规则及D-17的冲突人工裁决、历史名称和有效期规则。3. MPN Alias遵循D-03已裁定的单一全局归一化规则。4. 两者可以复用通用审计及治理机制，但不合并身份语义。5. 本决定不授权数据库迁移、表结构实现、约束创建或生产数据写入。（原文转录自Owner 2026-11-30书面裁定） |
| Follow-up Action | 本裁定仅解决D-18注册表拆分方向，不授权代码实施、数据库创建或写入，不改变S2 `NOT_ISSUED`/B-1 `NOT_GRANTED`/五道Gate现状；裁定记录见 `reviewer_packets/20261130_OWNER_DECISION_D18/OWNER_DECISION_D18_20261130.md`（复核仓库commit `e6d99e5`）；本行回填时间2026-11-30。 |

### D-19 MPN Profile 治理

| 字段 | 内容 |
|---|---|
| Decision ID | D-19 |
| Source File / Section | `08_DECISION_REGISTER.md` §1.1 早期复核新增决策（D-16…D-30）；`24_OWNER_SIGNOFF_PACKAGE.md` §2.7（`08` D-19；`02` §4.3-§4.5） |
| Original Decision Text | MPN Profile 治理 |
| Topic / Category | 技术；首期必需（身份） |
| Current Status | PROPOSED_NOT_APPROVED |
| Decision Options | A 单全局规则；B 通用+按 Brand/厂商 Profile+版本；C 全人工 |
| Agent Recommendation | B（Agent 推荐，非 Owner 决定） |
| Recommendation Rationale | 24 §2.7：通用+Brand/厂商 profile+版本，覆盖厂商差异（出处：`08` D-19；`02` §4.3-§4.5）。 |
| Evidence Required | Owner 书面裁定；08 原文/选项；24 §2.7 推荐依据/影响/出处。 |
| Contract Impact | 首期契约：否/间接；08 影响范围：MPN/身份/API。 |
| Implementation Gate Impact | Business API 实现前必须 Owner 决定；当前 BUSINESS_API_IMPLEMENTATION_AUTHORIZED=NO；P0_2_CLOSED=NO。 |
| Dependencies | D-03 |
| Risks / Open Questions | Profile 维护/版本升级 |
| Owner Decision Question | 请 Owner 在以下选项中裁定：A 单全局规则；B 通用+按 Brand/厂商 Profile+版本；C 全人工；明确采纳/修改/驳回，并记录理由。Agent 推荐不是 Owner 决定。 |
| Owner Decision | OWNER_DECIDED — 由 D-03 覆盖，不单独选择 A/B/C |
| DECISION_ID | DEC-20261129-D19 |
| Owner Decision Rationale | 原件核查结论：核对 `08_DECISION_REGISTER.md` §2.4 第41行与 `24_OWNER_SIGNOFF_PACKAGE.md` §2.7第150行/§4签署栏（D-19行为空白，从未签署）后确认，两份原始来源文件均未发现 Profile 创建、审批、停用、例外等独立治理条款，D-19 的全部内容即为 A/B/C 三选一，与 D-03（MPN 归一化规则）为同一问题的重复登记。结合 D-03=A 的裁定（当前采用 B5 v0.8.1 单一全局规则，不引入厂商 Profile 层），处理为：1. 不再要求 Owner 对 D-19 重复选择 A/B/C。2. 保留 D-19 原始记录、来源和依赖关系，不删除历史记录。3. 记录 D-03 的裁定及其 commit `c782256`，作为 D-19 当前处理依据。4. 未来若提出厂商 Profile，须作为新的独立决策重新提交，不自动恢复 D-19 的 B 选项。5. 不改变 D-04 的其他前置条件，不产生代码、数据库或 S2 实施授权。（原文转录自 Owner 2026-11-29 书面裁定） |
| Follow-up Action | D-19 原始内容（选项/依赖/风险）保留不删除；D-19 不再阻塞 D-04，但 D-04 的 variant_key 具体算法（可验证属性/缺失冲突处理/避免误合并误拆分）仍需 D-04 自身范围内另行解决，不因本次处理自动确定；不授权代码实施、数据库创建或写入；不改变 S2 `NOT_ISSUED`/B-1 `NOT_GRANTED`/五道 Gate 现状；裁定记录见 `reviewer_packets/20261129_OWNER_DECISION_D19/OWNER_DECISION_D19_20261129.md`（复核仓库 commit `4f93be1`）；本行回填时间 2026-11-29。 |

### D-20 低置信度 MPN 能否正式确认

| 字段 | 内容 |
|---|---|
| Decision ID | D-20 |
| Source File / Section | `08_DECISION_REGISTER.md` §1.1 早期复核新增决策（D-16…D-30）；`24_OWNER_SIGNOFF_PACKAGE.md` §2.7（`08` D-20；`02` §4.5） |
| Original Decision Text | 低置信度 MPN 能否正式确认 |
| Topic / Category | 技术 + 业务；首期必需（身份） |
| Current Status | PROPOSED_NOT_APPROVED |
| Decision Options | A 允许 CONFIRMED；B 拒绝；C PENDING+人工 |
| Agent Recommendation | C（Agent 推荐，非 Owner 决定） |
| Recommendation Rationale | 24 §2.7：低置信度仅 PENDING+人工，不自动确认（出处：`08` D-20；`02` §4.5）。 |
| Evidence Required | Owner 书面裁定；08 原文/选项；24 §2.7 推荐依据/影响/出处。 |
| Contract Impact | 首期契约：否/间接；08 影响范围：身份/API。 |
| Implementation Gate Impact | Business API 实现前必须 Owner 决定；当前 BUSINESS_API_IMPLEMENTATION_AUTHORIZED=NO；P0_2_CLOSED=NO。 |
| Dependencies | D-19 |
| Risks / Open Questions | 待确认积压 |
| Owner Decision Question | 请 Owner 在以下选项中裁定：A 允许 CONFIRMED；B 拒绝；C PENDING+人工；明确采纳/修改/驳回，并记录理由。Agent 推荐不是 Owner 决定。 |
| Owner Decision | OWNER_DECIDED — C（PENDING+人工审核） |
| DECISION_ID | DEC-20261130-D20 |
| Owner Decision Rationale | 裁定内容：低置信度MPN不自动确认为正式身份，进入独立待确认队列，须经授权人员人工审核通过后才能转为正式身份。裁定边界：1. 低置信度MPN不得自动确认为正式身份。2. 进入独立待确认队列，保留原始解析结果及必要证据。3. 只有经授权人员审核通过后，才能转为正式身份。4. 审核通过前，不生成正式UID/PBK1，不参与正式身份唯一性约束及正式产品关联。5. 不直接拒绝低置信度数据；待确认积压作为后续运营治理问题处理，不得通过降低确认门槛解决。6. 本决定不构成实现或生产数据写入授权。（原文转录自Owner 2026-11-30书面裁定） |
| Follow-up Action | 本裁定仅解决D-20低置信度MPN处理方向，不授权代码实施、数据库创建或写入，不改变S2 `NOT_ISSUED`/B-1 `NOT_GRANTED`/五道Gate现状；裁定记录见 `reviewer_packets/20261130_OWNER_DECISION_D20/OWNER_DECISION_D20_20261130.md`（复核仓库commit `db304e9`）；本行回填时间2026-11-30。 |

### D-21 正式唯一约束适用状态

| 字段 | 内容 |
|---|---|
| Decision ID | D-21 |
| Source File / Section | `08_DECISION_REGISTER.md` §1.1 早期复核新增决策（D-16…D-30）；`24_OWNER_SIGNOFF_PACKAGE.md` §2.7（`08` D-21；`03` §4.1） |
| Original Decision Text | 正式唯一约束适用状态 |
| Topic / Category | 技术（DB）；首期必需（DB） |
| Current Status | PROPOSED_NOT_APPROVED |
| Decision Options | A 所有状态共享；B 仅 CONFIRMED+ACTIVE |
| Agent Recommendation | B（Agent 推荐，非 Owner 决定） |
| Recommendation Rationale | 24 §2.7：仅 CONFIRMED+ACTIVE 占唯一键，避免 pending 占键（出处：`08` D-21；`03` §4.1）。 |
| Evidence Required | Owner 书面裁定；08 原文/选项；24 §2.7 推荐依据/影响/出处；DDL/约束/迁移/并发验证（V-71…V-107 未执行）。 |
| Contract Impact | 首期契约：否/间接；08 影响范围：DB/Registry。 |
| Implementation Gate Impact | Business API 实现前必须 Owner 决定；当前 BUSINESS_API_IMPLEMENTATION_AUTHORIZED=NO；P0_2_CLOSED=NO。 |
| Dependencies | D-05 |
| Risks / Open Questions | 部分唯一索引/分表复杂度 |
| Owner Decision Question | 请 Owner 在以下选项中裁定：A 所有状态共享；B 仅 CONFIRMED+ACTIVE；明确采纳/修改/驳回，并记录理由。Agent 推荐不是 Owner 决定。 |
| Owner Decision | OWNER_DECIDED — B（仅 CONFIRMED+ACTIVE 参与正式业务自然键唯一性约束） |
| DECISION_ID | DEC-20261129-D21 |
| Owner Decision Rationale | 选择 B：仅 CONFIRMED+ACTIVE 状态的正式产品身份参与业务自然键唯一性约束。候选、待确认、冲突及非 ACTIVE 状态不提前占用正式业务自然键。产品内部 Surrogate ID（product_uid）的唯一性独立于业务状态，持续保持唯一。旧 product_id 与 product_uid 的映射唯一性及历史治理另行定义，不由本决策自动推定。身份由候选状态转为 CONFIRMED + ACTIVE 时，必须执行原子性唯一性检查；发现冲突时进入受控裁决，不得静默覆盖、合并或删除历史身份。具体索引、DDL、分表、迁移及并发实现方案留待后续契约和验证确定。三个附带限制：1. 区分三种唯一性（product_uid 全周期唯一；正式业务自然键仅 CONFIRMED+ACTIVE 唯一；旧ID映射独立定义）。2. 确认操作必须原子化，由数据库约束或等效事务机制保证两个相同自然键候选不能同时成功确认。3. 状态变更规则须明确写入契约（ACTIVE 转 INACTIVE 后原自然键可被占用但历史须保留，重新激活须重新唯一性检查）。（原文转录自 Owner 2026-11-29 书面裁定） |
| Follow-up Action | 本裁定使 D-04、D-06 的「有条件」依赖在原则层面闭环；D-05 方向一致继续有效；D-07 部分闭环（旧ID映射唯一性/历史版本/纠错规则仍需单独定义）；不预设 DDL/索引/分表具体实现；不授权代码实现、建表、数据迁移或数据库写入；不改变 S2 `NOT_ISSUED`/B-1 `NOT_GRANTED`/`STORAGE_AUTHORIZATION NOT_GRANTED`/五道 Gate 现状；裁定记录见 `reviewer_packets/20261129_OWNER_DECISION_D21/OWNER_DECISION_D21_20261129.md`（复核仓库 commit `e6d557b`）；本行回填时间 2026-11-29。 |

### D-22 PENDING_* 键隔离

| 字段 | 内容 |
|---|---|
| Decision ID | D-22 |
| Source File / Section | `08_DECISION_REGISTER.md` §1.1 早期复核新增决策（D-16…D-30）；`24_OWNER_SIGNOFF_PACKAGE.md` §2.7（`08` D-22；`04` §3.1） |
| Original Decision Text | PENDING_* 键隔离 |
| Topic / Category | 技术（DB）；首期必需（DB） |
| Current Status | PROPOSED_NOT_APPROVED |
| Decision Options | A 主表占键；B 独立待确认队列 |
| Agent Recommendation | B（Agent 推荐，非 Owner 决定） |
| Recommendation Rationale | 24 §2.7：pending 独立队列，不生成 uid/pbk1（出处：`08` D-22；`04` §3.1）。 |
| Evidence Required | Owner 书面裁定；08 原文/选项；24 §2.7 推荐依据/影响/出处；DDL/约束/迁移/并发验证（V-71…V-107 未执行）。 |
| Contract Impact | 首期契约：否/间接；08 影响范围：DB/身份。 |
| Implementation Gate Impact | Business API 实现前必须 Owner 决定；当前 BUSINESS_API_IMPLEMENTATION_AUTHORIZED=NO；P0_2_CLOSED=NO。 |
| Dependencies | D-05 |
| Risks / Open Questions | 队列/迁移复杂度 |
| Owner Decision Question | 请 Owner 在以下选项中裁定：A 主表占键；B 独立待确认队列；明确采纳/修改/驳回，并记录理由。Agent 推荐不是 Owner 决定。 |
| Owner Decision | OWNER_DECIDED — B（独立待确认队列） |
| DECISION_ID | DEC-20261129-D22 |
| Owner Decision Rationale | 正式确认的决策方向：1. PENDING_* 记录独立于正式产品身份主表存储。2. 待确认阶段不生成正式 product_uid 或 pbk1。3. 候选记录保留独立记录标识、来源证据及审核历史。4. 候选通过确认流程后，重新执行 D-21 的正式唯一性检查，再进入正式身份主表。5. 如果存在正式身份冲突，进入受控裁决，不得静默合并或覆盖。6. 队列结构、迁移、事务、并发和失败恢复机制留待后续契约及验证确定。影响范围：D-05、D-21 的方向得到进一步落实；D-04、D-06、D-07 的身份治理原则可据此继续闭环复核，但不能据此推定 D-07 的旧 ID 映射细节已经解决。（原文转录自 Owner 2026-11-29 书面裁定） |
| Follow-up Action | 本裁定不预设队列结构/迁移/事务/并发/失败恢复机制的具体设计；不代表 D-07 旧ID映射细节已解决；不授权代码实现/建表/DDL/迁移/写入；不改变 S2 `NOT_ISSUED`/B-1 `NOT_GRANTED`/`STORAGE_AUTHORIZATION NOT_GRANTED`/五道 Gate 现状；裁定记录见 `reviewer_packets/20261129_OWNER_DECISION_D22/OWNER_DECISION_D22_20261129.md`（复核仓库 commit `b5e4357`）；本行回填时间 2026-11-29。 |

### D-23 合并/拆分/normalizer 历史键

| 字段 | 内容 |
|---|---|
| Decision ID | D-23 |
| Source File / Section | `08_DECISION_REGISTER.md` §1.1 早期复核新增决策（D-16…D-30）；`24_OWNER_SIGNOFF_PACKAGE.md` §2.7（`08` D-23；`04` §5） |
| Original Decision Text | 合并/拆分/normalizer 历史键 |
| Topic / Category | 数据迁移；首期必需（兼容） |
| Current Status | PROPOSED_NOT_APPROVED |
| Decision Options | A 删除旧键；B 复用旧键；C alias+谱系保留 |
| Agent Recommendation | C（Agent 推荐，非 Owner 决定） |
| Recommendation Rationale | 24 §2.7：合并/拆分/normalizer 历史键 alias+谱系保留（出处：`08` D-23；`04` §5）。 |
| Evidence Required | Owner 书面裁定；08 原文/选项；24 §2.7 推荐依据/影响/出处；DDL/约束/迁移/并发验证（V-71…V-107 未执行）；OpenAPI/75 矩阵评审。 |
| Contract Impact | 首期契约：是/待契约评审；08 影响范围：DB/API/审计。 |
| Implementation Gate Impact | Business API 实现前必须 Owner 决定；当前 BUSINESS_API_IMPLEMENTATION_AUTHORIZED=NO；P0_2_CLOSED=NO。 Contract Freeze 前需契约/75 矩阵评审；CONTRACT_FROZEN=NO。 |
| Dependencies | D-05、D-06 |
| Risks / Open Questions | 存储/查询复杂 |
| Owner Decision Question | 请 Owner 在以下选项中裁定：A 删除旧键；B 复用旧键；C alias+谱系保留；明确采纳/修改/驳回，并记录理由。Agent 推荐不是 Owner 决定。 |
| Owner Decision | OWNER_DECIDED — C（alias+谱系保留） |
| DECISION_ID | DEC-20261130-D23 |
| Owner Decision Rationale | 裁定内容：合并/拆分或normalizer规则升版产生的历史键，不删除、不复用于其他身份，转为alias保留并保留谱系记录。裁定边界：1. 历史键转为alias保留，不物理删除。2. 历史键不得复用于其他身份，避免错并风险。3. 保留谱系记录，可追溯历史键与当前正式身份之间的关联路径。4. 本裁定方向与D-06、D-07补充裁定的既定原则一致，不产生新的矛盾规则。5. 存储/查询复杂度的具体技术方案本次不裁定，留待后续设计。6. 本决定不构成实现、数据库迁移、表结构创建或生产数据写入的授权。（原文转录自Owner 2026-11-30书面裁定） |
| Follow-up Action | 本裁定仅解决D-23历史键处理方向，不授权代码实施、数据库创建或写入，不改变S2 `NOT_ISSUED`/B-1 `NOT_GRANTED`/五道Gate现状；裁定记录见 `reviewer_packets/20261130_OWNER_DECISION_D23/OWNER_DECISION_D23_20261130.md`（复核仓库commit `a86faa5`）；本行回填时间2026-11-30。 |

### D-24 全局产品跨租户共享

| 字段 | 内容 |
|---|---|
| Decision ID | D-24 |
| Source File / Section | `08_DECISION_REGISTER.md` §1.1 早期复核新增决策（D-16…D-30）；`24_OWNER_SIGNOFF_PACKAGE.md` §2.7（`08` D-24；`06` §8.3-§8.5） |
| Original Decision Text | 全局产品跨租户共享 |
| Topic / Category | 安全/租户隔离；首期必需（访问） |
| Current Status | PROPOSED_NOT_APPROVED |
| Decision Options | A 完全全局；B 每租户独立；C 全局 Canonical+Tenant Access |
| Agent Recommendation | C（Agent 推荐，非 Owner 决定） |
| Recommendation Rationale | 24 §2.7：全局 canonical+tenant access，兼顾复用与隔离（出处：`08` D-24；`06` §8.3-§8.5）。 |
| Evidence Required | Owner 书面裁定；08 原文/选项；24 §2.7 推荐依据/影响/出处；授权/审计/负向测试（V-71…V-107 未执行）；OpenAPI/75 矩阵评审。 |
| Contract Impact | 首期契约：是/待契约评审；08 影响范围：产品/API/安全。 |
| Implementation Gate Impact | Business API 实现前必须 Owner 决定；当前 BUSINESS_API_IMPLEMENTATION_AUTHORIZED=NO；P0_2_CLOSED=NO。 Contract Freeze 前需契约/75 矩阵评审；CONTRACT_FROZEN=NO。 |
| Dependencies | D-05、D-25 |
| Risks / Open Questions | 跨租户泄露/治理 |
| Owner Decision Question | 请 Owner 在以下选项中裁定：A 完全全局；B 每租户独立；C 全局 Canonical+Tenant Access；明确采纳/修改/驳回，并记录理由。Agent 推荐不是 Owner 决定。 |
| Owner Decision | PENDING_OWNER |
| Owner Decision Rationale | （待 Owner 逐项填写） |
| Follow-up Action | Owner 在 08/24 签署栏登记后更新本表；未裁定前保持 PENDING_OWNER，不进入实现、契约冻结或生产。 |

### D-25 Tenant/Organization/ACL 模型

| 字段 | 内容 |
|---|---|
| Decision ID | D-25 |
| Source File / Section | `08_DECISION_REGISTER.md` §1.1 早期复核新增决策（D-16…D-30）；`24_OWNER_SIGNOFF_PACKAGE.md` §2.7（`08` D-25；`10` §9） |
| Original Decision Text | Tenant/Organization/ACL 模型 |
| Topic / Category | 安全/租户隔离；首期必需（tenant-only） |
| Current Status | PROPOSED_NOT_APPROVED |
| Decision Options | A 仅 tenant；B tenant+organization 层级；C 仅 organization |
| Agent Recommendation | A（Organization 延后）（Agent 推荐，非 Owner 决定） |
| Recommendation Rationale | 24 §2.7：首期 tenant-only，Organization 延后，避免过度设计（出处：`08` D-25；`10` §9）。 |
| Evidence Required | Owner 书面裁定；08 原文/选项；24 §2.7 推荐依据/影响/出处；授权/审计/负向测试（V-71…V-107 未执行）。 |
| Contract Impact | 首期契约：否/间接；08 影响范围：API/DB/安全。 |
| Implementation Gate Impact | Business API 实现前必须 Owner 决定；当前 BUSINESS_API_IMPLEMENTATION_AUTHORIZED=NO；P0_2_CLOSED=NO。 |
| Dependencies | D-29 |
| Risks / Open Questions | 未来组织层级需回填/迁移 |
| Owner Decision Question | 请 Owner 在以下选项中裁定：A 仅 tenant；B tenant+organization 层级；C 仅 organization；明确采纳/修改/驳回，并记录理由。Agent 推荐不是 Owner 决定。 |
| Owner Decision | PENDING_OWNER |
| Owner Decision Rationale | （待 Owner 逐项填写） |
| Follow-up Action | Owner 在 08/24 签署栏登记后更新本表；未裁定前保持 PENDING_OWNER，不进入实现、契约冻结或生产。 |

### D-26 私有 PDF/解析/证据边界

| 字段 | 内容 |
|---|---|
| Decision ID | D-26 |
| Source File / Section | `08_DECISION_REGISTER.md` §1.1 早期复核新增决策（D-16…D-30）；`24_OWNER_SIGNOFF_PACKAGE.md` §2.7（`08` D-26；`06` §8.5） |
| Original Decision Text | 私有 PDF/解析/证据边界 |
| Topic / Category | 安全/租户隔离；首期必需（私有数据） |
| Current Status | PROPOSED_NOT_APPROVED |
| Decision Options | A 全部共享；B 默认私有+显式共享；C 全部私有 |
| Agent Recommendation | B（Agent 推荐，非 Owner 决定） |
| Recommendation Rationale | 24 §2.7：私有默认+显式共享，满足合规（出处：`08` D-26；`06` §8.5）。 |
| Evidence Required | Owner 书面裁定；08 原文/选项；24 §2.7 推荐依据/影响/出处；授权/审计/负向测试（V-71…V-107 未执行）。 |
| Contract Impact | 首期契约：否/间接；08 影响范围：数据/API/安全。 |
| Implementation Gate Impact | Business API 实现前必须 Owner 决定；当前 BUSINESS_API_IMPLEMENTATION_AUTHORIZED=NO；P0_2_CLOSED=NO。 |
| Dependencies | D-24、D-34 |
| Risks / Open Questions | 客户授权/合规 |
| Owner Decision Question | 请 Owner 在以下选项中裁定：A 全部共享；B 默认私有+显式共享；C 全部私有；明确采纳/修改/驳回，并记录理由。Agent 推荐不是 Owner 决定。 |
| Owner Decision | PENDING_OWNER |
| Owner Decision Rationale | （待 Owner 逐项填写） |
| Follow-up Action | Owner 在 08/24 签署栏登记后更新本表；未裁定前保持 PENDING_OWNER，不进入实现、契约冻结或生产。 |

### D-27 客户确认与全局治理

| 字段 | 内容 |
|---|---|
| Decision ID | D-27 |
| Source File / Section | `08_DECISION_REGISTER.md` §1.1 早期复核新增决策（D-16…D-30）；`24_OWNER_SIGNOFF_PACKAGE.md` §2.7（`08` D-27；`03` §4.4） |
| Original Decision Text | 客户确认与全局治理 |
| Topic / Category | 安全/租户隔离；首期必需（治理） |
| Current Status | PROPOSED_NOT_APPROVED |
| Decision Options | A 单客户可改全局；B 客户确认仅本租户+全局独立治理；C 全局投票 |
| Agent Recommendation | B（Agent 推荐，非 Owner 决定） |
| Recommendation Rationale | 24 §2.7：客户确认仅本租户，全局规则独立治理（出处：`08` D-27；`03` §4.4）。 |
| Evidence Required | Owner 书面裁定；08 原文/选项；24 §2.7 推荐依据/影响/出处；授权/审计/负向测试（V-71…V-107 未执行）。 |
| Contract Impact | 首期契约：否/间接；08 影响范围：产品/治理。 |
| Implementation Gate Impact | Business API 实现前必须 Owner 决定；当前 BUSINESS_API_IMPLEMENTATION_AUTHORIZED=NO；P0_2_CLOSED=NO。 |
| Dependencies | D-24、D-41 |
| Risks / Open Questions | 治理流程成本 |
| Owner Decision Question | 请 Owner 在以下选项中裁定：A 单客户可改全局；B 客户确认仅本租户+全局独立治理；C 全局投票；明确采纳/修改/驳回，并记录理由。Agent 推荐不是 Owner 决定。 |
| Owner Decision | PENDING_OWNER |
| Owner Decision Rationale | （待 Owner 逐项填写） |
| Follow-up Action | Owner 在 08/24 签署栏登记后更新本表；未裁定前保持 PENDING_OWNER，不进入实现、契约冻结或生产。 |

### D-28 404/403 存在性泄露策略

| 字段 | 内容 |
|---|---|
| Decision ID | D-28 |
| Source File / Section | `08_DECISION_REGISTER.md` §1.1 早期复核新增决策（D-16…D-30）；`24_OWNER_SIGNOFF_PACKAGE.md` §2.7（`08` D-28；`06` §8.7） |
| Original Decision Text | 404/403 存在性泄露策略 |
| Topic / Category | 安全；首期必需（API） |
| Current Status | PROPOSED_NOT_APPROVED |
| Decision Options | A 一律 404；B 一律 403；C 按可见性分级 |
| Agent Recommendation | C（需安全评审）（Agent 推荐，非 Owner 决定） |
| Recommendation Rationale | 24 §2.7：按可见性分级 404/403，防枚举（出处：`08` D-28；`06` §8.7）。 |
| Evidence Required | Owner 书面裁定；08 原文/选项；24 §2.7 推荐依据/影响/出处；授权/审计/负向测试（V-71…V-107 未执行）。 |
| Contract Impact | 首期契约：否/间接；08 影响范围：API/安全。 |
| Implementation Gate Impact | Business API 实现前必须 Owner 决定；当前 BUSINESS_API_IMPLEMENTATION_AUTHORIZED=NO；P0_2_CLOSED=NO。 |
| Dependencies | D-24、D-34 |
| Risks / Open Questions | 存在性泄露/可诊断性 |
| Owner Decision Question | 请 Owner 在以下选项中裁定：A 一律 404；B 一律 403；C 按可见性分级；明确采纳/修改/驳回，并记录理由。Agent 推荐不是 Owner 决定。 |
| Owner Decision | OWNER_DECIDED — B（一律403，阶段性简化，不依赖D-24/D-34） |
| DECISION_ID | DEC-20261201-D28 |
| Owner Decision Rationale | 裁定内容：当前单租户对接阶段，Morrishk调用product.read/evidence.read时，无权限、资源不存在、越权访问等情形统一返回403，不区分404/403以防止枚举探测。裁定边界：1. 本裁定不依赖D-24（全局产品跨租户共享）、D-34（Resource Access Policy与allow/deny语义）——两项均未裁定，刻意绕开该依赖，采用阶段性简化方案。2. "一律403"是当前单租户、两个只读scope场景下的简化选择，不代表否定Agent原推荐C（按可见性分级）方向，完整可见性分级逻辑留待D-24/D-34正式裁定后重新评估。3. 仅适用于Morrishk↔Ds Bit最小对接场景，不代表Business API全局错误处理策略已最终确定。4. 不构成API实现授权、契约冻结或生产部署授权。（原文转录自Owner 2026-12-01书面裁定） |
| Follow-up Action | 本裁定对应`MORRISHK_DSBIT_MIN_INTEGRATION_SCOPE_v2`（commit `e399950`）§7.1"必须裁定"清单项；不授权代码实施、数据库创建或写入，不改变S2 `NOT_ISSUED`/B-1 `NOT_GRANTED`/五道Gate现状；裁定记录见 `reviewer_packets/20261201_OWNER_DECISION_D28/OWNER_DECISION_D28_20261201.md`（复核仓库commit `6b531e5`）；本行回填时间2026-12-01。 |

### D-29 单租户假设

| 字段 | 内容 |
|---|---|
| Decision ID | D-29 |
| Source File / Section | `08_DECISION_REGISTER.md` §1.1 早期复核新增决策（D-16…D-30）；`24_OWNER_SIGNOFF_PACKAGE.md` §2.7（`08` D-29；`10` §1） |
| Original Decision Text | 单租户假设 |
| Topic / Category | 业务 + 技术；首期必需（策略） |
| Current Status | PROPOSED_NOT_APPROVED |
| Decision Options | A 明确单租户；B 直接多租户；C 首期单 Tenant+Site/Client 预留 |
| Agent Recommendation | C（Morrishk-first）（Agent 推荐，非 Owner 决定） |
| Recommendation Rationale | 24 §2.7：Morrishk-first+Site/Client 预留，控制首期范围（出处：`08` D-29；`10` §1）。 |
| Evidence Required | Owner 书面裁定；08 原文/选项；24 §2.7 推荐依据/影响/出处。 |
| Contract Impact | 首期契约：否/间接；08 影响范围：架构/API/DB。 |
| Implementation Gate Impact | Business API 实现前必须 Owner 决定；当前 BUSINESS_API_IMPLEMENTATION_AUTHORIZED=NO；P0_2_CLOSED=NO。 |
| Dependencies | D-08、D-09 |
| Risks / Open Questions | 未来扩展返工 |
| Owner Decision Question | 请 Owner 在以下选项中裁定：A 明确单租户；B 直接多租户；C 首期单 Tenant+Site/Client 预留；明确采纳/修改/驳回，并记录理由。Agent 推荐不是 Owner 决定。 |
| Owner Decision | OWNER_DECIDED — A（明确单租户，不预留多租户扩展空间） |
| DECISION_ID | DEC-20261201-D29 |
| Owner Decision Rationale | 裁定内容：Ds Bit当前阶段仅服务Morrishk，按单租户业务架构设计，不预留多租户、Site多站点及相关扩展模型。裁定边界：1. Ds Bit当前阶段仅服务Morrishk。2. 不预留多租户、Site多站点及相关扩展模型。3. OAuth Client身份仅用于识别和授权Morrishk调用方，不因此建立Tenant/Site抽象。4. D-16保留未来TENANT Alias的方向性裁定不变，但不要求当前建立Tenant模型。5. 未来出现真实多租户或多站点需求时，重新评估并履行相应治理决策。6. 不构成API实现、数据库迁移或生产部署授权。选择A而非Agent原推荐C的原因：`MORRISHK_DSBIT_MIN_INTEGRATION_SCOPE_v2`（commit `e399950`）§6已答复"不预留多租户扩展空间"，本裁定与之统一。（原文转录自Owner 2026-12-01书面裁定） |
| Follow-up Action | 本裁定对应Scope v2 §7.1"必须裁定"清单项；不授权代码实施、数据库创建或写入，不改变S2 `NOT_ISSUED`/B-1 `NOT_GRANTED`/五道Gate现状；裁定记录见 `reviewer_packets/20261201_OWNER_DECISION_D29/OWNER_DECISION_D29_20261201.md`（复核仓库commit `aac5883`）；本行回填时间2026-12-01。 |

### D-30 OAuth Scope 与 Tenant ACL 组合

| 字段 | 内容 |
|---|---|
| Decision ID | D-30 |
| Source File / Section | `08_DECISION_REGISTER.md` §1.1 早期复核新增决策（D-16…D-30）；`24_OWNER_SIGNOFF_PACKAGE.md` §2.7（`08` D-30；`06` §8.3） |
| Original Decision Text | OAuth Scope 与 Tenant ACL 组合 |
| Topic / Category | 安全/租户隔离；首期必需（授权） |
| Current Status | PROPOSED_NOT_APPROVED |
| Decision Options | A 仅 scope；B 仅 ACL；C scope AND tenant ACL AND site binding AND resource policy |
| Agent Recommendation | C（四因子）（Agent 推荐，非 Owner 决定） |
| Recommendation Rationale | 24 §2.7：四因子授权，scope 不替代 ACL/绑定/资源策略（出处：`08` D-30；`06` §8.3）。 |
| Evidence Required | Owner 书面裁定；08 原文/选项；24 §2.7 推荐依据/影响/出处；授权/审计/负向测试（V-71…V-107 未执行）。 |
| Contract Impact | 首期契约：否/间接；08 影响范围：授权/API/安全。 |
| Implementation Gate Impact | Business API 实现前必须 Owner 决定；当前 BUSINESS_API_IMPLEMENTATION_AUTHORIZED=NO；P0_2_CLOSED=NO。 |
| Dependencies | D-24、D-32、D-34 |
| Risks / Open Questions | 多重校验复杂度/性能 |
| Owner Decision Question | 请 Owner 在以下选项中裁定：A 仅 scope；B 仅 ACL；C scope AND tenant ACL AND site binding AND resource policy；明确采纳/修改/驳回，并记录理由。Agent 推荐不是 Owner 决定。 |
| Owner Decision | PENDING_OWNER |
| Owner Decision Rationale | （待 Owner 逐项填写） |
| Follow-up Action | Owner 在 08/24 签署栏登记后更新本表；未裁定前保持 PENDING_OWNER，不进入实现、契约冻结或生产。 |

### D-31 Tenant/Site/OAuth Client 首期边界

| 字段 | 内容 |
|---|---|
| Decision ID | D-31 |
| Source File / Section | `08_DECISION_REGISTER.md` §1.2 R2 首期/预留/延后决策（D-31…D-40）；`24_OWNER_SIGNOFF_PACKAGE.md` §2.7（`08` D-31；`06` §8.1） |
| Original Decision Text | Tenant/Site/OAuth Client 首期边界 |
| Topic / Category | 安全/租户隔离；首期必需 |
| Current Status | PROPOSED_NOT_APPROVED |
| Decision Options | A 仅 tenant；B tenant+site+client 三实体；C 仅 client |
| Agent Recommendation | B（Agent 推荐，非 Owner 决定） |
| Recommendation Rationale | 24 §2.7：三实体边界清晰，支撑单 Site 首期（出处：`08` D-31；`06` §8.1）。 |
| Evidence Required | Owner 书面裁定；08 原文/选项；24 §2.7 推荐依据/影响/出处；OpenAPI/75 矩阵评审。 |
| Contract Impact | 首期契约：是/待契约评审；08 影响范围：架构/API/DB。 |
| Implementation Gate Impact | Business API 实现前必须 Owner 决定；当前 BUSINESS_API_IMPLEMENTATION_AUTHORIZED=NO；P0_2_CLOSED=NO。 Contract Freeze 前需契约/75 矩阵评审；CONTRACT_FROZEN=NO。 |
| Dependencies | D-29 |
| Risks / Open Questions | 实体多导致过度设计；少建则未来返工 |
| Owner Decision Question | 请 Owner 在以下选项中裁定：A 仅 tenant；B tenant+site+client 三实体；C 仅 client；明确采纳/修改/驳回，并记录理由。Agent 推荐不是 Owner 决定。 |
| Owner Decision | PENDING_OWNER |
| Owner Decision Rationale | （待 Owner 逐项填写） |
| Follow-up Action | Owner 在 08/24 签署栏登记后更新本表；未裁定前保持 PENDING_OWNER，不进入实现、契约冻结或生产。 |

### D-32 Site-to-Tenant Binding 与 OAuth Client 绑定

| 字段 | 内容 |
|---|---|
| Decision ID | D-32 |
| Source File / Section | `08_DECISION_REGISTER.md` §1.2 R2 首期/预留/延后决策（D-31…D-40）；`24_OWNER_SIGNOFF_PACKAGE.md` §2.7（`08` D-32；`06` §7-§8.2） |
| Original Decision Text | Site-to-Tenant Binding 与 OAuth Client 绑定 |
| Topic / Category | 安全/租户隔离；首期必需 |
| Current Status | PROPOSED_NOT_APPROVED |
| Decision Options | A token 只绑 tenant；B token 绑 tenant+site+client 且 site 属于 tenant；C 由 client 隐式推导 |
| Agent Recommendation | B（Agent 推荐，非 Owner 决定） |
| Recommendation Rationale | 24 §2.7：token 绑 tenant+site+client，防跨租户/跨站（出处：`08` D-32；`06` §7-§8.2）。 |
| Evidence Required | Owner 书面裁定；08 原文/选项；24 §2.7 推荐依据/影响/出处；授权/审计/负向测试（V-71…V-107 未执行）；OpenAPI/75 矩阵评审。 |
| Contract Impact | 首期契约：是/待契约评审；08 影响范围：授权/API/安全。 |
| Implementation Gate Impact | Business API 实现前必须 Owner 决定；当前 BUSINESS_API_IMPLEMENTATION_AUTHORIZED=NO；P0_2_CLOSED=NO。 Contract Freeze 前需契约/75 矩阵评审；CONTRACT_FROZEN=NO。 |
| Dependencies | D-31 |
| Risks / Open Questions | 绑定校验遗漏导致跨租户 |
| Owner Decision Question | 请 Owner 在以下选项中裁定：A token 只绑 tenant；B token 绑 tenant+site+client 且 site 属于 tenant；C 由 client 隐式推导；明确采纳/修改/驳回，并记录理由。Agent 推荐不是 Owner 决定。 |
| Owner Decision | PENDING_OWNER |
| Owner Decision Rationale | （待 Owner 逐项填写） |
| Follow-up Action | Owner 在 08/24 签署栏登记后更新本表；未裁定前保持 PENDING_OWNER，不进入实现、契约冻结或生产。 |

### D-33 Tenant Product Access 模型与访问级别

| 字段 | 内容 |
|---|---|
| Decision ID | D-33 |
| Source File / Section | `08_DECISION_REGISTER.md` §1.2 R2 首期/预留/延后决策（D-31…D-40）；`24_OWNER_SIGNOFF_PACKAGE.md` §2.7（`08` D-33；`06` §8.1） |
| Original Decision Text | Tenant Product Access 模型与访问级别 |
| Topic / Category | 安全/租户隔离；首期必需 |
| Current Status | PROPOSED_NOT_APPROVED |
| Decision Options | A 布尔可见；B QUERYABLE/EXECUTABLE 分级；C 完全继承合同 |
| Agent Recommendation | B（Agent 推荐，非 Owner 决定） |
| Recommendation Rationale | 24 §2.7：QUERYABLE/EXECUTABLE 分级，表达访问差异（出处：`08` D-33；`06` §8.1）。 |
| Evidence Required | Owner 书面裁定；08 原文/选项；24 §2.7 推荐依据/影响/出处；授权/审计/负向测试（V-71…V-107 未执行）；OpenAPI/75 矩阵评审。 |
| Contract Impact | 首期契约：是/待契约评审；08 影响范围：产品/API/安全。 |
| Implementation Gate Impact | Business API 实现前必须 Owner 决定；当前 BUSINESS_API_IMPLEMENTATION_AUTHORIZED=NO；P0_2_CLOSED=NO。 Contract Freeze 前需契约/75 矩阵评审；CONTRACT_FROZEN=NO。 |
| Dependencies | D-24、D-31 |
| Risks / Open Questions | 级别语义不清导致授权争议 |
| Owner Decision Question | 请 Owner 在以下选项中裁定：A 布尔可见；B QUERYABLE/EXECUTABLE 分级；C 完全继承合同；明确采纳/修改/驳回，并记录理由。Agent 推荐不是 Owner 决定。 |
| Owner Decision | PENDING_OWNER |
| Owner Decision Rationale | （待 Owner 逐项填写） |
| Follow-up Action | Owner 在 08/24 签署栏登记后更新本表；未裁定前保持 PENDING_OWNER，不进入实现、契约冻结或生产。 |

### D-34 Resource Access Policy 与 allow/deny 语义

| 字段 | 内容 |
|---|---|
| Decision ID | D-34 |
| Source File / Section | `08_DECISION_REGISTER.md` §1.2 R2 首期/预留/延后决策（D-31…D-40）；`24_OWNER_SIGNOFF_PACKAGE.md` §2.7（`08` D-34；`06` §8.5） |
| Original Decision Text | Resource Access Policy 与 allow/deny 语义 |
| Topic / Category | 安全/租户隔离；首期必需 |
| Current Status | PROPOSED_NOT_APPROVED |
| Decision Options | A 仅 ACL；B ACL+资源可见性(public/shared/private)；C 全部公开 |
| Agent Recommendation | B（Agent 推荐，非 Owner 决定） |
| Recommendation Rationale | 24 §2.7：ACL+资源可见性，保护私有证据（出处：`08` D-34；`06` §8.5）。 |
| Evidence Required | Owner 书面裁定；08 原文/选项；24 §2.7 推荐依据/影响/出处；授权/审计/负向测试（V-71…V-107 未执行）；OpenAPI/75 矩阵评审。 |
| Contract Impact | 首期契约：是/待契约评审；08 影响范围：证据/API/安全。 |
| Implementation Gate Impact | Business API 实现前必须 Owner 决定；当前 BUSINESS_API_IMPLEMENTATION_AUTHORIZED=NO；P0_2_CLOSED=NO。 Contract Freeze 前需契约/75 矩阵评审；CONTRACT_FROZEN=NO。 |
| Dependencies | D-24、D-31、D-33 |
| Risks / Open Questions | 私有证据泄露或过度过滤 |
| Owner Decision Question | 请 Owner 在以下选项中裁定：A 仅 ACL；B ACL+资源可见性(public/shared/private)；C 全部公开；明确采纳/修改/驳回，并记录理由。Agent 推荐不是 Owner 决定。 |
| Owner Decision | PENDING_OWNER |
| Owner Decision Rationale | （待 Owner 逐项填写） |
| Follow-up Action | Owner 在 08/24 签署栏登记后更新本表；未裁定前保持 PENDING_OWNER，不进入实现、契约冻结或生产。 |

### D-35 Organization Tree

| 字段 | 内容 |
|---|---|
| Decision ID | D-35 |
| Source File / Section | `08_DECISION_REGISTER.md` §1.2 R2 首期/预留/延后决策（D-31…D-40）；`24_OWNER_SIGNOFF_PACKAGE.md` §2.7（`08` D-35；`10` §9） |
| Original Decision Text | Organization Tree |
| Topic / Category | 业务 + 架构；明确延后 |
| Current Status | PROPOSED_NOT_APPROVED |
| Decision Options | A 不建（延后）；B 现在建；C tenant 内轻量 org |
| Agent Recommendation | A（Agent 推荐，非 Owner 决定） |
| Recommendation Rationale | 24 §2.7：首期无多组织需求，延后避免回填（出处：`08` D-35；`10` §9）。 |
| Evidence Required | Owner 书面裁定；08 原文/选项；24 §2.7 推荐依据/影响/出处；Owner 对延后/预留范围的明确确认；首期不实现。 |
| Contract Impact | 首期不涉及（明确延后/预留）；若未来启用需重新评审。 |
| Implementation Gate Impact | 首期不实现；Owner 需确认延后/预留边界；不阻塞首期签署，但必须登记。 |
| Dependencies | D-25 |
| Risks / Open Questions | 未来多组织需求需回填/迁移 |
| Owner Decision Question | 请 Owner 在以下选项中裁定：A 不建（延后）；B 现在建；C tenant 内轻量 org；明确采纳/修改/驳回，并记录理由。Agent 推荐不是 Owner 决定。 |
| Owner Decision | PENDING_OWNER |
| Owner Decision Rationale | （待 Owner 逐项填写） |
| Follow-up Action | Owner 在 08/24 签署栏登记后更新本表；未裁定前保持 PENDING_OWNER，不进入实现、契约冻结或生产。 |

### D-36 复杂权限继承（角色/策略树）

| 字段 | 内容 |
|---|---|
| Decision ID | D-36 |
| Source File / Section | `08_DECISION_REGISTER.md` §1.2 R2 首期/预留/延后决策（D-31…D-40）；`24_OWNER_SIGNOFF_PACKAGE.md` §2.7（`08` D-36；`10` §9） |
| Original Decision Text | 复杂权限继承（角色/策略树） |
| Topic / Category | 安全/架构；明确延后 |
| Current Status | PROPOSED_NOT_APPROVED |
| Decision Options | A 不做（延后）；B 现在建；C 扁平角色 |
| Agent Recommendation | A（Agent 推荐，非 Owner 决定） |
| Recommendation Rationale | 24 §2.7：四因子足够，复杂继承延后（出处：`08` D-36；`10` §9）。 |
| Evidence Required | Owner 书面裁定；08 原文/选项；24 §2.7 推荐依据/影响/出处；Owner 对延后/预留范围的明确确认；首期不实现。 |
| Contract Impact | 首期不涉及（明确延后/预留）；若未来启用需重新评审。 |
| Implementation Gate Impact | 首期不实现；Owner 需确认延后/预留边界；不阻塞首期签署，但必须登记。 |
| Dependencies | D-15、D-35 |
| Risks / Open Questions | 未来策略引擎需重做 |
| Owner Decision Question | 请 Owner 在以下选项中裁定：A 不做（延后）；B 现在建；C 扁平角色；明确采纳/修改/驳回，并记录理由。Agent 推荐不是 Owner 决定。 |
| Owner Decision | PENDING_OWNER |
| Owner Decision Rationale | （待 Owner 逐项填写） |
| Follow-up Action | Owner 在 08/24 签署栏登记后更新本表；未裁定前保持 PENDING_OWNER，不进入实现、契约冻结或生产。 |

### D-37 计费/订阅

| 字段 | 内容 |
|---|---|
| Decision ID | D-37 |
| Source File / Section | `08_DECISION_REGISTER.md` §1.2 R2 首期/预留/延后决策（D-31…D-40）；`24_OWNER_SIGNOFF_PACKAGE.md` §2.7（`08` D-37；`10` §9） |
| Original Decision Text | 计费/订阅 |
| Topic / Category | 商业/架构；明确延后 |
| Current Status | PROPOSED_NOT_APPROVED |
| Decision Options | A 不做（延后）；B 现在设计；C 外部系统 |
| Agent Recommendation | A（外部系统另行评估）（Agent 推荐，非 Owner 决定） |
| Recommendation Rationale | 24 §2.7：非本期商业范围，计费延后（出处：`08` D-37；`10` §9）。 |
| Evidence Required | Owner 书面裁定；08 原文/选项；24 §2.7 推荐依据/影响/出处；Owner 对延后/预留范围的明确确认；首期不实现。 |
| Contract Impact | 首期不涉及（明确延后/预留）；若未来启用需重新评审。 |
| Implementation Gate Impact | 首期不实现；Owner 需确认延后/预留边界；不阻塞首期签署，但必须登记。 |
| Dependencies | 无（外部系统另行评估） |
| Risks / Open Questions | 商业模型未定，过早耦合 |
| Owner Decision Question | 请 Owner 在以下选项中裁定：A 不做（延后）；B 现在设计；C 外部系统；明确采纳/修改/驳回，并记录理由。Agent 推荐不是 Owner 决定。 |
| Owner Decision | PENDING_OWNER |
| Owner Decision Rationale | （待 Owner 逐项填写） |
| Follow-up Action | Owner 在 08/24 签署栏登记后更新本表；未裁定前保持 PENDING_OWNER，不进入实现、契约冻结或生产。 |

### D-38 跨租户协作/共享

| 字段 | 内容 |
|---|---|
| Decision ID | D-38 |
| Source File / Section | `08_DECISION_REGISTER.md` §1.2 R2 首期/预留/延后决策（D-31…D-40）；`24_OWNER_SIGNOFF_PACKAGE.md` §2.7（`08` D-38；`10` §9） |
| Original Decision Text | 跨租户协作/共享 |
| Topic / Category | 安全/租户隔离；明确延后 |
| Current Status | PROPOSED_NOT_APPROVED |
| Decision Options | A 首期禁止（延后）；B 现在设计；C 仅公开数据共享 |
| Agent Recommendation | A（Agent 推荐，非 Owner 决定） |
| Recommendation Rationale | 24 §2.7：无客户需求且风险高，跨租户共享延后（出处：`08` D-38；`10` §9）。 |
| Evidence Required | Owner 书面裁定；08 原文/选项；24 §2.7 推荐依据/影响/出处；Owner 对延后/预留范围的明确确认；首期不实现。 |
| Contract Impact | 首期不涉及（明确延后/预留）；若未来启用需重新评审。 |
| Implementation Gate Impact | 首期不实现；Owner 需确认延后/预留边界；不阻塞首期签署，但必须登记。 |
| Dependencies | D-24、D-26 |
| Risks / Open Questions | 高安全风险；授权/撤回复杂 |
| Owner Decision Question | 请 Owner 在以下选项中裁定：A 首期禁止（延后）；B 现在设计；C 仅公开数据共享；明确采纳/修改/驳回，并记录理由。Agent 推荐不是 Owner 决定。 |
| Owner Decision | PENDING_OWNER |
| Owner Decision Rationale | （待 Owner 逐项填写） |
| Follow-up Action | Owner 在 08/24 签署栏登记后更新本表；未裁定前保持 PENDING_OWNER，不进入实现、契约冻结或生产。 |

### D-39 多 Site 运营

| 字段 | 内容 |
|---|---|
| Decision ID | D-39 |
| Source File / Section | `08_DECISION_REGISTER.md` §1.2 R2 首期/预留/延后决策（D-31…D-40）；`24_OWNER_SIGNOFF_PACKAGE.md` §2.7（`08` D-39；`10` §8） |
| Original Decision Text | 多 Site 运营 |
| Topic / Category | 架构；架构预留（多 Site 不启用） |
| Current Status | PROPOSED_NOT_APPROVED |
| Decision Options | A 只启用一个 site；B 现在多 site；C 预留多 site+单站点启用 |
| Agent Recommendation | C（Agent 推荐，非 Owner 决定） |
| Recommendation Rationale | 24 §2.7：字段预留、单 Site 启用，支持未来多 Site（出处：`08` D-39；`10` §8）。 |
| Evidence Required | Owner 书面裁定；08 原文/选项；24 §2.7 推荐依据/影响/出处；Owner 对延后/预留范围的明确确认；首期不实现。 |
| Contract Impact | 首期不涉及（明确延后/预留）；若未来启用需重新评审。 |
| Implementation Gate Impact | 首期不实现；Owner 需确认延后/预留边界；不阻塞首期签署，但必须登记。 |
| Dependencies | D-25、D-31 |
| Risks / Open Questions | 预留字段误用导致越权 |
| Owner Decision Question | 请 Owner 在以下选项中裁定：A 只启用一个 site；B 现在多 site；C 预留多 site+单站点启用；明确采纳/修改/驳回，并记录理由。Agent 推荐不是 Owner 决定。 |
| Owner Decision | PENDING_OWNER |
| Owner Decision Rationale | （待 Owner 逐项填写） |
| Follow-up Action | Owner 在 08/24 签署栏登记后更新本表；未裁定前保持 PENDING_OWNER，不进入实现、契约冻结或生产。 |

### D-40 第三方 OAuth Client / 多客户端治理

| 字段 | 内容 |
|---|---|
| Decision ID | D-40 |
| Source File / Section | `08_DECISION_REGISTER.md` §1.2 R2 首期/预留/延后决策（D-31…D-40）；`24_OWNER_SIGNOFF_PACKAGE.md` §2.7（`08` D-40；`10` §8） |
| Original Decision Text | 第三方 OAuth Client / 多客户端治理 |
| Topic / Category | 安全/运维；架构预留（仅自有 client） |
| Current Status | PROPOSED_NOT_APPROVED |
| Decision Options | A 只自有 client；B 开放注册；C 预留 client 注册/治理 |
| Agent Recommendation | A（C 为预留方向）（Agent 推荐，非 Owner 决定） |
| Recommendation Rationale | 24 §2.7：首期仅自有 client，注册治理预留（出处：`08` D-40；`10` §8）。 |
| Evidence Required | Owner 书面裁定；08 原文/选项；24 §2.7 推荐依据/影响/出处；Owner 对延后/预留范围的明确确认；首期不实现。 |
| Contract Impact | 首期不涉及（明确延后/预留）；若未来启用需重新评审。 |
| Implementation Gate Impact | 首期不实现；Owner 需确认延后/预留边界；不阻塞首期签署，但必须登记。 |
| Dependencies | D-30、D-32 |
| Risks / Open Questions | 客户端治理缺失导致凭证滥用 |
| Owner Decision Question | 请 Owner 在以下选项中裁定：A 只自有 client；B 开放注册；C 预留 client 注册/治理；明确采纳/修改/驳回，并记录理由。Agent 推荐不是 Owner 决定。 |
| Owner Decision | PENDING_OWNER |
| Owner Decision Rationale | （待 Owner 逐项填写） |
| Follow-up Action | Owner 在 08/24 签署栏登记后更新本表；未裁定前保持 PENDING_OWNER，不进入实现、契约冻结或生产。 |

### D-41 Tenant Assertion 模型与首期 Morrishk 可提交范围

| 字段 | 内容 |
|---|---|
| Decision ID | D-41 |
| Source File / Section | `08_DECISION_REGISTER.md` §1.2.1 R2.1/R2.2 定点修订新增决策（D-41…D-49）；`24_OWNER_SIGNOFF_PACKAGE.md` §2.7（`08` D-41；`03` §4.4；`06` §8.11） |
| Original Decision Text | Tenant Assertion 模型与首期 Morrishk 可提交范围 |
| Topic / Category | 业务 + 治理；首期必需（治理） |
| Current Status | PROPOSED_NOT_APPROVED |
| Decision Options | A 客户确认即写全局；B 客户断言仅本租户 + 四角色审批链；C 不允许客户提交 |
| Agent Recommendation | B（Agent 推荐，非 Owner 决定） |
| Recommendation Rationale | 24 §2.7：客户断言仅本租户+四角色审批链，防客户直写全局（出处：`08` D-41；`03` §4.4；`06` §8.11）。 |
| Evidence Required | Owner 书面裁定；08 原文/选项；24 §2.7 推荐依据/影响/出处；授权/审计/负向测试（V-71…V-107 未执行）；OpenAPI/75 矩阵评审。 |
| Contract Impact | 首期契约：是/待契约评审；08 影响范围：身份/治理/API。 |
| Implementation Gate Impact | Business API 实现前必须 Owner 决定；当前 BUSINESS_API_IMPLEMENTATION_AUTHORIZED=NO；P0_2_CLOSED=NO。 Contract Freeze 前需契约/75 矩阵评审；CONTRACT_FROZEN=NO。 |
| Dependencies | D-15、D-24、D-27 |
| Risks / Open Questions | 断言积压；与全局裁决状态混淆 |
| Owner Decision Question | 请 Owner 在以下选项中裁定：A 客户确认即写全局；B 客户断言仅本租户 + 四角色审批链；C 不允许客户提交；明确采纳/修改/驳回，并记录理由。Agent 推荐不是 Owner 决定。 |
| Owner Decision | OWNER_DECIDED — C（当前阶段不允许客户提交Tenant Assertion） |
| DECISION_ID | DEC-20261201-D41 |
| Owner Decision Rationale | 裁定内容：Morrishk首期Business API仅开放product.read和evidence.read两个只读scope，不提供Tenant Assertion提交、产品身份修改或确认类写操作。裁定边界：1. Morrishk首期Business API仅开放product.read和evidence.read。2. 不提供Tenant Assertion提交、产品身份修改或确认类写操作。3. 不建立当前阶段的客户断言提交及审批机制。4. 不允许Morrishk通过API提交客户断言或直接影响全局产品身份。5. 本决定仅限定当前Morrishk对接范围，不永久禁止未来其他业务场景提交客户断言。6. 将来如需开放写操作，须先完成D-15、D-24、D-27等依赖决策，并另行取得Owner授权。**重要**：D-15、D-24、D-27仍保持未裁定；D-41的当前范围裁定不等于这些依赖项已经关闭。（原文转录自Owner 2026-12-01书面裁定） |
| Follow-up Action | 本裁定对应Scope v2（commit `e399950`）§7.1"必须裁定"清单最后一项，与§2"写操作不开放"的既定事实一致；不授权代码实施、数据库创建或写入，不改变S2 `NOT_ISSUED`/B-1 `NOT_GRANTED`/五道Gate现状；裁定记录见 `reviewer_packets/20261201_OWNER_DECISION_D41/OWNER_DECISION_D41_20261201.md`（复核仓库commit `9c2a176`）；本行回填时间2026-12-01。 |

### D-42 Global Identity Adjudication 角色、执行/批准分离与首期承担方

| 字段 | 内容 |
|---|---|
| Decision ID | D-42 |
| Source File / Section | `08_DECISION_REGISTER.md` §1.2.1 R2.1/R2.2 定点修订新增决策（D-41…D-49）；`24_OWNER_SIGNOFF_PACKAGE.md` §2.7（`08` D-42；`04` §3.3.3；`06` §8.12） |
| Original Decision Text | Global Identity Adjudication 角色、执行/批准分离与首期承担方 |
| Topic / Category | 安全/治理；首期必需（治理） |
| Current Status | PROPOSED_NOT_APPROVED |
| Decision Options | A 无独立裁决；B `identity.admin` 决策 + `identity.approver` 批准，principal 身份 + 两阶段事务；C 客户自审 |
| Agent Recommendation | B（Agent 推荐，非 Owner 决定） |
| Recommendation Rationale | 24 §2.7：全局决策/批准分离，防单点越权（出处：`08` D-42；`04` §3.3.3；`06` §8.12）。 |
| Evidence Required | Owner 书面裁定；08 原文/选项；24 §2.7 推荐依据/影响/出处；授权/审计/负向测试（V-71…V-107 未执行）；OpenAPI/75 矩阵评审。 |
| Contract Impact | 首期契约：是/待契约评审；08 影响范围：治理/审计/API。 |
| Implementation Gate Impact | Business API 实现前必须 Owner 决定；当前 BUSINESS_API_IMPLEMENTATION_AUTHORIZED=NO；P0_2_CLOSED=NO。 Contract Freeze 前需契约/75 矩阵评审；CONTRACT_FROZEN=NO。 |
| Dependencies | D-15、D-41 |
| Risks / Open Questions | 角色缺位或身份伪造导致越权 |
| Owner Decision Question | 请 Owner 在以下选项中裁定：A 无独立裁决；B `identity.admin` 决策 + `identity.approver` 批准，principal 身份 + 两阶段事务；C 客户自审；明确采纳/修改/驳回，并记录理由。Agent 推荐不是 Owner 决定。 |
| Owner Decision | PENDING_OWNER |
| Owner Decision Rationale | （待 Owner 逐项填写） |
| Follow-up Action | Owner 在 08/24 签署栏登记后更新本表；未裁定前保持 PENDING_OWNER，不进入实现、契约冻结或生产。 |

### D-43 Global/Tenant/Site 三类归属与全局审计归属

| 字段 | 内容 |
|---|---|
| Decision ID | D-43 |
| Source File / Section | `08_DECISION_REGISTER.md` §1.2.1 R2.1/R2.2 定点修订新增决策（D-41…D-49）；`24_OWNER_SIGNOFF_PACKAGE.md` §2.7（`08` D-43；`04` §3.3.2；`06` §8.12） |
| Original Decision Text | Global/Tenant/Site 三类归属与全局审计归属 |
| Topic / Category | 安全/租户隔离；首期必需（归属） |
| Current Status | PROPOSED_NOT_APPROVED |
| Decision Options | A 所有行强制 tenant_id；B 三类归属 + CHECK + 复合外键 + 审计三作用域；C 仅应用层校验 |
| Agent Recommendation | B（Agent 推荐，非 Owner 决定） |
| Recommendation Rationale | 24 §2.7：三类归属+CHECK/FK+审计三作用域，防归属混用（出处：`08` D-43；`04` §3.3.2；`06` §8.12）。 |
| Evidence Required | Owner 书面裁定；08 原文/选项；24 §2.7 推荐依据/影响/出处；DDL/约束/迁移/并发验证（V-71…V-107 未执行）；OpenAPI/75 矩阵评审。 |
| Contract Impact | 首期契约：是/待契约评审；08 影响范围：DB/审计/安全。 |
| Implementation Gate Impact | Business API 实现前必须 Owner 决定；当前 BUSINESS_API_IMPLEMENTATION_AUTHORIZED=NO；P0_2_CLOSED=NO。 Contract Freeze 前需契约/75 矩阵评审；CONTRACT_FROZEN=NO。 |
| Dependencies | D-24、D-41、D-42 |
| Risks / Open Questions | 归属混乱导致跨租户或伪造租户 |
| Owner Decision Question | 请 Owner 在以下选项中裁定：A 所有行强制 tenant_id；B 三类归属 + CHECK + 复合外键 + 审计三作用域；C 仅应用层校验；明确采纳/修改/驳回，并记录理由。Agent 推荐不是 Owner 决定。 |
| Owner Decision | PENDING_OWNER |
| Owner Decision Rationale | （待 Owner 逐项填写） |
| Follow-up Action | Owner 在 08/24 签署栏登记后更新本表；未裁定前保持 PENDING_OWNER，不进入实现、契约冻结或生产。 |

### D-44 Brand Alias / MPN Alias 唯一约束与有效期

| 字段 | 内容 |
|---|---|
| Decision ID | D-44 |
| Source File / Section | `08_DECISION_REGISTER.md` §1.2.1 R2.1/R2.2 定点修订新增决策（D-41…D-49）；`24_OWNER_SIGNOFF_PACKAGE.md` §2.7（`08` D-44；`01` §6.5.1；`02` §4.6） |
| Original Decision Text | Brand Alias / MPN Alias 唯一约束与有效期 |
| Topic / Category | 技术（DB）；首期必需（身份） |
| Current Status | PROPOSED_NOT_APPROVED |
| Decision Options | A 单一 `unique(alias_norm, scope, tenant_id)`；B 当前映射部分唯一 + 历史保留 + 任意区间不重叠 + 空键 advisory lock |
| Agent Recommendation | B（Agent 推荐，非 Owner 决定） |
| Recommendation Rationale | 24 §2.7：当前映射唯一+历史保留+区间不重叠+空键锁（出处：`08` D-44；`01` §6.5.1；`02` §4.6）。 |
| Evidence Required | Owner 书面裁定；08 原文/选项；24 §2.7 推荐依据/影响/出处；DDL/约束/迁移/并发验证（V-71…V-107 未执行）；OpenAPI/75 矩阵评审。 |
| Contract Impact | 首期契约：是/待契约评审；08 影响范围：Brand/MPN/DB。 |
| Implementation Gate Impact | Business API 实现前必须 Owner 决定；当前 BUSINESS_API_IMPLEMENTATION_AUTHORIZED=NO；P0_2_CLOSED=NO。 Contract Freeze 前需契约/75 矩阵评审；CONTRACT_FROZEN=NO。 |
| Dependencies | D-16、D-17、D-18、D-02、D-03 |
| Risks / Open Questions | 时间语义/并发冲突导致歧义映射 |
| Owner Decision Question | 请 Owner 在以下选项中裁定：A 单一 `unique(alias_norm, scope, tenant_id)`；B 当前映射部分唯一 + 历史保留 + 任意区间不重叠 + 空键 advisory lock；明确采纳/修改/驳回，并记录理由。Agent 推荐不是 Owner 决定。 |
| Owner Decision | PENDING_OWNER |
| Owner Decision Rationale | （待 Owner 逐项填写） |
| Follow-up Action | Owner 在 08/24 签署栏登记后更新本表；未裁定前保持 PENDING_OWNER，不进入实现、契约冻结或生产。 |

### D-45 OAuth Token 可信上下文与 Client/Site 状态变化处理

| 字段 | 内容 |
|---|---|
| Decision ID | D-45 |
| Source File / Section | `08_DECISION_REGISTER.md` §1.2.1 R2.1/R2.2 定点修订新增决策（D-41…D-49）；`24_OWNER_SIGNOFF_PACKAGE.md` §2.7（`08` D-45；`06` §7） |
| Original Decision Text | OAuth Token 可信上下文与 Client/Site 状态变化处理 |
| Topic / Category | 安全/租户隔离；首期必需（授权） |
| Current Status | PROPOSED_NOT_APPROVED |
| Decision Options | A 信任请求体 tenant/site；B 服务端派生 + 运行期复核 + 禁用即拒绝 |
| Agent Recommendation | B（Agent 推荐，非 Owner 决定） |
| Recommendation Rationale | 24 §2.7：服务端派生+运行期复核+禁用即拒绝，防伪造（出处：`08` D-45；`06` §7）。 |
| Evidence Required | Owner 书面裁定；08 原文/选项；24 §2.7 推荐依据/影响/出处；授权/审计/负向测试（V-71…V-107 未执行）；OpenAPI/75 矩阵评审。 |
| Contract Impact | 首期契约：是/待契约评审；08 影响范围：授权/API/安全。 |
| Implementation Gate Impact | Business API 实现前必须 Owner 决定；当前 BUSINESS_API_IMPLEMENTATION_AUTHORIZED=NO；P0_2_CLOSED=NO。 Contract Freeze 前需契约/75 矩阵评审；CONTRACT_FROZEN=NO。 |
| Dependencies | D-30、D-32 |
| Risks / Open Questions | 校验遗漏导致越权/伪造 |
| Owner Decision Question | 请 Owner 在以下选项中裁定：A 信任请求体 tenant/site；B 服务端派生 + 运行期复核 + 禁用即拒绝；明确采纳/修改/驳回，并记录理由。Agent 推荐不是 Owner 决定。 |
| Owner Decision | PENDING_OWNER |
| Owner Decision Rationale | （待 Owner 逐项填写） |
| Follow-up Action | Owner 在 08/24 签署栏登记后更新本表；未裁定前保持 PENDING_OWNER，不进入实现、契约冻结或生产。 |

### D-46 首期 Evidence visibility 范围

| 字段 | 内容 |
|---|---|
| Decision ID | D-46 |
| Source File / Section | `08_DECISION_REGISTER.md` §1.2.1 R2.1/R2.2 定点修订新增决策（D-41…D-49）；`24_OWNER_SIGNOFF_PACKAGE.md` §2.7（`08` D-46；`10` B-13） |
| Original Decision Text | 首期 Evidence visibility 范围 |
| Topic / Category | 安全/租户隔离；首期必需（证据） |
| Current Status | PROPOSED_NOT_APPROVED |
| Decision Options | A PRIVATE/SHARED/PUBLIC 全启用；B 首期仅 PRIVATE，其余预留；C 全部公开 |
| Agent Recommendation | B（Agent 推荐，非 Owner 决定） |
| Recommendation Rationale | 24 §2.7：首期仅 PRIVATE，避免跨租户证据共享（出处：`08` D-46；`10` B-13）。 |
| Evidence Required | Owner 书面裁定；08 原文/选项；24 §2.7 推荐依据/影响/出处；授权/审计/负向测试（V-71…V-107 未执行）；OpenAPI/75 矩阵评审。 |
| Contract Impact | 首期契约：是/待契约评审；08 影响范围：证据/API/安全。 |
| Implementation Gate Impact | Business API 实现前必须 Owner 决定；当前 BUSINESS_API_IMPLEMENTATION_AUTHORIZED=NO；P0_2_CLOSED=NO。 Contract Freeze 前需契约/75 矩阵评审；CONTRACT_FROZEN=NO。 |
| Dependencies | D-26、D-34 |
| Risks / Open Questions | 跨租户证据泄露 |
| Owner Decision Question | 请 Owner 在以下选项中裁定：A PRIVATE/SHARED/PUBLIC 全启用；B 首期仅 PRIVATE，其余预留；C 全部公开；明确采纳/修改/驳回，并记录理由。Agent 推荐不是 Owner 决定。 |
| Owner Decision | PENDING_OWNER |
| Owner Decision Rationale | （待 Owner 逐项填写） |
| Follow-up Action | Owner 在 08/24 签署栏登记后更新本表；未裁定前保持 PENDING_OWNER，不进入实现、契约冻结或生产。 |

### D-47 稳定主体标识与角色域互斥

| 字段 | 内容 |
|---|---|
| Decision ID | D-47 |
| Source File / Section | `08_DECISION_REGISTER.md` §1.2.1 R2.1/R2.2 定点修订新增决策（D-41…D-49）；`24_OWNER_SIGNOFF_PACKAGE.md` §2.7（`08` D-47；`04` §3.3.3；`06` §8.12） |
| Original Decision Text | 稳定主体标识与角色域互斥 |
| Topic / Category | 安全/治理；首期必需（身份） |
| Current Status | PROPOSED_NOT_APPROVED |
| Decision Options | A 用 client_id+subject；B 服务端 `principal_id` + `client_subject_binding` + `principal_role.role_domain` 互斥；C 每请求人工核对 |
| Agent Recommendation | B（Agent 推荐，非 Owner 决定） |
| Recommendation Rationale | 24 §2.7：principal_id+client_subject_binding+域互斥，防换 Client 绕过（出处：`08` D-47；`04` §3.3.3；`06` §8.12）。 |
| Evidence Required | Owner 书面裁定；08 原文/选项；24 §2.7 推荐依据/影响/出处；授权/审计/负向测试（V-71…V-107 未执行）；OpenAPI/75 矩阵评审。 |
| Contract Impact | 首期契约：是/待契约评审；08 影响范围：授权/治理/DB。 |
| Implementation Gate Impact | Business API 实现前必须 Owner 决定；当前 BUSINESS_API_IMPLEMENTATION_AUTHORIZED=NO；P0_2_CLOSED=NO。 Contract Freeze 前需契约/75 矩阵评审；CONTRACT_FROZEN=NO。 |
| Dependencies | D-41、D-42、D-45 |
| Risks / Open Questions | 换 Client 绕过角色互斥/伪造审批人 |
| Owner Decision Question | 请 Owner 在以下选项中裁定：A 用 client_id+subject；B 服务端 `principal_id` + `client_subject_binding` + `principal_role.role_domain` 互斥；C 每请求人工核对；明确采纳/修改/驳回，并记录理由。Agent 推荐不是 Owner 决定。 |
| Owner Decision | PENDING_OWNER |
| Owner Decision Rationale | （待 Owner 逐项填写） |
| Follow-up Action | Owner 在 08/24 签署栏登记后更新本表；未裁定前保持 PENDING_OWNER，不进入实现、契约冻结或生产。 |

### D-48 审批状态字段一致性与两阶段事务

| 字段 | 内容 |
|---|---|
| Decision ID | D-48 |
| Source File / Section | `08_DECISION_REGISTER.md` §1.2.1 R2.1/R2.2 定点修订新增决策（D-41…D-49）；`24_OWNER_SIGNOFF_PACKAGE.md` §2.7（`08` D-48；`03` §4.4；`06` §8.11） |
| Original Decision Text | 审批状态字段一致性与两阶段事务 |
| Topic / Category | 安全/治理；首期必需（审批） |
| Current Status | PROPOSED_NOT_APPROVED |
| Decision Options | A 仅应用层校验；B DB CHECK + Tenant 前置独立提交 + Global 最终事务重校验；C 单一大事务 |
| Agent Recommendation | B（Agent 推荐，非 Owner 决定） |
| Recommendation Rationale | 24 §2.7：DB CHECK+Tenant 前置+Global 最终事务重校验，防未批准写全局（出处：`08` D-48；`03` §4.4；`06` §8.11）。 |
| Evidence Required | Owner 书面裁定；08 原文/选项；24 §2.7 推荐依据/影响/出处；DDL/约束/迁移/并发验证（V-71…V-107 未执行）；授权/审计/负向测试（V-71…V-107 未执行）；OpenAPI/75 矩阵评审。 |
| Contract Impact | 首期契约：是/待契约评审；08 影响范围：治理/DB/审计。 |
| Implementation Gate Impact | Business API 实现前必须 Owner 决定；当前 BUSINESS_API_IMPLEMENTATION_AUTHORIZED=NO；P0_2_CLOSED=NO。 Contract Freeze 前需契约/75 矩阵评审；CONTRACT_FROZEN=NO。 |
| Dependencies | D-41、D-42、D-47 |
| Risks / Open Questions | 未批准写全局/半成品身份 |
| Owner Decision Question | 请 Owner 在以下选项中裁定：A 仅应用层校验；B DB CHECK + Tenant 前置独立提交 + Global 最终事务重校验；C 单一大事务；明确采纳/修改/驳回，并记录理由。Agent 推荐不是 Owner 决定。 |
| Owner Decision | PENDING_OWNER |
| Owner Decision Rationale | （待 Owner 逐项填写） |
| Follow-up Action | Owner 在 08/24 签署栏登记后更新本表；未裁定前保持 PENDING_OWNER，不进入实现、契约冻结或生产。 |

### D-49 Global Product 唯一写入入口

| 字段 | 内容 |
|---|---|
| Decision ID | D-49 |
| Source File / Section | `08_DECISION_REGISTER.md` §1.2.1 R2.1/R2.2 定点修订新增决策（D-41…D-49）；`24_OWNER_SIGNOFF_PACKAGE.md` §2.7（`08` D-49；`06` §8.11） |
| Original Decision Text | Global Product 唯一写入入口 |
| Topic / Category | 安全/治理；首期必需（身份写入） |
| Current Status | PROPOSED_NOT_APPROVED |
| Decision Options | A 导入可直接建；B 仅 Global APPROVED 最终事务可建，其余路径只写 pending；C 全部人工 |
| Agent Recommendation | B（Agent 推荐，非 Owner 决定） |
| Recommendation Rationale | 24 §2.7：唯一写入入口为 Global APPROVED 最终事务，封闭导入/后台旁路（出处：`08` D-49；`06` §8.11）。 |
| Evidence Required | Owner 书面裁定；08 原文/选项；24 §2.7 推荐依据/影响/出处；授权/审计/负向测试（V-71…V-107 未执行）；OpenAPI/75 矩阵评审。 |
| Contract Impact | 首期契约：是/待契约评审；08 影响范围：身份/治理/API。 |
| Implementation Gate Impact | Business API 实现前必须 Owner 决定；当前 BUSINESS_API_IMPLEMENTATION_AUTHORIZED=NO；P0_2_CLOSED=NO。 Contract Freeze 前需契约/75 矩阵评审；CONTRACT_FROZEN=NO。 |
| Dependencies | D-41、D-42、D-48 |
| Risks / Open Questions | 导入/后台/管理员绕过审批 |
| Owner Decision Question | 请 Owner 在以下选项中裁定：A 导入可直接建；B 仅 Global APPROVED 最终事务可建，其余路径只写 pending；C 全部人工；明确采纳/修改/驳回，并记录理由。Agent 推荐不是 Owner 决定。 |
| Owner Decision | PENDING_OWNER |
| Owner Decision Rationale | （待 Owner 逐项填写） |
| Follow-up Action | Owner 在 08/24 签署栏登记后更新本表；未裁定前保持 PENDING_OWNER，不进入实现、契约冻结或生产。 |


## 4. 变更记录（回填，非原始版本内容）

| 日期 | 变更 | 依据 |
|---|---|---|
| 2026-11-29 | D-01/D-02/D-03 三行的 `Owner Decision` 字段由 `PENDING_OWNER` 改为 `OWNER_DECIDED`，并记录裁定结果、`DECISION_ID`（`DEC-20261129-D01/D02/D03`）、`Owner Decision Rationale`、`Follow-up Action`；总表与文件头统计同步更新 | Owner 2026-11-29 书面裁定（对话记录）；裁定记录文件：`reviewer_packets/20261129_OWNER_DECISION_D01/`（commit `47bc6f9`）、`20261129_OWNER_DECISION_D02/`（commit `88beb6d`）、`20261129_OWNER_DECISION_D03/`（commit `c782256`） |
| 2026-11-29 | D-09 行的 `Owner Decision` 字段由 `PENDING_OWNER` 改为 `OWNER_DECIDED`，并记录裁定结果、`DECISION_ID`（`DEC-20261129-D09`）、`Owner Decision Rationale`、`Follow-up Action`；总表与文件头统计同步更新。注：此 D-09 为本登记表自身编号，与审计决策卡体系中另一个同编号项无关，详见该裁定记录 §0 的命名澄清 | Owner 2026-11-29 书面裁定（对话记录）；裁定记录文件：`reviewer_packets/20261129_OWNER_DECISION_D09/`（commit `cac3f9e`） |
| 2026-11-29 | D-04 行的 `Owner Decision` 字段由 `PENDING_OWNER` 改为 `OWNER_DECIDED — B（有条件）`，并记录 `DECISION_ID`（`DEC-20261129-D04`）；本次为“有条件”裁定，`variant_key` 具体生成算法待后续另行解决，不等同于完整裁定 | Owner 2026-11-29 书面裁定（对话记录）；裁定记录文件：`reviewer_packets/20261129_OWNER_DECISION_D04/`（commit `f89a14b`） |
| 2026-11-29 | D-19 行的 `Owner Decision` 字段由 `PENDING_OWNER` 改为 `OWNER_DECIDED — 由 D-03 覆盖，不单独选择 A/B/C`，并记录 `DECISION_ID`（`DEC-20261129-D19`）；原件核查确认 D-19 与 D-03 为同一问题的重复登记，原始记录保留不删除 | Owner 2026-11-29 书面裁定（对话记录）；裁定记录文件：`reviewer_packets/20261129_OWNER_DECISION_D19/`（commit `4f93be1`） |
| 2026-11-29 | D-05 行的 `Owner Decision` 字段由 `PENDING_OWNER` 改为 `OWNER_DECIDED — C（注册表 surrogate+自然键，UUIDv7 候选）`，并记录 `DECISION_ID`（`DEC-20261129-D05`）；本次为“有条件”裁定（D-04 variant_key 未闭环前不得据此签发正式身份），不构成任何存储/实施授权 | Owner 2026-11-29 书面裁定（对话记录）；裁定记录文件：`reviewer_packets/20261129_OWNER_DECISION_D05/`（commit `2a3edfb`） |
| 2026-11-29 | D-06 行的 `Owner Decision` 字段由 `PENDING_OWNER` 改为 `OWNER_DECIDED — B（人工裁决+谱系+审计）`，并记录 `DECISION_ID`（`DEC-20261129-D06`）；本次为“有条件”裁定（D-21 正式唯一约束适用状态未闭环前不预设其结果），不构成任何代码实现/建表/迁移/写入/存储/生产操作授权 | Owner 2026-11-29 书面裁定（对话记录）；裁定记录文件：`reviewer_packets/20261129_OWNER_DECISION_D06/`（commit `4a10d72`） |
| 2026-11-29 | D-07 行的 `Owner Decision` 字段由 `PENDING_OWNER` 改为 `OWNER_DECIDED — B（保留旧ID+新增product_uid+持久化映射表）`，并记录 `DECISION_ID`（`DEC-20261129-D07`）；本次为“有条件”裁定（数据库约束/迁移策略/映射唯一性/异常处理细节留待 D-21 和后续契约设计），不授权代码实现/建表/DDL/迁移/写入 | Owner 2026-11-29 书面裁定（对话记录）；裁定记录文件：`reviewer_packets/20261129_OWNER_DECISION_D07/`（commit `ba22e78`） |
| 2026-11-29 | D-21 行的 `Owner Decision` 字段由 `PENDING_OWNER` 改为 `OWNER_DECIDED — B（仅CONFIRMED+ACTIVE占唯一键）`，并记录 `DECISION_ID`（`DEC-20261129-D21`）；本次裁定使 D-04/D-06 的“有条件”依赖在原则层面闭环，D-05 方向继续有效，D-07 部分闭环（旧ID映射唯一性/历史版本/纠错规则仍待单独定义）；同步更新 D-04/D-06/D-07 的 Follow-up Action；不预设 DDL/索引/分表具体实现，不授权代码实现/建表/迁移/写入 | Owner 2026-11-29 书面裁定（对话记录）；裁定记录文件：`reviewer_packets/20261129_OWNER_DECISION_D21/`（commit `e6d557b`） |
| 2026-11-29 | D-22 行的 `Owner Decision` 字段由 `PENDING_OWNER` 改为 `OWNER_DECIDED — B（独立待确认队列）`，并记录 `DECISION_ID`（`DEC-20261129-D22`）；承接 D-05/D-21 方向，PENDING_* 不生成正式 uid/pbk1 | Owner 2026-11-29 书面裁定（对话记录）；裁定记录文件：`reviewer_packets/20261129_OWNER_DECISION_D22/`（commit `b5e4357`） |
| 2026-11-29 | D-08 行的 `Owner Decision` 字段由 `PENDING_OWNER` 改为 `OWNER_DECIDED — C（双字段，uid主pbk1兼容）`，并记录 `DECISION_ID`（`DEC-20261129-D08`）；不构成 Business API 实现授权，不代表 D-07 旧ID映射细节已闭环 | Owner 2026-11-29 书面裁定（对话记录）；裁定记录文件：`reviewer_packets/20261129_OWNER_DECISION_D08/`（commit `b5e4357`） |
| 2026-11-29 | D-10 行的 `Owner Decision` 字段由 `PENDING_OWNER` 改为 `OWNER_DECIDED — B（分阶段+双读+回滚开关）`，并记录 `DECISION_ID`（`DEC-20261129-D10`）；不批准DDL/迁移/双写/API实现/Contract Freeze/生产切换或回滚操作 | Owner 2026-11-29 书面裁定（对话记录）；裁定记录文件：`reviewer_packets/20261129_OWNER_DECISION_D10/`（commit `5ad583d`） |
| 2026-11-29 | D-04/D-07 的 `Follow-up Action` 追加各自补充裁定摘要（Variant识别治理原则/旧ID映射治理规则），均不生成新 `DECISION_ID`，沿用原编号 `DEC-20261129-D04`/`DEC-20261129-D07` | Owner 2026-11-29 书面裁定（对话记录）；补充裁定记录：`reviewer_packets/20261129_OWNER_DECISION_D04_SUPPLEMENT/`（commit `cdddde9`）、`reviewer_packets/20261129_OWNER_DECISION_D07_SUPPLEMENT/`（commit `bc4c4e2`） |
| 2026-11-30 | D-14 的 `Owner Decision` 字段由 `PENDING_OWNER` 改为 `OWNER_DECIDED — B`，记录 `DECISION_ID`（`DEC-20261130-D14`）、`Owner Decision Rationale`、`Follow-up Action`；总表与文件头统计同步更新（OWNER_DECIDED 13→14，OPEN 36→35） | Owner 2026-11-30 书面裁定（对话记录）；裁定记录文件：`reviewer_packets/20261130_OWNER_DECISION_D14/`（commit `82c8faf`） |
| 2026-11-30 | D-16 的 `Owner Decision` 字段由 `PENDING_OWNER` 改为 `OWNER_DECIDED — C（有条件）`，记录 `DECISION_ID`（`DEC-20261130-D16`）、`Owner Decision Rationale`、`Follow-up Action`；总表与文件头统计同步更新（OWNER_DECIDED 14→15，OPEN 35→34） | Owner 2026-11-30 书面裁定（对话记录）；裁定记录文件：`reviewer_packets/20261130_OWNER_DECISION_D16/`（commit `a0cf149`） |
| 2026-11-30 | D-17 的 `Owner Decision` 字段由 `PENDING_OWNER` 改为 `OWNER_DECIDED — B`，记录 `DECISION_ID`（`DEC-20261130-D17`）、`Owner Decision Rationale`、`Follow-up Action`；总表与文件头统计同步更新（OWNER_DECIDED 15→16，OPEN 34→33） | Owner 2026-11-30 书面裁定（对话记录）；裁定记录文件：`reviewer_packets/20261130_OWNER_DECISION_D17/`（commit `261d4b2`） |
| 2026-11-30 | D-18 的 `Owner Decision` 字段由 `PENDING_OWNER` 改为 `OWNER_DECIDED — B`，记录 `DECISION_ID`（`DEC-20261130-D18`）、`Owner Decision Rationale`、`Follow-up Action`；总表与文件头统计同步更新（OWNER_DECIDED 16→17，OPEN 33→32） | Owner 2026-11-30 书面裁定（对话记录）；裁定记录文件：`reviewer_packets/20261130_OWNER_DECISION_D18/`（commit `e6d99e5`） |
| 2026-11-30 | D-20 的 `Owner Decision` 字段由 `PENDING_OWNER` 改为 `OWNER_DECIDED — C`，记录 `DECISION_ID`（`DEC-20261130-D20`）、`Owner Decision Rationale`、`Follow-up Action`；总表与文件头统计同步更新（OWNER_DECIDED 17→18，OPEN 32→31） | Owner 2026-11-30 书面裁定（对话记录）；裁定记录文件：`reviewer_packets/20261130_OWNER_DECISION_D20/`（commit `db304e9`） |
| 2026-11-30 | D-23 的 `Owner Decision` 字段由 `PENDING_OWNER` 改为 `OWNER_DECIDED — C`，记录 `DECISION_ID`（`DEC-20261130-D23`）、`Owner Decision Rationale`、`Follow-up Action`；总表与文件头统计同步更新（OWNER_DECIDED 18→19，OPEN 31→30） | Owner 2026-11-30 书面裁定（对话记录）；裁定记录文件：`reviewer_packets/20261130_OWNER_DECISION_D23/`（commit `a86faa5`） |
| 2026-12-01 | **框架级裁定（非具体D-xx选项裁定）**：D-24~D-49（Tenant/ACL/OAuth体系）后续处理范式由"逐项机械裁定"改为"Morrishk↔Ds Bit最小对接需求反推"；D-24~D-49各具体项`Owner Decision`字段**保持`PENDING_OWNER`不变**，本次不改总表任何行，仅记录范式转变本身，供下次会话参照 | Owner 2026-12-01书面裁定（对话记录）；裁定记录文件：`reviewer_packets/20261201_OWNER_DECISION_D24_D49_SCOPE_FRAMEWORK/`（commit `901790d`） |
| 2026-12-01 | D-28 的 `Owner Decision` 字段由 `PENDING_OWNER` 改为 `OWNER_DECIDED — B`（阶段性简化，不依赖D-24/D-34），记录 `DECISION_ID`（`DEC-20261201-D28`）、`Owner Decision Rationale`、`Follow-up Action`；总表与文件头统计同步更新（OWNER_DECIDED 19→20，OPEN 30→29） | Owner 2026-12-01 书面裁定（对话记录）；裁定记录文件：`reviewer_packets/20261201_OWNER_DECISION_D28/`（commit `6b531e5`） |
| 2026-12-01 | D-29 的 `Owner Decision` 字段由 `PENDING_OWNER` 改为 `OWNER_DECIDED — A`（明确单租户），记录 `DECISION_ID`（`DEC-20261201-D29`）、`Owner Decision Rationale`、`Follow-up Action`；总表与文件头统计同步更新（OWNER_DECIDED 20→21，OPEN 29→28） | Owner 2026-12-01 书面裁定（对话记录）；裁定记录文件：`reviewer_packets/20261201_OWNER_DECISION_D29/`（commit `aac5883`） |
| 2026-12-01 | D-41 的 `Owner Decision` 字段由 `PENDING_OWNER` 改为 `OWNER_DECIDED — C`（当前阶段不允许客户提交），记录 `DECISION_ID`（`DEC-20261201-D41`）、`Owner Decision Rationale`、`Follow-up Action`；总表与文件头统计同步更新（OWNER_DECIDED 21→22，OPEN 28→27）。D-15/D-24/D-27依赖关系仍为PENDING_OWNER，未因本次裁定关闭 | Owner 2026-12-01 书面裁定（对话记录）；裁定记录文件：`reviewer_packets/20261201_OWNER_DECISION_D41/`（commit `9c2a176`） |
| 2026-12-02 | D-15 的 `Owner Decision` 字段由 `PENDING_OWNER` 改为 `OWNER_DECIDED — 当前Morrishk首期简化审计方案`（范围限定），记录 `DECISION_ID`（`DEC-20261202-D15`）、`Owner Decision Rationale`、`Follow-up Action`；总表与文件头统计同步更新（OWNER_DECIDED 22→23，OPEN 27→26）。D-15完整审批角色矩阵仍保持OPEN，未因本次裁定关闭 | Owner 2026-12-02 书面裁定（对话记录）；裁定记录文件：`reviewer_packets/20261202_OWNER_DECISION_D15/`（commit `d5eca45`） |
| 2026-12-02 | D-13 的 `Owner Decision` 字段由 `PENDING_OWNER` 改为 `OWNER_DECIDED — 由D-17覆盖，不单独选A/B/C`（COVERED_BY_D-17，不生成新DECISION_ID，类似D-19由D-03覆盖的处置方式），记录 `Owner Decision Rationale`、`Follow-up Action`；总表与文件头统计同步更新（OWNER_DECIDED 23→24，OPEN 26→25） | Owner 2026-12-02 书面裁定（对话记录）；裁定记录文件：`reviewer_packets/20261202_OWNER_DECISION_D13_COVERED_BY_D17/`（commit `226ebf0`） |
| 2026-12-02 | D-11 的 `Owner Decision` 字段由 `PENDING_OWNER` 改为 `OWNER_DECIDED — B`（产品多文档+版本关系），记录 `DECISION_ID`（`DEC-20261202-D11`）、`Owner Decision Rationale`、`Follow-up Action`；总表与文件头统计同步更新（OWNER_DECIDED 24→25，OPEN 25→24） | Owner 2026-12-02 书面裁定（对话记录）；裁定记录文件：`reviewer_packets/20261202_OWNER_DECISION_D11/`（commit `de89bf6`） |
| 2026-12-02 | D-12 的 `Owner Decision` 字段由 `PENDING_OWNER` 改为 `OWNER_DECIDED — B`（PENDING_BRAND），记录 `DECISION_ID`（`DEC-20261202-D12`）、`Owner Decision Rationale`、`Follow-up Action`；总表与文件头统计同步更新（OWNER_DECIDED 25→26，OPEN 24→23）。身份主链遗留项D-11~D-13全部处理完毕 | Owner 2026-12-02 书面裁定（对话记录）；裁定记录文件：`reviewer_packets/20261202_OWNER_DECISION_D12/`（commit `4061daf`） |

### 本次回填的边界

1. 本次回填**仅改动** D-01/D-02/D-03 三行的 `Owner Decision`/`DECISION_ID`/`Owner Decision Rationale`/`Follow-up Action` 字段及文件头/总表的对应统计；D-01/D-02/D-03 的 `Current Status` 字段**维持 `PROPOSED_NOT_APPROVED` 不变**（Owner 2026-11-29 明确裁定：Current Status 与 Owner Decision 是两个不同维度，业务方向裁定不等同于规范/架构层面批准）；
2. 其余 46 项（D-04 至 D-49 中除 D-01/D-02/D-03 外的全部项）未被本次回填触碰，继续保持原始内容与 `PENDING_OWNER` 状态；
3. 本次回填不构成对 `08_DECISION_REGISTER.md`/`24_OWNER_SIGNOFF_PACKAGE.md` 等权威来源文件的修改；
4. `DECISION_ID` 采用 `DEC-YYYYMMDD-D<NN>` 格式，为本次回填时生成的新编号，此前版本中三项均为空；
5. 本次回填不构成规范生效（`NOT_EFFECTIVE`）、不构成实施授权（S2 `NOT_ISSUED`、B-1 `NOT_GRANTED` 均不受影响）、不构成生产授权；文件头"边界"声明（"PROPOSED 字样均不等于 Owner 已批准"）继续适用于本表全部内容，包括已裁定的三项。
