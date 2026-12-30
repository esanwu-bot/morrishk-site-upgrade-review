# 09 — 未决 Owner 决策及后续实施拆分

| 字段 | 内容 |
|---|---|
| 工单 | `WO-MORRISHK-DSBIT-INTEGRATION-CONTRACT-SECURITY-01` |
| 文件 | `09-owner-decisions-and-followup-workorders.md` |
| 日期 | 2026-12-30 |
| 性质 | Owner 决策清单与后续工单拆分建议；**不替 Owner 作业务决策，不自动批准任何后续阶段** |
| 当前状态 | 工单设计交付 `DELIVERED_PENDING_OWNER_REVIEW`；WO-03～WO-07 保持 `PROPOSED_NOT_APPROVED`；实施/合同冻结/数据库/OAuth/部署等 `NOT_GRANTED` |

## 0. 基线说明

本清单承接 Handoff-01（`OWNER_ACCEPTED_WITH_DISCLOSURE`；审核分支 `review/20261230-wo-morrishk-dsbit-integration-handoff-01`，审核提交 `2cda0c6f7b4307488c0cc4e486e29b5881f19694`）与用户提出的后续顺序：WO-02 合同安全 → WO-03 Morrishk 产品/文档关联只读 → WO-04 Ds Bit 受控编排 → WO-05 Candidate/Evidence/QC 追溯 → WO-06 Review/正式参数发布 → WO-07 端到端验收。每项决定均需 Owner 单独批复；本文件不改变已接受 Handoff-01 基线，不构成 API 合同冻结或实施授权。

证据等级口径同 01：`VERIFIED_FACT` / `DOCUMENTED_FACT` / `DESIGN_PROPOSAL` / `OWNER_DECISION_REQUIRED` / `NOT_VERIFIED` / `BLOCKED`。

## 1. Owner 决策总表

| 编号 | 决策问题 | 推荐选项（供 Owner 选择） | 是否阻断 | 影响工单 |
|---|---|---|---|---|
| D-01 | 产品字段/共享字段权威源 | 分层：Morrishk 本地商业/店铺字段；Ds Bit 规范身份/文档/解析；共享字段显式映射、不自动覆盖 | 是 | WO-03、WO-07 |
| D-02 | `product_business_key` 格式、生成/生命周期、历史回填 | Ds Bit 生成不可变 opaque `prd_` 键（如 `prd_`+26 Crockford Base32）；不派生 MPN/不暴露 `product_id`；不与 v4 `pbk1` 混同 | 是 | WO-03 |
| D-03 | `dsbit_admin` → Business API 数据桥接机制 | Ds Bit 内部受控只读投影/查询，白名单字段、版本/刷新与审计；禁止 Morrishk 直连/跨 schema 裸露 | 是 | WO-03、WO-04、WO-07 |
| D-04 | Document/Version ID 生成主体与历史迁移 | Ds Bit Admin 生成不可变 ID；保留旧 `document_id` 原值不重分配；不把 Parser 内部 ID 对外 | 是 | WO-03、WO-04 |
| D-05 | 产品-文档关联权威、基数与 unlink 历史 | Ds Bit Admin 独占 link/unlink；建议每产品至多 1 个 active PRIMARY（或明确允许多个），保留审计历史 | 是 | WO-03、WO-04 |
| D-06 | 首期端点集合与历史 Run 查询范围 | 最小只读 API-01～06（可按阶段拆：API-01～04 先行，API-05/06 随 WO-04）；不开放写/内容/Evidence | 是（范围） | WO-03、WO-04 |
| D-07 | Scope 命名、是否复用 `product.read`、版本继承 | 保留 `product.read` 仅 v4；新增 `product.catalog.read`/`product.document.read`/`product.artifact.read`；版本继承 Document；不新增 Evidence/Content | 是 | WO-03、WO-04 |
| D-08 | OAuth Client 拆分、环境隔离、TTL、Scope 组合与 secret 管理 | 按环境与用途拆 Client；最小 Scope 组合；沿用 Q10d（RS256/aud/iss/JWKS/≤300s 等约束）；secret 仅服务端密钥存储 | 是 | WO-03、WO-04 |
| D-09 | Artifact Metadata/Content 权限与校验 | 首期仅元数据；内容首期不开放（未来独立 `product.artifact.content.read`，校验后流式返回） | 是（元数据合同）；内容非首期 | WO-04 |
| D-10 | `evidence.read` 是否/何时开放及最小化 | 首期不开放；未来独立 Scope/独立设计；不因其他 Scope 推导 | 否（首期） | WO-05 |
| D-11 | Candidate/Review 是否对外、字段/Scope | 首期不开放；未来只读摘要另定（不暴露 Evidence/审核人敏感信息；Candidate/Review 不混同 Formal） | 否（首期） | WO-05、WO-06 |
| D-12 | Formal Parameter 模型、发布主体/审批流/版本与撤回/API/权限 | 独立正式模型；R3 审核与 R4/独立发布权限分离；append-only 版本/撤回；`auto_published` 永不 true；发布须独立授权 | **是（阻断 WO-06/正式参数展示）** | WO-06、WO-07 |
| D-13 | 文档版本替换/撤回/失效状态与历史可见性、正式来源 pin | 版本不可变；替换/撤销用显式状态；历史保留；正式发布 pin 精确版本/Run/哈希；默认仅展示当前有效版本 | 是 | WO-03、WO-04、WO-06 |
| D-14 | 资源不存在/越权存在性策略与 v1 错误码集合 | 推荐沿用 D-28：资源不存在/无权统一 403(b) 无 challenge；统一 v1 错误 envelope 与 503/504/409 语义；路由 404 另论 | 是 | WO-03、WO-04、WO-07 |
| D-15 | foundation-wt 与 rev1 product-finder 分叉基线策略 | 不直接 merge/rebase；先冻结 Stage2C 基线，再从 foundation 新建集成分支小步移植 Mock 前台/按合同接 Provider；保留既有改动 | 是 | WO-03、WO-07 |
| D-16 | 真实数据启用门禁与合成数据标识/开关策略 | 明确 `SYNTHETIC`/`REAL` 标识与切换门禁；真实 Provider/桥接未验收前默认关闭、fail-closed、不以 Mock 冒充；生产启用需独立授权 | 是（真实数据/生产集成） | WO-03、WO-04、WO-07 |

## 2. 逐项决策详情（成本、风险、影响）

### D-01 产品字段所有权与共享字段权威源

- **问题**：Morrishk Admin 创建/编辑的 `PartNumber/Description/分类/价格/库存/IsPut/媒体` 与 Ds Bit `mpn_raw/mpn_norm/brand_*/product_label/description` 存在重叠或语义邻近；谁是权威？是否双向同步？冲突如何处理？
- **事实**：Morrishk 本地产品字段含 `PartNumber/BigCat/SmallCat/Mid/Description/Quantity/InStock/UnitPrice/IsPut/Lifecycle/RoHS/ImgId/PdfId...`；Ds Bit Admin Product 含 `product_label/description/lifecycle_stage/row_version/current_identity_id`，Identity 含 `mpn_raw/mpn_norm/brand_raw/brand_norm`；两边无共享键/同步（`VERIFIED_FACT`：`SnSiiProduct.php`、`admin/src/api/products.ts` @ `058d4c3`；`models.py` @ `a97fda1`）。
- **推荐选项（A）**：分层所有权——Morrishk 本地商业/店铺字段唯一权威；Ds Bit 规范产品身份/文档/解析/QC/Review/Formal 权威；共享/重叠字段不自动同步，必须显式映射/确认（如展示冲突则标“待确认”）。API 只读 Ds Bit 数据，不返回/不覆盖 Morrishk 商业字段。
- **备选 B**：Morrishk 仅保留展示缓存，MPN/品牌/描述/分类全部迁移 Ds Bit 权威——需重构 Morrishk Stage2C 与迁移，成本高、与已验收产品写流程冲突。
- **备选 C**：双向同步、以最后写入为准——冲突/回环/离线数据风险高；无明确业务依据，不推荐。
- **推荐理由**：最小改造，保留已接受 Morrishk Admin Stage2C 功能；符合“Ds Bit 管理产品身份/解析数据、Morrishk 管理店铺运营数据”的能力边界；避免解析流程反向覆盖价格库存。
- **成本/风险**：A 需要 Morrishk 映射表/显式关联与冲突 UI 标记（WO-03 实现）；无需迁移已有本地商业字段；风险是同一页面存在两个数据来源需清晰标注。
- **对后续影响**：阻断 WO-03 产品详情/展示字段来源定义与映射表设计。
- **是否阻断实施**：是（首期读取/映射）。

### D-02 `product_business_key` 格式、生成/生命周期与历史回填

- **问题**：跨系统产品稳定外部键如何定义、由谁生成、何时生成、是否派生/可变更？历史产品无 key 如何回填？与 v4 `uid/pbk1` 关系？
- **事实**：`product_business_key` 当前 `NULL`，`UNFROZEN_NOT_GENERATED`；v4 `product_read` 使用 `product_uid`/`pbk1`（`pbk1` 由冻结 v4 定义，`product_identities` 有 `pbk1` 约束）；内部 Product ID 为 `PRD-...`（`VERIFIED_FACT`：`service.py`、`001_product_read_schema.sql` @ `a97fda1`）。Morrishk rev1 Mock 中 `pbk1` 正则仅本地合成，不是 Ds Bit 合同（`0146cee`）。
- **推荐选项（A）**：Ds Bit Admin 在产品创建/确认时生成一次不可变外部 key，建议 `prd_` + 26 位 Crockford Base32（128-bit opaque）；不由 MPN/brand/内部 `product_id` 派生；不暴露 `PRD-...`；与 v4 `uid/pbk1` 保持字段独立（v4 不改）；历史产品通过受控 backfill/映射生成；合并/拆分等特殊情况需显式迁移规则，不能原位重写旧 key。
- **备选 B**：直接复用 v4 `uid` 或 `pbk1` 作为新外部键——可能撞上 v4 冻结语义/仅 CONFIRMED 时存在/null、且与文档版本/桥接前的 v4 数据域耦合，不推荐在 D-03 未解决前采用。
- **备选 C**：用 `PartNumber` 或内部 `PRD-...` 作为外部键——稳定性/泄漏内部 ID/跨系统冲突风险高，不推荐。
- **推荐理由**：外部键与内部主键解耦；不因 MPN/品牌修正或文档版本变化；不假定 v4 数据域已覆盖 Admin。
- **成本/风险**：需要新增生成字段/迁移与历史回填工单（后续授权）；字符集/长度需合同冻结；调用方需适配 opaque string、不做正则硬编码。
- **对后续影响**：阻断 API-01/02/03 路径键、Morrishk 显式映射与 WO-03 实施。
- **是否阻断实施**：是。

### D-03 `dsbit_admin` → Business API 数据桥接机制

- **问题**：当前 `dsbit_admin` 与 `product_read` schema 无桥接；Morrishk 不能直连 DB。后续用什么机制让 Business API 读取产品/文档/版本/Run/Artifact/QC 等领域数据？
- **事实**：v4 仅读隔离测试库 `icpdf_wp02_test` 的 `product_read` Schema（本地 loopback、只读事务）；Admin 在 `dsbit_admin`；无跨域同步（`VERIFIED_FACT`：`postgres_repository.py`、`001_product_read_schema.sql`、Handoff-01 02/06 @ `a97fda1`/`2cda0c6`）。不得在 Morrishk 复制 DB 凭据/直连（工单 §3.3）。
- **推荐选项（A）**：Business API 使用 Ds Bit 内部**受控只读投影/查询模型**（例如独立只读 schema/物化的白名单投影或服务层只读查询，具体由后续数据架构决定），具有字段白名单、版本/刷新/一致性策略与审计；不得直接裸露 Admin 内部表或内部路径字段；v4 `product_read` 数据域保持独立不强行合并。
- **备选 B**：业务 API 直接与 `dsbit_admin` 同库跨 schema 查询 Admin 表——耦合内部结构、权限/迁移风险高；违反隔离原则，不推荐。
- **备选 C**：MinIO/S3/外部缓存同步投影——需确认生产/部署与凭证/失效/安全边界；当前无授权，需单独评估（可作为未来实时性要求高时的演进）。
- **备选 D**：Morrishk 拉取/双写——被禁止且会产生第二权威源，不推荐。
- **推荐理由**：满足最小权限/数据域隔离/不直连；保持 v4 隔离测试数据现状；便于以后按 Owner 授权上线投影。
- **成本/风险**：需 Ds Bit 数据库/服务层实施（独立授权）+ 只读投影测试/性能/一致性/审计；数据新鲜度可能非实时（需 SLA/缓存策略见 07）；增加内部维护面。
- **对后续影响**：阻断 WO-03 真实 API 可用性；影响 WO-04/05/06 API 数据来源；需 Owner 另行授权数据库变更（本工单 NOT_GRANTED）。
- **是否阻断实施**：是（首期真实读取）。

### D-04 Document/Version ID 生成主体与历史迁移

- **问题**：`document_id` 当前由调用方提供；如何保证全局唯一/不可变/可关联？版本 ID 是否沿用？历史 ID 是否迁移？
- **事实**：`DocumentRegisterRequest.document_id` 为调用方提供（1–128）；当前 Admin 不生成；`version_id` 由 Admin `_uid("VER")` 生成；Parser 内部有 `doc-<hash>` 风格标识（Handoff-01 02 @ `a97fda1`/`2cda0c6`）。
- **推荐选项（A）**：未来新文档由 Ds Bit Admin 生成不可变 opaque `document_id`（建议 `doc_` + 26 位 Crockford Base32 或 Owner 确认的等价 opaque 格式，1–128）；现有历史 `document_id` 保留原值不重分配（合同按 opaque string 验证），不把 Parser 内部标识对外；`version_id` 沿用 Admin 生成的不可变 `VER-...`；`document_version` 仅为显示标签、非主键。
- **备选 B**：继续调用方提供 `document_id`，仅靠校验唯一/格式——依赖调用方纪律、跨来源冲突风险高，不推荐作为长期合同。
- **备选 C**：以文件 SHA-256 作为 Document ID——同一文件多版本/重复文件/重扫会冲突且语义错误，不推荐。
- **推荐理由**：单一生成主体便于唯一性与不可变性保证；历史兼容降低迁移风险；不暴露 Parser 内部实现。
- **成本/风险**：需要后续文档注册 API/实现调整与历史唯一性只读核查；旧值可能不符合新前缀格式，合同不得硬编码格式。
- **对后续影响**：阻断 WO-03/04 文档关联、版本与 Run 追溯合同。
- **是否阻断实施**：是。

### D-05 产品-文档关联权威、基数与 unlink 历史

- **问题**：`product_documents` 谁能写？同产品能否多个 PRIMARY/SUPPORTING？unlink 是否保留历史/审计？跨产品共享文档规则？
- **事实**：Admin `product_documents` 有 `PRIMARY/SUPPORTING`、`linked_by/reason/linked_at`；当前由 Admin link/unlink（unlink 为删除关联并写审计事件），无外部写接口；业务层是否限制多个 PRIMARY `NOT_VERIFIED`（`models.py`、`service.py` @ `a97fda1`）。
- **推荐选项（A）**：Ds Bit Admin 独占 link/unlink；一个产品建议至多 1 个 active PRIMARY（新建 PRIMARY 须先解除/替换旧 PRIMARY，除非 Owner 允许多主文档），SUPPORTING 可多个；同一文档可被多个产品引用但每次 link 需审计；unlink 保留审计历史（当前删除 link + 审计事件可作为起点；若需历史查询则未来增加 soft-unlink/历史视图，独立实施）；Morrishk 只读。
- **备选 B**：允许同产品多个 PRIMARY——简单但 UI“主文档”歧义/展示不确定，不推荐。
- **备选 C**：Morrishk 写 link——违反数据域隔离与单一权威源，不推荐。
- **推荐理由**：与现有表结构一致，明确主/辅文档展示，保留可追溯。
- **成本/风险**：A 需要业务唯一约束/校验与测试（可能需 DB 迁移/独立授权）；历史 unlink 是否可查需额外设计；对已有多个 PRIMARY 的历史数据需只读核查。
- **对后续影响**：阻断 API-03 排序/主文档语义、WO-03/04 文档关联实现与 UI。
- **是否阻断实施**：是。

### D-06 首期端点集合与历史 Run 查询范围

- **问题**：首期开放几个端点？是否一次开放 API-01～06，还是先 API-01～04（产品/文档/版本）再到 API-05/06（Run/Artifact）？历史 Parser Run 列表是否需要单独合同？
- **事实**：API-01～06 均未实现；当前 Admin 内部有 Run/Artifact 详情/历史读取能力；03 合同草案仅定义当前 Run 摘要及 Artifact 列表，未定义 `/documents/{id}/versions/{version}/parser-runs` 历史 Run 列表（`DESIGN_PROPOSAL`）。
- **推荐选项（A）**：按用户建议分阶段——WO-03 先实现/启用 API-01～04 的最小读取集（产品、文档、版本）；API-05/06 随 WO-04 实现；若后台需要“解析历史列表”，在 WO-04 前补充明确未来端点合同（`GET /document-versions/{version_id}/parser-runs` 或等价）并重新评审；首期不开放写/内容/Evidence。
- **备选 B**：一次实施 API-01～06——集成面更大、依赖 WO-04 解析编排授权，风险/周期更高。
- **备选 C**：更小首期仅 API-01/02——前台无法展示文档/版本，价值有限，不推荐。
- **推荐理由**：与用户既定实施顺序一致，尽早打通产品-文档-版本，避免一次性建设过多接口；保留后续扩展。
- **成本/风险**：A 需要两次合同评审/实现分批；版本历史 Run 列表缺失需在 WO-04 设计补齐；WO-03 验收不包含 Run/Artifact。
- **对后续影响**：直接决定 WO-03 vs WO-04 范围与验收标准；影响前端分阶段展示。
- **是否阻断实施**：是（范围未定会返工）。

### D-07 Scope 命名、是否复用 `product.read`、版本继承

- **问题**：现有 `product.read` 是否足够覆盖新产品/文档/产物读取？是否新增独立 Scope？Document Version 是否继承 Document 权限？QC 摘要/详细报告与 Artifact 权限如何划分？
- **事实**：`product.read` 当前仅映射 v4 单端点且合同冻结；没有列出/搜索/版本/解析/产物接口（`handlers.py` 模块注释、`auth.py` @ `a97fda1`）。
- **推荐选项（A）**：保留 `product.read` 仅用于 v4；新增 `product.catalog.read`（API-01/02）、`product.document.read`（API-03/04/05，含 QC 摘要；版本继承 Document 同一 Scope）、`product.artifact.read`（API-06 元数据）；不设/不授予 `evidence.read`、Artifact Content（未来 `product.artifact.content.read` 独立）、Candidate/Review/Formal 首期 Scope；所有 Scope 精确匹配、无通配。
- **备选 B**：扩展 `product.read` 覆盖所有读取——会改变已冻结合同语义、过度授权、违反最小权限，不推荐。
- **备选 C**：为每个资源/版本/Run 都再拆细 Scope——更细但管理成本高、首期不必要；未来若 Owner 需要更细历史版本隔离可再拆分（D-13 联动）。
- **推荐理由**：与现有冻结边界不冲突；首期 3 个新 Scope 粒度可控；Artifact 元数据与内容分离；证据保持独立。
- **成本/风险**：A 需要创建/配置新 Scope（需独立 OAuth/Keycloak 授权，当前 NOT_GRANTED）、更新 Client 授权与测试；Scope 名称冻结前需评审；旧 Client 只授 `product.read` 将无法读新接口（预期最小权限）。
- **对后续影响**：阻断 WO-03/04 API 认证设计与 UI 权限；与 D-08 联动。
- **是否阻断实施**：是。

### D-08 OAuth Client 拆分、环境隔离、TTL、Scope 组合与 secret 管理

- **问题**：Morrishk 使用一个还是多个 Client？测试/生产是否隔离？TTL/Scope 组合？secret 如何存放？是否复用现有 Client？
- **事实**：现有约定使用 Keycloak Client Credentials + `client_secret_basic`，但实际 Client/Secret/TTL/环境配置未验证；`product.read` 当前唯一；Q10d 约束已实现（`jwt_verifier.py` @ `a97fda1`）。
- **推荐选项（A）**：按环境（开发/测试/生产）与调用面（前台只读、后台只读）拆分最小权限 Client；前台不授 artifact/内容；后台按需授 `product.artifact.read`；TTL 沿用现有短期（≤300s 量级，真实值以 Keycloak 现状/安全评审为准）；沿用 Q10d（RS256/aud/iss/JWKS 缓存 cooldown/3s 超时/禁重定向/azp/claims 校验）；secret 仅存 Morrishk 服务端密钥管理，定期轮换；不共享其他系统 Client。
- **备选 B**：单一 Client 全 Scope——管理简单但最小权限弱、secret/环境风险高；不推荐。
- **备选 C**：不拆客户端，只在 Morrishk 内按页面限制——服务端仍持有全 Scope，违背最小权限，不推荐。
- **推荐理由**：降低凭据/权限横向风险；与 D-07 最小 Scope 匹配；便于审计/轮换。
- **成本/风险**：A 增加 Keycloak/Client 管理成本与配置复杂度；需要独立授权实际配置与验证（本工单不做）；TTL 过短可能增加 token 获取压力，需合理缓存（仅服务端）。
- **对后续影响**：阻断 WO-03/04 真实调用与安全验收；影响部署/密钥管理工单。
- **是否阻断实施**：是（真实调用/生产）。

### D-09 Artifact Metadata/Content 权限与校验

- **问题**：首期是否只开放元数据？内容何时开放？完整性校验（`verify`）范围/超时？`NOT_PRODUCED` 与内容错误如何呈现？
- **事实**：当前内部有 trace/verify/content，但外部无接口；`DERIVED_PDF NOT_PRODUCED` 合法；根 manifest 23/23 仅样本（`artifact_storage.py`/`service.py` @ `a97fda1`；Handoff-01 03/05 @ `2cda0c6`）。
- **推荐选项（A）**：首期仅 `product.artifact.read` 元数据（API-06），内容首期不开放；未来若要开放，独立 Scope `product.artifact.content.read`，内容读取前必须做存在性+SHA-256 校验，`NOT_PRODUCED` -> 409 `ARTIFACT_NOT_PRODUCED`，缺失/不匹配 -> 失败不返回内容，不泄露路径。`verify=true` 作为元数据端点可选校验，返回 `integrity.state`，有界/限流/审计。
- **备选 B**：首期同时开放内容下载——会增加数据泄露（JSON/manifest 内路径/证据）、大文件/性能/完整性风险与额外 Scope 配置，不推荐在未完成安全设计前开放。
- **备选 C**：完全不提供 verify，永远只返回 NOT_CHECKED——元数据可用但对完整性事实展示受限；可作为更小起步，但推荐至少内部校验/可选 verify。
- **推荐理由**：最小暴露面；满足 UI 追溯元数据需求；与合规模块/路径隔离原则一致。
- **成本/风险**：A 的 `verify=true` 哈希大文件有 CPU/IO 开销，需超时/限流与缓存策略；未来内容端点需另行设计/验收。
- **对后续影响**：决定 WO-04 实现范围与 05 合同冻结；不影响首期 0 正式参数事实。
- **是否阻断实施**：是（API-06 元数据/校验合同）；内容非首期阻断。

### D-10 `evidence.read` 是否/何时开放及最小化

- **问题**：`evidence.read` 是否永久不开放或未来单独开放？Evidence 与 Candidate 关联如何对外最小化？是否需要单独审核/审计？
- **事实**：`evidence.read` 未实现/未授权；当前 Evidence 无独立表/外部接口；工单明确首期不引入（`service.py`、`models.py`、Handoff-01 04 @ `a97fda1`/`2cda0c6`）。
- **推荐选项（A）**：首期保持 NOT_GRANTED；未来如需追溯，先做独立最小化设计（字段白名单、按需授权、审计、潜在行级可见性/脱敏），不与其他 Scope 捆绑自动授予。
- **备选 B**：随 API-05/06 一并开放 Evidence——容易泄露页面/行/证据细节及内部路径；工单明确不授权，不推荐。
- **备选 C**：永久不开放——如果业务只需要 QC/审核摘要可行；是否永久由 Owner 决定。
- **推荐理由**：符合工单边界；证据链数据敏感，需单独风险评估。
- **成本/风险**：A 后续需要独立设计与工单；不影响首期。
- **对后续影响**：影响 WO-05 范围；不阻断 WO-03/04。
- **是否阻断实施**：否（首期）；阻断任何 Evidence 对外功能。

### D-11 Candidate/Review 是否对外、字段/Scope

- **问题**：Candidate/Review 是否向 Morrishk 开放只读摘要？开放哪些字段？Review 审核人/备注/快照是否敏感？与 Formal 如何分离？
- **事实**：Candidate/Review 当前仅 Admin 内部；Review 记录含 `target_snapshot/review_note/reviewed_by_name` 等敏感字段；`auto_published=False`；无正式模型（`models.py`/`service.py` @ `a97fda1`）。
- **推荐选项（A）**：首期不开放；未来若开放，仅做独立只读摘要合同与 Scope（候选 `product.candidate.read`/`product.review.read`），默认不返回 Evidence 内容/审核人个人信息/完整快照；Review 摘要只读且不含发布能力；与 Formal 输出严格分离。
- **备选 B**：直接开放 Admin 原始 Review/Candidate 数据——敏感信息/证据泄露/与 Formal 混淆风险，不推荐。
- **备选 C**：连同 Evidence 一并开放——违反 D-10/工单首期边界，不推荐。
- **推荐理由**：最小化敏感面，保持审查/发布职责隔离。
- **成本/风险**：A 后续需字段级评审/审计；首期无成本。
- **对后续影响**：影响 WO-05/WO-06 前端展示与合同。
- **是否阻断实施**：否（首期）；阻断后续 Candidate/Review UI。

### D-12 Formal Parameter 模型、发布主体/审批流/版本与撤回/API/权限（阻断正式参数）

- **问题**：正式参数如何建模？谁有权发布？是否需 R3 审核 + R4 发布/双人复核/Owner 批准？版本/替代/撤回/审计如何？对外 API 字段与 Scope？当前 0 正式参数如何保持？
- **事实**：没有 Formal Parameter 表/模型/API；样本 `formal_parameter_set.parameters=[]`、`formal_parameter_count=0`；Review `auto_published=False`；R3/R4 不可同账号；R4 `lifecycle.publish_act` 不是正式参数模型（`service.py`、`permissions.py`、`domain_result.json` @ `a97fda1`；Handoff-01 04 @ `2cda0c6`）。
- **推荐选项（A）**：以独立工单设计并实施正式参数模型：独立 append-only 版本记录、必要来源字段（候选/隔离参数引用、精确 version/run/artifact hash、Review 引用）、R3 审核与独立 R4/发布角色分离、明确 Owner/业务审批规则（待 Owner 定是否必须）、显式发布/替代/撤回 API、只读 `product.formal.read` 仅返回当前 PUBLISHED；`auto_published` 永不 true；任何自动发布（解析/审核/同步/定时）禁止；首期不建表/不返回任何正式数据（保持 0）。
- **备选 B**：在现有 Review 或 Parser 输出上扩展 formal 字段/直接对外读 `formal_parameter_set`——会把 Candidate/Review/Parser 结果误当正式权威，无审计/版本/权限，不推荐。
- **备选 C**：先做 UI 展示 Mock 正式参数——违反不得 Mock 冒充真实/工单禁止，不推荐。
- **推荐理由**：正式参数是高风险业务数据，必须独立模型/独立权限/独立审计；满足“Review CONFIRMED ≠ FORMAL”。
- **成本/风险**：A 需要新表/迁移/API/权限/审批流/测试与独立 Owner 授权，周期较大；但这是 WO-06/正式参数展示的必要前置。
- **对后续影响**：**阻断 WO-06 与前台/后台正式参数展示**；不影响 WO-03/04/05 最小只读范围。
- **是否阻断实施**：**是（阻断正式参数/ WO-06）**。

### D-13 文档版本替换/撤回/失效状态与历史可见性、正式来源 pin

- **问题**：版本何时可替换/撤销/失效？旧版本是否对外可见？产品文档解绑/失效怎么展示？未来正式参数如何追溯到精确版本？
- **事实**：DocumentVersion 有 `version_state`、`parse_status`/`qc_status`、`current_parser_run_id`；审核/证据 JSON 无 Formal；旧版本保留是能力基础但对外可见性未定（`models.py`/`service.py` @ `a97fda1`）。
- **推荐选项（A）**：`DocumentVersion` 不可变，新文件=新版本；建议显式状态集并定义可见性：前台默认仅当前有效版本/文档；历史版本/失效版本可后台只读并在响应标明 `is_current=false`/状态；撤回/失效不物理删除，不删除历史 Run/Artifact/Review；正式参数（未来）pin 精确 document_id/version_id/parser_run_id/哈希，不随当前指针变化。具体状态枚举/Document 是否支持撤回需 Owner 确认（结合现有 `version_state` 枚举）。
- **备选 B**：替换/撤回即删除旧版本/旧 Run——破坏追溯/证据/正式来源，且违反不得清理历史证据，不推荐。
- **备选 C**：所有历史版本一律对外公开——可能暴露旧/错误资料或已撤回内容，不推荐。
- **推荐理由**：兼容现有不可变/历史保留能力；平衡透明与隐藏风险；保障正式参数来源可验证。
- **成本/风险**：A 需要明确状态/可见性过滤规则与测试；历史版本 API/UI 范围扩展需合同更新；旧状态数据可能需只读核查。
- **对后续影响**：影响 API-03/04/05 过滤、WO-03/04/06 实现及 UI；与 D-07/D-09 联动。
- **是否阻断实施**：是。

### D-14 资源不存在/越权存在性策略与 v1 错误码集合

- **问题**：新 v1 端点资源不存在/不可见返回 403(b) 还是 404？是否继续 D-28 隐藏存在性？v1 错误码封闭集合/500/503/504/409 语义是否按 07 冻结？
- **事实**：v4 采用 D-28：资源不存在/不可见 403(b) `FORBIDDEN` 无 challenge（`handlers.py` 注释第 20–31 行）；v4 错误码仅 4 个封闭值；v4 500 空 body 未定义（`models.py`/`handlers.py` @ `a97fda1`）。
- **推荐选项（A）**：新 v1 端点统一沿用 D-28（不存在/不可见均 403(b) 无 challenge），路由不存在另用 404；v1 错误 envelope 与 07 错误码集合独立于 v4、经合同冻结；401/403(a) challenge 沿用 v4 风格；500 用通用 `INTERNAL_ERROR` 不外泄细节（与 v4 不动）。
- **备选 B**：资源不存在返回 404、越权返回 403——对调用方更直观但可探测资源存在性；若 Owner 接受该泄露面需全端点一致测试。
- **备选 C**：所有失败返回 403——过度粗糙影响调用方区分认证/参数错误，不推荐。
- **推荐理由**：A 与既有安全决策 D-28 一致，降低枚举风险；错误码独立避免破坏 v4 冻结合同。
- **成本/风险**：A 需要调用方不依赖 404 判断资源；测试需覆盖 403(a)/(b)/401 区分；新错误码需冻结枚举与文档。
- **对后续影响**：阻断 03/07 合同冻结及 WO-03/04 错误处理/UI 状态。
- **是否阻断实施**：是（合同/实现前）。

### D-15 foundation-wt 与 rev1 product-finder 分叉基线策略

- **问题**：后续前台产品查询集成基于 foundation-wt 还是 rev1？何时/如何合并？主工作树未提交修改/未跟踪交付如何保留？
- **事实**：foundation-wt @ `058d4c3`（分支 `feat/...stage2c-product-write`，非干净：`LoginPage.tsx`、`setup-test-db.php` 修改，docs/tests 未跟踪）；rev1 @ `0146cee`（分支 `feat/wo-web-product-query-local-01-rev1`，干净，与 foundation 在 `fd25ab5` 分叉）；rev1 有 Mock product-finder/BFF，foundation 没有（Handoff-01 08；当前工作树/分支状态）。
- **推荐选项（A）**：先冻结 foundation Stage2C 基线（保留未提交修复/未跟踪交付，不清理）；从冻结后的 foundation 新建集成分支，小步移植 rev1 Mock 前台（保留合成标识）并按 WO-03 合同增加 Provider/API；不直接 merge/rebase 两分支。合并/移植与测试作为独立获授权工单。
- **备选 B**：立即 merge rev1 到 foundation 当前工作树——未见提交修改/未跟踪文件冲突与 Stage2C 验收区风险高，不推荐。
- **备选 C**：立刻把 foundation merge 到 rev1——rev1 较早基线，可能覆盖已验收 Admin 变更，不推荐。
- **备选 D**：永久双分支——产品长期漂移/维护成本高，最多作为临时隔离，不推荐。
- **推荐理由**：保护已接受基线、降低回退风险；让前台 Mock 代码逐步替换为真实只读 Provider；避免 git 操作误伤当前工作树。
- **成本/风险**：A 需要人工移植/冲突解决与重跑 UI/接口测试；短期存在两条分支；新分支需独立验收。
- **对后续影响**：阻断 WO-03 前台/后台集成实施基线；影响 WO-07 验收起点。
- **是否阻断实施**：是（集成编码/前台实施）。

### D-16 真实数据启用门禁与合成数据标识/开关策略

- **问题**：何时允许从 Mock/Synthetic 切换到真实 Ds Bit 数据？如何保证合成数据不被标成真实集成？生产启用开关/门禁如何？
- **事实**：Morrishk 真实 Provider 未实现/默认关闭（`DSBIT_PRODUCT_READ_ENABLED` 默认关闭、`PRODUCT_DATA_PROVIDER=mock`，非 mock/开启即 fail-closed）；样本 Admin `data_origin` 含 `SYNTHETIC_TEST_DATA`/`TEST_FIXTURE_UNVERIFIED_PROVENANCE`；样本 formal=0（`ProductServiceFactory.php`、`models.py:DocumentRecord`、样本 `domain_result.json` @ `0146cee`/`a97fda1`）。
- **推荐选项（A）**：默认合成/测试标识原样透出（API/UI 都标 `data_origin`/`synthetic_notice`）；真实 Provider/桥接未完成验收、真实数据源未批准前，生产/预发开关保持关闭并 fail-closed；真实数据启用需独立 Owner 授权与验收（真实 DB/Keycloak/投影就绪、只读最小权限、测试证据）；不得以 Mock 兜底冒充真实，不得为演示创建正式参数或伪文档。
- **备选 B**：直接在现有 Mock 前台接真实接口但保留 Mock 兜底——故障时混淆真实/合成、违反不得冒充，不推荐。
- **备选 C**：提前开启开关用真实数据试跑——未验证真实环境/数据授权/桥接，风险高，不推荐。
- **推荐理由**：符合工单禁止事项与真实状态 disclosure；保证验收证据可信。
- **成本/风险**：A 需要明确环境开关、健康检查、验收清单与切换回滚方案（后续工单）；真实数据可用性依赖 D-03/D-08 等前置。
- **对后续影响**：阻断真实数据启用/WO-07 真实链路验收；不影响合成基线下的合同设计。
- **是否阻断实施**：是（真实集成/生产启用）。

## 3. 更新后的 WO-03～WO-07 依赖与范围（建议；均 `PROPOSED_NOT_APPROVED`，不得自动启动）

> 工单编号/正式名称若已有既定编号由 Owner 确认；以下使用用户既定顺序名称作为计划占位，不冒充已批准工单。

### WO-03 — Morrishk 产品与文档关联读取（建议工单）

- **目标**：在合同冻结后，打通 Morrishk 服务端对 Ds Bit 产品/关联文档/版本的只读访问；实现显式映射与真实（或按批准范围）只读 Provider；不改变本地商业字段/已验收 Stage2C。
- **输入**：D-01、D-02、D-03、D-04、D-05、D-06（API-01～04 范围）、D-07、D-08、D-13（可见性）、D-14、D-15、D-16；本工单 01～08 设计；`WO-MORRISHK-DSBIT-INTEGRATION-CONTRACT-SECURITY-01` 交付；Handoff-01。
- **建议范围**：
  - 受控 `dsbit_admin` → Business API 只读投影（D-03，需独立数据库授权），产出 `product_business_key`/文档/版本白名单字段；
  - Business API v1 API-01～04 实现与合同测试（新 Scope 配置另需 D-08 授权；未授权前不可真调用）；
  - Morrishk 显式映射表（本地 `id ↔ product_business_key`，D-01/D-02）与只读 Provider/BFF；前台/后台产品-文档/版本只读展示（遵守 08 状态/合成标识）；
  - 不包含：解析触发/上传、Run/Artifact/Evidence/Review/Formal 写或展示（API-05/06 留给 WO-04，除非 Owner 调整 D-06）、Provider 真实启用除非 D-16 批准。
- **输出**：迁移/投影实现（若授权）、API 实现与合同测试、映射维护/只读接口、Morrishk 前后台只读接入（不破坏 Stage2C）、只读回归/安全测试证据、更新后的验收记录。
- **依赖/阻断**：依赖 D-01～08、D-13～16 明确；依赖独立授权数据库变更/OAuth 配置/源码修改；本工单不接受以 Mock 兜底或直接连库替代。

### WO-04 — Ds Bit PDF 解析流水线受控编排

- **目标**：在 WO-03 关联/投影基线上，定义并受控实现文档登记、解析触发、运行状态、六类产物追溯的只读/受控编排能力（写操作/解析触发须独立 Owner 授权；不得自动扩展）。
- **输入**：WO-03 输出；D-03、D-04、D-05、D-06（API-05/06 与历史 Run 列表是否补充）、D-07/D-08/D-09/D-13/D-14/D-16；05 六类产物合同、07 错误/缓存/一致性、06 状态机（Parser Run/QC/Artifact）。
- **建议范围**：
  - 设计/实现 API-05 `GET /parser-runs/{id}` 与 API-06 `GET /parser-runs/{id}/artifacts`（元数据，`verify` 可选，不开放内容）；按 D-06 决定历史 Run 列表是否补充合同；
  - 受控文档登记与解析触发的编排接口/权限（R1/R2 `parser.run.start`；是否允许 Morrishk 触发需 Owner 单独决定，不能默认纳入）；
  - 解析状态轮询/失败语义、六类产物元数据/`NOT_PRODUCED`/完整性校验，保留 QC warnings；
  - 不开放 Artifact Content/Evidence/Review/Formal 发布；不自动生成正式参数；不删除历史证据。
- **输出**：解析编排/状态合同与实现（按授权范围）、API-05/06 实现与测试、六类产物验证证据、保留 `PASS_WITH_WARNINGS`、`DERIVED_PDF NOT_PRODUCED`、formal=0 的回归；前后台相关只读展示。
- **依赖/阻断**：依赖 WO-03 完成/合同冻结、D-06/D-09/D-14、独立授权写/编排/部署；解析触发若未授权则仅实现只读状态/产物，不伪造触发能力。

### WO-05 — Candidate / Evidence / QC 追溯

- **目标**：在解析运行与产物基础上，提供 Candidate/Evidence/QC 的可追溯只读/审核支撑能力；确保 Candidate/Evidence/QC 状态与 Formal 边界清晰；不自动发布。
- **输入**：WO-04 输出；D-10（Evidence 是否/何时开放，首期可保持不开放）、D-11（Candidate 对外字段/Scope）、D-09（QC 详细报告/内容边界）、D-12（Formal 边界，防止误把 QC/Evidence 当 Formal）、06 状态机、05/07 合同。
- **建议范围**：
  - 如 Owner 批准：设计并实现 Candidate 摘要/Evidence 追溯/QC 详情的受控只读接口与 Scope（分别最小化、审计、脱敏；`evidence.read` 独立仅按 D-10 授权）；
  - 明确 Candidate（raw/quarantined）与 Evidence 关联模型；保持 Evidence 缺失/校验错误语义、QC warnings 原样；
  - Review 读取若 D-11 批准可纳入只读摘要，但其写入与非目标分离；正式参数不在此阶段自动发布；如业务需要 Formal 模型则走 WO-06/D-12。
- **输出**：按批准范围的最小追溯 API/模型/权限/测试证据；如果 D-10/D-11 选择不开放，则输出“保持不开放”的边界记录与内部 Admin-only 核对证据，不强行建设。
- **依赖/阻断**：依赖 WO-04；D-10/D-11 不批准则范围收缩为 QC 摘要/内部验证，不阻断 WO-04 主路径；不开放 Evidence 不构成失败。

### WO-06 — Review 与正式参数发布（独立高风险阶段）

- **目标**：设计并（仅在独立 Owner 批准后）实现人工审核记录与正式参数的独立模型、发布/撤回/版本治理和只读接口；**不得自动发布**。
- **输入**：WO-05 输出；D-11（Review 对外摘要）、D-12（Formal 模型/发布主体/审批/版本/撤回/权限）、D-13（版本/来源 pin）、D-09/D-10（内容/Evidence 边界）、06 状态机、03/04/07 合同。
- **建议范围**：
  - Formal Parameter 独立 schema/模型/迁移（独立授权）、append-only 版本/替代/撤回；
  - R3 审核记录与 R4/独立发布权限分离；Owner/业务审批规则按 D-12；发布必须显式 R4 动作+审计+来源版本/Run/Artifact 哈希/Review 引用；`auto_published` 永不 true；
  - 对外只读 Formal API（`product.formal.read` 候选，仅当前已发布；未授权不开放）；不返回 Candidate/Evidence 原数据；保持当前 0 正式参数直到首次合法发布；
  - 不自动把现有 3 个 quarantined 参数或 16 raw candidates 发布为正式参数。
- **输出**：经 Owner 授权的正式模型/迁移/API/权限/审计/测试/验收证据（如暂不授权，则仅设计/决策草案，状态保持 PROPOSED/BLOCKED）。
- **依赖/阻断**：依赖 WO-05、D-12（**强阻断**）、D-11/D-13；任何正式发布/数据库变更均需独立明确授权；未获授权不得实施或创建任何正式参数数据。

### WO-07 — 端到端验收

- **目标**：从 PDF 输入（按授权/来源）到 Morrishk 前后台只读展示，验证真实链路/状态边界/错误语义/安全，区分合成与真实数据。
- **输入**：WO-03～WO-06 经批准/完成的交付；D-15（统一基线）、D-16（真实数据启用门禁）、D-08（真实 OAuth Client）、各合同冻结版本；06 状态机与 07 错误/缓存测试基线。
- **建议范围与验收**：
  - 基于选定基线，覆盖：产品-文档-版本关联读取、解析状态/QC 摘要（含 `PASS_WITH_WARNINGS`）、六类产物元数据（`NOT_PRODUCED` 合法/完整性状态）、错误态（403/401/503/504/409 等）、权限 Scope 最小化、无路径泄漏、无直连 DB/文件、无 Mock 冒充；
  - 若 Formal 已获授权发布：验证 R3/R4 分离、显式发布/撤回/版本追溯、`auto_published=false`、正式 API 只返回已发布；若未授权则验证正式参数保持 0 且无自动发布；
  - 明确记录数据来源（合成或真实）与范围披露；不把样本 23/23 或本地合成数据等同生产真实数据；验收证据与 Hash/提交可复核。
- **输出**：端到端验收报告、测试/审计证据、披露清单、遗留缺陷/未授权项；不自动扩大 Stage2C/Handoff-01 已冻结基线授权。
- **依赖/阻断**：依赖 WO-03～WO-06 各自授权与完成；任何前置阻断（D-12/真实数据授权等）未满足时，相应阶段验收标 `BLOCKED/DEFERRED`，不得以 Mock 代替声称通过。

## 4. 依赖关系与阶段门禁（更新版）

```text
WO-02 设计（本工单，DELIVERED_PENDING_OWNER_REVIEW）
  │ Owner 审议/批准决策 D-01..D-16（按影响分批）
  ├─> WO-03 Morrishk 产品/文档关联只读
  │     所需：D-01..D-08,D-13..D-16；API-01..04；受控桥接；映射；只读 Provider/UI
  │     独立门禁：数据库/源码/OAuth 变更授权；合同冻结（API-01..04）
  ├─> WO-04 Ds Bit PDF 解析流水线受控编排
  │     依赖：WO-03；D-06,D-09,D-14（+D-13/D-16）；API-05/06；若触发解析需额外授权
  ├─> WO-05 Candidate/Evidence/QC 追溯
  │     依赖：WO-04；D-10/D-11（未批准则保持不开放/仅 QC 摘要）
  ├─> WO-06 Review 与正式参数发布
  │     依赖：WO-05；**D-12 强阻断**；D-11/D-13；独立数据库/权限/发布授权
  └─> WO-07 端到端验收
        依赖：WO-03..06 已批准完成；D-15/D-16；真实环境/数据启用另授权
```

**门禁规则**：

- 本工单完成不自动批准 WO-03～WO-07；每个后续工单须独立 Owner 授权、合同冻结与实施批准。
- WO-03 不自动包含 WO-04 解析触发/产物内容；WO-04 不自动包含 WO-05 Evidence 开放；WO-05 不自动包含 WO-06 正式发布；WO-06 不能绕过 D-12 或自动发布。
- 任何阶段发现需修改数据库/Keycloak/Scope/生产配置或真实数据启用，均须停止并回 Owner 另行授权；不得以“设计需要”为由自行执行。

## 5. 未解决阻断项汇总（`BLOCKED`）

1. **无 Formal Parameter 模型/表/API** → WO-06/正式参数展示 `BLOCKED`（需独立模型与 D-12）。
2. **无 `dsbit_admin` → Business API 桥接** → 真实产品/文档/版本/解析/产物读取 `BLOCKED`（需 D-03 与独立数据库/实施授权）。
3. **无 `product_business_key` 冻结生成规则** → 产品稳定关联 `BLOCKED`（需 D-02）。
4. **无 Document ID 生成/迁移方案** → 文档稳定关联 `BLOCKED`（需 D-04）。
5. **无新 Scope/Client/真实 OAuth 配置授权** → 真实调用 `BLOCKED`（需 D-07/D-08 与 Keycloak 授权；`NOT_GRANTED`）。
6. **无 foundation-wt ↔ rev1 统一基线决策** → 前台集成实施 `BLOCKED`（需 D-15；本工单不合并）。
7. **真实 Provider 未实现/开关关闭** → 真实集成展示 `BLOCKED`（需 D-16/后续工单；当前 Mock/Synthetic 不得冒充）。
8. **运行态未验证**：真实 DB schema/数据、Keycloak 配置、生产缓存/网关/投影状态 `NOT_VERIFIED`；本设计仅基于固定源码/样本/Handoff-01，不能据此声称生产真实链路已通。

## 6. 参考证据索引

- Handoff-01 审核包及 `OWNER_ACCEPTANCE_RECORD.md`（本地 `E:\workspace\.scratch\wo-morrishk-dsbit-integration-handoff-01-delivery\`）@ 审核提交 `2cda0c6f7b4307488c0cc4e486e29b5881f19694`；Owner `OWNER_ACCEPTED_WITH_DISCLOSURE`
- Ds Bit `admin/src/dsbit_admin/{models.py,service.py,permissions.py,postgres_store.py,app.py}`、`admin/migrations/0002...sql`、`0003...sql`、`src/icpdf/api/{models.py,handlers.py,auth.py,jwt_verifier.py,postgres_repository.py}`、`src/icpdf/api/migrations/001_product_read_schema.sql` @ `a97fda181a38a502976a3ec544e56c78bbaff1d2`
- Morrishk foundation `models/SnsiiProduct.php`、`admin/src/api/products.ts`、`controllers/admin/ProductController.php` @ `058d4c3111a7a7820ddec56d02197d5f1cdfab78`；rev1 `service/products/*`、`service/dsbit/*`、`controllers/api/v1/*`、`frontend/src/lib/api/*` @ `0146cee49adb88cf6cff203b5e8629358ea079a5`
- Parser Stage B-1 @ `55852f126d50971c67c42f0c2613ae585217adfd`；样本 `ar-20261228T065201-18149555`
- 本工单 `01`～`08` 设计文件（同目录）

> 本文件不替 Owner 作出任何决策；所有决策请 Owner 逐项确认后，按独立工单/授权推进。未经 Owner 另行授权，不得开始 WO-03、WO-04、WO-05、WO-06 或 WO-07 的实施，不得修改源码、数据库、OAuth/Keycloak/Scope/ACL，不得上传/解析 PDF、创建正式参数数据或执行 Push/部署。