# 04 — Parser Run → Candidates → Evidence → QC → Review → Formal Parameters 数据链路

| 字段 | 内容 |
|---|---|
| 报告日期 | 2026-12-30（Asia/Shanghai） |
| 核查基线 | Ds Bit Admin `a97fda1`；Parser 固定基线 `55852f1`；当前样本 `ar-20261228T065201-18149555` |
| 核查方式 | 只读读取 `service.py`、`parser_run_plan.py`、`models.py`、`postgres_store.py`、`permissions.py`、`app.py` 与样本 JSON；未启动服务、未连库、未执行测试、未创建任何 Review/正式参数 |
| 核心结论 | 解析结果、Evidence、QC 均由 Parser 产物 JSON 驱动；Admin 仅有 Evidence 清单登记与 append-only 人工审核；**没有正式参数表/发布接口，`formal_parameter_count` 被强制为 0；Review `CONFIRMED` 不等于 `FORMAL`** |

## 0. 证据口径

- **已由代码证实**：本轮读取的固定提交实现与权限矩阵。
- **已由样本文件证实**：当前样本 JSON 的计数、字段、warning 内容。
- **已由测试证实（历史）**：测试文件存在且历史文档声明通过，本轮未执行；当前结论仅以代码与样本内容为据。
- **尚未验证**：`artifact_reviews` 当前库中有无历史审核记录、HTTP 结果响应实态、是否已有旧版本 Review 修订链。
- **Agent 推断或建议**：§5 的后续模型/状态机建议，不构成实现或授权。

## 1. 端到端数据链路总览

```text
DocumentVersion (REGISTERED/VALID，parse_status=NOT_RUN，无活跃 Run)
   │  POST Parser Run (R1/R2, parser.run.start)
   ▼
ParserRun QUEUED
   │  子进程执行 Parser Stage B-1（固定 commit 55852f1）
   ▼
Parser 输出（manifest 校验、完整性与计数校验）
   ├── parse/candidates.json（原始字段候选）
   ├── evidence/evidence.json（Evidence + candidate_evidence_links）
   ├── domain/domain_result.json（quarantined_parameters、skipped_row_groups、空 formal_parameter_set）
   ├── eval/qc_report.json（PASS / PASS_WITH_WARNINGS / FAIL）
   └── lake/*.parquet、run_manifest.json 等
   ▼
Admin 自动登记产物（六类，DERIVED_PDF=NOT_PRODUCED） + Evidence 清单
   ▼
ParserRun COMPLETED，版本 parse_status=COMPLETED、qc_status 原样记录、evidence_count、current_parser_run_id
   ▼
读取结果（doc.read）：现场解析 JSON → 候选参数/Evidence 视图 → 最新 Review 状态 → 空的 formal_parameters
   ▼
R3 人工审核（review.act，append-only，expected_revision 并发控制）
   ▼
Review 记录（CONFIRMED / REJECTED / DEFERRED）──X──> 正式参数（不存在模型/接口，禁止自动发布）
```

## 2. 当前样本实测数据（Parser 输出与 Admin 可见语义）

| 项目 | 当前值 | 来源与证据等级 |
|---|---|---|
| 样本 Run | `ar-20261228T065201-18149555`；Parser 内部 run ID `ar-20261228T065201-18149555-parse` | 根 manifest / parse_result，已由文件证实 |
| 输入文档 | `requested_mpn=SYN-ABC-123`；Parser `document_id=doc-e0a682d1d883`；source SHA-256 `e0a682…`；1 页、1 表 | 根 manifest / parse_result，已由文件证实 |
| 原始 Parser Candidates | **16** 个（`candidates.json`；与 `candidate_evidence_links` 的 16 条链接对应） | parse_result、evidence.json、根 manifest，已由样本文件证实 |
| Evidence | **16** 条；`candidate_evidence_links` **16** 条；`missing_evidence=[]`（文件内容） | evidence.json，已由样本文件证实；具体 missing 字段可再核 |
| Domain 行组 | 总行组 4；`quarantined_parameters=3`；`skipped_row_groups=1`；`formal_parameters=0` | domain_result.json `parameter_counts`，已由样本文件证实 |
| 候选参数（Admin 展示的 quarantined parameters） | 3 个：`param-p001-t01-p001-t01-r02`（VOH，evidence 4 条）、`...r03`（VOL，evidence 4 条）、`...r04`（ICC，evidence 4 条）；`value/unit` 均为 null，`verification_status=quarantined`，`applicable_mpn=SYN-ABC-123` | domain_result.json，已由样本文件证实 |
| 跳过行组 | `p001-t01 / p001-t01-r01`，原因 `no_numeric_value_role_candidate` | domain_result.json，已由样本文件证实 |
| Formal Parameter Set | `parameters=[]`（0 个）；mapping note 明确“FormalParameterSet 以零参数校验，quarantined_parameters 为待审核池” | domain_result.json，已由样本文件证实 |
| QC | `status=PASS_WITH_WARNINGS`；2 条 warnings：`unparseable_records`（`skipped_groups=2`）与 `formal_parameters`（Stage B-1 按设计为空） | eval/qc_report.json，已由样本文件证实；必须原样保留 |
| Review | 本轮未创建/修改审核；实际库内历史审核：尚未验证 | 本轮仅只读，未连接 DB |

**命名提醒**：`parse/candidates.json` 中的 “candidate” 是 Parser 原始字段候选（16 个）；Admin 结果页展示的“候选参数”来自 `domain_result.json` 的 `quarantined_parameters`（3 个）；`artifact_reviews.target_type=CANDIDATE_PARAMETER` 的 `target_id` 对应后者 `parameter_id`，不是原始候选的 ID。两者通过 `evidence_ids` 关联，不能混称或按数量互推。

## 3. 各阶段实现事实

### 3.1 Parser Run 启动与执行

| 检查项 | 实现事实 | 证据等级 |
|---|---|---|
| 启动权限 | 仅 R1、R2 具有 `parser.run.start`；R3/R4/R5 不可启动 | 已由代码证实（`permissions.py`） |
| 启动前置 | 文档/版本存在且版本状态可运行；已登记 SOURCE_PDF 文件存在、哈希/大小校验通过；同版本无 QUEUED/RUNNING 活跃 Run；目标为单 PDF 本地文件 | 已由代码证实；HTTP 实态尚未验证 |
| 执行方式 | 创建 `QUEUED` Run 后由服务层启动子进程执行 Parser Stage B-1；固定实现 commit `55852f1`；有超时与后台 watchdog；当前无取消接口（`cancellable=false`） | 已由代码证实 |
| 成功条件 | Parser 返回成功、根 manifest 校验、固定 commit 匹配、必需产物存在、解析/Evidence/Parquet 计数交叉校验一致、QC 非 FAIL、正式参数计数必须为 0（Stage B-1 约束） | 已由代码证实 |
| 异常处理 | 失败写 `run_status=FAILED`、`failed_stage`、错误码/信息；保留受限日志；版本 `parse_status` 与 `current_parser_run_id` 仅在成功登记后更新；失败不产生正式数据 | 已由代码证实；运行态尚未验证 |
| 警告处理 | `PASS_WITH_WARNINGS` 不自动升级为无警告 PASS；warnings 写入 Run 记录并在结果接口原样展示 | 已由代码/样本证实 |

### 3.2 产物登记与 Evidence 清单

- 六类产物登记详见 03 报告：`SOURCE_PDF` 版本级已有；新 Run 写入 20 个 REGISTERED 产物（推算，未查库）+ 1 个 `DERIVED_PDF NOT_PRODUCED` 占位；`evidence_manifests` 记录 Evidence 文件哈希与计数，作为完整性清单。
- **没有逐条 Evidence 数据库表**：Evidence 列表和详情是在读取时从 `evidence/evidence.json` 校验后构造；Admin 结果接口把 evidence、candidate links、参数上的 evidence_ids 关联返回。
- Evidence 原始文件包含 `raw_file_id`、`source_sha256`、`document_id`、`parser_run_id`、`evidence_count`、`candidate_count`、`missing_evidence`、`evidence[]`、`candidate_evidence_links[]`（样本文件证实）。Evidence 详情内部会加入 `source_pdf_url`（Admin 相对 URL）与 `screenshot_reference`（Parser 输出的内部相对引用）；这些是 Admin 内部/本地相对引用，**不是对外 Business API 字段**，不得泄漏到 Morrishk。

### 3.3 QC 语义

- `qc_report.json` 为 Parser 输出质量/结构检查报告，包含 status、checks、warnings、counts 等；当前样本 2 个 warnings 均被保留。
- `PASS_WITH_WARNINGS`、`FAIL`、`PASS` 由 Parser/Admin 校验链路处理；QC 通过或带警告通过仅说明结构与完整性约束，不构成语义正确性、独立来源核验或发布批准。
- 当前样本为单页合成 PDF（`SYN-ABC-123`），1 表 / 16 候选字段 / 3 个隔离参数；不能用它证明真实 datasheet 的抽取准确率或生产质量。

### 3.4 候选参数、Evidence 与读取接口

- Admin 结果接口（需 `doc.read`，Admin 会话）会返回：
  - Run 摘要、QC 摘要、六类 Artifact 摘要（含 `DERIVED_PDF` NOT_PRODUCED 说明）；
  - `parameters`：从 Domain `quarantined_parameters` 现场构造的候选参数，含价值/单位/条件/适用 MPN/证据 ID 等；
  - `evidence`：从 `evidence.json` 构造的 Evidence 及与参数的关联；
  - 每个候选参数/Evidence 的最新 Review 状态与 revision；
  - `formal_parameters`：读取 `formal_parameter_set`，当前强制为空；
  - 固定语义：`formal_parameter_count_unchanged=run.formal_parameter_count`（当前为 0）、`auto_published=false` 等（以实际响应为准）。
- 这些数据是 **Admin 内部读接口**；Business API `product.read` 不包含上述任何字段，也没有 `evidence.read` 端点。

### 3.5 人工审核（Review）

| 检查项 | 实现事实 | 证据等级 |
|---|---|---|
| 权限与职责分离 | 仅 R3 有 `review.act`；R3 与 R4 不可同账号（发布管理员独立）；R1/R2/R5 不可审核 | 已由代码证实 |
| 审核目标 | `target_type` 仅 `CANDIDATE_PARAMETER` 或 `EVIDENCE`；不能直接审 Artifact、Document 或 Formal Parameter | 已由代码证实 |
| 可选决定 | `CONFIRMED` / `REJECTED` / `DEFERRED` | 已由代码证实 |
| 版本与并发 | 新审核必须满足 `expected_revision == 当前最新 revision`，成功后 revision+1；不匹配返回 409 冲突；`supersedes_review_id` 指向被替代记录 | 已由代码证实；未并发实测 |
| 保存方式 | append-only 审核记录，保留 target snapshot、审核人/角色/时间/备注；不删除、不覆盖原始 Parser 产物或既有 Review | 已由代码证实 |
| 是否自动发布 | **否**。对外返回 `auto_published=false`，并返回 `formal_parameter_count_unchanged=run.formal_parameter_count`（当前样本为 0）；无任何正式参数写入 | 已由代码证实 |
| 前置与边界 | 不能对 QUEUED/RUNNING Run 审核；目标 ID 必须在当前 Run 解析结果中存在；目标不存在/快照不合法走错误映射；驳回/暂缓不删除候选或 Evidence | 已由代码证实 |
| 当前样本 | 本轮未调用审核，未创建任何 Review；当前隔离库是否存在历史审核行尚未验证 | 尚未验证 |

### 3.6 正式参数（Formal Parameters）

| 项目 | 现状 | 证据等级 |
|---|---|---|
| 数据模型 | **没有正式参数表/模型/版本表/审批状态机** | 已由代码/迁移证实 |
| 解析输出 | `domain_result.json.formal_parameter_set.parameters=[]`；mapping note 明确 Stage B-1 正式审计层未实现；`formal_parameter_count` 强制为 0 | 已由样本文件/代码证实 |
| Admin 写入/发布接口 | 无 API；没有任何路径可由 Review CONFIRMED 写入正式参数 | 已由代码证实 |
| 自动晋升 | 禁止；Review 响应返回 `auto_published=false`、`formal_parameter_count_unchanged=run.formal_parameter_count`（保持 0，而不是布尔值） | 已由代码证实 |
| Business API | `product.read` 不返回参数/正式参数；无正式参数读取端点 | 已由代码证实 |
| 授权状态 | 正式参数发布必须独立工单和明确 Owner 授权；本工单未授权，也未设计为已实现 | 权限/授权边界 |

## 4. 关键语义与安全结论

1. **链路止于 Review 记录**：Parser Run → 原始候选/Evidence → Domain 隔离参数 → QC → 人工 Review 都已有实现；从 Review 到正式参数的链路 **`NOT_IMPLEMENTED`**，不是“已实现但未启用”。
2. **`CONFIRMED` ≠ `FORMAL`**：审核确认只形成人工判断记录，不改变候选池，不写正式参数，不自动发布。
3. **QC 通过 ≠ 自动发布**；`PASS_WITH_WARNINGS` 必须原样保留；驳回/暂缓不删除原始证据。
4. **首期不扩大 `evidence.read`**：Evidence 明细、截图引用、source_pdf_url 等只属于 Admin 内部能力；Morrishk 首期只能读取 `product.read` 已冻结的最小字段，未来 Evidence 开放需独立 Scope 合同和授权。
5. **禁止直连与绕行**：Morrishk 不得直接连接 `dsbit_admin` / `product_read` 数据库，也不得直接访问 Ds Bit Admin 文件目录或对象存储；所有 Morrishk 可见数据只能经受控 Business API。
6. **不确定性**：本报告未核验数据库现存 Review 链、真实 HTTP 结果响应、并发冲突与失败恢复；这些留给 WO-07 隔离环境验收。

## 5. 后续设计建议（Agent 建议，未批准）

- 若未来需要“正式参数”，至少需要独立设计：正式参数实体/版本、来源 Run/Candidate/Evidence 不可变引用、审批双人/角色分离（R3 审核、R4 发布保持分离）、发布前人工确认清单、发布/撤回/替代审计、乐观锁与幂等、不可改写历史、QC warnings 保留、来源披露保留。
- 候选参数与 Evidence 是否要建一等表，需评估快照一致性/查询性能/审计要求；即使建表，也必须保持 Parser 产物为不可变源，不得回写成“无警告 PASS”或跳过 Review。
- 对外接口必须把“审阅状态/正式状态”分开建模，禁止用单一 `CONFIRMED` 布尔、禁止把 `review_status` 直接映射为 `published`。
- 任何正式参数发布工作必须拆成独立工单 `WO-06B`（或等价编号）并单独 Owner 授权；本工单与 WO-07 验收只能做“未自动发布/计数保持 0”的负向断言，不得执行成功发布。