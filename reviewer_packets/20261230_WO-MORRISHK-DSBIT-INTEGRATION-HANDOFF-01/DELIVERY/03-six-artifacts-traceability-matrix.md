# 03 — R1 六类产物追溯矩阵与接口缺口

| 字段 | 内容 |
|---|---|
| 报告日期 | 2026-12-30（Asia/Shanghai） |
| 核查对象 | Ds Bit Admin 当前样本 `ar-20261228T065201-18149555`（Parser 固定基线 `55852f1`）；分类/登记/读取代码位于 `E:\workspace\.scratch\dsbit-admin-03-dev` HEAD `a97fda1` |
| 本轮实测 | 根 `run_manifest.json` 列出的 23 个文件全部复核 SHA-256 和字节大小：**23/23 匹配，0 缺失，0 不一致**；样本输出目录物理文件 24 个（含根 manifest 自身）；独立复算根 manifest SHA-256 = `f1f31a030da12d31b49743cc175a8ed4c4982f65c53557cbdfe11ff30c98d02c` |
| 本轮未做 | 未连接数据库核对 `document_artifacts` 实际行；未通过 Admin HTTP/verify 接口重新验证；未运行 Parser 或测试；未检查样本以外的生产存储 |
| 关键约束 | 物理文件缺失或未生成时不得伪造；`DERIVED_PDF` 必须记 `NOT_PRODUCED`；数据库有登记行不推断文件一定存在；Business API 不得暴露内部路径、对象存储定位或 Admin 本地存储定位 |

## 0. 证据口径

- **已由文件/代码证实**：本轮直接读取样本目录并复算哈希/大小；直接读取 Ds Bit Admin 分类器、登记器、完整性验证与测试文件。
- **已由测试证实（历史）**：测试目录存在相关测试名称；本轮未执行，不把测试代码存在写成“本轮测试通过”。
- **尚未验证**：当前数据库中的 artifact_id、登记状态、verify 接口实际响应、文件 audit 记录。
- **Agent 推断或建议**：对外接口设计与后续工作拆分。

## 1. 六类产物总表（基于当前样本实测 + 代码分类规则）

| 类型 | 业务用途 | 样本中是否实际生成 | 样本文件/哈希/大小（内部核查用，禁止作为外部路径） | Admin 登记状态与规则（代码证实） | Admin 能力现状 | 对外 Business API 现状 |
|---|---|---|---|---|---|---|
| `SOURCE_PDF` | 原始上传 PDF，版本级源文件 | 是 | `input/source.pdf`；2,762 bytes；SHA-256 `e0a682d1d883232fa2af8101c222b60e1dd1712100c692934abf72c4dba3d55e`；同 Run 内 `parse/<parser_run_id>/source.pdf` 是同哈希副本 | 上传时以版本级登记，`parser_run_id=NULL`；本 Run 分类器把 `input/source.pdf` 归为 SOURCE_PDF、把内部解析目录 `source.pdf` 归为 `DUPLICATE_SOURCE_PDF` 排除；自动登记跳过重复 SOURCE_PDF，不再新建行 | 有版本产物列表、trace、verify、content 下载（内部 AuthZ） | **未暴露**：无 artifact API；`product.read` 不含任何 artifact/路径字段 |
| `DERIVED_PDF` | 由 PDF 解析/处理派生的 PDF（如裁剪、重渲染） | **否** | **无文件、无哈希、无大小、无 locator** | 每次启动新 Parser Run 时，登记器创建一个 `DERIVED_PDF` 占位行：`artifact_type=DERIVED_PDF`、`artifact_status=NOT_PRODUCED`、`parser_run_id=<本次 run>`、`source_artifact_id=<源 PDF>`、`file_id/storage_relpath/sha256/size/media_type/schema/record_count` 均为 null，并带 `not_produced_reason=DERIVED_PDF_NOT_PRODUCED`；若输出目录出现未列入 manifest 的多余 PDF，分类器按 `PARSER_RUN_UNEXPECTED_PDF` fail-closed | 占位行可查询；`download`/`verify` 无内容返回，`not_produced_reason` 明确；不得把占位行当文件 | **未暴露**；后续任何对外展示必须返回 `status=NOT_PRODUCED`，不得给下载链接或假哈希 |
| `PARSE_JSON` | Parser 结构化解析 JSON（文档、页面几何、文本块、表格、候选、边界决策、产品、运行配置、Evidence、Domain、raw/lake manifest、DuckDB 校验、parse log/result） | 是，共 15 个 | 例如 `domain/domain_result.json`：5,530 bytes，SHA-256 `920e6501d0a984b66ab3b35e70a9610a5cd3d09d70fcb3a9488cd4d2ebddd806`；其余 14 个均已按 manifest 核验（见 §2） | 根 manifest 中除 QC、run manifest、Parquet、PDF、排除文件外的 `.json` 归为 `PARSE_JSON`；`media_type=application/json`；有顶层 `schema` 则登记 `schema_version`；`record_count=null`；`file_id`, `storage_relpath` 等只存内部 | 有 artifact metadata/trace/verify/content；`artifact content` 仅在完整性校验通过后返回 | **未暴露**；未来对外若只给摘要/校验状态，也必须去除 `storage_relpath`、`source_origin_path`、`run_dir`、manifest relpath 等内部定位 |
| `PARSE_PARQUET` | 候选/参数分析落地 Parquet | 是，共 2 个 | `lake/candidates.parquet`：16 rows，8,647 bytes，SHA-256 `cfafa1bd545ea411982afb1dc260620346945b00ce1782cdc1d5ea9bfa0093c4`；`lake/parameters.parquet`：3 rows，7,688 bytes，SHA-256 `ec921968a8601b412caa927a744a224b29a825f1c4ae32a9089256294b8124de` | 按 manifest/文件后缀归为 `PARSE_PARQUET`；从 Parquet footer 读取行数，并与解析结果计数/lake manifest 交叉校验；`media_type=application/octet-stream`；`record_count` 为 footer 行数。本次仅核对文件哈希/大小与 lake manifest 声明行数（16、3），未独立解析 Parquet footer | 有 metadata/trace/verify/content | **未暴露**；不得向 Morrishk 暴露本地文件路径或原始 Parquet 下载 |
| `QC_REPORT` | 解析质量/完整性报告 | 是 | `eval/qc_report.json`：3,512 bytes，SHA-256 `49a0c9821d26aad46ed2a04f6037d6042b656e2c046ee6d11162c7c23ae946bf`；`status=PASS_WITH_WARNINGS`；`failures=[]`；2 条 warnings | 根 manifest 中 `eval/qc_report.json` 专门归为 `QC_REPORT`，不归入 `PARSE_JSON`；解析结果、版本摘要、Admin 结果响应展示；`PASS_WITH_WARNINGS` 必须原样保留 | 有 metadata/trace/verify/content；Run 结果与 version `qc_status` 可见 | **未暴露**；未来如提供 QC 摘要，需单独合同，且不得把 warnings 改写成 PASS |
| `RUN_MANIFEST` | Parser 运行清单/哈希根 | 是，共 2 个 | Parser 内部 `parse/ar-20261228T065201-18149555-parse/run_manifest.json`：4,284 bytes，SHA-256 `11156c365d6b46ca7081880af3a6b85884ff0daf7b979f88f3980a95b837eac2`；根 `run_manifest.json`：8,773 bytes，SHA-256 `f1f31a030da12d31b49743cc175a8ed4c4982f65c53557cbdfe11ff30c98d02c` | 根 manifest 及其内部 parser run manifest 归为 `RUN_MANIFEST`；根 manifest 不把自己列入自身 artifacts 数组，由登记器单独追加验证并登记；同时作为整个 Run 的哈希基线 | 有 metadata/trace/verify/content；Run 记录 `run_manifest_relpath/sha256` | **未暴露**；不得对外给出内部 manifest 路径；如提供完整性摘要，只可暴露校验结果/哈希值而非定位 |

### 1.1 当前样本文件分类核算（由代码规则和实测清单计算）

- 根 manifest 的 23 个条目分类：
  - `SOURCE_PDF` 1 个；
  - `PARSE_JSON` 15 个；
  - `PARSE_PARQUET` 2 个；
  - `QC_REPORT` 1 个；
  - `RUN_MANIFEST` 1 个（Parser 内部 `run_manifest.json`）；
  - 排除 3 个：`logs/execution.log`（`EXECUTION_LOG`）、`parse/.../pages/page-0001.png`（`PAGE_RENDER_PNG`，非六类产物，不登记）、`parse/.../source.pdf`（`DUPLICATE_SOURCE_PDF`，同哈希副本不登记）。
- 加上根 `run_manifest.json` 本身：登记计划覆盖 21 个条目（1 SOURCE + 15 PARSE_JSON + 2 PARQUET + 1 QC + 2 RUN_MANIFEST；总数与 23 条清单 - 3 排除 + 1 根 manifest = 21 一致）。
- 新 Run 自动登记时：SOURCE_PDF 已在上传阶段登记，因此不再插入新 SOURCE 行；其余 20 个 REGISTERED 产物 + 1 个 `DERIVED_PDF NOT_PRODUCED` 占位行 = 21 条新登记语义。**实际数据库行数与状态本轮未连接核验，以上为代码规则推算，不是库内实测结果。**

### 1.2 样本内 15 个 `PARSE_JSON` 清单（均通过 manifest 哈希/大小核验）

- `domain/domain_result.json`
- `evidence/evidence.json`
- `input/raw_manifest.json`
- `lake/duckdb_verification.json`
- `lake/lake_manifest.json`
- `parse/ar-...-parse/boundary_decisions.json`
- `parse/ar-...-parse/candidates.json`
- `parse/ar-...-parse/document.json`
- `parse/ar-...-parse/pages/geometry.json`
- `parse/ar-...-parse/product.json`
- `parse/ar-...-parse/run_config.json`
- `parse/ar-...-parse/tables.json`
- `parse/ar-...-parse/text_blocks.json`
- `parse/parse_log.json`
- `parse/parse_result.json`

## 2. 追溯矩阵（Artifact → Document / Version / Run / 审核）

| 追溯问题 | 当前实现答案 | 证据等级 |
|---|---|---|
| 一个 Artifact 如何归属文档/版本？ | `document_artifacts.document_id + version_id`；版本级产物（SOURCE_PDF）`parser_run_id=NULL`；Run 级产物绑定 `parser_run_id` 与 `source_artifact_id` | 已由模型/迁移/代码证实；实际数据尚未验证 |
| 如何从产品查文档产物？ | Admin：`Product → product_documents → Document → DocumentVersion → parser_runs → document_artifacts`（以及 `v_artifact_trace` 视图）；没有外部 API | 已由代码证实 |
| 一个 Run 的产物如何识别归属哪个 parser？ | 根 manifest 记录 `implementation_commit=55852f1…`、解析器版本/指纹、`parser_run_id`、`source_sha256`；Admin 登记前校验固定 commit、manifest 哈希与文件完整性 | 已由代码/样本文件证实 |
| 如何验证产物文件真实存在且未篡改？ | 后台 `artifact verify` 校验存储文件 SHA-256/大小与登记一致；`artifact content` 走 integrity-verified 读取；当前样本 23/23 文件哈希实测一致；若登记行存在但物理文件缺失，verify 失败、content 不返回文件（实现与测试见下） | 实现已由代码证实；HTTP/DB 实态尚未验证 |
| 如何证明某类产物未生成？ | 仅当存在 `artifact_status=NOT_PRODUCED` 占位行且无文件/哈希/size/locator/下载时；当前样本 `DERIVED_PDF` 明确如此；根 manifest 中无任何派生 PDF 文件；额外 PDF 会触发 `PARSER_RUN_UNEXPECTED_PDF` | 已由代码/样本文件证实 |
| 审核记录是否针对 Artifact？ | 不是。`artifact_reviews.target_type` 只有 `CANDIDATE_PARAMETER` 或 `EVIDENCE`；没有针对 SOURCE_PDF/PARSE_JSON 等 Artifact 的直接审核对象 | 已由模型/代码证实 |
| 能否因数据库存在行推断文件存在？ | **不能**。登记表是登记事实；文件存在与完整性由 verify/读取时的哈希校验确认；本轮未查 DB，仅见样本物理文件完整 | 已由代码与约束证实 |
| 能否用截图 PNG 作为六类产物之一？ | 不能。`page-0001.png` 被分类器排除（`PAGE_RENDER_PNG`），不登记为 Artifact；Evidence 原始 JSON 中的 `screenshot_reference` 是内部解析相对引用，不代表已登记产物，也不得作为外部路径 | 已由代码/样本 manifest 证实 |

## 3. Admin 内部接口与安全边界（已由代码证实）

- 产物 metadata、trace、verify、content 都由 Admin 会话/权限 `doc.read` 保护；content/download 只在登记状态为 REGISTERED、文件存在、哈希/大小验证通过时返回文件；`NOT_PRODUCED` 类占位不提供内容。
- 响应中的 `download_url` 只是 Admin 相对 URL（`/api/artifacts/<id>/content`），不是外部公开地址；`storage_relpath`、`source_origin_path`、`run_dir`、`run_manifest_relpath` 属于内部定位，代码模型明确标注不得在普通 API/追溯视图暴露。
- `business_api.py` 的 Admin 本地 `product-read` 与 `search-preview` 也没有 Artifact/Evidence 字段；它们只是内部检查，不是对外合同。

## 4. 对外 Business API 缺口

| 能力 | 当前状态 | 缺口说明 | 建议权限/边界 |
|---|---|---|---|
| 产物摘要列表（按 document/version/run） | `NOT_IN_CONTRACT` | 无任何外部端点；`product.read` 200 响应禁止多余字段 | 后续 WO-02 定义最小只读响应；不暴露内部定位 |
| 单产物 metadata（类型、状态、哈希、大小、schema/行数） | `NOT_IN_CONTRACT` | 无外部端点；需区分 REGISTERED 与 NOT_PRODUCED | 可考虑返回不透明 artifact ref；`NOT_PRODUCED` 不得返回哈希/大小/locator |
| 产物完整性校验结果 | `NOT_IN_CONTRACT` | 外部不能触发 verify；内部 verify 属 Admin | 如需对外状态，应与文件读取分离并限流/审计 |
| 产物内容下载（PDF/JSON/Parquet） | `NOT_IMPLEMENTED` | 无对外下载端点、无对象存储/CDN/授权签名设计；当前仅 Admin 本地文件读取 | 首期建议不开放原始文件下载；如开放须另行合同、独立权限与防泄漏审查 |
| Evidence 截图/证据访问 | `NOT_AUTHORIZED` | `evidence.read` 不属首期授权；`evidence.json` 内含 `screenshot_reference` 内部相对路径 | 保持不开放；未来只在独立 `evidence.read` 合同与授权下设计 |
| 内部路径保护测试 | 有内部代码/测试约束，但对外尚无端点 | 外部合同层面无法验证路径泄露；需在 WO-07 对外端点和 UI 做负向验收 | 任何响应/错误/日志禁止路径、对象存储定位、Admin 本地定位 |

## 5. 现有测试依据（本轮未执行）

测试文件存在（已由文件系统证实）：`admin/tests/test_r1_pdf_artifacts.py`、`test_r1_postgres_integration.py`、`test_r1_review_fixes.py`、`test_parser_run_review.py`、`test_parser_run_review_postgres.py`、`test_w8_business_api_and_integration.py`。历史交付文档声明相关测试通过；本轮未重跑，不把测试文件存在写成当前测试结果。

## 6. 结论（WP-03）

1. R1 六类产物在当前样本中 **5 类实际生成并登记，`DERIVED_PDF` 为 `NOT_PRODUCED`**；23 个 manifest 文件哈希/大小全部实测匹配。
2. 内部控制台具备分类、登记、追溯、完整性校验与内容读取；这些能力目前全部位于 Admin 内部权限面，**对外 Business API 尚无任何产物/证据/文档关联接口**。
3. 后续对外设计必须把 `NOT_PRODUCED`、`PASS_WITH_WARNINGS`、文件存在性与哈希校验、内部路径隔离作为不可变验收点；不得把样本的 20 个 REGISTERED + 1 个 NOT_PRODUCED 推算当作 DB 实测，必须在 WO-07 连接隔离测试库后重新核验。