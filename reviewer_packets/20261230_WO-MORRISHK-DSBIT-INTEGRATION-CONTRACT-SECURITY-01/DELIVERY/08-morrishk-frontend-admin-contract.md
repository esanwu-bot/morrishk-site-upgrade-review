# 08 — Morrishk 前后台调用边界与集成合同

| 字段 | 内容 |
|---|---|
| 工单 | `WO-MORRISHK-DSBIT-INTEGRATION-CONTRACT-SECURITY-01` |
| 文件 | `08-morrishk-frontend-admin-contract.md` |
| 日期 | 2026-12-30 |
| 性质 | 前后台只读调用边界设计；**不实现 UI/Provider，不修改源码，不合并分支** |
| 基线 | Morrishk foundation `058d4c3111a7a7820ddec56d02197d5f1cdfab78`；rev1 `0146cee49adb88cf6cff203b5e8629358ea079a5`；Ds Bit `a97fda181a38a502976a3ec544e56c78bbaff1d2`；Handoff-01 `2cda0c6f7b4307488c0cc4e486e29b5881f19694` |

## 0. 现状事实（`VERIFIED_FACT`）

| 事实 | 证据 |
|---|---|
| Morrishk 主工作树 `foundation-wt` 当前分支 `feat/20261229-wo-morrishk-admin-02-stage2c-product-write`，HEAD `058d4c3`；工作区非干净（既有 `admin/src/pages/LoginPage.tsx`、`tools/admin-api/setup-test-db.php` 修改；`docs/implementation/WO-MORRISHK-ADMIN-02/`、`tests/admin-ui/` 等未跟踪），属已接受/待保留工作，不得被本工单改动 | Handoff-01 基线；工作树状态；已接受 Stage2-A/B/C 提交见 01 |
| Morrishk 产品查询 rev1 worktree `E:\workspace\.scratch\morrishk-site-wo-product-query-rev1`，分支 `feat/wo-web-product-query-local-01-rev1`，HEAD `0146cee`，干净；与 foundation-wt 在 `fd25ab5` 分叉；包含 `frontend/src/lib/api/client.ts`、`actions.ts`、`controllers/api/v1/ProductQueryController.php`、`service/products/*`、`frontend/src/components/product-finder` 等本地 Mock/Synthetic 实现；foundation-wt 不含这些前端文件 | Handoff-01 08；rev1 仓库状态 |
| Morrishk 当前产品数据全部为 Mock/Synthetic；真实 Ds Bit Provider 未实现/未启用 | `DsBitProductProvider` 接口仅 `readByDocumentId(string $documentId): array`；`DisabledDsBitProductProvider` 调用即抛 `ProviderConfigException`、零 I/O；`ProductServiceFactory` 中 `PRODUCT_DATA_PROVIDER` 默认 `mock`、`DSBIT_PRODUCT_READ_ENABLED` 默认关闭；非 mock/打开即 fail-closed，不自动 fallback Mock（`service/products/ProductServiceFactory.php`、`service/dsbit/*` @ `0146cee`） |
| Morrishk 本地产品模型字段：`id/PartNumber/PartUrl/BigCat/SmallCat/Mid/Description/Quantity/InStock/UnitPrice/ImgId/PdfId/DataAttr/PriceNew/Md5/Image/Pdf/IsPut/Lifecycle/RoHS`；Admin TS 列表/详情/写输入字段不含品牌、Document Version、Parser Run、Artifact、Candidate、Evidence、QC、Review、Formal Parameter；`pdfId`/`hasPdf` 仅是本地媒体字段 | `models/SnsiiProduct.php`、`controllers/admin/ProductController.php`、`admin/src/api/products.ts`、`frontend` @ `058d4c3`；Handoff-01 05/08 |
| 现有前台查询 API（rev1）：`/api/v1/products/query`、`/api/v1/products/detail/<key>` 等由 Mock/Synthetic 服务提供；`pbk1` 正则校验属于本地合成模型，不是 Ds Bit 已冻结 `product_business_key` 合同 | `controllers/api/v1/ProductQueryController.php`、`frontend/src/lib/api/client.ts`、`actions.ts` @ `0146cee` |
| 现有 Ds Bit Business API 只有 `GET /product/read/{document_id}`（`product.read`，8 字段），无列表/文档/版本/解析/产物/Evidence/Formal 接口 | `src/icpdf/api/handlers.py`、`models.py` @ `a97fda1` |
| 当前无 Formal Parameter 模型/表/API；样本正式参数 0；`PASS_WITH_WARNINGS` 2 warnings 必须保留；Demo 数据不可标为真实 | Handoff-01 03/04/06；`domain_result.json` @ `a97fda1` |

## 1. 调用边界总原则（`DESIGN_PROPOSAL`）

1. **只读边界**：本阶段 Morrishk 前台与后台只通过 Morrishk BFF/服务端调用 Ds Bit Business API 读取；不实现文档上传、解析触发/编排、解析取消/重跑、审核、正式参数发布 UI/写操作，也不实现真实 Provider 的写能力。
2. **不直连/不复制**：Morrishk 不得直连 Ds Bit PostgreSQL、不得读 Admin 文件/对象存储、不得复制 Ds Bit DB 凭据或把 `product_read` 测试库当真实 Admin 数据桥接；只能访问经批准的 Business API 读取投影。
3. **BFF 代持 token**：浏览器/前台不持有 Ds Bit Client Secret/token；Morrishk 服务端 BFF（含 Admin 后端）按自身调用方身份获取短期 token，调用 Business API；向浏览器只返回 Morrishk 自身合同字段/必要白名单，不转发 Ds Bit token、内部路径、内部 ID、原始错误。
4. **禁止伪数据冒充**：在真实桥接/Provider 未实现前，所有 Morrishk 页面必须明确标注本地 Mock/Synthetic（`data_origin`/合成提示）；不得把 Mock/合成数据描述成真实 Ds Bit 集成数据，不得以 Mock 兜底伪装 503/未实现。
5. **基线分叉不自行合并**：foundation-wt（Stage 2-C Admin 基线）与 rev1（product-finder Mock 前台）在 `fd25ab5` 分叉；本工单仅提出后续策略与决策（D-15），不合并、不 rebase、不 cherry-pick、不改动已接受基线。

## 2. 页面/资源调用矩阵（首期只读；依赖 03/04 合同批准后实施）

| 调用方/页面 | 数据/操作 | 依赖 Business API 端点 | 所需 Scope（建议） | 显示字段（白名单） | 不显示/禁止 |
|---|---|---|---|---|---|
| **前台产品列表/搜索**（`product-finder` 后续整合） | 产品列表/按 MPN、品牌筛选 | API-01 `GET /products` | `product.catalog.read` | `product_business_key`、`product_label`、品牌/MPN、身份状态、文档计数、当前主文档 ID、`data_version`/更新时间；本地商业字段（价格/库存/分类）来自 Morrishk 本地 | 不显示内部 `product_id`、DB/路径、Evidence、Candidate、Review、正式参数；不支持分页外推/总数假设 |
| **前台产品详情** | 产品基础详情、关联文档摘要、当前版本、解析/QC 摘要 | API-02 `GET /products/{product_business_key}`；API-03 `GET /products/{product_business_key}/documents`；API-04 `GET /documents/{document_id}/versions`；API-05 `GET /parser-runs/{parser_run_id}`（QC 摘要） | `product.catalog.read` + `product.document.read` | 产品摘要；文档：标题、`document_id`、来源类型/`data_origin`/合成提示、角色（PRIMARY/SUPPORTING）、当前版本标签/状态/哈希、`parse_status`、`qc_status`（原样含 `PASS_WITH_WARNINGS`）、当前 `parser_run_id`、Run 状态/计数/脱敏 warnings | 不显示内部路径/原文件名含路径、Evidence 内容、Candidate、审核详情、未发布正式参数；不显示本地 `pdfId` 作为跨系统文档证据 |
| **前台文档版本展示** | 版本列表/当前/历史版本状态 | API-04 | `product.document.read` | 版本 ID、`document_version` 标签、`is_current`、`version_state`、`file_sha256`（可按展示需要显示短哈希）、状态/时间、解析摘要 | 不把历史版本当当前；不显示路径/`source_file`；历史可见性按 D-13 |
| **前台解析状态/QC 摘要** | 解析状态、失败阶段、QC 状态、计数与警告摘要 | API-05（Run 信息可从文档当前版本获得）；不读取 Artifact 内容 | `product.document.read` | `run_status`、`failed_stage`（安全枚举）、`qc_summary.status`、`warning_count`/脱敏 warnings、`counts`（含 `formal_parameter_count` 事实 0）、时间、`data_version` | 不显示 `run_dir`/relpath/原始 `error_message`/堆栈/命令；不把 QC PASS 写成“已发布/已验证正式”；`PASS_WITH_WARNINGS` 不可隐藏 |
| **前台正式参数展示（未来）** | 仅已正式发布参数只读 | **当前无端点**；未来 `GET /products/{product_business_key}/formal-parameters`（未冻结） | 未来 `product.formal.read`（NOT_GRANTED） | 尚未定义正式模型字段（见 06/09 D-12）；当前必须显示“暂无正式参数/未接入”而非 Mock 正式数据 | 不得用 quarantined/confirmed candidate 冒充正式参数；不自动发布；当前不得实现/调用不存在端点 |
| **前台数据不可用/未解析/失败提示** | 状态驱动的空态/错误态 | 无（Morrishk BFF 统一错误映射） | 无 | 明确区分：未关联文档、无当前版本、解析未运行/排队/运行中/失败、QC `PASS_WITH_WARNINGS`/FAIL、依赖不可用（503/504）、“功能未接入/真实集成未启用” | 不把 503/超时显示成“无数据/0 个文档”；不静默用 Mock 补位；不暴露内部 ID/路径/原始异常 |
| **Morrishk Admin 产品管理** | 本地产品维护（Stage 2-C 既有 A/B/C 功能） | 不调用 Ds Bit（本工单不改造写流程） | 不适用 | 维持现有本地字段/权限/revision/审计；保持已接受 Stage 2-C 基线 | 不新增/修改 Ds Bit 关联写、不存 Ds Bit 凭据；不自动同步本地字段到 Ds Bit |
| **Morrishk Admin 产品-文档关联查看** | 查看本地产品映射到的 Ds Bit 产品、关联文档 | API-02 + API-03（需先有映射，D-01/D-02/D-03；本工单不实现映射） | `product.catalog.read` + `product.document.read`（或后台专用 Client 组合，D-08） | `product_business_key` 映射、产品摘要、文档列表、role、来源/合成提示 | 不允许在此页直接写 link/unlink；映射未建立时显示“未建立 Ds Bit 关联”，不按 PartNumber 自动匹配展示 |
| **Morrishk Admin 文档版本与解析历史** | 查看版本列表、解析历史、当前/历史状态 | API-04 + API-05（历史 Run 需通过版本 `current_parser_run_id`/未来历史 Run 列表；首期 03 只有当前 Run 详情，若需历史 Run 列表需扩展合同/D-06） | `product.document.read` | 版本标签/状态、当前标记、解析/QC 摘要、Run 摘要/时间；历史保留 | 不提供重跑/取消/上传按钮（不属于本工单/首期）；若历史 Run 列表合同未定义，不得伪造历史 |
| **Morrishk Admin 六类产物追溯** | 查看六类产物元数据/完整性状态（可选 `verify=true`） | API-06 | `product.artifact.read` | 六类 `artifact_id/type/status/status_reason/mime/size/sha256/created_at/manifest_role/schema_version/record_count/integrity` | 不提供下载/内容读取（首期禁止；未来 D-09）；不显示路径；不把 `NOT_CHECKED` 显示为“已验证”；`NOT_PRODUCED` 正常展示 |
| **Morrishk Admin Candidate/QC/Review 状态查看** | 首期仅 QC 摘要可看（随 API-05）；Candidate/Review 首期不开放 | 首期：API-05 QC 摘要；Candidate/Review 未来端点未冻结 | 首期 `product.document.read`；未来另议（D-11） | QC 摘要、warnings 保留；Candidate/Review 显示“未接入/未授权”或仅后台 Admin 内部视图（不在 Morrishk） | 不开放审核写操作、不自动发布；不把 Admin 内部 Review API/记录直接嵌入 Morrishk；不在首期暴露 Evidence/Candidate 数据 |
| **Morrishk Admin 正式参数只读展示（未来）** | 查看已正式发布参数 | 当前无端点；未来 Formal 端点未冻结 | 未来 `product.formal.read` NOT_GRANTED | 未来定义（06/09 D-12） | 当前无正式模型/0 条；不得展示 Mock 正式参数/不得创建；不提供发布按钮 |

## 3. 前台页面状态与展示合同（设计建议）

### 3.1 空态/错误态映射（Morrishk BFF 统一）

| Ds Bit/API 情况 | 前台显示语义 | 禁止 |
|---|---|---|
| 产品无关联文档（API-03 items 空） | “暂无关联 PDF 文档” | 不要显示成解析失败/上传入口 |
| 文档无当前版本（`current_version=null`） | “文档暂无有效版本” | 不推断为已解析/可下载 |
| Run `QUEUED`/`RUNNING` | “解析排队/进行中”，可提示稍后刷新（≥2s 轮询策略） | 不显示完成/不触发自动重试解析 |
| Run `FAILED` | “解析失败”，显示 `failed_stage` 安全枚举（如有）及 correlation_id；提示联系管理员 | 不显示原始错误/路径/堆栈；不自动重跑 |
| QC `FAIL` | “质量检查未通过（FAIL）” | 不显示“可用/已确认” |
| QC `PASS_WITH_WARNINGS` | “通过但有警告（2 条）”，可展开脱敏 warnings | 不渲染成 `PASS` 或隐藏 warning 数 |
| 无正式参数（当前常态 0） | “暂无正式发布参数” | 不用 quarantined/confirmed candidate 填充；不显示发布按钮 |
| `ARTIFACT_NOT_PRODUCED`（如 DERIVED_PDF） | “未生成（合法状态）” | 不显示下载/空文件；不提示为故障误报 |
| `NOT_CHECKED`（Artifact metadata verify=false） | “未执行完整性校验”（可提供按需校验入口若后台允许） | 不显示“已验证/文件正常” |
| 403(b) 资源不可见/不存在 | “资料不可用或无权查看” | 不区分不存在/无权；不重试探测 |
| 503/504 依赖/超时 | “资料服务暂时不可用，请稍后重试”，保留重试入口（退避） | 不显示空数据/0 结果；不回落 Mock/旧缓存冒充真实 |
| 401/403(a) Scope 不足 | “无权访问该资料/功能未配置” | 不循环重试；不向浏览器透传 token/Client |

### 3.2 展示字段来源与不混淆

- 前台产品页的**本地商业信息**（价格、库存、分类、描述、本地图片）：来自 Morrishk 本地数据；**跨系统产品身份/文档/解析/QC**：来自 Ds Bit API（标注来源/更新时间/`data_origin`）。两套字段不要相互覆盖。
- 所有合成/测试数据必须带 Admin 原样 `data_origin`/`synthetic_notice`（例如 `SYNTHETIC_TEST_DATA`/`TEST_FIXTURE_UNVERIFIED_PROVENANCE`）；在 UI 上显示“合成/测试数据”标识，不得标成真实业务数据或真实集成数据。
- 前台页面如仍使用 rev1 Mock `/api/v1/products/query`，必须保留 Mock/Synthetic 标记；真实 Provider 未启用前不得把 Mock 返回包装成 Ds Bit 来源。
- 页面不得使用 `pdfId`/`hasPdf` 作为 Ds Bit Document/Artifact 证据；应改读 API-03/04/05/06（待实施）。迁移期间可保留本地媒体旧字段，但标签要区分“本地旧媒体”与“Ds Bit 关联资料”。

## 4. Morrishk 服务端边界（设计建议，未实施）

- **BFF 层**：Morrishk 新/现有 API（前台 `ProductQueryController` 及后台对应只读服务）在服务端调用 Ds Bit Business API；客户端（浏览器）仅访问 Morrishk 同源 API。
- **Provider 演进**：当前 `DsBitProductProvider::readByDocumentId` 与 `DisabledDsBitProductProvider` 只是历史占位，不足以支持新资源；**不得在本工单实现**。未来 WO-03 才可新增只读 Provider 方法/接口（产品/文档/版本/解析/产物），并保持默认 disabled/fail-closed；开关未授权不得启用。
- **Fail-closed**：真实 Provider 未配置、token 获取失败、Business API 503/超时、Scope 不足时，前台/后台显示不可用/未接入；不得回退 Mock 或缓存旧数据冒充当前结果（当前 `ProductServiceFactory` fail-closed 已体现，需保持）。
- **Token/凭据**：仅在 Morrishk 服务端密钥存储；按调用面拆 Client/Scope（D-08）；不写日志/响应/前端 bundle；不把 Basic secret 发到 Business API。
- **缓存**：若后续启用 BFF 缓存，遵守 07 的 Mode R/短缓存、调用方隔离、TTL 与安全失效规则；首期默认 no-store。

## 5. foundation-wt 与 rev1 产品查询分叉策略（不得自行合并）

### 5.1 现状与风险

- `foundation-wt`（`058d4c3`）已包含 Stage 2-A/B/C Admin 能力与验收基线（包括 Stage2C R5、UI 自动化 RUN20261230B 16 passed 等，按 01/Handoff-01）；本地存在未提交修复/未跟踪文件。
- `rev1`（`0146cee`）基于较早共同祖先 `fd25ab5`，包含前台 `product-finder`、`/api/v1/products/query`、`/api/v1/products/detail/<key>` 等 Mock/Synthetic 实现；它不包含 foundation-wt 后来的 Admin Stage2C 变更。
- 两边文件/提交存在分叉；直接 merge/rebase/cherry-pick 可能破坏已接受 Stage2C 基线或 Mock 前台；本工单不执行任何 Git 合并/重置/reset/清理。

### 5.2 建议方案（`OWNER_DECISION_REQUIRED` D-15）

按成本/风险列出选项供 Owner 决定：

1. **推荐：先冻结 foundation-wt 的 Stage2C 基线（保留未提交修复在独立分支/补丁），再从最新 foundation 创建新的前台集成分支，按小提交移植 rev1 的 product-finder Mock 代码并保持 Mock 标记；随后按 WO-03 合同替换/新增 Provider。**
   - 优点：不破坏已验 Admin 基线；不把 Mock 前台直接并入历史提交；路径清晰。
   - 成本/风险：需人工挑选 rev1 文件/提交，存在文件冲突需重做；需重新跑 UI/接口测试与验收（独立工单）。
2. **合并 rev1 到 foundation 分支**：
   - 成本/风险：分叉跨度大、改动 Stage2C 验收区风险高，易触发未提交/未跟踪冲突；不推荐在未冻结当前工作区前进行。
3. **把 foundation 合入 rev1**：
   - 成本/风险：rev1 为较早基线，可能覆盖/冲突已验收 Admin 变更；同样高风险。
4. **长期双分支并行（前台在 rev1 独立演进）**：
   - 成本/风险：重复实现/漂移；最终仍需统一或清楚划分前台/后台边界；不推荐作为集成最终基线。

- **建议约束**：无论选哪项，必须保留 foundation-wt 既有未提交修改/未跟踪交付物；不得强推、不得删除已有分支；不携带真实凭据；不在本工单执行合并。
- **baseline 语义**：后续 WO-03/WO-07 验收应明确测试基于哪个提交/分支；不得将 rev1 的合成 `/api/v1/products/query` 当成 Ds Bit 集成通过证据。

## 6. 明确不做（本工单禁止事项对应的 UI/调用边界）

- 不在 Morrishk 前台/后台实现 PDF 上传、解析启动/编排、取消/重跑、Review 审核/写入、Formal 发布/撤回、Provider 实现/启用。
- 不修改 Morrishk Business/FS 源码、Admin API、本地产品表/数据库、Keycloak/Scope/ACL。
- 不创建/修改 Candidate/Evidence/QC/Review/Formal 数据；不清理既有测试数据/历史证据；不运行生产部署/远程 Push。
- UI 设计仅形成合同/字段/状态建议；最终页面实现须在后续获授权工单（WO-03～WO-07）中完成。

## 7. 未决与阻断

| 编号（见 09） | 问题 | 阻断/影响 |
|---|---|---|
| D-01/D-02/D-03 | 产品所有权/外部键/Admin→Business API 桥接 | **阻断首期 API 可用性**；阻断 Morrishk 真实展示任何 Ds Bit 数据 |
| D-05/D-13 | 产品文档关联权威与版本可见性 | 阻断 API-03/04 业务语义与历史展示 |
| D-06/D-07/D-08 | 首期端点集合/Scope/Client 方案 | 阻断实现与授权；当前 UI 只能显示“未接入” |
| D-09/D-10/D-11/D-12 | Artifact Content、Evidence、Candidate/Review、Formal 模型 | 首期不开放；D-12 阻断正式参数展示/发布；D-11 阻断后续追溯 UI |
| D-14 | 403/404 存在性策略 | 阻断错误/UI 状态合同冻结 |
| D-15 | foundation-wt ↔ rev1 基线策略 | 阻断前台产品查询集成实施的前置决策 |
| 真实 Provider/桥接 | 尚无实现/未启用 | 当前任何“真实集成”展示均 `BLOCKED`/未授权；页面需保持 Mock/未接入标注 |

## 8. 参考证据索引

- `models/SnsiiProduct.php`、`controllers/admin/ProductController.php`、`admin/src/api/products.ts` @ `058d4c3`
- `E:\workspace\.scratch\morrishk-site-wo-product-query-rev1\frontend\src\lib\api\client.ts`、`actions.ts`、`controllers/api/v1/ProductQueryController.php`、`service/products/ProductServiceFactory.php`、`service/dsbit/DsBitProductProvider.php`、`service/dsbit/DisabledDsBitProductProvider.php` @ `0146cee`
- `src/icpdf/api/handlers.py`、`models.py` @ `a97fda1`
- 样本 `ar-20261228T065201-18149555`：`QC=PASS_WITH_WARNINGS` 2 warnings、`DERIVED_PDF NOT_PRODUCED`、`formal_parameter_count=0` @ `a97fda1`
- Handoff-01 `05-artifact-and-evidence-trace.md`、`06-business-api-gap-matrix.md`、`08-follow-up-work-orders.md` @ `2cda0c6`

> 本文件为前后台调用边界设计，不实现 UI/Provider、不改变任何分支/工作树、不合并 foundation-wt 与 rev1；实际实现须按后续独立工单与 Owner 授权执行。