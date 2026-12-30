# OWNER DECISION RECORD — D-01～D-08、D-02 格式、D-13、D-14

| 字段 | 内容 |
|---|---|
| 记录日期 | 2026-12-30（Asia/Shanghai） |
| 关联工单 | `WO-MORRISHK-DSBIT-INTEGRATION-CONTRACT-SECURITY-01`（WO-02）后续：`WO-03` 最终合同候选准备 |
| Owner 决策状态 | **`OWNER_DECIDED`**（D-01～D-08；D-02 最终格式；D-13；D-14） |
| 决策性质 | 业务合同/安全语义设计裁定；**不是 Business API v1 合同冻结，也不是 WO-03 或任何实施授权** |
| WO-02 基线 | 审核分支 `review/20261230-wo-morrishk-dsbit-integration-contract-security-01`；提交 `522ea06f90c1decd580450058cfcbc8bd85f4bd3`；`OWNER_ACCEPTED_WITH_DISCLOSURE` / `PASS_WITH_DISCLOSURE` |
| WO-03 合同准备基线 | 审核分支 `review/20261230-wo-morrishk-dsbit-wo03-contract-prep-01`；提交 `4b1d80a49f2b0120a50da85ac92b41d81d87df1d`；`PASS_WITH_DISCLOSURE`（合同冻结条件未满足） |
| 记录文件性质 | 正式决策记录；不修改已冻结审核包，不自动触发任何实施动作 |

## 1. D-01～D-08（保持 `OWNER_DECIDED`）

| 决策 | Owner 状态 | Owner 确认内容 |
|---|---|---|
| **D-01** | `OWNER_DECIDED` | **分层数据所有权。** Morrishk 负责价格、库存、分类、店铺展示、可售状态、本地媒体等商业运营字段；Ds Bit 负责规范产品身份、品牌身份、PDF 文档、版本、解析运行及解析结果；共享/语义相近字段显式映射，不自动覆盖、不双向同步；保留已接受的 Morrishk Admin Stage 2-C 产品管理成果。 |
| **D-02** | `OWNER_DECIDED` | **Ds Bit 生成不可变 opaque `product_business_key`，历史数据受控、可审计回填。** 具体格式由本记录 §2.1 正式固定；不从 MPN、PartNumber 或内部产品 ID 派生；不暴露内部 `PRD-...`；不与现有 v4 `uid/pbk1` 混用；key 不因 MPN 或品牌修正而变化；Morrishk 仅按 opaque string 使用。 |
| **D-03** | `OWNER_DECIDED` | **Ds Bit 内部受控只读投影（架构原则）。** 由 Ds Bit 控制数据投影和查询；只暴露明确批准的白名单字段；具备数据版本、刷新策略、一致性说明和审计；保留 `product_read` 现有 v4 隔离，不强行合并数据域；Morrishk 不直连 PostgreSQL、不复制数据库凭据。**Owner 仅决定“采用受控只读投影”架构原则；独立 Schema、物化投影、服务层查询等具体技术实现留待后续实施设计比较，不在本决策中指定。** |
| **D-04** | `OWNER_DECIDED` | **Ds Bit Admin 是唯一 ID 生成主体。** 新 Document ID 由 Ds Bit Admin 生成不可变 opaque ID；历史 Document ID 保留、不重新分配；Version ID 沿用 Admin 已有生成机制；`document_version` 只作为显示标签、不作为主键；Parser 内部 ID 不暴露为 Business API 资源 ID。 |
| **D-05** | `OWNER_DECIDED` | **Ds Bit Admin 独占 link/unlink。** 一个产品最多一个有效 `PRIMARY` 文档；可有多个 `SUPPORTING` 文档；同一文档可被多个产品引用，但每次关联都必须有审计记录；Morrishk 只读，不修改关联；unlink 不得丢失历史审计；未来如需历史查询，增加可查询的关联历史记录。 |
| **D-06** | `OWNER_DECIDED` | **分阶段实施。** `WO-03` 实施 API-01～04（产品列表/详情、产品关联文档、文档版本）；`WO-04` 再处理 API-05～06（Parser Run 摘要、六类 Artifact 元数据），并补充**历史 Run 列表接口**；`WO-03` 不实现解析历史查询；`WO-04` 明确按版本查询 Run 的分页、排序和状态过滤；首期不开放上传、解析触发、文件内容下载、Evidence 或正式参数接口。 |
| **D-07** | `OWNER_DECIDED` | **Scope 与 v4 语义保持。** 保留 v4 `product.read`，不扩大其含义；新增三个独立 Scope：`product.catalog.read`（产品列表/详情）、`product.document.read`（文档、文档版本及未来约定范围内的解析摘要）、`product.artifact.read`（六类产物元数据）；首期不授权 `evidence.read`、Artifact Content、Candidate/Review、Formal Parameter；Document Version 继承 Document 权限，不额外拆 Scope；所有 Scope 精确匹配，不允许通配授权。**按 F-01 与 D-06，WO-03 API-01～04 不提前暴露任何 Parser Run 或解析摘要字段；未来解析摘要仍由 WO-04 另行设计。** |
| **D-08** | `OWNER_DECIDED` | **按环境和实际 BFF 调用用途隔离 OAuth Client。** 开发、测试、生产隔离；前台 BFF 与 Admin BFF 按实际权限需求使用不同 Client；浏览器 SPA 不持有 Ds Bit Client Secret；不共享其他系统 Client；Secret 仅保存在服务端密钥管理设施中并支持轮换；Token TTL 沿用短期策略，建议不超过 300 秒，实际值以安全评审和 Keycloak 配置为准；继续沿用 Q10d 的 RS256、Issuer、Audience、JWKS 缓存、未知 kid 冷却、3 秒验证超时及 fail-closed。**前台 Client 是前台服务端 BFF 身份，不是给浏览器发放 Secret；若前后台实际使用相同服务端调用主体，可再评估是否拆分，不为了形式增加不必要 Client。** |

## 2. 本次新增/最终裁定的 Owner 决策

### 2.1 D-02：`product_business_key` 最终格式（`OWNER_DECIDED`，2026-12-30）

| 规则 | 最终裁定 |
|---|---|
| 格式 | `prd_` + 26 位大写 Crockford Base32 |
| 生成规则 | 128-bit 密码学安全随机数；26 位 Crockford Base32 编码；规范编码使用大写字母数字，前缀固定小写 `prd_` |
| 禁止派生 | 不包含时间戳；不从 MPN、PartNumber 或内部产品 ID 派生 |
| 生成主体与不可变性 | Ds Bit Admin 在产品创建时生成一次，之后永久不变 |
| 历史数据 | 采用独立、受控、可审计的回填流程 |
| 隔离要求 | 与 v4 `uid/pbk1` 完全分离；不暴露内部 `PRD-...` |
| 调用方使用 | Morrishk 仅作为 opaque string 使用，不得自行生成或解析 |
| 示例 | `prd_01J8M4K7X9N2P6Q3R5T8V0W1YZ`（仅展示格式，不代表真实已分配 Key） |

补充约束（沿用 Owner 对 D-02 的既有约束）：Key 不因 MPN 或品牌修正而变化；历史回填必须受控、可审计；不得以 `PartNumber` 建立或推导关联。格式校验仅验证 `prd_` 前缀、26 位大写 Crockford Base32 字符集和长度；不验证业务语义、不尝试从 key 反解时间或内部 ID。

### 2.2 D-13：文档版本替换、撤回和历史可见性（`OWNER_DECIDED`，2026-12-30）

| 规则 | 最终裁定 |
|---|---|
| 版本不可变 | 文件内容、SHA-256、Version ID 创建后不可原地覆盖 |
| 文件替换 | 新文件必须创建新版本，不覆盖旧版本 |
| 当前版本 | 由 `current_version_id` 指向当前有效版本 |
| 版本状态 | `REGISTERED`、`VALID`、`SUPERSEDED`、`WITHDRAWN`、`INVALIDATED` |
| 历史保留 | 旧版本、Parser Run、Artifact、Review 和审计记录不物理删除 |
| 默认展示 | Morrishk 前台默认只展示当前有效版本 |
| 历史查询 | Admin BFF 可只读查看历史版本，并明确标注状态和 `is_current` |
| 撤回/失效 | 不得再作为当前有效来源，不得用于新的正式发布 |
| 正式来源 pin | 未来正式参数必须固定关联 `product_business_key`、`document_id`、`version_id`、`parser_run_id` 和 Artifact 哈希 |
| 撤回后的自动提升 | 当前版本被撤回或失效时，**不自动把旧版本重新提升为当前版本**；必须经过明确的恢复/选择操作 |
| 归档属性 | `ARCHIVED` 作为独立归档属性，不与版本有效性状态 `version_state` 混用 |

补充说明：正式来源 pin 中的 `parser_run_id` 为 Ds Bit 内部追溯标识，用于未来正式参数发布记录；它不因 D-13 成为 WO-03 的 API 响应字段，也不改变 D-04 对 Parser 内部 ID 对外暴露的限制。`file_sha256` 仍为 Ds Bit 内部完整性锚点，按 F-02 不出现在 WO-03 API-04 对外响应中。

### 2.3 D-14：资源不存在、越权策略与首期错误合同（`OWNER_DECIDED`，2026-12-30）

**裁定：延续 D-28。** 资源不存在与对象级不可见统一返回 **403(b) `FORBIDDEN`**，不附 `insufficient_scope` challenge；Scope 不足返回 **403(a) `FORBIDDEN`**，附 `insufficient_scope` challenge。内部审计和测试必须区分 403(a) 与 403(b)。

| 情况 | HTTP | 业务码/语义 |
|---|---|---|
| 参数错误 | 400 | `INVALID_REQUEST` |
| 缺少凭证 | 401 | `MISSING_CREDENTIALS` |
| Token 无效 | 401 | `INVALID_TOKEN` |
| Scope 不足 | 403(a) | `FORBIDDEN`，附 `insufficient_scope` challenge |
| 资源不存在或对象级不可见 | 403(b) | `FORBIDDEN`，不附 challenge |
| 路由不存在 | 404 | `ROUTE_NOT_FOUND`（仅路由不存在，不用于资源不存在） |
| 服务内部错误 | 500 | `INTERNAL_ERROR` |
| 依赖不可用 | 503 | `DEPENDENCY_UNAVAILABLE` |
| 上游超时 | 504 | `UPSTREAM_TIMEOUT` |

首期错误合同补充规则：

1. 所有错误响应使用统一 envelope，且必须包含 `correlation_id`。
2. 500 不允许返回空 body，也不允许泄露 SQL、文件路径、堆栈或内部异常。
3. 409 `VERSION_CONFLICT` 留给未来有状态写接口，不纳入本次四个只读 API 的错误响应。
4. 429 暂不纳入首期合同，未来确有需要再增加。

## 3. 合同澄清与审核修订采纳

| 编号 | 来源 | 采纳结果 |
|---|---|---|
| C-01 | WO-02 审核披露 / WO-03 合同准备 R01 | 首期 API-01/02 移除来源不明的通用 `description`；保留 Ds Bit `product_label` 和规范身份字段；Morrishk 本地 `Description` 独立由本地管理；未来如返回 Ds Bit 描述须使用 `dsbit_description` 或等价带来源字段并经评审。 |
| C-02 | WO-02 审核披露 / WO-03 合同准备 R01 | 原始 QC 文件原样保留、哈希可追溯、不修改/不截断/不改写；Business API 对外摘要只返回批准的 warning `code`、`warning_count` 和安全处理后的展示信息。该对外摘要属于未来 WO-04 API-05 合同，**不属于 WO-03 API-01～04**。 |
| F-01 | WO-03 合同准备审核发现 | WO-03 API-01～04 不提前暴露 Parser Run ID 或 Run 摘要字段；从 API-03/04 移除 `current_parser_run_id`、`parse_status`、`qc_status`。Parser Run 摘要、历史 Run 列表及 Artifact 元数据均留给 WO-04。 |
| F-02 | WO-03 合同准备审核发现 | 首期 API-04 移除 `file_sha256`；该哈希仍保留在 Ds Bit 内部版本完整性和未来正式来源 pin 追溯中，不通过 WO-03 对外响应提供。 |

## 4. 状态边界（决策后保持不变）

| 事项 | 当前状态 |
|---|---|
| D-01～D-08 | `OWNER_DECIDED` |
| D-02 最终格式 | `OWNER_DECIDED`（`prd_` + 26 位大写 Crockford Base32，128-bit CSPRNG） |
| D-13 | `OWNER_DECIDED` |
| D-14 | `OWNER_DECIDED` |
| D-09～D-12、D-15、D-16 | 仍未决：`OWNER_DECISION_REQUIRED`（按阶段处理；D-09 在 WO-04 前；D-10/D-11 可在 WO-05 前；D-12 在 WO-06 前独立审议；D-15 在前台集成分支建立前；D-16 在真实 Provider/真实数据验收前） |
| 最终合同审核包整理 | `AUTHORIZED_TO_PREPARE`（仅形成审核材料） |
| Business API v1 合同冻结 | **`NOT_GRANTED`** |
| `WO-03` 实施批准 | **`PROPOSED_NOT_APPROVED`** |
| 数据库投影及迁移 | **`NOT_GRANTED`** |
| OAuth / Keycloak / Scope / ACL 配置变更 | **`NOT_GRANTED`** |
| 集成编码、源码修改、生产写入、部署 | **`NOT_GRANTED`** |
| 业务源仓库远程 Push | **`NOT_GRANTED`** |
| 正式参数 | 当前保持 0；无模型/表/API；Formal Parameter 发布未授权 |

**明确声明**：本记录确认的是设计裁定与错误/版本/标识合同规则，不构成 Business API v1 合同冻结，不批准 WO-03 编码、数据库投影、OAuth/Keycloak/Scope 配置、生产写入、部署或业务源仓库远程 Push。

## 5. 参考

- WO-02 审核包：`esanwu-bot/morrishk-site-upgrade-review` 分支 `review/20261230-wo-morrishk-dsbit-integration-contract-security-01`，提交 `522ea06f90c1decd580450058cfcbc8bd85f4bd3`。
- WO-03 合同准备审核包：同仓库分支 `review/20261230-wo-morrishk-dsbit-wo03-contract-prep-01`，提交 `4b1d80a49f2b0120a50da85ac92b41d81d87df1d`。
- 同包 `WO02_CLARIFICATION_R02.md`、`WO03_FINAL_CONTRACT_CANDIDATE_API01-04.md`、`WO03_CONTRACT_TEST_ACCEPTANCE_MATRIX.md`、`CHANGE_LOG_R02.md`。