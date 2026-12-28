# SCOPE_ENDPOINT_MATRIX — Scope × Endpoint 授权矩阵

| 字段 | 内容 |
|---|---|
| 文档性质 | `PROPOSED` 授权决策材料 + 现状核对；不授予任何 Scope、不修改任何 ACL/路由 |
| 现行 `product.read` v4 | 单接口冻结契约，要求 `product.read`；本地实现依据该契约校验（`VERIFIED`） |
| 候选 Business API v1 | `CANDIDATE_NOT_FROZEN`；5 个候选 scope × 15 业务端点 = 75 组合；`CONFIRMED_AUTHORIZATION=0/75`、正式可执行授权 `0/75`（`VERIFIED`：`27_sessionb_phase3_freeze_signoff_readiness/SCOPE_AUTHORIZATION_READINESS.md`） |

## 1. 现行生效面（非候选 v1）

| Scope | `GET /product/read/{document_id}`（现行 v4，已实现） | 任何 Evidence 读取端点（当前不存在） | 其他业务端点（当前不存在） | 说明 |
|---|---|---|---|---|
| `product.read` | **要求并允许**（v4 冻结 L2 语义；缺少则 403(a) `FORBIDDEN` + `insufficient_scope` 挑战头） | 不适用/拒绝（无端点） | 不适用/拒绝（无端点） | 该允许语义属于已冻结 `product.read` v4 单契约，不外推为 v1 五 scope 的正式授权 |
| `evidence.read` | 不满足（请求该端点不因携带它而通过；仅由 v4 要求的 `product.read` 决定） | 无端点，`NOT_AUTHORIZED` | 无端点 | Scope v2 曾 `OWNER_ACCEPTED` 作为第二独立只读 scope 候选名；尚无正式接口/授权 |
| `product.evidence.read` | 不满足 | 无端点，`NOT_AUTHORIZED` | 无端点 | 仅候选 v1 设计用语，与 `evidence.read` 存在命名冲突（§3） |
| `product.publish.read` | 不满足 | 无端点 | 无端点，`NOT_AUTHORIZED` | 仅候选 v1 |
| `product.version.read` | 不满足 | 无端点 | 无端点，`NOT_AUTHORIZED` | 仅候选 v1 |
| `product.category.read` | 不满足 | 无端点 | 无端点，`NOT_AUTHORIZED` | 仅候选 v1 |
| 未知/未列出的 scope 字符串 | 不满足（不授予任何权限） | 无端点 | 无端点 | 不做前缀/通配/模糊匹配 |
| Token 无 `scope` 或为空 | 403(a) `FORBIDDEN` + `insufficient_scope` 挑战头（已认证但未授权） | 无端点 | 无端点 | 认证成功 ≠ 资源权限 |

补充：`scope` 声明缺失按空集合处理（401 后若已认证但空集合 → 403(a)）；`scope` 声明类型不是字符串（如数组）当前判 `invalid_scope_claim` → 401 `INVALID_TOKEN`（`VERIFIED`：`jwt_verifier.py`）。

## 2. 候选 v1 完整 75 组合矩阵（`CANDIDATE_AUTHORIZATION`，未确认）

> 以下 75 行仅表达候选 OpenAPI / R-OA-05 `PROPOSED` 设计下的允许/拒绝预期，**不是正式授权**，不得作为实现、验收或对外承诺依据。`允许(候选)` / `拒绝(候选)` 均为 `CANDIDATE_AUTHORIZATION`；所有跨列状态叠加 `CONFIRMED_AUTHORIZATION=0/75`。

| # | Endpoint（候选操作/路径） | `product.read` | `product.publish.read` | `product.version.read` | `product.evidence.read` | `product.category.read` |
|---|---|---|---|---|---|---|
| 1 | `searchProducts` — `GET /products/search` | 允许(候选) | 拒绝(候选) | 拒绝(候选) | 拒绝(候选) | 拒绝(候选) |
| 2 | `getProduct` — `GET /products/{product_business_key}` | 允许(候选) | 拒绝(候选) | 拒绝(候选) | 拒绝(候选) | 拒绝(候选) |
| 3 | `getProductStatus` — `GET /products/{product_business_key}/status` | 拒绝(候选) | 允许(候选) | 拒绝(候选) | 拒绝(候选) | 拒绝(候选) |
| 4 | `listProductVersions` — `GET /products/{product_business_key}/versions` | 拒绝(候选) | 拒绝(候选) | 允许(候选) | 拒绝(候选) | 拒绝(候选) |
| 5 | `listProductEvidence` — `GET /products/{product_business_key}/evidence` | 拒绝(候选) | 拒绝(候选) | 拒绝(候选) | 允许(候选) | 拒绝(候选) |
| 6 | `getProductCategories` — `GET /products/{product_business_key}/categories` | 拒绝(候选) | 拒绝(候选) | 拒绝(候选) | 拒绝(候选) | 允许(候选)（注：`internal_only=true` 另需 `product.publish.read`，非本单 scope 矩阵行） |
| 7 | `listTaxonomies` — `GET /taxonomies` | 拒绝(候选) | 拒绝(候选) | 拒绝(候选) | 拒绝(候选) | 允许(候选) |
| 8 | `getTaxonomy` — `GET /taxonomies/{taxonomy_id}` | 拒绝(候选) | 拒绝(候选) | 拒绝(候选) | 拒绝(候选) | 允许(候选) |
| 9 | `getTaxonomyVersion` — `GET /taxonomies/{taxonomy_id}/version` | 拒绝(候选) | 拒绝(候选) | 允许(候选) | 拒绝(候选) | 拒绝(候选) |
| 10 | `listCategories` — `GET /taxonomies/{taxonomy_id}/categories` | 拒绝(候选) | 拒绝(候选) | 拒绝(候选) | 拒绝(候选) | 允许(候选) |
| 11 | `listTaxonomyChanges` — `GET /taxonomies/{taxonomy_id}/changes` | 拒绝(候选) | 拒绝(候选) | 允许(候选) | 拒绝(候选) | 拒绝(候选) |
| 12 | `getCategory` — `GET /categories/{category_id}` | 拒绝(候选) | 拒绝(候选) | 拒绝(候选) | 拒绝(候选) | 允许(候选) |
| 13 | `listCategoryChildren` — `GET /categories/{category_id}/children` | 拒绝(候选) | 拒绝(候选) | 拒绝(候选) | 拒绝(候选) | 允许(候选) |
| 14 | `listCategoryAncestors` — `GET /categories/{category_id}/ancestors` | 拒绝(候选) | 拒绝(候选) | 拒绝(候选) | 拒绝(候选) | 允许(候选) |
| 15 | `listCategoryProducts` — `GET /categories/{category_id}/products` | 拒绝(候选) | 拒绝(候选) | 拒绝(候选) | 拒绝(候选) | 允许(候选) |

按 scope 汇总（与 `SCOPE_AUTHORIZATION_READINESS.md` §2 一致）：

| Scope | 候选允许行数 | 候选拒绝行数 | 已确认授权 | 正式可执行授权 |
|---|---:|---:|---:|---:|
| `product.read`（S1） | 2 | 13 | 0 | 0 |
| `product.publish.read`（S5） | 1 | 14 | 0 | 0 |
| `product.version.read`（S4） | 3 | 12 | 0 | 0 |
| `product.evidence.read`（S3） | 1 | 14 | 0 | 0 |
| `product.category.read`（S2） | 8 | 7 | 0 | 0 |
| 合计 | 15 | 60 | **0/75** | **0/75** |

> 注：候选 v1 另有 `POST /oauth/token`（`issueToken`），不属 15 个业务端点，不计入 75 组合；Token 端点未实现、未授权。R-OA-05 仍 `PROPOSED`，SA-1 未发生。

## 3. D-INT-07：Scope 命名与命名冲突分析

| 问题 | 事实/分析 | 推荐（`PROPOSED`） |
|---|---|---|
| `product.read` 正式语义 | 当前 v4 单契约下，只授权 `GET /product/read/{document_id}` 的读取；不隐含 list/search/evidence/status/write；与 Admin Session API 完全无关 | 正式确认：`product.read` 只映射现行 v4 产品读取接口；不外推扩展到候选 v2 端点 |
| Evidence 是否采用独立 Scope | Scope v2 `OWNER_ACCEPTED`：`product.read` 与 `evidence.read` 是两个独立只读 scope，即使同时授予也应可分别授予/撤销 | 是；未来 Evidence 开放必须独立 scope，绝不能复用 `product.read` 顺带读取 Evidence |
| `evidence.read` vs `product.evidence.read` 是否存在命名冲突 | **存在**：Scope v2 采用 `evidence.read`；候选 Business API v1 采用 `product.evidence.read`（5 个 `product.*` 之一）。两者指向同类 Evidence 读取能力，不能同时作为正式 scope 并存 | 本期均不授予；建议保留 Scope v2 的 **`evidence.read`** 作为唯一候选名，候选 v1 的 `product.evidence.read` 视为未冻结设计用语；如未来 Owner 选择候选 v1 全集，必须在契约冻结前正式统一命名并明确废弃另一个，不得在实现期自行二选一 |
| Scope 与 Endpoint 映射 | 当前仅 `product.read` → `GET /product/read/{document_id}`；所有候选 v1 映射均为 `CANDIDATE_AUTHORIZATION`（见 §2） | 只将现行映射纳入生效实现；任何新增映射须独立契约冻结与授权，不自动生效 |
| 一个 Token 同时携带多个 Scope | 结构允许（`scope` 空格分隔字符串可多个）；每个端点必须独立校验自己所需 scope；多 scope 不改变单端点校验；当前只有 `product.read` 生效 | 允许携带多个 scope，但仅精确命中已批准映射的 scope 才有效；每个 endpoint 独立校验；不做“任一 scope 通过即可”的宽松逻辑 |
| 无 Scope / Scope 不匹配 / 未知 Scope | 无/空 scope 或缺少所需 scope → 403(a) `FORBIDDEN` + `insufficient_scope`；Token scope 声明类型非法 → 401 `INVALID_TOKEN`（实现事实）；未知 scope 字符串不授予任何权限 | 保持；不返回 401 给合法但无权限的 Token；不因为未知 scope 放宽/拒绝认证（认证已成功的合法 Token 由 L2 判 403(a)） |
| 后续 Search / List / Write Scope | 候选 v1 的其他只读 scope 及任何写 scope 均未批准；当前无写 API | 任何新增 scope 须在对应端点契约冻结时单独 Owner 决策，不以本包或候选 v1 自动扩展 |
| Scope 检查是否可依赖资源查询结果 | 否定。L1 认证 → L2 Scope → L3 资源；没有通过 Scope 的请求不得触达 repository；不得因资源不存在而绕过权限检查 | 作为强制不变量；负面测试须证明 403(a) 时 repository 调用次数为 0（见验收标准） |
| 认证不等于授权 | 认证成功（有效 Token）后仍需 L2 scope；L3 资源再判断；任何层级失败不得回退 Mock/合成数据 | 固化 |
| 通配/大小写/前缀 | 当前实现为字符串集合精确匹配 `product.read`；无 `*`、无前缀、无大小写折叠 | 明确禁止实现通配符或模糊匹配；精确匹配 |
| 权限隔离与 Evidence | Evidence 权限必须与 `product.read` 完全隔离；无 `product.read` 时可被拒绝的 Evidence endpoint（若有）不得因 `product.read` 而放行；反之亦然 | 固化；未来 Evidence scope 独立 grant/revoke |

## 4. 推荐决策摘要

1. 当前仅 `product.read` 作为已冻结 `product.read` v4 单接口的 L2 授权要求；其他所有候选 scope 均为 `NOT_AUTHORIZED`。
2. Evidence 若要开放必须是独立 scope；建议统一采用 `evidence.read`（Scope v2 既有口径），不在未决前同时使用 `product.evidence.read`。
3. 候选 v1 的 75 组合维持 `CONFIRMED_AUTHORIZATION=0/75`、正式可执行 `0/75`；SA-1 未发生，不得把候选授权计为正式授权。
4. 明确并固化：L1→L2→L3 顺序、无 scope 403(a)、资源不在/不可见 403(b)、未知 scope 不授权、通配/降级/Mock 回退一律禁止。