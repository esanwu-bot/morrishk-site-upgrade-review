# LOCAL_READINESS_B1_RESULTS_PERFORMANCE_REPORT

- 工单：`WO-DSBIT-PRODUCTION-LOCAL-READINESS-01` 阶段 B（B1）
- 授权：Owner `OWNER_AUTHORIZED`（B1/B2a/B2b 全部获准；本次不再拆分申请）
- 实施分支：`feat/wo-dsbit-readiness-01-stage-b`（Admin worktree `E:\workspace\.scratch\dsbit-readiness-01-admin`，基于 `f9bce6c441eca15ff4f361c5c4df682691fe320b`）
- 实施提交：`b66206c28a8eca46ecd80e727f323963a48b5f39`（Admin；同时包含 B2b）
- 变更文件：`admin/src/dsbit_admin/service.py`；测试 `admin/tests/test_parser_run_review.py`
- 日期：2026-12-31（Asia/Shanghai）

## 1. 代码变更（最小范围）

1. `AdminService.get_parser_run_results` 将 162 Evidence + 28 CANDIDATE_PARAMETER 的逐条 `store.get_latest_artifact_review(...)` 替换为**单次** `store.list_artifact_reviews(parser_run_id=...)`，在内存中按 `(target_type, target_id)` 建立最新审核索引（按列表顺序 + `revision >=` 覆盖，保持与既有 `get_latest_artifact_review` 的最新 revision 语义一致）。
2. `_load_run_json_artifacts` 增加可选 `artifacts` 入参，`_results_context` 复用已读取的 run artifacts 列表，消除一次重复 `list_artifacts(parser_run_id=...)`。
3. `artifacts` 列表与 `artifact_verification_summary` 复用同一次 `_artifact_verification_brief` 结果，避免对 21 个 artifact 重复校验（原实现摘要再调用 21 次）。

未修改 API 路径、权限校验（仍为 `ensure_permission(..., "doc.read")`）、响应字段、业务语义、数据库结构/权限，未加入分页/缓存/异步化，未删除任何字段或数据。

## 2. 修复前后 Results 性能对比（同一 Run / 同数据集 / 同权限）

- 规范 Run：`ar-20261231T095042-fb9cf4ce`
- 数据库：本地 `dsbit_production_pilot_local`（127.0.0.1:5432，role=`dsbit_admin_app`，trust 本地）
- 测试方式：uvicorn 127.0.0.1:18092 in-process + `urllib.request` HTTP GET 7 次；FastAPI 依赖覆盖固定只读 Principal（R5），不登录、不写 session/audit；Python 3.13.15（`D:\Program Files (x86)\python\python.exe`）。

| 指标 | 阶段 A 基线（f9bce6c） | 阶段 B 修复后（b66206c） |
|---|---:|---:|
| 请求次数 | 7 | 7 |
| 中位耗时 | 12,547.145 ms | **588.321 ms** |
| min / max | 12,213.926 / 13,181.087 ms | 487.676 / 772.000 ms |
| mean | 12,547.000 ms | 587.759 ms |
| 响应体大小 | 259,321 bytes | 259,321 bytes |
| 响应体 SHA-256 | `4993ab5ae25e03a251cd1f123e7ce5a5a5af3a72bfd6eab718d8bc63decf18e2` | `4993ab5ae25e03a251cd1f123e7ce5a5a5af3a72bfd6eab718d8bc63decf18e2` |
| 7 次请求状态/响应体 | 均 HTTP 200、均 259,321 bytes | 均 HTTP 200、均 259,321 bytes 且 7 次 SHA 完全一致 |
| 验收目标 | — | 中位 ≤ 1,000 ms：**PASS**（约 21.3× 提升） |

阶段 B 7 次实测：772.000 / 664.704 / 588.321 / 612.181 / 491.959 / 497.473 / 487.676 ms。

### 2.1 修复后单次直接服务调用插桩

- 总服务耗时：435.616 ms（基线阶段 A 11,830.825 ms；本次基线采样 12,810.080 ms）
- `json.dumps` 序列化：6.698 ms，259,321 bytes
- `store.list_artifact_reviews`：**1 次**，61.861 ms
- `store.get_latest_artifact_review`：**0 次**（基线 190 次，11,218.528 ms / 94.8%）
- `store.list_artifacts`：2 次（run artifacts + version source），134.019 ms
- `artifact_storage.verify`：25 次，90.687 ms；`read_bytes`：4 次，11.050 ms
- 说明：批量审核查询仍是主要单次 DB 开销之一，但总耗时已低于 1 秒目标；未进一步引入缓存/结构变更。

## 3. 响应字段、内容、权限与数据完整性验证

| 验证项 | 结果 |
|---|---|
| 与基线 f9bce6c 响应逐字段比较 | `b1/baseline_response.json` 与 `b1/stage_b_results_response.json` 解析后完全相等：`parsed_json_equal_baseline_vs_stage_b=true`，`diff_count=0` |
| 与阶段 A 记录基线 SHA 比较 | 修复后 HTTP 响应体 SHA 与阶段 A `4993ab5a...` 完全一致 |
| 顶层字段 | 20 个顶层 key 与基线相同（`parser_run`/`document`/`version`/`source_pdf`/`summary`/`results_available`/`qc`/`limitations`/`parameters`/`formal_parameters`/`artifacts`/`artifact_verification_summary` 等） |
| 数据量 | parameters=28，formal_parameters=0，Evidence 条目=162，links 保留，artifacts=21（verified=20，not_produced=1） |
| 权限 | R5 HTTP 200；无角色 Principal 直接调用返回 `403 FORBIDDEN`；权限语义未改变 |
| 审核状态语义 | 内存测试中旧逐条路径响应与新批量路径响应 JSON 完全相等（含无审核 PENDING/0、已有审核、重复审核 revision=2、Evidence 审核） |
| 测试计数 | 新增/增强 B1 断言：`store.list_artifact_reviews=1`、`store.get_latest_artifact_review=0`，响应与旧路径完全一致 |
| 数据修改 | 基准仅 HTTP GET / 固定 Principal 依赖覆盖，未写数据库、未写 audit/session |

## 4. 回归测试

- Admin 完整测试套件（`DS_PILOT_E2E=1`）：**180 passed, 10 skipped, 0 failed**（原试点 178 项通过 + 本次新增 2 项测试；原有 178 项全部保持通过）。
- Admin 完整测试套件（不启用 pilot E2E）：177 passed, 13 skipped, 0 failed。
- 日志：`logs/admin_pytest_full_with_pre_pilot_e2e.log`、`logs/admin_pytest_full_without_e2e.log`。

## 5. 证据文件

- 基准脚本与原始记录：`b1/bench_results_stage_b.py`、`b1/results_http_benchmark_stage_b.json`、`b1/results_breakdown_stage_b.json`、`logs/b1_benchmark_stage_b.log`
- 基线响应采集：`b1/capture_baseline_response.py`、`b1/baseline_response.json`、`b1/baseline_response_meta.json`、`logs/b1_baseline_capture.log`
- 响应对比：`b1/compare_b1_responses.py`、`b1/b1_response_comparison.json`、`logs/b1_compare.log`、`b1/stage_b_results_response.json`
- 代码差异：`changes/admin_stage_b.diff`、`changes/admin_commit.txt`
