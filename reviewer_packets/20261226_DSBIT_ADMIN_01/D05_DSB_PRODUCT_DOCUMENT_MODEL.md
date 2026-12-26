# D05 产品与文档版本关系模型（DSB_PRODUCT_DOCUMENT_MODEL）

| 项 | 值 |
|---|---|
| 文档编号 | `D05` |
| 所属工单 | `WO-DSB-ADMIN-01` v1.1（审批对象固定提交 `8959473ae7456793964ed80a2d1b427871005b02`；Owner 2026-12-26 已批准规划执行；规划交付物尚未 OWNER_ACCEPTED） |
| 文档状态 | 规划草案（修订 R1，待 Reviewer 复核）；仅规划，不建表、不迁移 |
| 证据标注 | `【A 事实】` / `【B 决策】` / `【C 待确认】` / `【D 新待决策】` |

---

## 1. 范围与边界

本文件规划 Ds Bit 管理后台中“产品 ↔ 文档”的登记、版本、关联、有效性与撤回关系。

**硬边界**：
- 【B】首期不开放 `/evidence` API，不将 `evidence.read`/`product.evidence.read` 作为产品管理后台或公开产品读取接口的默认权限。
- 【B】不得将原始证据、截图或内部文件默认暴露给 Morrishk。
- 【C】候选 v1 的 `documents` 字段与 `/products/{key}/evidence` 端点为候选设计且未冻结、未实现；本规划不将其视为可用能力。
- 【C】文档与产品公开关系、字段清单待 `EC-DSB-07` 确认；文档 ID/版本语义待 `EC-DSB-05` 确认。

---

## 2. 核心实体（建议）

| 实体 | 说明 | 关键字段（建议） | 备注 |
|---|---|---|---|
| `Document` | 一份来源文档的逻辑实体 | `document_id`、标题、来源类型、文件指纹（SHA-256）、语言、登记时间 | `document_id` 是来源文档标识，不是产品身份 |
| `DocumentVersion` | 文档的版本记录 | `document_version`、版本状态、生效/失效时间、文件指纹、变更说明 | 版本语义待 `EC-DSB-05`/`EC-DSB-07` |
| `ProductDocument` | 产品与文档的关联（多对多） | `product_id`（内部）、`document_id`、`relation_role`（主文档/补充文档）、关联状态、关联时间、操作人 | 同产品可多文档；同文档可关联多产品（待确认） |
| `DocumentValidity` | 文档/版本有效性 | 有效/被替代/失效/已撤回、原因、操作人、时间 | 与生命周期/撤回联动 |
| `DocumentAudit` | 文档操作审计 | 操作人、时间、类型、对象、前后值、原因 | 新增审计设计（见 D06） |

> 表名与字段均为**数据模型建议**，不是真实 DDL；实际表结构、命名、索引、迁移须在后续授权工单中另行设计并经 DBA/Reviewer 复核。

---

## 3. 关系模型（ER 示意）

```mermaid
erDiagram
    PRODUCT ||--o{ PRODUCT_DOCUMENT : "关联"
    DOCUMENT ||--o{ PRODUCT_DOCUMENT : "被关联"
    DOCUMENT ||--o{ DOCUMENT_VERSION : "拥有版本"
    DOCUMENT_VERSION ||--o{ DOCUMENT_VALIDITY : "有效性记录"
    PRODUCT_DOCUMENT }o--|| DOCUMENT : "document_id（来源文档标识，非产品身份）"
    PRODUCT ||--o{ PRODUCT_IDENTITY : "身份"
    PRODUCT_IDENTITY ||--o{ PRODUCT_DOCUMENT : "身份关联（可选）"
```

> 图中 `PRODUCT` 为后台内部产品记录（内部主键建议使用非公开标识），`PRODUCT_IDENTITY` 见 D04；`document_id` 不得出现在任何公开产品路由或公开身份字段中。

---

## 4. 产品—文档关联规则（建议）

| 规则 | 内容 | 状态 |
|---|---|---|
| 关联粒度 | 产品 ↔ 文档为多对多；关联可指定角色：`PRIMARY`（主文档）/`SUPPORTING`（补充文档） | 【C】`OD-WPA-07` 主文档选择规则未签 |
| 多文档同身份 | 同一 `(mpn_norm, brand_norm)` 可关联多个来源文档，不生成多个产品身份 | 【C】IQ-01 已登记原则（待签署） |
| 主文档选择 | 建议优先级：上游显式主文档/最新有效发布版本 → `document_version`/`updated_at` 最新 → 确定性兜底并告警 | 【C】`OD-WPA-07` 待签 |
| 文档版本与产品详情 | 产品详情引用的文档版本必须是“当前有效版本”；旧版本保留历史但不作为公开详情依据 | 【C】`EC-DSB-07` 确认 |
| 文档失效/撤回 | 文档失效或撤回时，关联产品的公开详情需重新评估（是否下线/回退到其他有效文档）；缓存失效按 `OD-WPA-12` 待定 | 【C】 |
| 原始证据隔离 | 原始证据文件、截图、内部解析产物仅在后台受控可见；默认不进入公开 API 字段 | 【B】WP-A 安全边界 |

---

## 5. 文档/版本状态（建议）

| 状态 | 含义 | 可公开给 Morrishk（建议） | 备注 |
|---|---|---|---|
| `REGISTERED` | 已登记，未校验 | 否 | 元数据可后台查看 |
| `VALID` | 当前有效版本 | 仅当所属产品已发布且字段允许（待 `EC-DSB-07`） | 公开字段由 `OD-WPA-09` 决定 |
| `SUPERSEDED` | 已被新版本替代 | 否（保留历史） | 版本链可追溯 |
| `INVALIDATED` | 校验失败/失效 | 否 | 记录原因 |
| `WITHDRAWN` | 已撤回 | 否 | 触发产品可见性/缓存评估 |
| `ARCHIVED` | 归档 | 否 | 保留期见 `EC-OPS-03` |

**转换（建议）**：`REGISTERED → VALID → SUPERSEDED`；`REGISTERED/VALID → INVALIDATED`；`VALID/SUPERSEDED → WITHDRAWN`；`WITHDRAWN/INVALIDATED → ARCHIVED`。所有转换记录操作人、时间、原因。

---

## 6. 冲突、重复与撤回处理（建议）

| 情形 | 建议处理 | 状态 |
|---|---|---|
| 同一 `document_id` 重复登记 | 以文件指纹/来源标识去重；提示已有记录 | 【C】`EC-DSB-05` |
| 同一文件多份记录 | 按 SHA-256 指纹识别；人工确认合并或标记重复 | 【C】 |
| 同产品重复关联同一文档 | 唯一约束（产品、文档、角色）；冲突提示 | 建议 |
| 同文档关联多个产品 | 允许但需记录；若身份冲突则升级人工治理 | 【C】`EC-DSB-05` |
| 文档版本切换 | 旧版本 `SUPERSEDED`，新版本 `VALID`；更新产品详情引用 | 【C】`OD-WPA-07` |
| 文档撤回 | 状态改 `WITHDRAWN`；评估所属产品是否需暂停/撤回；按 `OD-WPA-12` 触发缓存失效 | 【C】 |
| 上游跨表冲突（`document_id` 跨表） | 视为上游数据异常，fail-closed，不公开任一来源 | 【B】`OD-WPA-02`/WP-A 安全边界 |

---

## 7. 待确认事项

| 编号 | 事项 | 关联 | 状态 |
|---|---|---|---|
| `EC-DSB-05` | `document_id`/`document_version` 语义、多文档唯一性、跨表冲突 | WP-A | 【C】未发送 |
| `EC-DSB-07` | `documents` 字段 schema、公开字段清单、版本状态枚举 | WP-A | 【C】未发送 |
| `OD-WPA-07` | 多文档主文档选择与消歧规则 | WP-A | 【C】待签 |
| `OD-WPA-09` | 公开字段与发布闸门（文档是否/如何公开） | WP-A | 【C】待签 |
| `OD-WPA-12` | 文档撤回/产品撤回的缓存失效与 SLA | WP-A | 【C】待签 |
| `OD-DSB-ADMIN-01` | 文档操作审计字段、保留期 | 新增 | 【D】待决策 |
