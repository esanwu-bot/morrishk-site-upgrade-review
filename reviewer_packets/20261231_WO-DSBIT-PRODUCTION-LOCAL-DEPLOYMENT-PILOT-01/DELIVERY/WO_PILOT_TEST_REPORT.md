# WO-DSBIT-PRODUCTION-LOCAL-DEPLOYMENT-PILOT-01 测试与验证报告

## 1. 自动化测试总览

| 项目 | 结果 |
|---|---|
| 执行命令 | `PYTHONPATH=<worktree>/admin/src;<worktree>/admin/tests DS_PILOT_E2E=1 python -m pytest admin/tests -q` |
| 最终结果 | **178 passed / 10 skipped / 0 failed** |
| 进度输出现场核对 | 原始日志 `RAW_LOGS/pytest_full.log` 含 178 个 `.`、10 个 `s`、0 个失败标记 |
| 警告 | 1 条既有 `StarletteDeprecationWarning`（`httpx` 与 TestClient 用法弃用提示，不是失败） |
| 跳过说明 | 10 个 skipped 为已接受套件既有条件/门控跳过项；3 个新增真实 PostgreSQL 试点测试在 `DS_PILOT_E2E=1` 下实际执行通过 |
| 过程性失败与处理 | ① 初始 `pilot_postgres.py` 位于 `business_read/` 触发既有边界静态测试 → 已移至 `admin/src/dsbit_admin/pilot_postgres.py` 后通过；② 并发 audit 测试 `test_jsonl_concurrent_writers_do_not_interleave` 在负载下偶发 `AUDIT_LOCK_TIMEOUT`，定向重跑通过（`RAW_LOGS/pytest_targeted_rerun.log`，2 passed），最终全量通过 |

## 2. 数据库迁移与结构验证

- `verify_pilot_database.py` 连接 `dsbit_production_pilot_local`，最终 `pilot_database_verification.json` 结果：`passed=true`，`failures=[]`。
- 与已接受基线库 `dsbit_wo03_s1b1_test` 结构快照对比：columns 290 = 290、constraints 127 = 127、indexes 61 = 61、triggers 3 = 3、views 3 = 3，`equal=true`，`diffs={}`。
- 迁移 ledger 5 行：`0002`、`0003`、`0004A`、`0004B`、`0005`，`applied_by=dsbit_admin_owner`；`0001` 按已接受 Layer1 设计不入 ledger。
- PBK 非空/格式/唯一、`data_version>=1`、六类 Artifact CHECK、`parser_runs`、`document_versions` 关键列、`documents_current_version_fk` 均通过。

## 3. 真实 PostgreSQL 业务链路验证

规范数据集（`EVIDENCE/pilot_e2e_summary.json`）：

- 产品 `PRD-01529F4F8988` / PBK `prd_2C0JC0WRWAYVQCDT1N00F9NKCS`；隐藏产品 PBK `prd_643W2XR2KESNJJQHA75VWBJATR`。
- 文档 `DOC-LOCAL-PILOT-4a4ffb3b8b`，v1 `VER-AB0B6466016E`、v2 `VER-E7FA08AF3F60`。
- Parser Run 内部 `ar-20261231T095042-fb9cf4ce` / 外部 `pr_53e27cabc12d05a4d4bb4fdf1f904e85`。
- 发布 `L6 + SYNCED`，`data_version` 6→7。
- SOURCE_PDF `ART-EE16E0441AF7`（63,694 bytes），22 条 Artifact 行；21 个 REGISTERED 文件合计 2,609,600 bytes，全部存在且大小/SHA-256/Admin verify 通过；`DERIVED_PDF` 1 条 `NOT_PRODUCED`。

验证结果：API-01～API-06、Parser Run History、普通 BFF 仅当前版本、Admin BFF allowlist 历史访问、伪造 Admin claims 拒绝、隐藏/不存在资源统一 403、scope challenge、401、数据库不可达 503 不回退 Mock、版本指针异常 503 fail-closed、重建实例/服务重启持久化均通过。

## 4. Parser 与 Artifact 实测

- 输入：Owner 指定目录 `E:\workspace\IcPdfParser\data\pdfs` 中的 `74FCT16244CTPVCTG4__cy74fct16244t.pdf`（63,694 bytes，SHA-256 `718c5ef091ce8b60c83da6cbf13bb3ebaea1d41af0a891f831aa553f3924c4bc`）。
- Parser 基线 `55852f126d50971c67c42f0c2613ae585217adfd`，单任务串行，未并发、未批量。
- Run `COMPLETED`，8 页 / 14 表 / 426 candidates / 426 evidence / 28 quarantined / 0 formal，QC `PASS_WITH_WARNINGS`（2 warnings，9 partial tables），轮询观测耗时 12.774 秒。
- 六类 Artifact：SOURCE_PDF 1、PARSE_JSON 15、PARSE_PARQUET 2、QC_REPORT 1、RUN_MANIFEST 2、DERIVED_PDF 1（`NOT_PRODUCED`）；媒体类型与适用 `schema_version` 登记；`record_count` 在已接受 Stage B-1 登记中为空。
- 篡改 SOURCE_PDF 失败路径：返回 409 `SOURCE_PDF_INTEGRITY_ERROR`，不创建 Run/Artifact，`current_parser_run_id` 保持 `null`，`parse_status=NOT_RUN`（`EVIDENCE/pilot_failure_path_summary.json`）。
- 兼容性探测：`BT-MSPAUDSINK__Bluetooth_20_26_20MSP430_QSG.pdf` 失败（`PARSER_RUN_UNEXPECTED_PDF` / PARSE_EMPTY 0 候选）；`32F8104-CNR__32F8104.pdf` 在 DuckDB 校验失败（`parameter_run_identity: result 0 != expected 1`）。

## 5. Admin UI 自动化与真实服务

- Playwright Chromium 对真实监听 `127.0.0.1:8092` 执行：登录、环境标签、产品过滤/详情、文档 v1/v2、六类 Artifact 与校验、解析任务页、刷新持久化、viewer 只读全部通过（`EVIDENCE/pilot_ui_smoke.json` + 3 张截图）。
- 三个真实服务（Admin 8092、Business API 8091、Parser Worker 8093）完成两轮启动 → HTTP 冒烟 → UI → 停止，停止记录 `clean_stop=true`，最终端口 8091/8092/8093 均无监听。
- HTTP 冒烟结果：Business API 列表 11 个可见产品、详情/文档/版本/API-05/API-06/History 均通过、无 token 401 通过；Admin 解析任务和 6 类 Artifact 查询通过（`EVIDENCE/pilot_live_service_smoke.json`）。

## 6. 资源与性能观察

- 服务运行期快照：Business API WS 65.93 MB / CPU 2.41 s；Admin WS 70.34 MB / CPU 10.64 s；Parser Worker WS 68.34 MB / CPU 2.67 s；postgres 采样进程 WS 20.64 MB。
- 数据库大小约 10 MB（最终 10,703,331 bytes）；试点存储含多轮测试/探测共 402 文件 / 44.77 MB。
- 性能发现：Admin `/api/parser-runs/{id}/results` 返回 259,321 bytes、耗时约 12.5 秒（426 Evidence/候选），已接受服务层实现未改；列为生产前性能评审项。未开展大规模压力测试。

## 7. 测试结论

本地试点所需测试与真实验证全部完成，0 failed；存在报告披露项（见 `WO_PILOT_DISCLOSURES_AND_OPEN_ITEMS.md`），最终状态建议 `LOCAL_PILOT_COMPLETED_WITH_DISCLOSURE`。
