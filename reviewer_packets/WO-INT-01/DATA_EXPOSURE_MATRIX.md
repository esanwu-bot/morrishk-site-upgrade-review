# DATA_EXPOSURE_MATRIX — 产品、Document、Evidence、Artifact 外部暴露边界

| 字段 | 内容 |
|---|---|
| 文档性质 | `PROPOSED` 数据暴露决策材料 + 现行 v4 字段事实；不授权新增任何字段或接口 |
| 现行可对外读取面 | 仅 `GET /product/read/{document_id}` 的 8 个字段（`VERIFIED` 实现 + v4 冻结） |
| 默认原则 | 最小必要暴露、默认拒绝；内部实现信息/凭据/路径/Evidence/Formal Parameter 未经明确批准不得对外 |

## 1. 产品读取 8 字段逐字段暴露矩阵（D-INT-03）

> 说明：`展示/持久化` 推荐指 Morrishk 作为受权业务调用方在合同内使用；**不等于允许向公众/匿名页面公开，也不授权无限期留存**。对外字段已由 v4 冻结，本表建议 Owner 将其固化为长期边界。

| 字段 | 类型 | 必填/存在性 | Null 语义 | 来源实体（当前实现） | 敏感级别（建议） | Morrishk 展示 | Morrishk 持久化 | 缺失 vs 未知 | 依据/标签 |
|---|---|---|---|---|---|---|---|---|---|
| `uid` | `string \| null` | 必须出现 | 仅在 `brand_status=CONFIRMED` 且 `mpn_status=CONFIRMED` 时可非 null；否则必须 null | `product_identities.product_uid`（join `product_documents`）或 pending 分支 `NULL` | 中（内部产品标识，受控业务标识；不得作授权凭据或公开枚举键） | 允许在合同内业务界面展示 | 允许在受控业务缓存/数据库内持久化作为不透明标识；不得当唯一寻址键/授权依据；保留期后续政策决定 | 字段缺失非法（模型拒绝）；未完全确认时“未知/不可用”以 `null` 表示，禁止用空串/占位符/自造值 | `VERIFIED` 现行模型；使用建议 `PROPOSED` |
| `pbk1` | `string \| null` | 必须出现 | 同 `uid`：仅两个状态均 `CONFIRMED` 时可非 null，否则必须 null | `product_identities.pbk1` 或 pending 分支 `NULL` | 中（候选业务主键字段；未冻结的外部寻址依赖须另决） | 允许合同内展示（非 null 时） | 允许业务缓存/持久化（非 null 时）作为不透明标识；不得在 null 时推断/补全；不用于授权 | 缺失非法；未确认时 null，不推断 | `VERIFIED` 现行；使用建议 `PROPOSED` |
| `brand` | `string` | 必须出现 | 不适用 null | `product_identities.brand_norm` 或 `pending_product_records.brand` | 低（公开产品属性） | 允许展示 | 允许业务缓存/持久化 | 缺失非法；不得以空串代替未知（如未来需表示未知须契约变更） | `VERIFIED` 现行 |
| `mpn` | `string` | 必须出现 | 不适用 null | `product_identities.mpn_norm` 或 `pending_product_records.mpn` | 低（产品型号属性） | 允许展示 | 允许业务缓存/持久化 | 同上 | `VERIFIED` 现行 |
| `identity_status` | object（两个枚举字段） | 必须出现 | 不适用 null | row 的 `brand_status`、`mpn_status` | 低（身份可信度状态） | 允许展示；必须按两个独立维度展示，不得合并成单一“已确认/未确认”掩盖差异 | 允许持久化；必须保持二维结构 | 缺失非法；枚举仅允许已批准值，不得自造第三态 | `VERIFIED` 现行 |
| `identity_status.brand_status` | `CONFIRMED` \| `PENDING_BRAND` | 必须出现 | 不适用 null | `brand_status` | 低 | 允许展示 | 允许持久化 | 同上 | `VERIFIED` |
| `identity_status.mpn_status` | `CONFIRMED` \| `PENDING` | 必须出现 | 不适用 null | `mpn_status` | 低 | 允许展示 | 允许持久化 | 同上 | `VERIFIED` |
| `document_id` | `string` | 必须出现 | 不适用 null | `product_documents.document_id` 或 `pending_product_records.source_document_id` | 中（已批准外部资源标识；非内部 DB PK，不可作认证凭据） | 允许展示（资源引用） | 允许持久化作为资源引用；不得当作访问授权 | 缺失非法；未知不可用不得靠自造 ID | `VERIFIED` 现行 |
| `document_version` | `string \| null` | 必须出现，不得省略 | `null` = 没有可靠版本依据（不可用/未知），不得省略、不得填 `""` 或编造版本 | `product_documents.document_version` 或 `pending_product_records.document_version` | 低-中（文档版本/来源） | 允许展示；null 时显示“版本不可用”，不得隐藏字段或推造 | 允许持久化；持久化须保留 null 语义，不得把 null 转成 `"unknown"` 字符串冒充已知版本 | 字段缺失非法；“未知/无可靠版本依据”唯一表示为 null；不得推断为最新版/首版 | `VERIFIED` 现行；显示建议 `PROPOSED` |
| `normalizer_version` | `string` | 必须出现 | 不适用 null | `product_documents.normalizer_version` 或 `pending_product_records.normalizer_version` | 低（来源规范化版本标识） | 允许展示（来源说明/调试） | 允许持久化用于追溯 | 缺失非法 | `VERIFIED` 现行 |

### 1.1 现行禁止/排除字段

| 类别 | 字段/内容 | 当前状态 | 建议 |
|---|---|---|---|
| 生命周期状态 | `lifecycle_status` | 不在 v4 响应；模型禁止擅自加 | 维持排除；如引入须新权威枚举 + 契约变更 |
| Evidence | Evidence ID、引用、短原文、解析文本、页面/坐标、screenshot 引用 | 不在 v4 响应；无外部 Evidence 接口 | 默认禁止；见 §2 |
| Artifact | Artifact ID、类型、存储路径、文件名、哈希、登记状态、`DERIVED_PDF` 等 | 不在 v4 响应 | 禁止对外；Admin 内部接口不向 Morrishk 开放 |
| Formal Parameter | 参数 ID/名称/值/单位/条件/验证状态/来源候选等 | 不在 v4 响应；无 Formal Parameter 对外 API/表 | 禁止对外，直到另行契约与授权 |
| 内部实现 | 数据库主键、SQL、schema/表名、连接信息、绝对存储路径、内部文件名、异常堆栈、Token/Secret/密钥 | 当前模型/错误边界不对外返回 | 永久禁止（除非 Owner 明确安全评审另批，且不应包含凭据/路径） |
| Document 内部元数据 | 独立 Document 元数据接口/额外字段（如内部 ID、文件哈希、来源路径） | 当前不存在 | 本期不新增（D-INT-02 推荐） |

### 1.2 缺失数据与未知数据的区分（建议固化）

| 情形 | 表达 | 示例 |
|---|---|---|
| 必需字段缺失 | 非法：模型/契约拒绝；不得返回 200 | 响应缺少 `brand`、`document_id` 或 `normalizer_version` → 输出边界失败 → 500（不返回半成品） |
| 已知未知/无可靠依据 | 仅使用已批准 null 语义：`uid`/`pbk1` 未完全确认时 null；`document_version` 无可靠依据时 null | `{"document_version": null, ...}` 必须保留字段 |
| 空字符串/占位符 | 不得用于表达未知/未确认；不得用 `"unknown"`/`"-"`/`"N/A"` 冒充缺失值 | — |
| 调用方自行推断 | 禁止：不得根据 brand/mpn 相似、历史缓存、Mock、默认值推断 uid/pbk1/document_version/identity_status | — |

## 2. D-INT-04：Evidence 读取边界

### 2.1 选项对比

| 选项 | 做法 | 本期是否可实施 | 安全/契约影响 | 推荐 |
|---|---|---|---|---|
| **A（推荐）** | 本期只开放 `product.read` v4，不开放任何 Evidence 外部读取，也不在 product.read 响应中返回 Evidence 摘要 | 是（保持现状） | 最小暴露面；无新增 scope/端点/契约变更；与 T3/Stage B-1 冻结基线不冲突 | **推荐** |
| B | 单独设计 Evidence 读取接口，但本期不授权实施 | 设计可提案，实施 `NOT_AUTHORIZED` | 需要新 endpoint、独立 scope、字段/状态/关联/权限冻结及负面测试；扩大评审与实现面 | 备选（未来另行工单） |
| C | 在 product.read 响应中提供有限 Evidence 摘要，不提供原始 Evidence 内容 | 本期 `NOT_AUTHORIZED` | 会改变已冻结的 v4 200 字段集合（8 字段），需新契约版本/正式变更；可能把 Evidence 元数据与 Product 权限捆绑 | 不推荐本期；仅未来经 Owner 明确批准后评估 |

### 2.2 推荐 A 下的边界定义（全部为强制边界，`PROPOSED` 待 Owner 确认）

| 问题 | 推荐定义 |
|---|---|
| Evidence 的外部可见字段 | **无**。本期没有任何 Evidence 外部字段；product.read 8 字段保持原样。未来若选 B/C，必须先列出经 Owner 批准的字段白名单并冻结；在此之前不得以“候选摘要”“调试字段”“附加字段”等形式外泄 |
| Evidence 与 Candidate / Document / Artifact 的关联方式 | 仅在 Ds Bit 内部由解析/审核数据模型关联（如 T3 中候选、证据、Artifact 在 Admin 内部管理与审核）；对外不暴露内部候选/评审/Artifact 标识或数据库主键。若未来开放 Evidence，仅允许以不透明 Evidence 引用 ID 与其所属已批准 `document_id` 关联，不得暴露内部 Artifact 存储路径、候选内部状态或审查记录 |
| Evidence 状态与来源可信度的表达 | 当前无外部状态/可信度枚举，不得对外输出。T3 的内部状态（如候选、隔离、审核记录、`auto_published=false`、Formal Parameter 数为 0）属 Admin/前台内部数据，不是外部 Business API 状态；未来如需表达，必须另行定义并冻结面向调用方的有限枚举与来源说明，不得把“无状态字段”推断为“已审核/可信” |
| 是否允许读取原始文件 | **允许？否。禁止**：原始 PDF、图片/截图、附件二进制、对象存储文件一律不得通过本期 API 提供；未来即使 B/C 也须另行明确且默认禁止，除非 Owner 安全评审批准专门受控下载机制（本工单不提出） |
| 是否允许读取解析文本 | **禁止**：完整解析文本、表格文本、页面全文、`raw_text` 等不得对外返回；候选 v1 提及的“证据引用与短原文”仅为 `CANDIDATE_NOT_FROZEN` 设计，不是现行授权；未来若引入“短原文”须单独最小化字段、长度、脱敏与权限评审 |
| 是否允许读取内部审查备注 | **禁止**：Reviewer/Owner 审核意见、审查记录、人工备注、ArtifactReviewRecord、失败/隔离原因原文均不得对外；不得通过错误消息或日志接口暴露 |
| 权限是否与 `product.read` 完全隔离 | **必须隔离**：即使未来同时授予 `product.read` 和 Evidence 读取 scope，也必须可分别授予/撤销；仅持 `product.read` 不得读取 Evidence；仅持 Evidence scope（若未来存在）不得自动读取 Product 其他字段；没有“双 scope 合并后互相继承”的隐式规则，除非 Owner 另行明确双 scope 端点语义并冻结 |
| Evidence 与 Formal Parameter 关系 | Evidence 不等于 Formal Parameter；即使内部存在候选参数/证据关联，任何候选参数、未发布参数、正式参数数值都不得经由证据或产品接口对外；当前 T3 阶段无 Formal Parameter 表/模型/API，`formal_parameter_count=0`（前序 T3 验收事实；本轮未重跑 T3，标 `REPORTED_NOT_INDEPENDENTLY_VERIFIED` 的运行时数据，但 Admin 内部界面的边界属既定事实） |

### 2.3 未来 B/C 的最小候选设计（不批准、不实现，仅供决策参考）

若 Owner 未来选择 B 或 C，建议至少满足：

1. 先完成独立契约文档与字段白名单：候选 v1 的 `GET /products/{product_business_key}/evidence` 与 `product.evidence.read` 仅作为未冻结候选；`evidence_id`、`evidence_type`、短原文等字段需逐项说明来源、长度限制、脱敏规则、可信度/状态语义及可否持久化；
2. 推荐字段意向（全部 `PROPOSED`，非冻结）：仅不透明 `evidence_id`、`document_id`、经批准的 `evidence_type` 枚举、必要的可展示短原文（严格长度限制、非完整解析文本、非二进制/页面截图）；不含文件路径、原始 PDF、全文、审查备注、内部 DB 主键；
3. 关联：Evidence 引用必须属于请求上下文允许的产品/文档范围；不得凭 `evidence_id` 任意枚举跨产品/未发布证据；
4. 权限：独立 scope（建议名称 `evidence.read`，见 `SCOPE_ENDPOINT_MATRIX.md`），独立端点，独立负面测试、审计与错误语义；不回退 Mock；
5. 状态/可信度：若保留字段，必须使用经批准的有限枚举，不暴露内部 Artifact Review 细粒度状态；不得以状态缺失暗示可信；
6. 本工单明确：上述任何一条都不构成当前授权；在 Owner 明确批准前不得开放任何 Evidence 外部读取能力。

## 3. 数据暴露建议摘要

| 数据域 | 当前对外 | 推荐本期 | 理由 |
|---|---|---|---|
| Product v4 8 字段 | 可读（本地隔离实现） | 维持原样、严格 null/枚举/边界 | 已冻结且最小 |
| Document 元数据 | 仅随 product.read 提供 `document_id`/`document_version` | 不新增独立接口/字段 | 避免扩大暴露面 |
| Evidence | 完全不可读 | 推荐 D-INT-04 A：保持不可读、无摘要 | 独立权限与最小暴露；候选/内部证据均不外泄 |
| Candidate / Artifact Review | 不可读 | 禁止作为 Morrishk 集成接口 | Admin 内部数据 |
| Formal Parameter | 不可读（且当前无正式对外模型） | 禁止对外，直到另行契约与授权 | 防止候选参数被误当正式数据发布 |
| 内部路径/凭据/内部标识 | 不可读 | 永久禁止 | 安全底线 |
| Morrishk 持久化 | 仅合同内已允许字段 | 仅限非敏感/受控字段；未知不得本地推断；保留期限另定 | 防止把业务缓存变成伪主数据来源 |