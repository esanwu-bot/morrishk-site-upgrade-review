# WP-06-02 全量 27 项 Harness 修正与披露汇总

- 固定源码树：`F:\DsBit-Validation\WP-06-02\src-a250c59`，HEAD `a250c59662bf7880cd1c1b2444f0967557576a7a`
- 授权窗口：`2026-12-25 08:30:00–12:30:00（UTC+8）`
- 结论：全量 27 项已执行；26 PASS，1 FAIL（CF-02，Owner 已接受为“安全性通过、可用性未达基准”的 FAIL，未改写为 PASS）；无产品代码修改。
- 根证据清单：`EVIDENCE_SHA256SUMS.txt`（覆盖 `evidence/` 下除自身外的全部文件，条目数与其 SHA-256 以最终生成结果为准）。

## 1. Harness 修正记录与归档

所有修正仅发生在 `harness/` 或其驱动的证据执行流程，源码树 `src-a250c59` 未改动。修正前失败输出/旧证据保留在 `work/harness_failure_archive/` 与 `work/archive_pre_clean_20261225T0100Z/`。

| 用例 | 首次失败原因 | 修正 | 归档位置 |
|---|---|---|---|
| BR-01/02 | 恢复 leader 未显式调用 `acquire_leadership`，触发 `NotLeaderError` | `wp06_br.py` 恢复流程显式取得 leader；main 跑前清理旧 evidence 目录，避免旧骨架文件混入 | `work/harness_failure_archive/BR-01_leader_lease_20261225T005057Z`、`BR-02_leader_lease_20261225T005101Z`、`BR-01_no_acquire_20261225T005201Z`、`BR-02_no_acquire_20261225T005205Z`；旧目录 `work/archive_pre_clean_20261225T0100Z/BR-01..04` |
| TI-02 | 首次实现读取 `snapshot()` 不存在的 `events_count` 字段 | 改为按实际 snapshot 结构断言 | `work/harness_failure_archive/TI-02_harness_issue_20261225T005643Z` |
| TI-03 | 首次实现 `attempts` 自引用导致 JSON 循环 | 序列化前去除自引用字段；覆盖 14 逻辑子用例 | `work/harness_failure_archive/TI-03_harness_issue_20261225T005643Z` |
| TI-06 | 初版探测选择 seq1，未覆盖 manifest_body 篡改样本；缺少额外直接 `get_event` 异常硬断言 | 按 `tampered_seq` 探测（manifest 样本为 seq2）；新增硬断言 `extra_get_event.exception == AuditIntegrityError`；main 跑前清理 evidence | `work/harness_failure_archive/TI-06_harness_issue_20261225T005643Z`、`TI-06_pre_probe_fix_20261225T005900Z` |
| FC-02 | 首次运行 SQL 查询 `events.reason` 列，但 `reason` 位于 `event_json` 而非 events 表独立列 | 查询改为 `seq, original_pre_seq, terminal_status, closure_type`，reason 从事件对象/`get_event()` 读取 | `work/harness_failure_archive/FC-02_events_reason_column_20261225T010608Z` |

补充：`wp06_br.py`、`wp06_ti.py`、`wp06_fc.py` 的 main 在跑前清理对应 `evidence/<CASE>` 目录，避免历史残留；`wp06_common.CaseRecorder.__init__` 本身不清理 evidence 目录。所有 harness 最终版本哈希记录在 `FULL_27_EXECUTION_SUMMARY.json` 的 `harness_hashes`。

## 2. 逐用例披露事项（硬断言与观测分离）

### 2.1 CF-02（FAIL，Owner 已接受）

- 结果：10/15 断言通过。安全不变量通过；可用性未达基准：成功完成配对 31/32，失败配对 1，高水位 62（期望 64），事件数 62（期望 64），闭合数 31（期望 32）。
- 处置：按 Owner 2026-12-25 继续授权记录接受为 FAIL，不改为 PASS；VG-2 仍为 FAIL，不得按普通 PASS 表述。
- 证据：`evidence/CF-02/case_result.json`、`cf02_retry_summary.json`、`fc02_concurrency_summary.json`。

### 2.2 TI 观测（硬断言均通过，以下为执行中观测）

| 用例 | 观测 | 判定口径 |
|---|---|---|
| TI-02c | 整行删除 events 表 seq2 后：`sequence_gaps=[2]`，manifest 报告 `manifest record has no events row`，`read_verify.ok=False`；同时 `get_event(2)` 返回 `None`，`list_events()` 返回剩余 5 条 | 不将剩余 5 条可读解释为全局完整性通过；硬断言针对 gaps、manifest 错误与 `read_verify.ok=False` |
| TI-04a / TI-04b | closures 篡改对应的闭合事件 `get_event(2)`/`get_event(3)` 抛 `AuditIntegrityError`，`list_events()` 抛错；但 PRE 侧未受影响事件 `get_event(1)` 在 `ti04a_probe.json`/`ti04b_probe.json` 中仍可读 | `_event_closure_errors` 仅按 `effective_event_seq` 绑定；PRE 侧可读作为披露项，不改变硬断言 |
| TI-05a | `acc_state.head_hash` 改为全零后 `read_verify.ok=False`，manifest 报告 `head_hash mismatch`；在篡改状态下尝试新 `append_pre` 仍成功写入 seq7，随后 `read_verify` 仍 `False`，新增 manifest 错误 `commit_seq=7: prev_commit_hash mismatch`，`dangling_pre=[7]` | 新写入未被物理阻止这一事实原样披露；`read_verify` 未恢复为通过 |
| TI-06 | 四个样本（object_tamper、event_json_tamper、status_tamper、manifest_body_tamper）首次 HTTP `product.read`（`app.debug=True`）均返回 200 并写入新事件；额外直接 `get_event(被篡改 seq)` 四个样本均抛 `AuditIntegrityError`；强制 PRE 失败包装均返回空体 500；哨兵与 `Traceback` 命中均为 0 | 在线请求不主动回溯校验历史篡改；离线/校验路径检出与读取拒绝保护成立；披露在线层语义边界 |

### 2.3 FC 观测（硬断言均通过，以下为执行中观测）

- **FC-01（167/167）**：六个子场景（01a 对象写失败/control 成功、01b 全部对象写失败、01c 非 leader、01d 残留 OPEN intent、01e1 `AuditIntegrityError`、01e2 `AuditUnavailableError`、01f SQLite 不可用）均 500 空体、`read_calls==0`、零哨兵/产品字段泄露；01a `control_abort_count=5`、5 条 `CONTROL_ABORT`，reason 均为 `object_write_failed:OSError`；01b/01d 残留 OPEN intent 保持阻塞，调用 `recover_pending()` 后恢复；01c/01e/01f 修复后 `read_verify.ok=True`；legacy JSONL 全程未创建。
- **FC-02（59/59）**：`append_terminal` 失败、终态对象 put 失败但 control abort 成功、终态对象与 control abort 双失败等场景均 500 空体、`read_calls==1`、零产品字段返回；遗留 PRE 在恢复前进入 `dangling_pre`，`recover_stale_pres(now=time.time()+60)` 生成 `RECOVERY_CLOSURE`，`terminal_status=INTERRUPTED`，最终 `read_verify.ok=True`；FC-02b 顺序断言通过。
- **FC-03（24/24）**：审计存储持续不可用期间 20/20 请求均空体 500、`read_calls` 增量 0、legacy JSONL 未写；恢复 store 并完成租约/恢复流程后，5/5 请求 200，形成 5 对 PRE+TERMINAL 并正确关联，最终 `read_verify.ok=True`。
- **FC-04（102/102）**：正常 400/401/403 场景与注入审计写失败场景全部满足各自断言；未配对 TERMINAL 不造成 dangling，`read_verify.ok=True`；注入 `403b_notfound` 保留契约 403 响应体，PRE dangling=[1]、closures=0、`read_verify.ok=False`；审计写失败记录脱敏 `audit_write_failed`，零 Traceback/哨兵；D-15 待决状态未改变。
- **FC-05（30/30）**：`event_json_tamper` 与 `object_deleted` 两个克隆子用例均满足 `read_verify.ok=False`、`get_event(1)` 抛 `AuditIntegrityError`（两次异常文本一致）、首次 `list_events()` 抛错、哨兵零暴露。行为观测：两者全新合法 `product.read` 请求均返回 **200**、`read_calls=1`，并写入 seq7 PRE + seq8 TERMINAL（`NORMAL_TERMINAL/SUCCESS`）；新请求后 `read_verify` 仍 `False`、`get_event(1)` 仍抛错。该行为结论已写入 `fc05_event_json_tamper_conclusion.json` 与 `fc05_object_deleted_conclusion.json`：在线新请求未因历史篡改自动阻断；本版本提供离线/校验时检出与读取拒绝保护，在线门禁属于另一层语义。
- **FC-06（25/25）**：`repo_internal_error` 与 `output_boundary_failure`（均 `app.debug=True`）均 500 空体、`read_calls=1`、零哨兵/产品字段泄露；事件 seq1 PRE + seq2 TERMINAL（`server_error`、`reason` 分别为 `internal_error`/`output_boundary_failure`、`status_code=500`、`FAILED`、`NORMAL_TERMINAL`、含 caller）；closures 行配对正确，dangling 为空，`read_verify.ok=True`；对象目录与 event_json 哨兵命中 0。

## 3. 回归测试披露（VG-4）

- 5 个 ACC 相关测试文件：85 passed，1 warning，`EXIT_CODE=0`（`evidence/REGRESSION_RESULTS/ACC_5_FILES.txt`）。
- 全量套件：1 failed, 1169 passed, 21 skipped, 2 xfailed，`EXIT_CODE=1`（`FULL_SUITE.txt`）；唯一失败为既有 CRLF 快照测试 `tests/unit/test_assembly.py::test_a1_10_pipeline_py_is_byte_identical_to_the_authorised_snapshot`。
  - Windows 工作树实际 `pipeline.py` SHA-256：`86c0054969572c17f8bc19d5bd14f332053a5926c0a2300777c79ac6ab1b2fa5`。
  - 期望（固定 commit blob LF）SHA-256：`3394bb66e94c000fd726d466cb5c56ab6a0747c9bcfdfee3f44684a11d4bef0a`。
- 归因尝试 1：`git archive --format=zip` 在本机解压后 `pipeline.py` 仍为 CRLF（同 86c0… 哈希），单项测试仍失败；结果保留在 `CRLF_ATTRIBUTION_ARCHIVE_ATTEMPT1.txt`，作为归因过程记录，不掩盖为通过。
- 归因 clean：用 `git cat-file blob HEAD:src/icpdf/parser/pipeline.py` 的原始 LF 字节写入导出树后，该单项测试 1 passed，`EXIT_CODE=0`（`CRLF_ATTRIBUTION_LF_BLOB.txt`）。
- 结论：全量套件无新增失败；唯一失败可归因于 Windows `core.autocrlf=true` 工作树换行差异，源码树在回归前后 HEAD 不变且 `git status --porcelain` 为空（摘要 `GIT_INTEGRITY_PROOF_FINAL.json`）。

## 4. 未验证边界（保持未决）

- 云端 WORM、真实云端对象锁、多主机分布式 ACC、真实主机断电与介质损坏恢复均未验证。
- AP-04 审计记录保留到期删除、AP-05 管理员同时修改 DB+对象+Manifest 共谋场景未验证。
- D-15 五项待决语义未定，FC-04 未改变 D-15 状态。
- VG-4 结论为 `PASS_WITH_DISCLOSURE`（回归仅既有 CRLF 快照披露）；VG-2 保持 `FAIL`（CF-02 Owner 已接受）；全部 27 项仍待独立 Reviewer 复核与 Owner 最终验收。
- 本次未生成或推送新的 REVIEW_REPO 审核包；未执行远端提交。