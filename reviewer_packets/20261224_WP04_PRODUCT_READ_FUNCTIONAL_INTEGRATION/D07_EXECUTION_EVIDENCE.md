# D07 执行证据

固定提交：`96ec641547880910ec3989c3f797d666291e0067`；本轮证据生成时间（UTC）：`2026-12-24T07:50:52.199134Z`；执行工作树：`C:\Users\Administrator\AppData\Local\Temp\wp04-verify-96ec641`（干净 detached worktree）。

## 证据目录与文件

| 文件/目录 | 内容 | 对应结果 |
|---|---|---|
| `runtime_evidence/WP04_TEST_TARGETED_OUTPUT.txt` | WP-04 定向测试 stdout/stderr | 11 passed，exit 0 |
| `runtime_evidence/WP04_TEST_WP02_TARGETED_OUTPUT.txt` | WP-02 定向回归日志 | 84 passed, 1 warning，exit 0 |
| `runtime_evidence/WP04_TEST_WP03_TARGETED_OUTPUT.txt` | WP-03 回归日志 | 1 passed，exit 0 |
| `runtime_evidence/WP04_TEST_PRODUCT_READ_ALL_OUTPUT.txt` | product.read 全部相关测试日志 | 323 passed, 9 warnings，exit 0 |
| `runtime_evidence/WP04_TEST_FULL_SUITE_OUTPUT.txt` | 完整测试套件日志 | 1115 passed, 1 failed（既有 pipeline.py CRLF）, 21 skipped, 2 xfailed, 9 warnings，exit 1 |
| `runtime_evidence/WP04_RUNNER_STDOUT_STDERR.txt` | WP-04 runner 直接执行输出 | exit 0，all_pass=True，8/8、15/15、6/6 |
| `runtime_evidence/wp04_runner_output/wp04_results.json` | 映射、业务、客户端、边界、只读、审计完整脱敏结果 | 原始 JSON 证据 |
| `runtime_evidence/wp04_runner_output/wp04_summary.txt` | runner 汇总 | all_pass=True |
| `runtime_evidence/wp04_runner_output/wp04_readonly_snapshot.json` | 读取前后三表全行快照、SHA-256、只读写探针 | rows_unchanged=true |
| `runtime_evidence/wp04_runner_output/wp04_business_audit.jsonl` | 主服务 12 条脱敏审计记录 | 字段白名单、无敏感值 |
| `runtime_evidence/wp04_runner_output/wp04_db_unavailable_audit.jsonl` | 认证失败与数据库不可用探针审计 | 探针计数/审计证据 |
| `runtime_evidence/wp04_runner_output/wp04_jwks_unavailable_audit.jsonl` | JWKS 不可用审计 | 空体 500 审计证据 |
| `runtime_evidence/wp04_runner_output/wp04_audit_failure_target/` | 审计写入失败注入目录（运行时创建；空目录，不纳入 Git 跟踪与 D08 清单） | 成功路径审计写入失败返回空体 500；为空目录，不生成 JSONL |

说明：runner 临时生成合成 RSA 密钥/JWT 与本地 JWKS 服务，不把私钥写入磁盘；运行结束清理子进程与临时服务；所有证据仅含合成标识与脱敏数据。文本证据在生成 D08 清单前统一为 LF 行尾，D08 记录最终文件字节哈希。

## 固定提交与 diff 证据

- `WP04_BASELINE_GIT_EVIDENCE.txt`：基线、提交、diff 名称/统计、干净验证工作树状态；同时记录原工作区既有脏项保持未提交；
- `WP04_CUMULATIVE_DIFF_27e7227_to_96ec641.patch`：基线到 WP-04 固定提交完整 diff；
- `WP04_CHANGED_FILES_SHA256.txt`：已提交文件 blob 与工作树副本 SHA-256；
- `source_snapshots/`：9 个提交文件按提交 blob 原样复制，便于独立审阅。

## 复核指引

1. 核对 `WP04_BASELINE_GIT_EVIDENCE.txt` 中 `wp04_commit` 与 D01/D06/D08 一致；
2. 核对 `runtime_evidence/wp04_runner_output/wp04_results.json` 的 `all_pass` 与各用例 `pass`；
3. 核对 `WP04_TEST_*_OUTPUT.txt` 的通过/失败/跳过/xfailed/warnings 统计；
4. 用 `sha256sum -c D08_SHA256SUMS.txt`（或等价工具）校验交付包完整性（D08 自身不在清单内）。
