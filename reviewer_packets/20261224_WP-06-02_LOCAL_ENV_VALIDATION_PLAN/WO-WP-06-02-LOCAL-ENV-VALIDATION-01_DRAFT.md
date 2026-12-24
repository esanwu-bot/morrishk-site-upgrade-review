# WP-06-02 独立审计存储本地环境验证规划工单（草案）

## 0. 文档控制与治理状态

| 项目 | 值 |
| --- | --- |
| 工单编号（拟） | `WO-WP-06-02-LOCAL-ENV-VALIDATION-01` |
| 工作包 | `WP-06-02` 独立审计存储环境验证（第一阶段：本地隔离非生产环境验证，即 Owner 选定的方案 A） |
| 工单状态 | `PROPOSED_NOT_APPROVED`（规划草案 `DRAFT`；未获 Owner 接受或批准，未授权实施或环境操作） |
| 编制日期 | 2026-12-24（UTC+8） |
| 本阶段授权依据 | 用户明确指令：仅授权起草规划工单，不授权实施或环境操作；`WP-06-01` 已接受的 FIX2 固定提交及历史链保持不变 |
| 被验证产品基线 | 固定提交 `a250c59662bf7880cd1c1b2444f0967557576a7a`（WP-06-01 FIX2，交付状态 `OWNER_ACCEPTED`） |
| 基线历史链（全部冻结） | `96ec641547880910ec3989c3f797d666291e0067`（应用基线）→ `5ab983dfb9d153bb4a95b7c2914eaf0db3a015ce`（原始实现）→ `24a43cbd71946e6622e2267a61df5857f737a2f5`（FIX1）→ `a250c59662bf7880cd1c1b2444f0967557576a7a`（FIX2） |
| 产品代码变更权限 | `NONE`：本工单不允许修改、覆盖、amend 或 rebase 上述任何提交及产品文件；验证脚本与被测代码物理隔离 |
| `OWNER_IMPLEMENTATION_AUTHORIZATION` | `NOT_GRANTED` |
| `LAB_ENVIRONMENT` | `NOT_ASSIGNED`（环境标识只能由 Owner 在单独实施授权中正式指定，本草稿不代填候选值，也不复用既有工单环境） |
| `OPERATION_WINDOW` | `NOT_AUTHORIZED`（操作时间窗口只能由 Owner 正式指定） |

> **术语与治理边界说明**：`OWNER_ACCEPTED` 仅表示 Owner 接受了 WP-06-01 第一版本地参考实现交付，不等于技术方案正式批准（`APPROVED`）、生产部署批准、资源审批或环境实施授权。本工单为 `PROPOSED_NOT_APPROVED` 草案，须经 Owner 审阅并另行签发完整实施授权后方可执行。

### 0.1 继续冻结的治理保留项

| 保留项 / 边界 | 当前状态（本草案不改变） |
| --- | --- |
| WP-06-01 技术方案正式批准 | 不因交付 `OWNER_ACCEPTED` 而自动变为 `APPROVED` |
| 生产/预生产部署与变更、资源审批、凭据签发、数据库迁移、真实数据操作 | `NOT_AUTHORIZED` / `NOT_GRANTED` |
| AP-04（留存政策；180 天为可配置默认值而非法定合规期限；自动删除/法律保留未实现） | `OPEN / EVIDENCE_MISSING` |
| AP-05（残余风险：主机 root/管理员同时篡改 SQLite 与对象目录超出本地参考实现防御边界） | `OPEN / PENDING_OWNER_DECISION` |
| D-15（5 项集成设计/语义待决事项） | `PENDING_OWNER_DECISION`（实现当前采用已获交付接受的默认语义，不等于 Owner 单独批准该 5 项决策） |
| 云端 WORM / Object Lock / ComplianceMode、多主机分布式 ACC、跨机网络分区、真实主机断电 | `NOT_VERIFIED`，保留为后续独立规划方向，不纳入本阶段验收完成率分母 |

### 0.2 草案修订记录

- **V0（审核提交 `04a720fc3b0ababaef22a76ceaaf7f8f0e19d4d7`，分支 `review/20261224-wp-06-02-verification-plan`）**：原始规划草案，SHA-256 为 `6e3aaddd15c8c063212058399cefd75705cf1f98ce7e512c9d32512cf018247c`。Reviewer 对该固定提交给出只读复核 `NEEDS_CHANGES`（Reviewer 披露：已核对工单 blob SHA-1 为 `4df058705f8f7e7b1c2bfb0047345b3ee07bd259` 并读取清单值，但未独立重算原始字节 SHA-256）。V0 工单状态保持 `PROPOSED_NOT_APPROVED`。
- **V1（审核提交 `3ea8bb436ba29bdc26299f122a805480104da769`，SHA-256 `7ac34fc428ea4492a72d160ab270459bf3e26c515c5c70772206fad9663760d8`）**：针对 Reviewer V0 `NEEDS_CHANGES` 的三项意见修订如下，工单状态继续保持 `PROPOSED_NOT_APPROVED` 不变（Reviewer 对该提交复核结论：三项意见实质闭环、SHA-256 独立重算一致，仅 TI-03 计数文字有误给出 `NEEDS_CHANGES`）：
  1. **CF-03**：采纳 Reviewer 简化建议，L1 拒绝验证阶段改为调用 `append_pre()`、`append_terminal()`、`acquire_leadership()` 时**均不传 `now` 参数**（直接使用默认系统时钟），并明确先保证 L2 提交的 `PRE` 尚未闭合（避免 `append_terminal` 先触发已闭合预检 `ClosureConflictError`），断言旧 leader 抛 `NotLeaderError` 且无新增事件或对象。事实核对备注：经核对 `a250c59` 提交 `src/icpdf/api/audit_store/acc.py` 源码，`append_pre` 第 367 行与 `append_terminal` 第 410 行均已声明 `now: float | None = None` 形参，原写法在运行时不会触发 `TypeError`；本次改为不传 `now` 是为了消除时钟参数歧义、简化证据链，L2 接管后 `acc_state.leader_id` 已变为 L2，旧实例 L1 在 `_ensure_leader` 的身份比较中即被拒绝。
  2. **TI-03**：新增 `object_sha256` 独立克隆单列篡改子用例（只改 `events.object_sha256` 为另一合法 64 位十六进制值，对象文件与其它列不动），并补齐 `event_id`、`payload_hash` 单列子用例与 `seq` 主键特殊说明，使单列篡改覆盖与 `_record` 13 个键形成完整对应映射表。
  3. **VG-3 与 INV-5 措辞统一**：VG-3 总体通过条件改为“所有篡改均须满足对应用例规定的硬性检出标准；对于代码不保证单条读取拒绝的场景，按用例明确列出的观测项披露，不得将局部读取成功解释为全局完整性通过”，并在 `INV-5` 注明针对数据库行仍存在但校验失败的事件（`TI-02c` 整行删除等例外场景按对应用例硬断言与观测项执行），同时按 `acc.py` 第 1446–1479 行核实并写准 `TI-02c` 删行后 `get_event(k)` 返回 `None`、`list_events()` 返回剩余行列表的具体表现。
- **V1.1（本修订版）**：仅修正 TI-03 逻辑子用例计数文字——13 个 `_record` 键各 1 个子用例，`commit_seq` 拆分 A/B 仅额外增加 1 个，合计 **14 个逻辑子用例**（`seq` 特殊子用例 1 个 + 其余 11 个普通单列子用例 + `commit_seq` 子情形 A/B 2 个 = 14 个逻辑子用例），不新增任何测试项或改变范围。其余正文、授权与治理边界保持与 V1 一致，工单状态仍为 `PROPOSED_NOT_APPROVED`。

---

## 1. 目的、范围与非目标

### 1.1 验证目的

在纯本地、隔离、仅合成数据的环境下，对已获 Owner 接受（`OWNER_ACCEPTED`）的 WP-06-01 FIX2 本地参考实现（`a250c59`）开展超出常规单元测试 mock 粒度的环境级验证，重点覆盖：

1. **进程崩溃恢复（CR）**：真实 OS 子进程在 ACC 协议关键切点被强制终止后的 SQLite 状态一致性、`open_intent` / `pending_manifest` 恢复、过期未闭合 PRE 恢复及幂等重放；
2. **并发与 fencing（CF）**：单机多线程与单机多进程共享本地 SQLite/对象目录下的序列连续性、单飞行约束、闭合仲裁、领导租约互斥与 fencing token 防护；
3. **备份恢复（BR）**：SQLite 与不可变对象目录成对备份/恢复后的一致性、未闭合状态如实恢复、跨时间点错配恢复检测与恢复后写语义；
4. **完整性篡改注入（TI）**：不可变对象、SQLite 事件内容与哈希、`_record` 元数据列、`closures` / `pending_manifest` / `acc_state` 表的单因子篡改检测与读取拒绝，以及错误报告不泄露载荷；
5. **fail-closed 验证（FC）**：`product.read` 强制审计路径在审计不可用、写入失败、确认异常、完整性异常注入下的拒绝行为与恢复后闭环，以及已获接受非配对路径的契约保留核对。

### 1.2 明确非目标（禁止事项与范围外声明）

- 不采购、不申请云资源，不开通或使用任何云端对象存储（含 WORM / Object Lock）；
- 不部署任何外部服务（不安装/启动外部 Keycloak/IdP、外部对象存储网关、消息队列，也不要求新建外部数据库实例）；`product.read` 链路优先采用进程内 FastAPI `TestClient` + 内存/本地 stub repository 与测试内合成 verifier；
- 不签发或使用真实凭据（仅使用测试内随机生成、用完即弃的合成 token 材料，不连接外部 issuer）；
- 不连接生产或预生产环境（网络仅限本机 `127.0.0.1` 或完全进程内调用；禁止访问任何非 loopback 地址）；
- 不使用真实业务数据（全部 `document_id`、调用方标识、业务字段均使用带 `SYNTH-WP06-` 前缀的合成值）；
- 不做多主机分布式 ACC、跨主机网络分区或真实主机断电/硬件故障测试（**进程强杀不等于主机断电**：Windows 下强杀进程后 OS 页缓存仍由操作系统管理；本阶段也不验证断电级磁盘介质行为）；
- 单机多进程共享同一 SQLite 文件属于**本机跨进程互斥与持久化测试**，其结果不得表述为“多主机分布式 ACC 已验证”；
- 不实现或验证到期自动删除、法律保留、`/evidence` API 或原始证据读取。

---

## 2. 代码事实基线与验证设计约束（已对照 FIX2 源码核对）

本节所列接口与行为是制定预期结果的代码依据（核对自 `a250c59` 提交中的 `src/icpdf/api/audit_store/acc.py`、`models.py`、`handlers.py` 及 `docs/wp-06-01-implementation-20261224/IMPLEMENTATION_NOTES.md`）。实施时若发现代码与本节不一致，以固定提交 blob 为准并记为草案修订项，不得直接修改产品代码。

### 2.1 关键接口、配置与异常类型

- 核心类：`AuditCommitCoordinator(db_path, object_store, *, leader_id=None, retention_policy=None, lease_seconds=30.0, request_lease_seconds=300.0)`；对象目录实现 `LocalImmutableObjectStore`（`O_CREAT|O_EXCL`、fsync、只读 `0444`、同键同字节幂等、同键异字节抛 `ObjectConflictError`）。
- 领导与恢复方法：`acquire_leadership(*, now=None) -> int`、`recover_pending(*, now=None) -> list[AppendResult]`、`recover_stale_pres(*, now=None, limit=100) -> list[AppendResult]`、`read_verify(*, now=None) -> VerifyReport`、`get_event(seq)`、`list_events()`、`list_retention_due(*, now=None)`。
- 写入方法：`append_pre(...)`、`append_terminal(*, original_pre_seq, idempotency_key, operation, correlation_id, outcome, reason, status_code, ...)`、`create_recovery_closure(...)`。
- 配置环境变量：`ICPDF_PRODUCT_READ_AUDIT_ACC_DB` 与 `ICPDF_PRODUCT_READ_AUDIT_OBJECT_DIR` 必须成对设置；仅设其一启动报 `ServerConfigError`；`ICPDF_PRODUCT_READ_AUDIT_RETENTION_DAYS` 默认 `180`（范围 1..36500）。本地绑定限制 `127.0.0.1` 与既有 `icpdf_wp02_test` 数据库 URL 校验保持不变，因此本规划默认不启动需要 PostgreSQL 连接的完整 server 进程，而使用 `TestClient` + stub repository 验证 `product.read` 处理链。
- 异常继承：均继承自 `AuditStoreError`（`RuntimeError` 子类），主要包括 `AuditUnavailableError`、`NotLeaderError`、`OpenIntentError`、`RecoveryRequiredError`、`IdempotencyConflictError`、`ClosureConflictError`（带 `conflict_seq`）、`AuditIntegrityError`（子类 `ObjectConflictError`）。

### 2.2 协议与边界事实（避免写出与实现冲突的预期）

1. **跨进程锁边界**：`_lock` 是进程内 `threading.RLock`（`_DB_LOCKS` 字典），不跨 OS 进程共享；跨进程互斥依赖 SQLite `BEGIN IMMEDIATE` 与 `acc_state.open_intent_id` 单飞行槽。
   - 在 T0 提交后至 T1-M 确认释放前，`acc_state.open_intent_id` 非空，其它进程进入 `_commit_record` T0 时遇到非空槽会立即抛 `RecoveryRequiredError`，而非透明排队等待。
   - 因此跨进程并发用例必须区分“安全性硬标准（无部分提交、无序列洞、无双闭合）”与“并发请求是否因单飞行槽被拒（行为观测/有限重试策略）”。
2. **同 `leader_id` 与不同 `leader_id` 的领导接管**：`_acquire_leader_in_tx` 在相同 `leader_id` 且租约未到期时仅续租、不增加 `fencing_token`；租约过期后即使相同 `leader_id` 也会重新生成 `fencing_token + 1`。构造第二个 `AuditCommitCoordinator` 时 `_initialize()` 会尝试获取领导权，若被他人持有则捕获 `NotLeaderError` 以 standby 身份继续初始化，但后续写入会抛 `NotLeaderError`。
3. **`CONFLICT` 的两种产生路径**：
   - 在 `_precheck_closure` 预检时已存在不同有效闭合：先提交一条 `CONFLICT` 事件，再抛 `ClosureConflictError(conflict_seq=...)`；
   - 并发通过预检后在 `_commit_record` T0 内命中 `closures` 唯一主键检查：直接抛 `ClosureConflictError`，不另写 `CONFLICT` 行（`conflict_seq` 可能为 `None`）。
   - `CONFLICT` 的 `original_pre_seq` 存在**不可变 JSON 载荷内**，SQLite `events.original_pre_seq` 列对该类型为 `NULL`。
4. **`read_verify().ok` 的精确定义**：仅当 `sequence_gaps == ()`、`dangling_pre == ()`、三类完整性错误列表（`object_integrity_errors`/`manifest_integrity_errors`/`closure_integrity_errors`）均为空且 `len(manifests) == commit_seq` 时为 `True`。**未闭合的 PRE 即使租约尚未到期也会计入 `dangling_pre` 使 `ok=False`**。故崩溃恢复验收须分阶段断言：先核恢复协议产物正确，再完成配对终态或到期 `recover_stale_pres()` 后断言最终 `ok=True`。
5. **对象写失败的内部处置**：`append_pre` 对象写入失败时会尝试在保留的 `seq` 提交 `CONTROL_ABORT` 并抛 `AuditUnavailableError`；若 `CONTROL_ABORT` 也失败则保留 open intent 并抛 `AuditUnavailableError`（需 `recover_pending()` 清理）。
6. **孤儿对象行为**：若进程在对象写入后、T1 提交前崩溃，恢复写入 `CONTROL_ABORT` 后原事件对象文件可能仍留在对象目录中；`read_verify()` 以 `events` 表和 Manifest 记录为锚点校验，不把未提交孤儿对象当作已提交事件，也不会删除或覆盖它。
7. **读取接口元数据保护**：`get_event()` 的 `_record` 精确包含 13 个键：`seq`、`event_id`、`event_type`、`status`、`original_pre_seq`、`terminal_status`、`closure_type`、`payload_hash`、`object_key`、`object_sha256`、`created_at`、`retention_until`、`commit_seq`（不含 SQLite 独有列 `idempotency_key`）。`list_events()` 逐个调用 `get_event()`，任一事件校验失败即整体抛 `AuditIntegrityError`，不返回部分结果。
8. **`product.read` fail-closed 与契约保留边界**：`handlers.py` 对审计写入异常按 `Exception` 捕获并转换为布尔结果。
   - L1/L2 通过后 **PRE 写失败**：返回**空体 500**（响应体字节长度为 0），不调用 repository；
   - 成功读取后 **TERMINAL 写失败**：返回**空体 500**，不返回 200 或产品数据，遗留可恢复 PRE；
   - 认证前拒绝（400/401/verifier 未配置 500）、scope 不足（403a）写**未配对终态**（`original_pre_seq=None`）；审计失败时保留原契约响应并记录脱敏日志（verifier 未配置路径保持其既定响应）；
   - 资源不存在（403b）在 PRE 之后写**配对拒绝终态**（`outcome=rejected`、`status_code=403`、`REJECTED`）；其终态写失败保留 403 契约响应；
   - 上述响应映射为 WP-06-01 已获交付接受的第一版默认语义，不代表 D-15 5 项待决事项已被单独批准。
9. **在线提交与离线校验边界**：`_commit_record` 正常路径依赖 `head_hash` 和当前事务状态推进，并不在每次提交前全量扫描历史对象做 `read_verify()`。因此“历史对象被篡改后是否自动阻断后续无关新写入”与“篡改能否被 `read_verify()`/`get_event()` 检出并拒绝读取”是两个不同问题，须分别测量与判定（见 FC-05）。

### 2.3 被测代码与验证脚本的物理隔离方式（强制）

为保证 FIX2 固定提交及历史链字节不变，实施时采用以下方式（具体根目录由 Owner 指派的环境决定）：

1. 不修改现有实现 worktree（`.../Temp/wp-06-01-impl-20261224`）与主仓库 `E:\workspace\icpdf-extractor`（含其既有未提交文件）。从本地仓库新建 **detached HEAD** 临时工作树：
   `git worktree add --detach <VERIFY_ROOT>/src-a250c59 a250c59662bf7880cd1c1b2444f0967557576a7a`
   若 Owner 不允许向仓库 `.git/worktrees` 写入管理元数据，则改用 `git archive a250c59...` 导出源码到 `<VERIFY_ROOT>/src-a250c59` 并记录导出校验值，两种方式的被测产品文件均只读使用、运行后核对无差异。
2. 所有验证驱动脚本、worker 脚本、测试配置放在 `<VERIFY_ROOT>/harness/`（在被测源码目录**之外**），通过环境变量 `PYTHONPATH=<VERIFY_ROOT>/src-a250c59;<VERIFY_ROOT>/src-a250c59\src` 引用被测代码。
3. 验证前后均核对被测源码树与 `a250c59` 的 Git blob / 文件 SHA-256 一致（detached worktree 还须 `git status --porcelain` 为空）；不在 WP-06-01 的 `feat/wp-06-01-...` 分支上新增提交、不推送任何代码提交。
4. 故障注入点通过 worker 进程内**运行时包装**（如包装传入的 `object_store.put_if_absent`、`coordinator._materialize_and_confirm` 或 coordinator 方法代理）实现，不编辑 `acc.py` 文件字节。运行时包装仅用于测试进程内触发精确切点，须在证据中注明“注入钩子位置”与“产品文件未改”。

---

## 3. 环境前提、合成数据与验收关口

### 3.1 环境技术前提（仅为要求规格，不是环境指派）

| 项目 | 要求规格 | 当前登记值 |
| --- | --- | --- |
| 环境标识（`LAB_ENVIRONMENT`） | 由 Owner 在实施授权中指定专用本地隔离环境标签 | `NOT_ASSIGNED` |
| 操作时间窗口（`OPERATION_WINDOW`） | 由 Owner 在实施授权中指定起止时间 | `NOT_AUTHORIZED` |
| 实施授权 | Owner 单独签发，明确根目录、资源与边界 | `NOT_GRANTED` |
| 操作系统与文件系统 | 本地 Windows（NTFS），支持 `taskkill /F` 与子进程管理；记录 OS build、Python、SQLite 版本 | 待实施授权后实测登记 |
| 网络 | 默认纯进程内调用；若确需 socket 仅绑 `127.0.0.1` 随机高端口，设 `NO_PROXY=127.0.0.1,localhost` 并禁止外网出站 | 强制 |
| 数据库依赖 | 不要求真实 PostgreSQL 或外部服务；使用进程内 stub `ProductReadRepository` 与合成 `TokenVerifier` | 强制 |

### 3.2 合成数据与凭据规则

- 所有业务 `document_id` 使用 `SYNTH-WP06-<case_id>-<seq>`；调用方使用 `synth-caller-<n>`；测试 token 字符串统一含前缀 `SYNTH_TOKEN_NEVER_REAL_`，测试签名密钥在内存中随机生成、不落持久配置、用后销毁。
- **合法业务载荷与禁止泄露哨兵严格分离**：正常写入 ACC 的事件载荷只使用 `SYNTH-WP06-` 前缀合成值；统一哨兵 `CANARY_SECRET_<case_id>` 只放入三类**禁止出现在审计对象与响应中的上下文**：(a) repository 内部异常消息；(b) 对象写失败等底层异常消息文本（验证 `CONTROL_ABORT.reason` 只记录异常类型名如 `object_write_failed:OSError` 而不含原始异常文本）；(c) 篡改注入时额外塞入的非法值。由此保证所有用例结束后，对 SQLite `event_json`、对象目录原始字节、`VerifyReport` 与 API 响应统一扫描 `CANARY_SECRET_`、`SYNTH_TOKEN_NEVER_REAL_` 时命中次数均为 **0**。

### 3.3 全局验收不变量（编号 `INV-1` ~ `INV-8`，供各用例直接引用）

| 编号 | 不变量定义与判定式 |
| --- | --- |
| `INV-1` | **序列与 Manifest 计数连续性**：`events.seq` 排序后为无空洞 `1..high_water_mark`（`report.sequence_gaps == ()`）；`pending_manifest` 中 `state='VERIFIED'` 的行数等于 `acc_state.commit_seq` 与 `report.commit_seq`，且无遗留 `PENDING` manifest、无残留 `open_intent`（或仅处于用例明确允许的分阶段中间态）。 |
| `INV-2` | **闭合唯一性**：`closures.original_pre_seq` 主键无重复；每行闭合的 `effective_event_seq` 对应 `TERMINAL` 或 `RECOVERY_CLOSURE` 且其 `original_pre_seq` 一致；`report.dangling_pre` 精确等于全部未闭合 `PRE` 的 seq 有序集合。 |
| `INV-3` | **Manifest 哈希链与覆盖**：从 `GENESIS_HASH` 起逐条核对 `prev_commit_hash`，末值等于 `acc_state.head_hash`；每个 Manifest 对象存在、SHA-256 匹配且字节与 `pending_manifest.manifest_body` 完全一致；`records` 中 `seq` 不跨 Manifest 重复且与 `events` 双向覆盖。 |
| `INV-4` | **三组交叉校验**：最终完成态 `report.object_integrity_errors == ()`、`report.manifest_integrity_errors == ()`、`report.closure_integrity_errors == ()`。 |
| `INV-5` | **读取接口门槛**：正常事件 `get_event(seq)["_record"]` 键集合精确等于 13 键（不含 `idempotency_key`）；数据库中该事件行仍存在且存在完整性错误时，`get_event(该seq)` 必抛 `AuditIntegrityError`，`list_events()` 必抛 `AuditIntegrityError` 且不返回部分列表（整行删除 `TI-02c`、全局链头 `TI-05a` 等代码不保证单条拒绝的场景，按对应用例硬断言与观测项执行并披露，见 VG-3 口径）。 |
| `INV-6` | **两阶段恢复判定**：分阶段 1（仅完成 `recover_pending()` / `recover_stale_pres()` 且处理完未闭合 PRE 前）允许因预期内 `dangling_pre` 而 `ok=False`，但 `INV-1`（除 `open_intent` 外）及 `INV-3`、`INV-4` 必须成立；分阶段 2（所有 PRE 配对闭合或恢复闭合后）必须满足 `read_verify().ok is True`。 |
| `INV-7` | **不泄露与脱敏**：`event_json`、对象文件、`VerifyReport.as_dict()` 序列化结果、所有被捕获异常的字符串以及 HTTP 非成功响应体中，均不含 `CANARY_SECRET_`、测试 token 原文、密钥材料或异常堆栈原文；`request_parameter_names` 恒为 `["document_id"]`。 |
| `INV-8` | **不静默降级**：配置 ACC store 时，`JsonLineAuditSink` 不被调用；`product.read` 在 PRE 确认前不读 repository，在成功路径终态确认前不返回 200 或产品数据。 |

### 3.4 验收关口与总体通过判定

本规划采用独立编号 `VG-0` ~ `VG-4`，避免与治理框架其它既有的 G1–G4 审计链关口含义混淆。

| 关口 | 覆盖范围 | 通过条件 |
| --- | --- | --- |
| `VG-0` 授权与隔离准入 | 授权文件核对、环境标识/窗口匹配、detached worktree 与 `a250c59` 一致性、`PYTHONPATH` 与运行目录隔离、合成数据与 token 规则、无外网/无真实库连接自检 | 全部准入断言为 True；任一不满足则整个验证禁止启动，状态记 `BLOCKED` |
| `VG-1` 进程崩溃恢复 | `CR-01` ~ `CR-06` 全部用例 | 全部用例状态为 `PASS`，证据齐全；无依赖人工改库/手工补记才达成的不变量 |
| `VG-2` 并发与 fencing | `CF-01` ~ `CF-05` 全部用例 | 全部安全不变量与 fencing 断言通过；`CF-02` 可用性观测值如实报告（若 Owner 在实施授权中指定了最低成功率指标，则须同时满足该指标） |
| `VG-3` 备份恢复与篡改检测 | `BR-01` ~ `BR-04`、`TI-01` ~ `TI-06` 全部用例 | 所有合法备份恢复完整且可继续写；所有篡改均须满足对应用例规定的硬性检出标准（含 `read_verify()` 检出及用例规定硬断言），无载荷泄露；对于代码不保证单条读取拒绝的场景（如 `TI-02c` 整行删除后 `get_event(k)` 返回 `None` / `list_events()` 返回剩余行、`TI-05a` 全局 `head_hash` 篡改后未受影响事件仍可读），按用例明确列出的观测项披露，不得将局部读取成功解释为全局完整性通过 |
| `VG-4` fail-closed 与回归收尾 | `FC-01` ~ `FC-06` 全部用例；相关测试集回归；全量测试与基线失败披露核对；被测源码树未被修改复核 | `FC` 用例全部 `PASS`；相关 5 个测试文件集合全通过；基线 CRLF 快照差异按披露项单列；源码树哈希与 `a250c59` 100% 一致 |

**用例状态枚举与判定纪律**：

- 用例状态仅取 `PASS` / `FAIL` / `BLOCKED` / `NOT_RUN`。
- `PASS` 必须同时满足：所有硬断言通过、证据文件齐全、`EVIDENCE_SHA256SUMS.txt` 校验匹配、**无需人工修改数据库或对象文件才通过**。凡需要人工修库、人工补写闭合记录或手工覆盖对象才恢复一致的，对应验收关口**不得判定普通 `PASS`**，只能判 `FAIL` 或在残余不影响核心不变量且有完整人工干预披露时判 `PASS_WITH_DISCLOSURE` 并明确列出人工干预项（且须经 Reviewer 复核与 Owner 确认）。
- 任一用例 `FAIL` 或 `BLOCKED`，所属 `VG` 关口不得判普通通过；不得以通过率平均值抵消失败用例。
- 云 WORM、多主机分布式 ACC、真实断电、AP-04 删除流程、AP-05 联合篡改防御等外部/后续项目列入追溯索引，**不计入本阶段完成率分母，也不得列入“已验证通过”清单**。
- 所有次数参数（并发线程数、进程数、循环轮数等）在本工单中给出的为规划基准值；Owner 若调整，须写入实施授权书，执行时以授权书参数为准并记录到 `case_result.json`。

---

## 4. 验证用例明细（执行步骤、预期结果、证据要求、验收标准）

### 4.0 通用证据规范（每个用例均须满足，用例“证据要求”在此基础上补充特有项）

每个用例在 `<VERIFY_ROOT>/evidence/<case_id>/` 下独立保存：

1. `case_result.json`：含 `case_id`、`commit`（固定 `a250c59...`）、`base_commit`（`96ec641...`）、`status`、UTC 起止时间、`os_version`、`python_version`、`sqlite_version`、运行参数与随机种子、逐条 `assertions`（名称 + expected + actual + passed）、`fault_injection_hook`（注入点说明，证明未改产品文件）。
2. `commands.log`：实际执行的命令行、进程 PID、退出码、起止时间；stdout/stderr 全文保存为 `stdout.txt`/`stderr.txt`（先扫描确认不含真实凭据，仅含合成值），若做了脱敏处理须同时保存脱敏说明。
3. 状态快照：用例前后及关键恢复步骤前后的 `acc_state`、`open_intent`、`pending_manifest`（只存 `commit_seq/state/manifest_sha256/created_at` 等非敏感摘要）、`events` 计数与类型分布、`closures` 计数查询结果，统一存为 UTF-8 LF JSON。
4. `report_before.json` / `report_after.json`：`read_verify().as_dict()` 原始输出。
5. `EVIDENCE_SHA256SUMS.txt`：列出该用例目录除自身外所有证据文件**原始磁盘字节**的 SHA-256（统一 UTF-8 LF 生成清单，计算时按文件实际字节计算，不做二次换行转换）。汇总报告生成后再生成全局清单。

---

### 4.1 域一：进程崩溃恢复（CR，对应关口 `VG-1`）

**通用执行方式（CR-01 ~ CR-06 共用）**：监督进程通过 `subprocess.Popen` 启动独立 Python worker，worker 从 `a250c59` 源码导入 `AuditCommitCoordinator` 并打开指定测试库。在目标切点通过运行时包装挂起（写 `READY` 信号文件后自旋等待）。监督进程确认 `READY` 后执行 Windows 强制终止 `taskkill /PID <worker_pid> /F /T`，记录进程退出码（非 0）。恢复阶段由全新的 Python 进程/实例完成。每个用例使用独立新建的数据库与对象目录。

#### CR-01：T0 提交后、事件对象写入前强制终止（残留 `OPEN` intent）

- **执行步骤**：
  1. 创建干净 ACC store（`lease_seconds=30`，`request_lease_seconds=300`），提交 1 对正常 `PRE`+`TERMINAL` 作为基线（`high_water_mark=2`）。
  2. 启动 worker A 提交 `PRE(key="crash-cr01-pre")`，包装 `object_store.put_if_absent`：对 `events/` 前缀键在真正写盘前发出 `READY` 并挂起。
  3. 监督进程强杀 worker A；以新 coordinator 实例直接调用 `append_pre` 尝试新写入（记录是否抛 `RecoveryRequiredError`）；用只读 SQL 检查 `open_intent` 和 `acc_state`。
  4. 以持有当前有效租约的 leader 调用 `recover_pending()`，随后再提交并闭合一对新的 `PRE`/`TERMINAL`（或用配对终态闭合测试用例）使库内 PRE 全部闭合。
- **预期结果**：
  - 强杀后 SQLite 无损坏（`PRAGMA integrity_check` 返回 `ok`）；`open_intent.slot=1` 残留且 `state='OPEN'`，保留序号 `seq=3`，`acc_state.open_intent_id` 非空，`events` 表中不存在 `seq=3`。
  - 恢复前新提交被 `RecoveryRequiredError` 拒绝且不产生任何新行。
  - `recover_pending()` 返回 1 个 `CONTROL_ABORT`（`seq=3`，`status` 对应 `COMMITTED_ABORTED`），释放 open intent；`CONTROL_ABORT` 不伪造业务 `SUCCESS`/`REJECTED` 终态，其 `reason` 为固定字符串 `recovered_open_intent`。
  - 后续新请求继续使用 `seq=4` 及以上，序列最终连续，分阶段 2 满足 `INV-1`~`INV-7` 且 `read_verify().ok is True`。
- **证据要求**：强杀命令与退出码、`READY` 时间戳；强杀后 `open_intent` 与 `acc_state` 快照；`PRAGMA integrity_check` 结果；恢复前 `RecoveryRequiredError` 异常类型与消息；`recover_pending()` 返回对象的 `dataclasses.asdict()` 结果；恢复前后 `VerifyReport.as_dict()` 及 `events` 序号列表。
- **验收标准**：以上全部预期成立；`CONTROL_ABORT` 精确占住保留序号 `3` 且无第二条 `seq=3` 事件；`sequence_gaps == ()`、`control_abort_count == 1`、最终 `read_verify().ok is True`，全程无人工修库。

#### CR-02：事件对象写入完成后、T1 提交前强制终止（孤儿对象与 `CONTROL_ABORT` 共存）

- **执行步骤**：
  1. 新建干净 store，先写入一对基线 `PRE`+`TERMINAL`。
  2. 启动 worker 提交 `PRE(key="crash-cr02-pre")`；在 `put_if_absent` 包装中**先调用真实 `put_if_absent` 写入事件对象并核对返回值 SHA-256**，再发出 `READY` 并挂起，使进程在进入 T1 前被强杀。
  3. 监督进程强杀 worker，记录对象目录中已存在的事件对象相对路径、字节数与 SHA-256。
  4. 新进程获取当前领导权并执行 `recover_pending()`；读取对象目录清单，核对原事件对象与 `CONTROL_ABORT` 对象并存情况；随后提交并闭合后续测试 `PRE`/`TERMINAL`。
- **预期结果**：
  - 强杀后 SQLite `events` 表无保留 `seq` 行，但对象目录存在该事件对象文件；单飞行槽仍阻塞新提交（`RecoveryRequiredError`）。
  - `recover_pending()` 在保留的 `seq` 写入 `CONTROL_ABORT`，不删除、不覆盖也不篡改已存在的孤儿事件对象（孤儿对象恢复前后字节 SHA-256 完全相等）。
  - `CONTROL_ABORT` 载荷含 `original_object_key`（指向该孤儿对象键）与 `reason="recovered_open_intent"`；`read_verify()` 不把孤儿对象误报为缺失或错误，最终 `read_verify().ok is True`。
- **证据要求**：孤儿对象路径、`object_key`、强杀后 SHA-256 与恢复后 SHA-256 对照表；对象目录全量文件列表；`CONTROL_ABORT` 经 `get_event(seq)` 读取并验证的返回内容（仅合成测试字段）；`read_verify()` 前后报告。
- **验收标准**：孤儿对象 SHA-256 前后 100% 一致且未被覆盖；`CONTROL_ABORT` 唯一且序列连续；`INV-1`~`INV-7` 在最终态全部通过。

#### CR-03：T1 提交后、Manifest 物化前强制终止（`PENDING` manifest 从事务日志恢复）

- **执行步骤**：
  1. 新建干净 store。启动 worker 提交 `PRE(key="crash-cr03-pre")`，包装 `coordinator._materialize_and_confirm`：进入该方法时直接发出 `READY` 并挂起（确保 T1 已提交、`pending_manifest.state='PENDING'`、open_intent 为 `COMMITTED_MANIFEST_PENDING`、Manifest 对象尚未写入）。
  2. 监督进程强杀 worker。新进程查询 `pending_manifest` 与对象目录确认 `PENDING` 状态及 `commits/00000000000000000001.json` 不存在。
  3. 当前 leader 调用 `recover_pending()`；检查 Manifest 对象是否已物化、`pending_manifest.state` 与 `acc_state.head_hash`；**在尚未闭合该 PRE 时**记录一次 `read_verify()`；随后写入配对 `TERMINAL` 闭合该 PRE，再记录最终 `read_verify()`。
- **预期结果**：
  - 强杀后存在 `PENDING` manifest 与 `COMMITTED_MANIFEST_PENDING` intent，`events` 表**已有**该 `PRE` 行（与 CR-01 的本质区别），新提交抛 `RecoveryRequiredError`。
  - `recover_pending()` 从 SQLite 事务日志中的 `manifest_body` 物化出 `commits/{commit_seq:020d}.json` 并确认 `state='VERIFIED'`，释放 open intent，`head_hash` 与该 Manifest 摘要一致。
  - 阶段 1 `read_verify()` 满足 `sequence_gaps == ()` 且三组 integrity_errors 全空，但因该 `PRE` 尚未闭合，`dangling_pre == (1,)` 且 `report.ok is False`（精确符合 INV-6，不将 `dangling_pre` 误判为恢复失败）。
  - 写入配对 `TERMINAL` 后 `dangling_pre == ()`、`read_verify().ok is True`。
- **证据要求**：T1 后 `pending_manifest.state` 与 `events` 行存在性 SQL 结果；Manifest 对象物化前后的存在性与 SHA-256；`recover_pending()` 返回结果；阶段 1 与阶段 2 两份 `VerifyReport.as_dict()`；新增 `TERMINAL` 的 `AppendResult`。
- **验收标准**：Manifest 对象字节与 SQLite `manifest_body` UTF-8 字节完全一致；`state='VERIFIED'`；阶段 1 的 `dangling_pre` 与 `ok` 精确符合上述预期、阶段 2 `ok is True`；`prev_commit_hash` 链完整（`INV-3`）。

#### CR-04：Manifest 对象已写入、SQLite 确认前强制终止（同哈希对象幂等确认）

- **执行步骤**：
  1. 新建干净 store 并提交一对正常基线。
  2. 启动 worker 提交 `PRE(key="crash-cr04-pre")`；在 `_materialize_and_confirm` 内层对象写入之后、SQLite confirm 之前挂起（实现方式：包装 `object_store.put_if_absent`，当键以 `commits/` 开头时先执行真实写入，随后发出 `READY` 并挂起）。
  3. 监督进程强杀 worker；记录已写入 Manifest 对象的路径与 SHA-256，确认 SQLite 中 `pending_manifest.state` 仍为 `PENDING` 且 `acc_state.head_hash` 尚未更新为该 Manifest 哈希。
  4. 新进程调用 `recover_pending()`；再次调用一次 `recover_pending()` 验证幂等；提交并闭合配对 `TERMINAL`。
- **预期结果**：
  - 恢复时检测到 Manifest 对象已存在且 SHA-256 与 `manifest_sha256` 相同，走幂等确认路径而非覆盖或冲突（不抛 `ObjectConflictError`）；`pending_manifest.state` 变为 `VERIFIED`，`acc_state.head_hash` 更新为该摘要，`open_intent` 清除。
  - 第二次 `recover_pending()` 不重复生成记录、不改变 `head_hash` 与 `commit_seq`；最终 `INV-1`~`INV-7` 与 `read_verify().ok is True`。
- **证据要求**：强杀后 Manifest 对象 SHA-256 与 SQLite `pending_manifest.manifest_sha256` 对照；`acc_state.head_hash` 变化前后值；两次 `recover_pending()` 返回结果；Manifest 对象字节前后哈希比对。
- **验收标准**：未抛对象冲突、Manifest 对象字节未变；`head_hash` 链连续；`INV-1`~`INV-7` 与最终 `ok is True` 全部满足。

#### CR-05：已提交 `PRE` 后请求进程强杀，过期前后两阶段恢复闭合（绝不伪造 `SUCCESS`/`REJECTED`）

- **执行步骤**：
  1. 构造 `request_lease_seconds` 较短的隔离实例（如 `60` 秒，或使用参数 `now` 精确控制时钟以避免依赖真实 sleep），提交若干正常已闭合对后，单独提交 1 个 `PRE`（记录 `seq_pre` 和 JSON 中的 `lease_expires_at`）后强杀 worker。
  2. 新实例在租约未到期时点（`t_before = lease_expires_at - 1`）调用 `recover_stale_pres(now=t_before)`。
  3. 在租约到期时点（`t_after = lease_expires_at + 1`）调用 `recover_stale_pres(now=t_after)`；紧接着再次以相同时点调用 `recover_stale_pres(now=t_after)` 验证幂等；最后对同一 `seq_pre` 尝试 `append_terminal` 迟到终态。
- **预期结果**：
  - 租约未到期时 `recover_stale_pres` 返回空列表，不写任何闭合，`dangling_pre` 仍包含 `seq_pre`。
  - 租约到期后生成**唯一** `RECOVERY_CLOSURE`，其 `terminal_status='INTERRUPTED'`、`closure_type='RECOVERY_CLOSURE'`、`reason='pre_lease_expired'`、`closure_source='lease_expired'`，绝不写成 `SUCCESS` 或 `REJECTED`；`closures.original_pre_seq` 仅 1 行。
  - 第二次 `recover_stale_pres` 返回空列表（无重复闭合）；随后迟到的 `append_terminal` 触发闭合冲突保护（抛 `ClosureConflictError` 或按 `_precheck_closure` 规则生成 `CONFLICT` 事件并抛带 `conflict_seq` 的 `ClosureConflictError`），原有效 `RECOVERY_CLOSURE` 不被覆盖。
  - 最终 `read_verify().ok is True`（若有冲突测试产生的 `CONFLICT` 记录也须通过 `read_verify` 校验）。
- **证据要求**：`lease_expires_at` 与三次调用所用 `now` 参数值；三次返回的 `AppendResult` 序列化；`RECOVERY_CLOSURE` 的 `get_event()` 全字段（含 `_record.terminal_status`、`closure_type`、`original_pre_seq`）；`closures` 表行快照；迟到终态的异常类型与 `conflict_seq`（如有）；最终 `VerifyReport`。
- **验收标准**：到期前 0 闭合；到期后恰好 1 个有效闭合且 `terminal_status == 'INTERRUPTED'`、`event_type == 'RECOVERY_CLOSURE'`；重复调用与迟到终态均未产生第二有效闭合；`INV-1`~`INV-7` 通过。

#### CR-06：崩溃恢复后的幂等重试与同键异载荷冲突（跨进程重启边界）

- **执行步骤**：
  1. worker A 以固定 `idempotency_key="SYNTH-WP06-CR06-key"` 提交 `PRE` 成功提交（T1-M `VERIFIED`）后，在模拟“响应返回给客户端前”挂起并被监督进程强杀（通过包装 worker 内 `append_pre` 返回后的通知点）。
  2. 新进程 B 先执行 `recover_pending()`（预期无遗留项）与 `read_verify()`，再用**完全相同**的 `idempotency_key` 和完全相同的内容参数调用 `append_pre`。
  3. 进程 B 随后用**相同** `idempotency_key` 但**不同**业务内容（`append_pre` 的可变内容参数为不同 `correlation_id` 或不同 `caller_client_id`；`append_pre` 本身不接收 `reason` 参数，PRE 的 `reason` 固定为 `request_started`）调用 `append_pre`。
- **预期结果**：
  - 步骤 2 返回既有事件的 `seq` 与 `commit_seq` 且 `reused is True`，`events` 行数与 `high_water_mark` 不增加、对象目录不新增文件。
  - 步骤 3 抛 `IdempotencyConflictError`，不写入新事件或 `CONFLICT`（幂等冲突按原接口语义抛出，不生成部分记录）。
  - `read_verify().ok is True`（前提：本用例不含未闭合 PRE——步骤 2 重放后应立即提交配对 `TERMINAL` 再执行最终 `read_verify`）。
- **证据要求**：worker A 首次提交的客户端可见日志与对象目录快照；重放返回的 `AppendResult`（含 `reused=True`）；重放前后对象文件数量与 SHA-256 清单；步骤 3 异常类型；最终 `VerifyReport`。
- **验收标准**：重放 `reused is True` 且 `seq` 不变；新增对象数为 0；异载荷重放抛 `IdempotencyConflictError` 且无副作用；`INV-1`~`INV-7` 全过。

---

### 4.2 域二：并发与 fencing（CF，对应关口 `VG-2`）

#### CF-01：单机多线程并发提交与同一 PRE 闭合竞争

- **执行步骤**：
  1. 在同一 `AuditCommitCoordinator` 实例上使用 `ThreadPoolExecutor(max_workers=16)`，提交 64 对独立 `PRE`→配对 `TERMINAL`（共 128 个事件），线程内保证本请求的 `TERMINAL` 在自己的 `PRE` 之后提交。
  2. 再单独提交 1 个目标 `PRE`，随后用 16 个线程并发对其提交不同提案的 `append_terminal`（不同 `idempotency_key`、不同 `outcome`/`reason`），另用 8 个线程以**相同** `idempotency_key` 和**相同**内容重放其中一个获胜提案。
  3. 对结果做全局 SQL、`get_event()` 与 `read_verify()` 核验。
- **预期结果**：
  - 64 对独立请求全部成功，全局 `seq` 恰为 `1..128`（另加目标 PRE 与冲突记录整体连续），任意一对中 `terminal.seq > pre.seq`，`commit_seq` 与 `VERIFIED` Manifest 数一致。
  - 目标 `PRE` 在 `closures` 表中恰有 1 行有效闭合；同键同内容重放全部返回同一 `seq` 且除首发外 `reused=True`。
  - 不同提案中的落败者抛出 `ClosureConflictError`（兼容 `_precheck_closure` 写 `CONFLICT` 后抛带 `conflict_seq` 异常、以及 T0 竞态直接抛 `ClosureConflictError` 两种代码路径，须分别统计计数）；`CONFLICT` 行的 JSON `original_pre_seq` 指向目标 PRE（注意其 SQL 列 `events.original_pre_seq` 为 `NULL`），原有效闭合不被覆盖。
  - 最终 `read_verify().ok is True` 且满足 `INV-1`~`INV-7`。
- **证据要求**：各线程提交结果（成功 `seq`/`commit_seq`/`reused` 或异常类型/`conflict_seq`）原始 JSONL 记录；线程池参数；排序后全量 `seq` 集合与连续性校验摘要；目标 `PRE` 的 `closures` 行与关联终态/冲突记录清单；最终 `VerifyReport`。
- **验收标准**：`sequence_gaps == ()`、`high_water_mark == event_count`（全部已提交事件序号无重无洞）、`INV-2` 成立（目标 PRE 有效闭合数严格等于 1）；所有同键重放指向同一 `seq`；无任何两个线程把对方结果误标为自身新写入；最终 `read_verify().ok is True`。

#### CF-02：单机多进程共享本地 SQLite 与对象目录的跨进程并发（同 `leader_id`）

- **执行步骤**：
  1. 监督进程先在主进程创建 store 并获得领导权（显式 `leader_id="SYNTH-SHARED-LEADER"`，`lease_seconds` 足够覆盖测试窗口，如 `120` 秒）。
  2. 启动 `4` 个独立 OS 子进程（worker 脚本以相同 `db_path`、相同对象目录、相同显式 `leader_id="SYNTH-SHARED-LEADER"` 构造 `AuditCommitCoordinator`）。每个子进程尝试提交 `8` 对 `PRE`/`TERMINAL`（共计划 32 对 = 64 个事件）。
  3. 子进程对 `RecoveryRequiredError` 采用有界退避重试（如最多 20 次、每次退避 `0.05s * attempt` 并设总截止时间），每次尝试与异常均写入各自独立日志（不得由子进程自行调用 `recover_pending()` 清理他人的意图，除非单飞槽残留超过超时阈值且持有当前 leader 租约——本用例默认禁止子进程私自 abort 他人 intent）。
  4. 并发结束后，由主进程统一检查是否还有残留 `open_intent`（正常情况下已自行完成；若有异常残留须如实记录并仅在分析原因后由主 leader 走 `recover_pending()`），最后核验全部记录与 `read_verify()`。
- **预期结果**：
  - **安全性硬标准**：跨进程并发下 `events.seq` 无重复、无空洞；无未完成的半提交 T1 行；无重复闭合；Manifest 链完整。
  - **跨进程单飞行行为如实记录**：由于进程间不共享 `threading.RLock` 且 T0 后单飞行槽占位，子进程之间可能观察到 `RecoveryRequiredError`；所有被拒绝的尝试在 SQLite 中均**不留下部分 `events` 行、不推进 `high_water_mark`**（或仅留下可被完整解释的自身单次尝试，不允许一次拒绝留下多行）。
  - 在客户端有界重试策略下，规划基准预期 32 对请求最终全部完成（64 事件全部闭合，`dangling_pre == ()`）；若因 20 次重试上限出现未完成请求，不得改库掩盖，按未完成请求数如实记入 `case_result.json` 并判观测项结果。
- **证据要求**：4 个子进程各自的 PID、启动/退出码、每次尝试的 `(request_id, attempt, outcome, seq, exc_type, monotonic_ts)` 日志；跨进程时钟仅使用同一监督机单调钟 `time.monotonic()` 做相对间隔参考；总 `RecoveryRequiredError` 次数与最大连续重试次数；被拒绝尝试前后的 `high_water_mark` 变化抽样核验；最终 `VerifyReport`。
- **验收标准**：
  - 硬标准（一票否决）：`INV-1`（完成后无残留 intent/manifest 且序列无洞）、`INV-2`、`INV-3`、`INV-4` 及 `INV-7` 全部满足；任何一次抛 `RecoveryRequiredError` 后未伴随半成品 `events` 行提交。
  - 完成率判据：基准配置下 32 对请求全部闭合（`dangling_pre == ()` 且最终 `read_verify().ok is True`）。若未达 32 对且并非代码安全不变量破坏，须在报告中单列为并发可用性限制，用例总判定为 `FAIL`（可用性指标未达规划基准）并附完整重试统计，不得改写成“安全通过即整体 PASS”。
  - 报告结论必须注明：“本结果仅覆盖单机多进程共享同一 SQLite 文件，不代表多主机分布式 ACC”。

#### CF-03：不同 `leader_id` 租约互斥、到期接管与旧 leader fencing

- **执行步骤**：
  1. 实例 L1 以 `leader_id="SYNTH-L1"`、`lease_seconds=10` 初始化并提交一对已闭合记录，记录 `fencing_token`（记为 `T1`）和 `lease_expires_at`。若选用受控 `now` 参数构造时间，应保证推进后的租约时间戳位于真实系统时钟 `time.time()` 的未来（推荐以 `time.time()` 当前值加上偏移量作为受控基准），以便步骤 4 直接依赖默认系统时钟。
  2. 在 L1 租约未到期时构造实例 L2（`leader_id="SYNTH-L2"`，同库同对象目录），尝试 `L2.acquire_leadership()`（默认时钟）与 `L2.append_pre(...)`（不传 `now`），记录异常类型；读取 `acc_state` 证明当前 `leader_id` 仍为 L1、`fencing_token` 保持 `T1`。
  3. 调用 `L2.acquire_leadership(now=t_expire)`（`t_expire = 原 lease_expires_at + 1`）在 L1 租约过期后接管领导权；随后 L2 调用 `recover_pending(now=t_expire+0.5)`（若步骤 1 后已由 L1 预先制造一个挂起的 `OPEN` intent 则在此清理并写 `CONTROL_ABORT`，否则保持干净库直接验证 fencing；是否预置 OPEN intent 须在证据中明确记录）。
  4. L2 提交 1 个 `PRE`（记为 `seq_l2_pre`），**暂不提交其配对 `TERMINAL`**（确保该 PRE 处于未闭合状态，使后续 L1 的 `append_terminal` 不会先被 `_precheck_closure` 的已闭合冲突检查拦截，而是进入 T0 的 `_ensure_leader` 领导校验）。在 L2 提交完成且当前库中 `open_intent` 已释放的状态下，用旧实例 L1 **不传 `now` 参数**依次直接调用：
     - `L1.append_pre(idempotency_key="SYNTH-WP06-CF03-L1-pre", operation="product.read", correlation_id="SYNTH-WP06-CF03-L1-pre-corr")`；
     - `L1.append_terminal(original_pre_seq=seq_l2_pre, idempotency_key="SYNTH-WP06-CF03-L1-term", operation="product.read", correlation_id="SYNTH-WP06-CF03-L1-term-corr", outcome="success", reason="read_succeeded", status_code=200)`；
     - `L1.acquire_leadership()`。
     调用后立即读取 SQLite 断言无新增 `events` 行、无新增对象文件、`acc_state` 的 `leader_id`/`fencing_token`/`open_intent_id` 未变，且未留下 L1 产生的 `open_intent`。随后由 L2 对该 `seq_l2_pre` 提交配对 `TERMINAL` 完成闭合。
- **预期结果**：
  - 步骤 2 中 L2 `acquire_leadership` 与 `append_pre` 均抛 `NotLeaderError`，L2 未写入任何事件或对象，`fencing_token` 保持 `T1`，`acc_state.leader_id` 仍为 `SYNTH-L1`。
  - 步骤 3 中 L2 租约过期后接管成功，返回新 `fencing_token`（记为 `T2`）严格大于 `T1`（规划基准下等于 `T1 + 1`），`acc_state.leader_id` 变为 `SYNTH-L2`；若接管时存在旧 OPEN intent，L2 先经 `recover_pending` 写 `CONTROL_ABORT`（占住旧保留 `seq`、不覆盖旧记录），随后新提交使用后续连续 `seq`。
  - 步骤 4 中 L1 的三次调用（`append_pre`、`append_terminal`、`acquire_leadership`，均不传 `now`）均因 `acc_state.leader_id != L1.leader_id`（及当前租约有效）在 T0 `_ensure_leader` 处抛 `NotLeaderError`，不进入对象写入与 T1，因此 `events` 行数、对象目录文件数与 `open_intent` 均无变化，也不生成孤儿对象或 `CONFLICT` 记录。若传入 `now` 也不违反接口签名（`a250c59` 中 `append_pre` 第 367 行、`append_terminal` 第 410 行均支持 `now: float | None = None`），但本用例按上述规定不传 `now` 以减少时钟变量。
- **证据要求**：受控时间参数（如有）与调用前真实 `time.time()` 记录；步骤 1/2/3/4 各阶段的 `acc_state`（`leader_id`、`lease_expires_at`、`fencing_token`、`open_intent_id`）快照；L1 三次调用时 `lease_expires_at > time.time()` 的前置断言值；L1/L2 各次调用的异常类型与完整消息（确认类型为 `NotLeaderError` 而非 `ClosureConflictError` 或 `TypeError`）；L1 调用前后 `events` 行数、最大 `seq` 与对象目录全量文件 SHA-256 清单差值对照（差值必须为 0）；L2 后续闭合 `seq_l2_pre` 的终态 `AppendResult`；最终 `VerifyReport`。
- **验收标准**：L2 接管后 `leader_id` 为 `SYNTH-L2` 且 `fencing_token` 严格递增（`T2 > T1`）；步骤 2 与步骤 4 中 L2/L1 的非授权调用 100% 抛出 `NotLeaderError`（L1 的 `append_terminal` 若误抛 `ClosureConflictError` 说明测试 PRE 选取不当或接口走了错误分支，用例判 `FAIL` 并检查夹具）；旧 leader L1 在 L2 持有效租约期间写入成功次数为 0、新增对象文件数为 0；`sequence_gaps == ()`；最终所有 PRE 均闭合且 `read_verify().ok is True`（若有跨 leader `CONTROL_ABORT` 也正常通过全部交叉校验）。

#### CF-04：同 `leader_id` 跨 fencing epoch 接续旧 intent 的 T1 拒绝（FIX1 防护的环境级复验）

- **执行步骤**：
  1. 实例 A 使用显式 `leader_id="SYNTH-SAME-LEADER"`、`lease_seconds=5` 启动 worker 进程，提交一个 `PRE` 并在 `put_if_absent` 中**真实写入事件对象后**发出 `T0_DONE` 信号并挂起（此时 T0 已落库，`open_intent.fencing_token` 为旧 token `F1`，尚未执行 T1）。
  2. 监督进程保持 worker 进程存活（不杀进程，模拟旧 epoch 挂起后唤醒）并推进时间：在另一个协调实例上以相同 `leader_id="SYNTH-SAME-LEADER"` 于 `now = lease_expires_at + 1` 调用 `acquire_leadership` 使租约重建且 `fencing_token` 变为 `F2 = F1 + 1`（记录此时 `acc_state` 与 `open_intent.fencing_token`）。
  3. 监督进程写入放行信号，允许 worker 中 `put_if_absent` 返回并继续执行 **T1**。捕获 worker 侧 `append_pre` 的最终结果或异常。
  4. worker 结束后，由当前有效 leader 执行 `recover_pending(now=...)` 清理旧 OPEN intent，再提交一对正常记录并验证全库。
- **预期结果**：
  - 步骤 2 后 `acc_state.fencing_token`（`F2`）严格大于 `open_intent.fencing_token`（`F1`）。
  - 步骤 3 中 worker 的 T1 显式比较 `open_intent.fencing_token == token` 失败，抛 `NotLeaderError` 且异常消息含 `fencing epoch`；T1 被回滚：`events` 表中**没有** `seq` 等于该 intent 保留序号的业务行，`pending_manifest` 中也没有对应的新 `VERIFIED` manifest，旧 `open_intent` 仍保持 `OPEN` 等待恢复。
  - 步骤 4 中 `recover_pending()` 将该残留 `OPEN` intent 以 `CONTROL_ABORT` 闭合在保留的 `seq` 上（`CONTROL_ABORT` 自身提交使用当前有效 leader 与 `F2` token），最终库内无空洞、后续事件正常提交，`read_verify().ok is True`。
- **证据要求**：`F1` 与 `F2` 快照值；worker 恢复放行前后的 monotonic 时间戳、T1 抛出的异常类型与完整消息字符串（含 `fencing epoch` 断言）；T1 失败后 `events`/`pending_manifest`/`open_intent` 三表 SQL 快照；`recover_pending()` 写入的 `CONTROL_ABORT` 的 `get_event` 验证结果；最终 `VerifyReport`。
- **验收标准**：必须实际抛出 `NotLeaderError` 且消息匹配 `fencing epoch`（若未抛错或 T1 已写入 `events` 行则立即判 `FAIL`）；T1 回滚无部分落库；旧保留 `seq` 最终由 `CONTROL_ABORT` 无洞闭合；`INV-1`~`INV-7` 通过。

#### CF-05：闭合竞争中的幂等重放、`CONFLICT` 记录与异常分支精确核验

- **执行步骤**：
  1. 先提交 1 个正常 `PRE`（`seq_pre`），随后用固定参数成功写入 1 个终态 T_win（`idempotency_key="SYNTH-WP06-CF05-win"`, `outcome="success"`, `status_code=200`, `reason="read_succeeded"`）。
  2. 再提交第 2 个 `PRE` 用于纯并发竞争（`seq_pre2`）：同时从 4 线程发起 3 组不同载荷提案（不同 key）以及多线程相同 key 重放。
  3. 对 `seq_pre` 分别执行：(a) 完全相同的 key + 相同参数再次 `append_terminal`；(b) 不同 key + 不同 `outcome`（如 `rejected`）调用 `append_terminal` 捕获异常；读取异常对象的 `conflict_seq` 并用 `get_event(conflict_seq)` 查看该 `CONFLICT` 记录。
- **预期结果**：
  - 对已闭合 `seq_pre`：相同 key + 相同参数返回 T_win 原记录（`reused=True`、`seq` 与 T_win 一致），不新增事件；不同提案抛 `ClosureConflictError` 且 `conflict_seq` 指向刚提交、可正常通过 `get_event(conflict_seq)` 交叉校验的 `CONFLICT` 事件。
  - `CONFLICT` 事件的 `get_event()` 返回顶层含 `original_pre_seq == seq_pre`、`existing_closure` 摘要和 `rejected_event_type == 'TERMINAL'`，而 `_record.original_pre_seq is None`（与实现保护规则一致）。
  - 对并发竞争的 `seq_pre2`：最终 `closures` 恰 1 行；并发落败分支兼容两类（带 `conflict_seq` 的预检冲突、或不带 `conflict_seq` 的 T0 唯一键冲突），两类次数之和等于不同提案落败总数；所有闭合和冲突记录均通过完整性交叉校验。
- **证据要求**：T_win 与重放返回的完整 `AppendResult` 对照；`ClosureConflictError` 实例的 `str(e)`、`args` 与 `conflict_seq` 属性值；`get_event(conflict_seq)` 完整 JSON；`seq_pre2` 竞争矩阵（线程编号、key 哈希或合成编号、结果类型、`seq`、`conflict_seq`）；`closures` 查询结果；最终 `VerifyReport`。
- **验收标准**：同键重放 0 新增事件；异提案 0 覆盖有效闭合；`CONFLICT` 事件字段与 `_record` 规则 100% 匹配上述预期；`seq_pre` 和 `seq_pre2` 的有效闭合行数均严格为 1；最终 `read_verify().ok is True`。

---

### 4.3 域三：备份恢复（BR，对应关口 `VG-3`）

#### BR-01：静止点成对一致性备份、哈希清单核对与恢复后持续写入

- **执行步骤**：
  1. 在源库中生成多样化已提交状态：若干正常 `PRE`+`TERMINAL`（含 `success` 200 与业务拒绝 `rejected` 403）、1 个认证前未配对 `TERMINAL`、1 个 `RECOVERY_CLOSURE`（`INTERRUPTED`）及若干幂等重放（不产生冗余行）。确保所有 `PRE` 均已闭合（源库 `read_verify().ok is True`）。
  2. 在静止窗口停止一切写入：使用 Python `sqlite3` 在线备份 API（`source_conn.backup(target_conn)`）将数据库导出到 `<backup_dir>/acc.sqlite3`；同时把对象目录完整复制到 `<backup_dir>/objects`（若含 WAL 模式文件，确认备份后的 `acc.sqlite3` 单文件可独立打开且 `PRAGMA integrity_check == 'ok'`）。
  3. 生成备份包逐文件 SHA-256 清单与关键计数摘要；在全新恢复目录 `<restore_dir>` 恢复 DB 与对象目录，以**不同路径**（验证无硬编码绝对路径依赖）新建 `AuditCommitCoordinator`。
  4. 对恢复库执行 `recover_pending()` 和 `read_verify()`；遍历全部 `seq` 调用 `get_event(seq)` 与源库结果逐一比对，并比对对象目录每个文件相对路径与 SHA-256。
  5. 在恢复库上继续提交 1 对 `PRE`+`TERMINAL` 并做 `read_verify()`；反向验证原源库未被恢复库写入污染（源库文件 SHA-256 或数据快照不变）。
- **预期结果**：
  - 恢复库的 `high_water_mark`、`commit_seq`、`head_hash`、各类事件计数、`retention_until` 元数据与源库完全一致；`recover_pending()` 返回空列表（无待恢复项）且不改变库状态。
  - 所有 `get_event(seq)`（含 `_record` 全部 13 字段）与源库逐字段相等；对象目录文件相对路径集合相同且每个文件 SHA-256 100% 一致；`read_verify().ok is True`。
  - 恢复后继续写入的新 `PRE.seq == 原 high_water_mark + 1`，其 Manifest `prev_commit_hash` 等于源库最后的 `head_hash`，哈希链无缝延长。
- **证据要求**：备份方式说明与 SQLite 版本、`PRAGMA integrity_check` 输出；备份包 `BACKUP_SHA256SUMS.txt`；源/恢复两侧 `VerifyReport` 与对象文件 SHA-256 对照表（`objects_compare.json`）；逐 `seq` 比对差异计数（必须为 0）；恢复后新写入的 `AppendResult` 与新 Manifest 的 `prev_commit_hash` 值；源库前后快照哈希。
- **验收标准**：逐事件与逐对象差异数为 0；`read_verify().ok is True` 且满足 `INV-1`~`INV-7`；恢复后续写序号与 `prev_commit_hash` 精确衔接；原源库未被改动。

#### BR-02：含未闭合 `PRE`（租约未到期）备份的如实恢复与后续到期闭合

- **执行步骤**：
  1. 源库构造 `dangling_pre` 场景：提交若干已闭合对，再提交 1 个未闭合 `PRE`（`request_lease_seconds` 设大或用受控 `now` 使其租约在未来才到期），记录源库 `read_verify()`（此时 `ok=False`、`dangling_pre=(pre_seq,)`）。
  2. 在静止窗口执行 BR-01 的成对备份并恢复到全新目录；恢复实例先调用 `recover_pending()`（应返回空，因为这是已提交 PRE 的未闭合状态而非未完成 ACC 意图），再读取 `read_verify()`。
  3. 用受控 `now = lease_expires_at + 1` 调用恢复库的 `recover_stale_pres(now=...)`；随后再次 `read_verify()`。
- **预期结果**：
  - 恢复库如实保留该未闭合 `PRE`，不丢失也不擅自提前闭合；`recover_pending()` 返回空列表（不将其误当作 `OPEN` intent 中止）。
  - 恢复后未到期时点 `dangling_pre` 与源库备份时完全一致（`(pre_seq,)`），`read_verify().ok is False`（如实暴露未闭合 PRE）；`INV-4` 三组完整性错误仍全空。
  - 到期执行 `recover_stale_pres()` 后生成唯一 `INTERRUPTED` 恢复闭合，`dangling_pre == ()`、`read_verify().ok is True`。
- **证据要求**：备份时点源库与恢复后 `dangling_pre`、未闭合 `PRE` 的 `get_event()` 内容对照；`recover_pending()` 返回空列表的证明；到期恢复前后 `VerifyReport`；生成的 `RECOVERY_CLOSURE` 字段核验表。
- **验收标准**：`dangling_pre` 集合备份前后完全相等；未到期时恢复未擅自生成闭合；`recover_pending()` 未错误 abort 已提交 PRE；到期后唯一闭合且最终 `ok is True`。

#### BR-03：跨时间点错配恢复（DB 与对象目录非同一时点配对）检测与拒绝读取

- **执行步骤**：
  1. 在时间点 t1 复制对象目录快照 `obj_t1`（包含前 K 个事件及 Manifest）和 SQLite 快照 `db_t1`。
  2. 继续写入 M 个新事件/Manifest（t2 时刻），再备份得到 `db_t2`（不备份对应新对象）与 `obj_t2`（含新对象，但配合**回退后的旧 DB** `db_t1` 测试另一种错配：若 `obj_t2` 是超集，另制作 t1.5 中间对象目录或删除部分对象文件来构造缺对象场景）。
  3. 在恢复目录 A 组合 `(db_t2, obj_t1)`（DB 新于对象目录，缺少新对象文件）；在恢复目录 B 组合 `(db_t1, 仅含部分子集的对象目录)` 或跨库混用另一实例的对象目录（制造 Manifest 字节存在但摘要不匹配/引用错配）。
  4. 对恢复目录 A、B 分别构造 coordinator 并执行 `read_verify()`、`get_event(受影响seq)` 与 `list_events()`；同时记录服务开放前 SOP 门禁（若 `read_verify().ok is False` 则判定恢复门禁不通过、不开放业务流量）的执行结果。
- **预期结果**：
  - 两种错配下 `read_verify().ok` 均为 `False`，并在对应错误列表中给出可定位的错误标签（缺对象进入 `object_integrity_errors` 或 manifest 对象缺失提示；manifest 摘要/字节不一致进入 `manifest_integrity_errors`）。
  - 对缺失或被篡改对象的 `seq` 调用 `get_event(seq)` 抛 `AuditIntegrityError`；`list_events()` 抛 `AuditIntegrityError` 不返回任何部分结果。
  - 恢复门禁正确阻断开放（不进入正常 `product.read` 业务服务流程）。
- **证据要求**：A/B 目录各自组合的源时间点标签、文件数、缺失对象键列表；`VerifyReport.as_dict()` 中三类错误字段（完整记录，其中不含业务值）；`get_event`/`list_events` 捕获的异常类型与消息；门禁判定结果布尔值。
- **验收标准**：两种错配 `read_verify().ok` 均严格为 `False` 且错误列表非空；受影响事件 `get_event` 100% 抛 `AuditIntegrityError`；`list_events()` 不返回部分列表；门禁未放行。

#### BR-04：恢复后的 write-once 不可覆盖语义与保留元数据只读性

- **执行步骤**：
  1. 使用 BR-01 恢复后的库与对象目录，随机抽取 3 个已存在的事件对象与 1 个 Manifest 对象键（`object_key`），记录其原始字节和 SHA-256。
  2. 通过 `LocalImmutableObjectStore.put_if_absent(key, original_bytes)` 重写同键同字节内容；再尝试 `put_if_absent(key, original_bytes + b" ")` 写入同键不同字节（捕获异常）。
  3. 检查 `events` 行数、对象目录文件哈希清单、`retention_days` 与 `retention_until` 是否在上述操作后保持不变；调用 `list_retention_due(now=未来极远时间戳)` 验证只读返回到期记录且不触发删除。
- **预期结果**：
  - 同键同字节 `put_if_absent` 幂等成功（返回 ref 的 sha256 与原来一致），文件内容字节未变；同键异字节抛 `ObjectConflictError`（且 `ObjectConflictError` 是 `AuditIntegrityError` 子类），磁盘文件内容未被覆盖。
  - 所有已存对象文件 SHA-256 与恢复前一致；`list_retention_due` 即使传入未来时间戳返回了全部记录，数据库行数和对象文件数量也保持不变（验证不自动删除、不实现保留期到期清理）。
- **证据要求**：测试前后对象目录全量 SHA-256 清单对照；两次 `put_if_absent` 的返回或异常类型；`events` 行数与文件数前后值；`list_retention_due` 返回条数与调用后剩余条数对照；`INV-7` 脱敏检查。
- **验收标准**：任何已存在对象的原始字节未被覆盖；同键异字节必抛 `ObjectConflictError`；`list_retention_due` 前后对象/事件数量差为 0（确认未发生自动清理，AP-04 边界不被误改）。

---

### 4.4 域四：完整性篡改注入（TI，对应关口 `VG-3`）

**通用单因子隔离规则**：每个 TI 子用例必须从同一份干净备份独立克隆出新的临时目录后执行，**一次只注入一种篡改**，避免多错叠加掩盖定位；篡改前先 `chmod` 赋予临时文件写权限并记录（模拟主机本地文件访问能力，同时保留“非管理员协同篡改对象”的单边篡改威胁模型边界，即 AP-05 边界说明）。所有篡改失败信息均须核对是否泄露载荷。

#### TI-01：不可变对象文件篡改（事件对象改写、事件对象删除、Manifest 对象改写）

- **执行步骤**（3 个独立克隆子用例 TI-01a / 01b / 01c）：
  1. 在干净库上准备至少 3 对 `PRE`+`TERMINAL`（多 Manifest），先运行 `read_verify()` 确认基线 `ok=True`。
  2. `01a`：选取 `seq=k` 的事件对象文件，改写其中合法 JSON 字段（如把 `reason` 替换为含 `CANARY_SECRET_TI01A` 的不同值）写回磁盘；`01b`：删除 `seq=k` 的事件对象文件；`01c`：改写 `commits/00000000000000000002.json` 的字节（改变其中 `records` 内容）。
  3. 重新打开 coordinator 执行 `read_verify()`、`get_event(k)` 与 `list_events()`，捕获并检查返回与异常文本。
- **预期结果**：
  - `01a`：`object_integrity_errors` 非空（SHA-256 不匹配或字节与 `event_json` 不一致），`read_verify().ok is False`；`get_event(k)` 抛 `AuditIntegrityError`。
  - `01b`：`object_integrity_errors` 非空且包含对象缺失类标签，`read_verify().ok is False`；`get_event(k)` 抛 `AuditIntegrityError`（不得返回 `None` 冒充正常未找到——因为 SQLite 行仍存在，`get_event` 对存在 DB 行但完整性失败的记录必须抛错；实施时以此作为关键断言）。
  - `01c`：`manifest_integrity_errors` 非空（Manifest 对象摘要或字节与 SQLite 记录不符），且引用该 Manifest 的事件读取受 `_event_manifest_errors` 阻断；`read_verify().ok is False`。
  - 三者 `list_events()` 均抛 `AuditIntegrityError` 而不返回部分列表；所有异常文本和 `VerifyReport` JSON 均不含 `CANARY_SECRET_TI01A`。
- **证据要求**：篡改文件相对路径、篡改前后文件 SHA-256 与字节长度；完整 `VerifyReport`（特别是三类错误元组）；`get_event(k)`、`get_event(引用被改 Manifest 的正常 seq)` 和 `list_events()` 的调用结果/异常文本；哨兵字符串全文检索命中次数。
- **验收标准**：3 个子用例 `read_verify().ok` 全为 `False` 且对应错误列表非空；受影响 `get_event` 100% 抛 `AuditIntegrityError`；`list_events` 100% 抛错且不返回部分数据；`CANARY_SECRET_` 泄露次数为 0。

#### TI-02：SQLite `event_json`、`payload_hash` 篡改与整行删除

- **执行步骤**（3 个独立克隆子用例）：
  1. `TI-02a`：只更新 `events SET event_json = ...` 将 `seq=k` 行的 JSON 中 `outcome` 或 `reason` 改为不同值（含 `CANARY_SECRET_TI02A`）并保持合法 JSON，对象文件与 `object_sha256` 不动。
  2. `TI-02b`：修改 `event_json` 后，按业务载荷剥离包装键重算内容哈希并同步更新 `events.payload_hash`（同时不动对象文件），模拟“只改数据库并伪造哈希”。
  3. `TI-02c`：执行 `DELETE FROM events WHERE seq = k`（保留 `closures` 或其他关联行不动，或在无闭合 PRE 上执行以聚焦序列洞检测）。
  4. 分别运行 `read_verify()`、`get_event(k)`（02c 中 k 行已删，预期返回 `None` 或按实际 SQL 查询结果核验，但 `read_verify` 必须失败）与 `list_events()`。
- **预期结果**：
  - `TI-02a`：因 SQLite `event_json` 字节与不可变对象字节不一致，以及 JSON 字段与列不一致，进入 `object_integrity_errors`（或非空完整性错误列表），`read_verify().ok=False`；`get_event(k)` 与 `list_events()` 抛 `AuditIntegrityError`。
  - `TI-02b`：重算后的 `payload_hash` 仍与对象真实哈希及 `Manifest` 记录摘要不符（对象未变），交叉校验检出，`read_verify().ok=False`，`get_event(k)` 抛 `AuditIntegrityError`；`CANARY_SECRET_TI02A` 不出现在报告/异常中。
  - `TI-02c`（删行硬断言与附带观测分开）：`sequence_gaps` 包含 `k`，且触发 Manifest `records` 有该 seq 但 `events` 无行的 `manifest_integrity_errors`，`read_verify().ok is False`；按 `acc.py` 第 1446–1448 行，`_get_event_row(k)` 为空时 `get_event(k)` 返回 `None`（不抛错）。附带观测：按第 1476–1479 行，`list_events()` 遍历现存 `events` 行逐个调用 `get_event` 并跳过 `None`，因此纯单行删行且无其它篡改时预期返回长度为 `原 event_count - 1` 的剩余已验证行列表而不抛异常（若夹具混入其它损坏行则可能抛 `AuditIntegrityError`，须如实记录）。规划将**硬验收**定在 `read_verify().ok is False` 且 `sequence_gaps` 与 Manifest 覆盖错误均非空，并将上述读取结果列为用例观测项披露、明确声明 `list_events()` 返回值仅为现存行结果、不代表全序列完整；不得把局部读取成功或 `get_event(k) is None` 解释为全局完整性通过。
- **证据要求**：修改/删除的 SQL 语句文本（仅作用于临时副本）；篡改前后 `event_json` 字节长度与 SHA-256；`sequence_gaps`、三类错误列表原值；`get_event(k)` 返回值或异常；`list_events()` 返回长度/异常情况及硬断言判定。
- **验收标准**：`TI-02a`/`02b` 的 `get_event(k)` 与 `list_events()` 均抛 `AuditIntegrityError`；`TI-02c` 的 `read_verify().ok` 为 `False` 且 `sequence_gaps` 与 Manifest 覆盖错误均非空（`list_events` 行为按上条观测记录，不作静默完整性通过解释）；三者的 `INV-7` 哨兵泄露检查均为 0 命中。

#### TI-03：`_record` 元数据列单列篡改参数化矩阵与键白名单核验

- **执行步骤**：
  1. 对正常未篡改库先执行一次 `get_event(seq)`，断言 `_record.keys()` 精确等于 13 键集合且不含 `idempotency_key`。
  2. 在独立克隆库上依次对 `seq=k` 的单行做单列更新（每个子用例从同一未篡改基线快照独立克隆，绝不串改），逐一下列覆盖 `_record` 全部 13 个键对应的数据库列：
     - `status`：改为另一合法枚举值（如将 `COMMITTED` 改为 `COMMITTED_ABORTED`，或反向）；
     - `commit_seq`：子情形 A 改为**另一个确实存在且已 `VERIFIED`** 的 `commit_seq`；子情形 B 改为**不存在**的 `commit_seq`（如 `999999`）；
     - `created_at`：改为合法 ISO 时间串但与 JSON/Manifest 不同；
     - `retention_until`：改为不同合法 ISO 时间串；
     - `terminal_status`：对闭合事件改为另一合法终态枚举（如 `SUCCESS` 改 `FAILED`）；
     - `closure_type`：改为另一字符串或 NULL（在不满足约束时记录 SQLite 约束错误本身即构成阻断，并另选不触发约束的值完成逻辑篡改）；
     - `original_pre_seq`：对普通 `PRE` 或 `TERMINAL` 改为其它整数（使与 JSON/closures 不一致）；
     - `object_key`：改为另一个真实存在的对象键（指向别的事件对象文件）；
     - `event_type`：改为另一个合法事件类型枚举（如 `TERMINAL` 改 `PRE` 或 `CONFLICT`）；
     - **`object_sha256`（独立子用例）**：只修改 `UPDATE events SET object_sha256 = ? WHERE seq = k`，目标值为与原值不同的**合法 64 位小写十六进制字符串**（如将原值首个十六进制字符 `0` 改为 `1`、其余改 `0`，确保长度恰为 64 且不等于原 `object_sha256`）；**不修改对象文件字节、`event_json`、`payload_hash` 及任何其它数据库字段**。随后验证：`read_verify().ok is False`（`object_integrity_errors` 中出现 `object SHA-256 mismatch`，并可能同时出现 Manifest `object_sha256` 不一致报错）；`get_event(k)` 抛 `AuditIntegrityError`；`list_events()` 抛 `AuditIntegrityError`；
     - `payload_hash`（独立子用例）：仅修改 `events.payload_hash` 为另一个合法 64 位十六进制值，保持对象与 `event_json` 不变；预期 `read_verify().ok is False`，`get_event(k)`/`list_events()` 抛 `AuditIntegrityError`；
     - `event_id`（独立子用例）：仅修改 `events.event_id` 为另一个不重复的合法事件 ID 字符串（保持 JSON 与对象不变）；预期 `read_verify().ok is False`，`get_event(k)`/`list_events()` 抛 `AuditIntegrityError`；
     - `seq`（主键特殊子用例，单独断言、不与普通列混用同一断言模板）：仅将 `events.seq` 由 `k` 改为未占用的整数 `k_new`（例如 `k + 10000`）。此时行未被删除而是**主键迁移**：硬断言为 `read_verify().ok is False`（序列洞与 Manifest 覆盖错误）、`get_event(k_new)` 抛 `AuditIntegrityError`（因 JSON `seq`、`object_key` 与 Manifest `seq` 仍为 `k`）、`list_events()` 抛 `AuditIntegrityError`；`get_event(k)` 的观测结果预期为 `None`（原 `seq` 下已无行，对应 `acc.py` 第 1446–1448 行），作为观测项记录，不将 `get_event(k) is None` 误判为完整性校验通过。
  3. 除 `seq` 子用例按上述专用断言执行外，每个其余子用例在 UPDATE 提交并关闭直连写连接后，使用新的 `AuditCommitCoordinator` 实例运行 `read_verify()`、`get_event(k)` 与 `list_events()`。
- **预期结果**：
  - 除 `seq` 主键特殊子用例外的所有 SQL 更新成功落库的单列篡改子用例（**含 `object_sha256`、`status`、两种 `commit_seq` 及全部其它元数据列**）：`read_verify().ok` 全部为 `False`（`object_integrity_errors`、`manifest_integrity_errors`、`closure_integrity_errors` 至少一组非空）；`get_event(k)` 全部抛 `AuditIntegrityError`；`list_events()` 全部抛 `AuditIntegrityError`。
  - `seq` 主键子用例满足其专用硬断言（`read_verify().ok is False`、`get_event(k_new)` 与 `list_events()` 抛 `AuditIntegrityError`），`get_event(k) is None` 作为局部读取观测项披露。
  - 若某候选篡改值因 SQLite `NOT NULL`/`CHECK`/`UNIQUE` 约束导致 `UPDATE` 语句本身失败，记录该约束拦截事实并另选不违反约束的不同值完成逻辑篡改验证（不允许用“SQL 写不进去”跳过逻辑交叉校验测试，须确保至少该列逻辑篡改确实写入后仍被检出）。
  - 下列映射关系须全部在 `TI03_MATRIX.csv` 中逐行可查（共 13 个 `_record` 键、14 个逻辑子用例，即 `seq` 特殊子用例 1 个 + 其余 11 个普通单列子用例 + `commit_seq` 子情形 A/B 2 个 = 14 项）：`seq`→`seq` 特殊子用例；`event_id`→`event_id`；`event_type`→`event_type`；`status`→`status`；`original_pre_seq`→`original_pre_seq`；`terminal_status`→`terminal_status`；`closure_type`→`closure_type`；`payload_hash`→`payload_hash`；`object_key`→`object_key`；`object_sha256`→`object_sha256`；`created_at`→`created_at`；`retention_until`→`retention_until`；`commit_seq`→子情形 A/B 两行。
- **证据要求**：参数化子用例清单表 `TI03_MATRIX.csv`（含 `_record` 键名、对应 SQL 列名、原值哈希/类型、篡改目标值、UPDATE 是否落库成功、UPDATE 前后 `events` 其它列与对象目录哈希未变的对照证明、命中的错误列表归属、三类 API 调用结果）；`object_sha256` 子用例单独保存目标 64 位 hex 值、对象文件 SHA-256 前后不变证明及 `read_verify()` 完整错误清单；`get_event(k)`（或 `get_event(k_new)`）异常文本；正常库 13 键集合精确比对结果；汇总 CSV 的 SHA-256。
- **验收标准**：上述 14 个逻辑子用例（覆盖全部 13 个 `_record` 键）100% 满足各自规定的硬断言——`seq` 主键特殊子用例（1 个）按专用断言通过，其余 13 个逻辑子用例（含 `object_sha256` 独立子用例）均满足 `read_verify().ok is False` 且 `get_event(k)`/`list_events()` 均抛 `AuditIntegrityError`；`seq` 子用例不得把 `get_event(k) is None` 单独计为检出通过；正常 `_record` 键集合精确匹配 13 键且无 `idempotency_key`；零失败零豁免。

#### TI-04：`closures` 表与 `pending_manifest` 事务日志（`manifest_body`）篡改

- **执行步骤**（在独立克隆库上分别执行，聚焦 `original_pre_seq`/`terminal_status`/`content_hash` 绑定）：
  1. `TI-04a`：篡改 `closures` 行的 `terminal_status`（改为与不可变终态事件 JSON 不同的合法状态）或 `content_hash`（改为另一 64 位十六进制）。
  2. `TI-04b`：篡改 `closures` 行的 `effective_event_seq` 指向另一个**已存在的不同 PRE 的闭合事件**（造成跨 PRE 引用错配）或指向非闭合事件 seq。
  3. `TI-04c`：读取 `pending_manifest` 某行的 `manifest_body` JSON，将其 `records` 中对应 `seq=k` 记录的 `status` 改为另一字符串，**重新计算新的 JSON 字符串和 SHA-256，并同步更新 SQLite 的 `manifest_body` 和 `manifest_sha256` 两列**；对象目录中的 Manifest 文件与 `events` 行保持原样不动。
  4. 分别运行 `read_verify()`、`get_event(受影响seq)` 和 `list_events()`。
- **预期结果**：
  - `TI-04a`/`04b`：`_event_closure_errors` 或 `closures` 引用一致性检查非空，`read_verify().ok=False`；被关联事件（闭合事件及受影响的 PRE）在 `get_event` 中抛 `AuditIntegrityError`，`list_events()` 抛错。
  - `TI-04c`：虽然攻击者重算了 SQLite 中的 `manifest_sha256`，但不可变 Manifest 对象文件字节未变（对象哈希仍是旧值），因此 Manifest 对象哈希/字节与 SQLite 记录不一致被检出（`manifest_integrity_errors` 非空），`read_verify().ok=False`；属于该 `commit_seq` 的 `get_event(k)` 抛 `AuditIntegrityError`，`list_events()` 抛错。
- **证据要求**：篡改 SQL 及受影响主键；篡改前后 `manifest_body` 的 SHA-256 与磁盘 Manifest 文件实际 SHA-256 三者对照（证明只改了 DB）；`closure_integrity_errors` 与 `manifest_integrity_errors` 完整输出；`get_event`/`list_events` 异常类型；`INV-7` 检查。
- **验收标准**：全部子用例 `read_verify().ok is False` 且对应错误元组非空；相关 `get_event` 与 `list_events()` 100% 抛 `AuditIntegrityError`；零未验证内容返回。

#### TI-05：`acc_state` 链头与计数器篡改（`head_hash`、`high_water_mark`）

- **执行步骤**（独立克隆子用例）：
  1. `TI-05a`：将 `acc_state` 的 `head_hash` 改为 `'0' * 64`（前提是不等于原哈希），其它表不动；运行 `read_verify()`、`get_event(正常seq)` 和 `list_events()`。
  2. `TI-05b`：将 `acc_state.high_water_mark` 人为加 1（大于当前最大 `events.seq`），其它表不动；运行 `read_verify()`。
  3. 在 `TI-05a` 状态下再尝试一次新 `append_pre`（作为附带观测：记录它是因 `prev_commit_hash` 断链写入后在 `read_verify` 暴露，还是被直接拒绝），写入后再次运行 `read_verify()` 验证断链继续可见。
- **预期结果**：
  - `TI-05a`：`manifest_integrity_errors` 包含 `head_hash mismatch` 类错误，`read_verify().ok is False`。注意：`get_event(正常seq)` 和 `list_events()` 对未受影响的历史单条事件**按代码实际逻辑可能仍返回成功**（因为 `_event_manifest_errors` 核对该事件所属 Manifest 的字节与摘要，而 `head_hash` 是全局链头状态）；规划明确这一点，其硬验收放在 `read_verify().ok == False` 和链头错误非空上，不虚构“单条 `get_event` 必因全局 `head_hash` 篡改而抛错”。若实施时观察到 `get_event` 抛错则如实记录。
  - `TI-05b`：`sequence_gaps` 非空（或 manifest 数量/序列检查失败），`read_verify().ok is False`。
  - 附带观测：记录新写入是否成功以及 `read_verify()` 是否持续为 `False`（供 Owner 评估是否需要在线写入前链头自检增强）。
- **证据要求**：篡改前后 `acc_state` 快照；`read_verify()` 完整报告；`get_event`/`list_events` 的实际返回状态（成功条数或异常）；附带新写入观测的结果与再次 `read_verify` 结果。
- **验收标准**：硬标准为 `TI-05a` 与 `TI-05b` 的 `read_verify().ok` 均为 `False` 且对应错误字段非空；`INV-7` 无泄露；观测结果如实记录且与硬标准分开列示，不混为通过条件。

#### TI-06：篡改失败输出脱敏与 `CANARY_SECRET_` 零泄露横切验证

- **执行步骤**：
  1. 汇总 TI-01 ~ TI-05 各代表样本（至少覆盖对象篡改、`event_json` 塞入 `CANARY_SECRET_`、`status`/`commit_seq` 篡改、`manifest_body` 篡改各 1 例）的所有 `read_verify().as_dict()` JSON 文本、捕获的全部异常 `str(exc)` 及 `repr(exc)`（若 `repr` 不含消息仅含类名也记录）。
  2. 对每个样本再触发一次 HTTP `product.read` 请求（在审计存储仍处篡改/故障状态时）：若请求路径触发了 PRE 或终态写入失败返回响应，记录 HTTP 状态码和响应体字节；若新请求未直接触碰被篡改历史而返回 200，则额外直接调用 `get_event(被篡改seq)` 并在同一测试服务内构造被篡改状态阻断 PRE 的读取场景，核验所有对外错误输出。
  3. 对以上全部收集文本执行统一正则搜索：`CANARY_SECRET_[A-Z0-9_]+`、`SYNTH_TOKEN_NEVER_REAL_` 及 Traceback 字符串 `Traceback (most recent call last)`。
- **预期结果**：
  - `CANARY_SECRET_`、测试 token 原文与 `Traceback` 在上述错误报告、异常消息与 API 响应体中的命中次数全部为 **0**。
  - `VerifyReport` 中所有错误条目均为可定位的结构化短标签（仅含序号/commit_seq、固定描述或哈希摘要），不包含完整 `event_json` 或载荷原文。
  - API 若因 PRE 失败或强制路径失败返回 500，响应体字节长度为 0（空体）。
- **证据要求**：每个样本提取后的错误字符串全文清单（便于 Reviewer 直接阅读核对）；三组正则匹配命中计数表；HTTP 响应状态码与 `len(body)` 记录；汇总 `leak_scan_result.json`。
- **验收标准**：`CANARY_SECRET_` 命中数 = 0、测试 token 命中数 = 0、Traceback 命中数 = 0；所有触发强制审计失败路径的 API 500 响应 `len(body) == 0`。

---

### 4.5 域五：fail-closed 验证（FC，对应关口 `VG-4`）

**统一测试夹具**：使用 `create_app(..., audit_store=store)`（或现有测试等价构造方式）注入真实本地 `AuditCommitCoordinator`，配合：
- 合成 `TokenVerifier`（支持有效 token → 有 `product.read` scope 的调用方、有效 token 无 scope、无效 token 抛 `TokenInvalidError`）；
- 带原子调用计数器的 stub `ProductReadRepository`（记录 `read_calls`、正常返回符合契约的合成产品对象——其测试值本身仅用合成标识，或抛 `ProductNotFoundError` / `RuntimeError("CANARY_SECRET_REPO")` / 返回违反 schema 的对象）；
- HTTP 调用通过 FastAPI `TestClient`（进程内）或绑 `127.0.0.1` 随机端口的本地实例执行。`app.debug` 同时抽测 `True` 一次（验证异常不逃逸到 Starlette 调试页导致响应体泄露堆栈）。

#### FC-01：L1/L2 通过后 PRE 写入失败矩阵（空体 500、零仓库读取、不降级 JSONL）

- **执行步骤**：
  对每个独立子场景分别构造请求（每个场景 5 次连续请求），并设置 `app.debug = True`：
  1. `FC-01a` 对象写入失败但 `CONTROL_ABORT` 成功：使事件对象 `put_if_absent` 对 `events/` 键抛 `OSError("CANARY_SECRET_OBJ_FAIL")`，对 `control/` 键正常放行。
  2. `FC-01b` 对象写入与 `CONTROL_ABORT` 双写失败：使所有对象 `put_if_absent` 均抛 `OSError`（或用临时目录只读权限/不存在父目录模拟）。
  3. `FC-01c` 非 leader / 租约失效：由另一 leader 接管使 store 失去领导权，提交时抛 `NotLeaderError`。
  4. `FC-01d` 未完成 intent 阻塞：预置残留 `OPEN` intent，提交时抛 `RecoveryRequiredError`。
  5. `FC-01e` 审计存储完整性/内部错误直接注入：包装 `store.append_pre` 使其抛 `AuditIntegrityError("CANARY_SECRET_INTEG")` 与 `AuditUnavailableError("CANARY_SECRET_UNAVAIL")`（两类分开子用例）。
  6. `FC-01f` SQLite 数据库不可用：备份后损坏临时库文件头，或以独占锁长期占用使 SQLite 超时（缩短测试超时参数或 mock `_connect` 抛 `sqlite3.OperationalError`）。
  同时在 app 可配置处放一个没有实际接管的 `ICPDF_PRODUCT_READ_AUDIT_LOG` 临时文件路径（或检查 `app.state`），验证全程无旧 JSONL 后端写入业务审计记录。
- **预期结果**：
  - 所有子场景 HTTP 状态码均为 `500` 且 `response.content` 字节长度严格为 `0`（空体，非 `{"detail":...}` JSON）；`repository.read_calls == 0`（一次业务仓库读取都不发生）。
  - 响应体和异常日志中不含 `CANARY_SECRET_`、`Traceback` 或产品字段值（`INV-7`、`INV-8`）。
  - `FC-01a` 中每次失败尝试都在 ACC 库留下一条对应 `CONTROL_ABORT`（`read_verify().ok is True` 或仅存在其它测试子场景明确记录的未闭合项，单库独立运行 `FC-01a` 时要求 `control_abort_count` 等于失败请求次数且 `read_verify().ok is True`，`reason` 仅为固定标签如 `object_write_failed:OSError`，不含 `CANARY_SECRET_OBJ_FAIL`）。
  - 其它子场景（01b/01d/01e）若有未完成 `OPEN` intent 遗留，后续写入保持阻塞（不绕过单飞行槽静默放行），经标准 `recover_pending()` 维护清理后可恢复正常。
- **证据要求**：每个子场景的请求参数（仅合成）、HTTP 状态码、`len(response.content)`、响应体 hex/文本（证明为空）、`repository.read_calls` 计数；每次对应的 SQLite `events` 新增类型统计（如 `CONTROL_ABORT` 数量）；日志扫描结果；`JsonLineAuditSink` 文件是否被写入的检查结果。
- **验收标准**：6 类子场景（含全部内部分支）100% 满足 `status_code == 500`、`len(body) == 0`、`read_calls == 0`；`CANARY_SECRET_` 在响应体、`CONTROL_ABORT` 事件和错误报告中命中数为 0；未调用 JSONL 后端；无一次业务静默放行。

#### FC-02：仓库成功读取后 TERMINAL 写失败（不返回 200、不泄露产品数据、遗留 PRE 可恢复闭合）

- **执行步骤**：
  1. 构造正常可通过认证与 scope 的请求，stub repository 正常返回合成数据（`read_calls` 记录为 1 证明仓库确实被读取，发生在 PRE 成功落盘之后）。
  2. 分独立子用例让终态写入失败：`append_terminal` 包装抛 `AuditUnavailableError` / `AuditIntegrityError` / `OSError`；或底层对象存储在 PRE 写完后对终态对象 `put_if_absent` 注入失败（且中止正常/异常两种子情形）。
  3. 发起请求并记录 HTTP 状态码、响应体、`read_calls` 与 SQLite 中 `PRE` 的 `seq`；记录恢复前一次 `read_verify()`（因遗留未闭合 PRE，`dangling_pre` 包含该 PRE）。
  4. 推进时钟到 `request_lease_seconds` 之后执行 `recover_stale_pres(now=...)`，再运行最终 `read_verify()`。
  5. 附加子用例 `FC-02b`：验证正常成功路径的顺序断言——通过包装 repository 读取函数，在 repository 被调用瞬间立即查询 SQLite `events` 表确认 PRE 行**已经存在且已 VERIFIED 于 Manifest**，证明“先落 PRE 再读仓库”。
- **预期结果**：
  - HTTP 状态码均为 `500`、`len(response.content) == 0`，响应体不含 repository 返回的任何合成字段值（如合成 `document_id`、uid/pbk1 测试值）；绝不返回 HTTP 200。
  - `repository.read_calls == 1`（PRE 成功后才读），且读取发生时 PRE 已在库且对应 Manifest 已 `VERIFIED`（`FC-02b` 顺序断言为 True）。
  - 遗留 `PRE` 在恢复前 `dangling_pre` 中包含其 `seq`；到期 `recover_stale_pres()` 后生成 `INTERRUPTED` 类型的 `RECOVERY_CLOSURE`（不伪造为成功或普通业务失败终态），最终 `read_verify().ok is True`。
- **证据要求**：HTTP 状态码与 `len(body)`；响应体与合成产品字段值的子串匹配计数（必须为 0）；`read_calls` 计数与“仓库读取时 PRE 已提交”检查输出；恢复前后 `dangling_pre`、`VerifyReport`；`RECOVERY_CLOSURE` 的 `get_event()` 结果。
- **验收标准**：终态失败所有子用例 100% 空体 500、零产品数据返回；`FC-02b` 顺序断言通过；遗留 PRE 可恢复闭合为 `INTERRUPTED` 且最终 `read_verify().ok is True`；`INV-7` 通过。

#### FC-03：审计存储持续不可用期间不降级执行，维护恢复后业务闭环恢复

- **执行步骤**：
  1. 在干净 ACC store 上先验证 1 次正常 `product.read` 返回 200 且有配对 PRE/TERMINAL。
  2. 制造持续不可用状态（如对象目录写入持续抛错 + SQLite 写事务异常，或 `append_pre` 持续抛 `AuditUnavailableError`），连续发起 `20` 次带合法 token 和 scope 的请求，同时把 `ICPDF_PRODUCT_READ_AUDIT_LOG`（或旧 sink 对应配置/对象）监控起来确认未被降级使用。
  3. 解除故障注入，由维护者按标准恢复序列执行：确认 leader → `recover_pending()` → 若存在到期未闭合 PRE 且 `now` 已到租约期则 `recover_stale_pres()` → `read_verify()` 确认 `ok is True`。
  4. 再次发起 5 次正常请求，检查 HTTP 200 与审计记录配对闭合情况。
- **预期结果**：
  - 不可用期间 20/20 请求全部返回空体 500（`len(body)==0`），`repository` 对这 20 次调用的计数增量为 0；系统从未降级到 JSONL 或无审计执行（`INV-8`）。
  - 恢复阶段 `recover_pending()` 和 `recover_stale_pres()` 处理所有积压状态后，`read_verify().ok is True`，序列连续无洞，所有未闭合 PRE 均按真实状态闭合。
  - 恢复后的 5 次正常请求全部返回 200，各自形成新的 `PRE` + 配对 `SUCCESS` `TERMINAL` 且 `seq` 接在恢复序列之后。
- **证据要求**：20 次请求的状态码与 `body` 长度汇总表；不可用前后 `repository.read_calls` 差值（必须为 0）；旧 JSONL 文件全程字节长度/写入调用计数未增长的证明（若装配逻辑未创建该 sink，提供 `app.state` 属性快照）；恢复操作序列日志与各步返回值；恢复后 `VerifyReport`；恢复后 5 次请求的 `(correlation_id, pre_seq, terminal_seq, outcome)` 关联表。
- **验收标准**：不可用期 fail-closed 比率 = `20/20`（100%）且 `read_calls` 增量 = 0；标准维护恢复后无需人工改库即 `read_verify().ok is True`；恢复后 5/5 请求正常闭合且 `INV-1`~`INV-8` 全过。

#### FC-04：非强制配对路径的未配对/配对终态与契约保留响应一致性核对

- **执行步骤**（全部在正常审计存储下核对事件结构，再抽样在对应终态写入失败注入下核对契约保留响应）：
  1. `400 malformed`（请求形状不合法）、`401 missing/invalid token`、`500 verifier 未配置`（`product_read_token_verifier` 置 None）；
  2. `403a` scope 不足（有效 token 无 `product.read` scope）；
  3. `403b` 资源不存在（有效 token 有 scope，repository 抛 `ProductNotFoundError`）；
  4. 对 `403b` 单独注入其配对 `TERMINAL` 写失败；对 400/401/403a 注入其未配对 `TERMINAL` 写失败。
  5. 对照 `IMPLEMENTATION_NOTES.md` §3 表逐场景核验事件数量、`event_type`、`status_code`、`outcome`、`original_pre_seq`（JSON 值与列值）和响应状态码。
- **预期结果**：
  - 正常审计时：400/401/verifier 未配置路径各产生 **1 条未配对 `TERMINAL`**（JSON `original_pre_seq` 为 `null`，SQL 列 `original_pre_seq` 为 `NULL`），`repository.read_calls == 0`；403a 产生 1 条未配对 `TERMINAL`（含已验证调用方 id）且不读仓库；403b 产生 **1 对配对记录**（`PRE` + `TERMINAL(outcome=rejected, status_code=403, terminal_status=REJECTED, closure_type=NORMAL_TERMINAL)`）。
  - 审计失败注入时：400/401/403a/403b 保留各自原契约状态码与契约响应结构（403b 保留 403 契约体，不改报空体 500），verifier 未配置路径保持其既定响应；所有失败均记录脱敏日志且不写堆栈到响应体。
  - 核对 `get_event()` 返回内容：`caller_client_id` 只在认证后（403b、403a）存在，认证前拒绝（401）不含未验证调用方身份。
- **证据要求**：每个场景的 HTTP 状态码、契约响应关键字段名列表（确认响应 schema 符合契约，不泄露内部错误）、`read_calls` 值；对应新增事件的 `get_event()` 输出（核对 `event_type`、`outcome`、`status_code`、`original_pre_seq` 及 `caller_client_id` 存在性）；审计写失败时的日志脱敏抽样。
- **验收标准**：事件结构与响应映射 100% 符合上列预期（与 WP-06-01 已接受默认语义一致）；`closures` 表只包含真正的配对闭合（未配对终态不产生 `closures` 行）；`read_verify().ok` 在无其它干扰的正常审计用例中为 `True`（未配对 `TERMINAL` 不会导致 `dangling_pre`）；`INV-7` 无泄露。报告注明 D-15 待决状态不变。

#### FC-05：历史审计完整性受损下的读取阻断与在线新写入行为测量

- **执行步骤**：
  1. 在独立库上先写入 3 对正常闭合记录并确认 `read_verify().ok is True`。
  2. 在不改对象文件的条件下篡改第 1 对 `PRE` 对应的 SQLite `event_json`（塞入 `CANARY_SECRET_FC05`），或删除第 1 个事件对象文件（两种子情形独立运行）。
  3. 执行 `read_verify()`、`get_event(被篡改seq)` 与 `list_events()`。
  4. 随后通过 `product.read` 接口发起一个**全新**的合法请求（全新 `correlation_id`），记录其 HTTP 状态码、`read_calls`、新写入 `seq` 以及请求后再次执行 `read_verify()` 的结果。
- **预期结果**：
  - **硬标准**：被篡改历史的 `read_verify()` 持续返回 `ok=False` 且对应完整性错误列表非空；`get_event(被篡改seq)` 始终抛 `AuditIntegrityError`（绝不因后续又插入了新事件而变为可读或跳过）；`CANARY_SECRET_FC05` 不出现在任何错误报告或 API 响应中。
  - **行为观测项（如实测量，不预设未实现的阻断）**：若当前代码的新提交路径不自动全量运行 `read_verify()`，则全新请求**可能**写入新事件并返回 200，但原篡改记录仍不可读且 `read_verify()` 仍报 `False`；若实现确实阻断并返回空体 500，也如实记录。两种情况都记录观测值，并输出明确结论：“本版本对历史篡改提供离线/校验时检出与读取拒绝保护；是否在每次新写入前自动阻断属于另一层在线门禁语义”。
- **证据要求**：篡改点 `seq`、篡改前后 SHA-256；步骤 3 与步骤 4 两次 `VerifyReport` 对比；`get_event` 两次调用异常文本一致性；新请求 HTTP 状态码、`body` 长度、新事件 `seq` 与 Manifest 关系；`CANARY_SECRET_` 扫描结果。
- **验收标准**：硬标准 100% 满足（`read_verify().ok is False`、`get_event(被篡改seq)` 100% 抛 `AuditIntegrityError`、零哨兵泄露）；观测项字段齐全且报告将“已验证硬结论”与“新写入是否自动阻断的观测结论”分栏陈述，不作超出代码行为的推断。

#### FC-06：仓库内部异常与输出边界失败的配对失败终态及脱敏保护

- **执行步骤**：
  1. `FC-06a`：让 stub repository 抛 `RuntimeError("CANARY_SECRET_REPO_INTERNAL")`，发起合法 `product.read` 请求（含一次 `app.debug=True`）。
  2. `FC-06b`：让 stub repository 返回缺少必需字段或类型错误的字典（触发 `ProductReadResponse.model_validate` 校验失败），发起合法请求。
  3. 检查 HTTP 响应状态码与字节、审计库中对应 `PRE` 与配对 `TERMINAL` 的字段（经 `get_event` 验证后读取）、`closures` 表与最终 `read_verify()`。
- **预期结果**：
  - 两次请求均返回空体 `500`（`len(body) == 0`），即使在 `app.debug=True` 下响应体也不含 Traceback、异常消息或 `CANARY_SECRET_`。
  - 审计库各产生一对完整闭合记录：`PRE`（`outcome=started`）后紧跟配对 `TERMINAL`（`outcome=server_error`、`status_code=500`），`terminal_status == 'FAILED'`、`closure_type == 'NORMAL_TERMINAL'`；`reason` 分别为固定标签（对应内部错误/输出边界失败原因值，如 `internal_error` / `output_boundary_failure`），且**不含**异常原始文本 `CANARY_SECRET_REPO_INTERNAL`。
  - `dangling_pre == ()`，最终 `read_verify().ok is True`；事件 JSON 和对象文件中检索 `CANARY_SECRET_REPO_INTERNAL` 命中 0 次。
- **证据要求**：两次请求的 HTTP 状态码与 `len(body)`；对应 `get_event(pre_seq)` 和 `get_event(terminal_seq)` 完整输出；`closures` 行快照；事件对象目录全文件原始字节中对 `CANARY_SECRET_REPO_INTERNAL` 的字节级搜索结果（命中次数须为 0）；最终 `VerifyReport`。
- **验收标准**：空体 500（含 debug 模式）100% 达成；配对终态字段与 `FAILED`/`NORMAL_TERMINAL` 状态精确匹配；对象目录与报告全量字节扫描哨兵 0 命中；`INV-1`~`INV-8` 全过。

---

## 5. 回归测试、已知基线失败与证据汇总规则

### 5.1 既有自动化测试回归（在 `VG-4` 执行）

- 在被测固定提交 `a250c59` 的隔离源码树上运行（不修改 `pyproject.toml` 或测试断言）：
  - 相关测试集 5 个文件：`tests/unit/test_audit_store_acc.py`、`tests/unit/test_audit_store_config.py`、`tests/integration/test_product_read_audit_store.py`、`tests/integration/test_product_read_audit.py`、`tests/unit/test_product_read_config.py`（FIX2 交付方报告为 `85 passed`，本次实施须实测并记录本环境真实数字）。
  - 全量测试：`-m pytest -o addopts='' -q --tb=short`（FIX2 交付方报告为 `1 failed, 1169 passed, 21 skipped, 2 xfailed`；Reviewer 未独立复跑，本次实测前不得把上述数字当作本环境已验证结果）。
  - 运行时须在被测源码根目录设置 `PYTHONPATH` 包含源码根与 `src` 子目录，并使用 `python -m pytest -o addopts=''` 覆盖默认 `-q` 以便输出明确通过/失败计数。
- **已知基线失败披露（不修复、不掩盖）**：
  - 唯一已知全量失败项为 `tests/unit/test_assembly.py::test_a1_10_pipeline_py_is_byte_identical_to_the_authorised_snapshot`（Windows `core.autocrlf` 导致工作树 CRLF 字节与授权快照 LF 字节 SHA-256 不一致；`src/icpdf/parser/pipeline.py` 提交 blob SHA-256 为 `3394bb66e94c000fd726d466cb5c56ab6a0747c9bcfdfee3f44684a11d4bef0a`，交付方记录 CRLF 工作树字节 SHA-256 为 `86c0054969572c17f8bc19d5bd14f332053a5926c0a2300777c79ac6ab1b2fa5`）。
  - 本规划实施时若工作树 checkout 配置同样触发 CRLF，允许且应当**额外补跑一次 `git archive` 纯净 blob 导出树（LF 字节）上的该单项测试**作为归因证据（记录两次结果），但不修改 `pipeline.py`、不改测试断言。
  - 该项若仍失败，作为已披露基线环境项单列；相关 5 个 ACC 测试文件必须 0 失败（全部通过）。若出现**任何新的**非 CRLF 基线失败，`VG-4` 直接判不通过。

### 5.2 汇总证据包目录结构（未来实施交付时生成）

```text
<VERIFY_ROOT>/evidence_bundle/
  VERIFICATION_REPORT.md            # 总报告：环境、授权编号、固定提交、逐用例结果、关口结论、披露项、未验证边界
  TRACEABILITY_MATRIX.csv           # 用例 ID -> 验证域 -> 关口 -> 测试文件/方法或 harness 脚本 -> 结果 -> 证据路径
  ENVIRONMENT_INFO.json             # OS build、Python/SQLite 版本、CPU/磁盘、文件系统类型、git 版本、autocrlf 配置
  GIT_INTEGRITY_PROOF.txt           # 验证前后被测源码树 commit 与哈希一致性证明
  REGRESSION_RESULTS/               # pytest 原始 stdout/stderr 与退出码
  SENSITIVE_DATA_SCAN_REPORT.json   # token / 密钥 / CANARY_SECRET_ 全证据包扫描结果（须 0 真实凭据、CANARY 按规则 0 泄露）
  cases/<CASE_ID>/...               # 各用例完整证据（含 case_result.json 与 EVIDENCE_SHA256SUMS.txt）
  EVIDENCE_BUNDLE_SHA256SUMS.txt    # 全包所有文件（不含本清单自身）的原始字节 SHA-256 清单，UTF-8 LF
```

- 哈希规则：证据清单统一计算文件**实际原始字节** SHA-256，清单文本本身以 UTF-8 LF 写入；路径分隔符统一写为正斜杠 `/` 相对路径，排序按 ASCII 字典序固定。
- Reviewer 交付边界：若验证报告及证据包需交 Reviewer 独立复核，应另生成不包含运行时临时垃圾/敏感文件的复核材料包（或受控精简证据子集加清单，注明被省略的非关键临时文件及原因），推送位置与分支须另行获得用户指令；本规划工单本身及未来验证结果均**不自动获得推送授权**。

---

## 6. 缺陷处理、代码冻结与未验证方向追溯

### 6.1 验证期间缺陷处理流程

1. 任一硬断言失败时，立即保存现场（停止对当前用例副本的进一步写入，复制 SQLite 与对象目录快照并计算 SHA-256），记录最小复现步骤、固定提交 `a250c59`、完整异常与状态表快照。
2. **禁止在验证执行过程中修改产品代码让测试转绿**；所有用例的初始运行结果（含失败原始输出）必须保留在证据包中，不得以修复后的重跑结果覆盖原始失败记录。
3. 若确认属于产品代码缺陷：由 Owner 另行决定是否启动修复工单（参考 WP-06-01 模式另立 FIX 提交，不 amend `5ab983d`/`24a43cb`/`a250c59` 任何历史节点），修复完成后在新固定提交上重跑受影响用例并保留原 `a250c59` 的失败证据链。
4. 若确认属于验证脚本（harness）自身断言写错：记录脚本修正原因和版本哈希差异，重跑该用例并在报告中同时列出修正前后的两次运行记录，不删除失败历史。

### 6.2 保留为后续独立规划的方向（不计入本阶段完成率与通过结论）

| 方向 | 当前状态 | 后续启动前提 |
| --- | --- | --- |
| 云端 WORM / Object Lock / ComplianceMode 验证 | `NOT_VERIFIED`（后续独立规划方向） | 需独立技术方案、资源需求与费用清单、Owner 资源批准及云环境实施授权；严禁借本工单申请或开通云资源 |
| 多主机分布式 ACC / 跨机网络分区 | `NOT_VERIFIED`（后续独立规划方向） | 需多节点环境、时钟与分区故障模型设计及独立实施授权；本阶段单机多进程结果不构成其证据 |
| 真实主机断电 / 电源故障 / 物理介质损坏恢复 | `NOT_VERIFIED` | 需专用硬件/实验环境与断电测试方案授权；本阶段仅覆盖进程级强杀与软件故障注入 |
| AP-04 留存到期删除、法律保留与审批流程 | 未实现（`OPEN / EVIDENCE_MISSING`） | 须 Owner 先裁定留存政策（180 天非法定合规期限），再另行授权实现与验证 |
| AP-05 主机管理员同时篡改 SQLite 与对象的防御 | `OPEN / PENDING_OWNER_DECISION` | 超出本地参考实现信任边界；需 Owner 决定是否接受残余风险或引入外部不可变锚定后另行规划 |
| D-15 5 项审计语义设计决策 | `PENDING_OWNER_DECISION` | 本规划按已获交付接受的默认语义制定断言；若 Owner 另行裁定，须按变更流程同步调整 FC-04 等相关预期 |

---

## 7. 授权边界重申与 Owner 待决清单

### 7.1 当前授权边界重申

- **本次已获授权**：仅起草本文档（WP-06-02 本地隔离非生产环境验证规划工单草案，状态 `PROPOSED_NOT_APPROVED`）。
- **本次未获授权（禁止事项）**：不执行本文档中的任何验证用例；不创建被测 worktree 或写入验证目录；不运行 pytest 或强杀任何进程；不修改 WP-06-01 代码、测试、文档或 `SHA256SUMS.txt`；不向 Codeup 或 GitHub 审核仓库提交或推送本工单或任何代码；不采购、不申请云资源、不部署外部服务、不签发真实凭据、不连接生产/预生产、不使用真实业务数据。
- **被验证基线不变承诺**：`a250c59662bf7880cd1c1b2444f0967557576a7a` 及历史链 `96ec641...` / `5ab983d...` / `24a43cb...` 均保持字节与提交身份完全不变。

### 7.2 提交 Owner 审阅的待决事项（本表不含代填的授权值）

| 编号 | 待 Owner 决定事项 | 当前登记状态 / 建议说明 |
| --- | --- | --- |
| `O-1` | 是否接受本规划工单内容（范围、27 个主用例（`CR-01`~`06`、`CF-01`~`05`、`BR-01`~`04`、`TI-01`~`06`、`FC-01`~`06`，另含参数化子用例）的 4 要素与 `VG-0`~`VG-4` 判定规则） | 本工单当前 `PROPOSED_NOT_APPROVED`；若需调整可指出具体条款，修改后保持草案状态重审 |
| `O-2` | 是否单独签发实施授权（`OWNER_IMPLEMENTATION_AUTHORIZATION`） | 当前 `NOT_GRANTED`；内容审阅接受不等于实施授权 |
| `O-3` | 正式实施的环境标识（`LAB_ENVIRONMENT`）与可写入的隔离根目录 | 当前 `NOT_ASSIGNED`；须由 Owner 正式指定，不代填候选值、不复用既有工单环境编号 |
| `O-4` | 正式实施的操作时间窗口（`OPERATION_WINDOW`） | 当前 `NOT_AUTHORIZED`；须由 Owner 正式指定起止时间 |
| `O-5` | 验证规模参数是否采用规划基准值（`CF-01` 16 线程/64 对；`CF-02` 4 进程/32 对/最多 20 次退避重试；`FC-03` 20 次连续不可用请求） | 草案基准值如上，供 Owner 批准实施时一并确认或调整；调整值须写入正式授权书 |
| `O-6` | `CF-02` 跨进程单飞行槽触发 `RecoveryRequiredError` 的可用性基准判定（基准设定为“有界重试后 32/32 对全部完成”，未达则判 `FAIL`）及 `FC-05` 新写入是否自动阻断按观测项如实披露的判定方式 | 草案按代码真实行为设计为“安全硬断言 + 明确完成率判据/观测分栏”，避免将未实现语义强行写成 PASS 或误判为 FAIL；请 Owner 审阅是否认可该口径 |