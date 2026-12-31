# LOCAL_READINESS_A2_PDF_FAILURE_ANALYSIS

- 工单：`WO-DSBIT-PRODUCTION-LOCAL-READINESS-01` v1.0 阶段 A2
- 调查日期：2026-12-31
- 结论摘要：两个失败 PDF 的根因不同，均**不是文件损坏、加密或扫描件**：
  1. `BT-MSPAUDSINK__Bluetooth_20_26_20MSP430_QSG.pdf`：2 页纯文本 Quick Start Guide，Parser 未识别到任何表（tables=0 / candidates=0），在 parse 阶段按设计返回 `PARSE_EMPTY`；属于输入文档类型/表格结构兼容性限制，不属于解析器缺陷，不建议为单个文件强行修改 Parser。另发现 Admin 对此类 parse 阶段失败会把错误掩盖为 `PARSER_RUN_UNEXPECTED_PDF`（Admin 侧最小诊断代码修复候选）。
  2. `32F8104-CNR__32F8104.pdf`：1 页文本型 PDF，Parser 成功识别 1 个 partial 表、6 个 candidate，但 6 个 candidate 的 `normalized_value` 全为 null，按规则产生 0 个隔离参数、0 行 `parameters.parquet`；DuckDB 校验中的 `parameter_run_identity` 对空表仍要求 `count(DISTINCT identity)=1`，实际返回 0，触发 `DUCKDB_VERIFICATION_FAILED`。属于 **Parser 校验逻辑对“合法零参数表”处理错误（代码缺陷）**，不是空解析或数据损坏；建议阶段 B 做窄范围 `lake.py` 校验修复并加回归测试。

## 1. 调查方法与边界

| 项目 | 值 |
|---|---|
| Parser 基线 | `E:\workspace\icpdf-extractor-stage-b1`，HEAD `55852f126d50971c67c42f0c2613ae585217adfd`（已接受 Stage B-1；工作区干净） |
| 测试 PDF 目录 | `E:\workspace\IcPdfParser\data\pdfs`（Owner 指定本地测试目录） |
| 新探测输出 | `E:\workspace\.scratch\wo-dsbit-production-local-readiness-01\a2_pdf_probe\runs\{readiness-bt,readiness-32f8104,readiness-74fct}` |
| 原始日志 | `a2_pdf_probe\readiness-bt.cli.log`、`readiness-32f8104.cli.log`、`readiness-74fct.cli.log`，以及各 run 的 `logs/execution.log`、`run_manifest.json`、`parse/`、`domain/`、`lake/` |
| 结构统计 | `a2_pdf_probe\pdf_structure_and_parser_summary.json`（仅结构/计数指标，不保存原始文本内容） |
| Admin 诊断复核 | `a2_pdf_probe\check_admin_plan.py` 与输出 `a2_pdf_probe\admin_plan_error_probe.json` |

本次使用 `D:\Program Files (x86)\python\python.exe`、`PYTHONPATH=E:\workspace\icpdf-extractor-stage-b1\src`，直接调用固定基线 Stage B-1 CLI，将输出写入独立证据目录；**未写入试点数据库/试点存储，未修改源代码、配置、既有解析数据或历史提交**。为遵守“不将文件内容或敏感业务数据写入不必要的日志或报告”，本报告只记录格式、大小、页数、结构统计、阶段状态和错误码，不记录原始文本/候选 raw_text。

主要复现命令（在证据目录隔离输出）：

```powershell
$env:PYTHONPATH='E:\workspace\icpdf-extractor-stage-b1\src'
& 'D:\Program Files (x86)\python\python.exe' -m icpdf.cli stage-b1 `
  --pdf '<PDF 绝对路径>' --mpn <MPN> `
  --out 'E:\workspace\.scratch\wo-dsbit-production-local-readiness-01\a2_pdf_probe\runs' `
  --run-id <readiness-bt|readiness-32f8104|readiness-74fct>
```

## 2. 输入文件与 PDF 结构

| 用例 | 文件 | 大小 (bytes) | SHA-256 | 格式/Producer | 页数/加密 | 文本与结构指标 |
|---|---|---:|---|---|---|---|
| 成功对照 | `74FCT16244CTPVCTG4__cy74fct16244t.pdf` | 63,694 | `718c5ef091ce8b60c83da6cbf13bb3ebaea1d41af0a891f831aa553f3924c4bc` | `%PDF-1.2`，Acrobat Distiller 4.05 | 8 页，未加密 | 每页 151–2,867 字符，共 28 个文本块区域（PyMuPDF blocks），7 页含 1 个图像，矢量路径共 3,220；存在 `%%EOF` |
| 失败 1 | `BT-MSPAUDSINK__Bluetooth_20_26_20MSP430_QSG.pdf` | 21,947 | `19b943e2d01c8f18ab82f6a438b225f0d85d88b770e6421a239cebb85e33f12f` | `%PDF-1.6`，iText 2.1.7 | 2 页，未加密 | 第1页 2,065 字符/18 blocks，第2页 6,459 字符/16 blocks；0 图像，矢量路径 16+13=29；存在 `%%EOF`，原生文本可提取 |
| 失败 2 | `32F8104-CNR__32F8104.pdf` | 33,163 | `abaceb57e042116b8d7a4e38b1cd337b1fd002759b89903e5c55df22ef1ec221` | `%PDF-1.1`，Acrobat Distiller 3.01 | 1 页，未加密 | 1,978 字符/67 blocks，0 图像，矢量路径 216；存在 `%%EOF`，原生文本可提取 |

三个 PDF 均可被 PyMuPDF 正常打开并提取原生文本；无加密、无损坏迹象、非扫描图片型 PDF。失败原因不在 PDF 容器层。

## 3. 用例 1：`BT-MSPAUDSINK__Bluetooth_20_26_20MSP430_QSG.pdf`

### 3.1 实际执行结果（新探测 Run `readiness-bt`）

- `run_manifest.json`：`run_status=FAILED`，`failed_stage=parse`，`error.code=PARSE_EMPTY`，`error.message="parser returned zero candidates (empty parse result)"`，`implementation_commit=55852f126d50971c67c42f0c2613ae585217adfd`，`parser_fingerprint=1f71dc81b6bb18b06dec8cda6ac807b06fe01389c01118b1ad9c620f5403d0d4`。
- 阶段状态：`raw=PASS`，`parse=FAIL`，`domain/evidence/eval/parquet/duckdb=SKIPPED`；CLI 退出码 1。
- `logs/execution.log` 明确记录：`[parse] parser_call_failed: PARSE_EMPTY: parser returned zero candidates (empty parse result)`。
- 解析产物：
  - `parse/readiness-bt-parse/tables.json` 为 `[]`（0 表）；
  - `boundary_decisions.json` 的 `totals.table_count=0`、`decision_count=0`；
  - `text_blocks.json` 有 34 个文本块（两页 18+16），说明文本抽取正常，但未形成任何被接受的表格区域；
  - 无 `candidates`/`parameters` 产物（因为 parse 阶段失败）。
- 历史试点证据（`wo-dsbit-production-local-deployment-pilot-01\parser_pdf_probe`）也显示此前 probe 对该文件在 parse 阶段为空，与本次复现一致（未残留该次完整目录，本次已补齐完整 run 产物）。

### 3.2 原因判定

1. Parser 的候选参数来源于被识别并接受的表格区域（`table_detector.py` 的 `detect_tables_with_evidence` → 表格结构/语义评估；`candidate_registry.py` 从表格单元格生成 candidate）。该文件是可提取文本的 2 页 Quick Start Guide，版面没有符合表格检测阈值的参数表结构（0 个表区域被接受），因此 candidates=0。
2. Stage B-1 `orchestrator.py:158` 对零候选明确抛出 `PARSE_EMPTY`（“parser returned zero candidates (empty parse result)”），属于按现有规则显式失败，不是静默成功，也不是异常崩溃。
3. 结论：**输入文件本身属于非数据手册/无表格结构的文档类型（兼容性限制）**，不是文件损坏、不是解析器异常、也不是空数据伪造。`PARSE_EMPTY` 是对该输入的诚实失败结果。

### 3.3 是否需要代码修复

- **Parser 侧：不需要也不建议为单个文件强行修改解析器或放宽 `PARSE_EMPTY` 规则。** 按工单 B2 要求，应记录兼容性限制，不让零候选变成成功；该类 PDF 继续明确失败。
- **Admin 侧：发现一个独立的错误信息掩盖缺陷（建议作为阶段 B 最小诊断修复候选，需 Owner 明确授权）。**
  - 现象：此前试点中 Admin 对该文件记录为 `PARSER_RUN_UNEXPECTED_PDF`（“未预期 PDF 不能自动纳入六类产物”），未能保留真正的 `PARSE_EMPTY`。
  - 根因：parse 阶段失败时根 manifest 的 `parser_run_id=null`、`parser_run_dir=null`；但输出目录仍存在嵌套副本 `parse/<run_id>-parse/source.pdf`。`admin/src/dsbit_admin/parser_run_plan.py:413-451` 仅在 `parser_run_dir` 非空时识别该副本并归为 `DUPLICATE_SOURCE_PDF`；为空时落到 `lower.endswith(".pdf")`，触发 `ConflictError("PARSER_RUN_UNEXPECTED_PDF", ...)`。
  - 本次只读调用 `build_parser_run_plan` 复现：`readiness-bt` 返回 `PARSER_RUN_UNEXPECTED_PDF`，`details.path="parse/readiness-bt-parse/source.pdf"`（见 `admin_plan_error_probe.json`）。
  - 影响：任何在 parse 阶段失败且留下嵌套 `source.pdf` 副本的 Run，其真实错误码（如 `PARSE_EMPTY`）在 Admin 都会被掩盖为 `PARSER_RUN_UNEXPECTED_PDF`，降低错误可定位性。
  - 最小修复建议（阶段 B 授权后）：在 `build_parser_run_plan` 把 `parse/*/source.pdf` 或哈希等于 canonical `input/source.pdf` 的 PDF 识别为重复 source 副本并排除（保持 Artifact 状态语义不变，仍不登记为六类产物，Run 仍为 FAILED），从而保留 manifest 的 `PARSE_EMPTY` 错误摘要；不改变 Parser 输出，不伪造成功。

### 3.4 复现步骤

1. 使用固定提交 `55852f126d50971c67c42f0c2613ae585217adfd` 的 `icpdf.cli stage-b1` 对上述 PDF 指定新的 `--run-id` 和独立 `--out` 目录执行。
2. 观察 CLI 退出码 1；检查 `run_manifest.json` 得到 `failed_stage=parse` / `error.code=PARSE_EMPTY`；检查 `parse/<run-id>-parse/tables.json` 为空数组 `[]`。
3. （Admin 侧）在只读条件下调用 `build_parser_run_plan` 指向该 run 目录和 PDF 的 SHA-256/大小，可复现 `PARSER_RUN_UNEXPECTED_PDF`。

### 3.5 对其他 PDF 的潜在影响

- 所有无被接受表格区域/无表格结构的 PDF（用户指南、公告、纯正文/图片页、版式不符合表格检测的页面等）都会在 parse 阶段以 `PARSE_EMPTY` 失败；这是当前 Stage B-1 面向“数据手册表格抽取”的能力边界。
- 在 Admin 侧修复前，其中凡是 parse 阶段失败且产生嵌套 `source.pdf` 副本的运行都会显示 `PARSER_RUN_UNEXPECTED_PDF` 而非真实 `PARSE_EMPTY`；修复后此类文件仍会失败，但错误码可直接定位到 parse/空候选。对原本成功的表格型 PDF 无影响。

## 4. 用例 2：`32F8104-CNR__32F8104.pdf`

### 4.1 实际执行结果（新探测 Run `readiness-32f8104`）

- `run_manifest.json`：`run_status=FAILED`，`failed_stage=duckdb`，`error.code=DUCKDB_VERIFICATION_FAILED`，`error.message="DuckDB verification failed: parameter_run_identity: result 0 != expected 1"`，`parser_run_id=readiness-32f8104-parse`，`parser_run_dir=parse/readiness-32f8104-parse`；CLI 退出码 1。
- 阶段状态：`raw=PASS`、`parse=PASS`、`domain=PASS`、`evidence=PASS`、`eval=PASS`（QC=`PASS_WITH_WARNINGS`，2 warnings）、`parquet=PASS`、`duckdb=FAIL`（前 6 阶段通过）。
- 解析/领域数据：
  - parse：1 页、`tables=1`（1 个 partial 表，3 行）、`candidates=6`；
  - candidate 角色：`symbol` 2 个、`value` 4 个；`raw_text` 非空 6 个，但 **`normalized_value` 非空 0 个**；共 3 个 row group；
  - domain：`row_groups_total=3`，`quarantined_parameters=0`，`skipped_row_groups=3`，`formal_parameters=0`；3 个跳过组原因全部为 `no_numeric_value_role_candidate`；
  - evidence：`evidence_count=6`，`status=COMPLETE`，缺失 0；
  - parquet：`candidates.parquet` 6 行，`parameters.parquet` 0 行（与 manifest `quarantined_parameter_count=0` 一致）；
  - `lake/duckdb_verification.json` 共 10 项检查，9 项通过，唯一失败项是 `parameter_run_identity`：`SELECT count(*) FROM (SELECT DISTINCT run_id, source_sha256, parser_version, parser_fingerprint FROM read_parquet('.../parameters.parquet'))` 返回 `0`，期望 `1`。
  - 其余空表相关检查均通过：`parameter_row_count` 结果 0 = expected 0；`parameter_unique_ids` 0 = 0；`parameter_non_quarantined` 0 = 0；`join_parameters_to_candidates` 0；`candidate_run_identity` 1 = 1 且 `candidate_identity_values` 与该 Run 的 run_id/source_sha256/parser_version/parser_fingerprint 完全一致。

### 4.2 原因判定

1. **为什么 0 个隔离参数**：该 1 页 PDF 的表格检测把一处仅含非数值图形标签的 3 行区域识别为一个 partial 表，产生 6 个 candidate（symbol 2 / value 4）。由于所有 candidate 的 `normalized_value` 均为 null，`domain_adapter.py` 按既有规则将 3 个 row group 全部跳过（`no_numeric_value_role_candidate`），因此合法地产生 0 个隔离参数和空的 `parameters.parquet`。这既不是候选提取损坏，也不是“伪造空结果为成功”——domain/parquet 数字与计数链一致。
2. **为什么 DuckDB 失败**：`lake.py:286-294` 的 `parameter_run_identity` 检查对空表也固定执行 `SELECT count(*) FROM (SELECT DISTINCT run_id, source_sha256, parser_version, parser_fingerprint FROM parameters.parquet)` 并要求结果等于 `1`。SQL 对 0 行输入的 `SELECT DISTINCT` 返回 0 行，`count(*)=0`，与期望 1 冲突。该期望与同一验证中 `parameter_row_count` 明确期望 0 相互矛盾：只要 `quarantined_parameter_count=0`，就必然无法同时满足 `parameter_run_identity=1`。
3. 结论：**属于 Parser 的 DuckDB 校验逻辑缺陷（空集合处理错误）**，误把合法的零隔离参数 Run 判为失败；不是 PDF 不兼容、不是解析器提取异常、不是数据提取为空被掩盖。有效 PDF 解析结果（6 candidates/6 evidence/QC PASS_WITH_WARNINGS）被最后一步校验错误阻断。

### 4.3 是否需要代码修复

- **需要（建议纳入阶段 B B2，最小范围 Parser 校验修复，需 Owner 授权）。** 当前阶段 A 未修改任何代码。
- 修复原则（建议，未实施）：
  - 在 `lake.py` 完成 `parameter_row_count` 已确认 `parameters.parquet` 行数等于 `expected_parameters` 的前提下，对 `parameter_run_identity` 按 `expected_parameters` 处理：
    - 当 `expected_parameters == 0`：空表没有身份行可验证，应将结果 `0` 视为通过（或条件期望 `0`），而不是要求 `1`；
    - 当 `expected_parameters > 0`：保持要求存在且仅有当前 Run 的身份，并可同时校验身份字段值等于 `(run_id, source_sha256, parser_version, parser_fingerprint)`（与 `candidate_identity_values` 同样做值级核对），避免仅凭“只有 1 个不同身份”掩盖身份值错误；此为不降低标准、反而更精确。
  - 不改变 `PARSE_EMPTY` 语义、不把失败/空候选伪造成成功、不删除其他 DuckDB 检查、不修改 Artifact 类型/状态语义、不改变 PDF 处理规则。
  - 增加至少覆盖以下场景的测试：0 参数（应通过且最终 Run 状态按既有规则正常完成）、有 1 个/多个参数且身份正确（通过）、错误 run_id/source_sha256/parser_version/parser_fingerprint（失败）、多身份混合（失败）。
- 预期结果：本 PDF 修复后不会变成“空解析成功”，而是保留 6 candidates / 6 evidence / 0 隔离参数 / QC PASS_WITH_WARNINGS 的真实结果并正常完成 DuckDB 校验；`parameters.parquet` 仍 0 行、无伪造参数。

### 4.4 复现步骤

1. 用固定提交 `55852f126d50971c67c42f0c2613ae585217adfd` 执行 `python -m icpdf.cli stage-b1 --pdf ...32F8104-CNR__32F8104.pdf --mpn READINESS-32F8104 --out <证据目录> --run-id readiness-32f8104`。
2. 观察 `domain/domain_result.json` 的 3 个 skipped row groups（`no_numeric_value_role_candidate`）、`quarantined_parameters=0`；`lake/lake_manifest.json`/`parameters.parquet` 为 0 行。
3. 观察 `lake/duckdb_verification.json`：`parameter_row_count=0` 通过，但 `parameter_run_identity result 0 != expected 1` 失败；`logs/execution.log` 最后阶段记 `DUCKDB_VERIFICATION_FAILED`。

### 4.5 对其他 PDF 的潜在影响

- 任何产生 **0 个隔离参数** 且会进入 DuckDB 阶段的 PDF（例如候选表存在但无数值列/无数值 normalized_value、全部行被 domain 合法跳过；或表格型 PDF 无满足条件的参数行）都会遇到同一 `parameter_run_identity` 假失败。此类 PDF 当前无论上游解析/证据是否完整都会被最后一步校验阻断。
- 具有 ≥1 个隔离参数的 Run 不受该失败影响（当前成功对照 28 个参数，identity count=1 通过）；但现有 `parameter_run_identity` 只校验 DISTINCT 行数=1 而不校验值，若未来出现身份字段被污染的 1 行 parquet 可能漏检，建议按 4.3 的值级核对一并补强。
- 该缺陷与 PDF 兼容性无关；修复只改变验证逻辑的空集/值校验，不会影响已成功的表格型 PDF 的产物内容，但应在阶段 B 对成功 PDF 做全量回归确认 DuckDB 结果与之前一致。

## 5. 成功对照：`74FCT16244CTPVCTG4__cy74fct16244t.pdf`

- 新探测 Run `readiness-74fct`（同一 Parser 基线提交与指纹）：
  - `run_status=COMPLETED`，`failed_stage=null`；`raw/parse/domain/evidence/eval/parquet/duckdb` 全部 PASS；
  - 8 页、14 表、426 candidates、426 evidence、28 隔离参数、0 正式参数，QC=`PASS_WITH_WARNINGS`；`duckdb_verification.json` 全部检查 PASS（含 `parameter_run_identity=1`）。
- 与失败用例的关键差异：
  - 成功用例：含足够数值候选，domain 产生 28 个隔离参数 → `parameters.parquet` 非空（28 行）→ `parameter_run_identity` 有且仅有 1 个当前 Run 身份，正常通过；
  - 32F8104：所有候选无数值 normalized_value → `parameters.parquet` 空（0 行）→ 触发空集 identity 假失败；
  - BT-MSPAUDSINK：没有识别到表结构（0 表 → 0 候选）→ 在 parse 阶段按设计 `PARSE_EMPTY`，未进入 domain/DuckDB。
- 历史试点 `parser_pdf_probe\probe_2` / `probe_3` 的 manifest 显示 `3584JM__3584.pdf` 与 `DAC707KP-6__MICRF103YM-Micrel-datasheet-21204957.pdf` 当时均为 `COMPLETED`（分别 7 页/126 candidates/15 隔离参数、7 页/146 candidates/28 隔离参数），与“其余失败探测文件”的早期摘要不一致；本工单只聚焦已明确的两种失败，本次未重新探测 `8418501HA__84185D.pdf`，如需纳入可另做定向复核。

## 6. 阶段 A2 结论与证据缺口

| 问题 | 结论 | 归属 | 阶段 B 建议 |
|---|---|---|---|
| BT PDF 为何 PARSE_EMPTY | 2 页纯文本指南，0 个被接受表格区域 → 0 candidates → 按设计 `PARSE_EMPTY` | 输入文档类型/表格结构兼容性限制 | 不修改 Parser；记录兼容性限制 |
| Admin 为何显示 `PARSER_RUN_UNEXPECTED_PDF` | parse 失败时 root manifest `parser_run_dir=null`，嵌套 `source.pdf` 副本未被识别为重复副本 | Admin 诊断映射缺陷 | 可选最小修复 `parser_run_plan.py`，保留原始 `PARSE_EMPTY` 错误码 |
| 32F8104 为何 DuckDB 校验失败 | 6 candidates 全部无数值 normalized_value → 0 隔离参数合法；空 `parameters.parquet` 违反 `parameter_run_identity` 固定期望 1 | Parser DuckDB 校验逻辑缺陷 | 最小修复 `lake.py` 空参数身份校验并补强值级校验与测试 |
| 是否存在数据损坏/加密/扫描件 | 否；两文件均可正常打开并提取原生文本，无加密、无异常 EOF 缺失 | — | — |

尚无法在阶段 A 直接验证的内容：阶段 B 修复后的实际响应时间与语义等价性、修复后 32F8104 的完整 Parser Run 登记与 Admin 展示（需阶段 B 授权后执行）；目前这些均保持待验证状态，不在阶段 A 宣称已修复。
