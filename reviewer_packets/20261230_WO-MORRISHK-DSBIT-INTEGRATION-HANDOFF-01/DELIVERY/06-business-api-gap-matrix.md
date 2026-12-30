# 06 — Business API 合同 / Scope / 权限差距矩阵

| 字段 | 内容 |
|---|---|
| 报告日期 | 2026-12-30（Asia/Shanghai） |
| 核查基线 | Ds Bit API `a97fda1`：`src/icpdf/api/*`、`admin/src/dsbit_admin/*` 内部参考；`WO-INT-01` 历史决策包（`CONTRACT_PROPOSED`，D-INT-01～12 `NOT_DECIDED`）；Morrishk `058d4c3` / rev1 `0146cee` |
| 现状合同 | 已实现的对外合同面仍只有 `product.read` v4 单接口 `GET /product/read/{document_id}`；候选 Business API v1 仍未冻结（历史记录 `CONFIRMED_AUTHORIZATION=0/75`、正式可执行 `0/75`） |
| 核查方式 | 只读源码/迁移/历史决策包；未启动服务、未连库、未调用 API、未检查真实 Keycloak/凭证；本表不授予任何权限 |
| 红线 | Morrishk 只能通过受控 Business API 获取允许数据；禁止直连 Ds Bit DB、Admin 文件目录或底层存储；`evidence.read` 不属首期授权；不得把候选设计、Mock/Synthetic 或本地 Admin 预览接口当作已生效对外合同 |

## 0. 状态定义（本表严格使用）

| 状态 | 含义 |
|---|---|
| `EXISTS_AND_VERIFIED` | 在固定源码中确认存在对应实现/合同，行为可由代码与相关文件直接核对；不等于生产运行态已部署或已完成端到端验收 |
| `EXISTS_NOT_VERIFIED` | 相关文件/配置/迁移或实现存在，但运行态、数据库实态或真实环境状态本轮无法确认（未连接/未启动/无环境） |
| `NOT_IMPLEMENTED` | 当前没有对应实现、数据模型或接口 |
| `NOT_AUTHORIZED` | 工单/现有权限边界明确不授权，或只能在独立授权后实施（包括严禁的直连/写入/首期 Evidence） |
| `NOT_IN_CONTRACT` | 当前已实现的对外合同（`product.read` v4）没有该能力/字段/错误语义；候选设计存在也不算生效 |
| `BLOCKED` | 依赖前置条件未满足（契约未冻结、无 OAuth/数据桥接等），当前无法进入联调或验收 |

## 1. Business API 能力差距矩阵

| # | 能力 / 端点 / 权限 | 当前内部实现事实（只读核查） | 对外合同主状态 | 说明 / 证据等级 |
|---:|---|---|---|---|
| 1 | `GET /product/read/{document_id}` 最小产品读取 | 已实现；仅按 `document_id`；要求 `product.read` scope；L1 认证 → L2 Scope → L3 资源检索 | `EXISTS_AND_VERIFIED` | 已由 `handlers.py`、`auth.py` 证实；运行态尚未验证 |
| 2 | v4 200 响应 8 字段（`uid/pbk1/brand/mpn/identity_status/document_id/document_version/normalizer_version`） | 严格模型校验，禁止额外字段；`uid/pbk1` 仅在品牌与 MPN 双 CONFIRMED 时可非 null；`document_version` 可 null | `EXISTS_AND_VERIFIED` | 已由 `models.py` 证实；无 lifecycle/Evidence/参数/路径 |
| 3 | v4 400/401/403 错误语义 | 400 `INVALID_REQUEST`；401 `MISSING_CREDENTIALS` / `INVALID_TOKEN`；403(a) Scope 不足带挑战头；403(b) 资源不可见无挑战头且与 400/401 不因资源变化 | `EXISTS_AND_VERIFIED` | 已由 `auth.py`、`handlers.py` 证实 |
| 4 | JWT 认证实现（RS256、issuer/Audience/JWKS、TTL ≤300s、`azp`） | 已实现验证侧；缺省无 sink/无真实环境注入时为 fail-closed 装配 | `EXISTS_AND_VERIFIED` | 已由 `jwt_verifier.py` 证实；真实 issuer/JWKS/Keycloak 配置尚未验证 |
| 5 | 产品列表 / 搜索（按 MPN、品牌、分页游标） | 无外部端点；仅有 Admin 本地 `search-preview` 与会话接口，不可外推 | `NOT_IN_CONTRACT` | 当前 `product.read` 无此路由；候选 v1 仅未冻结文档；实现也是 `NOT_IMPLEMENTED` |
| 6 | 按产品业务键/MPN 获取产品详情 | 无外部端点；v4 只接受 `document_id`；Admin 内部产品读取不是同一合同 | `NOT_IN_CONTRACT` | 已由 `handlers.py` 证实；候选设计不等于合同 |
| 7 | 产品关联文档列表 / 版本元数据 | Admin 内部有 `product_documents`、`documents`、`document_versions`；无对外端点 | `NOT_IN_CONTRACT` | 内部模型存在（已由代码证实）；对外暴露与数据桥接均为 `NOT_IMPLEMENTED` |
| 8 | Parser Run 摘要 / 状态 / 结果摘要 | Admin 内部有 `parser_runs`、`GET /api/parser-runs/...`；对外无 | `NOT_IN_CONTRACT` | 内部接口需 Admin 会话/`doc.read`；不是 Business API |
| 9 | 六类 Artifact metadata 列表（含 `DERIVED_PDF NOT_PRODUCED`） | Admin 内部有 `document_artifacts`、trace/verify/content；对外无 | `NOT_IN_CONTRACT` | 已由代码证实；对外不得包含内部定位 |
| 10 | Artifact 内容下载（PDF/JSON/Parquet） | 仅 Admin 会话内部 integrity-verified 读取本地存储；无对象存储/签名 URL/对外下载设计 | `NOT_IMPLEMENTED` | 已由代码证实内部能力；首期建议不开放（建议） |
| 11 | Evidence 明细读取 / `evidence.read` | Admin 内部结果页可取 Evidence 详情；无对外端点；`evidence.read` 仅属 Scope v2 候选名，历史授权 0/75 | `NOT_AUTHORIZED` | 工单明确首期不得扩大 `evidence.read`；已由 `WO-INT-01` 矩阵与代码证实 |
| 12 | 候选参数 / 审核状态对外读取 | Admin 内部结果含 `parameters`、`reviews`；无对外端点 | `NOT_IN_CONTRACT` | 候选来自 JSON 现场构造，非正式参数；对外实现 `NOT_IMPLEMENTED` |
| 13 | QC 状态 / warnings 对外读取 | Admin 内部有 `qc_status`、warnings；对外无 | `NOT_IN_CONTRACT` | `PASS_WITH_WARNINGS` 必须保留；对外实现 `NOT_IMPLEMENTED` |
| 14 | 正式参数读取 | 无正式参数表/模型/端点；`formal_parameter_set` 为空且计数强制 0 | `NOT_IMPLEMENTED` | 已由代码/样本证实 |
| 15 | 正式参数发布 | 无发布模型/API；审核 `CONFIRMED` 不自动发布；工单明确须独立授权 | `NOT_AUTHORIZED` | 当前也未实现；任何发布动作必须独立工单，不因本工单启动 |
| 16 | OAuth 2.0 Token 签发端点（供 Morrishk Client Credentials） | 无 `POST /oauth/token` 实现；`product.read` 只实现验证侧；Admin 内部 OIDC 框架不是对外签发服务 | `NOT_IMPLEMENTED` | 已由 `handlers.py`/`server.py`/Admin 代码证实 |
| 17 | 真实 Keycloak / Client 注册 / Scope 授予 / 凭证配置 | 本工单未检查、未授权；不得注册/修改 Client、Scope、ACL 或凭证 | `NOT_AUTHORIZED` | 权限边界；真实环境状态不应假设存在 |
| 18 | 其他候选 Scope：`product.publish.read`、`product.version.read`、`product.category.read`（以及命名未统一的 `product.evidence.read`） | `WO-INT-01` 历史候选矩阵 5 scope × 15 端点 = 75 组合，`CONFIRMED_AUTHORIZATION=0/75`，正式可执行 0/75；D-INT 全部 `NOT_DECIDED` | `NOT_IN_CONTRACT` | 候选设计不生效；当前只有 `product.read` v4 单接口生效映射；Scope 冻结属 WO-02 |
| 19 | `product.read` 读取数据源与 Admin 产品/文档桥接 | `product.read` 只读 `icpdf_wp02_test` 的 `product_read.*`；Admin 使用 `dsbit_admin.*`；无投影、同步、外键或跨 schema 查询 | `NOT_IMPLEMENTED` | 已由代码/迁移证实；这是当前最大的数据断点 |
| 20 | Morrishk 真实 `DsBitProductProvider` + OAuth Client 实现 | 仅 `DisabledDsBitProductProvider`；`ProductServiceFactory` 遇非 mock/DsBit 开关即 fail-closed；无 HTTP/OAuth/token 缓存代码 | `NOT_IMPLEMENTED` | 已由 Morrishk 代码证实 |
| 21 | 500/503/JWKS 故障/429 限流的统一合同错误语义 | 当前 500 为空体、JWKS 不可用走 500、DB 故障走 500；未实现 503/504/429；这些未进入 v4 冻结错误体 | `NOT_IN_CONTRACT` | 工单与 `WO-INT-01` 已记录为待 Owner 决策（D-INT-06/08 等） |
| 22 | 最小审计实现（JSONL，`product.read` 固定字段） | 本地服务入口注入 `JsonLineAuditSink`；成功 200 前审计写失败 fail-closed 空体 500；非成功响应 fail-open 告警；不记录 token/响应体 | `EXISTS_AND_VERIFIED` | 已由 `audit.py`/`handlers.py` 证实；保留期/生产审计存储/访问控制 `NOT_IMPLEMENTED` |
| 23 | 生产级审计存储、保留期 12 个月、访问名单、检索 | 仅有本地追加 JSONL；无到期/归档/删除/角色访问/检索 | `NOT_IMPLEMENTED` | 已由代码证实；生产审计存储另行授权 |
| 24 | 产品生命周期/公开状态对外字段（`lifecycle_status` 等） | v4 模型明确不包含；当前 `lifecycle_stage` 仅 Admin 内部字段 | `NOT_IN_CONTRACT` | 若未来加入属合同变更；候选 UI 不得擅用内部状态 |
| 25 | 分类/ Taxonomy / Category 对外端点（候选 v1 第 7～15 项等） | 无对外实现；只有历史候选合同设计 | `NOT_IN_CONTRACT` | `WO-INT-01` 候选矩阵 0/75；未冻结 |
| 26 | 文档关联/解绑、PDF 上传、Parser Run 启动、审核、产品生命周期发布等外部写能力 | Admin 内部有相应写路由与 R1～R4 权限；Morrishk 不应获得这些写接口 | `NOT_AUTHORIZED` | 外部写合同不存在且本工单禁止实施；Morrishk 首期只读 |
| 27 | Morrishk 直接连接 Ds Bit PostgreSQL 或访问 Admin 文件/对象存储 | 没有任何允许路径；工单禁止 | `NOT_AUTHORIZED` | 强制边界：只能经 Business API |
| 28 | `product.read` 本地隔离测试库当前 Schema/数据实态 | 迁移 `001_product_read_schema.sql` 存在；代码限定 `icpdf_wp02_test` 与只读事务；本轮未连库 | `EXISTS_NOT_VERIFIED` | 已由代码/迁移证实存在；实际表/数据状态尚未验证 |
| 29 | Admin `business-api` 本地检查预览接口 | Admin 内部有 `/api/business-api/product-read/{document_id}`、`/api/business-api/search-preview`，需 Admin 会话；仅本地预览/协调，不是对外合同 | `EXISTS_AND_VERIFIED`（仅内部） | 已由 `app.py`/`business_api.py` 证实；不得作为 Morrishk 可调用端点或合同证据 |
| 30 | 当前 Morrishk 运行态开关/本地凭据/本地服务状态 | 代码默认 mock 且 DsBit 关闭；实际 `.env.local`/端口/进程未检查；Stage 2-C 本地写凭据限制 `OPEN` 属既有披露 | `EXISTS_NOT_VERIFIED` | 已由代码证实默认值；实际运行态尚未验证 |
| 31 | 生产部署、公网/跨域拓扑、TLS、CORS、生产数据访问 | 本工单禁止；当前只有 loopback 本地服务入口 | `NOT_AUTHORIZED` | 部署/生产访问均未授权；生产数据访问明确 `NOT_GRANTED` |
| 32 | 受控环境真实端到端联调（Morrishk → Business API → Ds Bit 数据） | 前置依赖未满足：合同未冻结、数据桥接未实现、真实 OAuth/Provider 未实现、Evidence 首期不开放 | `BLOCKED` | 只能先做 WO-02/WO-03/WO-04；本轮不能把 Mock/Synthetic 测试当真实集成 |

## 2. 按边界的重点结论

1. **当前真正对外可用的只有一条最小读取接口**：`GET /product/read/{document_id}` + `product.read` + 8 字段 + 400/401/403 语义。任何“列表/搜索/文档关联/解析产物/QC/候选/审核/正式参数”对外说法都不成立。
2. **Admin 内部能力不等于 Business API**：Admin 具备文档/版本/Run/六类产物/Review/Evidence 内部管理，但全部需 Admin 会话；`/api/business-api/*` 也只是本地检查预览，不能给 Morrishk 直连或绕过授权。
3. **数据源未打通**：`product.read` 查 `icpdf_wp02_test.product_read.*`，Admin 用 `dsbit_admin.*`；没有投影/同步。即使 `product.read` 合同存在，也读不到 Admin 的新文档/解析结果。
4. **Scope 仍未冻结**：`evidence.read` 不属首期授权；候选 v1 五个 Scope 的 75 组合历史核对 0/75、D-INT 全部未决；不能自行扩 Scope 或复用 `product.read` 读取 Evidence。
5. **写能力明确不授权**：上传/解析启动/审核/正式参数发布/产品管理写操作留在 Ds Bit Admin，Morrishk 首期不得代理；正式参数发布必须独立工单和明确授权。
6. **当前真实联调为 `BLOCKED`**：先完成 WO-02（合同/Scope/OAuth 决策冻结）、WO-03（数据桥接/只读投影）、WO-04（Morrishk 真实 Provider）；在此之前只能做只读准备和隔离单元验证，且不得宣称真实集成可用。

## 3. 需 Owner 决策的前置事项（建议，未裁定）

- 是否接受并冻结最小只读 v1 端点集合（列表/搜索/详情/文档摘要/解析摘要）及对应 Scope 命名（尤其 `evidence.read` 与 `product.evidence.read` 统一问题）。
- 是否允许 `product.read` 数据源从隔离 `product_read` 投影接入 Admin 数据桥接，以及投影的责任系统、同步/异步方式、失败与对账策略。
- 是否维持首期不开放 `evidence.read` 与 Artifact 原始内容下载（建议维持）。
- 正式参数是否立项独立模型与发布工作单（建议 `WO-06B` 独立授权，不并入本首期）。
- 错误合同（500/503/429/JWKS 故障）与生产审计存储、保留期、角色访问的独立安全决策。
- Morrishk 前台统一基线（`058d4c3` vs `0146cee`）的合并/取舍由 Owner 另行决定，本工单不合并、不提交。