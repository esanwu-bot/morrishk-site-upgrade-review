# OWNER_DECISION_MATRIX — D-INT-01 至 D-INT-12 决策表

| 字段 | 内容 |
|---|---|
| 文档性质 | 供 Owner 逐项批准/拒绝/修订的决策矩阵；本包所有推荐均为 `PROPOSED` |
| 当前总体状态 | 本交付包：`CONTRACT_PROPOSED`（非已审核、非已批准、非冻结）；D-INT-01~12：全部 `NOT_DECIDED`；实施授权：`NOT_GRANTED` |
| 已冻结现行基线 | 仅 `product.read` v4 单接口契约（Owner 2026-12-12 11:11，`CONTRACT_FROZEN`）；不等于本包或 Business API v1 冻结 |

## 0. 速览表

| 决策项 | 主题 | 当前状态 | 推荐选项 | 是否需要 Owner 决策 | 优先依赖 |
|---|---|---|---|---|---|
| D-INT-01 | API 资源寻址方式 | 待决；现行 v4 用 `document_id` | A：继续 `document_id` 为现行唯一读取入口 | 是 | D-INT-02/03 |
| D-INT-02 | 正式 Endpoint 与版本策略 | 待决；仅现行单接口冻结 | 现行路径不动 + 本期不新增接口 + 未来显式主版本/独立冻结/禁止静默增删与废弃 | 是 | D-INT-01/04/07/12 |
| D-INT-03 | 产品读取响应字段 | 待决；v4 8 字段已冻结 | 维持 v4 8 字段与 null/枚举语义，不加 `lifecycle_status`/Evidence/内部标识/路径 | 是 | D-INT-01/04/07/08 |
| D-INT-04 | Evidence 读取边界 | 待决；当前无 Evidence 外部接口 | A：本期不开放 Evidence、product.read 不返回摘要 | 是 | D-INT-02/07；未来 B/C 需单独工单 |
| D-INT-05 | OAuth2 Client Credentials 模式 | 部分已决（Client Credentials 方向、AS=Keycloak、Q10a/b）；实现未授权 | 单一受信 Client；Ds Bit 注册发凭据、Morrishk 受控存储；secret 泄露禁用+轮换；Access Token 300s | 是（确认并补 Q2b/Q9 等未决） | Q2b/Q9/Q11；认证存储单独申请；IQ-10/22 |
| D-INT-06 | JWT 验证语义 | 部分已决（Q4/Q10c/Q10d/Q2a/Q2c）；JWKS 故障外显仍 OPEN | 维持 RS256 only、精确 iss/aud、JWKS 派生/缓存与 fail-closed、0 skew、≤300s、无撤销名单 | 是（确认并决定 JWKS/上游故障外显） | D-INT-05/08/11；IQ-10/22 |
| D-INT-07 | Scope 命名与权限隔离 | 待决；仅 `product.read` 在 v4 生效；候选 5 scope 0/75 确认 | 仅 `product.read` 生效；Evidence 独立 scope 且统一为 `evidence.read`；其余 scope 不授权；严格 L1→L2→L3 | 是 | D-INT-04/08；SA-1 |
| D-INT-08 | 资源可见性与错误语义 | 待决；v4/Q1/D-28 已定主要路径；JWKS/上游故障/429 未决 | 确认 v4 错误矩阵与 D-28 403(b)；保持 401/403 区分；JWKS/上游故障暂维持空体 500 fail-closed；429 不实现 | 是 | D-INT-06/09/11 |
| D-INT-09 | 调用审计与 Correlation ID | 设计 v1.1 部分被 Owner 决定；当前有最小实现，未完全对齐；完整存储未授权 | 目标按 D-15 v1.1 字段；correlation_id 服务端生成；对外不泄密；明确当前最小实现与 fail-open 设计差异并决定是否补齐 | 是 | D-15 存储单独申请；A4/A6/A7/A8；Q10c/部署拓扑 |
| D-INT-10 | 调用方与数据提供方边界 | 待决；Morrishk 现为 Mock/禁用 Provider | 确认 Ds Bit 权威、Morrishk 仅授权读取展示、不推断/不回退 Mock/不用 Admin Session API/不混淆内部状态 | 是 | D-INT-04/07/11 |
| D-INT-11 | 调用限制与运行保护 | 待决；当前无限流/重试/业务缓存，无生产超时预算 | 采用建议超时/重试/幂等/限流配额/并发/连接池/缓存与 fail-closed 基线；未批准 429 前不新增 429 | 是 | D-INT-05/06/08/09；IQ-22 部署拓扑 |
| D-INT-12 | 契约冻结与后续授权边界 | 待决；仅 v4 单契约冻结 | 采用五阶段状态分离：CONTRACT_PROPOSED → CONTRACT_REVIEWED → OWNER_APPROVED → CONTRACT_FROZEN → IMPLEMENTATION_AUTHORIZED；本包不授任何后续权限 | 是 | 全部 D-INT 决策与独立 Review |

---

## D-INT-01：API 资源寻址方式

| 字段 | 内容 |
|---|---|
| 当前状态 | 现行 v4 已冻结接口使用 `GET /product/read/{document_id}`，当前实现按 `document_id` 唯一查询；无 `product_id`/业务主键入入口；当前仓库查询多行会抛 `ProductReadAmbiguityError` → 500。`VERIFIED`（源码与契约） |
| 推荐选项 | **A**：本期继续以 `document_id` 作为唯一读取入口；`uid`/`pbk1` 仅作为身份响应字段，不作入口键；内部数据库主键永不对外。 |
| 替代选项 | B：以 `product_id` 为入口；C：以正式业务主键（如候选 `product_business_key`/`pbk1`）为入口；D：产品读取与 Document 元数据读取拆为两个资源接口。 |
| 影响 | A 不改冻结 v4、与现有 Morrishk `readByDocumentId` 端口语义一致；代价是产品↔文档一对多需调用方持有各 `document_id`，本期不能按产品列全部文档。B/C/D 均需新契约/新端点，其中 B 若用内部 ID 有枚举风险，C 在 pending 状态不可寻址且需定义唯一性/规范化/冲突，D 扩大范围需联动可见性与权限设计。 |
| 未决依赖 | D-INT-02（是否/如何新增端点）、D-INT-03（`uid`/`pbk1` 暴露与语义）；未来 B/C/D 需另行契约变更、D-INT-07/08 与可能的 D-24/D-34 后续评估；**本工单不重开 D-24/D-34/D-28**。 |
| 是否需要 Owner 决策 | **是**。请 Owner 选择 A/B/C/D，并确认“内部数据库主键不对外、`uid`/`pbk1` 非当前入口键”。 |

## D-INT-02：正式 Endpoint 与版本策略

| 字段 | 内容 |
|---|---|
| 当前状态 | 仅 `GET /product/read/{document_id}` 为已冻结且本地实现的外部业务接口；Document 元数据、Evidence、Search/List/Batch/Pagination/Write 均未实现；候选 v1 的 15 业务端点仅 `CANDIDATE_NOT_FROZEN`；75 组合 0/75 正式确认。`VERIFIED` |
| 推荐选项 | **V-A + 本期不新增界面**：现行冻结路径原样保留；本期不新增 Document/Evidence/Search/List 等 endpoint；未来扩展使用显式主版本路径（如 `/v1/...`）并独立契约冻结；兼容期不静默增删字段/改错误语义；废弃须 Owner 决定、替代上线稳定后按公告窗口退出。 |
| 替代选项 | V-B：立即迁移现行接口到 `/v1/...`（破坏已冻结契约，不推荐）；V-C：header/内容协商版本（现行未定义，不推荐首期）；V-D：无版本静默兼容（与 `extra="forbid"` 与冻结变更控制冲突，不推荐）；或本期直接纳入候选 v1 全量端点（超出本工单与授权，不推荐）。 |
| 影响 | 推荐方案保持现行最小面与稳定性，不增加暴露面；代价是产品级/Evidence 能力延后。新增 endpoint 将带来契约、认证、scope、审计、测试与 Reviewer 工作量。 |
| 未决依赖 | D-INT-01（未来产品级入口形态）、D-INT-04（Evidence 是否单列）、D-INT-07（Scope 映射）、D-INT-12（冻结/授权状态）；候选 v1 全量采纳需另行工单。 |
| 是否需要 Owner 决策 | **是**。确认现行路径不变、本期不新增接口、未来版本与废弃规则。 |

## D-INT-03：产品读取响应字段

| 字段 | 内容 |
|---|---|
| 当前状态 | 200 响应 8 字段已由 v3 冻结、v4 继承；当前模型 `extra="forbid"` 且约束 `uid/pbk1` 仅在 brand/mpn 均 `CONFIRMED` 时可非 null；`document_version` 始终存在、不可靠时为 null；无 `lifecycle_status`、无 Evidence/Formal 参数/路径字段。`VERIFIED`（源码与冻结记录） |
| 推荐选项 | **维持 v4 8 字段原样**：`uid`(str\|null)、`pbk1`(str\|null)、`brand`(str)、`mpn`(str)、`identity_status`{`brand_status`: CONFIRMED\|PENDING_BRAND, `mpn_status`: CONFIRMED\|PENDING}、`document_id`(str)、`document_version`(str\|null)、`normalizer_version`(str)。不新增/删除字段；不加 `lifecycle_status`；不返回 Document/Evidence 内部 ID 或存储路径/文件名/DB PK/密钥；缺失非法，未知仅按已批准 null 语义；`uid/pbk1` 永久不得作授权依据。 |
| 替代选项 | 增加 `lifecycle_status`（需权威枚举 + 契约变更，不推荐本期）；增加 Evidence 摘要（不推荐本期）；返回部分内部标识/路径（违反最小暴露，禁止）；把 `identity_status` 合并成单一枚举（违背独立评价语义，禁止）；将 `uid/pbk1` 改为可空省略（违背 v4 字段存在性，禁止）。 |
| 影响 | 维持现状可保持 v4 冻结与调用方兼容；不引入枚举/字段争议；如未来要新增字段必须新版本或正式变更并重审安全/测试。字段使用边界见 `DATA_EXPOSURE_MATRIX.md`（含 Morrishk 展示/持久化建议）。 |
| 未决依赖 | D-INT-01（寻址）；D-INT-04（Evidence 排除）；D-INT-08（错误体）；未来字段变更属 D-INT-12 变更控制。 |
| 是否需要 Owner 决策 | **是**。请 Owner 逐字段确认作为正式外部暴露边界（或指出异议字段）。 |

## D-INT-04：Evidence 读取边界

| 字段 | 内容 |
|---|---|
| 当前状态 | 无任何外部 Evidence 读取接口；`evidence.read` / `product.evidence.read` 均 `NOT_AUTHORIZED`；product.read 响应无 Evidence 字段；T3 Admin 内部 evidence/candidate/artifact 数据不属 Business API；`formal_parameter_count=0`、无 Formal Parameter 表/模型/API（T3 验收披露，本轮未重跑）。`VERIFIED`/`REPORTED_NOT_INDEPENDENTLY_VERIFIED` |
| 推荐选项 | **A**：本期只开放产品读取，不开放 Evidence；product.read 不提供 Evidence 摘要。定义：外部可见字段=无；禁止原始文件/解析全文/内部审查备注；Evidence 与 Candidate/Document/Artifact 关联仅留内部，不暴露内部 ID/路径；状态与来源可信度无外部字段，不得由缺失推断；Evidence 权限与 product.read 完全隔离（如未来开放必须独立 scope 且可独立授予/撤销）。 |
| 替代选项 | B：单独设计 Evidence 读取接口但本期不授权实施（未来需独立契约/scope/字段白名单/验收）；C：product.read 返回有限 Evidence 摘要（会改已冻结 8 字段契约，不推荐本期）。 |
| 影响 | 推荐 A 最小暴露、无新增契约/权限/实现风险；若未来选 B/C 将需要新的端点、scope、证据字段最小化与脱敏、状态/可信度枚举、独立负面测试与审计；若不慎走 C 将破坏 v4 冻结字段集合。 |
| 未决依赖 | D-INT-02（是否新增 endpoint）、D-INT-07（Scope 独立与命名统一）、后续 Evidence 契约工单；与 T3/Admin 内部数据隔离。 |
| 是否需要 Owner 决策 | **是**。推荐 A；若 Owner 选择 B/C，须明确“仅设计/未来实施不授权”，且 C 明确需契约变更。 |

## D-INT-05：OAuth 2.0 客户端认证模式

| 字段 | 内容 |
|---|---|
| 当前状态 | 方式方向为 Client Credentials（既有 `OWNER_ACCEPTED`）；AS 已由 Owner 2026-12-24 `OWNER_DECIDED` 选 Keycloak（各环境独立实例/认证数据库）；Q10a/Q10b realm/aud=dsbit-business-api；Q1/Q2a/Q2c 已决；**真实 Keycloak 部署、Client 注册、Secret、签名密钥、Credential 发放均 `NOT_AUTHORIZED`**；当前实现只有 RS 侧验证代码，无 AS/Token 端点；Q2b/Q9/Q11/Q12 仍 OPEN。`VERIFIED`（决定记录/源码） |
| 推荐选项 | 采用单一受信 Client（Morrishk 后端）Client Credentials：Ds Bit 注册 Client 并发凭据；Morrishk 在受控密钥存储保存、绝不下发浏览器/最终用户；不信任请求自报 Client ID；可信调用方仅取已验证 Token 的 `azp`；Access Token TTL=300s；疑似泄露立即禁用 Client + 轮换 secret，既有 token 依赖 ≤300s 自然过期（不设撤销名单）；建议 Q2b 不签发 refresh token（Client Credentials 到期重新取新 Token）；具体 secret 交接/轮换流程 Q9 另行决策；AS 继续 Keycloak 方向，但本工单不授权部署或注册。 |
| 替代选项 | Opaque token + introspection（与 Q4=JWT 冲突，需重开）；Authorization Code/用户登录（场景不符）；静态 API Key（缺标准 scope/生命周期，不推荐）；多 Client/多租户（D-29 明确不预留，不推荐）；签发 refresh token（Q2b 未决；若选需补存储/撤销/轮换设计）。 |
| 影响 | 推荐方案与既有决定一致、最小复杂度；代价是 AS 不可用时依赖运维高可用（300s 重新取 token）；secret 交接与存储尚无具体实施授权（Q9/A5 申请）。Keycloak 选型已定但不代表部署就绪。 |
| 未决依赖 | Q2b（refresh token）、Q9（secret 安全交接/轮换责任）、Q11/Q12（客户端获取/重试与失败分类）、IQ-10/IQ-11/IQ-21/IQ-22、Q5=A 认证存储单独申请；任何实施需 D-INT-12 独立授权。 |
| 是否需要 Owner 决策 | **是**。确认 Client 边界、凭据生命周期方向，并明确 Q2b/Q9 等未决项安排。 |

## D-INT-06：JWT 验证语义

| 字段 | 内容 |
|---|---|
| 当前状态 | Q4=JWT、Q2a TTL 300s、Q2c ≤300s 无撤销名单、Q10a/B realm/aud、Q10c/Q10d（2026-12-24）已 `OWNER_DECIDED`；当前 `jwt_verifier.py` 已实现 RS256 only、iss 精确、aud=`dsbit-business-api`、`exp/iat/nbf` 零 skew、`exp-iat≤300s`、`azp` 必填、`kid` 必填、JWKS URL 仅由 issuer 派生、60s 缓存/30s 冷却/单飞/3s deadline/无重定向/fail-closed；JWKS 不可用落空体 500（Q10d 注明外部状态码/体另行决定）。`VERIFIED` |
| 推荐选项 | **正式化既有 Q10d 与当前实现参数为契约验收基线**：仅 RS256；issuer=环境配置精确匹配且 HTTPS（loopback 测试例外）、不以 `/` 结尾、无凭据/query/fragment；aud 精确匹配 `dsbit-business-api`；`exp/iat` 必填、`exp-iat≤300s`、`nbf` 可选且 `≤now`、clock skew 0；`azp` 必填非空作 client_id；`kid` 必填精确匹配；RSA≥2048/`use=sig`；忽略 `jku/x5u/x5c`；JWKS 60s 缓存/30s 强制刷新冷却/单 in-flight/3s 总超时/不跟随重定向；失败 fail-closed 不回退过期缓存、不降级 401、不返回内部异常；不设撤销名单；key rotation 90 天由 AS 侧执行（未授权生成/轮换）。明确 Realm/Issuer/Audience 三概念独立，禁止混同。 |
| 替代选项 | opaque token（重开 Q4，不推荐）；静态公钥（无自动轮换，备选不推荐）；多算法/ES256/长缓存/时钟偏差（均与 Q10d 冲突，需重开且增加风险，不推荐）；撤销名单（若要求 <300s 失效需重开 Q2c 并新增存储）。 |
| 影响 | 维持现有 Q10d 与已实现参数可保持安全边界清晰、限制 token 泄露窗口；代价是 JWKS/AS 短 TTL 带来连通性与运维监控要求，需时钟同步；外部故障状态码仍需决定以统一契约。 |
| 未决依赖 | Q10c 实际 issuer（IQ-10/IQ-22 确认）；JWKS/上游故障外显状态（D-INT-08）；Q11/Q12 调用方行为；D-INT-11 超时/重试；签名密钥责任方书面确认。 |
| 是否需要 Owner 决策 | **是**。确认 JWT 基线，重点决定 JWKS 故障/上游故障外部状态码与响应体（Q10d 遗留）。 |

## D-INT-07：Scope 命名与权限隔离

| 字段 | 内容 |
|---|---|
| 当前状态 | 现行 v4 仅要求 `product.read`；`product.read` 与 Evidence scope 独立为既有 Owner 接受方向；候选 v1 使用 5 个 `product.*` scope（含 `product.evidence.read`），与 Scope v2 的 `evidence.read` 命名冲突；Session B 75 组合 `CONFIRMED_AUTHORIZATION=0/75`、可执行 0/75；SA-1 未发生；`product.read` 当前 L2 检查在 repository 前。`VERIFIED` |
| 推荐选项 | 1) 仅 `product.read` 为现行生效 L2 scope（映射现行 v4 单接口）；2) Evidence 不开放；未来若开放必须是独立 scope，推荐保留 Scope v2 既有名 `evidence.read`，与候选 `product.evidence.read` 二选一，不得并存（若未来采纳候选 v1 全集，则先正式统一命名并废弃另一个）；3) 其他候选 scope（`product.publish.read`/`product.version.read`/`product.category.read`）本期全部 `NOT_AUTHORIZED`；4) 一个 token 可多 scope，但每 endpoint 独立校验自身所需 scope，精确匹配、无通配/前缀/大小写折叠；5) 无/空/不匹配 scope → 403(a) `FORBIDDEN`+`insufficient_scope`；scope 声明类型非法 → 401 `INVALID_TOKEN`；未知 scope 不授予权限；6) 认证成功不等于资源权限，L1→L2→L3 顺序强制，L2 失败不得查 repository，不得因资源不存在绕过权限检查，不得 Mock/合成回退；7) 新 Search/List/Write scope 须单独决策。 |
| 替代选项 | 采用候选 v1 五 scope 全量并映射 15 端点（需 SA-1 正式裁定/冻结 75 行，超出本期）；同时保留 `evidence.read` 与 `product.evidence.read`（命名冲突，不推荐）；用 `product.read` 兼读 Evidence（违反独立权限隔离，禁止）；使用通配符或“已有任意 scope 即放行”（违反最小权限，禁止）。 |
| 影响 | 推荐方案最小权限、防越权、与现行实现一致；代价是候选 v1 多端点/多 scope 需后续逐项决策与测试。若未来选择统一命名，需更新契约、候选文档与测试矩阵。 |
| 未决依赖 | D-INT-04（Evidence 是否开放）；D-INT-02（端点清单）；D-INT-12（冻结/授权）；SA-1（R-OA-05）；候选 v1 全量评估另行工单。 |
| 是否需要 Owner 决策 | **是**。至少决定：Evidence scope 唯一名称（推荐 `evidence.read`）、候选五 scope 本期均不授权、严格 L2 不变量确认。 |

## D-INT-08：资源可见性与错误语义

| 字段 | 内容 |
|---|---|
| 当前状态 | v4 已实现：400 `INVALID_REQUEST`、401 `MISSING_CREDENTIALS`、401 `INVALID_TOKEN`（所有 token 无效原因同一映射）、403(a) `FORBIDDEN`+`insufficient_scope` 挑战头、403(b) `FORBIDDEN` 无挑战头（D-28 资源不存在/不可见统一 403）；500 空体非契约；422 默认不在契约；无 429、无 503/504、业务路径无 404；JWKS 不可用/DB 异常/歧义/输出失败落空体 500。`VERIFIED` |
| 推荐选项 | **确认 v4 + Q1=B + D-28 为正式基线**：认证失败 401，授权/资源层 403，D-28 仅资源层；403(a)/(b) 区别只在 `WWW-Authenticate`；400/401/403 固定最小体含 `correlation_id`；不返回 404（资源层）、不透露存在性；内部错误/上游故障维持空体 500 fail-closed（不伪装 401/403、不带细节），直到 Owner 对 JWKS/上游故障外显另作正式决定；429 当前不实现，如未来启用须契约变更（建议 429 + `Retry-After` + 通用体）；不新增 `INTERNAL_ERROR` 外码。 |
| 替代选项 | 统一 403 包括认证失败（与 Q1=B 冲突，不推荐）；资源不存在改 404（破坏 D-28 防枚举，不推荐/需重开 D-28）；JWKS 故障改 401（会把基础设施故障伪装 token 问题，不推荐）；引入 503/504（可选但要正式契约/冻结）；引入 429（可选但依 D-INT-11 与契约变更）。 |
| 影响 | 推荐保持与现有实现/冻结契约一致，调用方可依赖 401 刷新 token、403 不重试；代价是资源不存在与不可见无法区分（有意），且 JWKS/DB 故障对外只有 500，运维需依赖内部审计/监控（D-15/告警）。 |
| 未决依赖 | D-INT-06（JWT 故障）；D-INT-09（审计/关联 ID）；D-INT-11（限流/超时）；Q10d 外部故障状态遗留待决；D-15 A4 客户端 IP 拓扑。 |
| 是否需要 Owner 决策 | **是**。确认错误矩阵与 D-28 继续适用；明确决定 JWKS/上游故障外部状态码/响应体及 429 是否进入未来契约。 |

## D-INT-09：调用审计与 Correlation ID

| 字段 | 内容 |
|---|---|
| 当前状态 | 当前 `audit.py`/`handlers.py` 实现最小 D-15 审计：JSONL；字段 `operation`、`correlation_id`、`outcome`、`reason`、`status_code`、`timestamp` 及可选 `caller_client_id`（仅已验证 token）、`client_ip`（`request.client.host`）、`request_parameter_names`（仅参数名 `document_id`，不记值）；不记 token/secret/headers/query/URL/body/evidence。`create_app` 默认无 sink；本地 `server.py` 注入 JSONL sink。非成功响应审计失败 fail-open 保留原响应；成功路径审计写失败 fail-closed 空体 500。`VERIFIED`。D-15 v1.1 设计（commit `b944df3`）含更完整字段与 A5 fail-open+独立告警，且本身未再经 Reviewer 最终复核；完整 D-15 生产审计存储另起申请、未授权。 |
| 推荐选项 | 1) **目标模型采用 D-15 v1.1 字段与规则**（event_id、occurred_at UTC、correlation_id、caller_client_id 仅来自已验证 token、caller_status、endpoint 模板、http_method、document_id 值及长度/截断标记、http_status、result_code、internal_reason 固定枚举、200 result_summary 仅 `{brand_status, mpn_status, document_version}`、client_ip 按部署拓扑、retention_until 12 个月）；禁止记录 Authorization/Token/secret/完整头/请求体/完整 Evidence/异常原文/堆栈；2) **Correlation ID**：服务端按请求独立生成 UUID/不透明值；不接受调用方指定或覆盖（忽略自报 header）；400/401/403 响应体回传且与审计一致，200 不回传；内部 500 不对外回传但可内部关联；3) **覆盖**：路由函数所有出口 200/400/401/403/500；422 按 A9 不纳入；4) **写入失败策略**：按 D-15 v1.1 A5 为 fail-open + 独立非阻塞告警（与当前成功路径 fail-closed 不同）；在正式实施授权前，Owner 必须明确是“本地隔离期接受当前最小实现”还是“对齐 v1.1 后才允许任何外部部署”；不得把当前最小实现写成完整 D-15 已实现；5) **访问/保留**：仅指定最小访问名单，读取行为自身留痕，按 client/时间/接口/correlation_id 检索，12 个月到期删除或归档规则在审计存储申请中定（A7/A8 待决）；审计存储介质 A6 待定，另起申请、不并入 Q5 认证存储。 |
| 替代选项 | 维持当前最小审计作为长期方案（覆盖面/字段/失败策略与 D-15 v1.1 不一致）；采用 D-15 fail-closed（完整性高但审计存储故障导致 API 不可用，与 A5 已决相反）；取消审计（违反 D-15 核心决定）；允许调用方指定 correlation_id（不可信/可碰撞/日志欺骗风险，禁止）。 |
| 影响 | 推荐目标与 D-15 决策一致并避免日志泄密；代价是需要单独审计存储授权、可能影响可用性（按 A5 不阻塞业务但会缺记录）、扩展实现/测试与运维告警。当前实现到目标尚有字段/失败策略差距，必须显式登记。 |
| 未决依赖 | D-15 审计存储单独申请；A4（client IP 拓扑）、A6（介质）、A7（到期处理）、A8（访问名单）、jti 是否记录仍待定；D-INT-05/06 认证原因枚举校准；Q10c/部署拓扑。 |
| 是否需要 Owner 决策 | **是**。确认审计目标字段/失败策略/访问保留；明确当前最小实现是否仅限本地隔离阶段，并决定 JWKS/部署拓扑下的 client IP 方案。 |

## D-INT-10：调用方与数据提供方边界

| 字段 | 内容 |
|---|---|
| 当前状态 | Ds Bit 为产品数据提供方（当前仅本地隔离 `product.read`）；Morrishk 主仓库默认仍 Mock Provider，非 mock/开启真实读取开关时 `providerBlocked=true` 不回退 Mock，唯一上游端口实现 `DisabledDsBitProductProvider` 零 I/O 抛异常；无真实 Provider/OAuth Client；旧后台/Admin Session API 不是 Morrishk 对外集成接口（本轮未重连旧后台）；T3 Admin 内部候选/审核/Artifact 数据与正式参数分离。`VERIFIED`（Morrishk 当前 worktree 源码）；旧后台状态 `REPORTED_NOT_INDEPENDENTLY_VERIFIED` |
| 推荐选项 | **确认边界**：1) Ds Bit 是产品数据（含身份状态、文档版本、规范化版本及未来正式参数/证据）权威来源；2) Morrishk 是经授权的读取/展示方，不自动成为产品主数据权威来源，不得写回或反向覆盖；3) 真实 API/上游失败时必须显式失败（fail-closed），禁止回退旧 Mock/合成数据/静态假结果掩盖异常；保持当前 `providerBlocked`/禁用 Provider 的零 I/O 失败语义，未来真实 Provider 必须继承不得自动回退；4) Morrishk 不得推断缺失的正式参数、Evidence 或产品身份；null/不可用必须原样处理，不补全为已确认；`identity_status` 不合并、不把 PENDING 当 CONFIRMED；5) Admin Session API 不是 Morrishk 集成接口，Morrishk 不得直接访问 Admin/DB/Artifact/Review；6) 区分内部 Parser/Candidate/Artifact Review/Formal Parameter 状态，不得把候选/审核记录表述为正式参数；当前 `auto_published=false`、无 Formal Parameter 表/API；7) Morrishk 缓存仅限合同内字段，不与权威数据源混淆，不在上游失败时以缓存冒充当前权威结果（具体缓存策略见 D-INT-11）。 |
| 替代选项 | 允许 Morrishk 在 API 失败时回退 Mock 或旧静态数据（掩盖真实故障、违反已验收边界，不推荐/禁止）；允许 Morrishk 写回/成为主数据（越权，不推荐）；允许 Morrishk 调用 Admin Session API（扩大攻击面/角色边界，禁止）；允许 Morrishk 根据 MPN/品牌推断身份或补齐 Evidence/Formal Parameter（数据可信度风险，禁止）。 |
| 影响 | 推荐保持权威单源与故障可观测，避免假数据掩盖故障；代价是上游失败时 Morrishk 页面/功能需显式降级/错误提示，不能“看起来正常”；后续真实 Provider 实现需完成 OAuth/Credential 与缓存/错误处理。 |
| 未决依赖 | D-INT-04（Evidence 不可见）；D-INT-05/06（真实认证未实现）；D-INT-07（Scope 隔离）；D-INT-11（缓存/fail-closed）；Morrishk 真实 Provider 实现另立工单。 |
| 是否需要 Owner 决策 | **是**。确认数据权威/展示方边界、禁止 Mock 回退与推断、禁止 Admin API 集成、内部状态不得混淆。 |

## D-INT-11：调用限制与运行保护

| 字段 | 内容 |
|---|---|
| 当前状态 | 当前服务无速率限制/配额/并发限制/重试逻辑；JWKS 3s 总 deadline、60s 缓存、30s 刷新冷却、单飞（Q10d 实现）；Postgres 连接超时 5s，未设语句/总请求超时；每请求新建数据库连接、无连接池；服务端无业务数据缓存；无 429；无 Idempotency-Key；审计 JSONL 同步写入。`VERIFIED`（源码）；生产部署拓扑 `UNKNOWN` |
| 推荐选项 | 作为**外部部署前必须补齐的运行保护基线**：1) **超时**：JWKS 总 3s（已定）；数据库连接超时 5s（现状）保留；新增数据库语句/查询超时 ≤2s、端到端硬超时目标 5s（PROPOSED，待部署拓扑确认）；超时 fail-closed，不返回部分数据；2) **重试**：RS 侧不自动重试认证/数据库查询；JWKS 仅按既有 30s 冷却/单飞受控刷新；Morrishk 对 GET 仅在网络/5xx/超时时做有限重试（建议最多 2 次、指数退避+抖动）；不对 400/401/403 盲目重试；收到 401 `INVALID_TOKEN` 可重新取 Token 后仅重试 1 次；不重试 403(b)；3) **幂等性**：GET 为安全幂等只读，不要求 `Idempotency-Key`；重复读取可产生多条审计记录但无业务数据变更；无写 API；未来写接口须另行幂等设计；4) **限流/配额/并发**：当前无实现；建议外部部署前加每 Client 限流，初始候选 10 req/s 持续、突发 20、并发 ≤8、日配额 100,000（全部 PROPOSED，最终依 IQ-22/部署拓扑与 Owner 批准）；限流响应 429 须先契约变更；不得按调用方自报身份限流，以已验证 client_id/连接来源为准；5) **连接池/缓存边界**：建议数据库使用有界连接池（如最大 8，待部署容量验证），或被批准的连接管理方案；JWKS 缓存按现有 60s/30s；服务端不缓存业务产品数据（逐请求只读 DB）；Morrishk 侧仅可缓存合同内字段且 TTL 明确（建议 ≤300s，待 Owner 确认），禁止负缓存，禁止在上游失败时用陈旧缓存冒充成功；6) **fail-closed**：认证/JWKS/DB/输出边界/审计等任一保护失败不得回退 Mock、合成数据、静态假结果、默认放行 verifier；缺配置/缺依赖直接 500 空体。 |
| 替代选项 | 不设限流/超时直接对外（风险高，不推荐）；服务端自动重试 DB/上游（放大故障且影响幂等/时延，不推荐）；以 per-IP 替代 Client 限流（当前单后端调用方不适用，且代理场景不可靠）；服务端缓存产品数据并允许陈旧回退（与权威来源/最小暴露冲突，不推荐）；429 立即作为现行契约（需正式变更；可未来采用）。 |
| 影响 | 推荐基线提升对 AS/JWKS/DB 故障和突发流量的韧性，代价是增加实现/配置/监控与契约变更（429）工作；在 Owner 批准/实现前，当前代码仍无这些保护，不能宣称已具备生产限流。 |
| 未决依赖 | IQ-22（网络/限流责任）、部署拓扑与 Q10c、D-INT-06/08（错误/超时映射）、D-INT-09（审计与告警非阻塞）、Owner 对具体阈值批准；D-INT-12 实现授权。 |
| 是否需要 Owner 决策 | **是**。确认是否采用上述超时/重试/幂等/限流/连接池/缓存基线及候选数值；明确 429/503 是否进入后续契约。 |

## D-INT-12：契约冻结与后续授权边界

| 字段 | 内容 |
|---|---|
| 当前状态 | 本包为 `CONTRACT_PROPOSED`，尚未独立 Review、无 Owner 对 D-INT 项批准；现行 `product.read` v4 单契约已 `CONTRACT_FROZEN`（2026-12-12）；候选 v1 `CANDIDATE_NOT_FROZEN`；Session B 75 组合 `CONFIRMED_AUTHORIZATION=0/75`；本工单只读/设计授权已给，任何代码/DB/OAuth/Scope/ACL/部署/真实数据/PDF 仍 `NOT_AUTHORIZED`；`WO-MORRISHK-DSBIT-END-TO-END-INTEGRATION-ASSESSMENT-01` 验收仅接受盘点交付、不批准 WO-INT-01~10 实施。`VERIFIED` |
| 推荐选项 | **五状态分离门禁**：`CONTRACT_PROPOSED`（本包/提案，非生效）→ 独立 Reviewer 核验后 `CONTRACT_REVIEWED`（只代表评审，不代表批准）→ Owner 逐项批准后 `OWNER_APPROVED`（可形成待冻结文本）→ 正式冻结记录（固定 Commit/SHA、Owner 签署）后 `CONTRACT_FROZEN`（现行生效契约）→ **另立**实施工单获 Owner 明确范围授权后才 `IMPLEMENTATION_AUTHORIZED`。不得将“接受本工单交付物”等同于“批准 API 契约”，不得将“契约冻结”等同于“授权代码实现/部署/Client 注册/凭证发放”。 |
| 替代选项 | 跳过 Review 直接冻结（不推荐/违反既有流程）；Owner 一次批准全部 D-INT 并立即实施（不推荐，违反分阶段授权与最小变更）；把本包作为候选 v1 冻结（错误，本包不覆盖 75 组合/未决项）；将 v4 单契约冻结外推为 Business API 全部冻结（错误）。 |
| 影响 | 推荐门禁清晰可审计但步骤较多；可防止“契约未冻结先实现”或“验收即实施授权”的越权；后续任何冻结/实现/部署需独立工单与 Reviewer 核验。 |
| 未决依赖 | 全部 D-INT-01~12 Owner 决策；独立 Reviewer 对固定本包的复核；D-INT-05/06/09/11 未决子项；任何实施需 D-INT-12 之后的独立实施工单。 |
| 是否需要 Owner 决策 | **是**。确认五状态分离与当前状态表；明确本包仅 `CONTRACT_PROPOSED`、后续实施另行授权。 |

## 汇总状态表（供 Owner 记录 Decision ID / Date）

| Decision ID | 项 | 推荐结论 | Owner 决策（待填写） | Decision Date | Approved Scope | Exclusions / Evidence |
|---|---|---|---|---|---|---|
| D-INT-01 | 资源寻址 | A | 待填写 | 待填写 | 待填写 | 待填写 |
| D-INT-02 | Endpoint/版本 | V-A + 本期不新增 | 待填写 | 待填写 | 待填写 | 待填写 |
| D-INT-03 | 响应字段 | 维持 v4 8 字段 | 待填写 | 待填写 | 待填写 | 待填写 |
| D-INT-04 | Evidence 边界 | A | 待填写 | 待填写 | 待填写 | 待填写 |
| D-INT-05 | OAuth2 CC 模式 | 单一 Client/受控凭据/300s | 待填写 | 待填写 | 待填写 | 待填写 |
| D-INT-06 | JWT 语义 | 维持 Q10d + 决定故障外显 | 待填写 | 待填写 | 待填写 | 待填写 |
| D-INT-07 | Scope 隔离 | 仅 product.read；Evidence 独立 `evidence.read`（未来） | 待填写 | 待填写 | 待填写 | 待填写 |
| D-INT-08 | 错误/可见性 | 维持 v4 + D-28；故障 500 空体暂维持 | 待填写 | 待填写 | 待填写 | 待填写 |
| D-INT-09 | 审计/Correlation ID | 按 D-15 v1.1 目标；明确当前最小实现差距 | 待填写 | 待填写 | 待填写 | 待填写 |
| D-INT-10 | 调用方/数据边界 | Ds Bit 权威；Morrishk 只读展示；禁止 Mock 回退/推断/Admin 集成 | 待填写 | 待填写 | 待填写 | 待填写 |
| D-INT-11 | 运行保护 | 超时/重试/幂等/限流/缓存/fail-closed 基线（数值待批） | 待填写 | 待填写 | 待填写 | 待填写 |
| D-INT-12 | 冻结/授权边界 | 五状态分离；本包仅 PROPOSED | 待填写 | 待填写 | 待填写 | 待填写 |