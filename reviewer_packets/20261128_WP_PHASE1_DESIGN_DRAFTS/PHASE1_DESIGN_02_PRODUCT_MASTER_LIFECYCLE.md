# Phase 1 设计草案 2：Product Master 数据模型与 Lifecycle 状态机设计

| 项 | 值 |
|---|---|
| 文档编号 | MRH-DSBIT-SESSIONB-B1-PHASE1-DESIGN-002 |
| 状态 | **DESIGN_DRAFT — NOT_APPROVED — NOT_IMPLEMENTED** |
| 性质 | 纯文档设计准备；不创建数据库表、不执行迁移 |
| 依据 | Roadmap Phase 2 定义；ballot `batch1_ballot_v0.4_merged`（SHA-256 `d2b6dcac…7bdc`）§1.4/§3.6 状态推导规则；D-09 裁定记录（commit `41d302c`） |

## 1. 目标

设计最小可用的产品生命周期状态机，覆盖 Product Master、Alias、Document-to-Product Association、Evidence、Version、Confirmation/Review State、Conflict/Supersession。

## 2. 状态机设计（沿用 ballot 的状态推导模式，非直接复用其内容——该规则针对 D-01/D-09 裁定卡，这里是借鉴其"必填字段→推导状态"的结构模式）

```
DRAFT → CANDIDATE → REVIEW_REQUIRED → CONFIRMED
                                           │
                      ┌────────────────────┼────────────────────┐
                      ▼                    ▼                    ▼
                 CONFLICTED           SUPERSEDED             INACTIVE
```

| 状态 | 进入条件（设计草案） | 允许的后续状态 |
|---|---|---|
| `DRAFT` | 单文档解析后，`identity_status` 尚未判定或为 `PENDING_BRAND`/`NEEDS_REVIEW` | `CANDIDATE`（归一化通过后） |
| `CANDIDATE` | `identity_status=RESOLVED`，存在至少一个 `product_business_key`，但未经跨文档关联确认 | `REVIEW_REQUIRED`、`CONFLICTED` |
| `REVIEW_REQUIRED` | 跨文档关联候选生成（Phase 2 范畴）或存在字段冲突，需人工审核 | `CONFIRMED`、`CONFLICTED` |
| `CONFIRMED` | 业务审核者确认（Phase 4 范畴）；**未经授权不允许候选自动进入此状态**（Roadmap 原文要求） | `SUPERSEDED`、`INACTIVE`、`CONFLICTED`（发现新冲突时） |
| `CONFLICTED` | 同一 Global ID 下出现互斥字段值且未裁定 | 审核后回到 `REVIEW_REQUIRED` 或 `CONFIRMED` |
| `SUPERSEDED` | 新版本确认后，旧版本转入此状态（append-only，不删除） | 终态（可被新纠正记录引用，不可逆向变回 `CONFIRMED`） |
| `INACTIVE` | 产品停用 | 终态（如需恢复，须新建记录而非状态回退，与 66_ 审计规范"append-only"原则一致） |

**状态转换记录要求**（借鉴 63_ `BLK_A_STATE_TRANSITION_AUDIT_SPEC.md` v0.1-DRAFT 的必填字段设计思路；该文档本身是 **Brand Trust 域**的未批准草案（状态 `DRAFT/NOT_APPROVED/NOT_EFFECTIVE`），Product 侧仅是其标注的次要/可选扩展场景（63_ §9）。本设计仅借鉴字段结构，不裁定采用哪一版，也不代表该草案已批准生效）：

- 对**需要人工批准才能落定**的状态转换（如 `CANDIDATE → REVIEW_REQUIRED → CONFIRMED`，以及任何涉及 `CONFLICTED` 裁决的转换），须记录 `product_id`、`previous_state`、`new_state`、`transition_reason`、`decision_record_id`、`actor_id`、`decision_timestamp`；`decision_record_id` 不得为空或自引用（借鉴 63_ §1 第 11 行同一原则）；
- 对**系统自动产生的候选/检测事件**（如 `DRAFT → CANDIDATE` 的首次归一化判定），可先以系统角色写入并记录判定依据（算法版本、输入哈希），不强制要求指向人工批准记录的 `decision_record_id`，但该事件本身不得被视为最终确认，必须在进入 `CONFIRMED` 前经过人工批准环节补齐 `decision_record_id`（该区分借鉴 63_ §3"系统检测 vs 人工批准"与 §9 第 3 条"`identity_status` 仍为计算值，不得由外部断言"的思路）。

> **补充说明（2026-11-29 Reviewer 复核后补）**：63_ 原文档的必填字段设计主要适用对象是 Brand Trust Domain 的状态转换记录；本设计将其套用到 Product Master/Lifecycle 场景，属于借鉴字段结构的扩展套用，不是 63_ 原文直接约束的对象，也不代表 63_ 本身已覆盖 Product 侧或已获批准。

## 3. 数据模型草案（设计，非最终字段名，不创建表）

| 实体 | 核心字段（设计） | 备注 |
|---|---|---|
| `ProductMaster` | `global_product_id`、`current_state`、`current_version`、`created_at`、`updated_at` | Global ID 由设计草案 1 §4 产出 |
| `ProductVersion` | `global_product_id`、`version_no`、`field_snapshot`、`superseded_by` | append-only，不覆盖历史版本 |
| `ProductAlias` | `global_product_id`、`alias_mpn_norm`、`alias_brand_norm` | 用于 Alias/合并场景，Phase 2 范畴 |
| `DocumentProductAssociation` | `document_id`、`global_product_id`、`association_type`（`candidate`/`confirmed`）、`confidence_basis` | 跨文档关联记录，候选先于确认（Roadmap 核心原则："关联系统先产生候选，不直接自动合并"） |
| `ProductStateTransition` | 见上"状态转换记录要求" | — |

## 4. 关键原则落实（逐条对照 Roadmap 原文）

| Roadmap 原则 | 本设计如何落实 |
|---|---|
| "同一 MPN 不足以单独证明同一产品" | `DocumentProductAssociation` 的 `association_type` 默认为 `candidate`，不因 MPN 匹配自动设为 `confirmed` |
| "关联系统先产生候选，不直接自动合并" | 状态机中 `CANDIDATE → CONFIRMED` 必须经过 `REVIEW_REQUIRED`，不存在直接跳转路径 |
| "错误合并优先级高于漏关联风险" | `ProductAlias`/合并操作设计为显式记录（Phase 2），不在本设计中给出自动合并算法 |
| "不以临时 document-processing ID 作为跨系统产品身份" | `ProductMaster.global_product_id` 与 `document_id` 严格分离，参见设计草案 1 §4 |

## 5. 明确排除事项

1. 不创建任何数据库表、索引或迁移脚本；
2. 不实现 `ProductMaster`/`ProductVersion` 等类的实际代码；
3. 不裁定 Tenant/ACL 相关字段（29_ 中 D-24…D-34、D-41…D-49 仍 `PENDING_OWNER`，本设计不涉及）；
4. 不实现状态转换的持久化或审计存储（`audit/` 模块当前为空，Phase 0 §1 已标注）；
5. `STORAGE_AUTHORIZATION` 恒为 `NOT_GRANTED`（D-09 裁定，commit `41d302c`），本设计不构成存储授权。
