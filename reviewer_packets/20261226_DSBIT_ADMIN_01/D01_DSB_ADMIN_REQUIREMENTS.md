# D01 管理后台总体需求与业务边界（DSB_ADMIN_REQUIREMENTS）

| 项 | 值 |
|---|---|
| 文档编号 | `D01` |
| 所属工单 | `WO-DSB-ADMIN-01` v1.1（审批对象固定提交 `8959473ae7456793964ed80a2d1b427871005b02`；Owner 2026-12-26 已批准规划执行；规划交付物尚未 OWNER_ACCEPTED） |
| 规划基线 | WP-A 固定交付 `6602de003ab739ef100e1eb20b6016478d859ab1`；Owner 已签 `OD-WPA-01`～`OD-WPA-04`（2026-12-25）；审查记录 `2c59ddb25d661d623a0af5a672a59f6fcc303b58` |
| 文档状态 | 规划草案（修订 R2，待 Reviewer 复核）；**仅规划，不构成开发、数据库、凭据、部署或生产授权** |
| 证据标注约定 | `【A 事实】` 已确认现状；`【B 决策】` Owner 已签决策（`OD-WPA-01`～`04`）；`【C 待确认】` 外部书面确认或未签 OD；`【D 新待决策】` 本工单新增待 Owner 决策 |

---

## 1. 目的、范围与不在范围

### 1.1 目的

为 Ds Bit 设计独立于 Morrishk 的产品管理后台与产品生命周期管理模块规划，明确其与 Business API、Morrishk 过渡 BFF 的职责边界，形成可供 Owner 决定是否进入后续阶段的规划包。

### 1.2 本工单范围（仅规划）

- 后台总体需求、模块结构、导航与页面清单；
- 产品主数据、Brand/MPN 身份、产品文档关系；
- 产品生命周期、审核、发布、暂停、撤回与恢复流程；
- 管理后台与 Business API 的发布衔接设计；
- 管理员角色权限、操作审计与敏感操作控制；
- 数据模型建议、页面规格、后续开发验收标准与实施计划；
- 待 Owner 决策与 Ds Bit 外部确认事项登记。

### 1.3 明确不在范围

- 不编写/修改 Ds Bit 生产代码、不建库、不执行 DDL/迁移、不连真实数据库；
- 不配置 Keycloak、不创建真实 OAuth Client 或凭据、不连真实 Business API；
- 不读取旧站 MySQL、不使用真实客户或生产产品数据；
- 不部署后台、不发布 API、不修改 Morrishk 应用仓库；
- 不开放 `/evidence` 或原始证据访问；
- 不建设多租户 SaaS 或每租户独立后台；
- 不将候选 Business API v1 当成已冻结正式契约。

---

## 2. 背景与已确认现状（证据分层）

| 类别 | 内容 | 来源/说明 |
|---|---|---|
| 【A 事实】 | Ds Bit RS 代码基线 `96ec641547880910ec3989c3f797d666291e0067`（本地分支，未推远端；`origin/main` = `853a80d` 不含 RS 代码） | WP-A `WPA_UPSTREAM_CONTRACT_DECISION.md` §1 |
| 【A 事实】 | `product.read` v4 `CONTRACT_FROZEN`：仅单文档 8 字段，无搜索/分页/价格/库存/生命周期字段 | 同上 |
| 【A 事实】 | 候选 Business API v1：`CANDIDATE_NOT_FROZEN`，16 端点设计稿，Ds Bit 代码零实现；`ProductRef` 仅 `product_business_key` 等窄字段 | 同上；`API_CONTRACT_CANDIDATE_v1.md` |
| 【A 事实】 | Morrishk 站点固定基线 `fd25ab5`：Yii2 `/api/v1` 为无数据库过渡 BFF；Mock Provider 默认；缓存 TTL 60s | WP-A `WPA_TARGET_SYSTEM_DECISION.md`、`WPA_CACHE_AND_REVOCATION_REQUIREMENTS.md` |
| 【B 决策】 | `OD-WPA-01` Option A：当前 Yii2 `/api/v1` 作为过渡期产品读取 BFF/API 宿主；不接旧站 MySQL；旧站商品主数据不作权威来源 | 2026-12-25 Owner 裁定 |
| 【B 决策】 | `OD-WPA-02` Mode R：实时拉取 + 短期缓存；fail-closed、不回退 Mock、不伪造空结果、不默认展示未验证陈旧数据；TTL/撤回 SLA 待 `OD-WPA-12`/`EC-DSB-12` | 2026-12-25 Owner 裁定 |
| 【B 决策】 | `OD-WPA-03` Option U2：目标契约体系 Business API v1；首版核心端点 `GET /products/search`、`GET /products/{product_business_key}`；候选冻结前不得视为已生效接口 | 2026-12-25 Owner 裁定 |
| 【B 决策】 | `OD-WPA-04` 方案 B：首版整体下线分类维度；MPN exact only、Brand 单选、下线 Package/Stock/Price 筛选；排序采用上游默认排序；不要求 facets；对外 `limit` 最大 50；不透明 `cursor` 安全透传 | 2026-12-25 Owner 裁定；七项逐项依据见 WP-A 上游决策 §3 |
| 【C 待确认】 | `OD-WPA-05`～`OD-WPA-15` 仍待签；21 份 `EC-*` 全部 `PREPARED_NOT_SENT`；`CQ-01`/`CQ-13` 仅 `PARTIAL`；`CQ-02` 已触发仍 `UNMET` | WP-A 准入矩阵 |
| 【D 新待决策】 | `OD-DSB-ADMIN-01` 管理后台认证/角色权限/审计；`OD-DSB-ADMIN-02` 单租户假设与 D-29 出处；`OD-DSB-ADMIN-03` 低置信度 MPN 规则；`OD-DSB-ADMIN-04` 部署环境与技术栈 | 见 D12 |

---

## 3. 系统职责边界

| 系统 | 主要职责 | 不承担 |
|---|---|---|
| Ds Bit 管理后台 | 内部人员操作入口、产品管理、审核与发布 | Morrishk 网站展示 |
| Ds Bit 产品管理模块 | 产品主数据、身份、文档关联、生命周期状态 | Morrishk 前端页面管理 |
| Ds Bit Business API | 对外提供已授权的产品搜索与详情读取 | 对外开放内部管理操作 |
| Ds Bit 认证与权限模块 | 管理员登录、角色权限、API Client 管理 | 将管理后台权限自动授予 API 调用方 |
| Morrishk | 产品搜索、详情展示与用户访问 | 修改 Ds Bit 产品主数据 |
| 未来其他消费方 | 按授权读取产品数据 | 绕过 Ds Bit 发布规则 |

**关键边界**：
- 【B 决策】Morrishk `/api/v1` 不因过渡 BFF 定位成为 Ds Bit 管理后台，也不获得 Ds Bit 产品主数据或旧站商品库的读写权限。
- 【B 决策】候选 v1 未冻结前，后台与 API 的字段/状态/参数均以“规划建议”标注，不得写成已冻结契约。
- 【C 待确认】首期单租户为**规划假设**（原草案所称 D-29 出处待确认，见 §5 与 D12）。

---

## 4. 功能需求清单

| 编号 | 需求 | 说明 | 证据/依赖 | 优先级 |
|---|---|---|---|---|
| FR-ADMIN-001 | 后台独立入口与工作台 | 独立于 Morrishk 的 Ds Bit 管理后台；工作台汇总待办与异常 | 【B】`OD-WPA-01` | P1 |
| FR-ADMIN-002 | 产品主数据管理 | 创建、编辑、查询列表、详情、归档、变更历史 | 【C】`OD-WPA-05`/`OD-WPA-08` | P1 |
| FR-ADMIN-003 | 产品身份管理 | Brand/MPN 原始值、规范化结果、确认状态、冲突复核、变更记录 | 【C】`OD-WPA-05`～`07`/`EC-DSB-05`/`06` | P1 |
| FR-ADMIN-004 | 产品文档关联 | 文档登记、元数据、版本、产品关联、失效/撤回 | 【C】`OD-WPA-09`/`EC-DSB-07` | P1 |
| FR-ADMIN-005 | 产品生命周期 | 草稿→…→已发布/暂停/撤回/归档的状态机与转换控制 | 【C】`OD-WPA-09`/`EC-DSB-07` | P1 |
| FR-ADMIN-006 | 审核与发布 | 审核队列、审核通过/驳回、发布、暂停、撤回、恢复 | 【C】`OD-WPA-09`/`OD-WPA-12` | P1 |
| FR-ADMIN-007 | Business API 发布衔接 | 定义“可搜索/可详情/暂停/撤回/缓存失效”与 API 的对应关系 | 【B】`OD-WPA-02/03/04`；【C】`OD-WPA-12`/`EC-DSB-12` | P1 |
| FR-ADMIN-008 | 用户、角色与权限 | 单租户下管理员/操作员/审核/发布/只读权限控制 | 【D】`OD-DSB-ADMIN-01`；【C】`EC-OPS-04` | P1 |
| FR-ADMIN-009 | 操作审计 | 记录操作人、时间、类型、对象、前后关键字段、原因、关联 ID、结果 | 【D】`OD-DSB-ADMIN-01`；D-15 脱敏原则 | P1 |
| FR-ADMIN-010 | 异常处理与一致性 | 身份冲突、文档缺失、审核/发布/撤回失败、缓存失效失败、权限不足、重复提交、上游不可用 | 【B】`OD-WPA-02` fail-closed | P1 |
| FR-ADMIN-011 | API Client 与访问授权管理（仅规划） | 规划展示/申请/审批/轮换流程；不创建真实 Client/凭据 | 【C】`EC-OPS-04`；【D】`OD-DSB-ADMIN-01`、`OD-DSB-ADMIN-04`（见 D12） | P2 |
| FR-ADMIN-012 | 系统配置（仅规划） | 参数、字典、审计保留策略等配置项说明 | 【D】`OD-DSB-ADMIN-01` | P2 |

> 编号说明：`OD-DSB-ADMIN-01`～`04` 为本工单新增待决策编号（见 D12）；原 WP-A 编号 `OD-WPA-*`、`EC-*`、`CQ-*` 保持引用，不另建平行台账。

---

## 5. 首期单租户规划假设与多租户边界

**规划假设（待确认）**：首期按单租户设计。

> 原工单 v1.0 引用的“既有 D-29 单租户决策”，在审核仓库与 `icpdf-extractor` 现有可检索文档中未找到原文出处。在 Owner 提供原始决策文件、提交 SHA 与哈希之前，本条按“待确认假设”处理（`OD-DSB-ADMIN-02`），不作为既有决策引用。

- 首期必须实现单租户条件下的管理员、操作员与业务权限管理；
- 首期不要求：多租户注册/开户、每租户独立后台、租户计费套餐、跨租户协作、租户组织树与复杂委派、多租户 SaaS 运营控制台；
- 数据模型与权限设计可识别未来租户扩展点，但不得成为首期实施前置。

---

## 6. 非功能需求

| 编号 | 类别 | 要求 | 状态 |
|---|---|---|---|
| NFR-ADMIN-001 | 安全 | 管理后台与 API 调用方权限分离；最小权限；不得默认授予发布/撤回权限 | 【D】`OD-DSB-ADMIN-01` |
| NFR-ADMIN-002 | 安全/审计 | 日志与审计不记录密码、Token、Secret、完整原始证据或完整参数值；沿用 D-15 脱敏原则 | 【B】原则；审计字段为新增设计 |
| NFR-ADMIN-003 | 一致性 | 后台展示状态与 Business API 公开结果必须可核对；禁止“后台已发布、API 不可读”无告警 | 【B】`OD-WPA-02` fail-closed；【C】`OD-WPA-12` |
| NFR-ADMIN-004 | 可用性/降级 | 上游异常 fail-closed；不回退 Mock、不伪造空结果、不默认展示未验证陈旧数据 | 【B】`OD-WPA-02` |
| NFR-ADMIN-005 | 可追溯 | 关键操作可追溯到操作人、时间、原因与关联 ID | 【D】`OD-DSB-ADMIN-01` |
| NFR-ADMIN-006 | 可扩展 | 预留多租户扩展点但不实现多租户功能 | 【D】`OD-DSB-ADMIN-02` |
| NFR-ADMIN-007 | 数据边界 | 原始证据、截图、内部文件默认不暴露给 Morrishk；首期不开放 `/evidence` | 【B】WP-A 安全边界；【C】`OD-WPA-09` |

---

## 7. 待确认与待决策事项（摘要，完整见 D12）

| 编号 | 事项 | 当前处理 |
|---|---|---|
| `OD-DSB-ADMIN-01` | 管理员认证方式、角色权限模型、审计字段与保留期 | 【D】待 Owner 决策；关联 `EC-OPS-04`/`EC-OPS-03` |
| `OD-DSB-ADMIN-02` | 首期单租户假设与 D-29 出处确认 | 【D】待 Owner 提供出处或确认假设 |
| `OD-DSB-ADMIN-03` | 低置信度 MPN 业务规则（定义、阈值、复核流程） | 【D】待 Owner/Ds Bit 确认 |
| `OD-DSB-ADMIN-04` | 管理后台部署环境、技术栈与运行归属 | 【D】待 Owner 决策；关联 `EC-OPS-01`/`EC-OPS-05` |
| WP-A 既有 | `OD-WPA-05`～`15` 待签；`EC-DSB-*`/`EC-OPS-*`/`EC-PM-*` 21 份未发送 | 【C】保持待确认，不自行填充 |

---

## 8. 追溯与引用

- 工单：`WO-DSB-ADMIN-01_revised_v1.1.md`（固定提交 `8959473`）
- 规划基线：WP-A packet `reviewer_packets/20261225_MORRISHK_SITE_FOUNDATION_04_WPA/`
- 模块与页面：D02、D09；生命周期：D03；身份：D04；文档：D05；权限审计：D06；API 衔接：D07；数据模型：D08；验收：D10；实施计划：D11；待决策：D12。
