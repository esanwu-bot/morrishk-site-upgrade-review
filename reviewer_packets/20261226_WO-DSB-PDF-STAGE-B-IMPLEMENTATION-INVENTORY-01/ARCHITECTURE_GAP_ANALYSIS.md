# Stage B 架构差距分析

- 工单：`WO-DSB-PDF-STAGE-B-IMPLEMENTATION-INVENTORY-01`
- 基线：`E:\workspace\icpdf-extractor` @ `96ec641547880910ec3989c3f797d666291e0067`
- 性质：只读盘点基础上的架构判断与后续建议，不构成实施授权
- 证据索引：`STAGE_B_IMPLEMENTATION_INVENTORY.md`、`IMPLEMENTATION_MATRIX.md`、`TEST_EVIDENCE.md`、`evidence/`

## 1. 当前架构是否需要保留？

**建议保留 Parser 主架构，不应推倒重来；但要把“核心解析能力”和“Stage B Demo”明确分层。**

保留理由：

1. **证据优先、确定性 Parser 的核心边界清晰且已有测试支撑。**
   - `src/icpdf/parser/pipeline.py` 以同步确定性流程生成 `document/text_blocks/tables/candidates/boundary_decisions/product/run_manifest`，不依赖 LLM；加密/空页/损坏 PDF fail-closed。
   - `src/icpdf/domain/` 的坐标、bbox、表/行/单元/候选不变量已有 27 个 domain contract 测试与 44 个 evidence validation 测试验证。
   - `src/icpdf/storage/run_store.py`/`artifact_store.py` 已实现 Run 目录隔离、拒绝覆盖、原子写、SHA-256/字节记录和 manifest。
2. **现有问题主要是边界不清与配套能力缺失，而非 Parser 方向错误。**
   - `lake/` 明确是 “Stage B · 单件血缘 Demo（V101）”，不是生产数据流；问题在于没有把 Demo 与正式链路边界写清、没有依赖声明、没有将建湖脚本接入当前 Parser 运行。
   - 直接重写会复制已有解析/表格/证据验证能力，反而增加回归风险。
3. **当前应保留的架构原则：**
   - Parser 不接 LLM；LLM 不得在审计两侧同时出现；
   - 任何 formal 参数必须可回溯到 PDF 单元格/页码/文档哈希；
   - 解析候选 ≠ 已确认产品；请求 MPN 与观察 MPN 分离；
   - Run 目录不可覆盖、产物有 SHA-256 manifest。

需要避免的误解：**保留 Parser 不等于保留“已经完成 Stage B”的表述。** Stage B 当前是 Parser 核心 + 单样本 Demo，全链路的持久化、任务、评估、证据产物仍是缺口。

## 2. DuckDB + Parquet 是否已有可复用实现？

**有可复用代码/契约雏形，但不能直接当生产组件复用；建议以“受控提升”方式复用。**

可复用部分：

- `lake/_build_lake.py` 中的：
  - `raw_layer` 内容寻址结构（`<sha256>/source.pdf` + `RAW.json`，只读权限）；
  - `PARSE_ARTIFACTS` 按 SHA 复制到 `_blobs/<sha>/<name>`；
  - `candidates.parquet` 展平与 DuckDB `candidates` 视图；
  - `parse_runs` / `raw_docs` / `eval_results` 三表与 `v_lineage` 的跨层血缘模型；
  - `reproducibility_key = sha256(source_sha256|PARSER_FINGERPRINT|config_hash)` 的“同条件多次执行”语义。
- `lake/_verify_lineage.py` 的只读血缘校验逻辑（run_id/source_sha/raw 实算哈希/Gold manifest/evaluator 哈希）。
- `lake/_query_demo.py` 的 Q1-Q4 只读查询模式（可转为自动化验收查询）。

不可直接复用/必须重做的部分：

1. **依赖未进项目声明**：`pyproject.toml` 无 `duckdb`/`pyarrow`；`lake/parse_layer/_dependency_lock.txt` 是环境 `pip freeze` 快照，不保证全新环境可复现。
2. **硬编码身份与样本**：`SAMPLE="V101"`、`PARSER_FINGERPRINT`、`PARSER_COMMIT`、`page_count`/`table_count` 均写死；虽然本轮重算确认当前工作区指纹匹配，但脚本不会在代码变更或不同样本时 fail-closed。
3. **破坏性重建**：`build_catalog()` 先 `unlink()` `catalog.duckdb` 再重建，无迁移/备份/锁；不适合作为共享或生产目录。
4. **输入不是当前 Parser 运行**：`_build_lake.py` 只读取既有 `runs/gate6a_replay_v2_postfix/per_sample/V101`；没有 `parse_pdf()` → lake 自动落盘链路。
5. **Schema 未冻结**：`candidates.parquet` 18 列展平逻辑没有 schema 版本/兼容性检查；`read_parquet(..., union_by_name=true)` 会掩盖列漂移。
6. **无写路径自动化测试**：本轮只读查询通过，但没有 pytest 覆盖 lake 建湖/Parquet 写/catalog 重建/并发/失败恢复。
7. **未入库本地状态**：raw PDF、`_blobs`、`catalog.duckdb` 未 tracked；仓库本身无法重建当前可查询状态（README 说明可重建，但缺少可执行自动化）。

**结论：可以复用“内容寻址 + 三表/Parquet + 血缘校验”的设计和部分脚本，但必须先做工程化改造（依赖声明、参数化输入、指纹重算、非破坏性重建、schema 版本、自动化测试）。**

## 3. S3 是否有必要在当前阶段接入？

**当前阶段不建议接入 S3；至少在 Stage B-1（单 PDF 端到端）和 Stage B-2（多 PDF/产品关联）通过后再评估。**

理由：

1. **当前 S3 只有 `lake/_s3_connectivity_test.py` 的 DuckDB `httpfs` 只读探测**，不是对象存储适配层；没有写入、上传、对象元数据、版本/覆盖保护、幂等、对象级 SHA 校验或凭证配置模块。
2. **本地文件系统已能承载当前单样本 Demo**（`runs/`、`lake/raw_layer`、`lake/parse_layer`、`catalog.duckdb`），先解决单 PDF 可重复端到端和证据/评估闭环，收益高于引入外部存储。
3. **S3 会引入新的治理面**：凭据管理、Bucket/前缀权限、对象版本/不可变性、网络失败/重试、成本与数据边界。当前工单还明确不授权连接真实生产存储/上传真实客户资料；在缺少稳定对象契约前接入会放大风险。
4. **只有在以下前提满足后再考虑 S3：**
   - Stage B-1 单 PDF 链在隔离本地环境可重复通过，并有 SHA-256 清单与失败路径证据；
   - Stage B-2 多 PDF/身份关联模型稳定；
   - 明确对象 Key/Bucket 命名、版本/覆盖策略、幂等键、对象级完整性校验、凭据配置与审计边界；
   - 经单独方案评审与授权（不得用本盘点工单扩展授权）。

**当前判定：S3 行状态为 `PARTIALLY_IMPLEMENTED`（仅探测脚本）；真实对象读写为 `UNVERIFIED`；架构决策建议为“暂缓接入”。**

## 4. 哪些能力可以直接复用？

| 能力 | 可复用资产 | 复用注意点 |
|---|---|---|
| PDF 读取与几何 | `src/icpdf/parser/pdf_loader.py`、`coords.py`、`page_renderer.py` | 保持 fail-closed；不扩大到 OCR/扫描件除非另行设计 |
| 单 PDF 解析主链 | `src/icpdf/parser/pipeline.py`、`text_blocks.py`、`table_detector.py`、`table_rebuilder.py`、`candidate_registry.py` 等 | 作为唯一正式入口；不要复制 Parser 到 lake/worker |
| Domain/证据不变量 | `src/icpdf/domain/*.py`、`docs/DATA_CONTRACT.md` | `Evidence`/`FormalParameterSet` 生产链零实例化，需补齐组装或明确修订契约 |
| Run 产物与原子写 | `src/icpdf/storage/run_store.py`、`artifact_store.py` | 可继续作为每次解析的 artifact 根；需补 run 级 provenance 字段（如自动计算 parser fingerprint） |
| 候选级证据校验 | `tools/validate_evidence.py` | 可复用为只读验证器，但不能当作 `qc_report.json`；需明确它是外部验证工具 |
| 本地 Worker 边界 | `workbench/serve_parser.py`（冻结、回环白名单、子进程、超时、并发信号量）、`parse_worker.py`（阶段标记、隔离依赖） | 仅作为受控本地入口；默认冻结要保留；需补任务状态/重试/幂等/自动测试后再谈生产 Worker |
| 内容寻址/血缘模型 | `lake/_build_lake.py` 的 raw/blobs 结构、`parse_runs`/`eval_results` 表、`reproducibility_key`；`lake/_verify_lineage.py` | 需去硬编码、依赖声明、非破坏性建湖、schema 版本化 |
| 历史评估指标 | `workbench/gate6a_replay/audit/evaluator_v3_1to1/_evaluate.py`、`artifacts/v3_metrics.json`、`audit/error_matrix_105.csv` | 只作为历史/参照；必须重新运行评估器或明确记录“未重算”，不能把旧指标写成本轮结果 |
| 分类抽样评估 | `tools/stage_b/evaluate_sample.py` | 这是文档分类抽样评估，不是 Parser 质量评估，勿混用口径 |

## 5. 哪些能力需要补齐？

按优先级：

### P0（进入 Stage B-1 前必须补齐）

1. **依赖可复现**：把 `duckdb`/`pyarrow` 作为可选依赖组（如 `stage-b` extra）或明确环境锁文件；提供安装校验/版本断言；`pyproject.toml` 与 lake 依赖保持一致或显式说明隔离环境。
2. **Parser 身份自动计算与 fail-closed**：`_build_lake.py` 不硬编码 `PARSER_FINGERPRINT`/`PARSER_COMMIT`/`page_count`/`table_count`，改为按当前 `src/icpdf/parser` 文件计算并与输入 manifest 校验；不一致直接失败。
3. **单命令/单流程 Stage B-1 链路**：从 Raw 内容寻址 → Parser（同步或本地 Worker）→ Parse 产物/manifest → Evidence 校验/产物 → Eval（固定口径）→ Parquet → DuckDB catalog → 血缘查询；输入输出目录参数化、隔离、可重复。
4. **Evidence/QC 契约决策**：明确补齐 `evidence.json`/`qc_report.json`，或正式修订契约并在报告中披露缺口；在此之前不得宣称“证据—QC—产品闭环已完成”。
5. **非破坏性建湖**：禁止 `unlink()` 共享 catalog；改为版本化目录/临时文件 + 原子替换/迁移策略；补并发/锁/资源释放测试。

### P1（Stage B-1 到 Stage B-2 之间）

6. **任务与失败恢复**：任务状态持久化、失败/超时/崩溃记录、重试策略、幂等键/去重、任务与 Run/Raw/Eval 的关联。
7. **重复解析与 Diff**：对同一 source_sha + parser_fingerprint + config_hash 的多 run 建立自动 diff（候选/表/指标），明确什么差异是允许的。
8. **Parquet/DuckDB Schema 版本化**：建立 schema 版本、列兼容性检查、分区/压缩策略和示例查询；避免 `union_by_name=true` 静默漂移。
9. **测试补齐**：lake 建湖/查询/负例 pytest（在临时目录）；Worker 成功/崩溃/超时/失败恢复测试；S3 探测的 mock/边界测试。
10. **文档对齐**：更新 `docs/ARCHITECTURE.md`（当前仍说 Phase 0 “No PDF parsing implemented yet”）与 `src/icpdf/__init__.py` 阶段描述，和 `README.md`、代码状态一致。

### P2（Stage B-2/3）

11. **跨 PDF 产品关联与 Global Product ID**：身份解析、候选合并、Brand/MPN 确认状态、人工确认流程、Global ID 分配/注册；在此之前产品身份应明确保持“候选/未确认”。
12. **产品主档持久化接入**：定义 Parser/Eval 候选到 `product.read` PostgreSQL schema 的写入协议、幂等/版本、审计；不要直接把解析候选写入确认主档。
13. **S3 与规模**：在单 PDF/多 PDF 稳定后，按对象契约（Bucket/Key/版本/权限/校验/幂等）设计适配层，再做 1000 份级基准。
14. **行尾基线治理**：固定 `core.autocrlf` / `.gitattributes` 策略或把字节快照测试改为 LF 归一化，消除 `test_a1_10...` 既有环境失败。

## 6. 是否存在需要纠正的架构问题？

**存在，按严重度排序：**

1. **把 Demo 当生产数据流的风险（高）**
   - `lake/` README 自己写明是单件 V101 血缘 Demo；但目录中已有 DuckDB 表/Parquet/视图，易被误读为 Stage B 数据层已完成。
   - 纠正：在 README/产物 manifest/验收表述中显式标注 `DEMO_ONLY`；正式入口只允许 Parser Run + 受控 Lake Build；无依赖声明和自动化测试前不得计为生产能力。
2. **证据链名义存在、正式产物缺失（高）**
   - `domain.Evidence`/`FormalParameterSet` 零实例化，`evidence.json`/`qc_report.json` `MISSING`，但候选带有 bbox 和 `validate_evidence.py`，易让 Reviewer 误判“证据链已完成”。
   - 纠正：区分 candidate provenance 与 formal Evidence；正式产出 `evidence.json`/`qc_report.json` 或在契约中明确降级并披露。
3. **依赖声明与运行环境脱节（高）**
   - `pyproject.toml` 缺 duckdb/pyarrow；`_dependency_lock.txt` 是环境快照；新机器无法复现 lake 查询。
   - 纠正：声明 optional dependencies/环境文件，并在 Stage B 启动前检查版本。
4. **硬编码身份与破坏性 catalog 重建（中高）**
   - Parser fingerprint/commit/样本号/page/table 数写死；`catalog.duckdb` 直接删除重建；不可用于并发/长期存档。
   - 纠正：运行时计算 provenance；非破坏性版本化建湖；加锁/临时目录/原子替换。
5. **Worker/任务系统被高估（中）**
   - `serve_parser.py` 是冻结的本地测试服务，不是异步任务队列；`_worker_record.json` 只是历史证据。
   - 纠正：在架构图/验收中明确“同步 CLI + 本地受控 Parser Lab”；若要生产 Worker，另立任务队列/重试/幂等/多实例方案与授权。
6. **产品对象占位与 `product.read` 割裂（中高）**
   - `product.json` 的 `product_id=prod-{document_id}`、`identity_scope=unknown` 是占位；`product.read` schema/API 独立存在且无 Parser 写入。
   - 纠正：明确“解析候选 → 产品候选 → 待人工确认 → 已确认主档”的状态边界与存储边界；不得把 `product.json` 或 `product_read` schema 当已确认主档。
7. **文档漂移（中）**
   - `docs/ARCHITECTURE.md` 顶部仍写 Phase 0/No PDF parsing；`src/icpdf/__init__.py` docstring 仍称 Phase 0；`README.md` 称 Phase 1 complete。
   - 纠正：以代码/提交为准统一状态描述，并在交付物引用固定提交。
8. **行尾/快照基线不稳定（中）**
   - `core.autocrlf=true` 导致 `test_a1_10...` 失败；会污染 Stage B 验收测试结果。
   - 纠正：仓库级固定行尾或改用标准化哈希，保留原始字节校验为可选检查。
9. **Evaluation 口径与运行链未绑定（中）**
   - `lake` 的 eval 来自历史 `v3_metrics.json`；`tools/stage_b/evaluate_sample.py` 是分类评估；`workbench/gate6a_replay/_evaluate.py` 未接入当前包依赖/入口。
   - 纠正：把 Parser 质量评估器作为正式依赖/CLI 入口，对当前 Run 重新评估并记录 evaluator 指纹与输入哈希。

## 7. 建议的最小端到端验证范围（Stage B-1）

**目标：在隔离环境中证明“1 份 PDF → 可追溯解析 Run → Raw/Parse 落盘 → Evidence 校验 → Eval 口径执行 → Parquet/DuckDB 查询”可重复，不涉及 S3、数据库写入或生产服务。**

建议范围：

### 7.1 输入与隔离

- 使用 1 份既有本地 V101 副本或合成 PDF（优先合成 PDF；如果是 V101，使用 `runs/gate6a_replay_v2_postfix/per_sample/V101/source.pdf` 的副本，不修改源目录）。
- 所有输出写入独立临时/验证根目录（不要直接写 `lake/catalog.duckdb` 或 `runs/gate6a_replay_v2_postfix`）。
- 不连接 PostgreSQL/S3；不启动 `serve_parser.py` 服务（除非单独测试本地 Worker 时使用隔离环境且明确授权）。

### 7.2 最小流程与验收断言

1. **Raw**：复制 PDF，按 SHA-256 建内容寻址目录，写 `RAW.json`，设只读；再次写入同内容应幂等、不同内容应拒绝（参照 `lake` 现有语义）。
2. **Parser**：调用唯一正式入口 `parse_pdf()`（或受控 `parse_worker.py` 隔离单次调用）；记录 run_id、parser 版本、**自动重算**的 parser fingerprint、config hash、source_sha256、run_manifest SHA-256。
3. **Parse/Evidence**：校验 `document/text_blocks/tables/candidates/boundary_decisions` 完整；运行 `tools/validate_evidence.py`（只读）并记录结果；若 `evidence.json`/`qc_report.json` 仍缺失，必须在验收输出中显式 `MISSING`，不得跳过。
4. **Eval**：调用固定口径评估器（需明确当前未接入的依赖/入口），对本次 run 输出 `eval.json` 并记录 evaluator 文件 SHA-256；若继续使用历史 `v3_metrics.json`，必须标 `HISTORICAL_NOT_RERUN` 而非 PASS。
5. **Parquet**：将本次 `candidates.json` 写为 Parquet，记录行数、列 schema、文件 SHA-256。
6. **DuckDB**：在临时目录建 catalog（不覆盖既有 catalog），执行至少 2 条查询：
   - `eval → parse → raw` 跨层 join 返回唯一链路且 source_sha256 一致；
   - `candidates` Parquet 聚合行数与 `candidates.json` 一致。
7. **失败路径**：至少验证 1 个损坏/加密 PDF 被 fail-closed 拒绝，无半成品 Run；验证重复解析产生不同 run_id（或明确幂等策略）。
8. **只读复核**：验收完成后对源码仓库做 `git status --porcelain` 对照，确认无仓库改动；输出文件 SHA-256 清单。

### 7.3 最小验证不包含

- 不包含真实 S3 读写、不包含对象存储适配层；
- 不包含 PostgreSQL 写入/迁移/product.read 持久化接入；
- 不包含多 PDF 跨文档关联、Global Product ID、人工确认/主档写入；
- 不包含 1000 份批量性能与并发 Worker 压测（留待 Stage B-3）；
- 不包含 LLM extraction / Gold 自动回写。

## 8. 建议的决策顺序

1. 先由 Owner 确认本盘点结论与 `IMPLEMENTATION_MATRIX.md` 状态；
2. 另行授权 Stage B-1 最小端到端验证（范围见 §7）并明确是否允许写临时验证目录/是否允许运行本地 Worker；
3. Stage B-1 通过并补齐依赖/指纹/证据契约后，再决定 Stage B-2（多 PDF 与产品身份）；
4. Stage B-2 稳定后再评估 Stage B-3（S3、批量与规模）。

> 本文件只提供盘点结论与建议，不扩大当前 `PROPOSED_NOT_APPROVED` 工单或任何其他工单的授权范围。