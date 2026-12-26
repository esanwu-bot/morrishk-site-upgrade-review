# Stage B 测试与证据记录

- 工单：`WO-DSB-PDF-STAGE-B-IMPLEMENTATION-INVENTORY-01`
- 记录时间：2026-12-26（Asia/Shanghai）
- 代码基线：`E:\workspace\icpdf-extractor` @ `96ec641547880910ec3989c3f797d666291e0067`，分支 `feat/product-read-wp04-functional-integration-20261224`
- 原始日志目录：本包 `evidence/`
- 执行环境：Windows 本机；`py -3.13`（`D:\Program Files (x86)\python\python.exe`，Python 3.13.15）；`core.autocrlf=true`
- 公共环境变量：`PYTHONDONTWRITEBYTECODE=1`
- 通用参数：`-p no:cacheprovider`（不写 pytest 缓存）；`-o addopts=`（避免 pyproject 的 `-q` 叠加导致汇总行被抑制）
- 未新增、修改或删除任何测试文件；未改动源码仓库已有脏文件

## 1. 执行汇总

| # | 执行项 | 命令摘要 | 结果 | 耗时 | 证据文件 |
|---|---|---|---|---|---|
| 1 | Stage B 相关全量套件（unit + integration，排除 product_read/DB 相关文件） | `py -3.13 -m pytest -o addopts= -q -p no:cacheprovider tests/unit tests/integration --ignore=...`（18 个 ignore，见 §3） | **920 passed, 1 failed, 2 xfailed** | 198.60s | `evidence/pytest_stage_b_relevant.log` |
| 2 | unit 拆分（排除 `test_assembly.py` 与 product_read 单测） | `py -3.13 -m pytest -o addopts= -q -p no:cacheprovider tests/unit --ignore=tests/unit/test_assembly.py --ignore=...`（6 个 product_read 单测） | **696 passed** | 36.45s | `evidence/pytest_unit_stage_b.log` |
| 3 | integration 拆分（排除 product_read 集成测试） | `py -3.13 -m pytest -o addopts= -q -p no:cacheprovider tests/integration --ignore=...`（12 个 product_read 集成测试） | **172 passed, 2 xfailed** | 179.87s | `evidence/pytest_integration_stage_b.log` |
| 4 | `test_assembly.py` 单独复核 | `py -3.13 -m pytest -o addopts= -q -p no:cacheprovider tests/unit/test_assembly.py` | **52 passed, 1 failed** | 9.25s | `evidence/pytest_test_assembly.log` |
| 5 | Lake 血缘只读校验 | `py -3.13 lake/_verify_lineage.py` | 2 个 run，**0 失败** | — | `evidence/lake_verify_lineage.log` |
| 6 | DuckDB/Parquet 只读演示查询 | `py -3.13 lake/_query_demo.py` | Q1-Q4 全部执行成功；单 run `candidates=1448`、`tables=14`、`pages_with_candidates=11`、`value_cells=1025`；Q2 同条件 `runs_with_same_conditions=2`；Q4 PK=1/UNIQUE=0 | — | `evidence/lake_query_demo.log` |
| 7 | S3 探测脚本 `--local` | `py -3.13 lake/_s3_connectivity_test.py --local` | 退出码 0；`rows=2896`, `runs=2`, `tables=14`, `pages=11`, `value_cells=2050` | 63 ms（脚本输出） | `evidence/lake_s3_local.log` |
| 8 | S3 探测脚本 `--s3`（清空凭据） | 清空 `S3_ENDPOINT/S3_BUCKET/S3_KEY/S3_SECRET` 后 `py -3.13 lake/_s3_connectivity_test.py --s3` | 退出码 **2**；未发起请求 | — | `evidence/lake_s3_missing_credentials.log` |
| 9 | 当前 Parser 指纹重算 | 只读 Python 脚本，按 `_env_and_manifest.py` 规则对 `src/icpdf/parser/*.py` 27 个文件重算 | 27 个 `.py`；当前工作区指纹 `7e70c1f8...32dca`，与 lake 硬编码一致 | — | `evidence/parser_fingerprint_check.log` |
| 10 | 测试收集节点清单 | `py -3.13 -m pytest --collect-only -q -o addopts= -p no:cacheprovider tests/unit tests/integration` | 已保存全部节点 ID（1254 个含 product_read；用于按文件计数） | — | `evidence/pytest_collected_nodes.txt` |

### 1.1 唯一失败项说明

失败用例：

`tests/unit/test_assembly.py::test_a1_10_pipeline_py_is_byte_identical_to_the_authorised_snapshot`

- 失败断言：工作区 `src/icpdf/parser/pipeline.py` 原始字节 SHA-256 `86c0054969572c17f8bc19d5bd14f332053a5926c0a2300777c79ac6ab1b2fa5` ≠ 测试期望 `3394bb66e94c000fd726d466cb5c56ab6a0747c9bcfdfee3f44684a11d4bef0a`。
- 原因核验：该文件 8,533 字节，`crlf=198`、`bare_lf=0`；将 CRLF 归一化为 LF 后 SHA-256 = `3394bb66e94c000fd726d466cb5c56ab6a0747c9bcfdfee3f44684a11d4bef0a`，与期望完全一致。`core.autocrlf=true` 为工作区配置。
- 既有记录：`workbench/gate6a_replay/audit/parser_commit.txt` 第 43-49 行已记载同一问题，并指出 `pipeline.py` 未被改动。
- 判定：**环境行尾导致的既有快照失败，不是本轮代码修改，不代表 Parser 逻辑回归**；仍需在 CI/基线中修复行尾策略或改用 LF 归一化哈希。

### 1.2 两个 xfailed 说明

`tests/integration/test_phase14_s1.py` 中 2 个测试标记为 `pytest.xfail("S3 drawing/schematic gate not implemented in S1")`（位置约第 103、113 行）。该 “S3” 指 Phase 1.4 的 drawing/schematic gate，**不是对象存储 S3**；属于既有明确 xfail，不是本轮失败。

### 1.3 未执行项及原因

| 项 | 未执行原因 | 边界说明 |
|---|---|---|
| `lake/_build_lake.py` | 会写 `lake/raw_layer`、`lake/parse_layer`、`lake/eval_layer` 并删除/重建 `lake/catalog.duckdb` | 工单只授权只读盘点、不得改变已有数据状态；本轮只使用已有 V101 产物做只读校验/查询 |
| `lake/_negative_tests.py` | 会在 `lake/eval_layer/gold` 下临时创建并删除 `gold_v9.9.9`，并在 `lake/eval_layer`/`parse_layer` 创建临时目录 | 超出严格只读边界；仅静态核对代码，不宣称执行通过 |
| `workbench/serve_parser.py` / `workbench/parse_worker.py` | 默认冻结（`ICEX_WORKBENCH_ALLOW_PARSE=0`），且需启动服务/子进程；本工单只读盘点无需启动服务 | 未启动任何服务或 Worker；Worker 状态按代码审查 + 历史记录判定 |
| `product_read` 的数据库/集成测试（12 个 integration + 6 个 unit 文件） | 工单明确不授权“连接数据库或执行数据库迁移”；为保守边界整组排除 | 未连接 PostgreSQL、未执行迁移、未读写数据库；这些能力在矩阵中按代码路径和未执行证据单独标注 |

### 1.4 排除的 product_read 测试文件（未执行）

- `tests/integration/test_product_read_api_contract.py`
- `tests/integration/test_product_read_audit.py`
- `tests/integration/test_product_read_auth_contract.py`
- `tests/integration/test_product_read_internal_error_path.py`
- `tests/integration/test_product_read_output_boundary.py`
- `tests/integration/test_product_read_postgres_e2e.py`
- `tests/integration/test_product_read_postgres_repository.py`
- `tests/integration/test_product_read_r2_followup.py`
- `tests/integration/test_product_read_request_validation.py`（该文件在盘点前已被用户/其他工作流修改为 dirty）
- `tests/integration/test_product_read_wp03_local_e2e.py`
- `tests/integration/test_product_read_wp04_business_integration.py`
- `tests/integration/test_product_read_wp04_mapping.py`
- `tests/unit/test_product_read_config.py`
- `tests/unit/test_product_read_error_model.py`
- `tests/unit/test_product_read_jwt_verifier.py`
- `tests/unit/test_product_read_model_immutability.py`
- `tests/unit/test_product_read_repository.py`
- `tests/unit/test_wp04_local_client.py`

## 2. 工单要求的十类测试逐项记录

> 说明：以下“测试文件/用例”均来自当前提交的 `tests/` 目录；列入的文件在本轮全量相关套件中实际执行。除明确列出的 `test_a1_10...` 失败外，其余均通过（全量结果 920 passed / 1 failed / 2 xfailed）。本轮未按每个文件单独重跑，因此除 §1 拆分组外不虚构逐文件耗时。除特别说明外，测试使用 `tmp_path`/`tests/fixtures/synthetic.py` 构造合成 PDF/JSON，不读取真实客户 PDF。

| 测试类别 | 测试文件路径与代表用例 | 是否实际执行 | 命令与结果 | 测试数据 | 证据文件 |
|---|---|---|---|---|---|
| 1. Parser 单元测试 | `tests/integration/test_phase1_pdf.py`（12 个，如 `test_loader_identity_and_geometry`、`test_corrupt_pdf_is_rejected`、`test_duplicate_value_in_two_tables_stays_separate`、`test_candidate_ids_unique_and_table_bound`）；`tests/integration/test_a2_table_decision.py`（26）；`tests/unit/test_assembly.py`（53）；`tests/unit/test_visual_structure.py`（21）；`tests/unit/test_table_regions.py`（9）；`tests/unit/test_header_sides.py`（31）；`tests/unit/test_logical_candidates.py`（16）；`tests/unit/test_rule_primitives.py`；`tests/unit/test_structure_lattice.py`；`tests/integration/test_phase14_s2.py`（11）；`tests/integration/test_phase14_primitive_audit.py`（16）；`tests/integration/test_coordinate_chain.py`（9） | 是（全量相关套件 + 独立 unit 拆分） | `py -3.13 -m pytest -o addopts= -q -p no:cacheprovider tests/unit tests/integration --ignore=...`；unit 拆分 696 passed；assembly 52 passed/1 failed；全量 920 passed/1 failed/2 xfailed | 合成 PDF/临时目录/fixture；`test_phase1_pdf.py` 顶部注明 “against synthetic PDFs” | `evidence/pytest_stage_b_relevant.log`、`evidence/pytest_unit_stage_b.log`、`evidence/pytest_test_assembly.log` |
| 2. Domain 和 Schema 测试 | `tests/unit/test_domain_contract.py`（27）；`tests/unit/test_evidence_validation.py`（44）；`tests/unit/test_eval_jsonio.py`（17）；`tests/unit/test_eval_manifests.py`（19）；`tests/unit/test_table_params_snapshot.py`（14） | 是（unit 拆分） | unit 拆分 696 passed（含上述文件）；无失败 | 合成 JSON/模型夹具；`tmp_path` | `evidence/pytest_unit_stage_b.log`、`evidence/pytest_stage_b_relevant.log` |
| 3. Evidence 定位及来源追溯测试 | `tests/unit/test_evidence_validation.py`（44；如 bbox 包含、页边界、header/role 绑定）；`tests/unit/test_a3_e1_evidence.py`（22；如 `test_e1_01_bound_table_bbox_reaches_a_registry_handle`、`test_e1_03_duplicate_evidence_key_raises_and_preserves_state`）；`tests/integration/test_a3_e1_chain.py`（18）；`tests/integration/test_phase1_pdf.py::test_candidate_ids_unique_and_table_bound`、`test_multipage_tables_keep_page_binding` | 是（unit + integration 拆分） | unit 696 passed；integration 172 passed/2 xfailed；无失败 | 合成候选/表/JSON；`tmp_path` | `evidence/pytest_unit_stage_b.log`、`evidence/pytest_integration_stage_b.log` |
| 4. 重复解析和 Diff 测试 | 定时/确定性相关：`tests/unit/test_a3_e1_evidence.py::test_e1_02_two_runs_serialise_to_identical_bytes`、`test_e1_02_same_context_same_owner_same_id`；`tests/unit/test_assembly.py::test_a1_08_projection_is_deterministic_on_same_snapshot` 等；`tests/integration/test_phase1_pdf.py` 的单 PDF 重复调用夹具 | 部分执行：上述确定性/快照用例实际执行；**未发现专门的重复解析 Diff 测试，未运行任何 Diff 工具** | 全量 920 passed/1 failed/2 xfailed；`test_a1_10...` 因 CRLF 快照失败；确定性用例通过 | 合成数据/临时 Run 目录 | `evidence/pytest_stage_b_relevant.log`、`evidence/pytest_test_assembly.log` |
| 5. Raw / Parse / Eval 数据关联测试 | 无 pytest 专项测试文件；关联验证由 `lake/_verify_lineage.py` 提供（检查 run_id/source_sha256/raw 目录/实算 hash/`RAW.json`/Gold manifest/evaluator SHA） | 是（只读脚本，不是 pytest） | `py -3.13 lake/_verify_lineage.py`：2 个 run，0 失败；输出 `链条：V101-20261112T231416Z-ff12 → raw 059d448c... → gold_v1.0.0 → semantic 0.00%` 与 `V101-20261112T231418Z-4ff6` 同链条 | 既有本地 V101 replay 产物（1 个 raw PDF、2 个 run、Gold v1.0.0）；未读取新客户 PDF | `evidence/lake_verify_lineage.log` |
| 6. DuckDB / Parquet 读写测试（如已有） | 无 pytest 专项测试文件；`lake/_query_demo.py`（Q1-Q4 只读查询）；`lake/_s3_connectivity_test.py --local`（DuckDB 读本地 Parquet） | 部分执行：只读查询/读取实际执行；**未执行写路径**（`_build_lake.py` 会重建 catalog，未运行） | `py -3.13 lake/_query_demo.py` 成功 Q1-Q4（单 run candidates=1448、tables=14、pages=11、value_cells=1025；Q2 同 reproducibility_key=2；Q4 PK=1/UNIQUE=0）；`--local` 成功 rows=2896 | 既有 V101 Parquet/DuckDB catalog（本地未 tracked） | `evidence/lake_query_demo.log`、`evidence/lake_s3_local.log` |
| 7. S3 对象读写与完整性测试（如已有） | 无 pytest 专项测试文件；仅有 `lake/_s3_connectivity_test.py`（`--local`/`--s3` 连通性探测） | 部分执行：`--local` 执行成功；`--s3` 在清空凭据下执行，退出码 2；**未执行真实 S3 读/写/完整性测试** | `py -3.13 lake/_s3_connectivity_test.py --local` 退出码 0；清空 `S3_*` 后 `--s3` 退出码 2，未发起请求 | 本地 Parquet；无真实 Bucket/凭据 | `evidence/lake_s3_local.log`、`evidence/lake_s3_missing_credentials.log` |
| 8. Worker 任务状态、失败和重试测试（如已有） | 无 Stage B Parser Worker 专项测试；仅有 `tests/unit/test_security_http_boundary.py`（27）覆盖 HTTP 边界（测试中使用 stub/不实际启动生产解析 Worker） | **未执行 Worker 专项测试**；HTTP 边界单测已执行并通过 | unit 696 passed（含 `test_security_http_boundary.py`）；未启动 `serve_parser.py`/`parse_worker.py` | 合成 HTTP 请求/测试夹具 | `evidence/pytest_unit_stage_b.log`；历史 `runs/gate6a_replay_v2_postfix/per_sample/V101/_worker_record.json` 仅作参考，不作为本轮执行证据 |
| 9. 跨 PDF 产品关联测试（如已有） | 无。`grep` 未发现 cross-document/global product 相关测试 | 否（无测试可执行） | — | — | — |
| 10. 端到端 Pipeline 测试（如已有） | `tests/integration/test_phase1_pdf.py`（12：合成 PDF → `parse_pdf` → run 产物）；`tests/integration/test_a3_e1_chain.py`（18）；`tests/integration/test_s2b_sandbox.py`（25，隔离沙箱）；`tests/integration/test_a3_w1_pipeline_wiring.py`（13）；`tests/integration/test_a2_table_decision.py`（26） | 是（单 PDF Parser 端到端/沙箱链） | integration 拆分 172 passed/2 xfailed；无失败 | 合成 PDF/沙箱 fixture/`tmp_path` | `evidence/pytest_integration_stage_b.log` |

## 3. 关键结论与边界披露

1. **实际执行结果只代表当前工作区代码与测试**：本轮 HEAD `96ec641...`，工作区 `src/icpdf/parser` 27 个 `.py` 的合并 SHA-256 与 lake 记录的 v2 postfix 指纹一致；测试失败仅 `test_a1_10...` 的 CRLF 行尾快照问题。
2. **不将测试通过等同于 Stage B 全链完成**：现有通过测试覆盖 Parser/Domain/候选证据/沙箱链；没有覆盖 Raw 自动落盘、Eval 运行时调用、Parquet/DuckDB 写路径、Worker 任务/重试、跨 PDF 关联、Global Product ID 或产品主档写入。
3. **不将历史证据当作本轮执行**：`workbench/gate6a_replay/artifacts/v3_metrics.json`、`error_matrix_105.csv`、`_worker_record.json` 为历史产物；本轮仅读取/校验其与 lake 的哈希/外键关系。
4. **没有连接数据库、S3 或读取真实客户 PDF**：`product_read` 相关测试全部排除；`lake_verify_lineage.py` 校验的 V101 `source.pdf` 为仓库本地既有 replay 产物，本轮只计算哈希，未上传或外传。
5. **未修改仓库**：盘点后 `git status --porcelain` 与盘点前完全一致，未产生新的 tracked/untracked 文件（所有证据日志和报告写入项目目录下的审核资料包）。

## 4. 证据文件索引

路径均相对于本审核资料包目录：

| 文件 | 内容 |
|---|---|
| `evidence/pytest_stage_b_relevant.log` | 全量相关套件完整输出与汇总行（920 passed / 1 failed / 2 xfailed，198.60s） |
| `evidence/pytest_unit_stage_b.log` | unit 拆分输出（696 passed，36.45s） |
| `evidence/pytest_integration_stage_b.log` | integration 拆分输出（172 passed / 2 xfailed，179.87s） |
| `evidence/pytest_test_assembly.log` | `test_assembly.py` 输出（52 passed / 1 failed，9.25s）及失败断言 |
| `evidence/pytest_collected_nodes.txt` | 测试收集节点 ID 清单 |
| `evidence/lake_verify_lineage.log` | 两个 V101 run 的 raw/parse/eval 血缘与哈希校验输出 |
| `evidence/lake_query_demo.log` | Q1-Q4 DuckDB/Parquet 只读查询输出 |
| `evidence/lake_s3_local.log` | `--local` Parquet 读取输出 |
| `evidence/lake_s3_missing_credentials.log` | 清空凭据后 `--s3` 退出码 2 的输出 |
| `evidence/parser_fingerprint_check.log` | 27 个 parser `.py` 重算指纹与硬编码值对比 |