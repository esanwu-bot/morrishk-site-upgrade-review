# WP-06-02 全量 27 项本地验证审核材料包

- 工作包：`WP-06-02` 独立审计存储本地隔离非生产环境验证
- 执行环境：`ENV-WP-06-02-LOCAL-01`（Windows 本地 PC `PC-20260409SKMJ`，`pc-20260409skmj\administrator`）
- 验证根目录：`F:\DsBit-Validation\WP-06-02`
- 独立恢复副本根目录：`H:\DsBit-Validation-Recovery\WP-06-02`
- Owner 操作窗口：`2026-12-25 08:30:00`–`2026-12-25 12:30:00`（UTC+8）
- 被验证源码固定提交：`a250c59662bf7880cd1c1b2444f0967557576a7a`（`src-a250c59`，WP-06-01 FIX2）
- 审核基线父提交：`bab467e07bf6457fefeacd06b664b932a7c38368`（VG-0 R1 文档勘误，分支 `review/20261225-wp-06-02-vg0-execution-r1`）
- 本次审核分支：`review/20261225-wp-06-02-full-27-execution`
- 授权记录：`documents/WP-06-02_OWNER_START_AUTHORIZATION_20261225.md`、`documents/WP-06-02_OWNER_CONTINUATION_AUTHORIZATION_20261225.md`
- 本次范围：执行 CR-01～06、CF-01～05、BR-01～04、TI-01～06、FC-01～06 及 VG-4 回归；未修改产品代码，未重跑 VG-0，未修改冻结基线，未重新签发实施授权。

## 1. 执行结论

**27 项验证用例全部执行完成：26 PASS、1 FAIL（CF-02，Owner 已接受）、0 NOT_RUN。**

27 项共 912 条断言，907 条通过；5 条失败均属 CF-02 的可用性计数断言。所有安全不变量断言通过，逐用例 `case_result.json` 的 `error` 均为 `null`。

| 关口 | 结论 | 说明 |
|---|---|---|
| VG-1 进程崩溃恢复 | **PASS** | CR-01～06 全部 PASS |
| VG-2 并发与 fencing | **FAIL** | CF-01/03/04/05 PASS；CF-02 FAIL（安全性通过、可用性 31/32 未达基准），Owner 明确接受 FAIL，未改写为 PASS |
| VG-3 备份恢复与篡改检测 | **PASS** | BR-01～04、TI-01～06 全部 PASS；TI 侧观测按披露项单列 |
| VG-4 fail-closed 与回归收尾 | **PASS_WITH_DISCLOSURE** | FC-01～06 全部 PASS；5 个 ACC 测试文件 85 passed；全量套件仅既有 CRLF 快照失败且 LF blob 归因单项通过；源码树未变 |

> 当前为执行方提交的审核材料；独立 Reviewer 复核意见与 Owner 最终验收仍待完成。

### CF-02 失败断言（保留 FAIL）

10/15 断言通过；5 条失败：

| 断言 | 期望 | 实际 |
|---|---|---|
| `workers.completed_pairs_total` | 32 | 31 |
| `workers.failed_pairs_total` | 0 | 1 |
| `report.high_water_mark` | 64 | 62 |
| `report.event_count` | 64 | 62 |
| `report.closure_count` | 32 | 31 |

## 2. 逐用例结果

| 用例 | 结果 | 断言 | 用例 | 结果 | 断言 |
|---|---|---|---|---|---|
| CR-01 | PASS | 24/24 | TI-01 | PASS | 18/18 |
| CR-02 | PASS | 20/20 | TI-02 | PASS | 21/21 |
| CR-03 | PASS | 22/22 | TI-03 | PASS | 102/102 |
| CR-04 | PASS | 18/18 | TI-04 | PASS | 20/20 |
| CR-05 | PASS | 20/20 | TI-05 | PASS | 10/10 |
| CR-06 | PASS | 16/16 | TI-06 | PASS | 32/32 |
| CF-01 | PASS | 25/25 | FC-01 | PASS | 167/167 |
| CF-02 | **FAIL** | 10/15 | FC-02 | PASS | 59/59 |
| CF-03 | PASS | 27/27 | FC-03 | PASS | 24/24 |
| CF-04 | PASS | 23/23 | FC-04 | PASS | 102/102 |
| CF-05 | PASS | 24/24 | FC-05 | PASS | 30/30 |
| BR-01 | PASS | 21/21 | FC-06 | PASS | 25/25 |
| BR-02 | PASS | 19/19 | — | — | — |
| BR-03 | PASS | 13/13 | — | — | — |
| BR-04 | PASS | 15/15 | — | — | — |

完整说明见 `VERIFICATION_REPORT.md` 与 `evidence/FULL_27_EXECUTION_SUMMARY.json`。

## 3. 关键披露

- **CF-02**：安全性不变量通过，可用性 31/32 未达基准；Owner 已接受 FAIL，VG-2 保持 FAIL，不得按普通 PASS 表述。
- **TI 观测**：`TI-02c` 删除整行后 `get_event(2)=None`、`list_events()` 返回剩余 5 条；`TI-04a/04b` 受影响的闭合事件读取抛错，但未受影响的 PRE 侧 `get_event(1)` 仍可读；`TI-05a` 篡改 `head_hash` 后新 `append_pre` 仍可写 seq7 但 `read_verify.ok=False`；`TI-06` 四个样本首次在线 `product.read` 返回 200 并写入新事件，直接 `get_event(被篡改 seq)` 均抛 `AuditIntegrityError`，强制 PRE 失败包装返回空体 500，零哨兵泄露。
- **FC-05**：`event_json_tamper` 与 `object_deleted` 均满足 `read_verify.ok=False`、`get_event(1)` 抛 `AuditIntegrityError`、`list_events()` 抛错、零哨兵暴露；行为观测为全新合法 `product.read` 请求返回 200 并写入 seq7 PRE + seq8 TERMINAL，新请求后 `read_verify` 仍 False、`get_event(1)` 仍抛错。该结论已写入 `fc05_*_conclusion.json`：本版本提供离线/校验时检出与读取拒绝保护，在线新请求不因历史篡改自动阻断。
- **Harness 修正**：修正仅涉及 `harness/`，未改 `src-a250c59`；修正前失败输出保留在 `supplementary/failure_archive/`，明细见 `FULL_27_HARNESS_CORRECTIONS_AND_DISCLOSURES.md`。
- **回归**：5 个 ACC 测试文件 85 passed；全量套件 1 failed, 1169 passed, 21 skipped, 2 xfailed，唯一失败为既有 CRLF 快照测试；`git cat-file blob` 取 LF blob 写入导出树后单项 1 passed；源码树 HEAD 未变且 clean。
- **未验证边界**：云端 WORM、真实对象锁、多主机分布式 ACC、真实主机断电/介质损坏、AP-04 到期删除、AP-05 管理员共谋篡改、D-15 五项待议语义均未验证/未决。

## 4. 材料包内容

| 路径 | 内容 |
|---|---|
| `VERIFICATION_REPORT.md` | 全量 27 项执行总报告（与执行方报告字节一致） |
| `TRACEABILITY_MATRIX.csv` | 27 项追踪矩阵 |
| `FULL_27_EXECUTION_SUMMARY.json` | 27 项总汇总，含逐用例断言、扫描、清单核对、关口与 Git 证明 |
| `FULL_27_HARNESS_CORRECTIONS_AND_DISCLOSURES.md` | Harness 修正历史与披露汇总 |
| `GIT_INTEGRITY_PROOF.json` | 验证结束时源码树 commit/clean/树摘要证明（与首批一致） |
| `ENVIRONMENT_INFO.json` | VG-0 环境信息快照 |
| `SENSITIVE_DATA_SCAN_REPORT.json` | 全证据包敏感扫描报告（除 VG0 政策文档字面说明外哨兵/令牌 0 命中） |
| `evidence/` | 完整证据根：VG0、27 用例、回归结果、各层清单与总汇总；根 `EVIDENCE_SHA256SUMS.txt` 共 536 条（含 28 份用例级清单，仅排除根清单自身） |
| `REGRESSION_RESULTS/` | 回归原始输出与 `REGRESSION_SUMMARY.json`（与 `evidence/REGRESSION_RESULTS/` 字节一致） |
| `documents/` | 工单、授权、Owner 决策、VG-0 清单/勘误、首批报告等 11 份文档 |
| `harness/` | 本轮全部 harness 脚本与配置（含 `wp06_*.py`、VG-0 脚本与汇总脚本） |
| `supplementary/failure_archive/` | Harness 修正前失败运行归档（148 + 86 个文件，另行由包级清单覆盖，不并入正式 evidence 根清单） |
| `.gitattributes` | 本包强制 `-text`，防止 Git 换行规范化破坏证据哈希 |
| `SHA256SUMS.txt` | 包级清单，覆盖本包除自身外全部文件，按相对路径 ASCII 排序 |

说明：正式证据根清单 `evidence/EVIDENCE_SHA256SUMS.txt` 为 536 条，SHA-256 为 `674a00b927ebe3a66fe401210e5b14b241ccdc51b1399d8aaa6eba945c44c9db`。执行环境本地路径（如 `F:\...`、`H:\...`）出现在证据中是对执行环境的记录，不要求复核方本机存在这些路径。临时 `work/` 数据库、Python 缓存和 LF 归因临时导出树未纳入材料包；`supplementary/failure_archive/` 为保留失败历史单独附加。

## 5. 校验方法

在材料包根目录执行：

```bash
sha256sum -c SHA256SUMS.txt
```

`evidence/` 下可进一步执行：

```bash
cd evidence
sha256sum -c EVIDENCE_SHA256SUMS.txt
```

用例级清单位于 `evidence/<CASE_ID>/EVIDENCE_SHA256SUMS.txt`。所有清单均为 UTF-8/LF、正斜杠相对路径、原始字节 SHA-256；包级清单不包含自身。

## 6. Reviewer 重点复核项

1. 核对本提交相对父提交 `bab467e07bf6457fefeacd06b664b932a7c38368` 仅新增 `reviewer_packets/20261225_WP-06-02_FULL_27_EXECUTION/`，未修改父提交文件、工作流计划文件或源码。
2. 核对 `evidence/EVIDENCE_SHA256SUMS.txt`（536 条）与包级 `SHA256SUMS.txt`；确认 27 个用例 `case_result.json` 状态分布为 26 PASS / 1 FAIL（CF-02）、无 `NOT_RUN`，且 CF-02 保持 FAIL。
3. 核对 CF-02 的 5 条可用性失败断言与 Owner 继续授权记录，确认 VG-2 仍为 FAIL。
4. 核对 `FULL_27_HARNESS_CORRECTIONS_AND_DISCLOSURES.md` 及 `supplementary/failure_archive/` 中失败历史，确认修正仅涉及 harness 且未覆盖原始失败证据。
5. 抽查 TI-02c、TI-04a/04b、TI-05a、TI-06、FC-05 的观测与披露，确认硬断言与行为观测分别记录。
6. 核对 `REGRESSION_RESULTS/FULL_SUITE.txt`、`ACC_5_FILES.txt`、`CRLF_ATTRIBUTION_LF_BLOB.txt` 及 `GIT_INTEGRITY_PROOF.json`，确认无新增非基线失败且源码树摘要与首批一致。
7. 说明：提交方已完成包内哈希生成与本地复核，但未代替 Reviewer 在独立环境逐字节复算；独立复核范围与结论由 Reviewer 自定。