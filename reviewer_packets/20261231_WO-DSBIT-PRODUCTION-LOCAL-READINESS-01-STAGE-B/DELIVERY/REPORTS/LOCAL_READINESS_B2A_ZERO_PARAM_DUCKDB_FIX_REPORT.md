# LOCAL_READINESS_B2A_ZERO_PARAM_DUCKDB_FIX_REPORT

- 工单：`WO-DSBIT-PRODUCTION-LOCAL-READINESS-01` 阶段 B（B2a）
- 授权：Owner `OWNER_AUTHORIZED`
- 实施分支：`feat/wo-dsbit-readiness-01-b2a-zero-param`（Parser worktree `E:\workspace\.scratch\dsbit-readiness-01-parser`，基于 `55852f126d50971c67c42f0c2613ae585217adfd`）
- 实施提交：`86bd55209b1ef521a511dee9049c6bba582ac514`
- 变更文件：`src/icpdf/stage_b1/lake.py`；新增测试 `tests/integration/test_stage_b1_parameter_identity.py`
- 日期：2026-12-31（Asia/Shanghai）

## 1. 根因与修复

原实现 `lake.py` 的 `parameter_run_identity` 无条件要求 `SELECT count(*) FROM (SELECT DISTINCT run_id, source_sha256, parser_version, parser_fingerprint FROM parameters)` 等于 `1`。当合法解析结果产生 0 个隔离参数、`parameters.parquet` 为 0 行时，DISTINCT 结果为 0，被误报失败，进而导致 `DUCKDB_VERIFICATION_FAILED`。

最小修复：
1. `parameter_run_identity` 期望值改为 `0 if expected_parameters == 0 else 1`：空参数表要求 identity 行数为 0；非空参数表仍严格要求为 1。
2. 新增 `parameter_identity_missing` 查询：检查 `run_id` / `source_sha256` / `parser_version` / `parser_fingerprint` 任一为 NULL 或空字符串的参数行数，期望必须为 0（非空表缺失身份将失败）。
3. 新增 `parameter_identity_values` 查询：读取 `SELECT DISTINCT` 身份四元组；`expected_parameters == 0` 时期望 `[]`，非空时期望精确等于 `[[run_id, source_sha256, parser_version, parser_fingerprint]]`。用于捕获错误身份与混合身份。
4. 保持既有 `parameter_row_count`、`parameter_unique_ids`、`parameter_non_quarantined`、`join_parameters_to_candidates` 及其他 DuckDB 校验不变；失败继续写 `lake/duckdb_verification.json` 并抛出 `LakeStageError`，不把空解析或失败结果伪造成成功。

## 2. 自动化测试（新增 8 项，全部通过）

测试文件：`tests/integration/test_stage_b1_parameter_identity.py`
运行：`PYTHONPATH=src D:\Program Files (x86)\python\python.exe -m pytest tests/integration/test_stage_b1_parameter_identity.py -q`
结果：**8 passed**。

| 场景 | 测试 | 预期与结果 |
|---|---|---|
| 空表（expected_parameters=0，parameters 0 行） | `test_empty_parameter_table_passes_identity_verification` | PASS；`parameter_run_identity result=0 expected=0`、`parameter_identity_missing=0`、`parameter_identity_values result=[] expected=[]` |
| 正确身份（非空） | `test_correct_non_empty_parameter_identity_passes` | PASS；四元组精确匹配当前 Run identity |
| 缺失身份（`run_id=None`、`source_sha256=""`、`parser_fingerprint=None`） | `test_missing_parameter_identity_fails`（3 组参数化） | FAIL；`parameter_identity_missing` 与 `parameter_identity_values` 均失败 |
| 错误身份（`run_id="other-run"`） | `test_wrong_parameter_identity_fails` | FAIL；`parameter_identity_values` 失败 |
| 混合身份（2 行参数，1 行正确 + 1 行错误 `source_sha256`） | `test_mixed_parameter_identity_fails` | FAIL；`parameter_run_identity result=2 expected=1` 失败且 identity values 失败 |
| 期望空表但实际出现参数行 | `test_unexpected_parameter_row_when_empty_expected_still_fails` | FAIL；row_count / identity count / identity values 均失败（fail-closed） |

相关回归：
- `tests/integration/test_stage_b1_e2e.py` + 新测试：**20 passed**（含原 Stage B-1 成功/失败路径回归）。
- Parser 全量测试：**1138 passed, 21 skipped, 2 xfailed, 1 failed**。唯一失败为既有环境行尾测试 `tests/unit/test_assembly.py::test_a1_10_pipeline_py_is_byte_identical_to_the_authorised_snapshot`；该测试在未修改的基线 worktree `E:\workspace\icpdf-extractor-stage-b1` 上同样失败。原因：仓库 `core.autocrlf=true` 使 `pipeline.py` 工作树为 CRLF（SHA-256 `86c005...`），测试期望 LF 快照 `3394bb66...`；将文件 CRLF→LF 归一化后的 SHA-256 正好为 `3394bb66...`。非本次 B2a 代码变更引入，按披露记录，未修改该测试或基线文件。

## 3. 真实 PDF 重测与回归验证

原始证据：`b2a/runs/`、`b2a/b2a_retest_verification.json`、`logs/stageb-*.cli.log`、`logs/b2a_verify.log`。

| PDF / Run | 阶段 A | 阶段 B（修复后） | 产物校验 |
|---|---|---|---|
| `32F8104-CNR__32F8104.pdf`（原失败）`stageb-32f8104` | FAILED / duckdb：`parameter_run_identity: result 0 != expected 1` | **COMPLETED / PASS_WITH_WARNINGS**；pages=1，tables=1，candidates=6，evidence=6，quarantined_parameters=0，formal_parameters=0；DuckDB **PASS**；`parameter_run_identity=0 expected=0`、`parameter_identity_missing=0`、`parameter_identity_values=[] expected=[]` | manifest 23 个文件全部存在且大小/SHA-256 逐一校验 OK（`artifacts_verified_bad=[]`）；未伪造参数（0 参数真实保留） |
| `74FCT16244CTPVCTG4__cy74fct16244t.pdf`（原成功回归）`stageb-74fct` | COMPLETED / PASS_WITH_WARNINGS | **COMPLETED / PASS_WITH_WARNINGS**；pages=8，tables=14，candidates=426，evidence=426，quarantined_parameters=28，formal_parameters=0；DuckDB **PASS**；`parameter_run_identity=1 expected=1`，identity 四元组精确匹配 | manifest 28 个文件全部校验 OK；关键计数与阶段 A 对照一致 |
| `BT-MSPAUDSINK__Bluetooth_20_26_20MSP430_QSG.pdf`（Quick Start Guide）`stageb-bt` | FAILED / parse / `PARSE_EMPTY` | **保持 FAILED / parse / `PARSE_EMPTY`**（"parser returned zero candidates (empty parse result)"）；未进入 DuckDB | 未将失败伪造成成功；兼容性限制不变 |

## 4. 证据文件

- 代码差异：`changes/parser_b2a.diff`、`changes/parser_commit.txt`
- 重测 CLI 日志：`logs/stageb-32f8104.cli.log`、`logs/stageb-74fct.cli.log`、`logs/stageb-bt.cli.log`
- 校验脚本与结果：`b2a/verify_b2a_runs.py`、`b2a/b2a_retest_verification.json`、`logs/b2a_verify.log`
- 测试日志：`logs/parser_pytest_full.log`（全量）及本次新增测试运行记录
