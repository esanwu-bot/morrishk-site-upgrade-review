# WP-06-02 VG-0 准入核对表（草案，未执行）

## 0. 文档控制

| 项目 | 值 |
| --- | --- |
| 文档编号（拟） | `WP-06-02-VG0-ADMISSION-CHECKLIST-01` |
| 所属工作包 | `WP-06-02` 独立审计存储本地隔离非生产环境验证 |
| 关联规划工单 | `WO-WP-06-02-LOCAL-ENV-VALIDATION-01`，固定提交 `3361198e42c150377f04cfb6ca3b755a0e545b02` |
| 关联准备清单 | `WP-06-02-IMPLEMENTATION-READINESS-01`，SHA-256 `9fb4c633774d0fc2c05647d18e8f6fcab66b1064c0d7103042e36581632a57bd` |
| 关联授权登记 | `WP-06-02_IMPL_AUTH_RECORD_20261224.md`，SHA-256 `c0ce6a42f2e6f53e4020c32bf306a207f259cae3eff5e407201209e3e676765d`（仅证明签发动作已登记，不代表剩余执行要素已齐全） |
| 文档状态 | `DRAFT_NOT_EXECUTED_PENDING_OWNER_ACCEPTANCE`（未执行 VG-0；本表仍为待确认草案） |
| 当前授权状态 | `OWNER_IMPLEMENTATION_AUTHORIZATION=ISSUED_PENDING_REMAINING_FIELDS`；`LAB_ENVIRONMENT=NOT_ASSIGNED`；`VERIFY_ROOT=PENDING_OWNER_FORMAL_ASSIGNMENT`；`OPERATION_WINDOW=NOT_AUTHORIZED`；`RECOVERY_COPY_ROOT=H:\DsBit-Validation-Recovery\WP-06-02`（`OWNER_ASSIGNED`，未创建） |

---

## 1. 候选环境基线（部分待 Owner 正式赋值，不是完整生效授权）

```text
ENVIRONMENT_ID=ENV-WP-06-02-LOCAL-01（候选，待正式指定 LAB_ENVIRONMENT）
HOST=当前 Windows 开发机（PC-20260409SKMJ）
EXECUTION_ACCOUNT=PC-20260409SKMJ\Administrator
VERIFY_ROOT=F:\DsBit-Validation\WP-06-02（候选，待 Owner 正式指定）
RECOVERY_COPY_ROOT=H:\DsBit-Validation-Recovery\WP-06-02（OWNER_ASSIGNED，目录尚未创建）
FILESYSTEM=NTFS
PHYSICAL_DISK=Disk 1（ST3500418AS，HDD，SATA，465.76 GB；与 D、E 同盘）
SINGLE_DISK_FAILURE_RISK=OWNER_ACCEPTED
DEFENDER_REALTIME_PROTECTION=ENABLED
DEFENDER_EXCLUSIONS=NONE
DATABASE_EXTERNAL_CONNECTION=PROHIBITED
```

说明：
- `OWNER_IMPLEMENTATION_AUTHORIZATION=ISSUED` 的签发动作已登记，但 `LAB_ENVIRONMENT` 仍为 `NOT_ASSIGNED`、`VERIFY_ROOT` 待正式赋值、`OPERATION_WINDOW=NOT_AUTHORIZED`；执行基线尚不完整，`VG-0` 不能启动。
- 当前只读实测：`F:` 可用 156.20 GB；`F:\DsBit-Validation` 与 `WP-06-02` 均不存在；`C:`（Disk 0 SSD）可用 15.91 GB；`G:` 未挂载；`H:` 已挂载为 Disk 2（USB 移动硬盘 `WDC WD12 00BEVS-22UST0`，MBR，NTFS，111.79 GB，可用 60.16 GB），独立于 Disk 1；Owner 已正式指定 `RECOVERY_COPY_ROOT=H:\DsBit-Validation-Recovery\WP-06-02`（目录尚未创建）。
- 当前现存外部数据库服务（只读识别，禁止连接）：PostgreSQL 16（`postgres.exe`，PID 4948，`127.0.0.1/::1:5432`）；MySQL 8.4.13（`mysqld.exe`，PID 2420，`127.0.0.1:3307`）。PID 可能随服务重启变化，执行时以实际核对为准。
- 当前执行账户 Python：`D:\Program Files (x86)\python\python.exe`，Python 3.13.15。

---

## 2. VG-0 准入核对项（全部通过才可进入用例执行）

| 编号 | 核对项 | 通过判据（可核验） | 证据 | 当前状态 |
| --- | --- | --- | --- | --- |
| `VG0-01` | 实施授权基线完整 | Owner 实施授权签发已登记（`WP-06-02_IMPL_AUTH_RECORD_20261224.md`，SHA-256 `c0ce6a42f2e6f53e4020c32bf306a207f259cae3eff5e407201209e3e676765d`；仅证明登记文档，不代表剩余字段已齐全），并已补齐形成完整执行基线：`OWNER_IMPLEMENTATION_AUTHORIZATION=ISSUED`、`LAB_ENVIRONMENT`、`VERIFY_ROOT`、`OPERATION_WINDOW`（含 UTC+8）、`RECOVERY_COPY_ROOT` 及 OD-4~OD-8 确认，完整授权基线文本及哈希已归档 | 授权登记文档、完整执行授权基线文本与哈希清单 | 未开始（待补全） |
| `VG0-02` | 环境身份一致 | `ENVIRONMENT_ID=ENV-WP-06-02-LOCAL-01`、`VERIFY_ROOT` 均为 Owner 正式赋值（非候选），实际执行主机为当前 Windows 机，执行账户为 `PC-20260409SKMJ\Administrator`，路径与完整授权基线完全一致 | 主机名、whoami 输出、授权基线对照 | 未开始（待补全） |
| `VG0-03` | 操作窗口有效 | 当前 UTC+8 时间处于授权起止时间内，且未超出 Owner 可响应时段；窗口外禁止启动 | 时间记录、命令输出 | 未开始（待执行） |
| `VG0-04` | 已接受基线未被改动 | 规划工单固定提交 `3361198e...`、准备清单 SHA-256 `9fb4c633...`、验收登记 SHA-256 `1936f49d...` 与已接受基线一致；如已发生变更，按变更控制完成 Owner 确认及必要 Reviewer 复核 | 哈希比对记录 | 未开始（待执行） |
| `VG0-05` | WP-06-01 FIX2 基线完整 | `a250c59662bf7880cd1c1b2444f0967557576a7a` 存在；历史链 `96ec641`→`5ab983d`→`24a43cb`→`a250c59` 提交身份与文件字节未变（只读核对，不修改） | git 只读查询结果、哈希 | 未开始（待执行） |
| `VG0-06` | 主仓库与实现 worktree 保护 | `E:\workspace\icpdf-extractor` 与 `C:\Users\Administrator\AppData\Local\Temp\wp-06-01-impl-20261224` 未被本工作包写入、清理或新增提交；验证前记录其状态基准 | 路径元数据、记录表 | 未开始（待执行） |
| `VG0-07` | 被测源码隔离副本 | 在 `<VERIFY_ROOT>\baseline\src-a250c59` 以 detached worktree 或 `git archive` 导出源码；源码树文件 SHA-256/Git blob 与 `a250c59` 一致；若为 worktree 则 `git status --porcelain` 为空 | 导出/创建记录、哈希清单 | 未开始（待执行） |
| `VG0-08` | harness 物理隔离 | 驱动脚本、worker、配置全部位于 `<VERIFY_ROOT>\harness`（被测源码之外）；运行 cwd 位于 `<VERIFY_ROOT>` 内；`PYTHONPATH` 指向被测源码根及 `src` | 目录清单、环境变量、commands.log | 未开始（待执行） |
| `VG0-09` | 产品代码零修改 | 不编辑 `acc.py` 等产品文件，不新增提交、不推送；故障注入仅用 worker 进程内运行时包装，逐用例记录 `fault_injection_hook` | 差异检查、注入点记录 | 未开始（待执行） |
| `VG0-10` | 源码完整性前后证明 | 验证前（及验证后）被测源码树哈希保持一致并记录 `GIT_INTEGRITY_PROOF.txt` | GIT_INTEGRITY_PROOF.txt | 未开始（待执行） |
| `VG0-11` | 验证根目录创建前状态 | 执行创建前再次确认 `F:\DsBit-Validation` 与 `F:\DsBit-Validation\WP-06-02` 不存在；若意外存在内容，立即 `BLOCKED` | 路径检查输出 | 未开始（待执行） |
| `VG0-12` | 目录按授权规划创建 | 仅创建授权范围内的 `F:\DsBit-Validation\WP-06-02` 及 `baseline/workspace/data/{synthetic,db,objects}/backup/evidence/logs/temp` | 目录清单 | 未开始（待执行） |
| `VG0-13` | ACL 收敛与记录 | 按 ACL 设计草案收敛：`F:\DsBit-Validation` 与 `WP-06-02` 关闭继承，仅 `SYSTEM`、`Administrators` 有 FullControl，`Authenticated Users`/`Users` 无通用写权限；保存 `icacls` 输出与执行账户/组信息 | `icacls`、`whoami /user`、`whoami /groups` | 未开始（待执行） |
| `VG0-14` | 存储与容量 | F 盘为本地 NTFS 固定磁盘；记录执行起始可用空间；可用空间足以容纳当前用例快照、备份与证据，低于授权阈值则 `BLOCKED`；已登记 Disk 1 与 D/E 同盘及 Owner 接受单盘故障风险 | 卷信息、容量记录、风险披露 | 未开始（待执行） |
| `VG0-15` | 独立恢复副本创建与校验（授权范围内准备操作，不得提前运行破坏性用例） | 在完整授权基线与操作窗口内按顺序完成：① 复核 H 盘介质身份（Disk 2 / USB / `WDC WD12 00BEVS-22UST0` / NTFS / 卷标“数据” / 盘符 `H:` / 可用容量 / 目标目录）；② 确认 `H:\DsBit-Validation-Recovery\WP-06-02` 不存在后创建专用目录；③ **先完成不涉及破坏性测试的环境准备与合成数据基线建立**；④ 在停止写入的同一逻辑时间点生成一致性快照（SQLite + 对象目录 + manifest），复制至 `H:\DsBit-Validation-Recovery\WP-06-02\baseline_snapshot\`；⑤ 逐文件 SHA-256 双份校验并复读可读性。上述步骤全部通过后 VG0-15 才判 `True`，且此后方可执行破坏性用例；不能为了完成备份而提前运行破坏性用例。上述创建/复制/校验属于授权范围内准备操作，不是当前已发生事实 | 介质复核记录、目录创建记录、合成数据基线建立记录、备份清单、双份校验结果 | 未开始（待完整授权与窗口） |
| `VG0-16` | 备份恢复与中止方案确认 | Owner 明确接受《WP-06-02 备份恢复与异常中止方案》并固定版本及 SHA-256；方案包含 SQLite 一致性快照、恢复介质身份复核、备份位置、校验方式、恢复步骤与异常中止条件（`AB-01`~`AB-11`）；恢复路径明确，无需人工修库 | Owner 接受记录、已确认方案版本及哈希 | 未开始（待确认） |
| `VG0-17` | Defender 配置核对 | `WinDefend` 运行；`AntivirusEnabled=True`、`RealTimeProtectionEnabled=True`、`IsTamperProtected=True`；`ExclusionPath/ExclusionProcess/ExclusionExtension` 为空；`EnableControlledFolderAccess=0`；无第三方防病毒软件；不修改 Defender 配置 | Defender WMI 输出 | 未开始（待执行） |
| `VG0-18` | 合成业务数据规则 | 所有业务 `document_id` 使用 `SYNTH-WP06-<case_id>-<seq>`，调用方使用 `synth-caller-<n>`；无真实业务数据 | 配置检查、样本记录 | 未开始（待执行） |
| `VG0-19` | 合成凭据与密钥规则 | token 使用 `SYNTH_TOKEN_NEVER_REAL_` 前缀；签名密钥只在内存随机生成、不落盘、用后销毁；不读取或签发真实凭据 | 配置检查、扫描记录 | 未开始（待执行） |
| `VG0-20` | 哨兵与脱敏隔离 | `CANARY_SECRET_<case_id>` 仅用于禁止泄露上下文；`event_json`、对象、报告、异常、HTTP 非成功响应扫描命中为 0；`request_parameter_names` 恒为 `["document_id"]` | 扫描报告 | 未开始（待执行） |
| `VG0-21` | 禁止连接外部数据库 | 不连接 PostgreSQL 16（5432）与 MySQL 8.4.13（3307），不读取其数据或凭据，不启动/停止/终止其服务；仅使用进程内 stub `ProductReadRepository` 与专用临时数据库 | 连接检查、配置清单、进程清单 | 未开始（待执行） |
| `VG0-22` | 网络边界 | 默认纯进程内调用，禁止外网出站；如确需 socket 仅绑 `127.0.0.1` 随机高端口并设 `NO_PROXY=127.0.0.1,localhost` | 网络配置、启动参数 | 未开始（待执行） |
| `VG0-23` | 既有进程/服务基线快照 | 记录 `postgres.exe`、`mysqld.exe`、`WinDefend`、现存 `pythonw.exe` 等进程名称/PID/路径作为禁止触碰基线；不终止任何未登记进程 | 进程快照 JSON | 未开始（待执行） |
| `VG0-24` | 测试进程登记 | 本工作包启动的每个 worker/子进程登记 PID、可执行文件路径、父 PID、启动时间到 `process_registry.json`；仅允许终止已登记且属本工作包的 PID | process_registry.json、操作日志 | 未开始（待执行） |
| `VG0-25` | 进程终止守卫 | 禁止按进程名批量终止；禁止终止 PostgreSQL、MySQL、Defender、node、pwsh 等既有进程；所有终止动作记录时间、PID、原因与退出码 | commands.log、审计记录 | 未开始（待执行） |
| `VG0-26` | 证据骨架与哈希规则 | `<VERIFY_ROOT>\evidence\<case_id>\` 结构、`case_result.json`、`commands.log`、`stdout/stderr`、状态快照、`report_before/after.json`、`EVIDENCE_SHA256SUMS.txt` 就绪；原始字节 SHA-256、UTF-8 LF、正斜杠路径、ASCII 排序 | 目录清单、模板与规则检查 | 未开始（待执行） |
| `VG0-27` | 用例范围与映射 | 27 项主用例齐全（`CR-01`~`06`=6、`CF-01`~`05`=5、`BR-01`~`04`=4、`TI-01`~`06`=6、`FC-01`~`06`=6）；`TI-03` 14 个逻辑子用例（`seq` 特殊 1 + 普通单列 11 + `commit_seq` A/B 2）；已映射到 harness 与 `TRACEABILITY_MATRIX.csv` | 用例清单、映射表 | 未开始（待执行） |
| `VG0-28` | 状态判定纪律 | 单项用例状态仅 `PASS`/`FAIL`/`BLOCKED`/`NOT_RUN`；`PASS_WITH_DISCLOSURE` 仅用于关口/最终报告；披露不豁免硬断言失败；不得以通过率抵消失败用例 | 规则确认记录 | 未开始（待执行） |
| `VG0-29` | 回归与已知基线失败口径 | 5 个 ACC 相关测试文件与全量 pytest 命令已记录；已知 CRLF 快照失败按披露项单列（不修改 `pipeline.py` 或测试断言）；出现任何新非 CRLF 基线失败即 `VG-4` 不通过 | 命令记录、基线披露确认 | 未开始（待执行） |
| `VG0-30` | 执行前完整快照与签字 | 记录 OS build、Python 3.13.15、SQLite 版本、git 版本、执行开始时间、磁盘空间、ACL、Defender、进程基线、备份校验结果；OD-4~OD-8 已确认；全部核对项为 `True` 后由执行方登记并由 Owner 确认启动 | `VG0_ADMISSION_REPORT.json` 及哈希 | 未开始（待执行） |

---

## 2A. OD-4～OD-8 原文与确认状态（待 Owner 确认，不默认沿用）

以下保留此前待补全授权文本原文；五项当前均为 `PENDING_OWNER_CONFIRMATION`。仅在 Owner 明确确认整体沿用后，才写入完整授权基线；确认沿用不改变原有测试规模、判定规则和权限边界。

| 编号 | 原文 |
| --- | --- |
| `OD-4` | 采用已接受规划工单固定值（`CF-01` 16 threads / 64 pairs；`CF-02` 4 processes / 32 pairs，最多 20 次 backoff retries；`FC-03` 连续 20 次 unavailable requests）。 |
| `OD-5` | `CF-02` 以 32/32 pairs 在规定的有界重试范围内完成作为该项可用性验收条件；`CF-05` 记录新写入行为及实际观测结果，不以推测替代证据；不满足标准时如实记录 `FAIL`/`BLOCKED`，不得通过披露将硬断言失败改判为通过。 |
| `OD-6` | 按已接受清单规定执行；`VG-0` 阶段先确认备份可用性、恢复路径及中止条件，无法确认时停止，不进行破坏性操作。 |
| `OD-7` | 仅收集本工作包必要的执行日志、测试结果、哈希清单、环境核验记录及恢复/中止记录；使用合成数据与专用测试密钥并脱敏；证据保存在指定隔离目录，完成后单独提交 Reviewer 复核；不授权向任何远程仓库推送文件或证据。 |
| `OD-8` | 发现产品代码缺陷时记录复现步骤、日志和证据，标记相关用例 `FAIL`/`BLOCKED`，停止任何未经授权的代码修复；修复须另行提交工作单并取得授权。 |

---

## 3. 判定规则

1. `VG0-01`~`VG0-30` 全部核对为 `True`，且 `OD-4`~`OD-8` 均已由 Owner 明确确认并纳入授权基线，方可判定 `VG-0 PASS`；任何一项未满足，整轮 `VG-0` 判定为 `BLOCKED`，不得进入用例执行。
2. `VG-0` 核对过程本身不得修改产品代码、既有业务目录或外部服务；所有操作需在完整授权基线和操作窗口内执行；H 盘目录创建、复制与校验按 VG0-15 属于授权范围内准备操作，当前均未执行。
3. `VG-0` 证据统一保存于 `<VERIFY_ROOT>\evidence\VG0\`，文件名带 UTC 时间戳并纳入 SHA-256 清单。
4. 本表当前仅为草案，未执行任何核对动作；当前状态为 `OWNER_IMPLEMENTATION_AUTHORIZATION=ISSUED_PENDING_REMAINING_FIELDS`、`LAB_ENVIRONMENT=NOT_ASSIGNED`、`VERIFY_ROOT=PENDING_OWNER_FORMAL_ASSIGNMENT`、`OPERATION_WINDOW=NOT_AUTHORIZED`、`RECOVERY_COPY_ROOT=H:\DsBit-Validation-Recovery\WP-06-02`（未创建）、`VG-0=NOT_STARTED`。