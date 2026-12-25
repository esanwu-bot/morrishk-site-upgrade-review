# WP-06-02 首批 CR/CF 执行报告（2026-12-25）

## 结论

- **授权窗口**：`2026-12-25 08:30:00–12:30:00（UTC+8）`；本批次实际执行区间约 `08:34–08:42（UTC+8）`。
- **固定提交**：`a250c59662bf7880cd1c1b2444f0967557576a7a`（`src-a250c59`，未修改产品代码）。
- **本批范围**：`CR-01`～`CR-06`、`CF-01`～`CF-05`，共 11 项。
- **执行结果**：**10 项 PASS，1 项 FAIL（CF-02）**。
- **关口判定**：
  - `VG-1`（进程崩溃恢复）：**PASS**（CR-01～CR-06 全部 PASS）。
  - `VG-2`（并发与 fencing）：**FAIL**（CF-01/03/04/05 PASS；CF-02 的安全不变量通过，但并发可用性基准 31/32 未达 32/32，按工单要求总判定 FAIL，不得改写为整体 PASS）。
- **未执行**：`BR-01`～`BR-04`、`TI-01`～`TI-06`、`FC-01`～`FC-06` 共 16 项仍为 `NOT_RUN`；本窗口未启动，等待 Owner 后续授权。

## 逐用例结果

| 用例 | 结果 | 断言 | 证据 |
| --- | --- | --- | --- |
| CR-01 | PASS | 24/24 | `evidence/CR-01/case_result.json` |
| CR-02 | PASS | 20/20 | `evidence/CR-02/case_result.json` |
| CR-03 | PASS | 22/22 | `evidence/CR-03/case_result.json` |
| CR-04 | PASS | 18/18 | `evidence/CR-04/case_result.json` |
| CR-05 | PASS | 20/20 | `evidence/CR-05/case_result.json` |
| CR-06 | PASS | 16/16 | `evidence/CR-06/case_result.json` |
| CF-01 | PASS | 25/25 | `evidence/CF-01/case_result.json` |
| CF-02 | **FAIL** | 10/15 | `evidence/CF-02/case_result.json`、`evidence/CF-02/cf02_retry_summary.json` |
| CF-03 | PASS | 27/27 | `evidence/CF-03/case_result.json` |
| CF-04 | PASS | 23/23 | `evidence/CF-04/case_result.json` |
| CF-05 | PASS | 24/24 | `evidence/CF-05/case_result.json` |

## 关键实测结果

### CR-01～CR-06（VG-1）

- **CR-01**：强杀后 `open_intent` 为 `OPEN`、`seq=3`、`events` 无 seq3、`PRAGMA integrity_check=ok`；新 coordinator 提交被 `RecoveryRequiredError` 阻断；`recover_pending()` 写入 `CONTROL_ABORT`（seq3，`reason=recovered_open_intent`）；后续写入 seq4/5，最终 `read_verify().ok=true`，`control_abort_count=1`，无序列洞。
- **CR-02**：强杀后 `events` 无 seq3，但对象目录存在真实写入的孤儿对象；恢复写入 `CONTROL_ABORT`，不删除/覆盖孤儿对象，前后 SHA-256 一致，payload 含 `original_object_key`；后续写入 seq4/5，最终 `ok=true`。
- **CR-03**：强杀后 `pending_manifest` 为 `PENDING`、`open_intent` 为 `COMMITTED_MANIFEST_PENDING`、Manifest 对象未写入；恢复后对象物化、状态 `VERIFIED`；闭合前阶段报告 `ok=false` 且 `dangling_pre=[1]`、三类完整性错误为空；补配对 `TERMINAL` 后 `ok=true`、`dangling_pre=[]`。
- **CR-04**：强杀后 Manifest 对象已存在且 SHA 与 `pending_manifest.manifest_sha256` 一致，`head_hash` 仍旧；新进程 `recover_pending()` 走同哈希幂等确认，不抛 `ObjectConflictError`，状态转 `VERIFIED`、`head_hash` 更新；第二次 `recover_pending()` 返回空且状态不变；最终 `ok=true`。
- **CR-05**：`request_lease_seconds=60` 的未闭合 PRE 在强杀后 `dangling_pre=[5]`；`now=lease_expires_at-1` 时 `recover_stale_pres()` 返回空；`now=lease_expires_at+1` 时生成恰好 1 个 `RECOVERY_CLOSURE`（`terminal_status=INTERRUPTED`、`closure_type=RECOVERY_CLOSURE`、`reason=pre_lease_expired`、`closure_source=lease_expired`）；重复调用返回空；迟到 `append_terminal` 抛 `ClosureConflictError`，原闭合仅 1 行；最终 `ok=true`。
- **CR-06**：worker 提交固定 key PRE 后强杀；新进程重放相同 key+相同内容返回原 seq1 且 `reused=true`，events 与对象清单不增；随后闭合终态；相同 key 改 `correlation_id` 调 `append_pre` 抛 `IdempotencyConflictError`，未新增事件；最终高水位 2、`ok=true`。

### CF-01～CF-05（VG-2）

- **CF-01**：16 线程提交 64 对共 128 事件，seq 连续 `1..128`；目标 PRE 为 seq129；16 个不同闭合提案并发产生 1 个 winner、15 个落败者，其中 **7 个预检型（带 `conflict_seq`，对应 7 条 `CONFLICT`） + 8 个 T0 直接型（`conflict_seq=null`）**；8 个同键重放全部 `reused=true` 且返回 winner 同 seq；`closures` 中目标 PRE 恰 1 行；最终共 137 事件、`high_water_mark=event_count=137`、`ok=true`。
- **CF-02（FAIL）**：
  - 4 个独立 OS 子进程、同 `leader_id=SYNTH-SHARED-LEADER`、每进程 8 对，共 249 条尝试日志，其中 `RecoveryRequiredError` 重试 186 次、1 次重试耗尽、0 个其他异常。
  - worker-2 的 `SYNTH-WP06-CF02-w2-r06`（PRE）在 20 次重试后耗尽，导致该对未完成；最终统计 **31/32 对完成**（62 事件、31 个闭合、`open_intent=0`、未验证 `pending_manifest=0`、序列连续无洞、`dangling_pre=[]`、`read_verify().ok=true`）。
  - **安全性硬标准通过，但规划基准要求的 32/32 全部完成未达**；按工单 CF-02 第 301 行，总判定为 `FAIL`（可用性指标未达规划基准），单列为并发可用性限制。本结果仅覆盖单机多进程共享同一 SQLite 文件，不代表多主机分布式 ACC。
  - 未通过改库、修改产品代码或私自调用 `recover_pending()` 清理他人 intent 来掩盖该失败。
- **CF-03**：L1 提交基线后 `leader_id=SYNTH-L1`、token=1；L2 在 L1 未过期时 `acquire_leadership()` 与 `append_pre()` 均抛 `NotLeaderError`；`t_expire` 后 L2 接管，token=2；L2 提交未闭合 PRE 后，L1 依次调用 `append_pre`、`append_terminal`、`acquire_leadership()`（均不传 `now`）全部抛 `NotLeaderError`，调用前后 events/objects/open_intent 无变化、lease 仍有效；L2 闭合后最终 `ok=true`。
- **CF-04**：T0 后 `open_intent.fencing_token=F1=1`；同 `leader_id` 在租约过期后接管使 `acc_state.fencing_token=F2=2`；释放 worker 后其 T1 `append_pre` 抛 `NotLeaderError`，消息含 `fencing epoch`；T1 回滚无事件行、无 `pending_manifest`、旧 `open_intent` 仍 `OPEN`；当前 leader `recover_pending()` 写 `CONTROL_ABORT`（seq1），后续 seq2/3 正常闭合，最终 `ok=true`。
- **CF-05**：同 key+同参数重放返回 T_win 原 seq 且 `reused=true`，不新增事件；异 key+异 outcome 抛 `ClosureConflictError`，其 `conflict_seq` 指向的 `CONFLICT` 事件顶层 `original_pre_seq=seq_pre`、含 `existing_closure`、`rejected_event_type=TERMINAL`，而 `_record.original_pre_seq is None`；第 2 个 PRE 的 4 线程竞争中有 2 个同 key 成功（1 新写 + 1 重放同 seq）与 2 个落败（均为 T0 直接型），`closures` 对两个 PRE 各 1 行；最终 `ok=true`。

## 证据完整性与验收边界

- **逐用例证据清单**：11 个用例的 `EVIDENCE_SHA256SUMS.txt` 已由执行方按原始字节重新计算并与现存文件逐项比对，全部匹配（11/11 清单）。
- **敏感扫描**：11 个用例 `sensitive_scan.json` 均为 `ok=true`、`canary_hits=0`、`token_hits=0`；扫描范围覆盖对象目录、SQLite `events.event_json`、证据目录报告/日志/异常文件及捕获 stdout/stderr。
- **进程登记**：CR-01～CR-06、CF-02（4 个子进程）、CF-04 均在各自 `process_registry.json` 中登记 PID、可执行路径、父 PID 与启动时间；强制终止仅对已登记的本用例 worker PID 执行。
- **源码完整性**：`git rev-parse HEAD` 为 `a250c59662bf7880cd1c1b2444f0967557576a7a`，`git status --porcelain=v1` 为空；详见 `evidence/GIT_INTEGRITY_PROOF_BATCH1.json`。
- **证据根清单**：`F:\DsBit-Validation\WP-06-02\evidence\EVIDENCE_SHA256SUMS.txt` 已重建，当前 SHA-256：`01b199377ef214773acc40273184ce9287ca5b875c4c592efff7d174ac9fb14b`。
- **披露限制**：
  1. CF-02 的 FAIL 为真实执行结果；其安全不变量通过不等于用例整体 PASS。
  2. 执行过程中修正过 harness 断言/清理/字段选择问题（CR-03、CR-04、CR-05、CF-01、CF-05），修正前失败运行未单独归档，已在 `evidence/BATCH1_HARNESS_CORRECTIONS_AND_DISCLOSURES.md` 如实记录。
  3. 运行后对既有证据补做了覆盖报告/日志的敏感扫描并重算用例清单；详见同一披露文件。
  4. 上述哈希核验与判定均为执行方视角，不构成 Reviewer 独立逐字节复核，也不构成 Owner 对后续批次的启动授权。
  5. 本批未覆盖云端 WORM、多主机分布式 ACC、真实主机断电/介质损坏等后续独立规划方向。

## 待 Owner 决定

1. 是否接受 CF-02 作为“安全性通过、可用性（31/32）未达基准”的 FAIL 结果，或以独立工单安排重试/修复评估；本批未修改产品代码。
2. 是否另行授权启动后续批次 `BR-01`～`BR-04`、`TI-01`～`TI-06`、`FC-01`～`FC-06`；在 Owner 明确授权前，这些用例保持 `NOT_RUN`。