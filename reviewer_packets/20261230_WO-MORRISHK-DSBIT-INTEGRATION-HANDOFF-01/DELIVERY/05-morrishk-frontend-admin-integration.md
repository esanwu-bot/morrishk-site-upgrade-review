# 05 — Morrishk 前后台功能衔接设计

| 字段 | 内容 |
|---|---|
| 报告日期 | 2026-12-30（Asia/Shanghai） |
| 核查基线 | Morrishk 主工作树 `058d4c3`（管理后台 Stage 2-C）；Morrishk `product-query-rev1` `0146cee`（公开前台产品查询合成实现）；Ds Bit Admin/API `a97fda1` |
| 设计性质 | **仅设计建议，不实现**；不修改任何 Morrishk/Ds Bit 代码、配置、数据库、权限或 OAuth；不启动、不部署、不推送 |
| 核心结论 | Morrishk 当前前台与后台都是本地合成/本地库实现，真实 Ds Bit Provider 未实现；建议首期只做**只读产品与文档摘要**，所有上传/删除/解析启动/审核/发布留在 Ds Bit Admin；对外 API 现状不足以支撑列表/搜索/文档关联，须先完成 WO-02/WO-03 |

## 0. 证据口径

- **已由代码证实**：Morrishk `config/api.php`、`ProductServiceFactory.php`、`DsBitProductProvider.php`、`DisabledDsBitProductProvider.php`、`ProductQueryController.php`、rev1 `frontend/src/lib/api/client.ts`、`product-finder` 页面/Server Action；Morrishk `config/admin-api.php`、`admin/src/pages/Product*`、`admin/src/api/products.ts`；Ds Bit Admin 路由与权限。
- **仅历史文档声明**：Stage 2-C UI 自动化 16 passed 与验收状态；本轮未重跑、未修改。
- **Agent 推断或建议**：§3～§5 的架构、页面字段、映射与交互设计。
- **尚未验证**：真实浏览器当前运行态、实际 `.env.local`、本地数据库当前产品数据、真实 OAuth/Keycloak 环境。

## 1. 现有 Morrishk 前后台能力盘点

### 1.1 公开前台（Yii2 `/api/v1` + Next.js）

| 项目 | 现状 | 证据等级 |
|---|---|---|
| 已有 API 路由 | `health`、`home`、`search`、`models/<mpn>`、`inquiries`；rev1 增加 `products/query`、`products/detail/<key>` | 已由代码证实 |
| 数据源开关 | `PRODUCT_DATA_PROVIDER` 默认 `mock`，`DSBIT_PRODUCT_READ_ENABLED` 默认关闭；任何非 mock 或打开 DsBit 开关 → `ProductViewService` blocked，fail-closed，不构造替代 Mock，不发起真实请求 | 已由代码证实 |
| 真实 Ds Bit 接入 | 仅 `DisabledDsBitProductProvider`，调用即失败；无 OAuth/HTTP Client、无 token 缓存、无网络实现 | 已由代码证实 |
| 前台 `product-finder` | rev1 新增页面；Server Action 在 Next.js 服务端调用本地 Yii BFF；显示 `SyntheticDataNotice`，页面 `noindex,nofollow`；数据全部为本地 Mock/Synthetic | 已由代码证实 |
| 前台页面字段 | 摘要：`product_business_key`、`mpn`、`brand`、`brand_key`、`summary`、`attributes`、`documents_count`、`identity_state`、`data_origin`；详情：`primary_doc_ref`、`documents[{ref,version,label,type}]` 等 | 已由代码证实（rev1 `client.ts` 类型解析） |
| 与 Ds Bit v4 的关系 | 本地合成查询字段与 Ds Bit `product.read` v4 的 8 字段不同；当前无适配器把 Ds Bit v4 响应映射为 `products/query` / `products/detail` 所需列表与 `documents` 字段 | 已由代码证实 |
| **基线冲突** | `foundation-wt`（058d4c3）不含 `product-finder` 与 `/products/query`、`/products/detail`；rev1（0146cee）从 `fd25ab5` 分叉，前端 diff 共涉及 15 个文件（少 1980 行） | 已由 Git 差异证实 |

### 1.2 管理后台（Stage 2-C React SPA）

| 项目 | 现状 | 证据等级 |
|---|---|---|
| 路由与页面 | `/login`、`/products` 列表、`/products/new`、`/products/:id` 查看、编辑；`admin/src/pages/LoginPage.tsx` 含既有 T02 回跳修复与未提交 DEV 卡片改动 | 已由代码/Git 状态证实；未重跑 UI |
| API | 本地 Yii `/api/admin`：认证/CSRF/me/logout、产品 form-options、列表、详情、创建、更新（PATCH，带 revision 乐观锁）；无删除/上传/解析/审核/发布路由 | 已由代码证实 |
| 产品字段 | 本地产品 `id`、`partNumber`、`partUrl`、`bigCat/smallCat/mid`、`description`、`quantity`、`inStock`、`unitPrice`、`isPut`、`lifecycle`、`rohs`、`imgId/hasImage`、`pdfId/hasPdf`、`md5`、`dataAttr`、`priceNew`、`revision` 等 | 已由代码证实 |
| 媒体标记语义 | `pdfId/hasPdf` 是 Morrishk 本地产品媒体字段，仅表示本地文件/占位标记；与 Ds Bit `document_id`、`SOURCE_PDF`、R1 六类产物无映射关系 | 已由代码证实；不得复用为真实集成字段 |
| 与 Ds Bit 的关系 | 无任何 Ds Bit 调用、无文档/版本/解析/证据/正式参数视图；当前为纯本地产品管理 | 已由代码证实 |

### 1.3 Ds Bit 管理后台（应保留的权威操作面）

- 已有完整写入能力：文档登记/版本、SOURCE_PDF 上传、Parser Run 启动、产物/证据查看、R3 审核、产品/文档 link/unlink、R4 生命周期发布；角色 R1～R5 与 R3/R4 分离。
- 因此首期集成不应在 Morrishk 重建这些写能力，也不应把 Ds Bit 内部管理 API 暴露给浏览器；Morrishk 只有只读展示，写入操作指向/保留在 Ds Bit Admin 授权环境内（是否提供跳转链接由后续安全评审决定，不能带内部路径或自动登录）。

## 2. 目标集成边界（建议）

```text
Morrishk Browser
   ├─ 公开前台（Next.js Server Action / RSC）
   │       └─ Morrishk Yii2 BFF (/api/v1，仅服务端调用下游)
   └─ Morrishk Admin SPA
           └─ Morrishk Yii2 Admin API (/api/admin，Session+CSRF+RBAC)
                         │  （服务端持有 OAuth Client Credentials / Token 缓存）
                         ▼
             Ds Bit Business API（只读、受控 Scope、审计、禁止路径）
                         │
                         ▼
             Ds Bit 内部数据/存储（Morrishk 永远不可直接连接）

Ds Bit Admin（独立系统，R1～R5 内部人员）：
  上传 PDF / 管理文档版本 / 启动 Parser / 查看产物 / R3 审核 / R4 生命周期发布
```

硬边界：

- Morrishk 只能经 Business API 获取最小必要只读数据；**禁止直连 Ds Bit PostgreSQL**，禁止读取 Ds Bit Admin 文件目录、本地存储、对象存储或 `storage_relpath/source_origin_path/run_dir`。
- 令牌/Client Secret 仅保存在 Morrishk 服务端环境，不下发浏览器、不写日志、不出现在前端 bundle；浏览器只访问 Morrishk 同源 BFF。
- 默认 `PRODUCT_DATA_PROVIDER=mock` / `DSBIT_PRODUCT_READ_ENABLED=false` 的 fail-closed 行为保持；开启真实 Provider 需显式配置与独立授权，不允许失败时回退合成数据。
- 首期不开放 `evidence.read`；不上传/删除/替换产品，不启动 Parser，不创建/修改 Candidate/Evidence/QC/Review/Formal Parameter，不发布正式参数。

## 3. 首期只读功能衔接设计（全部为建议，不实现）

### 3.1 公开前台

| 页面/模块 | 建议展示 | 数据来源（目标合同，当前未实现） | 明确不展示 |
|---|---|---|---|
| 产品搜索/列表（`/product-finder` 或统一产品入口） | 品牌、MPN、确认状态摘要、文档数量、来源/数据时间标识 | `GET /products/search` 或等价只读列表/查询接口（需 WO-02 冻结）；支持 MPN/品牌查询、稳定分页游标 | 内部 `document_id`、内部路径、Evidence 内容、未授权价格/库存 |
| 产品详情页 | 品牌、MPN、`brand_status`/`mpn_status` 两维身份状态、公开摘要、文档列表摘要（标题/类型/版本标签/解析状态/QC 状态摘要） | `GET /products/{business_key}` + `GET /products/{business_key}/documents` 或等价合同（需冻结） | 原始 PDF 下载（首期不开放）、原始 JSON/Parquet、Evidence 截图、内部运行路径、审核人/备注、正式参数（未发布模型） |
| 空/错误状态 | 无结果、不可用、服务暂不可用、来源披露 | Morrishk BFF 统一错误映射；不得把上游 401/403/500 原样暴露 | 不显示内部错误堆栈、路径、Token、数据库/表名 |
| 合成数据标识 | 在真实接入前继续保留 `SyntheticDataNotice` 与 `noindex`；接入真实数据后按数据来源字段显示来源与更新时间，不能默默去掉披露 | 数据来源元数据（合同需明确字段） | 禁止把合成/Mock 数据标为真实 Ds Bit 数据 |

**当前阻断**：当前 `product.read` v4 只按 `document_id` 返回 8 字段，既没有列表/搜索，也没有 `business_key`、文档列表、解析摘要或 QC 字段；`product-finder` 当前依赖的 `products/query` 与 `products/detail` 返回的是本地合成 schema。因此前台设计必须等 WO-02/WO-03 定义并实现新只读合同后才能接入；本轮不写代码。

### 3.2 管理后台（Stage 2-C 产品详情扩展）

建议在现有产品详情页增加一个**只读**区块“Ds Bit 资料与解析摘要”（仅设计）：

| 区块 | 内容 | 交互约束 |
|---|---|---|
| 产品关联标识 | 本地产品 `id` / `partNumber`；若后续建立显式映射，可展示 Ds Bit 产品业务引用（不透明字符串）与映射状态 | 无映射时显示“未关联”，不按 MPN 自动匹配/自动写回 |
| 关联文档列表 | 文档标题、类型、来源披露、版本标签、版本状态、文档关联角色（主/支持）；支持按版本展开 | 只读；不提供上传、删除、替换、link/unlink 按钮 |
| 最新解析摘要 | 最近 Parser Run 的 `parser_run_id`（可显示公共引用）、`run_status`、`qc_status`（保留 `PASS_WITH_WARNINGS`）、解析计数、六类产物摘要 | 不显示 `run_dir`、`manifest_relpath`、内部存储路径；不提供“启动解析”按钮 |
| 产物六类摘要 | 每类产物状态：`REGISTERED` / `NOT_PRODUCED` / 未生成；`DERIVED_PDF` 明确显示 `NOT_PRODUCED`，不显示假下载/假哈希 | 首期只显示元数据，不提供原始内容下载；证据区域保持不开放 |
| 审核与正式参数 | 显示“正式参数：未发布（当前系统不支持正式参数发布）”；如未来开放，只读展示状态并跳转独立审核流程 | 不提供审核、确认、驳回、发布按钮；不在 Morrishk 创建 Review |
| 跳转管理 | 可显示“在 Ds Bit 管理后台查看”的提示（是否可跳转需域名白名单/无自动登录/不传 token） | 不暴露 Ds Bit Admin API、Cookie 或本地文件 URL |

### 3.3 数据映射建议（不构建隐式等价）

| Morrishk 展示项 | 目标 Ds Bit 来源（建议） | 约束 |
|---|---|---|
| 品牌 / MPN | 产品读取合同的 `brand`/`mpn`（当前 v4 存在） | 显示前检查身份状态；未确认时不得宣称正式产品身份 |
| 身份状态 | `identity_status.brand_status/mpn_status`（当前 v4 存在） | 两个维度独立展示，不合并为单一“已确认” |
| 文档版本 | 文档/版本合同（需新增） | 当前 v4 只有单文档 `document_version` 可空字符串；null 必须显示“无可靠版本依据”，不得填空/猜值 |
| 解析状态 / QC 状态 | 解析摘要合同（需新增） | 保留 `PASS_WITH_WARNINGS`、`FAIL`、`NOT_RUN`；不得简化成通过/失败二元 |
| 产物类型状态 | 六类产物摘要合同（需新增） | `DERIVED_PDF` 永远允许显示 `NOT_PRODUCED`；不得把数据库有行当文件存在 |
| 本地 `pdfId/hasPdf` | 不映射 | 保留为 Morrishk 本地上传媒体标记，与 Ds Bit 文档/产物完全分离 |
| 价格/库存/供应商等 | 不来自 Ds Bit | 继续由 Morrishk 本地管理；不得从 Ds Bit 解析结果伪造价格/库存 |
| 产品主键 | 本地 `id` 与 Ds Bit 产品引用分开保存/显示 | 禁止把本地 `id` 当 Business API `uid/pbk1`；禁止用 MPN 自动合并 |

## 4. 错误、缓存与安全交互建议

| 场景 | 建议行为 |
|---|---|
| Business API 401/403 | Morrishk 服务端记录结构化告警（不含 token），向用户返回统一“暂不可用/无权限”错误，不暴露上游原因与资源存在性 |
| 404/不可见 | 按合同定义为无权限或不存在；前端展示统一不可用，不区分资源存在性（遵守 Ds Bit D-28 不泄漏原则） |
| 500/503/超时 | fail-closed；不降级到 Mock/Synthetic；不展示半截数据；提供重试入口但设置服务端退避/超时 |
| 缓存 | 首期不缓存敏感文档/解析内容；若缓存元数据必须短 TTL、含数据来源/更新时间、不得跨用户泄漏；变更后不得显示陈旧发布状态 |
| 浏览器与 Token | 仅 Morrishk 服务端持有 Client Credentials/Bearer；浏览器无 token、无 Ds Bit 域名直连；CSP 禁止混合内容 |
| 审计与日志 | Morrishk 记录 request_id/correlation_id、操作者、时间、结果；不记录 token/secret/Evidence 原文/内部路径 |
| 来源披露 | 继续区分 `SYNTHETIC_TEST_DATA` / `REAL_BUSINESS_DATA` / 测试夹具来源；显示数据来源与合成提示，真实接入前不得移除提示 |

## 5. 明确不做（首期及本工单）

- 不在 Morrishk 实现 PDF 上传、删除/替换产品、删除/撤回文档、启动/取消 Parser Run、创建/修改 Candidate/Evidence/QC/Review、发布正式参数。
- 不在 Morrishk 提供 Artifact 原始文件下载、Evidence 截图/明细浏览或 `evidence.read`。
- 不修改 Stage 2-C 已验收代码、UI 自动化测试与既有 LoginPage 未提交改动；不处理本地写凭据 `OPEN` 事项（另立独立授权）。
- 不启动本地 5174/8081、8090 等服务，不连接数据库，不调用真实 Ds Bit；本报告只是设计与差距说明。

## 6. 依赖与验收建议

| 依赖 | 当前状态 | 对 UI 的影响 |
|---|---|---|
| WO-02 Business API 合同冻结 | `NOT_GRANTED` | 没有合同就没有可接入字段/错误/分页/权限语义 |
| WO-03 Ds Bit 只读投影与数据桥接 | `NOT_IMPLEMENTED` | 当前无法从 Admin 产品/文档/产物形成对外响应 |
| WO-04 Morrishk 真实 OAuth Provider | `NOT_IMPLEMENTED` | 当前真实 Provider 只会 fail-closed |
| 前台基线统一 | 未解决：`058d4c3` 与 `0146cee` 分叉 | 必须先由 Owner 确认统一基线，不能在两个 worktree 分别实现 |
| 只读 UI 验收 | 未开始 | 无上传/解析/审核/发布按钮；错误/空/加载/来源披露状态完整；无内部路径/token 泄漏 |

## 7. WP-05 结论

- 建议采用“Morrishk 只读 BFF → Ds Bit Business API；Ds Bit Admin 保留全部写操作”的分层设计；首期前台展示产品身份摘要与文档/解析摘要，后台增加只读“Ds Bit 资料与解析”面板。
- 当前合同与数据桥接不支持该设计，必须等 WO-02/WO-03 与 WO-04 完成并获得独立授权后才能编码；本轮未修改任何前后台代码。