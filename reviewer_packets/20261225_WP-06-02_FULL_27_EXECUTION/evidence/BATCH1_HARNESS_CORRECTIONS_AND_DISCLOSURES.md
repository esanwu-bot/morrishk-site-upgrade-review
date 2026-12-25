# WP-06-02 首批 CR/CF Harness 修正与披露记录（2026-12-25）

本记录如实列明首批执行过程中对验证 harness 自身的修正、失败测试现象与披露，不替代任何用例的 `case_result.json`。

## 1. 未修改产品代码

- 被验证源码树：`F:\DsBit-Validation\WP-06-02\src-a250c59`，HEAD `a250c59662bf7880cd1c1b2444f0967557576a7a`。
- 执行结束时 `git status --porcelain=v1` 为空，见 `GIT_INTEGRITY_PROOF_BATCH1.json`。
- 全部故障注入均通过独立工作目录中的 harness 运行时包装或独立进程实现，未修改产品代码、测试断言或源码树文件。

## 2. Harness 自身问题与修正历史

1. **CR-03**
   - 首次运行在检查 `manifest_body` 时因 `db_snapshot` 未导出该列触发 harness `KeyError: 'manifest_body'`（产品断言此前均通过），用例记为 FAIL。
   - 修正：在 CR-03 中单独 SQL 查询 `pending_manifest.manifest_body` 再比对。
   - 第二次重跑在清理上轮 work 目录时因只读 Manifest 对象触发 `PermissionError`（harness 清理逻辑），未进入用例；
   - 修正：`CaseRecorder` 清理只读文件时先 `chmod` 再删除；随后重跑通过（22/22）。

2. **CR-04**
   - 首次运行检查 `pending_manifest` 时误取全部历史行（包含基线 commit_seq 1/2 的 `VERIFIED` 行），断言失败。
   - 修正：按 `commit_seq=3` 过滤当次 `PENDING` 行；随后重跑通过（18/18）。

3. **CR-05**
   - 首次运行将 `read_verify().dangling_pre` 元组与列表直接比较导致断言失败（产品状态本身正确）。
   - 修正：断言前转换为列表；随后重跑通过（20/20）。

4. **CF-01**
   - 首次运行断言“15 个落败者全部各写一条 `CONFLICT` 事件”，与实际实现的两条路径不符：并发通过预检者进入 T0 唯一主键冲突时直接抛 `ClosureConflictError` 且不写 `CONFLICT` 行；工单 §2.2 与 CF-01 第 282 行已明确要求分别统计两类。
   - 修正：分别统计带 `conflict_seq` 的预检型与 `conflict_seq is None` 的 T0 直接型，并只对预检型 `CONFLICT` 事件交叉核验字段；随后重跑通过（25/25），实测 7 个预检型 + 8 个 T0 直接型共 15 个落败者，7 条 `CONFLICT`。

5. **CF-05**
   - 首次运行断言并发 4 线程中应有 3 个落败者，但实际 4 线程配置为 2 个相同 key（1 新写 + 1 重放）+ 2 个不同 key 落败提案，落败者应为 2 个（两个不同 key 均为 T0 直接型）。该问题属于 harness 断言/任务设计错误，非产品失败。
   - 修正：断言 2 个成功（1 个 `reused=False`、1 个 `reused=True` 且同 seq）与 2 个 `ClosureConflictError`，并按两类路径统计落败者；随后重跑通过（24/24）。

## 3. 关于失败历史保留的披露

- CR-03、CR-04、CR-05、CF-01、CF-05 的上述 harness 修正前失败输出只在执行控制台/会话轨迹中可见；当时 `CaseRecorder` 复用固定证据目录，重跑覆盖了前一次的 `case_result.json` 和日志，未在每次重跑前归档独立历史快照。
- 因此本批证据目录中**不存在**上述 harness 失败运行的独立原始证据包；本文件与主报告作为披露记录。该缺口属于执行方证据归档缺陷，不得表述为“从未出现失败运行”。
- 上述失败均定位为 harness 断言/清理/字段选择问题，不涉及产品代码缺陷或安全不变量失败。CF-02 的 FAIL 是产品在本次并发可用性基准下的真实运行结果，未被覆盖或改写。

## 4. 敏感扫描补充披露

- 运行期间 `CaseRecorder.scan_objects_and_db()` 最初只扫描 `work/<CASE>/objects` 与 SQLite `events.event_json`。
- 运行结束后新增 `harness/rescan_evidence.py`，不重跑用例、不改动 SQLite 或对象文件，仅对各用例保留的证据目录全部报告/日志/异常 JSON、对象目录、`events.event_json` 及捕获 stdout/stderr 重新扫描，结果均为 `canary_hits=0, token_hits=0, ok=true`；各用例 `EVIDENCE_SHA256SUMS.txt` 随之重算。
- 该补充扫描是执行后对既有证据的扫描，不等同于运行时的第一次扫描范围；已如实保留两份扫描范围差异说明。

## 5. 证据完整性的执行方视角限制

- 执行方已逐用例重算 `EVIDENCE_SHA256SUMS.txt` 中每个文件的 SHA-256 并与清单比对，11 个用例清单均匹配。
- 该核验由执行方脚本完成，**不构成 Reviewer 独立逐字节复核**；Reviewer 独立复核仍须另行完成。
- 本批未启动 BR-01～BR-04、TI-01～TI-06、FC-01～FC-06，相关目录仍为 `NOT_RUN` 骨架；不得将本批结果外推至未执行批次。