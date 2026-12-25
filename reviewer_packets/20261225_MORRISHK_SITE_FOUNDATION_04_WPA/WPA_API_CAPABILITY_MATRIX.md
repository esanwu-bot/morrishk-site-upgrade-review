# WP-A2 上游 API 能力矩阵（WPA_API_CAPABILITY_MATRIX）

| 项 | 值 |
|---|---|
| 所属工单 | `WO-MORRISHK-SITE-FOUNDATION-04`（WP-A） |
| 固定输入基线 | WO-03 提交 `c672dbe002a1a215cc0c7c1e12a4b75c47fc6ef2` 中的 `DSBIT_INTERFACE_CONTRACT_MATRIX.md`（SHA-256 `48aca9278f7703f2124931284a9d9bea03c8d0d10c4998262c3d2564ca08054d`）、`MOCK_PROVIDER_BASELINE.md`（SHA-256 `8ed8ad2311a66bf24227db0196803e260c775802ea54d9d231532be99dc11047`）等 |
| 站点固定基线 | `fd25ab5811f9111c24cfd9f7309bcb171f68dbf9` |
| 用途 | 按站点真实业务需求逐项对照“已冻结 v4 文本”、“候选 v1（`CANDIDATE_NOT_FROZEN`）”、“Ds Bit 代码实际实现（A-code）”三层能力，杜绝把候选或计划当成已实现接口 |
| 状态图例 | `FROZEN_SPEC_ONLY`（契约文本冻结但能力范围仅限该规范）；`CANDIDATE_ONLY`（仅候选稿存在，未冻结且未实现）；`CODE_IMPLEMENTED_UNVERIFIED_EXTERNAL`（分支代码存在，但未合并 main、未推全部远端、未与 Keycloak 联验、未部署共享实例）；`NOT_AVAILABLE`（文本与代码均无） |

---

## 1. 站点业务需求 → 上游能力三层对照矩阵

| 站点业务需求（`fd25ab5` 出口） | 站点入口与内部端口 | v4 冻结文本（`product.read`） | 候选 v1（`CANDIDATE_NOT_FROZEN`） | Ds Bit 代码实现（`96ec641` / `27e7227` 只读） | 能力判定与所需外部确认 |
|---|---|---|---|---|---|
| 健康检查 | `GET /api/v1/health`（本地） | 未定义（属站点本地健康检查） | 未定义 | RS 应用路由中本表仅确认 `/product/read/{document_id}`，RS 整体健康探针路径未在 v4 冻结范围 | 站点自身 `health` 可本地保留；上游探活方式需运维确认（`EC-OPS-01`） |
| 单文档身份/元数据读取（已知 `document_id`） | 接口 `DsBitProductProvider::readByDocumentId`（生产未接线） | `GET /product/read/{document_id}`，scope `product.read`，200 8 字段，字符串 `error.code` 包，`WWW-Authenticate` 精确规则 | 不适用（候选以 `product_business_key` 为主键） | `src/icpdf/api/handlers.py:560` `@router.get("/product/read/{document_id}")` | `FROZEN_SPEC_ONLY` + `CODE_IMPLEMENTED_UNVERIFIED_EXTERNAL`。外部 Base URL/前缀需 `EC-DSB-03` |
| 详情定位：按型号查商品 | `GET /api/v1/models/<mpn>` → `findPublicByMpn(string $mpn)`（仅单参数 MPN） | **不支持按 MPN 查**（入参只有 `document_id`） | `GET /products/{product_business_key}` 入参为业务键而非裸 MPN；需先由搜索或本地映射把 MPN → `product_business_key` | 仅 `/product/read/{document_id}` | `NOT_AVAILABLE` 直接按 MPN 详情接口。需 `OD-WPA-05`（URL 与键方案）+ `EC-DSB-05`（键映射）+ `OD-WPA-01/02` |
| 关键词/MPN 搜索 | `GET /api/v1/search?q=...` → `searchPublic` | 不支持 | `GET /products/search`：`mpn` + `mpn_match`（`exact`/`loose`），无 `q`；IQ-20 模糊查找 `OPEN` | **未实现**（`src/` 无 `/products/search`） | `CANDIDATE_ONLY`。需 `OD-WPA-03/04` + `EC-DSB-01`、`EC-PM-02` |
| 品牌筛选 | `brand`（slug 数组） | 不支持 | `brand` 单字符串（格式/规范化口径未冻结确认） | 未实现 | `CANDIDATE_ONLY`。需 `OD-WPA-04` + `EC-DSB-01` |
| 分类筛选与分类树 | `category`（slug 数组）、首页分类展示 | 不支持 | `taxonomy_id`、`category_id`；`/taxonomies`、`/taxonomies/{id}`、`/taxonomies/{id}/categories`、`/categories/{id}` 及 `/children`；`/categories/{id}/products` 为 `V1_OPTIONAL` | **均未实现** | `CANDIDATE_ONLY`；IQ-02 已定 ID 不共享（slug 映射归 Morrishk）；IQ-03/04/05/16 `OPEN`、PM 种子未交。需 `EC-DSB-13`、`EC-PM-01`、`OD-WPA-04` |
| 库存/封装/价格过滤与价格/库存排序 | `stock`、`package`、`price_min/max`、`sort` | 不支持（v4 无这些字段） | **无对应查询参数，Product 也无 price/stock 字段** | 未实现 | `NOT_AVAILABLE`（上游候选亦缺商业字段）。需 `OD-WPA-08`、`OD-WPA-02`、`OD-WPA-04` |
| 排序与分面（facets） | `relevance/price_asc/price_desc/stock_desc/newest`；`facets`（brand/category/package/stock） | 不支持 | 无 `sort` 参数、无冻结的 facets 响应约定 | 未实现 | `CANDIDATE_ONLY`（部分，且多数能力缺口）。需 `OD-WPA-04` + `EC-DSB-01` |
| 游标分页 | `cursor` 限 `/^synth:\d+$/`，`limit` 1–50，`total`→`total_estimate` | 不支持 | `limit`（默认 50 最大 200）、`cursor`、`If-None-Match`（304）；游标格式/有效期/稳定性未冻结 | 未实现 | `CANDIDATE_ONLY`；站点游标正则须改。需 `OD-WPA-04` + `EC-DSB-01` |
| 列表卡片渲染字段（避免 N+1） | `ProductView::toSummary()`：`mpn, slug, description, brand, package, stock, status`（`category` 非空才给；`document_version`；非 `inquiry_only` 有 price 才给 `price`） | 只有 `brand, mpn` 等身份字段，无卡片展示字段 | `ProductRef` required 仅 `product_business_key`（属性仅 `product_business_key, mpn_norm, brand_norm`） | 未实现 | `NOT_AVAILABLE`（直接可渲染卡片的列表项）。若逐条回拉详情将触发 N+1（WO-03 RK-05）。需 `EC-DSB-01` 明确 `items` 字段 |
| 详情扩展字段 | `series, mount_type, rohs, image_url, params, documents, docs_state, alternatives, updated_at` | 无（`updated_at` 在 v4 也不存在，站点 `updated_at` 取自本地 `fetchedAt`） | 有 `technical`（`TechnicalParameter`）、`documents`、`release`、`updated_at`、`data_version`、`categories`；无 `series/mount_type/rohs/image_url/description/alternatives` 的直接同名保证（具体以 `Product` schema 与 `technical` 字典为准） | 未实现候选 `Product` | 大部分 `CANDIDATE_ONLY` 且字段缺口显著。需 `EC-DSB-07` 字段清单 + `OD-WPA-08` 权威来源映射 |
| 产品发布状态与公开闸门 | `SyntheticPublicationPolicy`（当前限 `synthetic=true`） | v4 无 `lifecycle_status`，`DsBitIdentitySnapshot` 拒绝该字段；靠 `identity_status` 与 `uid/pbk1` 不变量 | `VisibleState`（`DRAFT/IN_REVIEW/RELEASED/WITHDRAWN`）、`release_state`（`RELEASED/REVOKED/PENDING`）、`/status` 的 `gates` 三处命名空间不一致 | v4 实现无生命周期字段 | `NOT_AVAILABLE`（已收敛的真实发布契约）。需 `OD-WPA-09` + `EC-DSB-07` |
| 产品撤回与即时失效 | `invalidateDocument`（接口与实现存在但生产 0 调用）；缓存 60s | 无撤回事件/通知机制 | 详情 410 `41001` `degraded_allowed=false`；`/taxonomies/{id}/changes`（`V1_OPTIONAL`）；README 提“轮询撤回流”但未冻结 | 未实现撤回/增量接口 | `NOT_AVAILABLE`（机制与 SLA 均未冻结）。需 `OD-WPA-12` + `EC-DSB-12` |
| 未发布/撤回状态内部核查（可选管理用途） | 前台无此端口，面向公众 | 403(b) 防枚举不区分 | `GET /products/{key}/status`（scope `product.publish.read`） | 未实现 | `CANDIDATE_ONLY`；前台 Client 是否持有该 scope 受 `OD-WPA-09` 最小权限约束 |
| 产品变更/版本与证据查询 | 站点当前未消费 | 无 | `/versions`（`product.version.read`）、`/evidence`（`product.evidence.read`）、`/taxonomies/{id}/version`、`/changes`（`product.version.read`） | 未实现 | `CANDIDATE_ONLY`；且 scope 命名与本地 Realm `evidence.read` 冲突（`CQ-18` / `EC-DSB-10`） |
| Token 获取（OAuth AS） | 站点尚未配置真实 TokenProvider | 依赖 Bearer Token，Token 端点由 AS 定义 | 候选写 `POST /oauth/token`（Basic，§8 opaque/900s **已过时**） | RS 代码只验证 Token，不发 Token | 已签署 Q3a：Keycloak OIDC 标准端点 `{issuer}/protocol/openid-connect/token`、`client_secret_basic`、TTL 300s。关系与 URL 确认见 `EC-DSB-11` / `EC-OPS-01`（CQ-19） |

---

## 2. 候选 v1 全部 16 端点状态与 `x-endpoint-status` 清单（防漏项核对）

> 仅作候选范围索引，**不代表实现承诺**；Ds Bit 代码对下列 `/products*`、`/taxonomies*`、`/categories*` 端点实现数为 **0**（`POST /oauth/token` 亦不由 RS 代码提供，Keycloak 提供的是 `/protocol/openid-connect/token`）。

| # | Method & Path | Scope（候选值） | 候选 `x-endpoint-status` | Ds Bit RS 代码状态 | 是否建议纳入 Morrishk 最小范围（仅供 `OD-WPA-03` 勾选参考） |
|---|---|---|---|---|---|
| 1 | `POST /oauth/token` | Basic | 候选认证路径 | 不由 RS 提供；Q3a 采用 Keycloak | 否（直连 Keycloak OIDC Token 端点，见 `OD-WPA-03`/`EC-DSB-11`） |
| 2 | `GET /products/search` | `product.read` | `V1_REQUIRED` | 未实现 | 建议纳入（若选 U2） |
| 3 | `GET /products/{product_business_key}` | `product.read` | `V1_REQUIRED` | 未实现 | 建议纳入（若选 U2） |
| 4 | `GET /products/{product_business_key}/status` | `product.publish.read` | `V1_REQUIRED` | 未实现 | 默认不纳入前台最小权限（仅特殊管理场景另议） |
| 5 | `GET /products/{product_business_key}/versions` | `product.version.read` | `V1_REQUIRED` | 未实现 | 默认不纳入首版 |
| 6 | `GET /products/{product_business_key}/evidence` | `product.evidence.read` | `V1_REQUIRED` | 未实现 | 默认不纳入首版 |
| 7 | `GET /products/{product_business_key}/categories` | `product.category.read` | `V1_REQUIRED` | 未实现 | 视详情分类展示需求决定 |
| 8 | `GET /taxonomies` | `product.category.read` | `V1_REQUIRED` | 未实现 | 视分类维度是否保留决定 |
| 9 | `GET /taxonomies/{taxonomy_id}` | `product.category.read` | `V1_REQUIRED` | 未实现 | 同上 |
| 10 | `GET /taxonomies/{taxonomy_id}/categories` | `product.category.read` | `V1_REQUIRED` | 未实现 | 同上 |
| 11 | `GET /categories/{category_id}` | `product.category.read` | `V1_REQUIRED` | 未实现 | 同上 |
| 12 | `GET /categories/{category_id}/children` | `product.category.read` | `V1_REQUIRED` | 未实现 | 同上 |
| 13 | `GET /categories/{category_id}/ancestors` | `product.category.read` | **`V1_OPTIONAL`** | 未实现 | 可选，面包屑需要时再议 |
| 14 | `GET /categories/{category_id}/products` | `product.category.read` | **`V1_OPTIONAL`**（对应 IQ-16 `OPEN`） | 未实现 | 默认可用 `/products/search` 按 `category_id` 替代（前提 IQ-16 决定不需要独立端点） |
| 15 | `GET /taxonomies/{taxonomy_id}/version` | `product.version.read` | `V1_REQUIRED` | 未实现 | 仅做本地分类缓存版本检测时才需要 |
| 16 | `GET /taxonomies/{taxonomy_id}/changes` | `product.version.read` | **`V1_OPTIONAL`** | 未实现 | 可选；注意它是分类/ taxonomy 变更流，**不能自动等同于产品发布撤回事件流**（`EC-DSB-12`） |

---

## 3. 环境入口 URL 与认证端点矩阵（当前证据 vs 待书面确认）

| 参数 / URL 类型 | local（本机） | dev（如有独立共享 dev） | staging | prod |
|---|---|---|---|---|
| Keycloak Issuer（已签署 R2 表） | `http://localhost:8080/realms/dsbit-business-api`（R2 值） | R2 表未列独立 dev | `https://staging.auth-dsbit.0668xgwl.com/realms/dsbit-business-api` | `https://auth-dsbit.0668xgwl.com/realms/dsbit-business-api` |
| Keycloak Issuer（本地实测/偏差） | **`http://127.0.0.1:8081/realms/dsbit-business-api`**（`--hostname` 固定，Token `iss` 以此为准） | 文档误引 I-1 候选 `https://auth-dev.dsbit.0668xgwl.com`（**非已签**） | 未部署（`MISSING`） | 未部署（`MISSING`） |
| Token Endpoint（按 Q3a OIDC 标准推导格式） | `{issuer}/protocol/openid-connect/token`（若 issuer 为 8081 即 `http://127.0.0.1:8081/realms/dsbit-business-api/protocol/openid-connect/token`；仅格式说明，本工单未请求） | 待定 | 待域名与网络确认 | 待域名与网络确认 |
| JWKS URL（RS 侧按 `iss` 派生，供 RS 运维核对） | `{issuer}/protocol/openid-connect/certs`（Keycloak 标准路径格式，RS 具体派生逻辑以 `config.py`/`jwt_verifier.py` 书面确认为准） | 待定 | 待定 | 待定 |
| API 域名（Q10c 附前置条件） | `http://localhost:8000`（R2 表）/ 代码默认端口 8000 且强制绑 `127.0.0.1` | 未确认 | `https://staging.api-dsbit.0668xgwl.com` | `https://api-dsbit.0668xgwl.com` |
| 单文档完整 URL 路径 | 若直连 RS 应用：`http://127.0.0.1:8000/product/read/{document_id}`（无 `/api/v1`）；若经网关：取决于反代前缀（未确认） | 未确认 | 外部是 `/product/read/...` 还是 `/api/v1/product/read/...` **未书面确认** | 同 staging |

> 所有上述 URL 仅为已有文档/配置格式摘录，**本工单未向其中任何一个 URL 发出网络请求**；`localhost` vs `127.0.0.1` 与 8080 vs 8081 差异必须由 `OD-WPA-13`（本地）和 `EC-OPS-05`/`EC-DSB-03`（非生产/生产）书面统一，否则 Q10d `iss` 逐字匹配与 `CLOCK_SKEW_SECONDS=0` 会导致批量 401 或配置错误。

---

## 4. 结论摘要

1. **没有任何一套当前可直接调用的上游接口**能完整支撑 `fd25ab5` 的详情、搜索、首页与展示字段需求：v4 只覆盖单文档 8 字段身份；候选 v1 能部分覆盖搜索/详情结构，但**未冻结、Phase 0 未闭合、代码零实现、缺价格库存/slug 等字段、列表项过窄**。
2. 站点现有 `cursor` 正则 `/^synth:\d+$/`、`ProductLocator` 按 MPN 单参数定位与 `document_id` 计数剔除、以及 `SyntheticPublicationPolicy` 均属于**与真实上游不兼容的 Mock 假设**，其改造规则须分别由 `OD-WPA-04`、`OD-WPA-05`、`OD-WPA-07`、`OD-WPA-09` 裁定。
3. 上述差距的状态均可在 Reviewer 独立只读核对 `c672dbe` 与 `icpdf-extractor` 提交后复验；本矩阵未把任何候选端点表述为“Ds Bit 已提供”。
