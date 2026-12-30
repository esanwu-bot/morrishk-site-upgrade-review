# 06 — Candidate / Evidence / QC / Review / Formal 状态模型

| 字段 | 内容 |
|---|---|
| 工单 | `WO-MORRISHK-DSBIT-INTEGRATION-CONTRACT-SECURITY-01` |
| 文件 | `06-business-state-machine-and-formal-release.md` |
| 日期 | 2026-12-30 |
| 性质 | 业务状态机与正式发布安全边界设计；**不创建/修改任何 Candidate/Evidence/QC/Review/Formal 数据** |
| 当前事实 | 当前正式参数数量为 0；Formal Parameter 模型/表/API **不存在**；审核止于人工 Review，`auto_published=false` |

## 0. 基线与证据

- Ds Bit `E:\workspace\.scratch\dsbit-admin-03-dev` @ `a97fda181a38a502976a3ec544e56c78bbaff1d2`（`admin/src/dsbit_admin/models.py`、`service.py`、`permissions.py`、`postgres_store.py`；`admin/migrations/0003_parser_run_review.sql`）
- Parser Stage B-1 @ `55852f126d50971c67c42f0c2613ae585217adfd`；样本 Run `ar-20261228T065201-18149555`
- Handoff-01 `2cda0c6f7b4307488c0cc4e486e29b5881f19694` 的 `04-candidate-evidence-review-flow.md`、`03-artifact-and-evidence-trace.md`
- Morrishk rev1 @ `0146cee49adb88cf6cff203b5e8629358ea079a5`（真实 Provider 未启用；不涉及本状态机写入）

证据标签：`VERIFIED_FACT` 表示已读固定源码/样本；`DESIGN_PROPOSAL` 表示未来建议；`OWNER_DECISION_REQUIRED` 表示须 Owner 裁定；`NOT_IMPLEMENTED`/`BLOCKED` 表示当前不存在或受工单限制。

## 1. 现状事实（`VERIFIED_FACT`）

1. **Parser Run** 状态枚举：`QUEUED`、`RUNNING`、`COMPLETED`、`FAILED`；失败阶段枚举 `raw/parse/domain/evidence/eval/parquet/duckdb`；无取消实现，无状态迁移 API（`models.py:ParserRunRecord`、`service.py`）@ `a97fda1`。
2. **DocumentVersion** 有 `parse_status`（`NOT_RUN/COMPLETED/FAILED`）与 `qc_status`（`PASS/PASS_WITH_WARNINGS/FAIL|null`）、`current_parser_run_id`；`version_state` 为独立枚举（当前含 `REGISTERED` 等，具体以源码枚举为准）@ `a97fda1`。
3. **Domain 输出**：
   - `parse/candidates.json` 原始字段候选 16 条；
   - `domain/domain_result.json`：`quarantined_parameters` 3 条（`param-p001-t01-p001-t01-r02` VOH、`r03` VOL、`r04` ICC；`verification_status=quarantined`；`applicable_mpn=SYN-ABC-123`）；
   - `formal_parameter_set.parameters=[]`；`formal_parameter_count=0`；
   - 1 个 skipped row group（`p001-t01 / p001-t01-r01`，原因 `no_numeric_value_role_candidate`）。
4. **Evidence**：样本 16 条 evidence 来自 `evidence.json`，`evidence_manifests` 清单 SHA/计数/完整性字段存在；无逐条 Evidence 表；无对外接口。
5. **QC**：样本 `PASS_WITH_WARNINGS`，2 条 warnings；`QC PASS`/`PASS_WITH_WARNINGS` 均不等于正式发布；FAIL 是合法质量结果，不应改写为 PASS。
6. **Review**：`ArtifactReviewRecord` 字段包括 `review_id`、`document_id`、`version_id`、`parser_run_id`、`target_type`（`CANDIDATE_PARAMETER`/`EVIDENCE`）、`target_id`、`target_snapshot`、`decision`（`CONFIRMED`/`REJECTED`/`DEFERRED`）、`review_note`、`reviewed_by`、`reviewed_by_name`、`reviewed_at`、`revision`、`supersedes_review_id`、`created_at`；权限 `review.act` 仅 R3；`R3` 与 `R4` 不能同账号；`auto_published=False`；响应字段 `formal_parameter_count_unchanged=run.formal_parameter_count`（样本 0）。
7. **Formal Parameter**：不存在表、模型、发布 API；`formal_parameter_set` 是 Parser/Domain 结果中的空集合，不是正式发布的数据库对象；0 是必须保留的真实业务状态（Handoff-01 04/06）。
8. **Business API**：无 Candidate/Evidence/QC/Review/Formal 端点；`product.read` v4 也没有这些字段（`models.py:ProductReadResponse`）@ `a97fda1`。
9. **当前审核不会触发发布**：Review 记录 `auto_published=False`；`formal_parameter_count_unchanged=run.formal_parameter_count`，不是布尔值，不代表“审核结果未变化”。R4 `lifecycle.publish_act` 是 Admin 内的生命周期/发布动作，不等于存在正式参数发布模型（`permissions.py`、`service.py`）@ `a97fda1`。

## 2. 状态链总览（目标设计，区分已实现与提案）

```text
Parser Run:
  QUEUED ──> RUNNING ──> COMPLETED
                 └────> FAILED
  (无 CANCELLED 当前；重跑 = 新 Run，不修改旧 Run)

Document Version（摘要）:
  REGISTERED / VALID / SUPERSEDED / INVALIDATED / WITHDRAWN / ARCHIVED (状态集合以现源码为准；可见性规则提案见 02/03)
      │ 版本注册/替换/失效独立于 Run 状态
      ▼
Parser Run ──(解析+校验+QC)──> Domain Result
      │
      ├─ candidates.json (原始候选, 16)
      ├─ evidence.json (16) + evidence_manifest
      ├─ quarantined_parameters (3, verification_status=quarantined)
      ├─ QC report: PASS | PASS_WITH_WARNINGS | FAIL
      └─ formal_parameter_set.parameters=[]（当前 0）

Candidate / Parameter 逻辑链（提案，尚未实现为独立表/对外对象）:
  GENERATED (raw candidate)
     └─ QUARANTINED (domain isolated parameter)
          └─ PENDING_REVIEW
               ├─ REVIEW_RECORDED(CONFIRMED)
               ├─ REVIEW_RECORDED(REJECTED)
               └─ REVIEW_RECORDED(DEFERRED)
                    └─ ELIGIBLE_FOR_RELEASE (仅满足发布前置条件；仍非正式)
                         └─ FORMAL_PUBLISHED (独立 R4/发布流程 + 审计)
                              ├─ FORMAL_SUPERSEDED (新版本发布)
                              └─ FORMAL_WITHDRAWN (独立撤下，不物理删除)

Evidence: CREATED/LINKED(status) 与 Review 决定独立；不是 Candidate 状态。
QC: PASS / PASS_WITH_WARNINGS / FAIL 是质量事实，不是发布状态。
Review: CONFIRMED / REJECTED / DEFERRED 是人工决定，不是 Formal。
Formal Parameter: 必须经独立发布模型产生；当前 NOT_IMPLEMENTED。
```

> 图中除 Parser Run/DocumentVersion/QC/Review 现有字段外，Candidate/Formal 的详细状态名均为 `DESIGN_PROPOSAL`；不得把它们描述成已实现表/API。

## 3. 各对象状态机

### 3.1 Parser Run（当前实现 + 建议约束）

| 状态 | 进入条件 | 允许迁移 | 禁止/说明 | 证据 |
|---|---|---|---|---|
| `QUEUED` | Run 记录创建/排队 | → `RUNNING` | 不得跳过 RUNNING 直接 COMPLETED；当前无取消接口 | `VERIFIED_FACT`（枚举） |
| `RUNNING` | 开始执行 Parser | → `COMPLETED`（成功且 QC 不 FAIL 等）、→ `FAILED` | 活跃 Run 期间是否允许同版本并发重跑：建议禁止（最多 1 个活跃 Run，需未来约束）；当前并发策略 `NOT_VERIFIED` | `VERIFIED_FACT` + `DESIGN_PROPOSAL` |
| `COMPLETED` | Parser 完整执行，产物注册/校验按现有规则通过；QC 可为 `PASS`/`PASS_WITH_WARNINGS`（样本后者）；若 QC FAIL 则不得更新 `current_parser_run_id`/版本成功状态 | 终态（不可变） | 不得回改失败 Run；重新解析创建新 Run；`formal_parameter_count` 仍按事实（当前 0） | `VERIFIED_FACT`（枚举/流程）+ `DESIGN_PROPOSAL` |
| `FAILED` | 任一阶段失败（`failed_stage` 记录） | 终态；重跑 = 新 Run | 不得清理旧 Run/Artifact 证据；错误文本脱敏后才可对外摘要 | `VERIFIED_FACT` + `DESIGN_PROPOSAL` |
| （无 `CANCELLED`） | — | — | 工单/HANDOFF 已披露 CANCELLED 未实现；不得假设可取消 | `VERIFIED_FACT` |

- **关键不变量**：Parser Run 输出与其 Artifact/QC/Evidence 不可变；重跑新 Run 不覆盖旧 Run；`current_parser_run_id` 仅指向最近成功 Run（建议；D-05/D-13 可调整）；正式参数如未来存在必须 pin 精确 `parser_run_id`/`version_id`/哈希，不随重跑漂移。

### 3.2 Candidate / Quarantined Parameter（当前不是独立 DB 对象；以下为逻辑状态提案）

| 逻辑状态 | 含义 | 可由谁触发 | 允许迁移 | 当前事实/边界 |
|---|---|---|---|---|
| `GENERATED`（原始 Candidate） | Parser 从表格提取的原始候选字段（样本 16） | Parser/Domain（确定性产物） | → `QUARANTINED` 或丢弃/不进入域参数（需规则） | `VERIFIED_FACT`：来自 `candidates.json`，无独立 Candidate 表/API；不可直接展示为参数 |
| `QUARANTINED`（隔离参数） | Domain 生成但隔离、未验证的参数（样本 3，`verification_status=quarantined`） | Domain 规则 | → `PENDING_REVIEW`（若未来开放审核绑定，需新工作）；不得直接 → `FORMAL_PUBLISHED` | `VERIFIED_FACT`：3 条样本；`DESIGN_PROPOSAL`：状态命名/审核绑定 |
| `PENDING_REVIEW` | 已生成隔离参数并进入人工审核候选队列 | 未来流程（未实现；不得自动由 Admin 内部脚本造状态） | → `REVIEW_RECORDED` | `DESIGN_PROPOSAL`；当前 Admin Review 对象是 `CANDIDATE_PARAMETER` target，并无此业务状态表 |
| `REVIEW_RECORDED` | 已有审核决定（子字段 `CONFIRMED/REJECTED/DEFERRED`，并带 revision） | R3 `review.act` | 重新审核生成新 revision（append-only supersedes）；`DEFERRED` 可后续复核；`CONFIRMED` 仅表示审核通过，不等于 Formal | `VERIFIED_FACT`（Review 记录模型）+ `DESIGN_PROPOSAL`（与 Candidate 状态映射） |
| `ELIGIBLE_FOR_RELEASE` | 满足独立发布前置条件（见 §5），可被 R4 发布流程选择 | **不能由审核自动置位**；由未来受控发布评估生成 | → `FORMAL_PUBLISHED`（经独立发布动作）；→ `REVIEW_RECORDED`（如重新复审/规则失效） | `DESIGN_PROPOSAL`；依赖 D-12；当前不存在 |
| `FORMAL_PUBLISHED` | 已生成正式参数版本并对外可读（仅通过 Formal 模型/API） | R4 独立发布 + Owner 授权流程（未来） | → `FORMAL_SUPERSEDED` / `FORMAL_WITHDRAWN`（显式发布/撤回记录，不删历史） | `NOT_IMPLEMENTED`；当前为 0 |
| `FORMAL_SUPERSEDED` / `FORMAL_WITHDRAWN` | 正式参数被新版本替代/撤回 | 独立发布/撤回流程（未来） | 终态保留历史；不可无声覆盖 | `DESIGN_PROPOSAL`；当前不存在 |

**不变量**：

- Candidate 的对象/值不可由 Review 修改；Review `target_snapshot` 保留审核时快照；
- `CONFIRMED` 只代表审核决定，不代表 Formal，不自动发布；
- `auto_published=false` 必须始终为 false（截至正式发布模型不存在）；
- 任何状态展示不得把 `quarantined`/`CONFIRMED`/`QC PASS` 映射成“正式参数”。

### 3.3 Evidence（当前只读文件/Manifest）

| 逻辑状态 | 含义 | 允许迁移 | 边界 |
|---|---|---|---|
| `EVIDENCE_CREATED` / `LINKED` | Parser 生成证据并关联到候选/参数（样本 16） | 重新解析生成新 Evidence；旧证据不删除/不改写 | 无独立表/外部 API；Evidence 存在/关联不是“参数已验证”（`VERIFIED_FACT` 样本/清单 + `DESIGN_PROPOSAL`） |
| `EVIDENCE_MISSING` / `EVIDENCE_INVALID` | 证据缺失/校验不一致（若 manifest 校验失败） | 重跑新 Run 修复，不修补旧证据冒充通过 | 当前 manifest 可检测缺失计数（`EvidenceManifestRecord.missing_evidence_count`）；对外不开放 |

- Evidence 的“已关联”不等于参数确认；Review 对 `EVIDENCE` 的决定与对 `CANDIDATE_PARAMETER` 的决定各自记录，不能互相替代（`VERIFIED_FACT` Review 模型 target_type 支持两者）。

### 3.4 QC（质量事实，不是发布）

| 状态 | 含义 | 允许转换/要求 | 不允许 |
|---|---|---|---|
| `PASS` | QC 无警告通过（仅质量） | 与 Run/Version 摘要一致展示；仍不自动发布 | 不等于 Formal / 不等于 Review CONFIRMED |
| `PASS_WITH_WARNINGS` | QC 通过但有 warnings（样本 2 条） | 必须保留原 warnings；可作为 Run 完成状态（按现有流程）但发布前置条件须显式确认告警处理策略 | 不得改写为 `PASS`；不得隐藏 warnings 后当作无告警 |
| `FAIL` | QC 失败 | 作为事实记录；不得把 Run 标成功或发布；重跑新 Run | 不得软化/覆盖为 PASS，不得删除 QC 报告 |

- QC 报告哈希/清单完整性校验属于 Artifact 完整性，不改变 QC 业务状态；QC 状态必须由原始报告派生且可追溯（`VERIFIED_FACT` 样本/`DESIGN_PROPOSAL`）。

### 3.5 Review（当前 Admin R3 实现；未来 Formal 前置）

| 当前字段/状态 | 值/行为（`VERIFIED_FACT`） | 未来提案（`DESIGN_PROPOSAL`） |
|---|---|---|
| decision | `CONFIRMED` / `REJECTED` / `DEFERRED` | 保持；append-only；重新审核生成新 revision，`supersedes_review_id` 指向旧记录；不覆盖旧记录 |
| revision | `>=1` 乐观锁；`expected_revision` 冲突返回 revision conflict | 新审核必须基于最新 revision；并发/过期 revision -> 409 `REVISION_CONFLICT`（07） |
| target_type | `CANDIDATE_PARAMETER` / `EVIDENCE` | 保持分离；对 Candidate 的 CONFIRMED 不能自动扩展为对其 Evidence 的 CONFIRMED；Evidence 审核不等同参数验证 |
| 权限 | `review.act` 仅 R3；R3 与 R4 不能同账号 | 保持职责分离；R4 发布必须使用不同账号与独立权限；不得将 R3 账号临时提升为 R4 绕过 |
| `auto_published` | 恒为 `false` | 正式发布必须由独立发布模型与独立动作完成，Review 路径永不允许置 `true` |
| `formal_parameter_count_unchanged` | 当前为 `run.formal_parameter_count`（样本 `0`，不是布尔值） | 保持事实语义；若未来存在 Formal 表，发布不通过 Review 接口顺带修改计数；计数/模型需单独设计 |
| 失败/撤回/重审 | 记录保留；审核不再适用时只能追加新记录或通过未来正式撤回流程处理 | 禁止删除/篡改历史 Review；REJECTED 后重新提交须新 revision/新证据/说明，不得改写旧决定 |

### 3.6 Formal Parameter（当前不存在；未来独立模型提案）

**当前事实（必须保留）**：`formal_parameter_set.parameters=[]`；样本 0；无 Formal Parameter 表/模型/API；`lifecycle.publish_act`/R4 是 Admin 生命周期发布权限，不等于正式参数发布（`VERIFIED_FACT`）。

**未来模型建议（`DESIGN_PROPOSAL`，D-12；不得在本工单实施）**：

| 字段（建议） | 说明 |
|---|---|
| `formal_parameter_id` | 不可变 opaque ID（由未来正式发布模块生成） |
| `formal_version` | 正式版本序列/标签，可追溯，不可覆盖旧版本 |
| `parameter_key` | 与 Candidate/Parameter 对应的稳定逻辑键；不是 Candidate ID 的简单别名 |
| `status` | `PUBLISHED` / `SUPERSEDED` / `WITHDRAWN`（与发布记录关联） |
| `values` / `unit` / `conditions` | 已发布的参数值/单位/适用条件（仅来自经审核确定的来源） |
| `source_candidate_ref` / `source_parameter_ref` | 来源 Candidate/隔离参数引用（内部/受控，不自动对外暴露 Evidence） |
| `source_document_id` / `source_version_id` / `source_parser_run_id` | 精确定位来源（版本不可变、Run 不可变） |
| `source_artifact_hashes`（或 manifest sha/sha 集合） | 发布时对应的来源产物哈希快照，防后续漂移 |
| `review_id` / `review_revision` / `reviewed_by`（受控审计） | 审核依据；Review 不自动发布 |
| `release_id` / `published_by` / `published_at` / `release_reason` | 发布独立记录，R4/授权流程产生 |
| `withdrawn_at` / `withdrawn_by` / `withdraw_reason` / `superseded_by` | 明确撤回/替代历史，不删除 |
| `auto_published` | 不存在该字段或恒定 false；不存在“审核触发自动发布”路径 |

**正式发布前置条件建议（必须全部满足，缺一不可；`DESIGN_PROPOSAL`）**：

1. 来源 Document/Version/ParserRun 状态有效且未撤回/失效；Version `current` 或发布策略允许；版本/文件哈希与 Artifact 完整性校验通过（`verify` 通过；`DERIVED_PDF NOT_PRODUCED` 不作为阻断，但须按产物要求处理）。
2. Candidate/Parameter 已从合法 Domain 输出生成；Evidence 关联可追溯（具体 Evidence 审核范围由 Owner 决定，不默认开放 `evidence.read`）。
3. QC 结果不为 `FAIL`；若为 `PASS_WITH_WARNINGS`，必须明确 warnings 已被审核记录覆盖/接受，原 warnings 必须保留；不得把告警抹掉。
4. 至少存在一个 R3 的 `CONFIRMED` Review 针对目标，且基于最新 revision；不存在未解决的 `REJECTED`/过期条件；`DEFERRED` 不等于符合条件。
5. R4（或独立正式发布权限）由与 R3 不同的账号执行显式发布动作；记录完整审计与来源哈希；Owner 授权/业务审批规则另定（D-12）。
6. 发布是“产生新正式版本”的 append-only 操作，不得覆盖/改写历史正式版本；撤回/替代也必须有显式记录和审计。
7. **禁止自动发布**：Parser 完成、QC PASS、Review CONFIRMED、Admin UI 操作、定时任务、同步桥接、重跑均不得自动产生正式参数；`auto_published` 永远不是 true。

## 4. 状态语义边界表（必须向调用方/界面强约束）

| 状态/事实 | **不等于 / 不代表** | 证据/说明 |
|---|---|---|
| Candidate 已生成 | 正式参数；已验证参数 | `candidates.json` 原始候选与 Formal 无模型；`verification_status=quarantined` |
| Evidence 已关联 | 参数已验证/已确认；可对外读取 | Evidence 只是证据记录；`evidence.read` 未授权 |
| QC PASS | 已发布；已获 R3 CONFIRMED；无风险 | QC 仅质量检查；正式发布需独立流程 |
| QC PASS_WITH_WARNINGS | 无警告通过；可以改写为 PASS | 样本 2 warnings 必须保留 |
| Review CONFIRMED | FORMAL；可自动发布 | `auto_published=False`；无 formal 表/API |
| `auto_published=false` | “发布结果未变化”的布尔占位；或可忽略的提示 | 它是审核不会自动发布的强制事实；`formal_parameter_count_unchanged` 才是 `run.formal_parameter_count`（样本 0） |
| `formal_parameter_set.parameters=[]` / 0 | 解析失败或占位未初始化 | 这是当前应保留的真实业务状态；不得为展示打通而伪造/绕过 |
| Parser Run COMPLETED | 正式参数已生成 | 样本 COMPLETED 但 formal=0 |
| R4 `lifecycle.publish_act` 权限存在 | 正式参数发布模型/API 已存在 | 当前是 Admin 生命周期/发布权限，不提供 Formal Parameter 模型（`VERIFIED_FACT`） |

## 5. 失败、撤回、重新审核与重新解析

| 场景 | 建议处理（`DESIGN_PROPOSAL`；不得在本工单执行） | 不允许 |
|---|---|---|
| Parser Run FAILED | 保留失败 Run/阶段/安全错误码；不更新正式/当前成功指针（按 Run 状态规则）；重新解析创建新 Run；旧证据/审核不改写 | 删除失败 Run、重写为 COMPLETED、借用其他 Run 的 Artifact 补全 |
| QC FAIL | Run/Version 记录 QC FAIL 事实；阻断进入正式发布流程；重新解析或修复后新 Run；报告保留 | 把 QC FAIL 改成 PASS；从正式参数集合隐藏失败来源而不留审计 |
| Review REJECTED | 保留记录；目标参数不得进入发布；重新提交需新 revision/新证据/理由；旧记录不删除 | 覆盖旧决定、删除记录、跳过审核 |
| Review DEFERRED | 保留；待补充资料后新 revision；不等于通过 | 把 DEFERRED 当 CONFIRMED |
| 重新审核 | 新增 `ArtifactReviewRecord`，revision 递增、supersedes 指旧；冲突 revision -> 409；新决定不自动发布 | 修改旧 review 的 decision/target_snapshot/reviewed_at |
| 重新解析 | 新 ParserRun；旧 Run/Artifact/Review 保留；若已存在正式参数，其来源 pin 旧版本/旧 Run；重新解析不自动替换正式参数；需显式替代/撤下流程 | 原地覆写旧 Run/旧 Artifact/旧正式参数；自动发布新结果 |
| 正式参数发布后撤回/替代 | 未来正式发布模块记录 `WITHDRAWN`/`SUPERSEDED`、原因、操作人、时间；历史仍可审计；Business API 正式读取只返回当前 PUBLISHED（具体见未来合同） | 物理删除正式参数记录、静默切换版本、未审计修改 |
| 正式发布权限冲突 | R3 审核与 R4 发布角色分离；若同账号/R4 权限不足 -> 403/409（未来）；记录审计 | 同一账号既审又发（当前约束 R3/R4 不可同账号），审核自动触发发布 |

## 6. 审计与权限要求（正式发布相关，未来）

- **RBAC**：审核 `review.act` 归 R3；正式发布必须由独立 R4/发布权限执行；R3 与 R4 当前不能同账号（`permissions.py` @ `a97fda1`）。未来正式参数发布权限名称、Owner 审批流、双人复核要求由 D-12 决定。
- **审计字段最低集**：事件类型（发布/替代/撤回/审核）、对象 ID、版本/revision、操作者（内部稳定 ID，不在外部响应暴露）、时间、原因、来源哈希/Review 引用、结果与 correlation_id（内部审计）；禁止记录 token/secret/完整 Evidence 内容。
- **不可变性**：审核记录、正式发布记录、Run/Version/Artifact 历史 append-only；纠错以新记录表达，不物理删除；任何撤回均保留来源可追溯。
- **对外读取**：首期不提供 Review/Formal API；未来 Formal 读取仅返回当前已发布且未撤回数据（`product.formal.read` 未来候选，当前 NOT_GRANTED）；不得返回 Candidate/Evidence/审核内部字段。

## 7. 未决决策与阻断

| 编号（详见 09） | 问题 | 影响/状态 |
|---|---|---|
| D-11 | Candidate/Review 是否对外、对外字段与 Scope | 首期不开放；未来合同待定；非首期阻塞但阻断后续 |
| D-12 | Formal Parameter 数据模型、发布主体、审批流、版本/撤回规则、发布 API/权限 | **阻断正式参数发布及 WO-06**；当前 `NOT_IMPLEMENTED` / `OWNER_DECISION_REQUIRED` |
| D-13 | 版本替换/撤回/失效状态与历史可见性、正式参数来源 pin 规则 | 影响 02/03/06；阻断文档版本与正式替代实现 |
| D-09/D-10 | Artifact Content / Evidence 是否/何时开放与最小化范围 | 不影响首期 0 正式参数状态；影响后续审核/追溯实现 |

**未解决阻断项（`BLOCKED`）**：

- 当前无 Formal Parameter 模型/表/API，任何“发布正式参数”或“返回正式参数”的业务动作均不可执行（受工单明确禁止，需独立 Owner 授权与实施工单）。
- 未验证真实数据库/生产环境是否存在任何未披露的 formal 表或历史正式数据；本报告依据固定源码/样本，运行态 `NOT_VERIFIED`。在独立核查前必须保持 0 正式参数的事实状态，不得为打通展示而创建数据。

## 8. 参考证据索引

- `admin/src/dsbit_admin/models.py`（`ParserRunRecord` 第 404–434 行、`ArtifactReviewRecord` 第 437–452 行、`EvidenceManifestRecord` 第 481 行起）、`service.py`（Run 流程、Review 处理、`auto_published=False`、`formal_parameter_count`）、`permissions.py`（R1–R5/R3/R4 分离）@ `a97fda1`
- `admin/migrations/0002_pdf_pipeline_artifacts.sql`、`0003_parser_run_review.sql` @ `a97fda1`
- 样本 `ar-20261228T065201-18149555` 下 `parse/candidates.json`（16）、`evidence/evidence.json`（16）、`evidence/manifest.json`、`domain/domain_result.json`（3 quarantined、`parameters=[]`、skipped row group）、`eval/qc_report.json`（`PASS_WITH_WARNINGS`、2 warnings）@ `a97fda1` 工作树 + Handoff-01 03/04 @ `2cda0c6`
- Handoff-01 `04-candidate-evidence-review-flow.md` @ `2cda0c6`
- `src/icpdf/api/models.py`（v4 无 formal/evidence 字段）@ `a97fda1`

> 本文件不创建/修改任何 Candidate、Evidence、QC、Review、Formal 数据，不定义已批准 Formal 模型；正式参数发布必须等待独立模型、权限设计与 Owner 授权。