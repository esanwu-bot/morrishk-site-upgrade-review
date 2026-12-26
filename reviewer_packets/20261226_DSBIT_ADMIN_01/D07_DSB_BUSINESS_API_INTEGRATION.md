# D07 管理后台与 Business API 集成设计（DSB_BUSINESS_API_INTEGRATION）

| 项 | 值 |
|---|---|
| 文档编号 | `D07` |
| 所属工单 | `WO-DSB-ADMIN-01` v1.1（审批对象固定提交 `8959473ae7456793964ed80a2d1b427871005b02`；Owner 2026-12-26 已批准规划执行；规划交付物尚未 OWNER_ACCEPTED） |
| 文档状态 | 规划草案（修订 R2，待 Reviewer 复核）；**候选 v1 未冻结，本文所有接口/字段/状态均为设计建议或候选引用** |
| 证据标注 | `【A 事实】` / `【B 决策】` / `【C 待确认】` / `【D 新待决策】` |

---

## 1. 已签边界（必须遵守）

| 决策 | 内容 | 对后台/API 衔接的约束 |
|---|---|---|
| `OD-WPA-01` Option A | 当前 Yii2 `/api/v1` 为过渡期产品读取 BFF/API 宿主；不接旧站 MySQL | 后台不是 Morrishk；Morrishk 只读 BFF 不得写 Ds Bit 主数据 |
| `OD-WPA-02` Mode R | 实时拉取 + 短期缓存；fail-closed、不回退 Mock、不伪造空结果、不默认展示未经验证陈旧数据；TTL/撤回 SLA 待 `OD-WPA-12`/`EC-DSB-12` | 后台发布/撤回必须考虑 Morrishk 侧缓存失效；上游异常时 Morrishk fail-closed |
| `OD-WPA-03` Option U2 | 目标契约体系 Business API v1；首版核心端点 `GET /products/search`、`GET /products/{product_business_key}`；候选 v1 未冻结前不得视为已生效接口 | 后台规划不得假定候选端点已实现；字段/枚举/分页语义以冻结为准 |
| `OD-WPA-04` 方案 B | 首版整体下线分类维度；MPN exact only；Brand 单选；下线 Package、Stock、Price 筛选；排序采用上游默认排序；不要求 facets；对外 `limit` 最大 50；不透明 `cursor` 安全透传 | 后台发布衔接与搜索映射不得重新引入分类/Package/Stock/Price 等已下线能力 |

---

## 2. 系统交互关系（规划示意）

```mermaid
flowchart LR
    subgraph DSBIT["Ds Bit 侧（规划）"]
        ADMIN["管理后台<br/>产品/身份/文档/审核/发布"]
        DB[("产品主数据存储<br/>【规划建议，不建库】")]
        API["Business API v1（候选，未冻结）<br/>GET /products/search<br/>GET /products/{product_business_key}"]
        AUTH["认证与权限模块<br/>管理员 / API Client（规划）"]
    end
    subgraph MORRISHK["Morrishk 侧（已签边界）"]
        BFF["Yii2 /api/v1 过渡 BFF<br/>Mode R 实时拉取 + 短期缓存"]
        WEB["站点前端 / 用户"]
    end
    ADMIN --> DB
    ADMIN --> AUTH
    API --> DB
    API --> AUTH
    BFF -->|"OAuth Bearer（最小 scope，待 EC-DSB-10）"| API
    WEB --> BFF
    ADMIN -. "发布/暂停/撤回 → 影响公开集合（机制待 EC-DSB-12/OD-WPA-12）" .-> API
```

---

## 3. 后台发布状态与 Business API 可见性（建议，待确认）

| 后台状态（D03） | 是否进入搜索集合（建议） | 是否允许详情读取（建议） | 说明/待确认 |
|---|---|---|---|
| `L1` 草稿 | 否 | 否 | — |
| `L2` 待身份确认 | 否 | 否 | 身份未过准入 |
| `L3` 待资料完善 | 否 | 否 | — |
| `L4` 待审核 | 否 | 否 | 审核中产品不得公开（建议；`OD-WPA-09` 待签） |
| `L5` 审核通过 | 否（建议） | 否（建议） | 是否需显式“发布”动作待 `OD-WPA-09` 确认 |
| `L6` 已发布 | 是（需满足公开闸门） | 是（需满足公开闸门） | 公开条件：发布态白名单 + 身份准入 + 非撤回三重门（建议，`OD-WPA-09` 待签） |
| `L7` 暂停公开 | 否（应从搜索结果移除） | 否（或明确不可用） | 移除时效/恢复规则待 `OD-WPA-12`/`EC-DSB-12` |
| `L8` 已撤回 | 否 | 否（返回 410 或明确错误，待 `OD-WPA-10`/`OD-WPA-12`） | 不可读旧缓存（`degraded_allowed=false` 原则，候选） |
| `L9` 已归档 | 否 | 否 | — |

---

## 4. 对工单 WP-ADMIN-06 十问的回答（建议/待确认）

| # | 问题 | 规划回答（建议） | 状态/依赖 |
|---|---|---|---|
| 1 | 产品何时进入可搜索集合？ | 仅 `L6 已发布` 且满足公开闸门（发布态白名单 + 身份准入 + 非撤回）后；由上游搜索接口的公开过滤参数与站点二次过滤共同保证 | 【C】`OD-WPA-09`/`EC-DSB-07` |
| 2 | 产品何时允许详情读取？ | 同上；`GET /products/{product_business_key}` 仅对已发布且未撤回产品返回 | 【C】`OD-WPA-09`/`EC-DSB-01` |
| 3 | 审核中产品是否允许公开？ | 不允许（建议）；`L4`/`L5` 不公开 | 【C】`OD-WPA-09` 确认 |
| 4 | 暂停产品是否从搜索结果移除？ | 应移除；移除机制与最大延迟待 `OD-WPA-12`/`EC-DSB-12` | 【C】 |
| 5 | 撤回产品返回什么？ | 候选 v1 详情 `410`/`41001`（`degraded_allowed=false`）为候选设计；对外最终 410/404 及防枚举口径待 `OD-WPA-10`/`OD-WPA-12` 确认 | 【C】 |
| 6 | 产品修改后何时对 API 生效？ | 已发布产品变更公开字段需重审（建议）；生效时间=发布动作完成 + 缓存失效/传播（待 `OD-WPA-12`）；不得承诺具体秒数 | 【C】`OD-WPA-09`/`OD-WPA-12` |
| 7 | 缓存如何更新或失效？ | Morrishk 侧缓存 TTL、主动失效、命名空间隔离按 WP-A 要求；具体 TTL/机制由 `OD-WPA-12` 与 `EC-DSB-12` 裁定；后台侧不假设可直接清除 Morrishk 缓存 | 【B】原则；【C】参数 |
| 8 | 上游异常时 Morrishk 如何 fail-closed？ | 超时/401/403/429/5xx/空体 500 → 不回退 Mock、不返回成功空列表、不展示未验证陈旧数据；`50301` fail-closed（按 WP-A 安全契约） | 【B】`OD-WPA-02` |
| 9 | 撤回与缓存 TTL 如何满足 SLA？ | 由 `OD-WPA-12` 定义 SLA 与机制（webhook/轮询/短 TTL 实时校验），`EC-DSB-12` 确认上游实际支持；规划不设已批准数值 | 【C】 |
| 10 | 搜索与详情如何保持身份/发布状态一致？ | 列表与详情均以 `product_business_key` + 发布态/身份准入校验；后台发布/暂停/撤回为单一状态源（内部状态机映射待 `OD-WPA-09`/`EC-DSB-07`） | 【C】 |

---

## 5. 产品发布、暂停、撤回与 Morrishk API 数据更新流程（流程图 3）

```mermaid
sequenceDiagram
    autonumber
    participant OP as 后台操作人<br/>(发布管理员)
    participant ADM as Ds Bit 管理后台
    participant DB as 产品主数据存储（规划）
    participant API as Business API（候选未冻结）
    participant BFF as Morrishk /api/v1（Mode R）
    participant USR as 站点用户

    OP->>ADM: 执行发布（L5→L6，需审核通过）
    ADM->>ADM: 权限校验 + 记录原因 + 审计事件
    ADM->>DB: 更新发布状态为 RELEASED（字段以 EC-DSB-07 收敛为准）
    ADM-->>API: 发布态生效（查询过滤/详情读取以最终契约为准）
    USR->>BFF: 搜索/详情请求
    BFF->>API: 实时拉取（带公开过滤，最小 scope）
    API-->>BFF: 仅返回已发布数据（建议）
    BFF->>BFF: 二次校验发布态/身份 + 短期缓存（TTL 待 OD-WPA-12）
    BFF-->>USR: 200 产品数据

    OP->>ADM: 暂停公开（L6→L7，填写原因）
    ADM->>DB: 状态改为暂停（映射待 EC-DSB-07）
    ADM-->>API: 暂停生效
    Note over BFF,API: 搜索结果应移除；缓存失效/传播 SLA 待 OD-WPA-12 + EC-DSB-12
    BFF->>API: 后续请求
    API-->>BFF: 不再返回该产品（建议）
    BFF-->>USR: 搜索不含该产品；详情不可用/按对外码

    OP->>ADM: 撤回（L6/L7→L8，填写原因）
    ADM->>DB: 状态改为 WITHDRAWN/REVOKED（候选命名，待收敛）
    ADM-->>API: 撤回生效
    Note over BFF,API: 撤回传播与缓存失效机制（webhook/轮询/短 TTL 实时校验）待 EC-DSB-12 确认
    USR->>BFF: 访问已撤回产品
    BFF->>API: 实时查询（不得读旧缓存返回 200）
    API-->>BFF: 410/明确错误（候选 41001，待确认）
    BFF-->>USR: 不可用响应（fail-closed）
```

> 时序图为**规划建议**；图中所有“待确认”项不得视为已批准。发布/暂停/撤回与 API 的实际映射以 `OD-WPA-09`、`OD-WPA-12`、`EC-DSB-07`、`EC-DSB-12` 为准。

---

## 6. 搜索与展示字段映射（建议，严格遵循 `OD-WPA-04`）

| 能力/字段 | 后台内部来源（建议） | 候选 v1 对应（未冻结） | Morrishk 侧处理 | 状态 |
|---|---|---|---|---|
| 搜索关键词 | 产品 MPN（exact） | `GET /products/search` 的 `mpn` + `mpn_match=exact` | `q` 仅映射为 MPN exact；不启用 loose/前缀 | 【B】`OD-WPA-04`；【C】参数名待 `EC-DSB-01` |
| Brand 筛选 | 品牌规范名（单选） | `brand` 单字符串 | 单选查询 | 【B】`OD-WPA-04`；【C】格式待确认 |
| 分类 | 首版下线（不维护映射） | 候选有 taxonomy/category 接口，但**不纳入** | 不调用、不展示 | 【B】`OD-WPA-04` 方案 B |
| Package/Stock/Price 筛选 | 首版下线 | 候选无对应查询参数/字段 | 下线筛选；排序采用上游默认排序 | 【B】`OD-WPA-04`；【C】`OD-WPA-08` 决定价格/库存字段本身 |
| facets | 不要求 | 无冻结 facets 约定 | 不展示分面 | 【B】`OD-WPA-04` |
| 排序 | 上游默认排序 | 候选无 `sort` 参数 | 不提供站点自定义排序 | 【B】`OD-WPA-04`；【C】排序稳定性待 `EC-DSB-01` |
| 分页 | 对外 `limit` 最大 50 | 候选 `limit` 默认 50 最大 200、`cursor` | 对外 ≤50；不透明 cursor 安全透传（废除 `/^synth:\d+$/`） | 【B】`OD-WPA-04`；【C】游标语义待 `EC-DSB-01` |
| 详情定位 | 产品业务键（编码待冻结） | `GET /products/{product_business_key}` | 详情 URL 方案待 `OD-WPA-05` | 【C】 |
| 列表摘要字段 | 后台产品摘要（建议字段待 `EC-DSB-07`） | `ProductRef` 仅 `product_business_key`/`mpn_norm`/`brand_norm`（候选窄字段） | 若逐条回拉详情会 N+1，须 `EC-DSB-01` 明确 `items` 字段 | 【C】 |
| 发布/撤回状态 | 后台生命周期状态（建议 9 阶段） | `VisibleState`/`release_state`/`gates` 未收敛 | 站点按 `OD-WPA-09` 三重门二次过滤 | 【C】`OD-WPA-09`/`EC-DSB-07` |
| 价格/库存字段 | 【C】`OD-WPA-08` 未定 | 候选无价格/库存字段 | 不展示或按 `OD-WPA-08`；不得编造 | 【C】 |

---

## 7. 缓存、撤回与故障语义（引用 WP-A，不重复设参数）

- 【B】`OD-WPA-02`：不回退 Mock、不伪造空结果、不默认展示未验证陈旧数据；上游异常 fail-closed。
- 【C】`OD-WPA-12`/`EC-DSB-12`：撤回机制（webhook/轮询/短 TTL 实时校验）与 SLA 未定；候选 `/taxonomies/{id}/changes` 是分类变更流，**不能**当作产品撤回流。
- 【C】缓存 TTL、主动失效、多实例缓存一致性未定；缓存 key 需含 `<env>:<provider_id>:<contract_profile_version>:<mpn_normalizer_version>` 命名空间（WP-A 要求）。
- 【B】`degraded_allowed=false`（候选原则）：收到撤回/410 时不得读旧缓存返回 200。
- 【C】sitemap/前端 SSR/ISR 缓存是否纳入撤回 SLA 待 `OD-WPA-12` 确认。

---

## 8. 待确认事项

| 编号 | 事项 | 关联 | 状态 |
|---|---|---|---|
| `EC-DSB-01` | 候选 v1 接口范围、参数、游标语义、`items` 字段、排期 | WP-A | 【C】未发送 |
| `EC-DSB-02` | 候选 v1 Phase 0 阻断（IQ-05/09/15）与冻结证明 | WP-A | 【C】未发送 |
| `EC-DSB-07` | 发布状态枚举收敛、字段清单 | WP-A | 【C】未发送 |
| `EC-DSB-12` | 撤回事件/增量机制与 SLA | WP-A | 【C】未发送 |
| `OD-WPA-09` | 发布公开策略与最小 Scope | WP-A | 【C】待签 |
| `OD-WPA-12` | 撤回 SLA 与缓存失效模式 | WP-A | 【C】待签 |
| `OD-WPA-10` | 对外错误码映射（撤回返回 410/404 等） | WP-A | 【C】待签 |
| `OD-WPA-08` | 价格/库存字段权威来源 | WP-A | 【C】待签 |
