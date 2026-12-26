# Stage B 当前实现盘点报告

- 工单：`WO-DSB-PDF-STAGE-B-IMPLEMENTATION-INVENTORY-01`
- 工单状态（原文）：`PROPOSED_NOT_APPROVED`
- 盘点性质：只读代码/测试/证据盘点，不修改业务代码、数据库、对象存储或运行配置
- 盘点时间：2026-12-26（Asia/Shanghai）
- 代码基线：`E:\workspace\icpdf-extractor`，分支 `feat/product-read-wp04-functional-integration-20261224`，HEAD `96ec641547880910ec3989c3f797d666291e0067`
- 详细测试执行记录：见 `TEST_EVIDENCE.md` 与 `evidence/` 目录

## 0. 结论摘要

1. **Stage B 目前不是一条已经接通的生产流水线，而是一组已经实现的 Parser/Core 能力加一个 `lake/` 单样本血缘 Demo。**
   - `src/icpdf/parser/pipeline.py` 的 `parse_pdf()` 已能把单个 PDF 同步解析为 `document.json`、`tables.json`、`candidates.json`、`product.json`、`run_manifest.json` 等产物。
   - `lake/` README 明确标注为 “Stage B · 单件血缘 Demo（V101）”。`lake/_build_lake.py` **不调用 Parser/Worker**，只读取已经存在的 `runs/gate6a_replay_v2_postfix/per_sample/V101` 产物并组织成 raw / parse / eval 三层。
2. **Parser、Domain 和 candidates 级证据链有实际代码和测试；但每次 Run 的 `evidence.json` 和 `qc_report.json` 仍缺失。**
   - `workbench/serve_parser.py` 的 `CONTRACT_MAP` 明确把 `evidence.json`、`qc_report.json` 标为 `MISSING`，理由包括 `domain.Evidence / FormalParameterSet 在生产链零实例化`。
   - 现有候选记录带有 `document_id / table_id / row_id / cell_id / page_number / bbox`，`tools/validate_evidence.py` 可只读校验该证据链；这不等同于每次 Run 自动产出正式 Evidence 产物。
3. **DuckDB + Parquet 只存在于 `lake/` Demo 及本地未入库产物中，尚未进入应用依赖声明和常规数据流。**
   - `pyproject.toml` 的 `project.dependencies` 未声明 `duckdb`、`pyarrow`、`boto3`。
   - `lake/parse_layer/_dependency_lock.txt` 记录了 `duckdb==2.0.0`、`pyarrow==26.0.1`、`pytest==9.2.0` 等运行环境包；依赖声明与 Demo 实际环境不一致。
   - 本轮实际只读运行了 `lake/_verify_lineage.py`、`lake/_query_demo.py` 和 `lake/_s3_connectivity_test.py`：V101 的 DuckDB 目录、Parquet 查询、raw/parse/eval 关联均能成功读取。
4. **S3 / S3-compatible storage 没有对象存储适配层。**
   - 仅有 `lake/_s3_connectivity_test.py`：用 DuckDB `httpfs` 直接读 Parquet 的连通性探测脚本。
   - 没有 Bucket/Key 管理、上传/写入、对象元数据、版本/覆盖保护、幂等上传、SHA-256 对象校验或凭证配置模块。
   - 本轮验证了缺凭据时退出码为 2、不发起请求；未连接真实 Bucket，真实 S3 读写状态为 `UNVERIFIED`。
5. **Worker 是本地 Parser Lab 的同步请求-子进程封装，不是持久化异步任务系统。**
   - `workbench/serve_parser.py` 默认 `ICEX_WORKBENCH_ALLOW_PARSE=0`（冻结返回 FROZEN），解冻后每个请求启动独立 `parse_worker.py` 子进程，带超时强杀与并发信号量，仅监听本地回环。
   - 未实现任务表、任务领取、持久状态机、失败重试、幂等键、任务日志持久化查询。历史 `_worker_record.json` 只是 V101 的一次单件执行记录，不构成当前 Worker 的端到端验证。
6. **产品数据闭环尚未形成。**
   - 单 PDF 可以产出结构化 `candidates.json`，但 `product.json` 只是按文档生成的占位产品记录（`product_id = prod-{document_id}`，`identity_scope = unknown`，`product_type = unknown`），不能当作已确认产品主档。
   - 未发现跨 PDF 产品关联、Global Product ID 生成/管理代码。
   - `product.read` 的 PostgreSQL schema、只读 repository 和本地 API 存在于 `src/icpdf/api/`，但该迁移 SQL 头部明确标注 “WP-02 minimal product.read schema for an isolated, synthetic-only PostgreSQL 16 test database. This is not a production storage migration.”；且没有从 Parser 到产品主档的写入/导入链路，本盘点也未连接数据库。
7. **当前单 PDF “解析到候选”可运行；完整 Stage B 端到端链路不能判定为可运行。**
   - 缺少单命令/单流程完成 `Raw → Parser Worker → Parse → Evidence → Eval → Parquet/DuckDB → 可追溯结果` 的实现与当前代码复跑证据。
   - 现有 Eval 指标由 `lake/_build_lake.py` 从历史 `workbench/gate6a_replay/artifacts/v3_metrics.json` 和 `audit/error_matrix_105.csv` 读取并筛选，不是本轮重新运行评估器得到的结果。

## 1. 基线与范围

### 1.1 仓库状态

| 项 | 值 |
|---|---|
| 活跃仓库 | `E:\workspace\icpdf-extractor` |
| 分支 | `feat/product-read-wp04-functional-integration-20261224` |
| HEAD | `96ec641547880910ec3989c3f797d666291e0067` |
| 远端 | `https://codeup.aliyun.com/5f0af04d5fd102f22f6b747c/icpdf-extractor` |
| 盘点前既有脏状态 | `M tests/integration/test_product_read_request_validation.py`；`?? aq_product_read_review.patch`；`?? reviewer/p0_2_dc_decision_20261125/review_verdicts/iq01_independent_review/` |
| 盘点后 `git status --porcelain` | 与盘点前一致；本轮未改动仓库文件 |
| 旁支仓库 | `E:\workspace\IcPdfParser`（`main`，HEAD `ce2a013c81b1442bd444ba6a0abda813fe00c65c`，旧数据/旧实现，未作为 Stage B 基线） |

### 1.2 基线与边界说明

- 本轮只进行了文件读取、`git` 只读查询、只读 DuckDB 查询、只读哈希核验和已有 pytest 测试执行。
- 未执行 `lake/_build_lake.py`（会写 `lake/` 目录和 DuckDB 文件），未执行 `lake/_negative_tests.py`（会在 `lake/eval_layer` 下临时创建/删除目录），未启动 `serve_parser.py`/`parse_worker.py`，未连接 PostgreSQL 或 S3，未读取/上传真实客户 PDF。
- 测试运行使用 `PYTHONDONTWRITEBYTECODE=1` 和 `-p no:cacheprovider`，未写入源码仓库缓存；排除 `product_read` 的数据库/集成测试，原因是本工单不授权连接数据库。

### 1.3 Parser 代码身份核验

`lake/_build_lake.py` 中硬编码：

- `PARSER_FINGERPRINT = 7e70c1f801004c54667b062934efdce28fb5624f461da9bd1625d62872132dca`
- `PARSER_FINGERPRINT_SCOPE = src/icpdf/parser 下 27 个 .py 的合并 sha256（v2 postfix）`
- `PARSER_COMMIT = bede1f581945331fa0f213a8be5d1171601639ae`
- `PARSER_VERSION = 0.1.0-phase1`

本轮按 `workbench/gate6a_replay/_env_and_manifest.py` 的合并规则（对 `src/icpdf/parser/*.py` 逐文件计算 SHA-256，以 `"{name}  {sha256}"` 按文件名排序并用换行拼接后整体求 SHA-256）重算当前工作区 27 个 `.py` 文件，结果与上述硬编码值**一致**。证据见 `evidence/parser_fingerprint_check.log`。

同时：

- `git log bede1f58..HEAD -- src/icpdf/parser` 为空，当前 HEAD 之后 `src/icpdf/parser` 没有新提交。
- `git status --porcelain -- src/` 为空，当前工作区没有 `src/` 修改。
- 因此可确认：**当前工作区 Parser 字节内容与 lake manifest 声称的 v2 postfix 指纹一致**；但 `_build_lake.py` 本身不重新计算该指纹，也不对不一致做 fail-closed 断言，这是后续需要修复的工程缺口。

## 2. 当前代码架构与模块入口

### 2.1 入口分布

| 层 | 路径 | 当前作用 | 实际状态 |
|---|---|---|---|
| 正式解析核心 | `src/icpdf/parser/pipeline.py` | 同步 `parse_pdf()`：加载配置/PDF → 建 Run → 文本块 → 表格检测/重建 → 候选 → 边界决策 → 占位 Product → 写 manifest | 已实现；已有测试 |
| PDF 加载 | `src/icpdf/parser/pdf_loader.py` | 文件存在性、SHA-256、加密/空页/损坏 PDF fail-closed、页面几何 | 已实现；已有测试 |
| 表格/结构解析 | `src/icpdf/parser/{text_blocks,table_detector,table_rebuilder,table_regions,structure,visual_structure,header_*,logical_*}.py` | 原生文本提取、表格区域与结构、逻辑候选/投影/决策等 | 已有多模块及单测；非完整通用版面理解 |
| 隔离沙箱 | `src/icpdf/parser/pipeline_sandbox.py` | 合成表决策链与身份/边界测试用沙箱 | 明确不被 `pipeline.py` 导入；不解析 PDF、不连 DB/队列 |
| CLI | `src/icpdf/cli.py` | 同步命令入口；`extract` 为 Phase 2 占位 | 已实现解析相关命令；非后台 Worker |
| Run 存储 | `src/icpdf/storage/run_store.py`、`artifact_store.py` | 每次 Run 独立目录、拒绝覆盖、原子写、SHA-256/字节记录、manifest | 已实现；无任务队列/锁/重试 |
| 本地 Parser Lab | `workbench/serve_parser.py`、`workbench/parse_worker.py` | FastAPI 双入口，默认冻结；解冻后按请求启动解析子进程，超时强杀、固定并发上限 | 本地服务/封装；本轮未启动，未有 Worker 专项测试 |
| Stage B Demo | `lake/_build_lake.py`、`_verify_lineage.py`、`_query_demo.py`、`_negative_tests.py`、`_s3_connectivity_test.py` | V101 单样本的 raw/parse/eval 三层组织、DuckDB/Parquet 演示、血缘校验、S3 连通性探测 | 实验性 Demo；依赖本地未入库的 raw/blob/catalog |
| 产品读取 API | `src/icpdf/api/`、`migrations/001_product_read_schema.sql` | `product.read` FastAPI + PostgreSQL repository 的只读访问 | 独立 WP02-04 能力；无 Parser 写入链路 |

### 2.2 单 PDF `parse_pdf()` 实际产物

`workbench/serve_parser.py` 的 `ARTIFACT_FILES` 与 `CONTRACT_MAP` 记录了实际写入的 9 个 JSON 产物：

1. `run_manifest.json`
2. `document.json`
3. `text_blocks.json`
4. `tables.json`
5. `candidates.json`
6. `boundary_decisions.json`
7. `product.json`
8. `run_config.json`
9. `pages/geometry.json`

另有渲染生成的页面 PNG（`pages/*.png`）作为运行产物。

契约映射结论（直接来自 `CONTRACT_MAP` 与 `CONTRACT_GAPS`）：

- `raw_extraction.json` 在契约中对应实际文件名 `text_blocks.json`，属于改名而非缺失。
- `candidates.json` **不得充当 `evidence.json`**。
- `evidence.json`：`MISSING`，原因是 `domain.Evidence / FormalParameterSet` 在生产链零实例化，无证据页码回溯。
- `qc_report.json`：`MISSING`，外部 `validate_evidence.py` 不等于每次 Run 产出的 `qc_report.json`。
- Parser 输出是 Parser-only 原始产物，不是标准器件参数抽取结果；不做单位归一化、参数语义归类、多型号歧义处理。

## 3. Parser / Domain / Evidence 实现程度

### 3.1 PDF Parser

**已实现且有代码依据：**

- PDF 读取、SHA-256、页面几何、旋转坐标处理（`pdf_loader.py`、`coords.py`）。
- 加密 PDF、空页、损坏 PDF 的 fail-closed 拒绝（`PDFEncryptedError`、`PDFLoadError`）；`tests/integration/test_phase1_pdf.py::test_corrupt_pdf_is_rejected` 有测试。
- 文本块提取（`text_blocks.py`）、表格检测与区域/网格/表头语义/逻辑候选等 27 个 parser `.py` 模块。
- 候选注册：`candidate_registry.py` 将每个单元格绑定为 `candidate_id = {document_id}:{cell_id}`，记录 `table_id/row_id/cell_id/page_number/bbox/raw_text/normalized_value/column_role/role_source/role_header_cell_id/candidate_type/reconstruction_status`。
- 单 PDF 同步解析执行与运行目录写入（`pipeline.py` + `RunStore`）。
- 测试验证：`tests/integration/test_phase1_pdf.py` 12 个测试全部通过；`tests/unit/test_assembly.py` 52 个通过、1 个既有 CRLF 快照测试失败；`test_a2_table_decision.py` 26 个、`test_s2b_*.py` 单元测试等均通过（详见 `TEST_EVIDENCE.md`）。

**边界与缺口：**

- 扫描件/OCR、空文本层处理：空文本层测试确认“不产生候选”，但无 OCR 能力；扫描 PDF 不属于已实现解析能力。
- 重复解析/版本/Diff：Parser 生成新 run，但无生产级重复解析对比、artifact diff、解析版本迁移机制。
- 解析质量评估与 formal 参数提取尚未接入 `parse_pdf()`；`extract` 在 README 中仍是 Phase 2 placeholder。
- `pipeline_sandbox.py` 虽实现较完整的合成表决策链，但明确是测试沙箱，不能算作生产解析链路的一部分。

### 3.2 Domain 模型

**已实现且有代码依据：**

`src/icpdf/domain/` 下存在 `Document`、`Table`、`Candidate`、`Product`、`Evidence`、`FormalParameterSet`、`Parameter`、`Visual*` 等 Pydantic 模型及冻结/不变量校验。`docs/DATA_CONTRACT.md` 定义 `data-contract/v0.2`，包括坐标系统、证据与候选来源分离、不变量等原则。

**测试验证：**

- `tests/unit/test_domain_contract.py`：27 个测试通过。
- `tests/unit/test_evidence_validation.py`：44 个测试通过。
- `tests/unit/test_eval_jsonio.py`：17 个通过；`tests/unit/test_eval_manifests.py`：19 个通过。

**缺口：**

- Domain 模型本身实现较完整，但 `Evidence` / `FormalParameterSet` / `Parameter` 在正式 Parser 生产链中零实例化；模型存在不等于端到端数据流已建立。

### 3.3 Evidence 生成、定位、引用与来源追踪

**已实现部分：**

- 候选级定位信息：`Candidate` 记录 `document_id`、`table_id`、`row_id`、`cell_id`、`page_number`、`bbox`、`cell_id`、`role_header_cell_id`、`reconstruction_status` 等；`table_id/row_id/cell_id` 与 `tables.json`/`text_blocks.json` 可相互解析。
- `tools/validate_evidence.py` 是只读证据链校验器：从候选回解到 table/row/cell/page box，检查 bbox 包含关系、表头标签与列角色绑定；不修改 run 目录；错误退出码 1，`--strict` 对 warning 也失败。
- 单元测试 `test_evidence_validation.py` 44 个通过，`test_a3_e1_evidence.py` 22 个通过，覆盖证据键唯一性、重复 claim、已绑定表 bbox、source identity 等。

**未实现/不能声明：**

- 没有每次 Run 的正式 `evidence.json`（`CONTRACT_MAP` 标为 `MISSING`）。
- 没有生产链实例化 `domain.Evidence` / `FormalParameterSet` 的证据；因此不能声称“证据—参数—QC”闭环已实现。
- 没有 `qc_report.json` 产物；外部校验器不能当作 Run 内建 QC 报告。
- 候选回解只到 `tables.json`/`text_blocks.json` 的 bbox/cell 级别；未实现从 formal parameter 到页码/解析版本的完整证据引用产物。

**状态结论：`PARTIALLY_IMPLEMENTED`（candidate 级追踪与外部校验有实现，formal Evidence/QC 产物未实现）。**

### 3.4 重复解析、解析版本、Diff 与一致性

- `parse_pdf()` 每次生成新 Run；`RunStore.create()` 拒绝覆盖已有 run；`run_manifest.json` 记录配置/产物哈希等。
- `lake/_build_lake.py` 定义 `run_id = V101-<UTC时间>-<4位hex>` 与 `reproducibility_key = sha256(source_sha256|PARSER_FINGERPRINT|config_hash)`，允许相同可复现条件下多个 `run_id` 并存。
- 测试中的确定性覆盖：`test_a3_e1_evidence.py::test_e1_02_two_runs_serialise_to_identical_bytes`、`test_assembly.py::test_a1_08_projection_is_deterministic_on_same_snapshot` 等通过；`test_assembly.py` 另有 1 个字节级快照测试因工作区 CRLF 失败（详见 `TEST_EVIDENCE.md`）。
- **缺口：** 没有面向 Parser 产物的 diff 工具、跨 run 差异报告或解析版本迁移机制；`lake` 的 `eval` 只是读取历史指标，不是解析结果 Diff。

## 4. Stage B 数据分层：Raw / Parse / Eval

| 层 | 实际代码/存储 | 已有数据产物 | 当前判定 | 关键缺口 |
|---|---|---|---|---|
| Raw | `lake/_build_lake.py` 的 `raw_layer`：按 `source_sha256` 建目录，复制 `source.pdf`，`chmod 0o444`，写 `RAW.json`（`source_sha256/file/bytes/immutable/policy/first_seen/original_path`）；同内容幂等，同哈希不同字节拒绝 | 本地 `lake/raw_layer/059d448c.../source.pdf`（1,224,626 B）+ `RAW.json`；**raw PDF 未入库** | `PARTIALLY_IMPLEMENTED`（V101 Demo 可运行，未接入常规 Parser/Worker） | 仅 V101；raw 写入不在 `parse_pdf()`/`parse_worker.py` 主链；无可配置的存储后端；未证明多文档规模 |
| Parse | `src/icpdf/parser/pipeline.py` + `src/icpdf/storage/run_store.py` 生成每次 Run JSON；`lake/_build_lake.py` 将 `PARSE_ARTIFACTS` 按 SHA-256 复制至 `lake/parse_layer/_blobs/<sha>/<name>`，写 `config_snapshot.json`/`run_manifest.json`，并用 `pyarrow` 将 `candidates.json` 展平为 `candidates.parquet` | Parser Run 产物存在；lake 中 8 个 blob 文件；V101 run manifest（`candidate_count=1448`、`page_count=21`、`table_count=14`） | `PARTIALLY_IMPLEMENTED` | lake 不调用 Parser，只复制既有 run；不包含 `pages/*.png`；无通用批量建湖、无 artifact diff、无 schema/版本迁移 |
| Eval | `src/icpdf/eval/{jsonio,manifests}.py` 仅提供 JSON 读取/Manifest 校验；`workbench/gate6a_replay/_evaluate.py` 是历史评估器；`tools/stage_b/evaluate_sample.py` 是分类抽样评估脚本；`lake/_build_lake.py` 从既有 `v3_metrics.json`/`error_matrix_105.csv` 筛选生成 `eval.json`、`attribution.csv` | V101 `eval.json`：`gold_rows=9`、`exact_rows=0`、`symbol_gated_strict_hit=3`、`condition_gated_strict_hit=0`、`semantic_hit_rate=0.0`；原因 6 个 `symbol_not_on_row`、3 个 `condition_not_on_row:grouped_subheader` | `PARTIALLY_IMPLEMENTED` | 不调用 LLM，也不重新评估当前候选；评估输入依赖历史产物；评估器身份用文件 SHA-256 记录但未纳入包依赖；无运行时 Eval 管线 |

### 4.1 三层实际关联与验证

本轮只读执行 `lake/_verify_lineage.py`（未改动文件）：

- 两个已登记 run：`V101-20261112T231416Z-ff12`、`V101-20261112T231418Z-4ff6`，均为 `V101` 同源/同 Parser 指纹/同配置。
- 校验通过项：`eval.run_id`、`eval.source_sha256`、raw 目录存在、`source.pdf` 实算 SHA-256 = `059d448c5a34a4b1f45f02038f5076b82633f372372a15c395940803dc7f3a2b`、`RAW.json`、`gold_v1.0.0/GOLD_MANIFEST.json` 及各 CSV SHA-256、当前 evaluator 文件 SHA-256。
- 输出：`runs=2 failures=0`，见 `evidence/lake_verify_lineage.log`。

结论：**Demo 范围内 Raw → Parse → Eval 的外键关联和哈希一致性成立；但这不是生产数据流，因为 `lake/_build_lake.py` 只编排既有 V101 产物，且关键 raw blob/catalog 未入库。**

## 5. DuckDB + Parquet

### 5.1 依赖与代码事实

| 检查项 | 事实 |
|---|---|
| `pyproject.toml` 依赖 | `project.dependencies` 为 `pymupdf`、`pydantic`、`typer`、`rich`、`python-dotenv`、`pillow`、`pyyaml`、`fastapi`、`PyJWT`、`psycopg`；**无 `duckdb`、`pyarrow`、`boto3`** |
| Demo 依赖锁 | `lake/parse_layer/_dependency_lock.txt` 包含 `duckdb==2.0.0`、`pyarrow==26.0.1`、`pytest==9.2.0` 等（由 `_build_lake.py` 的 `pip freeze` 生成，非项目声明） |
| DuckDB 代码 | `lake/_build_lake.py::build_catalog()`：删除旧 `catalog.duckdb` 后新建连接，建表 `raw_docs`、`parse_runs`、`eval_results`，建视图 `candidates`（`read_parquet(lake/parse_layer/*/candidates.parquet, union_by_name=true)`）和 `v_lineage`（eval JOIN parse JOIN raw） |
| Parquet 代码 | `_build_lake.py` 用 `pyarrow` 将 `candidates.json` 展平为 18 列 `candidates.parquet`（zstd 压缩）；未见 Parquet schema 管理、分区裁剪、版本目录或合并策略 |
| 运行范围 | 仅 `lake/` 单样本 Demo；`src/icpdf/` 中无 DuckDB/Parquet 代码；无常规应用依赖 |
| 并发/锁/资源释放 | 仅脚本级 `duckdb.connect()`/`con.close()`；无迁移、无并发写入控制、无文件锁策略；重建会删除旧 catalog；`_query_demo.py` 以 `read_only=True` 打开 |

### 5.2 本轮只读执行结果

- `lake/_verify_lineage.py`：2 个 run 全部通过。
- `lake/_query_demo.py`：成功执行 4 个查询（Q1 跨三层 join、Q2 `reproducibility_key` 分组、Q3 Parquet 按 run 聚合、Q4 约束自证）；Q1 返回 V101 一条链路（`source_sha256=059d448c...`、parser 指纹、commit `bede1f58...`、config hash、`source.pdf` 1,224,626 B、`semantic_hit_rate=0.0`）；Q2 同一 `reproducibility_key` 下 `runs_with_same_conditions=2`、`distinct_run_ids=2`；Q3 单 run `candidates=1448`、`pages_with_candidates=11`、`tables=14`、`value_cells=1025`；Q4 显示 `parse_runs` 主键数 1、UNIQUE 约束数 0。见 `evidence/lake_query_demo.log`。
- 未执行 `_build_lake.py`（会写 catalog 并重建）和 `_negative_tests.py`（会创建/删除 lake 临时目录）；`_negative_tests.py` 的反例逻辑仅做静态核对，不宣称本轮通过。

**状态结论：`PARTIALLY_IMPLEMENTED`，准确定位是“实验性 Demo 组件”，不是已接入生产数据流的 DuckDB/Parquet 能力。**

## 6. S3 / S3-compatible storage

### 6.1 代码事实

- 唯一相关代码：`lake/_s3_connectivity_test.py`。
- 仅做 DuckDB `httpfs` 的 Parquet 直读探测：
  - `--local`：读取本地 `lake/parse_layer/*/candidates.parquet`。
  - `--s3`：从环境变量 `S3_ENDPOINT`、`S3_BUCKET`、`S3_KEY`、`S3_SECRET`（可选 `S3_PREFIX`、`S3_REGION`、`S3_URL_STYLE`）构造 `s3://bucket/prefix/*/candidates.parquet` 并执行查询。
  - 缺凭据直接退出码 2，不发起请求。
- 未发现：对象存储适配层、Bucket/Key/路径与元数据组织模块、PDF 原件及解析产物上传/下载、对象 SHA-256 校验、对象版本/覆盖保护、重复上传幂等、权限/凭证配置模块或 S3 错误处理封装。
- 本地文件系统是当前实际存储方案（`runs/`、`lake/raw_layer`、`lake/parse_layer`、`lake/catalog.duckdb`）。

### 6.2 本轮只读执行结果

- `py -3.13 lake/_s3_connectivity_test.py --local`：成功，输出 `rows=2896`（`ok=True`），见 `evidence/lake_s3_local.log`。
- 清空 `S3_*` 环境变量后执行 `--s3`：退出码 `2`，未发起网络请求，见 `evidence/lake_s3_missing_credentials.log`。
- 真实 S3/S3-compatible Bucket 未验证，不能声明具备真实对象读写/完整性能力。

**状态结论：`PARTIALLY_IMPLEMENTED`（仅连通性探测脚本；无适配层/写能力；真实 S3 为 `UNVERIFIED`）。**

## 7. Worker 与任务调度

### 7.1 现有实现

| 项 | 事实 |
|---|---|
| Worker 入口 | `workbench/parse_worker.py` 是单件解析子进程；`workbench/serve_parser.py` 是 FastAPI 本地服务 |
| 运行方式 | 同步请求触发；`serve_parser.py` 通过 `asyncio.create_subprocess_exec()` 启动 `parse_worker.py`，`asyncio.wait()` 超时强杀，信号量限制最大并发 worker 数（默认 2） |
| 冻结边界 | 默认 `ICEX_WORKBENCH_ALLOW_PARSE=0`，两个入口返回 FROZEN，不读请求体、不落盘、不启动 worker；解冻后需显式设置环境变量 |
| 任务创建/领取/完成 | 无持久化任务表/队列；每个请求创建独立解析 Run 目录（`workbench/runs/`）；响应中返回状态与产物映射 |
| 失败记录/重试 | 有 `PARSE_CRASH`、`WORKER_START_FAILED`、超时等响应状态；**无自动重试、无指数退避、无失败任务表** |
| 幂等/并发 | 无幂等键、无任务去重；并发仅靠进程内信号量；多实例部署无全局并发控制 |
| 任务与 Raw/Parse/Eval 关联 | 任务结果关联单个 run 目录；无 Raw/Eval 层任务状态或持久映射 |
| 当前架构定性 | **本地同步 CLI + 本地 Parser Lab 子进程封装**，不是完整异步任务架构，也不是生产 Worker/队列 |

### 7.2 测试与历史证据

- 搜索 `tests/` 未发现对 `serve_parser.py` 真实启动 `parse_worker.py` 的成功/崩溃/超时/重试任务测试；`tests/unit/test_security_http_boundary.py`（27 个测试，本轮通过）验证 HTTP 边界/stub 行为，不等于 Worker 任务系统测试。
- `runs/gate6a_replay_v2_postfix/per_sample/V101/_worker_record.json` 是历史单件执行记录：`sample_no=V101`、`ok=true`、`elapsed_sec=6.59`、`page_count=21`、`llm.blocked_events=0`、`events=[]`；它只能作为历史证据，不能替代当前 Worker 代码的端到端验证。
- 本轮未启动 `serve_parser.py` 或 `parse_worker.py`（冻结期默认禁止，且无需启动服务即可完成代码盘点）。

**状态结论：Worker 为 `IMPLEMENTED_NOT_TESTED`；Task / Retry 为 `NOT_IMPLEMENTED`。**

## 8. 产品数据闭环

### 8.1 单 PDF → 产品候选

- `parse_pdf()` 可产生结构化 `CandidateSet`/`candidates.json`；每个 Candidate 绑定文档、表格、行、单元格、页码、bbox、原始文本、归一化值、列角色与重建状态。
- 解析结果仍是**表格/参数候选**，不是已确认产品，也不是 formal parameter。

### 8.2 Product 占位对象

`product.json` 中：

- `product_id = prod-{document_id}`；
- `requested_mpn = normalized_mpn = requested_mpn`；
- `identity_scope = unknown`；
- `product_type = unknown`。

这证明当前产品对象只是文档级占位/请求上下文快照，不能用来声明产品身份已完成确认。

### 8.3 跨 PDF、Global Product ID 与持久化

| 能力 | 现状 |
|---|---|
| 多份 PDF 关联同一产品 | 未发现跨文档匹配、实体解析、MPN 合并、相似度或人工确认队列代码；无测试 |
| Global Product ID 生成/管理 | 未发现生成器、注册表或分配逻辑；代码中只有文档级 `prod-{document_id}` |
| 产品身份/Brand/MPN 确认状态模型 | `domain/product.py` 有 `requested_mpn`/`normalized_mpn`/`identity_scope` 等字段，但无完整的多 PDF 身份确认状态机；没有从候选到确认主档的流程 |
| Evidence 追溯到原始 PDF/页面/解析版本 | 候选可追溯到 run 内 `document_id/table_id/cell_id/page_number/bbox`；run 有 document SHA/版本；但无 formal `evidence.json` 与跨 Run 全局引用 |
| QC 结果回溯解析产物 | 无 `qc_report.json`；`eval.json` 属于 lake Demo，且来源于历史指标，不是每 Run 的 QC 产物 |
| 产品主档与 `product.read` 持久化连接 | `src/icpdf/api/` 存在 `product.read` PostgreSQL schema（`product_identities` 含 `product_uid/pbk1/brand_status/mpn_status=CONFIRMED`、`pending_product_records`、`product_documents`、`parameter_observations`、`product_aliases`、`audit_events` 等设计）、只读 repository、JWT/HTTP 边界及本地 API；但迁移 SQL 头部明确声明这是隔离的 synthetic-only PostgreSQL 16 测试库 schema，不是生产存储迁移；未见 Parser→主档写入/导入代码；本轮未连接数据库；相关 product_read 测试被本轮边界排除 |

**结论：单 PDF 候选生成存在；跨 PDF 关联、Global Product ID、产品主档写入均未实现；`product.read` 是独立只读持久化读取能力（`PARTIALLY_IMPLEMENTED`），不能当作 Stage B 闭环已完成。**

## 9. 测试现状摘要

本轮执行（完整命令、结果和原始日志见 `TEST_EVIDENCE.md`）：

| 执行项 | 结果 |
|---|---|
| `tests/unit`（排除 `test_assembly.py` 与 product_read/DB 相关单测） | 696 passed，36.45s |
| `tests/integration`（排除 product_read 集成测试） | 172 passed，2 xfailed，179.87s |
| `tests/unit/test_assembly.py`（已知字节快照） | 52 passed，1 failed（CRLF 行尾差异，非逻辑变更） |
| 合计（Stage B 相关套件） | 920 passed，1 failed，2 xfailed，198.60s |
| `lake/_verify_lineage.py` | runs=2，failures=0 |
| `lake/_query_demo.py` | 4 个查询通过；Q1 单链路、Q2 同条件 2 次 run、Q3 单 run candidates=1448，Q4 PK=1/UNIQUE=0 |
| `lake/_s3_connectivity_test.py --local` | 成功，rows=2896 |
| `lake/_s3_connectivity_test.py --s3`（清空凭据） | 退出码 2，无网络请求 |
| Parser 指纹重算 | 27 个 `.py`，当前工作区哈希 = lake 硬编码 v2 postfix 指纹 |

关键说明：

- `test_assembly.py::test_a1_10_pipeline_py_is_byte_identical_to_the_authorised_snapshot` 失败原因是 `core.autocrlf=true` 使工作区 `pipeline.py` 为 CRLF（198 处 CRLF、0 处裸 LF）；工作区原始字节 SHA-256 为 `86c00549...`，将 CRLF 归一化为 LF 后 SHA-256 为 `3394bb66...`，与测试期望值一致。这与 `workbench/gate6a_replay/audit/parser_commit.txt` 记录的既有问题一致，不是本轮改动造成。
- 未执行 `lake/_build_lake.py`、`lake/_negative_tests.py`、`serve_parser.py`/`parse_worker.py`、PostgreSQL 相关测试；原因见 `TEST_EVIDENCE.md`。
- 未新增或修改任何测试文件。

## 10. 已知问题、缺口与技术风险

### P0（影响可复现性与结论可信度）

1. **依赖声明漂移**：`lake/` Demo 依赖 `duckdb==2.0.0`、`pyarrow==26.0.1`，但 `pyproject.toml` 未声明；全新环境按项目依赖安装后无法运行 lake 查询/建湖。`_dependency_lock.txt` 是 `pip freeze` 快照，不是可复现的依赖声明。
2. **`lake/_build_lake.py` 硬编码身份与输入**：`SAMPLE="V101"`、`PARSER_FINGERPRINT`、`PARSER_COMMIT`、`page_count=21`、`table_count=14` 均硬编码；当前虽经本轮独立重算确认一致，但脚本不会在代码变化时自动失败，存在误标血缘风险。
3. **完整 Eval/Evidence 缺失**：Parser 不产出 `evidence.json`、`qc_report.json`；评估逻辑未接入解析运行链，lake eval 只是读取历史 `v3_metrics.json`/`error_matrix_105.csv`。任何“Stage B 已端到端”或“已评估”表述都会过度声明。
4. **lake 本地状态未入库**：raw PDF、`_blobs`、`catalog.duckdb` 均未 tracked；当前能查询依赖工作区本地状态，无法从仓库单独重建，README 也说明可重建但仓库未提供自动化重建闭环。

### P1（影响扩展与运维）

5. **DuckDB 目录重建是破坏性脚本逻辑**：`build_catalog()` 先 `unlink()` 旧 `catalog.duckdb` 再重建，无迁移、无并发写控制、无锁/临时文件/备份策略；不能作为共享生产目录。
6. **Worker/任务系统缺失**：无持久化任务队列、状态表、重试、幂等键、多实例并发控制；本地 Parser Lab 默认冻结，且 `parse_worker.py` 依赖隔离目录 PyYAML（`runs/stage_a_350/gate6a/_deps`），不能假设生产环境可直接启动。
7. **产品主档闭环缺失**：无跨 PDF 关联、Global Product ID 生成、身份确认状态机、Parser→PostgreSQL 写入链路；已有 `product.read` 只是只读语义与独立 schema，不能替代闭环。
8. **文档漂移**：`docs/ARCHITECTURE.md` 顶部仍写 “Phase 0 ... No PDF parsing implemented yet”，`src/icpdf/__init__.py` 文档字符串仍称 Phase 0；`README.md` 则称 Phase 1 complete。文档状态与代码不一致，易导致验收口径错误。
9. **快照测试 CRLF 失败为既有环境问题**：需要在 CI/基线中固定行尾策略或按 LF 归一化校验；当前工作区失败会污染全量测试结论，但不代表 pipeline 逻辑变更。

### P2（规模与外部存储）

10. **S3 仅有探测脚本**：无对象存储适配层、写入/上传、对象元数据、版本/覆盖保护、幂等、对象级 SHA 校验；真实桶和权限模型均未验证。
11. **只有单样本 V101**：`lake/README.md` 自述只有 1 个样本，没有批量/并发；`global_reference` 为 `58/105 = 0.5524` 为历史回测口径，不能作为当前代码重跑成绩。
12. **SQLite/Parquet Schema 未冻结**：`candidates.parquet` 当前 18 列，但没有 schema 版本/兼容性检查；`read_parquet(..., union_by_name=true)` 可能掩盖列漂移。

## 11. 下一阶段建议

本报告不执行后续阶段，仅给出建议决策出口：

1. **优先做 Stage B-1 单 PDF 端到端验证**（另行授权）：
   - 在隔离工作目录中，以固定输入 PDF（优先合成数据或既有 V101 副本，不触碰源仓库）执行：Raw 内容寻址落盘 → `parse_pdf()`（或本地 `parse_worker.py`）→ 检查 run manifest/hash → `validate_evidence.py` 或显式 evidence 缺口 → 固定评估口径 → Parquet → DuckDB catalog → 血缘查询。
   - 验收必须包含：源文件 SHA-256、parser 指纹（自动重算而非硬编码）、config hash、run_id/reproducibility_key、产物计数、SHA-256 清单、失败路径（损坏/加密 PDF）、资源释放和只读复核。
2. **在 Stage B-1 通过前，不接入 S3、不扩大到全量 PDF、不做生产 Worker 部署**；先明确 data contract 中 `evidence.json`/`qc_report.json` 是补齐还是正式修订。
3. **同步修复工程基础**：
   - 将 `duckdb`/`pyarrow` 明确列为可选依赖组或 Stage B extra，并提供锁文件/安装验证；
   - 把 parser 指纹、source hash、config hash、样本号从 `_build_lake.py` 的硬编码改为从输入/当前文件计算并 fail-closed；
   - 给 lake 建湖/查询/负例增加隔离临时目录和自动化 pytest，避免破坏性直接操作共享 `catalog.duckdb`；
   - 统一 `ARCHITECTURE.md`、`README.md`、`__init__.py` 的阶段描述。
4. **Stage B-2 再设计多 PDF / Global Product ID / 产品主档写入**：先定义候选 vs 确认产品的状态机、身份证据、人工确认与回写边界，再考虑 `product.read` 持久化接入。
5. **Stage B-3 才评估 S3 与规模**：在单 PDF、多 PDF 与幂等/失败恢复验证通过后，再定义 Bucket/Key/版本/权限/完整性契约并接入对象存储。

## 12. 交付物索引

- `STAGE_B_IMPLEMENTATION_INVENTORY.md`（本文件）
- `IMPLEMENTATION_MATRIX.md`
- `TEST_EVIDENCE.md`
- `ARCHITECTURE_GAP_ANALYSIS.md`
- `SHA256SUMS.txt`
- `evidence/`：本轮只读命令与 pytest 原始日志