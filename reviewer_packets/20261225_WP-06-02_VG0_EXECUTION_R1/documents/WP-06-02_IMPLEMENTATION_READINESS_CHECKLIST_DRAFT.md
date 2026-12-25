# WP-06-02 实施准备清单（草案，待 Owner 审阅；未授权执行）

## 0. 文档控制与治理状态

| 项目 | 值 |
| --- | --- |
| 清单编号（拟） | `WP-06-02-IMPLEMENTATION-READINESS-01` |
| 所属工作包 | `WP-06-02` 独立审计存储本地隔离非生产环境验证（方案 A） |
| 依据工单 | `WO-WP-06-02-LOCAL-ENV-VALIDATION-01`，固定审核提交 `3361198e42c150377f04cfb6ca3b755a0e545b02`，正文 SHA-256 `c1610aecd8e1391b8d0bcd0442ffb28ab50d53d6ec26d1e766378defd8714e27` |
| 工单交付接受状态 | `OWNER_ACCEPTED`（仅规划文档交付；不等同于 `APPROVED`） |
| 本清单状态 | `PREPARATION_CHECKLIST_DRAFT`（仅整理准备事项与待决定字段；**不构成实施授权，不触发任何环境操作**） |
| 被验证产品基线（冻结） | 固定提交 `a250c59662bf7880cd1c1b2444f0967557576a7a`（WP-06-01 FIX2）；历史链 `96ec641547880910ec3989c3f797d666291e0067` → `5ab983dfb9d153bb4a95b7c2914eaf0db3a015ce` → `24a43cbd71946e6622e2267a61df5857f737a2f5` → `a250c59662bf7880cd1c1b2444f0967557576a7a` |
| 产品代码变更权限 | `NONE`（验证脚本与被测源码物理隔离；不改、不 amend、不 rebase 任何冻结提交） |
| `OWNER_IMPLEMENTATION_AUTHORIZATION` | `NOT_GRANTED` |
| `LAB_ENVIRONMENT` | `NOT_ASSIGNED` |
| `OPERATION_WINDOW` | `NOT_AUTHORIZED` |
| 编制日期 | 2026-12-24（UTC+8） |

> 本清单仅作为 Owner 决定是否签发实施授权前的准备与核对输入，**不代填任何 Owner-only 字段**，也不预先执行任何环境创建、进程终止、数据库操作、测试运行或凭据签发动作。

---

## 1. 待 Owner 决定 / 指派的字段（当前均未赋值或待决）

| 编号 | 待决定字段 / 事项 | 当前登记 | 说明（不代填候选值） |
| --- | --- | --- | --- |
| `OD-1` | 是否签发 WP-06-02 实施授权（`OWNER_IMPLEMENTATION_AUTHORIZATION`） | `NOT_GRANTED` | 接受规划文档交付不等于实施授权；须 Owner 单独决定 |
| `OD-2` | 正式环境标识（`LAB_ENVIRONMENT`）与可写入的隔离根目录 `<VERIFY_ROOT>` | `NOT_ASSIGNED` | 由 Owner 正式指定；不复用既有工单环境编号，本清单不提供候选标识或路径 |
| `OD-3` | 正式操作时间窗口（`OPERATION_WINDOW`，起止时间与时区） | `NOT_AUTHORIZED` | 由 Owner 正式指定 |
| `OD-4` | 验证规模参数是否按已接受规划工单基准执行：`CF-01` 16 线程/64 对、`CF-02` 4 进程/32 对/最多 20 次退避重试、`FC-03` 20 次连续不可用请求 | 待 Owner 确认 | 默认直接引用已接受规划工单（固定提交 `3361198e42c150377f04cfb6ca3b755a0e545b02`）的基准值；如希望调整，须先形成书面规划变更记录（原值、新值、影响用例及验收影响），经 Owner 确认并完成必要的 Reviewer 复核后，方可将变更后版本作为执行依据。不得仅通过填写实施授权书隐式覆盖已接受工单 |
| `OD-5` | `CF-02` 可用性判据（基准：有界重试后 32/32 对全部完成）与 `FC-05` 新写入行为按观测项披露的口径 | 待 Owner 确认 | 默认按已接受规划工单口径执行（安全硬断言与可用性指标/观测分栏判定）；如希望调整判据或观测口径，同样须先形成书面规划变更记录、经 Owner 确认并完成必要的 Reviewer 复核后再作为执行依据，不得仅通过实施授权书隐式覆盖已接受工单 |
| `OD-6` | 备份/恢复与异常中止办法的确认 | 待 Owner 确认 | 清单 §2.F 给出准备要求，实施前须经 Owner 认可 |
| `OD-7` | 验证证据包/交付物的保存范围、保留期限及是否另行授权送审 Reviewer | 待决定 | 本清单及后续证据不自动获得推送授权；推送位置与分支须另获用户指令 |
| `OD-8` | 实施期间出现产品缺陷时是否另立修复工单 | 尚未发生 | 如有，须 Owner 另行决定；不得在验证期间修改产品代码 |

固定不随授权变化的保留项：AP-04 `OPEN / EVIDENCE_MISSING`、AP-05 `OPEN / PENDING_OWNER_DECISION`、D-15 `PENDING_OWNER_DECISION`；云端 WORM、多主机分布式 ACC、跨机网络分区、真实主机断电不在本阶段范围。

---

## 2. 实施前准备与检查项

状态列在获得实施授权前统一为 `未开始（待授权）`；下列“完成判据”用于授权后核对及 `VG-0` 准入。

### A. 授权、边界与基线核对

| 编号 | 准备 / 检查项 | 完成判据（可核验） | 当前状态 |
| --- | --- | --- | --- |
| `A-1` | 核对实施授权书已由 Owner 签发，授权内容覆盖范围、环境标识、根目录与操作窗口 | 授权书存在且 `OWNER_IMPLEMENTATION_AUTHORIZATION`、`LAB_ENVIRONMENT`、`OPERATION_WINDOW` 均已由 Owner 正式赋值；任一为空或与执行环境不符即 `BLOCKED` | 未开始（待授权） |
| `A-2` | 核对被验证基线提交存在且未被修改 | `git rev-parse a250c59662bf7880cd1c1b2444f0967557576a7a` 一致；历史链 `96ec641`→`5ab983d`→`24a43cb`→`a250c59` 提交身份与文件字节不变；`a250c59` 工作树干净 | 未开始（待授权） |
| `A-3` | 确认不触碰既有工作树：主仓库 `E:\workspace\icpdf-extractor`（含其未提交文件）与实现 worktree `...\Temp\wp-06-01-impl-20261224` | 准备与执行过程不对上述位置写入、切换、清理或新增提交；不向 Codeup 或任何分支推送产品代码 | 未开始（待授权） |
| `A-4` | 确认 `VG-0` 准入条款全部纳入本次执行记录 | 准入项全部为 `True` 方可启动；任一失败则记录 `BLOCKED` 并停止 | 未开始（待授权） |

### B. 被测源码隔离与验证脚本位置

| 编号 | 准备 / 检查项 | 完成判据（可核验） | 当前状态 |
| --- | --- | --- | --- |
| `B-1` | 在 `<VERIFY_ROOT>` 下建立被测源码只读副本，二选一并记录方式：`git worktree add --detach <VERIFY_ROOT>/src-a250c59 a250c59...`，或 `git archive a250c59...` 导出源码 | 方式已记录；被测源码位于 `<VERIFY_ROOT>/src-a250c59`；若用 detached worktree 则支持 `git status --porcelain` 为空 | 未开始（待授权） |
| `B-2` | 核对被测源码树与 `a250c59` 一致（验证前/验证后各一次） | 文件 SHA-256 / Git blob 与 `a250c59` 一致，`GIT_INTEGRITY_PROOF.txt` 留存前后对照；无差异 | 未开始（待授权） |
| `B-3` | 将验证驱动脚本、worker、测试配置全部放在 `<VERIFY_ROOT>/harness/`（被测源码目录之外） | `harness/` 与 `src-a250c59` 物理分离；运行通过 `PYTHONPATH` 引用被测源码（含 `src` 子目录），运行目录不在被测源码树内 | 未开始（待授权） |
| `B-4` | 故障注入与 hook 方式确认 | 仅使用 worker 进程内运行时包装（如包装 `object_store.put_if_absent`、`coordinator._materialize_and_confirm` 或方法代理），不编辑 `acc.py` 字节；每个用例记录 `fault_injection_hook` 注入点 | 未开始（待授权） |
| `B-5` | 确认不在 WP-06-01 分支新增提交，不推送任何代码 | 执行日志与 git 状态可证明未新增提交/未推送 | 未开始（待授权） |

### C. 环境技术前提核对

| 编号 | 准备 / 检查项 | 完成判据（可核验） | 当前状态 |
| --- | --- | --- | --- |
| `C-1` | 登记环境信息 | 记录 OS build、Python 版本、SQLite 版本、git 版本、`core.autocrlf` 配置、CPU/磁盘与文件系统类型（NTFS），写入 `ENVIRONMENT_INFO.json` | 未开始（待授权） |
| `C-2` | 确认进程级故障注入能力 | 本地 Windows 环境支持 `taskkill /F` 与子进程 PID 记录；仅在实际执行阶段使用（准备阶段不杀任何进程） | 未开始（待授权） |
| `C-3` | 确认网络边界 | 默认纯进程内调用；如确需 socket 仅绑定 `127.0.0.1` 随机高端口并设置 `NO_PROXY=127.0.0.1,localhost`，禁止外网出站 | 未开始（待授权） |
| `C-4` | 确认无外部服务/真实库依赖 | 使用进程内 stub `ProductReadRepository` 与合成 `TokenVerifier`；不连接真实 PostgreSQL 或任何外部服务 | 未开始（待授权） |
| `C-5` | 确认隔离根目录磁盘空间与可写性（仅授权后操作） | `<VERIFY_ROOT>` 有足够空间容纳多份克隆 SQLite、对象目录快照与证据包；操作限于该根目录内 | 未开始（待授权） |

### D. 合成数据、凭据与脱敏准备

| 编号 | 准备 / 检查项 | 完成判据（可核验） | 当前状态 |
| --- | --- | --- | --- |
| `D-1` | 准备合成业务标识 | 业务 `document_id` 使用 `SYNTH-WP06-<case_id>-<seq>`；调用方使用 `synth-caller-<n>`；不使用真实业务数据 | 未开始（待授权） |
| `D-2` | 准备合成 token 与临时密钥 | token 统一含 `SYNTH_TOKEN_NEVER_REAL_` 前缀；测试签名密钥在内存中随机生成、不落持久配置、用后销毁；不签发或读取真实凭据 | 未开始（待授权） |
| `D-3` | 分离合法载荷与哨兵 | 正常写入 ACC 的载荷只用 `SYNTH-WP06-` 合成值；`CANARY_SECRET_<case_id>` 仅放入 repository 内部异常消息、底层异常文本、篡改注入非法值三类禁止泄露上下文 | 未开始（待授权） |
| `D-4` | 准备全量脱敏/泄露扫描 | 扫描 `event_json`、对象原始字节、`VerifyReport`、异常字符串与 HTTP 非成功响应体：`CANARY_SECRET_`、`SYNTH_TOKEN_NEVER_REAL_` 命中次数为 0；`request_parameter_names` 恒为 `["document_id"]` | 未开始（待授权） |

### E. 验证用例与断言覆盖准备（严格按已接受的 27 项）

| 编号 | 准备 / 检查项 | 完成判据（可核验） | 当前状态 |
| --- | --- | --- | --- |
| `E-1` | 用例清单与域覆盖核对 | 27 个主用例齐全：`CR-01`~`CR-06`（6）、`CF-01`~`CF-05`（5）、`BR-01`~`BR-04`（4）、`TI-01`~`TI-06`（6）、`FC-01`~`FC-06`（6）；不增删、不改变验收标准 | 未开始（待授权） |
| `E-2` | `TI-03` 参数化子用例矩阵核对 | 共 13 个 `_record` 键、14 个逻辑子用例：`seq` 特殊子用例 1 个 + 其余 11 个普通单列子用例 + `commit_seq` 子情形 A/B 2 个；每项独立硬断言，覆盖 `object_sha256` 独立子用例 | 未开始（待授权） |
| `E-3` | 不变量与关口断言映射核对 | 每个用例断言可追溯到 `INV-1`~`INV-8` 与 `VG-0`~`VG-4`；不得以通过率平均值抵消失败用例 | 未开始（待授权） |
| `E-4` | 故障切点覆盖核对 | 崩溃恢复覆盖 T0 后对象写入前（`CR-01`）、对象写入后 T1 前（`CR-02`）、T1 后 Manifest 物化前（`CR-03`）、Manifest 已写 SQLite 确认前（`CR-04`）；`CR-05`/`CR-06` 覆盖租约恢复两阶段与跨进程幂等重放 | 未开始（待授权） |
| `E-5` | 既有自动化测试回归准备 | 相关 5 个测试文件：`tests/unit/test_audit_store_acc.py`、`tests/unit/test_audit_store_config.py`、`tests/integration/test_product_read_audit_store.py`、`tests/integration/test_product_read_audit.py`、`tests/unit/test_product_read_config.py`；全量命令 `python -m pytest -o addopts='' -q --tb=short`；在被测隔离源码树上运行，不修改 `pyproject.toml` 或测试断言 | 未开始（待授权） |
| `E-6` | 已知基线失败处理规则核对 | 仅允许将 `tests/unit/test_assembly.py::test_a1_10_pipeline_py_is_byte_identical_to_the_authorised_snapshot` 的 CRLF 差异按披露项单列；可额外补跑 `git archive` 纯净 blob（LF）导出树该单项作归因证据，不修改 `pipeline.py`；出现任何新的非 CRLF 基线失败即 `VG-4` 不通过 | 未开始（待授权） |

### F. 证据留存、备份恢复与异常中止准备

| 编号 | 准备 / 检查项 | 完成判据（可核验） | 当前状态 |
| --- | --- | --- | --- |
| `F-1` | 准备逐用例证据目录骨架 | `<VERIFY_ROOT>/evidence/<case_id>/` 含 `case_result.json`、`commands.log`、`stdout.txt`/`stderr.txt`、状态快照、`report_before.json`/`report_after.json`、`EVIDENCE_SHA256SUMS.txt` | 未开始（待授权） |
| `F-2` | 统一哈希清单规则 | 所有清单按文件**原始磁盘字节**计算 SHA-256，UTF-8 LF 写入，正斜杠相对路径，ASCII 字典序排序；汇总后另生成 `EVIDENCE_BUNDLE_SHA256SUMS.txt` | 未开始（待授权） |
| `F-3` | 准备汇总证据包结构 | `VERIFICATION_REPORT.md`、`TRACEABILITY_MATRIX.csv`、`ENVIRONMENT_INFO.json`、`GIT_INTEGRITY_PROOF.txt`、`REGRESSION_RESULTS/`、`SENSITIVE_DATA_SCAN_REPORT.json`、`cases/<CASE_ID>/...`、`EVIDENCE_BUNDLE_SHA256SUMS.txt` | 未开始（待授权） |
| `F-4` | 备份与恢复办法明确 | 每个用例从同一未篡改基线快照独立克隆（SQLite + 对象目录成对复制）；写入恢复步骤：停止当前用例写入 → 复制快照 → 校验 SHA-256 → 恢复后的用例使用新副本；不得复用已篡改副本 | 未开始（待授权） |
| `F-5` | 异常中止办法明确 | 发生硬断言失败、环境异常或越界风险时立即停止后续步骤、保存现场（SQLite 与对象目录快照 + SHA-256）、记录最小复现步骤与固定提交 `a250c59`、异常与状态表；未经 Owner 指示不继续或清理 | 未开始（待授权） |
| `F-6` | 失败记录与修复纪律 | 初始运行结果（含失败原始输出）保留，不得以修复后重跑覆盖原始失败记录；禁止修改产品代码让测试转绿；禁止人工改库或手写闭合记录伪装 `PASS`。人工干预披露仅进入关口/最终报告层面的 `PASS_WITH_DISCLOSURE` 审查结论，不得将硬断言失败的单项用例记为 `PASS`，披露项也不能豁免任何硬断言失败 | 未开始（待授权） |
| `F-7` | 单项用例状态与关口/最终报告审查结论的区分 | 明确区分两级状态：**单项用例状态**仅取 `PASS` / `FAIL` / `BLOCKED` / `NOT_RUN`，`PASS` 须全部硬断言通过、证据齐全、清单校验匹配且无需人工修库；**关口 / 最终报告审查结论**可取 `PASS` / `PASS_WITH_DISCLOSURE` / `FAIL` / `BLOCKED`，其中 `PASS_WITH_DISCLOSURE` 仅作为关口或最终报告审查结论、不作为单项用例状态。任一用例 `FAIL` 或 `BLOCKED`，所属 `VG` 不得判普通通过；披露项不得豁免任何硬断言失败；不得以通过率平均值抵消失败用例 | 未开始（待授权） |

---

## 3. 准备阶段与授权前的禁止事项

- 不运行任何测试（含 pytest）、不创建或修改 `<VERIFY_ROOT>` / detached worktree、不复制或写入被测源码、不创建或操作 SQLite 数据库及对象目录。
- 不执行进程终止 / 强杀、不进行任何故障注入。
- 不采购、不申请云资源、不部署外部服务、不签发或读取真实凭据、不连接生产或预生产环境、不使用真实业务数据。
- 不修改 WP-06-01 FIX2 固定提交 `a250c59...` 及其历史链，也不修改已接受工单 `WO-WP-06-02-LOCAL-ENV-VALIDATION-01` 的固定提交 `3361198e...`。
- 不向任何仓库提交或推送本清单、验证脚本、证据或报告；如需推送，另行获得用户指令。
- 本清单不代填 `OWNER_IMPLEMENTATION_AUTHORIZATION`、`LAB_ENVIRONMENT`、`OPERATION_WINDOW` 的任何值。

---

## 4. 后续推进条件

1. Owner 审阅本准备清单及待决字段 `OD-1`~`OD-8`。
2. Owner 单独签发实施授权并正式赋值三项 Owner-only 字段；在此之前状态保持 `NOT_GRANTED` / `NOT_ASSIGNED` / `NOT_AUTHORIZED`。
3. 实施授权到位后，先执行 `VG-0` 准入核对（授权、基线、隔离、合成数据、无外网/无真实库自检），全部通过才可按已接受的 27 项用例及验收标准执行。
4. 执行完成后固定最终提交，由 Reviewer 独立复核，Owner 再决定是否验收实施交付。

任何规划基准变更（验证规模参数、验收判据或观测口径等）须先完成变更确认——形成书面规划变更记录（列出原值、新值、影响用例及验收影响），经 Owner 确认并完成必要的 Reviewer 复核——再进入实施授权流程；不得仅通过填写实施授权书隐式覆盖已接受规划工单。