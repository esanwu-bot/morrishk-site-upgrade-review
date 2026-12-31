# WO-MORRISHK-DSBIT-WO03-WO04-LOCAL-IMPLEMENTATION-01 — 阶段 A 只读准备检查报告

| 字段 | 内容 |
|---|---|
| 工单 | `WO-MORRISHK-DSBIT-WO03-WO04-LOCAL-IMPLEMENTATION-01` v1.0 |
| 检查阶段 | 阶段 A：只读准备检查 |
| 检查日期 | 2026-12-31（Asia/Shanghai） |
| 阶段 A 授权 | `GRANTED`（仅限只读准备检查） |
| 工单状态 | `PROPOSED_NOT_APPROVED` |
| 阶段 B 本地实施 | `NOT_GRANTED` |
| 执行结论 | `COMPLETED_PENDING_OWNER_REVIEW` |
| 阶段 B 可执行性 | **`BLOCKED_CONTRACT_GAP`** |
| 任务性质 | 阶段 A 只读检查结果与 Owner 决策请求；不是 Owner 验收、不是合同冻结、不是阶段 B 实施授权 |

> 本报告不自行登记 `OWNER_ACCEPTED`、`OWNER_APPROVED`、`OWNER_FROZEN` 或 `EFFECTIVE`。状态仅为阶段 A 执行完成、提交 Owner 审阅：`COMPLETED_PENDING_OWNER_REVIEW`。

## 1. 执行摘要

**结论：S2 的本地工程结构可复用，但 WO-04 的三项接口目前都没有可执行的冻结契约，阶段 B 不得启动。**

1. **R03 明确只覆盖 API-01～04，不定义 API-05、API-06、历史 Parser Run 列表或六类 Artifact 元数据。** R03 将 Parser Run 摘要、历史 Run 列表、分页、排序、状态过滤及 Artifact 元数据全部留给 WO-04，并要求未来 WO-04 另定义 opaque 标识与合同。
2. **审核仓库中未发现 WO-04 的合同或审核包。** 本地已存在的审核分支与 `reviewer_packets/` 目录中，最新相关材料是 S2 API-01～04 审核包；没有 WO-04/API-05/API-06/Parser Run 历史的冻结配套文件。
3. **WO-02 设计材料不是冻结契约。** `03-business-api-contract-draft.md` 与 `05-six-artifacts-access-contract.md` 均标注 `DESIGN_PROPOSAL`；WO-02 交付只是 `OWNER_ACCEPTED_WITH_DISCLOSURE`，不构成合同冻结。D-09（Artifact Metadata/Content 权限与校验）在现有决策与 R03 检查清单中仍为 `OWNER_DECISION_REQUIRED`，且原计划要求在 WO-04 前明确。
4. **六类 Artifact 的内部名称可以从已验收源码核实，但公开 API 定义不能核实。** 内部 `DocumentArtifact.artifact_type` 确有六类枚举；内部状态有三值，且存在 `file_size_bytes`、`file_sha256`、`media_type` 等字段，但 WO-02 草案中的对外字段 `size_bytes`、`sha256`、`mime_type`、`status_reason`、`manifest_role`、`integrity` 等并未作为冻结合同确认，部分字段在内部模型中不存在。按工单 §2.2 的明确限制，Agent 不得自行推断或补齐，**API-06 处于契约阻塞状态**。
5. **API-05 与历史查询同样缺少冻结契约。** 现有资料只有 WO-02 设计草案与已取代的 WO-04 草案；草案中的路径、参数、字段、Scope 细节及与内部模型不一致的字段不能作为实施依据。**API-05 和历史查询也处于契约阻塞状态。**
6. **数据模型与关联路径本身已核实，可支撑后续契约落地后的最小实现。** `ParserRunRecord.version_id` 需通过 `DocumentRecord` 的版本来反查关联文档；`DocumentArtifact` 同时带 `document_id`、`version_id`、`parser_run_id`；可见性沿用产品 `L6 + SYNCED + CONFIRMED-active` 三闸门与 active 产品-文档关联。现有 S2 本地结构、DTO 白名单、错误 envelope、cursor 编码、合成 verifier 和边界测试方式可复用。
7. **阶段 A 未修改业务源码或测试，未连接数据库，未修改认证/配置，未执行 Push/Merge/Deploy。**

## 2. 固定基线

| 对象 | 基线 |
|---|---|
| 正式工单归档 | `E:\workspace\.scratch\wo-morrishk-dsbit-wo03-wo04-local-01\WO-MORRISHK-DSBIT-WO03-WO04-LOCAL-IMPLEMENTATION-01_v1.0_RECEIVED.md`，SHA-256 `78fc3447b51a093fa983e83dac51e385c812940c2c8c812fbee13dff2d55d796` |
| R03 冻结合同基准 | 审核仓库分支 `review/20261230-wo-morrishk-dsbit-wo03-contract-clarification-r03-01`，提交 `e84940b0b5b98c395b1302c3e30cc76e0cfc9c39`，Owner 状态 `OWNER_FROZEN`；文件 `WO03_FINAL_CONTRACT_CANDIDATE_API01-04_R03.md`，SHA-256 `547170dccb28e37e9de103205c68e367c56c5da3b857d9fab87fd4492d748f8b` |
| S2 业务源码 | 工作树 `E:\workspace\.scratch\dsbit-admin-wo03-s2-api01-04`，分支 `feat/wo-morrishk-dsbit-wo03-s2-api01-04`，HEAD `5d7444646ca5a8b0efdbf0f9560aa6e4b0552117`，父提交 `35a8e8c6fe96869fb3b886d0abaa67945f903160`，工作树干净 |
| S2 审核仓库 | 工作树 `E:\workspace\.scratch\morrishk-dsbit-wo03-s2-api01-04-review`，HEAD `570cfbaff9d35d63119479baf4d6a2fc7843846d`，当前分支 clean |
| S2 Owner 验收 | `OWNER_ACCEPTED_WITH_DISCLOSURE`；记录 `E:\workspace\.scratch\wo-morrishk-dsbit-wo03-s2-api01-04-owner-acceptance-01\OWNER_ACCEPTANCE_RECORD.md` |
| WO-02 设计交付 | 审核提交 `522ea06f90c1decd580450058cfcbc8bd85f4bd3`；`OWNER_ACCEPTED_WITH_DISCLOSURE`，合同未冻结 |

**关于 R03 历史标注的说明**：R03 文件正文头部仍保留 `FINAL_CONTRACT_CANDIDATE_FOR_OWNER_REVIEW / NOT_FROZEN` 历史标注（S2 披露 `D-S2-07` 已记录）；本次按既有执行基准将提交 `e84940b0b5b98c395b1302c3e30cc76e0cfc9c39` 视为 `OWNER_FROZEN`。该差异不影响 R03 对范围的明确限定：**其合同范围仍仅限 API-01～04**。

## 3. 可执行性结论

| 检查维度 | 结论 | 说明 |
|---|---|---|
| S2 源码结构与测试结构复用 | **可复用** | S2 仅新增 4 个文件、0 修改既有文件；本地 FastAPI 适配与 `business_read` 内部包分离，边界测试与 DTO 白名单测试可延续 |
| Parser Run / Artifact 内部数据模型 | **已核实** | 六类 Artifact 内部枚举、Run 与 Version/Document 的关联字段、Artifact 与 Run/Document/Version 的关联字段均存在 |
| Parser Run 历史关联路径 | **已核实，但契约未定义** | 可按 `version_id -> DocumentRecord -> ProductDocumentLink -> visible Product` 反查；历史端点、排序、可见性和响应字段没有冻结依据 |
| API-05 冻结契约 | **BLOCKED** | R03 不定义；WO-02 草案非冻结；内部模型与草案字段不一致；外部 opaque Run ID 未定义 |
| API-06 冻结契约 / 六类 Artifact 公开定义 | **BLOCKED** | R03 仅保留 Scope 名称、不定义端点；六类内部名称不等同于六类公开字段/状态合同；D-09 未决 |
| Parser Run 历史查询冻结契约 | **BLOCKED** | R03 明确不定义历史 Run 列表；仅 WO-02 草案提及“补充未来端点合同” |
| 阶段 B 本地实施 | **BLOCKED_CONTRACT_GAP** | 须先由 Owner 解决 D-09 并冻结 WO-04 合同，再另行授予阶段 B |

## 4. 契约依据核对

### 4.1 R03 的明确边界

R03 `WO03_FINAL_CONTRACT_CANDIDATE_API01-04_R03.md` 的相关原文结论：

| 位置 | 原文要点 | 对 WO-04 的影响 |
|---|---|---|
| 第 38 行（D-06） | “本合同仅覆盖 API-01～04；不定义 Parser Run 摘要、历史 Run 列表、Artifact 元数据” | API-05、API-06、历史查询均无 R03 字段/端点依据 |
| 第 47 行（C-02） | “C-02 的对外摘要结构仅适用于未来 WO-04 API-05，不属于 WO-03 API-01～04” | 仅说明 QC warnings 摘要的原则方向；具体响应结构未定义 |
| 第 48 行（F-01） | WO-03 API-01～04 移除 `current_parser_run_id`、`parse_status`、`qc_status` | 解析/QC 信息整体留给 WO-04，不能从 API-01～04 既有字段推断 |
| 第 85 行 | “API-05/06（Parser Run 摘要、六类 Artifact 元数据）与历史 Parser Run 列表、分页、排序、状态过滤——WO-04” | 明确归 WO-04，但仅分配范围，未给合同 |
| 第 156 行 | “未来 WO-04 如需对外提供 Run 摘要/资源，须另定义 opaque 标识与合同” | `parser_run_id` 是否可直接对外、格式如何，均未确定 |
| 第 179 行 | “`product.artifact.read` 保留给未来 WO-04 API-06；本文件不定义其端点” | 只有 Scope 名称被预留，API-06 路径、字段、状态均未定义 |
| 第 534 行 | “D-09～D-12 后置阶段未决” | D-09 在 WO-04 前待决，阻断 Artifact 元数据合同 |

R03 仅提供了通用约定（第 193～247 行：无 body、`limit` 1–50、cursor、`Cache-Control: private, no-store`、D-14 错误 envelope/`correlation_id`、403(a)/403(b) 区分等）。这些可作为 WO-04 的通用基线，但**不能替代** API-05、API-06、历史查询各自的端点、Scope 映射、响应字段、状态枚举、排序和对象可见性合同。

### 4.2 审核仓库与“已冻结配套材料”检查

对本地审核仓库工作树 `E:\workspace\.scratch\morrishk-dsbit-wo03-s2-api01-04-review` 做只读检查：

- `refs/heads` 与 `refs/remotes` 中未发现匹配 `wo04`、`api-05`、`api05`、`parser-run`、`parser_run` 的分支；
- `reviewer_packets/` 下未发现名称匹配 `WO04`、`WO-04`、`API-05`、`API-06` 的审核包；最新相关目录为 `20261231_WO-MORRISHK-DSBIT-WO03-S2-API-01-04-LOCAL-IMPLEMENTATION-01`；
- R03 审核包文件仅有 `WO03_FINAL_CONTRACT_CANDIDATE_API01-04_R03.md`、`WO03_CONTRACT_CLARIFICATION_R03.md`、`WO03_CONTRACT_TEST_ACCEPTANCE_MATRIX_R03.md`、`CHANGE_LOG_R03.md` 及请求/哈希文件，没有 API-05/06 或历史 Run 的合同正文。

**结论：在当前已核对的本地审核仓库范围内，不存在 WO-04 的冻结契约或冻结配套材料。**

### 4.3 WO-02 设计草案与 Owner 决策状态

| 材料 | 状态 | 不能作为冻结契约的原因 |
|---|---|---|
| `03-business-api-contract-draft.md` 第 277～388 行 | `DESIGN_PROPOSAL` | 草案给出 API-05 `GET /parser-runs/{parser_run_id}`、API-06 `GET /parser-runs/{parser_run_id}/artifacts`，但文件明确为设计草案；响应字段含内部模型没有的 `updated_at`、`data_version` |
| `05-six-artifacts-access-contract.md` | `DESIGN_PROPOSAL` | 第 8 行明确性质为产物访问合同草案；第 34～53 行字段表是建议，不是 R03 冻结内容 |
| `09-owner-decisions-and-followup-workorders.md` | 设计建议/待决清单 | D-09 标为阻断 WO-04 的待决项；历史 Run 查询仅说“若后台需要……在 WO-04 前补充明确未来端点合同并重新评审”，没有现成合同 |
| `D01-D14_OWNER_DECISION_RECORD.md` | D-01～D-08、D-13、D-14 已 `OWNER_DECIDED` | 第 101 行明确 D-09～D-12、D-15、D-16 仍 `OWNER_DECISION_REQUIRED`，其中 D-09 在 WO-04 前处理 |

此外，之前准备的 `WO-MORRISHK-DSBIT-WO04-API-05-06-PARSER-RUN-HISTORY-LOCAL-READ-IMPLEMENTATION-01` 草案已被正式工单取代，不作为本次依据；其推荐默认、路径或字段不能继承。

## 5. API-05 契约缺项

| 合同要素 | 冻结依据现状 | 阶段 B 影响 |
|---|---|---|
| Method / Path | R03 未定义；仅 WO-02 草案建议 `GET /parser-runs/{parser_run_id}` | 路径不能确定 |
| Scope | R03 未为 API-05 定义端点映射；D-07 仅指出 `product.document.read` 覆盖“文档、文档版本及未来约定范围内的解析摘要” | Scope 映射需冻结 |
| 关联/查询条件 | 未定义按 `parser_run_id` 单资源查询，还是按 Document/Version 关联查询 | 查询入口无法确定 |
| 外部标识 | R03 第 156 行要求 WO-04 另定义 opaque 标识与合同；内部 `ParserRunRecord.parser_run_id` 为内部追溯标识 | 是否直接暴露 `ar-...`、格式校验、是否新建 opaque 标识均未定 |
| 响应字段白名单 | R03 未定义；C-02 仅给出 QC warnings 摘要原则；WO-02 草案含 `parser_run_id`、`document_id`、`version_id`、`run_status`、`failed_stage`、`qc_summary`、`counts`、`parser_version`、`requested_mpn`、`started_at`、`finished_at`、`updated_at`、`data_version` 等 | 不得自行采用草案字段；特别是内部 `ParserRunRecord` 没有 `updated_at` 和 `data_version` |
| QC 摘要结构 | 仅原则：批准 warning `code`、`warning_count` 和安全展示信息；具体字段名、warning 对象结构、脱敏规则未冻结 | 无法实现合法摘要响应与 DTO 白名单 |
| 分页/排序 | WO-02 草案为单资源“不适用”；但正式工单要求“支持契约规定的分页、排序和关联关系”，需契约明确是否确为单资源 | 无法确定是否实现列表分页/排序 |
| 资源不存在/不可见/关联异常 | 可沿用 D-14 通用 envelope/403(b) 原则；但非法 ID、未知 Run、Run 不属于可见 Document/Version、关联异常的具体映射未冻结 | 错误语义无法逐项验证 |
| 依赖不可用 | R03/D-14 有通用 503 `DEPENDENCY_UNAVAILABLE`；端点的错误场景边界未冻结 | 只能沿用通用错误类型，不能自定端点语义 |
| 内部字段排除 | 已知内部模型含路径、`run_dir`、`error_message`、`run_metadata`、parser 指纹/commit 等；公开白名单未冻结 | 无法完成“不返回未定义/内部字段”的契约测试 |

## 6. API-06 与六类 Artifact 契约缺项

### 6.1 已核实的内部模型事实

来自 S2 已验收源码 `admin/src/dsbit_admin/models.py`：

- `DocumentArtifact`（第 386～418 行）：
  - `artifact_type` 的 `Literal` 有六类：`SOURCE_PDF`、`DERIVED_PDF`、`PARSE_JSON`、`PARSE_PARQUET`、`QC_REPORT`、`RUN_MANIFEST`。
  - `artifact_status` 内部值：`REGISTERED`、`NOT_PRODUCED_BY_STAGE_B1`、`NOT_PRODUCED`。
  - 关联字段：`document_id`、`version_id`、`parser_run_id`（可空）、`source_artifact_id`（可空）。
  - 其他内部字段包括 `artifact_id`、`file_id`、`original_filename`、`source_relpath`、`source_origin_path`、`storage_relpath`、`file_sha256`、`file_size_bytes`、`media_type`、`schema_version`、`record_count`、`created_by`、`created_at`。
  - 模型注释明确：`storage_relpath` 与 `source_origin_path` 是内部定位/来源信息，不得由普通 API 响应返回。
  - 内部模型中**不存在** `status_reason`、`manifest_role`、`integrity` 字段；也不存在对外命名 `size_bytes`、`sha256`、`mime_type`。

### 6.2 六类 Artifact 的内部名称与公开定义状态

| 内部 `artifact_type` | 内部模型事实 | 冻结的公开定义 |
|---|---|---|
| `SOURCE_PDF` | 枚举存在；`parser_run_id` 可为空；有 `document_id`、`version_id` | **未定义**；草案给出元数据字段，但不是冻结契约 |
| `DERIVED_PDF` | 枚举存在；内部状态可为 `NOT_PRODUCED_BY_STAGE_B1` 或 `NOT_PRODUCED` | **未定义**；公开是否映射为 `NOT_PRODUCED + status_reason` 未冻结 |
| `PARSE_JSON` | 枚举存在；可有 `parser_run_id`、`file_sha256`、`record_count` 等内部字段 | **未定义** |
| `PARSE_PARQUET` | 枚举存在；可有 `record_count`、`schema_version`、`file_size_bytes` 等内部字段 | **未定义** |
| `QC_REPORT` | 枚举存在；内部文件与 Run 关联 | **未定义**；QC 报告元数据与摘要边界未冻结 |
| `RUN_MANIFEST` | 枚举存在；内部模型没有 `manifest_role` 字段 | **未定义**；`ROOT`/`INTERNAL` 角色如何派生或存储未冻结 |

### 6.3 API-06 合同要素缺项

| 合同要素 | 现状 | 阶段 B 影响 |
|---|---|---|
| Method / Path | R03 不定义；WO-02 草案建议 `GET /parser-runs/{parser_run_id}/artifacts` | 路径不能确定 |
| Scope | R03 仅保留 `product.artifact.read` 名称并明确“不定义其端点” | 端点与 Scope 映射未冻结 |
| 六类公开字段白名单 | 无冻结清单；内部/草案命名不一致 | 无法满足“六类数据均执行 DTO 字段白名单核对” |
| 状态枚举 | 内部三值；草案建议对外二值 `REGISTERED`/`NOT_PRODUCED` 并将理由放入 `status_reason`；未冻结 | 不能自行确定映射 |
| 关联规则 | `DocumentArtifact` 有 `document_id`、`version_id`、可空 `parser_run_id`；但 API-06 是否按 Run 返回、是否包含 `parser_run_id` 为空且属于 Version 的 `SOURCE_PDF`、如何校验 Document/Version/Run 一致性未冻结 | 关联过滤结果不确定 |
| Query 参数 | 草案建议 `artifact_type`、`verify`、`limit`、`cursor`；均未冻结 | 不能自行新增参数 |
| `verify` / `integrity` | D-09 未决；本地工单明确“不读取 Artifact 内容”，但验证文件存在/哈希与读取内容、存储访问的边界需 Owner 明确 | `verify=true` 是否允许、返回什么均不能定 |
| 分页/排序 | 无冻结排序键、顺序或默认 limit 规则 | 无法编写可验收的分页/排序测试 |
| 对象可见性与资源错误 | R03/现有 S2 只覆盖产品、文档、版本；Artifact 是否必须经 active 产品-文档关联、Run 关联异常返回 403(b) 还是 503 未冻结 | 隐藏资源与错误测试无基准 |
| 禁止内容/内部字段 | 原则明确不返回内容、原始二进制、下载地址、内部路径；但完整白名单未冻结 | 不能完成逐类 DTO 白名单核对 |

## 7. Parser Run 历史查询契约缺项

R03 第 85 行将“历史 Parser Run 列表、分页、排序、状态过滤”分配给 WO-04；D-06 要求 WO-04 明确“按版本查询 Run 的分页、排序和状态过滤”；但 R03 没有定义任何历史端点。WO-02 草案只在 D-06 中提到未来可补充 `GET /document-versions/{version_id}/parser-runs` 或等价端点，并明确需重新评审。

| 合同要素 | 现状 | 阶段 B 影响 |
|---|---|---|
| Method / Path | 未定义；草案仅为“`/document-versions/{version_id}/parser-runs` 或等价” | 不能编码路由 |
| 关联键 | 未定义以 `version_id` 单独查询，还是要求 `document_id` + `version_id` 双重校验 | 无法确定父资源校验与错误语义 |
| Scope | 未定义；D-07 方向可能归 `product.document.read`，但无冻结点映射 | 不能确定权限检查 |
| 调用方隔离 | 未定义历史 Run 是否仅 Admin BFF 可读、是否沿用独立 Admin Client + 服务端 allowlist、前台 BFF 是否只能看当前版本 Run | 无法实现历史可见性 |
| 响应字段 | 未定义；是否返回 `version_id`、`is_current`、`is_archived`、`run_status`、QC 摘要等均未冻结；草案字段同样包含模型不存在的 `updated_at`/`data_version` | 无法定义 DTO |
| `ARCHIVED` / 历史版本处理 | R03 定义 `DocumentVersion.is_archived` 为独立属性，但历史 Run 响应如何标记、归档版本 Run 是否返回、前台/Admin 差异未冻结 | 无法满足“ARCHIVED 等已定义状态”的契约测试 |
| 分页/排序 | 无冻结排序键（如 created_at/started_at/parser_run_id 的方向）或边界 | 无法实现/验收分页与顺序 |
| 状态过滤 | D-06 要求 WO-04 明确过滤状态，但状态集合（`run_status`、`failed_stage`、`qc_status` 或组合）未冻结 | 不能自行新增过滤条件 |
| 隐藏资源/错误语义 | 通用 D-14 可沿用；版本不存在、版本不属于文档、文档无 active 可见产品关联、管理历史无权等具体映射未冻结 | 无法固定 403(a)/403(b)/503 测试预期 |
| 历史保留与只读边界 | R03 第 142 行要求不物理删除旧版本、Run、Artifact；正式工单要求历史查询不触发写入/状态变化 | 只读原则明确，但端点级验证需先有契约 |

## 8. 数据模型与关联路径核查

### 8.1 已验证的关联路径

1. `ParserRunRecord`（`models.py` 第 421～451 行）通过 `version_id` 关联版本，**没有 `document_id` 字段**。查询某个 Run 的文档归属时，必须：
   - 从 `DocumentRecord.versions` 中找到 `version_id` 所在文档；
   - 或先在存储层按 `version_id` 找到文档，再校验 Run 与 Version/Document 的一致性。
2. `DocumentRecord`（第 369～383 行）保留 `versions` 与 `current_version_id`。当前版本指针为 `current_version_id`；现有 `ProductCatalogReadService._resolve_current_version`（`service.py` 第 196～205 行）在指针为空时返回 `None`，在指针指向不存在的版本或指向非 `VALID`/已归档版本时返回 `DEPENDENCY_UNAVAILABLE`（503），不返回不确定当前版本。
3. `DocumentArtifact`（第 386～418 行）同时有 `document_id`、`version_id`、可空 `parser_run_id`。查询时需校验 Artifact 与 Run 的版本/文档归属一致；但 `parser_run_id=None` 的 Artifact（例如版本级 `SOURCE_PDF`）是否纳入某个 Run 的 API-06 结果，尚无合同规则。
4. 产品-文档可见性：`ProductDocumentLink`（`models.py` 第 528～542 行）中 `unlinked_at is None` 为 active；`product_documents` 是产品-文档关联权威。现有 `ProductCatalogReadService.list_versions`（`service.py` 第 457～508 行；对象可见性校验见第 480～502 行）在判断文档可见时要求文档至少有一条 active link 指向一个通过三闸门可见的产品，且 unlinked 历史不扩宽可见性。
5. 三闸门：`business_read/visibility.py` 第 20～29 行 `passes_product_visibility` 检查 `lifecycle_stage == L6`、`last_publication_sync == "SYNCED"`、identity 存在且 `active is True` 且 `identity_state == CONFIRMED`；`select_visible_identity` 在缺失、非 CONFIRMED 或多 active 身份歧义时返回不可见。

### 8.2 现有只读边界与存储方法

- `AdminStore` / `InMemoryAdminStore` 已有只读方法：
  - `get_parser_run(parser_run_id)`（`store.py` 第 694～697 行）；
  - `list_parser_runs(version_id=None)`（第 699～705 行），内存实现排序为 `(created_at, parser_run_id)` 升序；
  - `get_artifact(artifact_id)`（第 812～815 行）；
  - `list_artifacts(document_id=None, version_id=None, parser_run_id=None)`（第 817～832 行），内存实现排序为 `(created_at, artifact_type, artifact_id)`。
- 这些排序与过滤只是内部 store 的现有行为，**不是冻结 API 合同排序**；历史查询分页/排序仍需 Owner 冻结。
- `business_read/store_reader.py` 的 `CatalogReader`/`StoreCatalogReader` 当前只暴露产品、身份、关联、文档读取；没有 Run/Artifact 读取方法。
- `business_read/postgres_reader.py` 目前只实现 `list_products`、`list_identities`、`list_links`、`get_document`，没有 `parser_runs` 或 `artifacts` 的显式列 SELECT；本阶段 LOCAL 实施不应连接数据库，也不应执行该适配器。
- S2 服务 `ProductCatalogReadService` 通过继承/复用的内部 helper 提供 `_require_scope`、`_audit`、`_validate_limit`、`_decode_cursor`、`_visible_product_and_identity` 等能力；新的 Run/Artifact 读取服务应复用这些可见性与审计路径，不得绕过既有查询层。

## 9. 最小文件变更建议（仅在契约冻结且阶段 B 获授权后）

**推荐方案：新增 6 个文件，0 修改 S2 已验收文件。** 该方案保持 API-01～04 的已验收源码与行为不变，并满足 `admin/tests/test_wo03_s1_regression_boundary.py` 对 `business_read` 包内不得出现 FastAPI/APIRouter 的边界。

| 文件 | 类型 | 建议职责 |
|---|---|---|
| `admin/src/dsbit_admin/business_read/wo04_models.py` | 新增 | API-05、API-06、历史查询的严格 DTO 与枚举白名单；完全按冻结契约定义；不含 FastAPI；不复用内部 ORM 行直接序列化 |
| `admin/src/dsbit_admin/business_read/wo04_reader.py` | 新增 | 只读适配层：包装注入的 store/reader，暴露既有 catalog 读取方法与 `get_parser_run`、`list_parser_runs`、`list_artifacts` 等只读方法；无写入、无数据库连接 |
| `admin/src/dsbit_admin/business_read/wo04_service.py` | 新增 | 复用 `ProductCatalogReadService` 的 settings/audit/cursor/visibility helper；实现 API-05、API-06、历史查询的本地只读逻辑与可见性校验 |
| `admin/src/dsbit_admin/business_api_v1_local_wo04.py` | 新增 | 复用 S2 本地 app 工厂/认证/错误 envelope/cursor 解析 helper，在本地 app 上注册 API-05/06/历史路由；不修改 `business_api_v1_local.py`，不挂载生产 `app.py` |
| `admin/tests/wo04_helpers.py` | 新增 | 合成数据 fixture：六类 Artifact、内部状态、Run 历史、当前/历史/归档版本、隐藏/解绑文档、关联异常、Admin/前台 BFF 合成 token |
| `admin/tests/business_read/test_wo04_local_api.py` | 新增 | HTTP 契约、六类 DTO 字段白名单、分页/排序、隐藏资源、错误 envelope/`correlation_id`、只读边界、API-01～04 回归 smoke |

**需要单独列出的可选共享调整（仅在独立复核要求复用既有 reader 协议时）**：
- `admin/src/dsbit_admin/business_read/store_reader.py`：仅追加只读 Run/Artifact 读取代理方法；
- `admin/src/dsbit_admin/business_read/repository.py`：仅追加对应的只读委托方法；
- 如未来真实接入阶段需要 PostgreSQL 适配，另行评审 `postgres_reader.py` 的显式列 SELECT/READ ONLY 适配，**本阶段不实施、不连接数据库**。

**明确不修改**：`admin/src/dsbit_admin/app.py`、认证核心、v4 API、已验收的 `business_api_v1_local.py` 现有 API-01～04 行为、`service.py`/既有 DTO 既有行为、业务源码远程分支。

## 10. 阶段 B 测试设计（合同冻结后执行）

| 范围 | 至少覆盖的测试 | 当前状态 |
|---|---|---|
| API-05 | 合法摘要响应；无记录/未知关联；不可见资源与隐藏资源响应；非法参数、limit/cursor/排序边界（如契约确认存在分页/排序）；错误响应及 `correlation_id`；不返回未定义或内部字段 | 待契约冻结后实施 |
| API-06 | 六类 Artifact 元数据响应；各类与 Document、Version、Parser Run 的关联；不存在/不可见/错误关联；分页、排序和边界；不返回内容或未授权字段；六类分别执行 DTO 字段白名单核对 | 待六类公开定义及 D-09 冻结后实施 |
| Parser Run 历史 | 多条历史记录的顺序和分页；历史版本与当前版本关联；`ARCHIVED`/`is_archived` 等已定义状态；不可见资源不泄漏；查询前后内存/存储快照一致，不触发写入或状态变化 | 待历史查询合同冻结后实施 |
| 回归与工程验证 | API-01～04 原有测试全部通过；`tests/business_read` 回归通过；完整非 PostgreSQL 套件通过；`compileall` 通过；查询路径无写入行为；保留原始日志与退出码 | 阶段 B 执行时留存 |

**测试纪律**：不要求、也不得为完成测试连接真实 PostgreSQL；测试必须使用合成数据与本地合成 verifier；不得把本地 mock/合成结果记为真实 DB 或生产集成结果。

## 11. Owner 决策清单（解除阻断所需）

| 编号 | 需 Owner 明确/冻结的事项 | 阻断范围 |
|---|---|---|
| D-WO04-01 | 是否批准编制并冻结 WO-04 API 合同补充（至少覆盖 API-05、API-06、Parser Run 历史查询），作为阶段 B 的唯一契约基准；R03 继续作为已冻结的 API-01～04 基线不被改写 | 全部三项接口 / 阶段 B 启动前提 |
| D-WO04-02 | 决定 D-09（Artifact Metadata/Content 权限与校验）：首期仅元数据、内容不开放；明确 `verify` 是否纳入、本地阶段是否禁止 `verify=true` 及 `integrity` 语义 | API-06 |
| D-WO04-03 | 冻结六类 Artifact 的公开定义：名称、字段白名单、状态枚举与 `status_reason`/`manifest_role`/`integrity` 的映射；明确 `size_bytes`/`sha256`/`mime_type` 等字段命名及与内部模型的对应规则 | API-06 / 六类 DTO 核对 |
| D-WO04-04 | 冻结 API-05 的外部 opaque `parser_run_id` 规则、关联查询方式、响应字段及 QC 摘要结构；明确草案中内部模型不存在的 `updated_at`/`data_version` 是删除、保留还是派生 | API-05 |
| D-WO04-05 | 冻结 API-05/06 路径、Scope 映射、Query 参数、分页/排序/过滤规则（含 API-05 是否单资源、API-06 是否支持 `artifact_type`、是否无 `verify`） | API-05 / API-06 |
| D-WO04-06 | 冻结 Parser Run 历史查询端点、Document/Version 关联键、调用方隔离与 Admin BFF allowlist 规则、响应字段、当前/历史/归档标记、分页/排序/状态过滤 | 历史查询 |
| D-WO04-07 | 冻结 Run/Artifact 的对象可见性与异常语义：active visible product link、历史/归档/解绑文档、`parser_run_id` 为空的 Artifact、关联不一致（403(b) 与 503 的边界）、malformed ID 的 400 语义 | API-05 / API-06 / 历史查询 |
| D-WO04-08 | 在上述合同冻结并复核后，另行授予阶段 B 本地实施授权；当前授权仍为 `NOT_GRANTED` | 阶段 B 执行 |

## 12. 阶段 A 授权边界执行说明

本次阶段 A 仅执行以下只读动作：

- 读取正式工单、R03 交付文件、WO-02 设计交付、Owner 决策/验收记录、S2 源码与测试文件；
- 运行只读 `git status`、`git log`、`git rev-parse`、`git diff`、`git for-each-ref` 以及目录/哈希只读检查；
- 在 `E:\workspace\.scratch\wo-morrishk-dsbit-wo03-wo04-local-01\` 生成本报告及校验清单。

未执行：

- 未修改任何业务源码或测试文件；
- 未修改 `E:\workspace\.scratch\dsbit-admin-wo03-s2-api01-04` 工作树；
- 未连接或操作任何数据库；未设置或读取真实连接 URL；未创建/修改角色、ACL、`pg_hba.conf`、认证或配置；
- 未修改 Keycloak/OAuth/Scope/JWKS/Issuer/Audience/生产 Allowlist；
- 未开始 API-05/API-06/历史查询实现；
- 未 Push、Merge、部署或进行真实系统联调；
- 未修改或推送审核仓库工作树。

只读检查时状态：
- 业务源码工作树 `feat/wo-morrishk-dsbit-wo03-s2-api01-04` clean，HEAD `5d7444646ca5a8b0efdbf0f9560aa6e4b0552117`；
- 审核仓库工作树 clean，HEAD `570cfbaff9d35d63119479baf4d6a2fc7843846d`。

## 13. 未完成事项与披露

1. **核心阻塞**：API-05、API-06、Parser Run 历史查询均缺少冻结契约；阶段 B 未启动，不能提交任何接口实现或测试结论。
2. **D-09 未决**：Artifact Metadata/Content 权限、`verify` 与校验语义尚未获 Owner 决定。
3. **六类 Artifact 公开定义缺失**：内部六类枚举是已验收源码事实，但公开字段/状态/关联/排序合同未冻结；WO-02 草案字段与内部模型存在差异，未自行补齐。
4. **历史查询合同缺失**：历史查询端点、调用方隔离、响应字段、排序/分页/状态过滤均无冻结依据。
5. **审核仓库检查范围**：本次仅核对本地审核仓库工作树及已获取 refs，未执行远程 fetch；不能排除远程后续存在新提交，但当前 S2 Owner 验收基线与 R03 基线仍为本次已核实基线。
6. **未验证事项**：未进行任何真实数据库、真实认证、网络、生产部署或运行时验证；本报告只度对源码、历史交付文档和 Git 元数据完成只读核对。

## 14. 阶段状态声明

| 事项 | 状态 |
|---|---|
| 阶段 A 只读准备检查 | **`COMPLETED_PENDING_OWNER_REVIEW`** |
| 阶段 B 本地实施 | `NOT_GRANTED`（且当前为 `BLOCKED_CONTRACT_GAP`） |
| WO-04 工单整体 | `PROPOSED_NOT_APPROVED` |
| 真实数据库接入 | `NOT_GRANTED` |
| 生产集成与部署 | `NOT_GRANTED` |
| Owner 验收 / 合同冻结 | 未由本报告作出；需 Owner 单独决定 |
