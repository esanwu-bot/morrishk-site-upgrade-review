# LOCAL_PILOT_PARSER_ARTIFACT_VALIDATION

- 工单：WO-DSBIT-PRODUCTION-LOCAL-DEPLOYMENT-PILOT-01 v1.0
- 阶段：L4 PDF Parser 与 Artifact 本地运行验证
- 证据：`pilot_e2e_summary.json`、`pilot_failure_path_summary.json`、`pilot_resource_snapshot.json`、`pilot_ui_smoke.json`、`pytest_full.log`
- 结论：通过（使用 Owner 指定本地 PDF 完成真实本地 Parser Run、六类 Artifact 元数据与文件校验、失败路径保护；附解析兼容性、DERIVED_PDF 未产生、表单元数据为空等披露）

## 1. 输入与运行边界

| 项目 | 值 |
|---|---|
| Owner 指定测试 PDF 目录 | `E:\workspace\IcPdfParser\data\pdfs` |
| 本阶段实际端到端测试 PDF | `74FCT16244CTPVCTG4__cy74fct16244t.pdf` |
| 大小 / SHA-256 | 63,694 bytes / `718c5ef091ce8b60c83da6cbf13bb3ebaea1d41af0a891f831aa553f3924c4bc` |
| Parser 基线 | `E:\workspace\icpdf-extractor-stage-b1`，commit `55852f126d50971c67c42f0c2613ae585217adfd`，parser_version `0.1.0-phase1` |
| Parser 执行身份 | 本地试点 `dsbit_parser_local`（Parser Worker 8093 通过该角色读写）；单任务串行、未并发、未批量 |
| 本地存储根 | `E:\workspace\.scratch\dsbit-admin-03-dev\public\pdf\wo_dsbit_local_pilot_20261231` |
| 云/生产访问 | 无；未访问云端客户文件、未下载生产文件、未启用云服务器 `ALLOW_PARSE` |
| 数据标识 | 文档/版本/产品均标记 `LOCAL_PILOT_TEST_DATA_NOT_PRODUCTION`；文档 `data_origin=SYNTHETIC_TEST_DATA`；不标记为正式业务数据 |

## 2. 测试 PDF 兼容性探测与问题披露

在正式端到端前，用本地 Parser CLI/服务对 Owner 指定目录中的若干本地 PDF 做过兼容性探测（全部在本地、未写生产，探测目录仅保留在证据区）：

1. `BT-MSPAUDSINK__Bluetooth_20_26_20MSP430_QSG.pdf`（21,947 bytes）：解析失败，Admin 记录 `PARSER_RUN_UNEXPECTED_PDF`，Manifest 为 `PARSE_EMPTY`（0 候选），CLI 退出码 1；未登记六类产物。
2. `32F8104-CNR__32F8104.pdf`：CLI 解析到 6 个候选但进入 DuckDB 校验阶段失败（`DUCKDB_VERIFICATION_FAILED`，`parameter_run_identity: result 0 != expected 1`，正式/隔离参数均为 0，参数表为空）；未进入端到端登记。
3. 最终选用同目录 `74FCT16244CTPVCTG4__cy74fct16244t.pdf`，Stage B-1 成功 `COMPLETED`。

以上为真实 PDF 与已接受 Stage B-1 参数抽取/校验条件兼容性的实测发现，不是数据库或服务集成故障；生产前必须针对真实文档集做更广泛兼容性评估，不得假设任意 PDF 都可成功解析。

## 3. 规范 Parser Run 结果

- 内部 Run ID：`ar-20261231T095042-fb9cf4ce`（Business API 外部映射 `pr_53e27cabc12d05a4d4bb4fdf1f904e85`）
- 关联版本：`DOC-LOCAL-PILOT-4a4ffb3b8b` / v1 `VER-AB0B6466016E`
- 状态：`COMPLETED`；耗时：轮询观测 12.774 秒（Run 自身 started_at→finished_at 为 10.55 秒级；含子进程启动与登记）
- 页数/表数：8 页 / 14 表
- 候选/证据/隔离/正式参数：426 / 426 / 28 / **0**
- QC：`PASS_WITH_WARNINGS`（2 条原始 warning，未改写为无警告通过）
  - `unparseable_records`：boundary failed_tables=0; partial_tables=9; unresolved_tables=0; skipped_groups=0
  - `formal_parameters`：Stage B-1 未实现独立正式审核层，FormalParameterSet 为空，隔离参数保留供审核
- 阶段状态：raw PASS、parse PASS、domain PASS、parquet PASS、duckdb PASS、evidence PASS（evidence_count=426 missing=0）、eval PASS
- `run_manifest_sha256`：`ec15c23f99d3b1df3df2ca7f3e12e4339ea635c5040b2ad0730f2b415b4992e2`
- `parser_fingerprint`：`1f71dc81b6bb18b06dec8cda6ac807b06fe01389c01118b1ad9c620f5403d0d4`
- `process exit_code=0`、`timed_out=false`、`failed_stage=null`、`error_code=null`

## 4. 六类 Artifact 元数据与文件验证

规范 Run 共 22 条 Artifact 记录（1 条 SOURCE_PDF + 20 条派生产物 + 1 条 DERIVED_PDF 占位）：

| 类型 | 状态 | 数量 | 合计字节 | 媒体类型 | schema_version | Admin verify |
|---|---|---:|---:|---|---|---|
| SOURCE_PDF | REGISTERED | 1 | 63,694 | application/pdf | null（源文件不适用） | 1/1 verified |
| PARSE_JSON | REGISTERED | 15 | 2,493,492 | application/json | stage-b1/domain-result/v1、stage-b1/evidence/v1、stage-b1/duckdb-verification/v1、stage-b1/lake-manifest/v1、stage-b1/parse-result/v1、stage-b1/parse-log/v1、s2b-boundary-decisions/v1 等 | 15/15 verified |
| PARSE_PARQUET | REGISTERED | 2 | 34,762 | application/vnd.apache.parquet | null | 2/2 verified |
| QC_REPORT | REGISTERED | 1 | 3,524 | application/json | stage-b1/qc-report/v1 | 1/1 verified |
| RUN_MANIFEST | REGISTERED | 2 | 14,128 | application/json | stage-b1/run-manifest/v1（另一条内部 manifest schema 为 null） | 2/2 verified |
| DERIVED_PDF | NOT_PRODUCED | 1 | — | — | — | 未产生，不伪造文件 |

- REGISTERED 文件总大小：2,609,600 bytes。
- 文件存在性：21/21 REGISTERED 文件均存在于本地试点存储根下的相对路径；路径解析后均被限制在 `wo_dsbit_local_pilot_20261231` 根内，无越界路径。
- 哈希与大小：对每个文件重新读取并计算 SHA-256 与字节数，与数据库 `file_sha256` / `file_size_bytes` 一致；21/21 Admin `/api/artifacts/{id}/verify` 返回 `verified=true`、`status=VERIFIED`。
- media type 与 schema_version：REGISTERED 产物 media type 均非空且与文件类型匹配；schema_version 在已接受 Parser 输出提供时已登记，未提供时为 null（如部分内部 manifest、Parquet 的 schema 元数据）；`record_count` 在当前已接受 Stage B-1 登记实现中均为 null（未伪造行数）；行数语义由 `lake/duckdb_verification.json`、`domain_result.json` 等产物自身内容承载。
- SOURCE_PDF：`ART-EE16E0441AF7`，大小 63,694 与源文件一致，`file_sha256` 与源 PDF 一致；`parser_run_id=null`（上传阶段登记，符合冻结合同：API-06 不返回 SOURCE_PDF）。
- 派生关系：所有派生产物 `parser_run_id=ar-20261231T095042-fb9cf4ce`、`document_id`、`version_id` 指向同一版本/Run；`DERIVED_PDF` 记录 `source_artifact_id=ART-EE16E0441AF7`、状态 `NOT_PRODUCED`，表示 Stage B-1 不执行 PDF 转换，不登记假文件。
- 追溯：`document_versions.current_parser_run_id = ar-20261231T095042-fb9cf4ce`、`parse_status=COMPLETED`、`qc_status=PASS_WITH_WARNINGS`、`evidence_count=426`；`parser_runs.version_id` 与版本一致；`evidence_manifests` 1 条已登记；所有记录可通过 DB 外键和 Admin 页面/接口追溯。

## 5. 失败、篡改、重试与重复执行保护

- 失败路径实测（`pilot_failure_path_summary.json`）：
  - 文档 `DOC-LOCAL-PILOT-NEG-060902ab47` / 版本 `VER-75302F518650`，上传 SOURCE_PDF 后篡改本地存储文件字节；
  - 发起 Parser Run 时服务端返回 **409 `SOURCE_PDF_INTEGRITY_ERROR`**，未创建 Parser Run、未登记 Artifact；
  - 版本 `current_parser_run_id` 保持 `null`、`parse_status` 保持 `NOT_RUN`；测试结束后恢复源文件字节。
- 已接受 Parser 服务实现保证同一版本存在 QUEUED/RUNNING 时拒绝重复启动、重试创建新 Run ID；该规则由已接受测试套件覆盖（全套 178 passed）。
- 披露：本轮未对真实 PDF 执行第二次完整重复解析，也未做并发双启动压测；重复/并发保护来自已接受实现与自动化测试覆盖，未发现错误当前版本关系。生产前应补充真实重复解析、并发拒绝与超时/中断恢复演练。
- 本地单任务串行：实际仅创建一个规范真实解析 Run；未并发、未批量；Parser CLI 由后台线程同步执行；失败路径在启动前拒绝，不污染当前指针。
- 低并发与资源：单 PDF 解析耗时约 12.8 秒（含轮询/登记），本地服务内存/磁盘占用见 E2E 与资源快照；未进行大规模压力测试。

## 6. L4 披露与结论

1. Stage B-1 不产生 `DERIVED_PDF`（登记 `NOT_PRODUCED`，关联 SOURCE_PDF artifact）；正式参数固定 0，QC 保留 `PASS_WITH_WARNINGS`（2 条 warning，9 个 partial tables）。
2. 真实 PDF 兼容性有限：2 个本地 PDF 探测失败（PARSE_EMPTY / DUCKDB_VERIFICATION_FAILED），最终选用可成功的本地 PDF；不得把本轮成功外推为所有生产 PDF 可解析。
3. `record_count` 及部分产物的 `schema_version` 在当前登记中为空/不适用；未伪造。
4. Parser Worker 角色 `dsbit_parser_local` 的 `users` 列级 UPDATE 仅为本地测试登录需要，非生产 ACL 设计。
5. 未执行真实 PDF 重复完整解析/并发压测，相关保护由已接受测试覆盖。

结论：`LOCAL_PILOT_PARSER_ARTIFACT_VALIDATION` 通过（附上述披露）。
