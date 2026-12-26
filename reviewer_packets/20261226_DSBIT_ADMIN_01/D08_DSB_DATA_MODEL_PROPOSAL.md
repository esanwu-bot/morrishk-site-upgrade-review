# D08 产品管理数据模型建议（DSB_DATA_MODEL_PROPOSAL）

| 项 | 值 |
|---|---|
| 文档编号 | `D08` |
| 所属工单 | `WO-DSB-ADMIN-01` v1.1（审批对象固定提交 `8959473ae7456793964ed80a2d1b427871005b02`；Owner 2026-12-26 已批准规划执行；规划交付物尚未 OWNER_ACCEPTED） |
| 文档状态 | 规划草案（修订 R2，待 Reviewer 复核）；**仅数据模型建议，不建库、不执行 DDL/迁移、不连接真实数据库** |
| 证据标注 | `【A 事实】` / `【B 决策】` / `【C 待确认】` / `【D 新待决策】` |

---

## 1. 范围与原则

1. 本文件为 Ds Bit 管理后台（产品管理 + 生命周期 + 身份 + 文档 + 审核/发布 + 权限审计）的**逻辑数据模型建议**，用于支撑 D03～D07 的流程与权限设计。
2. **不是真实 DDL**：文中表名、字段名、类型、索引、约束、枚举值均为建议占位，最终命名、类型、迁移脚本须在后续获授权的实施工单中另行设计并经 DBA/Reviewer 复核。
3. **不建库、不建表、不迁移、不初始化、不连接真实数据库**（工单 §6 禁止事项）。
4. 与 WP-A 的关系：本模型承接 WP-A 的“身份/发布/文档/缓存”边界，不替代 Ds Bit 侧 Business API 数据存储；`product_business_key` 编码规范、`MpnNormalizer` 规则、发布/身份枚举均为【C】待确认，不自行冻结。
5. 【B】`OD-WPA-04` 方案 B：首版整体下线分类维度；数据模型不设分类字段、不设分类占位字段、不做分类透传/映射（见 §8）。

---

## 2. 首期单租户规划假设与多租户扩展点

### 2.1 规划假设

- **首期单租户**为本工单的**规划假设**：现有审核仓库与 `icpdf-extractor` 可检索文档中未找到原草案所称“D-29 单租户决策”的原文/提交/哈希，故不将其写成已批准事实（见 `WO-DSB-ADMIN-01` §3.3、D12）。
- 该假设对应待决策项 `OD-DSB-ADMIN-02`（待 Owner 确认并补充 D-29 出处，或另行裁定）。
- 在假设成立前提下：首期不设租户管理、租户组织树、跨租户隔离策略、租户级配额与计费；全部管理员与数据属于同一租户范围。

### 2.2 多租户仅预留扩展点（不做首期强制要求）

| 扩展点 | 预留方式（建议） | 首期是否强制 | 说明 |
|---|---|---|---|
| 数据归属范围 | 在实体设计文档与命名约定中保留“数据归属范围（`scope`）”概念位；**首期不建强制 `tenant_id` 列** | 否 | 若未来引入多租户，须单独立项评估迁移与隔离，不得在本期偷偷落地 |
| 唯一性约束 | 首期唯一约束按业务键建立；未来多租户时需评估加入范围维度 | 否 | 不提前在唯一键中加入未定维度，避免误导 |
| 权限模型 | 角色/权限按单租户设计；预留“角色-范围”绑定扩展位（不实现） | 否 | 见 D06，`OD-DSB-ADMIN-01` 裁定 |
| 审计 | 审计记录保留 `scope` 字段占位（可空/固定默认值） | 否 | 新增设计，待 `OD-DSB-ADMIN-01` |
| API Client | 仅登记规划用 Client 元数据，不含多租户路由 | 否 | 见 D07 |
| 配置/参数 | 参数字典支持按环境标识区分，不按租户区分 | 否 | 环境标识属 `OD-DSB-ADMIN-04` |

> 结论：**首期数据模型不因“未来可能多租户”增加强制字段、强制中间表或强制隔离逻辑**；只保留文档级扩展点与评审记录，供未来单独决策。

---

## 3. 逻辑实体清单（建议）

> 所有实体名称为**逻辑名（建议）**，不是真实表名。

| 编号 | 逻辑实体 | 说明 | 关键关系 |
|---|---|---|---|
| `E01` | `product` | 后台内部产品记录（内部主键 `product_id`，非公开标识） | 1:1 身份（可多候选版本）、1:N 文档关联、1:N 状态转换、1:N 审核/发布记录 |
| `E02` | `product_identity` | Brand/MPN 身份记录：原始层、规范化层、确认层（见 D04） | N:1 `product`（同一产品可保留身份变更历史）；`product_business_key` 编码待冻结 |
| `E03` | `brand_reference` | 品牌参考/字典（仅用于输入辅助与一致性校验，不做别名合并） | 被 `product_identity.brand_norm` 引用（逻辑引用） |
| `E04` | `product_state_transition` | 生命周期状态转换记录（`L1`～`L9`，见 D03） | N:1 `product`；记录操作人、原因、时间 |
| `E05` | `review_record` | 审核记录（提交、通过、驳回、原因） | N:1 `product` |
| `E06` | `publication_record` | 发布/暂停/撤回/恢复记录（含对外状态映射待确认） | N:1 `product`；关联审计与对账 |
| `E07` | `document` | 来源文档逻辑实体（`document_id`，非产品身份） | 1:N `document_version`；N:M `product`（经 `product_document`） |
| `E08` | `document_version` | 文档版本记录（`document_version`、指纹、状态、时间） | N:1 `document` |
| `E09` | `product_document` | 产品—文档关联（多对多，含 `relation_role`） | N:1 `product`、N:1 `document` |
| `E10` | `document_validity` | 文档/版本有效性记录 | N:1 `document_version` |
| `E11` | `admin_user` | 后台管理员账号（建议；认证方式待 `OD-DSB-ADMIN-01`） | N:M `role` |
| `E12` | `role` / `permission` / `role_permission` / `user_role` | 角色与权限模型（`R1`～`R5` 为建议，见 D06） | 与 D06 权限矩阵对应 |
| `E13` | `operation_audit` | 操作审计记录（`AUD-ADM-001`～`010`，新增设计，待 `OD-DSB-ADMIN-01`） | 多态关联各实体；脱敏字段 |
| `E14` | `api_client_registry` | API Client 元数据登记（**仅规划/只读示意**，不存 Secret/Token） | 仅展示；关联 `EC-OPS-04` |
| `E15` | `integration_task` | 发布/撤回/缓存失效等衔接任务与对账记录（规划） | N:1 `product`；支撑 M05 异常队列与 M06 发布对账 |
| `E16` | `parameter_dictionary` | 参数字典/系统配置（环境标识、展示用参数说明） | 见 D02 `PG-ADMIN-901`～`903` |
| `E17` | `change_history` | 字段级变更历史（前后值摘要、原因、操作人） | N:1 各业务实体；可由 `operation_audit` 派生或独立（待定） |

---

## 4. 实体关系（ER 示意）

```mermaid
erDiagram
    PRODUCT ||--o{ PRODUCT_IDENTITY : "拥有身份记录"
    BRAND_REFERENCE ||--o{ PRODUCT_IDENTITY : "逻辑引用"
    PRODUCT ||--o{ PRODUCT_STATE_TRANSITION : "状态转换"
    PRODUCT ||--o{ REVIEW_RECORD : "审核"
    PRODUCT ||--o{ PUBLICATION_RECORD : "发布/暂停/撤回"
    PRODUCT ||--o{ PRODUCT_DOCUMENT : "关联文档"
    DOCUMENT ||--o{ PRODUCT_DOCUMENT : "被关联"
    DOCUMENT ||--o{ DOCUMENT_VERSION : "版本"
    DOCUMENT_VERSION ||--o{ DOCUMENT_VALIDITY : "有效性"
    PRODUCT ||--o{ INTEGRATION_TASK : "衔接任务/对账"
    ADMIN_USER ||--o{ OPERATION_AUDIT : "产生"
    ADMIN_USER }o--o{ ROLE : "分配"
    ROLE ||--o{ ROLE_PERMISSION : "授权"
    PERMISSION ||--o{ ROLE_PERMISSION : "被授权"
    API_CLIENT_REGISTRY ||--o{ OPERATION_AUDIT : "相关操作（规划）"
```

> `PRODUCT` 为后台内部记录，`product_id` 不得作为公开路由/公开字段；`DOCUMENT.document_id` 亦不得出现在公开产品路由或公开身份字段（WP-A 安全边界）。图中 `API_CLIENT_REGISTRY` 仅规划，不存密钥。

---

## 5. 关键字段与约束建议

### 5.1 `product`

| 字段（建议） | 说明 | 约束/状态 |
|---|---|---|
| `product_id` | 内部主键（建议非公开、不可枚举） | PK；不对外暴露 |
| `lifecycle_stage` | 内部阶段 `L1`～`L9`（见 D03） | 【C】枚举建议，非 API 枚举 |
| `identity_ref` | 指向当前生效 `product_identity` | 仅 `CONFIRMED` 后可进入 `L3`+ |
| `created_by` / `created_at` / `updated_at` | 审计基础字段 | 必填 |
| `archived_at` | 归档时间（`L9`） | 可空 |
| `scope` | 数据归属范围占位（首期固定默认值） | 扩展点，不强制多租户 |

> 首期 `product` 实体**不设任何分类字段或分类占位字段**（修订 R1 按 `1d1fea8` 复核意见删除原分类占位字段；对齐 `OD-WPA-04` 方案 B，见 §8）。

### 5.2 `product_identity`

| 字段（建议） | 说明 | 约束/状态 |
|---|---|---|
| `identity_id` | 内部主键 | PK |
| `product_id` | 所属产品 | FK（逻辑） |
| `mpn_raw` / `brand_raw` | 原始层，永不覆盖 | 非空（brand_raw 可空→`PENDING_BRAND`） |
| `mpn_norm` / `brand_norm` | 规范化层 | 与 `normalizer_version` 绑定 |
| `normalizer_version` | 归一规则版本 | 【A】v4 强制字段；【C】规则待 `OD-WPA-06` |
| `identity_state` | `RAW`/`CONFIRMED`/`PENDING_BRAND`/`PENDING_CONFLICT`/`INVALID`/`PENDING_REVIEW`（待定） | 【C】候选四态 + 后台内部两态；`PENDING_REVIEW` 待 `OD-DSB-ADMIN-03` |
| `product_business_key` | 跨系统身份键（编码待冻结） | 【C】`OD-WPA-05`/`EC-DSB-05`；不得写成 `pbk1_<sha256>` 正式规则 |
| `source_document_id` | 来源文档标识（非产品身份） | 仅内部 |
| `confirmed_by` / `confirmed_at` | 确认记录 | 【D】`OD-DSB-ADMIN-01` |
| `change_reason` | 身份变更/裁决原因 | 变更时必填 |

**唯一性建议（待确认）**：
- 对“已确认且有效”的身份，建议 `(mpn_norm, brand_norm, normalizer_version)` 唯一；但“唯一性是否仅对已确认身份生效、是否含 `normalizer_version`”属待确认规则（`OD-DSB-ADMIN-03`、`EC-DSB-05`），**不写成已冻结约束**。
- 同一 `mpn_norm` + 不同 `brand_norm` 视为两个独立身份（IQ-01 已登记原则，待签署）。
- 同一 `(mpn_norm, brand_norm)` 多文档关联同一身份，不生成多个身份（候选 v1 §4.4，未冻结）。

### 5.3 `document` / `document_version` / `product_document`

| 字段（建议） | 说明 | 约束/状态 |
|---|---|---|
| `document_id` | 来源文档标识 | 非产品身份；不公开路由 |
| `file_sha256` | 文件指纹（用于去重/冲突识别） | 【C】`EC-DSB-05` |
| `document_version` | 版本标识 | 【C】语义待 `EC-DSB-05`/`EC-DSB-07` |
| `version_state` | `REGISTERED`/`VALID`/`SUPERSEDED`/`INVALIDATED`/`WITHDRAWN`/`ARCHIVED`（见 D05） | 建议枚举 |
| `relation_role` | `PRIMARY`/`SUPPORTING` | 【C】主文档规则 `OD-WPA-07` |
| 唯一约束 | 建议 `(product_id, document_id, relation_role)` 唯一 | 建议 |

### 5.4 状态/审核/发布/审计

| 实体 | 关键建议 | 状态 |
|---|---|---|
| `product_state_transition` | `from_stage`、`to_stage`、`action`、`actor_id`、`reason`、`occurred_at`、`correlation_id` | 建议；`reason` 在撤回/驳回/身份裁决时必填 |
| `review_record` | `review_result`（通过/驳回）、`reviewer_id`、`reason`、`reviewed_at` | 建议 |
| `publication_record` | `action`（发布/暂停/撤回/恢复）、`before_state`、`after_state`、`api_visibility_expectation`、`reason`、`actor_id`、`occurred_at`、`integration_task_id` | 建议；对外映射待 `OD-WPA-09`/`EC-DSB-07` |
| `operation_audit` | 见 D06 §4.2 字段；`event_code`=`AUD-ADM-001`～`010`；脱敏白名单 | **新增设计**，待 `OD-DSB-ADMIN-01`；仅引用 D-15 最小化/脱敏原则，不声称已由 D-15 批准 |
| `integration_task` | `task_type`（发布生效/暂停生效/撤回生效/对账）、`status`（待处理/处理中/成功/失败/人工介入）、`attempt_count`、`last_error`（脱敏）、`correlation_id` | 规划建议；不得显示“已发布”而 API 不可读（见 D11/D10 对账要求） |

---

## 6. 与三套状态口径的关系

- 本模型仅承载**后台内部阶段**（D03 `L1`～`L9`）与**身份状态**（D04）；不新建第四套对外状态枚举。
- 后台内部阶段 ↔ 候选 v1 `VisibleState`/`release_state`/`gates` ↔ v4 `identity_status` 的对照草案见 **D03 §6**（全部标注待确认），本文件不重复定义。
- 对外发布/撤回字段的权威映射以 `OD-WPA-09`、`EC-DSB-07` 收敛为准；本模型不将候选 v1 的 `VisibleState`/`release_state` 写死为数据库枚举。

---

## 7. 审计与变更历史存储建议（新增设计）

1. 审计记录**追加写入**，不建议业务侧直接更新/删除；纠错通过新增记录表达。
2. 变更历史（`E17`）与审计（`E13`）建议分离或由审计派生：业务页面展示“字段前后值”时须脱敏、仅展示必要字段；具体边界待 `OD-DSB-ADMIN-01`。
3. 审计保留期、归档、联查流程属 `EC-OPS-03`（未发送）与 `OD-DSB-ADMIN-01`；本文件不设保留期数值。
4. 红线：不存密码、Token、Secret、完整原始证据、完整请求参数或敏感个人数据；脱敏原则沿用 WP-A 安全契约与 D-15 现有最小化原则（D-15 来源验证状态见 D06 §4.3）。

---

## 8. 分类维度彻底退出首期数据模型（对齐 `OD-WPA-04` 方案 B）

- 【B】`OD-WPA-04`：首版**整体下线分类维度**（首页/搜索页/列表页/详情页/数据与接口）。
- 因此首期数据模型：
  - **不建立**分类树、分类映射、分类筛选所需的表、字段或索引；
  - **不设**任何分类字段（含分类 ID 类字段）或分类占位字段（原分类占位字段已删除）；
  - **不保留**分类数据透传/映射：上游历史数据或候选 v1 中即使存在分类相关字段，也**不由本后台模型承接、存储、透传、展示或映射**；
  - 后台列表/搜索页不出现分类筛选条件（见 D09）；
  - 分类维度若未来恢复，属后续阶段待决策事项，仅在 **D12** 登记说明（关联 `OD-WPA-04`、`CQ-17` 转 P1 跟踪），须重新走 Owner 决策并另行设计，不进入首期产品模型。
- 价格/库存字段：【C】`OD-WPA-08` 未签，数据模型**不将价格/库存设为已批准字段**；若未来需要，按 `OD-WPA-08` 与 `EC-DSB-07` 另行设计。

---

## 9. 索引、约束与保留策略建议（仅规划）

| 项 | 建议 | 状态 |
|---|---|---|
| 产品列表查询 | 建议按 `lifecycle_stage`、`updated_at`、身份规范化字段组合索引（具体以最终查询模式与 DBA 评估为准） | 建议 |
| 身份唯一性 | 见 §5.2（待 `EC-DSB-05`/`OD-DSB-ADMIN-03` 确认后设计） | 【C】 |
| 文档去重 | 建议按 `file_sha256`/`document_id` 建检索（非唯一，冲突人工确认） | 建议 |
| 审计查询 | 建议按 `occurred_at`、`actor_id`、`event_code`、对象标识建索引 | 建议 |
| 归档/保留 | 归档保留期、审计保留期待 `EC-OPS-03`/`OD-DSB-ADMIN-01` | 【C】/【D】 |
| 软删除 | 业务实体不建议物理删除；以状态（`ARCHIVED`/`WITHDRAWN`）表达 | 建议 |

---

## 10. 明确不做（红线）

- 不创建/修改真实数据库，不执行 DDL、迁移、初始化脚本。
- 不连接真实 Ds Bit 数据库或旧站 MySQL。
- 不定义“最终表结构/真实字段类型/生产索引”并宣称已定稿。
- 不使用真实客户或生产产品数据作为示例；本文件未含真实数据。
- 不将多租户作为首期强制设计；不实现多租户 SaaS 功能。
- 不把候选 v1 的编码/枚举/字段写成已冻结数据库约束。
- 不在首期数据模型中设分类字段、分类占位字段或分类透传/映射（`OD-WPA-04` 方案 B，修订 R1）。

---

## 11. 待确认事项

| 编号 | 事项 | 关联 | 状态 |
|---|---|---|---|
| `OD-DSB-ADMIN-02` | 首期单租户假设与 D-29 出处确认 | 新增 | 【D】待 Owner 确认 |
| `OD-DSB-ADMIN-01` | 管理员账号/权限/审计模型（含审计存储与保留） | 新增；`EC-OPS-03`/`EC-OPS-04` | 【D】待 Owner 决策 |
| `OD-DSB-ADMIN-03` | 低置信度 MPN 与身份唯一性约束边界 | 新增 | 【D】待 Owner/Ds Bit 确认 |
| `OD-DSB-ADMIN-04` | 部署环境/技术栈/运行归属（影响实际存储选型） | 新增；`EC-DSB-04`/`EC-OPS-01`/`EC-OPS-05` | 【D】待 Owner 决策 |
| `EC-DSB-05` | 四键关系/编码、多文档唯一性、跨表冲突 | WP-A | 【C】`PREPARED_NOT_SENT` |
| `EC-DSB-06` | `MpnNormalizer` 正式规范与测试向量 | WP-A | 【C】`PREPARED_NOT_SENT` |
| `EC-DSB-07` | 响应 Schema、身份状态模型、发布枚举收敛、可提供字段 | WP-A | 【C】`PREPARED_NOT_SENT` |
| `OD-WPA-05` | 详情定位键与公开 URL | WP-A | 【C】待签 |
| `OD-WPA-06` | MPN 规范化规则统一 | WP-A | 【C】待签 |
| `OD-WPA-07` | 多文档消歧/主文档规则 | WP-A | 【C】待签 |
| `OD-WPA-08` | 价格/库存字段权威来源 | WP-A | 【C】待签 |
| `OD-WPA-09` | 发布公开策略与最小 Scope | WP-A | 【C】待签 |
| `OD-WPA-12` | 撤回 SLA 与缓存失效模式 | WP-A | 【C】待签 |
