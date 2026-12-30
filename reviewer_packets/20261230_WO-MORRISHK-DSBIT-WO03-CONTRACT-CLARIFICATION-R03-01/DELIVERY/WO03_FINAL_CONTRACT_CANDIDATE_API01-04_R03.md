# WO-03 Final Contract Candidate — API-01～04（R03）

| 字段 | 内容 |
|---|---|
| 文件 | `WO03_FINAL_CONTRACT_CANDIDATE_API01-04_R03.md` |
| 文档状态 | **FINAL_CONTRACT_CANDIDATE_FOR_OWNER_REVIEW / NOT_FROZEN** |
| 关联工单 | `WO-MORRISHK-DSBIT-INTEGRATION-CONTRACT-SECURITY-01`（WO-02）后续：`WO-03` 合同冻结准备 |
| 日期 | 2026-12-30 |
| API v1 合同冻结 | **`NOT_GRANTED`**（本文件是供审核的最终合同候选，不是冻结合同） |
| WO-03 实施 | **`PROPOSED_NOT_APPROVED`**（不得据本文件启动编码/数据库/Keycloak 变更） |
| 数据库投影及迁移 | `NOT_GRANTED` |
| OAuth / Keycloak / Scope / ACL 配置 | `NOT_GRANTED` |
| 源码修改、生产写入、部署、业务源仓库远程 Push | `NOT_GRANTED` |
| 替代关系 | 在 R02 提交 `c577478ac4a00edde30fbe6bb45e323029385a1f` 的 `WO03_FINAL_CONTRACT_CANDIDATE_API01-04.md` 基础上，仅按 F-03/F-04 做窄范围澄清；旧提交字节保持不变 |

## 0. 本轮修订摘要

1. 正式纳入 D-02 最终格式：`product_business_key` 固定为 `prd_` + 26 位大写 Crockford Base32，编码 128-bit 密码学安全随机值。
2. 正式纳入 D-13 版本模型：版本不可变、替换创建新版本、历史保留、前台默认当前有效版本、Admin BFF 只读历史、撤回/失效不自动提升旧版本、`ARCHIVED` 独立归档属性、未来正式来源精确 pin。
3. 正式纳入 D-14 错误合同：资源不存在与对象级不可见统一 403(b) `FORBIDDEN`（无 challenge），Scope 不足 403(a) `FORBIDDEN`（附 challenge）；原 D-14 暂定占位已废止。
4. 落实 F-01：WO-03 API-01～04 不暴露 Parser Run ID 或解析/QC 摘要字段；从 API-03/04 移除 `current_parser_run_id`、`parse_status`、`qc_status`。
5. 落实 F-02：API-04 移除 `file_sha256`；该哈希保留为 Ds Bit 内部完整性锚点，不通过 WO-03 对外响应提供。
6. 更新权限模型、版本查询边界、错误码表、验收测试矩阵和合同冻结前检查清单。
7. **R03/F-03**：强化 `include_history` 调用方隔离：Admin BFF 必须使用独立、可识别的服务端 Client 身份；前台 BFF 不得复用该身份；权限只能基于签名验证后的 Token 身份 + 服务端 allowlist 判定；共用 Client 身份时不得保留当前历史授权规则，须先重新设计授权边界。
8. **R03/F-04**：补充 128-bit Crockford Base32 规范编码细节：无符号整数、MSB-first、26 位固定宽度、高位补 2 个零到 130 bit，首字符只能为 `0`～`7`（`^prd_[0-7][0-9A-HJKMNP-TV-Z]{25}$`）；拒绝小写/别名/省略前导零/超出 128-bit 的字符串。

## 1. Owner 决策与澄清基线

### 1.1 `OWNER_DECIDED` 决策（2026-12-30）

| 决策 | 最终内容摘要 | 对本合同的要求 |
|---|---|---|
| D-01 | 分层数据所有权；显式映射；不自动覆盖、不双向同步 | API-01/02 只返回 Ds Bit 规范产品字段；不返回 Morrishk 价格/库存/分类/本地 Description；Description 按 C-01 移除 |
| D-02 | `product_business_key` 固定 `prd_` + 26 位大写 Crockford Base32；128-bit CSPRNG；Ds Bit Admin 生成；永久不变；不从 MPN/PartNumber/内部 ID 派生；历史受控可审计回填；与 v4 `uid/pbk1` 分离 | 路径/响应按固定格式声明；按 F-04 使用规范编码（无符号 128-bit 整数 → 26 位 MSB-first、高位补 2 个零、首字符 `0`～`7`）；格式错误按参数错误处理；不解析业务语义；不暴露内部 `PRD-...` |
| D-03 | Ds Bit 内部受控只读投影（架构原则）；白名单、数据版本/刷新/一致性/审计；保留 v4 隔离；Morrishk 不直连 DB/不复制凭据；具体技术实现留给实施设计 | 本合同只定义输出/安全/一致性要求；不指定独立 Schema/物化投影/服务层查询 |
| D-04 | Ds Bit Admin 生成新 Document ID（不可变 opaque）；历史 ID 保留；Version ID 沿用 Admin；`document_version` 仅显示标签；Parser 内部 ID 不对外 | `document_id`/`version_id` 为 opaque string；`document_version` 不是主键；Parser 内部 ID 不进入 WO-03 响应 |
| D-05 | Ds Bit Admin 独占 link/unlink；每产品最多一个有效 PRIMARY；可多个 SUPPORTING；同文档可多产品引用但每次审计；Morrishk 只读；unlink 保留审计 | API-03 排序 PRIMARY 优先；不提供 link/unlink；历史多 PRIMARY 数据须另核查处理 |
| D-06 | WO-03 API-01～04；WO-04 API-05～06 + 历史 Run 列表；首期无上传/解析触发/内容/Evidence/Formal | 本合同仅覆盖 API-01～04；不定义 Parser Run 摘要、历史 Run 列表、Artifact 元数据 |
| D-07 | 保留 v4 `product.read`；新增 `product.catalog.read`/`product.document.read`/`product.artifact.read`；首期不授权 `evidence.read`/Artifact Content/Candidate/Review/Formal；Document Version 继承 Document | API-01/02 使用 `product.catalog.read`；API-03/04 使用 `product.document.read`；v4 `product.read` 不得用于 v1 端点；精确匹配无通配 |
| D-08 | 按环境和实际 BFF 调用用途隔离 OAuth Client；浏览器不持 Secret；不共享其他系统 Client；Secret 服务端管理/轮换；TTL 建议 ≤300 秒；沿用 Q10d | BFF 服务端 Bearer JWT；`client_secret_basic` 仅用于 token endpoint；历史视图调用方用途按 Client 身份校验；Keycloak 配置另需授权 |
| D-13 | 版本不可变；替换创建新版本；历史保留；前台默认当前有效版本；Admin BFF 可只读历史；撤回/失效不自动提升旧版本；正式来源 pin；`ARCHIVED` 独立属性 | 本文件 §4 版本模型、API-03/04 响应与查询规则；测试矩阵 §11 |
| D-14 | 资源不存在/对象级不可见 403(b) `FORBIDDEN` 无 challenge；Scope 不足 403(a) 带 challenge；首期错误合同 | 本文件 §6.3 错误码表；全端点一致；内部审计/测试区分 403(a)/403(b) |

### 1.2 合同澄清

- **C-01（Description）**：API-01/02 移除通用 `description`；保留 Ds Bit `product_label` 及规范身份字段；Morrishk 本地 `Description` 独立管理；未来如返回 Ds Bit 描述，使用 `dsbit_description` 或等价带来源字段并经评审。
- **C-02（QC warnings）**：原始 QC 文件原样保留、哈希可追溯、不改写/不截断；Business API 对外摘要仅返回批准的 `code`、`warning_count` 和安全展示信息。按 F-01，**C-02 的对外摘要结构仅适用于未来 WO-04 API-05，不属于 WO-03 API-01～04**。
- **F-01**：WO-03 API-01～04 不提前暴露 Parser Run ID 或 Run 摘要字段；移除 `current_parser_run_id`、`parse_status`、`qc_status`。
- **F-02**：API-04 移除 `file_sha256`；哈希保留在 Ds Bit 内部追溯与未来正式来源 pin 记录中。
- **F-03**：`include_history=true` 仅 Admin BFF 服务端 Client 身份可用；该身份必须独立、可识别，前台 BFF 不得复用；服务端只依据签名验证后的 Token 身份 + 服务端 allowlist 判定，不接受请求参数、浏览器角色或自报调用方名称；共用 Client 身份时须先重新设计授权边界，不得保留当前历史授权规则。
- **F-04**：128-bit Crockford Base32 规范编码规则：随机值解释为无符号整数，26 位固定宽度、MSB-first、高位补 2 个零（130 bit），首字符仅 `0`～`7`；小写、Crockford 别名、省略前导零及超出 128-bit 范围的字符串均非法。
- 详见同包 `WO03_CONTRACT_CLARIFICATION_R03.md`；R02 及更早基线文件保存在 `c577478...` 提交中。

## 2. WO-03 输入基线与范围

### 2.1 固定基线

| 对象 | 基线 |
|---|---|
| WO-02 设计交付 | 审核分支 `review/20261230-wo-morrishk-dsbit-integration-contract-security-01`，提交 `522ea06f90c1decd580450058cfcbc8bd85f4bd3`；`OWNER_ACCEPTED_WITH_DISCLOSURE` / `PASS_WITH_DISCLOSURE` |
| WO-03 合同准备审核包 | 审核分支 `review/20261230-wo-morrishk-dsbit-wo03-contract-prep-01`，提交 `4b1d80a49f2b0120a50da85ac92b41d81d87df1d`；`PASS_WITH_DISCLOSURE`；合同冻结条件未满足 |
| D-01～D-08、D-02 格式、D-13、D-14 | `OWNER_DECIDED`（2026-12-30） |
| Ds Bit Admin/API | `E:\workspace\.scratch\dsbit-admin-03-dev` @ `a97fda181a38a502976a3ec544e56c78bbaff1d2`（clean，未改动） |
| Parser Stage B-1 | `E:\workspace\icpdf-extractor-stage-b1` @ `55852f126d50971c67c42f0c2613ae585217adfd`（clean，未改动） |
| Morrishk foundation | `E:\workspace\独立站\morrishk-site-foundation-wt` @ `058d4c3111a7a7820ddec56d02197d5f1cdfab78`（既有未提交/未跟踪项保留未动） |
| Morrishk rev1 | `E:\workspace\.scratch\morrishk-site-wo-product-query-rev1` @ `0146cee49adb88cf6cff203b5e8629358ea0795`（clean；与 foundation 分叉于 `fd25ab5`；未合并） |

### 2.2 已核验现状约束（不可假设已实现）

- Business API 当前仅有 v4 `GET /product/read/{document_id}`（`product.read`）；API-01～04 均为**新增合同候选，尚未实现**（`NOT_IMPLEMENTED`）。
- `dsbit_admin` 与 `product_read` 无数据桥接；D-03 只确认受控只读投影架构原则，投影实现和数据库变更未授权（`NOT_GRANTED`）。
- `product_business_key` 当前为 `NULL/UNFROZEN_NOT_GENERATED`；历史产品回填流程尚未设计/实施（`NOT_STARTED`）。
- Morrishk 真实 `DsBitProductProvider` 未实现；`DisabledDsBitProductProvider` 调用即抛异常、零 I/O；`PRODUCT_DATA_PROVIDER` 默认 `mock`、`DSBIT_PRODUCT_READ_ENABLED` 默认关闭、fail-closed，不自动回退 Mock（`VERIFIED_FACT` @ `0146cee`）。
- Morrishk 本地 `PartNumber`、`PdfId`、`hasPdf` 不得作为 Ds Bit 身份或文档关联键；真实关联需显式映射（D-01/D-02）。
- `product_documents` 存在 `PRIMARY/SUPPORTING`、`linked_by/reason/linked_at`，但“每产品最多一个 active PRIMARY”仍需 WO-03 实施时加约束/校验（D-05；当前无对外证明已有严格唯一约束）。
- 正式参数当前为 0；无 Formal Parameter 模型/表/API；WO-03 不触碰正式参数。
- 运行态真实 DB/Keycloak/生产环境未连接核验（`NOT_VERIFIED`）。

### 2.3 WO-03 目标与非目标

**目标（合同范围）**：在合同冻结与独立实施授权后，建立 Morrishk 经服务端 BFF 只读获取 Ds Bit 产品列表/详情、产品关联文档、文档版本的受控链路，形成产品—文档—版本读取闭环；不等待 PDF 解析流水线后续阶段。

**明确不包含**：

- API-05/06（Parser Run 摘要、六类 Artifact 元数据）与历史 Parser Run 列表、分页、排序、状态过滤——WO-04；
- `current_parser_run_id`、`parse_status`、`qc_status` 等解析/QC 摘要字段；
- `file_sha256` 对外返回；
- PDF 上传、解析触发/取消/重跑、Artifact Content 下载；
- Evidence、Candidate、Review、Formal Parameter 对外接口/发布；
- 修改 Morrishk 本地商业字段/Description 自动同步、双向同步、自动用 `PartNumber` 绑定；
- 修改数据库、Keycloak/Scope/Client/Secret/ACL、生产部署或真实数据启用。

## 3. 数据投影与读取契约（D-01～D-05 落地）

> D-03 仅决定采用“Ds Bit 内部受控只读投影”架构原则。以下为投影必须满足的输出/安全/一致性要求；具体采用独立 Schema、物化投影、服务层查询或其他方案由 WO-03 实施设计阶段比较并获授权，不在本文件指定。

### 3.1 WO-03 投影白名单

| 逻辑投影 | 允许字段 | 明确排除 |
|---|---|---|
| Product 读取投影 | `product_business_key`、`product_label`、`brand`、`mpn`、`normalizer_version`、`identity_status`（`brand_status`/`mpn_status` 独立对象）、`document_count`、`current_primary_document_id`、`updated_at`、`data_version` | `description`（C-01 排除）、内部 `product_id`、`PRD-...`、v4 `uid/pbk1`、价格/库存/分类/本地 Description/本地媒体、Parser Run/QC 字段、Evidence/Candidate/Review/Formal、存储/运行路径 |
| Product-Document 关联投影 | `document_id`、`title`、`source_type`、`data_origin`、`synthetic_notice`、`relation_role`（`PRIMARY`/`SUPPORTING`）、`linked_at`、`current_version` 摘要（仅当前有效版本：`version_id`、`document_version`、`is_current`、`version_state`、`is_archived`、`registered_at`、`updated_at`） | 关联内部主键/link 内部 ID、`reason` 文本、文件路径、内部 manifest、QC 报告正文、Evidence、`file_sha256`、`parse_status`、`qc_status`、`current_parser_run_id` |
| Document / Version 读取投影 | `document_id`、`version_id`、`document_version`、`is_current`、`version_state`、`is_archived`、`registered_at`、`updated_at`（Document 摘要字段 `title`、`source_type`、`data_origin`、`synthetic_notice` 按 API-03/04 白名单） | `file_sha256`、`source_file`/`source_origin_path`/`source_relpath`/`storage_relpath`、`run_dir`、`current_parser_run_id`、`parse_status`、`qc_status`、`<run_id>-parse`、Evidence/Candidate/Review/Formal |

### 3.2 数据不变量

1. 产品关联文档由 Ds Bit Admin `product_documents` 唯一权威；每产品最多 1 个有效 `PRIMARY`，可有多个 `SUPPORTING`；同一文档可被多产品引用，每次关联有审计记录；`unlink` 历史审计保留（可查询关联历史不在 WO-03 必须范围）。
2. `document_id` 新值由 Ds Bit Admin 生成并保持不可变 opaque；历史 ID 原值保留不重编；`version_id` 沿用 Admin 生成机制；`document_version` 仅显示标签；Parser 内部 ID 不作为 Business API 资源 ID 暴露（D-04）。
3. `Product → Document → Version` 查询以权威关联/版本关系校验；不得仅凭路径 ID 读取无关产品/文档。
4. `source_type`、`data_origin`、`synthetic_notice` 原样保留来源语义（如 `SYNTHETIC_TEST_DATA`/`TEST_FIXTURE_UNVERIFIED_PROVENANCE` 不得改写为 `REAL_BUSINESS_DATA`）；首期不启用真实数据（D-16 未决），任何合成/固定样本必须可识别。
5. 所有投影字段必须带 `updated_at`；产品另带 `data_version`，支持 D-03 的刷新、一致性说明与审计；`product_read` v4 数据域保持隔离，不强行合并。
6. 投影查询由 Ds Bit 控制；业务 API 服务端验证 token/Scope/对象可见性后才访问投影；字段白名单固定，不得直接序列化内部 ORM/dataclass，不得返回内部路径/DB schema/异常消息。
7. 查询/关键错误审计遵循 WO-02 04/07 规则；不记录 token/secret/请求体/参数值/路径；成功审计保持 fail-closed。

## 4. 版本模型（D-13 落地）

### 4.1 版本状态与归档属性

`version_state` 枚举（五值）：

| 状态 | 语义 |
|---|---|
| `REGISTERED` | 版本元数据已登记，尚未被确认为当前有效版本 |
| `VALID` | 已确认为有效版本；可被 `current_version_id` 指向 |
| `SUPERSEDED` | 已被新版本替换；保留历史，不作为当前有效版本 |
| `WITHDRAWN` | 已撤回；不得作为当前有效来源，不得用于新的正式发布 |
| `INVALIDATED` | 已判定失效；不得作为当前有效来源，不得用于新的正式发布 |

- `is_archived`（boolean）是**独立归档属性**，不是 `version_state` 值；`ARCHIVED` 不得写入 `version_state`，不得用归档替代撤回/失效/替换语义。
- 归档版本不具备当前有效来源资格；恢复/选择归档版本必须由未来 Admin 写合同另行规定并审计，WO-03 不提供写操作。

### 4.2 不可变与替换规则

1. 版本创建后，文件内容、文件 SHA-256、`version_id` 不可原地覆盖；不得对同一 `version_id` 重写内容或哈希。
2. 文件替换必须创建新的 `version_id`；旧版本保留并按状态标记为 `SUPERSEDED`（或其他适用终止状态），不得覆盖旧版本。
3. 当前版本由权威 `current_version_id` 指向；该指针只能指向 `version_state=VALID` 且 `is_archived=false` 的版本；无符合条件版本时必须为 `null`。
4. 当前版本被 `WITHDRAWN` 或 `INVALIDATED` 时，`current_version_id` 必须置为 `null` 或经明确选择指向另一有效版本；**不得自动把旧版本重新提升为当前版本**。恢复/选择必须通过明确的 Admin 操作并留审计（不属于 WO-03 只读合同）。
5. 若投影读取发现数据不一致（例如 `current_version_id` 指向非 `VALID` 或已归档版本），不得将其作为当前版本返回；应按 503 `DEPENDENCY_UNAVAILABLE` 失败关闭并记录内部审计，不得返回不确定数据。

### 4.3 历史保留与可见性

1. 旧版本、Parser Run、Artifact、Review 和审计记录不物理删除；WO-03 读接口不提供删除能力。
2. **前台 BFF** 默认且只能读取当前有效版本：API-03 的 `current_version` 仅返回 `current_version_id` 指向的有效版本；API-04 默认 `include_history=false`，只返回当前有效版本（0 或 1 项）。
3. **Admin BFF** 必须使用独立、可识别的服务端 Client 身份，并按服务端 allowlist 校验后，以只读方式调用 API-04 设置 `include_history=true` 查看历史版本（详见 §5.3）；历史项明确返回 `is_current=false`、`version_state` 和 `is_archived`。
4. 历史版本对前台 BFF 属于对象级不可见：前台 Client 请求 `include_history=true` 返回 403(b) `FORBIDDEN`（无 challenge）；前台不得复用 Admin Client，共用 Client 身份时必须先重新设计授权边界，不得保留当前历史授权规则；不得通过枚举/分页/错误差异泄露历史版本存在性。
5. WO-03 不在 API-03/04 返回任何解析/QC 摘要字段（F-01）；因此版本状态仅以 `version_state`/`is_current`/`is_archived` 表达，不表达解析完成度或 QC 结果。

### 4.4 正式来源 pin（未来约束，不在 WO-03 响应中）

1. 未来正式参数必须固定关联以下五元组：
   - `product_business_key`
   - `document_id`
   - `version_id`
   - `parser_run_id`
   - Artifact 哈希
2. `parser_run_id` 在正式来源 pin 中作为 Ds Bit 内部追溯标识；不因 D-13 成为 WO-03 API 响应字段，不改变 D-04 对 Parser 内部 ID 对外暴露的限制；未来 WO-04 如需对外提供 Run 摘要/资源，须另定义 opaque 标识与合同。
3. 撤回/失效版本不得用于新的正式发布；已存在的正式来源 pin 记录不得被静默改写；其保留/失效处理属于未来 WO-06 合同。
4. 该 pin 规则不授权 WO-03 或 WO-06 实施，仅作为合同约束登记。

## 5. 认证、授权与权限模型（D-07/D-08/D-14 落地）

### 5.1 调用边界

- 所有端点：`Authorization: Bearer <JWT>`；调用方为 Morrishk 服务端 BFF（不是浏览器直接调用 Ds Bit）；`client_secret_basic` 仅在 OAuth token endpoint 使用，Secret 仅存服务端密钥管理（D-08）。
- 复用 Q10d 验证约束：RS256、issuer 精确、audience `dsbit-business-api`、JWKS 派生/缓存/冷却、未知 kid 受控刷新、3 秒验证超时、禁重定向、`azp`/claims、fail-closed。
- 数据域隔离：Morrishk 不得直连 PostgreSQL、不得访问 Admin 文件/对象存储、不得复制 DB 凭据；BFF 不把 Ds Bit token/Secret/内部路径转发给浏览器。

### 5.2 Scope 与端点映射

| 端点 | 必需 Scope | 说明 |
|---|---|---|
| API-01 `GET /products` | `product.catalog.read` | 精确匹配；不支持通配 |
| API-02 `GET /products/{product_business_key}` | `product.catalog.read` | 精确匹配；不支持通配 |
| API-03 `GET /products/{product_business_key}/documents` | `product.document.read` | 只返回文档与当前有效版本摘要 |
| API-04 `GET /documents/{document_id}/versions` | `product.document.read` | Document Version 继承 Document 权限，不额外拆 Scope |
| v4 `GET /product/read/{document_id}` | `product.read` | 保持 v4 冻结语义；不用于 API-01～04，不扩展其字段/错误/Scope |

- 首期不授权：`evidence.read`、Artifact Content、Candidate/Review、Formal Parameter。
- `product.artifact.read` 保留给未来 WO-04 API-06；本文件不定义其端点。
- 仅持 v4 `product.read` 调用 API-01～04：返回 403(a) `FORBIDDEN` + `insufficient_scope` challenge（缺对应新 Scope）。

### 5.3 调用用途与历史视图（F-03 强化）

- D-08 要求按环境和实际 BFF 调用用途隔离 OAuth Client。针对 D-13 的历史视图，合同层面进一步要求：
  1. **Admin BFF 必须使用独立、可识别的服务端 OAuth Client 身份**；前台 BFF 不得复用该 Admin Client 身份。
  2. **权限判定仅依据签名验证后的 Token 身份（如经验证的 `azp`/等价 Client 身份 claim）与服务端 allowlist 映射**；不得相信请求 query/body 参数、浏览器传入的角色、前端声明或自报的调用方名称。
  3. 只有服务端 allowlist 明确登记为 Admin BFF 用途的 Client 才允许 `include_history=true`；前台 BFF 请求 `include_history=true` 返回 403(b) `FORBIDDEN`（无 challenge，按对象级不可见处理）。
  4. 若前台 BFF 与 Admin BFF 实际共用同一个 Client 身份，则无法仅凭该身份区分历史权限；**不得以“实际调用主体相同”或“不为了形式增加 Client”为由保留当前历史授权规则**，必须先重新设计授权边界并完成合同评审。共享 Client 身份在合同上不满足 `include_history` 授权前提；无法证明独立 Admin 身份时，应 fail-closed，不得授予历史视图。
  5. Token 缺少可验证的 Client 身份 claim，或无法映射到服务端 allowlist 时：Token 本身无效按 401 `INVALID_TOKEN`；Token 有效但非 Admin 用途按 403(b) `FORBIDDEN`（无 challenge）。不得仅凭请求参数降级或提权。
  6. 具体 Client ID/allowlist、Scope 分配、环境配置属于 OAuth/Keycloak 变更，当前 `NOT_GRANTED`，须另行评审/授权；本条不授权现在配置 Keycloak。
- 对象级可见性：产品、文档及版本必须通过 Ds Bit 授权数据域/关联校验；跨产品越权、未知产品、未知文档、对象级不可见均按 §6.3 统一 403(b)。

## 6. API 通用约定

### 6.1 请求/响应/分页

- 无请求 body；未声明 query 参数、重复单值、非法枚举、非法 boolean、坏 cursor → 400 `INVALID_REQUEST`。
- 成功详情响应为裸资源对象；列表响应为：
  `{"items":[],"page":{"limit":20,"has_more":false,"next_cursor":null}}`
  无 `total`；`limit` 默认 20、范围 1–50；`cursor` 为 opaque 且绑定过滤/排序；不合法 → 400。
- 稳定排序：
  - 产品：`product_business_key ASC`；
  - 文档：`relation_role`（PRIMARY 优先）+ `linked_at DESC` + `document_id ASC`；
  - 版本：`is_current DESC` + `registered_at DESC` + `version_id DESC`。
- 时间：RFC 3339 UTC（`Z`）；`null` 显式返回（字段可空时）。
- 版本兼容：v1 内只增可选响应字段；删字段/改类型/改认证/Scope/可见性须新主版本。v4 合同不改动。

### 6.2 数据版本、缓存与审计

- 首期默认 `Cache-Control: private, no-store`、Mode R（直读受控投影）；如未来启用短缓存，须按 WO-02 07 的调用方隔离/TTL/失效规则并获评审，不得绕过授权或缓存 4xx/5xx/隐藏/越权结果。
- 产品响应带 `data_version`；文档/版本响应带 `updated_at`。缓存/投影不得返回部分陈旧或不一致关联；投影未就绪返回 503，不以 Mock/空列表代替。
- 成功与关键错误审计 keep fail-closed；审计记录内部分清 403(a) 与 403(b) 原因，但不对外泄露对象存在性。

### 6.3 统一错误合同（D-14 最终，已无 PROVISIONAL 项）

错误 envelope：

```json
{
  "error": {
    "code": "FORBIDDEN",
    "message": "Forbidden",
    "correlation_id": "c-..."
  }
}
```

- 所有错误响应必须包含统一 envelope 和 `correlation_id`；`message` 为安全固定文案，不含内部路径/SQL/DB 名/堆栈/异常细节。
- 403(a) 使用 `WWW-Authenticate: Bearer error="insufficient_scope", scope="<required_scope>"`（或等价标准 challenge）；403(b) 不附 challenge。

| 场景 | HTTP | 业务码 / challenge | 调用方处理 |
|---|---|---|---|
| 参数错误（含 malformed `product_business_key`、坏 cursor、未知/重复 query、非法 enum/boolean） | 400 | `INVALID_REQUEST` | 不重试，修正请求 |
| 缺少凭证 | 401 | `MISSING_CREDENTIALS` | 获取有效 token |
| Token 无效/过期/签名/iss/aud 不符 | 401 | `INVALID_TOKEN` | 过期按策略刷新一次；签名/iss/aud 错误不重试 |
| Scope 不足（403(a)） | 403 | `FORBIDDEN` + `insufficient_scope` challenge | 不重试，按授权流程申请 Scope |
| 资源不存在或对象级不可见（403(b)） | 403 | `FORBIDDEN`，无 challenge | 不重试；不枚举、不区分存在性 |
| 路由不存在 | 404 | `ROUTE_NOT_FOUND` | 不重试；仅路由不存在，资源不存在不得用 404 |
| 服务内部错误 | 500 | `INTERNAL_ERROR` | 记录 `correlation_id`；GET 至多有限一次重试并上报；不得空 body |
| 依赖/投影/DB 不可用 | 503 | `DEPENDENCY_UNAVAILABLE` | 有界退避重试；不降级 Mock/空列表/直连 DB |
| 上游超时 | 504 | `UPSTREAM_TIMEOUT` | 有界重试；告警 |

- 409 `VERSION_CONFLICT`：留给未来有状态写接口，不纳入本文件四个只读 API。
- 429：暂不纳入首期只读合同，未来确有需要再增加。
- 500 不允许返回空 body，不允许泄露 SQL、路径、堆栈、内部异常；必须返回含 `correlation_id` 的 envelope。
- 403(a)/403(b) 对外均为 `FORBIDDEN`，但内部审计与测试必须区分且可核验。
- F-03 特别语义：Token 有效但调用方不是独立 Admin BFF Client/allowlist 时，`include_history=true` 返回 403(b) `FORBIDDEN`（无 challenge）；Token 缺少可验证 Client 身份 claim 或 Token 本身无效按 401 `INVALID_TOKEN`；不以请求参数、浏览器角色或自报调用方名称提权。

## 7. API-01 `GET /products`（产品列表/查询）

| 项目 | 合同内容 |
|---|---|
| 状态 | `FINAL_CONTRACT_CANDIDATE / NOT_FROZEN`；WO-03 实施范围（D-06）；尚未实现 |
| Method / Path | `GET /products` |
| Scope | `product.catalog.read`（D-07） |
| Path 参数 | 无 |
| Query 参数 | `mpn`（可选，1–128，规范身份 MPN 精确匹配；首期不模糊/全文；匹配归一化语义需与 `normalizer_version` 一致，不跨 normalizer 静默混用）；`brand`（可选，1–128，精确匹配）；`limit`（可选默认 20，1–50）；`cursor`（可选 opaque） |
| Request Schema | 无 body；未知/重复 query → 400 `INVALID_REQUEST` |
| Response 200 | 列表 envelope；`items[]` 白名单字段：`product_business_key`、`product_label`、`brand`、`mpn`、`normalizer_version`、`identity_status`（`brand_status`/`mpn_status`，无身份时 `null`）、`document_count`（可见文档数）、`current_primary_document_id`（可空，最多一个有效 PRIMARY 关联）、`updated_at`、`data_version`。**不含 `description`、Parser Run/QC 字段、内部 `product_id`、Morrishk 本地字段** |
| Example 200 | 见下方示例 |
| 分页语义 | cursor 分页，无 total；`limit`/`cursor` 非法 400；filter 绑定 cursor |
| 过滤条件 | `mpn`、`brand` 可组合 AND；首期无分类/生命周期过滤 |
| 资源不存在语义 | 集合查询 200（可空 items）；无匹配不是错误；不泄露隐藏产品是否存在 |
| 无权访问语义 | 缺/无效 token 401；缺 `product.catalog.read` 403(a)（带 `insufficient_scope`） |
| 依赖不可用语义 | 投影/DB 不可用 503 `DEPENDENCY_UNAVAILABLE`；超时 503/504；不返回空列表冒充成功 |
| 数据版本及缓存语义 | `Cache-Control: private, no-store`；响应含 item `data_version`；默认 Mode R；如未来启用短缓存需按调用方隔离、≤30s、版本失效、安全撤回立即失效 |
| 兼容性 | v1 内仅增可选字段；改搜索匹配/排序/Scope 需新主版本；旧 v4 不受影响 |

**API-01 200 示例**：

```json
{
  "items": [
    {
      "product_business_key": "prd_01J8M4K7X9N2P6Q3R5T8V0W1YZ",
      "product_label": "Synthetic product label",
      "brand": "SYN-ABC",
      "mpn": "SYN-ABC-123",
      "normalizer_version": "p2-v1",
      "identity_status": {"brand_status": "CONFIRMED", "mpn_status": "CONFIRMED"},
      "document_count": 2,
      "current_primary_document_id": "doc_01J8M4K7X9N2P6Q3R5T8V0W1YZ",
      "updated_at": "2026-12-30T08:00:00Z",
      "data_version": "pv:3"
    }
  ],
  "page": {"limit": 20, "has_more": false, "next_cursor": null}
}
```

> 注：`product_business_key` 示例仅展示 D-02 固定格式，不代表真实已分配 Key；`document_id` 示例仅为 opaque 格式示意，不复用产品 key 生成规则。

## 8. API-02 `GET /products/{product_business_key}`（产品详情）

| 项目 | 合同内容 |
|---|---|
| 状态 | `FINAL_CONTRACT_CANDIDATE / NOT_FROZEN`；WO-03 实施范围；尚未实现 |
| Method / Path | `GET /products/{product_business_key}` |
| Scope | `product.catalog.read` |
| Path 参数 | `product_business_key`：必须匹配 `^prd_[0-7][0-9A-HJKMNP-TV-Z]{25}$`（固定 D-02/F-04 规范格式：128-bit 无符号整数按 MSB-first 编码为 26 位大写 Crockford Base32，130 bit 高位补 2 个零，因此首字符只能取 `0`～`7`；后 25 位为 Crockford 字符集 `0123456789ABCDEFGHJKMNPQRSTVWXYZ`）。只接受固定 26 位规范编码；拒绝小写、Crockford 别名（I/L/O/U 及替代解释）、省略前导零、非 26 位或首字符表示超出 128-bit 的字符串。只做格式校验，不解析业务语义、不从 MPN/PartNumber 推导；malformed → 400 `INVALID_REQUEST` |
| Query 参数 | 无 |
| Request Schema | 无 body |
| Response 200 | 与 API-01 item 同白名单字段（产品单资源）：`product_business_key`、`product_label`、`brand`、`mpn`、`normalizer_version`、`identity_status`（对象或 `null`）、`document_count`、`current_primary_document_id`、`updated_at`、`data_version`；**不含 `description`、Parser Run/QC 字段、内部 `product_id`、商业字段、路径** |
| 分页语义 | 不适用（单资源） |
| 过滤条件 | 无 |
| 资源不存在语义 | 格式合法但产品不存在/对象级不可见：403(b) `FORBIDDEN`（无 challenge，D-14） |
| 无权访问语义 | 401/403(a) 同上；跨产品/不可见对象按 D-14 统一 403(b)，不泄露存在性 |
| 依赖不可用语义 | 503 `DEPENDENCY_UNAVAILABLE`；超时 503/504；不返内部路径/DB 错误 |
| 数据版本及缓存语义 | `Cache-Control: private, no-store`；`data_version` 随产品身份/关联摘要变化；默认 Mode R；不缓存隐藏/不可见结果 |
| 兼容性 | 同 API-01；产品身份/文档关联变化通过 `data_version` 表达；已发布 `product_business_key` 不变 |

**API-02 200 示例**：

```json
{
  "product_business_key": "prd_01J8M4K7X9N2P6Q3R5T8V0W1YZ",
  "product_label": "Synthetic product label",
  "brand": "SYN-ABC",
  "mpn": "SYN-ABC-123",
  "normalizer_version": "p2-v1",
  "identity_status": {"brand_status": "CONFIRMED", "mpn_status": "CONFIRMED"},
  "document_count": 2,
  "current_primary_document_id": "doc_01J8M4K7X9N2P6Q3R5T8V0W1YZ",
  "updated_at": "2026-12-30T08:00:00Z",
  "data_version": "pv:3"
}
```

## 9. API-03 `GET /products/{product_business_key}/documents`（产品关联文档）

| 项目 | 合同内容 |
|---|---|
| 状态 | `FINAL_CONTRACT_CANDIDATE / NOT_FROZEN`；WO-03 实施范围；尚未实现 |
| Method / Path | `GET /products/{product_business_key}/documents` |
| Scope | `product.document.read`（D-07） |
| Path 参数 | `product_business_key`：同 API-02 固定格式校验；malformed → 400 `INVALID_REQUEST` |
| Query 参数 | `role`（可选，`PRIMARY`/`SUPPORTING`；非法值 400）；`limit`（默认 20，1–50）；`cursor`（opaque） |
| Request Schema | 无 body |
| Response 200 | 列表 envelope；`items[]` 字段：`document_id`（opaque）、`title`、`source_type`、`data_origin`、`synthetic_notice`（可空）、`relation_role`（`PRIMARY`/`SUPPORTING`）、`linked_at`、`current_version`（对象或 `null`）。`current_version` 仅来自 `current_version_id` 指向的当前有效版本，字段：`version_id`、`document_version`、`is_current`（恒为 `true`）、`version_state`（`VALID`）、`is_archived`（恒为 `false`）、`registered_at`、`updated_at`。**不返回** `current_parser_run_id`、`parse_status`、`qc_status`、`file_sha256`、路径/locator/QC 正文/Evidence |
| 分页语义 | cursor 分页；无 total；filter/排序与 cursor 绑定；不返回被过滤对象计数 |
| 过滤条件 | `role` 可选；只返回调用方可访问/可见的关联文档；不可见对象不计入 items 且不泄露总数 |
| 主文档唯一性 | 每产品最多一个有效 PRIMARY（D-05），排序 PRIMARY 优先；若历史数据存在多个 active PRIMARY，WO-03 实施前须只读核查并在迁移/合同处理，不得默默返回不确定主文档 |
| 资源不存在语义 | 格式合法但父产品不存在/不可见：403(b) `FORBIDDEN`（无 challenge）；父产品存在但无关联文档：200 `items=[]` |
| 无权访问语义 | 401/403(a)；父/子对象级校验失败按 D-14 统一 403(b)；不得通过 `document_id` 猜测跨产品数据 |
| 依赖不可用语义 | 503 `DEPENDENCY_UNAVAILABLE`；不返回部分陈旧/不一致关联；投影未就绪返 503，不以 Mock 代替 |
| 数据版本及缓存语义 | `Cache-Control: private, no-store`；Mode R；如未来启用缓存需按调用方隔离 ≤30s，link/版本/当前状态变化即失效，不被缓存绕过权限 |
| 兼容性与版本策略 | v1 内只增可选字段；改可见性/PRIMARY 语义/排序需主版本；历史版本不在本端点返回（Admin 通过 API-04 `include_history=true` 只读查看） |

**API-03 200 示例**：

```json
{
  "items": [
    {
      "document_id": "doc_01J8M4K7X9N2P6Q3R5T8V0W1YZ",
      "title": "Synthetic datasheet",
      "source_type": "DATASHEET_SYNTHETIC",
      "data_origin": "SYNTHETIC_TEST_DATA",
      "synthetic_notice": "SYNTHETIC_TEST_DATA",
      "relation_role": "PRIMARY",
      "linked_at": "2026-12-29T10:00:00Z",
      "current_version": {
        "version_id": "VER-SYN-0001",
        "document_version": "v1",
        "is_current": true,
        "version_state": "VALID",
        "is_archived": false,
        "registered_at": "2026-12-29T10:00:00Z",
        "updated_at": "2026-12-29T10:05:00Z"
      }
    }
  ],
  "page": {"limit": 20, "has_more": false, "next_cursor": null}
}
```

> 注：`document_id` 示例仅表示 opaque 格式；实际 ID 由 Ds Bit Admin 生成并保留历史 ID，不要求固定前缀。`version_id` 示例沿用 Admin 生成机制示意，不表示真实数据。

## 10. API-04 `GET /documents/{document_id}/versions`（文档版本列表）

| 项目 | 合同内容 |
|---|---|
| 状态 | `FINAL_CONTRACT_CANDIDATE / NOT_FROZEN`；WO-03 实施范围；尚未实现 |
| Method / Path | `GET /documents/{document_id}/versions` |
| Scope | `product.document.read`（Document Version 继承 Document 权限，D-07；不额外拆 Scope） |
| Path 参数 | `document_id`（opaque；Ds Bit Admin 生成的新/历史 ID；不得暴露 Parser 内部 ID）；malformed/空 → 400 `INVALID_REQUEST` |
| Query 参数 | `limit`（默认 20，1–50）；`cursor`（opaque）；`include_history`（可选 boolean，默认 `false`；只接受 `true`/`false`，其他 → 400）。`include_history=true` 仅允许服务端 allowlist 登记的**独立 Admin BFF 服务端 Client 身份**；判定只使用签名验证后的 Token Client 身份 + 服务端 allowlist，不相信请求参数、浏览器角色或自报调用方名称；前台 BFF 不得复用 Admin Client，请求 `include_history=true` 返回 403(b) `FORBIDDEN`（无 challenge）；若共用 Client 身份或无法证明独立 Admin 身份，应按 §5.3 fail-closed |
| Request Schema | 无 body |
| Response 200 | 列表 envelope；`items[]` 字段：`version_id`（Admin 不可变 opaque）、`document_version`（显示标签）、`is_current`（boolean）、`version_state`（五值枚举）、`is_archived`（boolean）、`registered_at`、`updated_at`。**不返回** `file_sha256`（F-02）、`current_parser_run_id`、`parse_status`、`qc_status`（F-01）、`source_file`/`source_origin_path`/`source_relpath`/`storage_relpath` 等路径、Evidence/Candidate/Review/Formal |
| 默认与历史视图 | `include_history=false`（所有调用方默认）：只返回 `current_version_id` 指向的当前有效版本，最多 1 项；无当前有效版本时 200 `items=[]`。`include_history=true`（仅独立 Admin BFF Client）：返回全部保留版本（含 `SUPERSEDED`/`WITHDRAWN`/`INVALIDATED` 及归档版本），每项明确 `is_current`、`version_state`、`is_archived`；不物理删除历史。Admin Client 身份无法独立证明时不得返回历史视图（fail-closed） |
| 分页语义 | cursor 分页；无 total；排序 `is_current DESC, registered_at DESC, version_id DESC`；cursor 绑定 `include_history` 过滤/排序；修改 `include_history` 后旧 cursor 不合法 → 400 |
| 过滤条件 | 仅 `include_history`；首期无状态/时间过滤（D-13 不要求额外过滤） |
| 资源不存在语义 | 格式合法但文档不存在/对象级不可见：403(b) `FORBIDDEN`（无 challenge）；文档存在但无版本/无当前有效版本：200 `items=[]`（历史视图按权限返回保留版本） |
| 无权访问语义 | 401/403(a)；跨文档对象级校验失败按 D-14 403(b)；`include_history=true` 但调用方不是独立 Admin BFF Client 用途/allowlist 时 403(b)（无 challenge）；不得因知道 `document_id` 或自报 Admin 调用方即可读 |
| 依赖不可用语义 | 503 `DEPENDENCY_UNAVAILABLE`；超时 503/504；不返回部分陈旧/不一致版本状态 |
| 数据版本及缓存语义 | `Cache-Control: private, no-store`；版本内容/哈希/ID 不可变，`version_state`/`is_current`/`is_archived` 可变化；默认 Mode R；如未来缓存仅短 TTL 且授权/状态变化安全失效 |
| 兼容性与版本策略 | v1 内可增可选字段；移字段/改版本可见性/改 Scope 需主版本；`version_id` 不可复用、不可改；`file_sha256` 如未来对外必须走 v1 变更评审（WO-04/WO-06 另行合同） |

**API-04 200 示例（`include_history=false`，前台默认）**：

```json
{
  "items": [
    {
      "version_id": "VER-SYN-0001",
      "document_version": "v1",
      "is_current": true,
      "version_state": "VALID",
      "is_archived": false,
      "registered_at": "2026-12-29T10:00:00Z",
      "updated_at": "2026-12-29T10:05:00Z"
    }
  ],
  "page": {"limit": 20, "has_more": false, "next_cursor": null}
}
```

**API-04 200 示例（Admin BFF，`include_history=true`，历史示意）**：

```json
{
  "items": [
    {
      "version_id": "VER-SYN-0002",
      "document_version": "v2",
      "is_current": true,
      "version_state": "VALID",
      "is_archived": false,
      "registered_at": "2026-12-30T09:00:00Z",
      "updated_at": "2026-12-30T09:05:00Z"
    },
    {
      "version_id": "VER-SYN-0001",
      "document_version": "v1",
      "is_current": false,
      "version_state": "SUPERSEDED",
      "is_archived": false,
      "registered_at": "2026-12-29T10:00:00Z",
      "updated_at": "2026-12-30T09:00:00Z"
    }
  ],
  "page": {"limit": 20, "has_more": false, "next_cursor": null}
}
```

> 注：示例均为合成示意，不代表真实数据或已实现响应。`is_archived` 为独立归档属性，不写入 `version_state`。

## 11. 合同验收测试矩阵（未来 WO-03 实施时执行，当前未执行）

> 以下为合同验收条件，**不是已通过测试报告**。当前未修改代码/数据库/Keycloak，未运行任何实现测试。实际实施测试须在独立授权后执行并保留证据。

### 11.1 标识、字段与范围

| 测试 ID | 场景 | 预期 |
|---|---|---|
| T-KEY-01 | API-02/03 传入合法 D-02 Key（`prd_` + 26 位大写 Crockford Base32） | 通过格式校验；按 opaque 处理 |
| T-KEY-02 | Key 缺少 `prd_`、长度不为 26、出现小写/非 Crockford 字符（如 I/L/O/U） | 400 `INVALID_REQUEST` |
| T-KEY-03 | 合法格式但不存在的 Key | 403(b) `FORBIDDEN`，无 challenge；不泄露存在性 |
| T-KEY-04 | 修改 MPN/品牌后重复读取同一产品 | `product_business_key` 不变；不重新生成 |
| T-KEY-05 | 历史回填/迁移检查 | 回填流程有审计、不可变、不复用 `PartNumber`/`PRD-...`/`uid`/`pbk1`（未来实施测试） |
| T-C01-01 | API-01/02 响应 | 不含 `description`；含 `product_label` 与规范身份字段 |
| T-F01-01 | API-03 `current_version` | 不含 `current_parser_run_id`、`parse_status`、`qc_status` |
| T-F01-02 | API-04 items | 不含 `current_parser_run_id`、`parse_status`、`qc_status` |
| T-F02-01 | API-04 items | 不含 `file_sha256`；不返回其他路径/哈希内部字段 |
| T-SCOPE-01 | 仅持 v4 `product.read` 调 API-01～04 | 403(a) `FORBIDDEN` + `insufficient_scope` challenge |
| T-SCOPE-02 | 以通配/模糊 Scope 授权调用 | 不匹配；403(a)（Scope 精确匹配） |
| T-SCOPE-03 | API-01/02 缺 `product.catalog.read`；API-03/04 缺 `product.document.read` | 403(a) + challenge |
| T-F04-01 | 合法规范编码：`prd_` + 26 位、MSB-first、首字符 `0`～`7`、字符集大写 Crockford Base32 | 通过格式校验；按 opaque 处理 |
| T-F04-02 | 首字符为 `8`/`9`/任意 Crockford 字母（表示值 ≥ 2^128） | 400 `INVALID_REQUEST`，拒绝超出 128-bit 范围 |
| T-F04-03 | 小写、Crockford 别名（I/L/O/U 或替代字符）、省略前导零、长度非 26 | 400 `INVALID_REQUEST`；不做大小写/别名归一化 |
| T-F04-04 | 128-bit 边界向量：随机值 0 编码为 `prd_` + 26 个 `0`；2^128-1 编码为 `prd_7` + 25 个 `Z` | 编码/校验一致；首字符分别为 `0`/`7` |
| T-F04-05 | 同一 128-bit 随机值仅接受唯一 26 位规范编码；非规范变体 | 非规范变体 400；不生成/不接受第二种编码 |
| T-F03-01 | Admin BFF 使用 allowlist 登记、独立可识别的服务端 Client 身份，Token 签名验证通过 | 允许 `include_history=true`，返回历史视图 |
| T-F03-02 | 前台 BFF 使用自己的 Client 身份请求 `include_history=true` | 403(b) `FORBIDDEN`，无 challenge；不泄露历史存在性 |
| T-F03-03 | 前后台共用同一个 Client 身份，或无法证明独立 Admin Client | 不满足历史授权前提；fail-closed，不得授予历史视图；须先重新设计授权边界 |
| T-F03-04 | 请求参数/body 伪造 `caller=admin`、浏览器传入角色或自报调用方名称 | 一律不作为授权依据；权限仍只由签名验证后的 Token Client 身份 + 服务端 allowlist 决定 |
| T-F03-05 | Token 缺少可验证 Client 身份 claim / Token 有效但非 Admin 用途 | 前者 401 `INVALID_TOKEN`；后者 403(b) `FORBIDDEN`（无 challenge） |

### 11.2 D-13 版本模型

| 测试 ID | 场景 | 预期 |
|---|---|---|
| T-D13-01 | 尝试原地覆盖同一 `version_id` 的内容/SHA-256 | 拒绝/失败关闭；不得覆盖（实现层测试） |
| T-D13-02 | 替换文件 | 创建新 `version_id`；旧版本保留为历史状态；新版本按规则成为当前有效版本 |
| T-D13-03 | 当前版本 `WITHDRAWN` | `current_version_id` 不自动指向旧版本；API-03 `current_version=null`、API-04 默认 `items=[]`；旧版本不自动提升 |
| T-D13-04 | 当前版本 `INVALIDATED` | 与撤回相同：不得作为当前有效来源；不自动提升旧版本 |
| T-D13-05 | 前台 BFF 调 API-04 默认 | 只返回当前有效版本，最多 1 项；无当前有效版本返回 `items=[]` |
| T-D13-06 | 前台 BFF 调 API-04 `include_history=true` | 403(b) `FORBIDDEN`（无 challenge）；不泄露历史存在性 |
| T-D13-07 | Admin BFF 调 API-04 `include_history=true` | 返回保留版本；每项明确 `is_current`、`version_state`、`is_archived`；无物理删除 |
| T-D13-08 | 版本被归档 | `is_archived=true` 且 `version_state` 仍为独立状态（不出现 `version_state=ARCHIVED`）；归档版本不成为当前有效来源 |
| T-D13-09 | 历史记录保留 | 旧版本、Parser Run、Artifact、Review、审计记录仍可追溯（实现/数据层验收） |
| T-D13-10 | 正式来源 pin 合同检查（未来 WO-06） | pin 必须包含 `product_business_key`、`document_id`、`version_id`、`parser_run_id`、Artifact 哈希；WO-03 不因该规则暴露 parser_run_id/Artifact 字段 |

### 11.3 D-14 错误合同与隐藏存在性

| 测试 ID | 场景 | 预期 |
|---|---|---|
| T-D14-01 | 非法 query/坏 cursor/malformed key/非法 `include_history` | 400 `INVALID_REQUEST`，含 `correlation_id` |
| T-D14-02 | 缺 `Authorization` | 401 `MISSING_CREDENTIALS` |
| T-D14-03 | 无效/过期 token | 401 `INVALID_TOKEN` |
| T-D14-04 | 缺 Scope | 403(a) `FORBIDDEN` + `insufficient_scope` challenge；内部审计记录 scope-insufficient |
| T-D14-05 | 不存在的产品/文档 | 403(b) `FORBIDDEN`，无 challenge；内部审计记录 resource-not-found/不可见 |
| T-D14-06 | 存在但对象级不可见/跨产品越权 | 403(b) `FORBIDDEN`，无 challenge；与不存在响应不可区分；内部审计区分原因 |
| T-D14-07 | 未定义路由 | 404 `ROUTE_NOT_FOUND`；不得用 404 表示资源不存在 |
| T-D14-08 | 内部异常 | 500 `INTERNAL_ERROR`，body 非空、含 `correlation_id`；不含 SQL/路径/堆栈/内部异常 |
| T-D14-09 | 投影/DB 不可用或上游超时 | 503 `DEPENDENCY_UNAVAILABLE` / 504 `UPSTREAM_TIMEOUT`；无 Mock/空列表降级 |
| T-D14-10 | 有状态写冲突与限流 | 首期只读合同不返回 409 `VERSION_CONFLICT`/429；不定义相关写接口 |
| T-AUDIT-01 | 403(a) 与 403(b) 内部审计/测试断言 | 必须可区分原因；对外响应均 `FORBIDDEN` 且 challenge 语义符合 D-14 |

### 11.4 通用合同与安全

| 测试 ID | 场景 | 预期 |
|---|---|---|
| T-GEN-01 | 列表分页/排序/游标绑定 | 符合 §6.1；无 `total`；非法/变更过滤后的 cursor 400 |
| T-GEN-02 | 响应白名单 | 无内部路径、SQL、内部 `product_id`/`PRD-...`、v4 `uid/pbk1`、Evidence/Candidate/Review/Formal |
| T-GEN-03 | 缓存 | 默认 `Cache-Control: private, no-store`；不缓存 4xx/5xx/隐藏/越权结果 |
| T-GEN-04 | 合成来源语义 | `data_origin`/`synthetic_notice` 原样保留；不改写为真实业务数据 |
| T-GEN-05 | v4 隔离 | v4 `GET /product/read/{document_id}` 字段/错误/Scope 不受影响；`product.read` 不被扩展 |
| T-GEN-06 | 状态边界 | 本审核包不触发任何源码/DB/Keycloak/生产变更（流程检查） |

## 12. 合同冻结前检查清单

1. D-02、D-13、D-14 已 `OWNER_DECIDED`；本候选已无 D-14 暂定占位，也无 D-13 待决表述。
2. F-01 已落实：API-01～04 均无 `current_parser_run_id`、`parse_status`、`qc_status`；Parser Run 摘要/历史 Run 列表留给 WO-04。
3. F-02 已落实：API-04 无 `file_sha256`；内部哈希追溯不在 WO-03 对外暴露。
4. C-01 已落实：API-01/02 无 `description`；`product_label` 标明 Ds Bit 规范产品标签。
5. C-02 保持：原始 QC 证据不动；对外摘要结构仅未来 WO-04 API-05。
6. D-13 版本模型、历史可见性、`is_archived`、不自动提升、正式来源 pin 已纳入 §4 及验收矩阵。
7. D-14 错误码封闭集合、统一 envelope、`correlation_id`、500 非空 body、403(a)/403(b) 内部区分已纳入 §6.3 及验收矩阵。
8. D-07/D-08 权限模型：Scope 映射、v4 隔离、Admin BFF 历史视图调用方用途、Client 按环境/用途隔离已纳入 §5；按 F-03 强化为独立 Admin Client 身份、服务端 allowlist、签名验证 Token 身份判定、共用 Client 身份 fail-closed；Keycloak/Scope 配置仍须独立授权。
9. D-03 投影实现方案仍留给 WO-03 实施设计比较；本文件不指定独立 Schema/物化投影/服务层查询。
10. F-03/F-04 窄范围澄清已纳入合同文本与验收矩阵；F-04 规范编码正则、首字符 `0`～`7`、边界向量与非法字符测试已登记。
11. **合同冻结不等于实施授权**：Business API v1 合同冻结仍 `NOT_GRANTED`；WO-03 仍 `PROPOSED_NOT_APPROVED`；数据库投影/迁移、OAuth/Keycloak/Scope/ACL、源码、生产写入、部署、业务源仓库远程 Push 均须独立 Owner 授权。
12. D-15 在编码/前台分支建立前明确；D-16 在真实 Provider/真实数据验收前明确；D-09～D-12 后置阶段未决。

## 13. 参考

- WO-02 已接受交付：审核提交 `522ea06f90c1decd580450058cfcbc8bd85f4bd3` 中 `DELIVERY/01`～`09`、`REVIEW_REQUEST.md`、哈希记录。
- WO-03 合同准备审核包：审核提交 `4b1d80a49f2b0120a50da85ac92b41d81d87df1d`（包含 `D01-D08_OWNER_DECISION_RECORD.md`、`WO02_CLARIFICATION_R01.md`、`WO03_INPUT_BASELINE_AND_API01-04_CONTRACT_DRAFT.md`）。
- WO-03 最终合同候选 R02：审核提交 `c577478ac4a00edde30fbe6bb45e323029385a1f`（包含 `D01-D14_OWNER_DECISION_RECORD.md`、`WO02_CLARIFICATION_R02.md`、`WO03_FINAL_CONTRACT_CANDIDATE_API01-04.md`、`WO03_CONTRACT_TEST_ACCEPTANCE_MATRIX.md`、`CHANGE_LOG_R02.md`）。
- 本包 R03：`WO03_CONTRACT_CLARIFICATION_R03.md`、`WO03_FINAL_CONTRACT_CANDIDATE_API01-04_R03.md`、`WO03_CONTRACT_TEST_ACCEPTANCE_MATRIX_R03.md`、`CHANGE_LOG_R03.md`。
- 源码基线：Ds Bit `a97fda1`；Morrishk foundation `058d4c3`；rev1 `0146cee`；Parser Stage B-1 `55852f1`（仅作基线引用，未改动）。
- 样本 Run `ar-20261228T065201-18149555`：`PASS_WITH_WARNINGS` 2 warnings、`DERIVED_PDF NOT_PRODUCED`、`formal_parameter_count=0`（历史事实引用；WO-03 不返回这些字段）。

> 本文件仅为 WO-03 最终合同候选，不是冻结合同，不批准 WO-03 实施，不授权数据库/Keycloak/Scope/源码变更；所有 API-01～04 均为未实现设计建议，须下一次独立审核与 Owner 明确决定后推进。