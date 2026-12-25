# WP-06-02 全量 27 项本地验证执行报告

- 报告日期：2026-12-25
- 执行环境：Windows 本地 PC `PC-20260409SKMJ`，验证根 `F:\DsBit-Validation\WP-06-02`
- 固定源码树：`src-a250c59`，HEAD `a250c59662bf7880cd1c1b2444f0967557576a7a`
- Owner 操作窗口：`2026-12-25 08:30:00–12:30:00（UTC+8）`
- 授权依据：`WP-06-02_OWNER_START_AUTHORIZATION_20261225.md`、`WP-06-02_OWNER_CONTINUATION_AUTHORIZATION_20261225.md`
- 执行范围：CR-01～06、CF-01～05、BR-01～04、TI-01～06、FC-01～06，以及 VG-4 回归测试
- 约束遵守：未修改产品代码；未改冻结基线；未重跑 VG-0；未重新签发实施授权；CF-02 保留 FAIL 并由 Owner 接受；失败/修正前证据均保留

## 1. 总体结论

**全部 27 项验证用例已执行完成：26 PASS、1 FAIL（CF-02，Owner 已接受）、0 NOT_RUN。**

27 项共 912 条断言，907 条通过，5 条失败均属于 CF-02 的可用性计数断言；所有安全不变量断言通过。逐用例 `case_result.json` 的 `error` 均为 `null`，逐用例敏感扫描 `ok=true`，27 份 `EVIDENCE_SHA256SUMS.txt` 与证据文件核对一致，根级 `EVIDENCE_SHA256SUMS.txt` 共 536 条，复核无缺失、无哈希不匹配、无未列文件。

| 关口 | 结论 | 说明 |
|---|---|---|
| VG-1 进程崩溃恢复 | **PASS** | CR-01～06 全部 PASS |
| VG-2 并发与 fencing | **FAIL** | CF-01/03/04/05 PASS；CF-02 FAIL（安全性通过、可用性 31/32 未达基准），Owner 已接受，未改为普通 PASS |
| VG-3 备份恢复与篡改检测 | **PASS** | BR-01～04、TI-01～06 全部 PASS；TI 侧观测作为披露项单列 |
| VG-4 fail-closed 与回归收尾 | **PASS_WITH_DISCLOSURE** | FC-01～06 全部 PASS；5 个 ACC 测试文件 85 passed；全量套件仅既有 CRLF 快照失败且 LF blob 单项通过；源码树未变 |

> 当前状态仍为“执行完成、待独立 Reviewer 复核与 Owner 最终验收”。本报告不代替 Reviewer 复核意见，也不构成 Owner 验收决定。

## 2. 逐用例结果

### 2.1 CR：进程崩溃恢复（VG-1）

| 用例 | 结果 | 断言 | 说明 |
|---|---|---|---|
| CR-01 | PASS | 24/24 | T0 后、事件对象写入前强杀，残留 OPEN intent |
| CR-02 | PASS | 20/20 | 事件对象已写、T1 前强杀，孤儿对象与 CONTROL_ABORT 共存 |
| CR-03 | PASS | 22/22 | T1 后、Manifest 物化前强杀，PENDING manifest 从事务日志恢复 |
| CR-04 | PASS | 18/18 | Manifest 已写、SQLite 确认前强杀，同哈希对象幂等确认 |
| CR-05 | PASS | 20/20 | 已提交 PRE 后请求进程强杀，过期前后两阶段恢复闭合 |
| CR-06 | PASS | 16/16 | 崩溃恢复后的幂等重试与同键异载荷冲突 |

### 2.2 CF：并发与 fencing（VG-2）

| 用例 | 结果 | 断言 | 说明 |
|---|---|---|---|
| CF-01 | PASS | 25/25 | 单机多线程并发提交与同一 PRE 闭合竞争 |
| CF-02 | **FAIL** | 10/15 | 安全性通过；可用性未达基准；Owner 已接受 FAIL |
| CF-03 | PASS | 27/27 | 租约互斥、到期接管与旧 leader fencing |
| CF-04 | PASS | 23/23 | 同 leader_id 跨 epoch 接续旧 intent 的 T1 拒绝 |
| CF-05 | PASS | 24/24 | 闭合竞争幂等重放、CONFLICT 记录与异常分支 |

**CF-02 的 5 条失败断言：**

| 断言 | 期望 | 实际 |
|---|---|---|
| `workers.completed_pairs_total` | 32 | 31 |
| `workers.failed_pairs_total` | 0 | 1 |
| `report.high_water_mark` | 64 | 62 |
| `report.event_count` | 64 | 62 |
| `report.closure_count` | 32 | 31 |

处置：按 Owner 明确指示，保留 FAIL 结果与原始证据，不改写为 PASS，不触发进一步授权流程；因此 **VG-2 保持 FAIL**。

### 2.3 BR：备份恢复（VG-3）

| 用例 | 结果 | 断言 | 说明 |
|---|---|---|---|
| BR-01 | PASS | 21/21 | 在线备份恢复完整性与恢复后可继续写入 |
| BR-02 | PASS | 19/19 | 含未闭合 PRE 的备份恢复与租约到期后恢复闭合 |
| BR-03 | PASS | 13/13 | 对象缺失与摘要错配恢复的 fail-closed 与读取拒绝 |
| BR-04 | PASS | 15/15 | 不可变对象存储 `put_if_absent` 幂等/冲突与保留元数据只读 |

### 2.4 TI：完整性篡改注入（VG-3）

| 用例 | 结果 | 断言 | 说明 |
|---|---|---|---|
| TI-01 | PASS | 18/18 | 不可变对象文件篡改（事件对象改写/删除、Manifest 对象改写） |
| TI-02 | PASS | 21/21 | SQLite event_json / payload_hash 篡改与整行删除 |
| TI-03 | PASS | 102/102 | `_record` 元数据列 14 个逻辑子用例与键白名单 |
| TI-04 | PASS | 20/20 | closures 表与 pending_manifest.manifest_body 篡改 |
| TI-05 | PASS | 10/10 | acc_state 链头与高水位篡改 |
| TI-06 | PASS | 32/32 | 篡改失败输出脱敏与哨兵零泄露横切验证 |

**TI 观测披露（不改变硬断言结论）：**

- **TI-02c**：删除 events 表 seq2 后，`sequence_gaps=[2]`，Manifest 报 `manifest record has no events row`，`read_verify.ok=False`；同时观测到 `get_event(2)` 返回 `None`、`list_events()` 返回剩余 5 条。该返回形态如实披露，不解释为全局完整性通过。
- **TI-04a / TI-04b**：闭合事件被篡改后，针对对应闭合 seq 的 `get_event` 抛 `AuditIntegrityError`、`list_events()` 抛错；但未受影响的 PRE 侧事件 `get_event(1)` 仍可读（`ti04a_probe.json`、`ti04b_probe.json`）。当前 `_event_closure_errors` 仅按 `effective_event_seq` 绑定，PRE 侧可读作为披露项。
- **TI-05a**：篡改 `head_hash` 后 `read_verify.ok=False` 且报 `head_hash mismatch`；在篡改状态下新 `append_pre` 仍成功写入 seq7，随后 `read_verify` 仍为 False，并新增 `commit_seq=7: prev_commit_hash mismatch`、`dangling_pre=[7]`。新写入未被物理阻止这一事实已记录在 `ti05a_after_write_observation.json`。
- **TI-06**：四个篡改样本首次在线 `product.read`（`app.debug=True`）均返回 200 并写入新事件；额外直接读取被篡改 seq 时四个样本均抛 `AuditIntegrityError`；强制 PRE 失败包装返回空体 500；哨兵与 Traceback 命中为 0。说明在线请求不会主动回溯校验历史篡改，离线/校验路径检出与读取拒绝保护成立。

### 2.5 FC：fail-closed 与回归（VG-4）

| 用例 | 结果 | 断言 | 说明 |
|---|---|---|---|
| FC-01 | PASS | 167/167 | PRE 写入失败矩阵、空体 500、零仓库读取、不降级 JSONL |
| FC-02 | PASS | 59/59 | 仓库读取成功后 TERMINAL 写失败与遗留 PRE 恢复闭合；含 FC-02b 顺序断言 |
| FC-03 | PASS | 24/24 | 审计存储持续不可用期间不降级执行，维护恢复后闭环恢复 |
| FC-04 | PASS | 102/102 | 非强制配对路径的未配对/配对终态与 400/401/403 契约保留 |
| FC-05 | PASS | 30/30 | 历史审计受损下的读取阻断与在线新写入行为测量 |
| FC-06 | PASS | 25/25 | 仓库内部异常与输出边界失败的配对失败终态及脱敏保护 |

**FC 执行要点与行为披露：**

- **FC-01**：7 个子场景（01a 对象写失败/control 成功、01b 全部对象写失败、01c 非 leader、01d 残留 OPEN intent、01e1 `AuditIntegrityError`、01e2 `AuditUnavailableError`、01f SQLite 不可用）均满足 500 空体、`read_calls==0`、零哨兵/产品字段泄露；01a 产生 5 条 `CONTROL_ABORT`（reason=`object_write_failed:OSError`）；01b/01d 的残留 OPEN intent 保持阻塞，标准 `recover_pending()` 后恢复；legacy JSONL 全程未创建。
- **FC-02**：终态对象写入失败、control abort 成功或双失败场景均满足 fail-closed 与恢复闭合；`recover_stale_pres(now=time.time()+60)` 生成 `RECOVERY_CLOSURE`，`terminal_status=INTERRUPTED`，最终 `read_verify.ok=True`；FC-02b 验证了仓库被调用瞬间 SQLite 为 `[(1, PRE, 1)]`、pending_manifest 为 `[(1, VERIFIED)]`。
- **FC-03**：审计存储持续不可用期间 20/20 请求空体 500、`read_calls` 增量为 0、legacy JSONL 未写；store 恢复并完成租约/恢复流程后 5/5 请求 200，形成 5 对 PRE+TERMINAL 并正确关联，最终 `read_verify.ok=True`。
- **FC-04**：正常 400/401/403 与注入审计写失败场景全部满足断言；未配对 TERMINAL 不造成 dangling；注入 `403b_notfound` 保留契约 403 响应体，PRE dangling=[1]、closures=0、`read_verify.ok=False`；审计写失败记录脱敏 `audit_write_failed`，零 Traceback/哨兵；D-15 待决状态未改变。
- **FC-05**：`event_json_tamper` 与 `object_deleted` 两个克隆场景均满足 `read_verify.ok=False`、`get_event(1)` 两次均抛 `AuditIntegrityError` 且文本一致、首次 `list_events()` 抛错、哨兵零暴露。**行为观测**：两个子用例的全新合法 `product.read` 请求均返回 200、`read_calls=1`，并写入 seq7 PRE + seq8 TERMINAL（`NORMAL_TERMINAL/SUCCESS`）；新请求后 `read_verify` 仍 False、`get_event(1)` 仍抛错。结论文件明确：在线新请求未因历史篡改自动阻断；本版本提供离线/校验时检出与读取拒绝保护，在线门禁属于另一层语义。该披露不改变硬断言判定。
- **FC-06**：`repo_internal_error` 与 `output_boundary_failure` 两个场景（`app.debug=True`）均 500 空体、`read_calls=1`、零哨兵/产品字段泄露；seq1 PRE + seq2 TERMINAL（`server_error`、`status_code=500`、`FAILED`、`NORMAL_TERMINAL`、含 caller），closures 行配对正确，`read_verify.ok=True`。

## 3. VG-4 回归测试

| 测试 | 结果 | 退出码 | 证据 |
|---|---|---|---|
| 5 个 ACC 相关测试文件 | **85 passed, 1 warning** | 0 | `evidence/REGRESSION_RESULTS/ACC_5_FILES.txt` |
| 全量 pytest 套件 | **1 failed, 1169 passed, 21 skipped, 2 xfailed** | 1 | `evidence/REGRESSION_RESULTS/FULL_SUITE.txt` |
| CRLF 归因尝试 1（git archive 导出） | 单项仍失败（导出仍为 CRLF） | 1 | `CRLF_ATTRIBUTION_ARCHIVE_ATTEMPT1.txt` |
| CRLF 归因（LF blob 写入导出树） | **1 passed** | 0 | `CRLF_ATTRIBUTION_LF_BLOB.txt` |

- 全量套件唯一失败：`tests/unit/test_assembly.py::test_a1_10_pipeline_py_is_byte_identical_to_the_authorised_snapshot`。
- Windows 工作树 `pipeline.py` SHA-256：`86c0054969572c17f8bc19d5bd14f332053a5926c0a2300777c79ac6ab1b2fa5`（CRLF）。
- 期望的 Git blob LF SHA-256：`3394bb66e94c000fd726d466cb5c56ab6a0747c9bcfdfee3f44684a11d4bef0a`（8335 bytes）。
- 通过 `git cat-file blob HEAD:src/icpdf/parser/pipeline.py` 取原始 LF 字节写入导出树后，该单项测试通过。结论：全量套件**无新增失败**，唯一失败可归因于 Windows `core.autocrlf=true` 换行差异。
- 回归后源码树 HEAD 仍为 `a250c59662bf7880cd1c1b2444f0967557576a7a`，`git status --porcelain=v1` 为空，工作树文件数 844，树摘要 `418103317f86e4dd67d4b7b4537f4b52ccc3396a9243284dd92217aa91eb1784`，与首批证明一致。

## 4. Harness 修正与失败证据归档

全量执行期间修正仅涉及 `harness/`，未修改 `src-a250c59`。所有修正前失败输出/旧证据保留：

- BR：首次恢复 leader 未显式 `acquire_leadership` 导致 `NotLeaderError`；修正后重跑 4 项全 PASS，旧证据归档于 `work/harness_failure_archive/BR-*` 与 `work/archive_pre_clean_20261225T0100Z/BR-01..04`。
- TI-02/TI-03/TI-06：修正 snapshot 字段、自引用序列化与 TI-06 探测 seq 选择，并新增 TI-06 额外 `get_event` 异常硬断言；旧输出归档于 `work/harness_failure_archive/TI-*`。
- FC-02：修正对 `events.reason` 列的错误 SQL 查询；旧输出归档于 `work/harness_failure_archive/FC-02_events_reason_column_20261225T010608Z`。
- 完整记录见 `evidence/FULL_27_HARNESS_CORRECTIONS_AND_DISCLOSURES.md`。

## 5. 敏感数据扫描与证据完整性

- **逐用例扫描**：27/27 `sensitive_scan.json` 均为 `ok=true`。FC-05 故意注入的哨兵仅存在于隔离的 FC-05 work SQLite 存储中，证据侧只保留标记 SHA-256/长度与计数，不视为暴露泄露。
- **全量证据扫描**：`evidence/SENSITIVE_DATA_SCAN_REPORT.json` 记录除 VG0 预置政策文档外的证据文件哨兵/令牌命中为 **0**；VG0 既有规则文档中对哨兵前缀字面量的提及单列为政策文本说明，不构成真实凭据。未发现真实凭据。
- **用例级清单**：27 个证据目录各自的 `EVIDENCE_SHA256SUMS.txt` 均通过 `verify_case_sums` 核对（无缺失、无未列文件、无不匹配）。
- **根级清单**：`evidence/EVIDENCE_SHA256SUMS.txt` 共 536 条（覆盖 28 份用例级清单，仅排除根清单自身），SHA-256 为 `674a00b927ebe3a66fe401210e5b14b241ccdc51b1399d8aaa6eba945c44c9db`；独立复核结果：536 条全部存在且哈希一致，无未列文件。
- **Git 完整性**：`evidence/GIT_INTEGRITY_PROOF_FINAL.json` 记录固定 commit、工作树 clean、文件数 844、树摘要与首批一致。

## 6. 未验证边界与后续步骤

以下事项仍保持未验证/未决，不在本次通过范围内：

- 云端 WORM、真实云端对象锁、多主机分布式 ACC；
- 真实主机断电、介质损坏与灾难恢复；
- AP-04 审计记录保留到期删除；
- AP-05 管理员同时修改 DB、对象与 Manifest 的共谋场景；
- D-15 五项待决语义；
- 敏感前缀规则元数据下的载荷扫描范围（沿用 VG-0 已有披露口径）；
- 本次未生成或推送新的审核仓库材料包，未执行远端提交。

后续建议：

1. 由独立 Reviewer 对本次报告、`FULL_27_EXECUTION_SUMMARY.json`、`FULL_27_HARNESS_CORRECTIONS_AND_DISCLOSURES.md`、`GIT_INTEGRITY_PROOF_FINAL.json` 及根级哈希清单进行复核。
2. 由 Owner 对 27 项执行结果（含已接受的 CF-02 FAIL）与 VG-2 保持 FAIL 的状态作最终验收决定。
3. 在生成并推送审核包前，按既有边界等待 Owner 明确指示。

## 7. 主要交付物

- 本报告：`C:\Users\Administrator\Doubao\chats\2026-12-22\new-chat\WP-06-02_FULL_27_EXECUTION_REPORT_20261225.md`
- 总汇总：`F:\DsBit-Validation\WP-06-02\evidence\FULL_27_EXECUTION_SUMMARY.json`
- 27 项追踪矩阵：`F:\DsBit-Validation\WP-06-02\evidence\FULL_27_TRACEABILITY_MATRIX.csv`
- 修正与披露汇总：`F:\DsBit-Validation\WP-06-02\evidence\FULL_27_HARNESS_CORRECTIONS_AND_DISCLOSURES.md`
- 回归摘要：`F:\DsBit-Validation\WP-06-02\evidence\REGRESSION_RESULTS\REGRESSION_SUMMARY.json`
- 敏感扫描总报告：`F:\DsBit-Validation\WP-06-02\evidence\SENSITIVE_DATA_SCAN_REPORT.json`
- Git 完整性证明：`F:\DsBit-Validation\WP-06-02\evidence\GIT_INTEGRITY_PROOF_FINAL.json`
- 根证据清单：`F:\DsBit-Validation\WP-06-02\evidence\EVIDENCE_SHA256SUMS.txt`