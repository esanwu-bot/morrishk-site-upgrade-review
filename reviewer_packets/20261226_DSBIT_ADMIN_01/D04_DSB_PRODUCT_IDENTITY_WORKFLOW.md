# D04 Brand / MPN 身份管理与冲突处理（DSB_PRODUCT_IDENTITY_WORKFLOW）

| 项 | 值 |
|---|---|
| 文档编号 | `D04` |
| 所属工单 | `WO-DSB-ADMIN-01` v1.1（审批对象固定提交 `8959473ae7456793964ed80a2d1b427871005b02`；Owner 2026-12-26 已批准规划执行；规划交付物尚未 OWNER_ACCEPTED） |
| 文档状态 | 规划草案（修订 R2，待 Reviewer 复核）；**规则均为建议或候选草案，不构成已冻结算法** |
| 证据标注 | `【A 事实】` / `【B 决策】` / `【C 待确认】` / `【D 新待决策】` |

---

## 1. 依据分层（必须区分）

| 层级 | 内容 | 状态 |
|---|---|---|
| **已登记原则（尚未完成签署）** | IQ-01（`14_phase0_authority_adjudication/DECISION_REGISTER.md` §2.1，2026-11-17）：采用 `MPN + Brand` 作为统一跨系统产品业务身份；唯一键 `(mpn_norm, brand_norm)`；同一 `mpn_norm` + 不同 `brand_norm` 为多个独立产品业务身份；同一 `(mpn_norm, brand_norm)` + 多文档关联同一身份；**Brand 缺失、Brand 无法确认或规范化结果冲突 → 进入待确认，不自动合并**；`MpnNormalizer` 统一且版本化；`product_business_key` 编码与 `MpnNormalizer` 规则细节明确“不在裁定内”，须后续冻结 | 【C】登记状态“待签署”、Reviewer 验收 `PENDING`（WP-A 身份决策 §1 披露） |
| **候选 v1 设计草案** | `API_CONTRACT_CANDIDATE_v1.md` §4.2 身份状态机（`CONFIRMED`/`PENDING_BRAND`/`PENDING_CONFLICT`/`INVALID`）、§4.3 `product_business_key` 编码 `PROPOSED`、§4.4 唯一性规则；`MPN-NORM-v1` 规则集 `PROPOSED` | 【C】`CANDIDATE_NOT_FROZEN`，不得视为已冻结 |
| **待确认业务规则** | “低置信度 MPN 进入待确认和人工复核流程”：现有决策登记/候选契约中**无“低置信度”定义、阈值或原文依据**；唯一性约束仅对“已确认且有效身份”生效：与候选 v1 §4.2 `CONFIRMED` 条件方向一致，但需 `EC-DSB-05`/`EC-DSB-06` 书面确认 | 【D】`OD-DSB-ADMIN-03`（待 Owner/Ds Bit 确认） |
| **Owner 已签相关决策** | `OD-WPA-03` Option U2（候选 v1 为目标契约体系，核心端点 `GET /products/search`、`GET /products/{product_business_key}`）；`OD-WPA-04`（MPN exact only、Brand 单选） | 【B】2026-12-25 裁定 |

> 规划红线：**不得把自动匹配结果直接等同于已确认身份；不得自行冻结 `MpnNormalizer` 算法或 `product_business_key` 编码规范。**

---

## 2. 四类数据必须区分

| 层级 | 内容 | 示例字段（建议） | 存储/展示原则 |
|---|---|---|---|
| 1. 原始数据 | 来源录入/文档抽取的原始值 | `mpn_raw`、`brand_raw`、来源文档 ID、录入时间 | 永不覆盖；保留可追溯来源 |
| 2. 规范化数据 | 经版本化 `MpnNormalizer`/Brand 归一后的结果 | `mpn_norm`、`brand_norm`、`normalizer_version` | 与 `normalizer_version` 绑定；规则升级不混用 |
| 3. 已确认身份 | 通过唯一性与准入检查、生成跨系统产品业务身份 | `product_business_key`（编码待冻结）、确认人、确认时间、身份版本 | 修改受控，必须留变更记录 |
| 4. 待人工确认身份 | 处于 `PENDING_BRAND`/`PENDING_CONFLICT` 或待复核的候选 | 候选值、冲突原因、待办队列 | 不生成跨系统身份；不得公开；人工复核后流转 |

---

## 3. 身份状态模型（建议，基于候选 v1 草案）

| 状态 | 进入条件（建议） | 是否生成跨系统身份 | 后台动作 |
|---|---|---|---|
| `RAW`（后台内部新增概念） | 新录入/新抽取，尚未归一 | 否 | 提交归一 |
| `CONFIRMED` | MPN 与 Brand 均归一成功且唯一（候选 v1 §4.2） | 是（`product_business_key`，编码待冻结） | 可进入资料完善/审核 |
| `PENDING_BRAND` | Brand 缺失或归一为空 | 否 | 人工补充 Brand；补充后重跑归一 |
| `PENDING_CONFLICT` | 同一来源互斥候选，或归一结果落入多个既有身份 | 否 | 人工裁决；必要时升级数据治理 |
| `INVALID` | MPN 非法/为空，或含控制字符/孤立代理项 | 否 | 退回修改原始值 |
| `PENDING_REVIEW`（后台内部新增概念，待 `OD-DSB-ADMIN-03` 确认） | 拟用于“低置信度”或需人工复核场景；**定义与阈值待确认** | 否 | 人工确认/驳回 |

> `RAW` 与 `PENDING_REVIEW` 为本规划建议的后台内部状态，不属于候选 v1 枚举；`PENDING_REVIEW` 是否引入取决于 `OD-DSB-ADMIN-03`。

### 状态转换表（建议）

| 从 | 到 | 触发 | 角色（建议） | 守卫/说明 |
|---|---|---|---|---|
| `RAW` | `CONFIRMED` | 归一成功且唯一 | 系统（自动）→ 产品审核员确认 | 自动结果不得直接视为已确认，须确认动作或规则授权 |
| `RAW` | `PENDING_BRAND` | Brand 缺失/归一为空 | 系统 | 进入待确认队列 |
| `RAW` | `PENDING_CONFLICT` | 互斥候选/落入多个既有身份 | 系统 | 进入冲突队列 |
| `RAW` | `INVALID` | MPN 非法/为空/控制字符 | 系统 | 退回修改 |
| `RAW` | `PENDING_REVIEW` | 命中“低置信度”规则（待定义） | 系统 | 【D】`OD-DSB-ADMIN-03` 未定前不启用 |
| `PENDING_BRAND` | `CONFIRMED` | 补充 Brand 后归一成功且唯一 | 产品管理员/审核员 | 记录变更与原因 |
| `PENDING_BRAND` | `INVALID` | 补充后仍非法 | 审核员 | 退回 |
| `PENDING_CONFLICT` | `CONFIRMED` | 人工裁决为唯一身份 | 产品审核员 | 必须记录裁决依据与原因 |
| `PENDING_CONFLICT` | `INVALID` | 裁决为非法/重复 | 产品审核员 | 记录原因 |
| `CONFIRMED` | `PENDING_CONFLICT` | 发现重复身份/身份冲突 | 系统/审核员 | 冻结公开？待 `OD-WPA-09` 确认；触发人工治理 |
| `CONFIRMED` | `INVALID` | 身份被证明错误 | 产品审核员（需审批） | 记录原因；评估对已发布产品影响 |
| `PENDING_REVIEW` | `CONFIRMED`/`INVALID` | 人工复核结论 | 产品审核员 | 【D】规则待定 |

---

## 4. Brand / MPN 身份确认及冲突处理流程（流程图 2）

```mermaid
flowchart TD
    A["录入/抽取原始数据<br/>mpn_raw / brand_raw<br/>【A】原始层"] --> B["统一 Normalizer 归一<br/>【C】规则待 OD-WPA-06 / EC-DSB-06 冻结"]
    B --> C{"归一结果"}
    C -- "MPN 非法/为空" --> D["INVALID<br/>退回修改原始值"]
    C -- "Brand 缺失/归一为空" --> E["PENDING_BRAND<br/>待补充 Brand"]
    C -- "互斥候选/落入多个身份" --> F["PENDING_CONFLICT<br/>冲突队列"]
    C -- "均归一成功且唯一" --> G{"是否命中低置信度规则？<br/>【D】OD-DSB-ADMIN-03 待定"}
    G -- "是（规则待定义）" --> H["PENDING_REVIEW<br/>人工复核"]
    G -- "否" --> I["CONFIRMED<br/>生成跨系统身份<br/>product_business_key 编码待冻结"]
    E --> J["人工补充 Brand 后重跑归一"]
    J --> B
    F --> K["人工裁决：唯一身份 / 非法 / 重复"]
    H --> L["人工复核：确认 / 驳回"]
    K --> I
    K --> D
    L --> I
    L --> D
    I --> M["进入资料完善 / 审核流程（D03）"]
    I --> N["身份变更记录（审计）<br/>【D】OD-DSB-ADMIN-01"]
```

> 流程中 `PENDING_REVIEW` 与“低置信度”判定为**待确认设计**，在 `OD-DSB-ADMIN-03` 未决前不得实现为自动规则；所有人工裁决必须记录原因。

---

## 5. 冲突处理规则（建议，待确认）

| 冲突类型 | 判定 | 建议处理 | 依据/状态 |
|---|---|---|---|
| Brand 缺失/无法确认 | `PENDING_BRAND` | 不生成身份；进入待确认队列，人工补充/确认 Brand | IQ-01 已登记原则（待签署）；候选 v1 §4.2 |
| 同一来源互斥候选 | `PENDING_CONFLICT` | 不自动合并；人工裁决 | 候选 v1 §4.2 |
| 归一结果落入多个既有身份 | `PENDING_CONFLICT` | 不自动合并；人工裁决/升级数据治理 | 候选 v1 §4.2 |
| 同一 `mpn_norm` + 不同 `brand_norm` | 非冲突 | 视为两个独立产品身份，分别维护 | IQ-01 已登记原则 |
| 同一 `(mpn_norm, brand_norm)` + 多来源文档 | 非冲突 | 关联同一产品业务身份，不生成多个身份；主文档选择待 `OD-WPA-07` | IQ-01；候选 v1 §4.4 |
| 已确认身份疑似重复 | 人工治理 | 冻结变更、记录原因、必要时撤回/合并（合并规则待定） | 【D】`OD-DSB-ADMIN-01`/`OD-DSB-ADMIN-03` |
| 低置信度 MPN | **定义待确认** | 建议：进入人工复核，不得自动确认；阈值/算法待 `OD-DSB-ADMIN-03` | 【D】 |

---

## 6. 身份字段与校验规则清单（建议）

| 字段 | 类型（建议） | 必填 | 校验/说明 | 状态 |
|---|---|---|---|---|
| `mpn_raw` | string | 是 | 保留原始输入；非空；长度上限待 `EC-DSB-06` | 【A】候选 schema 含 `mpn_raw` |
| `mpn_norm` | string | 是（归一后） | 由 `MpnNormalizer` 生成；带 `normalizer_version` | 【C】规则待冻结 |
| `brand_raw` | string | 条件 | Brand 缺失 → `PENDING_BRAND` | 【C】 |
| `brand_norm` | string | 条件 | 同一套归一规则；不剥离公司后缀、不做别名合并（候选 `MPN-NORM-v1`） | 【C】候选 `PROPOSED` |
| `normalizer_version` | string | 是 | 规则升级时隔离缓存/身份结果 | 【B】v4 强制字段；【C】候选版本 |
| `product_business_key` | string | 条件（`CONFIRMED` 后） | 编码规范未冻结；不得在规划中定为 `pbk1_<sha256>` 正式规则 | 【C】`OD-WPA-05`/`EC-DSB-05` |
| `identity_state` | enum（建议） | 是 | 候选四态 + 后台内部 `RAW`/`PENDING_REVIEW`（待定） | 【C】/【D】 |
| `source_document_id` | string | 是 | 仅来源文档标识，不是产品身份；不得出现在公开路由 | 【A】 |
| `confirmed_by` / `confirmed_at` | string / datetime | 条件 | 人工确认记录 | 【D】`OD-DSB-ADMIN-01` |
| `change_reason` | string | 条件 | 身份修改/裁决必填 | 【D】 |

---

## 7. 待确认事项

| 编号 | 事项 | 关联 | 状态 |
|---|---|---|---|
| `OD-WPA-05` | 详情定位键与公开 URL 方案 | `EC-DSB-05` | 【C】待签 |
| `OD-WPA-06` | MPN 规范化规则统一（`MpnNormalizer` 正式规范与测试向量） | `EC-DSB-06` | 【C】待签 |
| `OD-WPA-07` | 多文档消歧与 `ProductLocator`/SYN-012 修订授权 | `EC-DSB-05` | 【C】待签 |
| `OD-DSB-ADMIN-03` | 低置信度 MPN 定义、阈值、复核流程；唯一性是否仅对已确认身份生效 | 新增 | 【D】待 Owner/Ds Bit 确认 |
| `EC-DSB-05` | 四键编码、多文档唯一性、跨表冲突 | — | 【C】`PREPARED_NOT_SENT` |
| `EC-DSB-06` | `MpnNormalizer` 规范与测试向量 | — | 【C】`PREPARED_NOT_SENT` |
