# Stage 2-A R3 技术补充：F-10 恢复期间产品级写入门禁

- 日期：2026-12-29
- 性质：规范性设计补充；未编写实现代码、未执行数据库/测试/网络操作
- 基线：R2 固定提交 `b0c2383c703f904518c30826d02ef445328bcad0`
- 效力：与 R2/R1/R0 文档冲突处以本文件为准；API 合同仍为 `PROPOSED_NOT_FROZEN`
- 目的：保证“恢复程序通过 before/after revision 判定 pending 最终状态”的前提成立——**在 pending 未解决期间，同一产品不能再被其他写操作改变**。

## 1. F-10 问题定义

恢复程序依靠读取数据库当前 revision 与 pending 记录中的 `before_revision` / `expected_after_revision` 比较来判定原操作已提交或未提交。如果存在另一写操作在恢复完成前修改了同一产品，甚至把字段改回原操作的 before/after 状态，则仅凭 revision 可能产生误判。不得通过假定“不会有并发写入”来回避；必须用产品级写入门禁强制保证恢复期间该产品不可被后续写操作修改。

## 2. 核心规则

### 2.1 产品级 pending 门禁（唯一事实来源：持久化审计日志）

1. 对任一产品 `product_id`，只要全部保留审计文件（当前活动文件 + 轮转保留文件）中存在未关闭的 `pending_commit`（即没有同一 `operation_id` 的持久化 `committed`、`failed` 或 `manual_resolution`），或者存在 `recovery_unresolved` 且没有持久化 `manual_resolution`，则该产品写入门禁处于 **BLOCKED**。
2. 对 BLOCKED 产品发起任何产品写操作（主要是 `PATCH /api/admin/products/{id}`；以及任何按该产品 ID 的写路径）时：
   - 返回 HTTP **409**，业务码 **`40905`**，`message = "PENDING_RECOVERY"`；
   - 不开启业务事务、不修改产品/搜索表、不追加新的业务审计事件；
   - 前端提示“存在待恢复操作，请稍后重试或联系管理员人工核查”。
3. 门禁以持久化审计日志解析结果为准，不以进程内存、PID、服务启动状态或锁文件是否存在为准；服务重启、进程崩溃、审计缓存丢失都必须重新从保留审计文件恢复门禁状态。
4. 不能因为服务重启、审计缓存为空或审计文件暂时不可读就默认“没有 pending”。审计文件不可读/损坏/缺失/无法完成全量扫描时，写接口必须 fail-closed（见 §4），而不是放行。

### 2.2 门禁覆盖对象（create/update 区别）

- **编辑（update）**：必须对路径 `id` 获取产品级门禁并检查 pending；通过后才能进入锁定行、revision 校验和写流程。
- **新增（create）**：在分配 `id` 并写入 `pending_commit` 后，该新 `id` 立即受门禁保护；任何随后针对该 `id` 的更新必须被阻塞，直到 pending 关闭。新增不同产品（不同新 `id`）不受影响，仍受 `PartNumber`/`Md5` 唯一键与 `PartUrl` 命名锁保护。
- 产品删除不在授权范围，不存在删除绕过门禁的路径。

### 2.3 门禁解除条件

仅当同一 `operation_id` 的持久化审计记录中出现以下之一后，相应 `product_id` 的门禁才解除：

1. `result=committed`（正常追加或恢复补记）；
2. `result=failed`（明确未提交或恢复确认未提交）；
3. `result=manual_resolution` 且含 `resolved_as=committed|failed`（人工核查后的显式裁定，见 §5）。

`recovery_unresolved` **不解除门禁**；自动恢复、服务重启、后续恢复扫描不得自动解锁；必须经人工核查并持久化 `manual_resolution`。

## 3. 写请求与恢复的串行化协议（不新增数据库字段）

### 3.1 进程间产品门锁

1. 在 `runtime/admin-api/` 下使用按产品 ID 的进程间锁（例如本地文件锁 `flock` 或命名互斥锁，路径/名称由产品 ID 确定性生成，不放在 Web 根目录）；不新增数据库表/列。
2. 锁仅用于串行化同一产品的“门禁检查 + 业务写入 + pending 登记 + 提交结果落审计/恢复核对”，**不是 pending 状态本身**；锁文件遗留或被删除都不能作为放行依据，最终仍以审计日志扫描结果为准。
3. 锁操作需有界超时（如 5 秒）；超时不能绕过门禁继续写入，应返回 409/`40902`（一致性忙）或 503/`50302`（门禁/审计不可用），不得无锁写入。
4. 写请求流程：
   ```text
   鉴权 + 权限 + CSRF + 参数/字段白名单校验
     → 确认启动审计扫描已完成且审计存储可读（否则 503/50302）
     → 获取目标 product_id 的产品门锁（update 以此 id；create 在取得新 id 后登记 pending 前建立门禁保护）
     → 重新扫描/校验该 product_id 的持久化审计 pending 状态
         若有 open pending / recovery_unresolved → 释放锁，返回 409/40905，无任何写操作
     → 开启业务事务（update：SELECT ... FOR UPDATE；revision 校验；NO_CHANGES 检查；搜索索引检查；业务写）
     → 追加持久化 pending_commit（经 R1 F-02 持久化适配器）
     → COMMIT（按 R2 F-09 分类：成功/明确未提交/不确定）
     → 若结果明确：追加 committed 或 failed；若不确定：保留 pending_commit，不追加 failed/committed，告警
     → finally 释放产品门锁
   ```
5. 恢复流程对每个未关闭 operation：
   - 先获取全局恢复锁（保证同一时刻仅一个恢复实例）；
   - 再获取该 operation 的 `product_id` 产品门锁；
   - 在锁内重新读取审计日志确认该 operation 仍未关闭（防止与正常提交并发）；
   - 只读隔离测试库当前行并计算 revision；
   - 按 R2 §1.2/§3.3 规则追加 `committed` / `failed` / `recovery_unresolved`（经持久化适配器）；
   - 追加持久化成功后才释放产品门锁；追加失败保留 pending/原记录及阻塞状态。
6. 若恢复扫描正在核对 A 时用户请求修改同一产品：写请求在获取产品门锁时等待/超时或被阻塞；恢复追加 committed/failed 后释放锁，随后写请求重新扫描审计确认门禁已解除，但还必须基于最新 revision 通过 `409/40903` 校验，不能复用旧 revision 覆盖恢复后的状态。

## 4. 启动扫描与审计不可用 fail-closed

1. **写接口初始关闭**：Admin API 进程启动后，写路由初始状态为不可用；只有完成以下启动步骤后才允许接收写请求：
   1. 初始化/验证审计目录与当前审计文件可读写；
   2. 获取全局恢复锁；
   3. 扫描全部保留审计文件（活动文件 + 轮转文件），建立所有未关闭 operation 的索引与产品门禁集合；
   4. 对每个未关闭 operation 执行 §3.1 第 5 步恢复核对（不会写业务表）；
   5. 若存在无法处理（unresolved/追加失败/审计损坏）的记录，保持对应产品门禁 BLOCKED；全量扫描未成功的，写接口整体保持关闭（503/50302）。
2. 若启动时另一个进程持有全局恢复锁（例如并行启动）：本进程不得脑补“没有 pending”，写接口保持关闭并返回 503/`50302`，直到能完成扫描或获得明确成功的共享索引状态（不得使用未知/过期内存缓存）。本地单实例部署按严格串行执行。
3. 运行期每个写请求执行门禁检查时，如果审计文件/目录不可读、无法解析、无法验证完整性、锁不可用或门禁扫描未完成：
   - 返回 HTTP **503**，业务码 **`50302`**，`message = "AUDIT_GATE_UNAVAILABLE"`；
   - 不开启业务事务、不修改数据库、不追加业务审计；
   - 记录脱敏错误日志并告警；读接口可以继续按既有权限提供只读查询（但不得对外宣称写可用）。
4. 审计 JSONL 中发现损坏/截断/无法解析行：不得自动删除、截断或忽略；保持相关产品/整体写门禁 BLOCKED（503/50302），告警并要求人工检查；自动恢复程序不得把含损坏行的文件当作“无 pending”。
5. 轮转与保留期：
   - 活动文件和所有保留的轮转文件都参与门禁索引与恢复扫描；
   - 保留期清理/轮转不得删除仍含未关闭 pending 或 `recovery_unresolved` 的文件/记录；发现存在未关闭记录时暂停该文件清理并告警，直到通过 committed/failed/manual_resolution 关闭；
   - 不得以“旧文件已轮转/超过保留期”为由放行被阻塞的产品写入。

## 5. `recovery_unresolved` 的人工核查与解除

1. `recovery_unresolved` 仅追加告警记录，不修改业务表，不代表 committed/failed，不解除门禁。
2. 自动启动扫描/后续恢复扫描遇到已标记 `recovery_unresolved` 的 operation 不再自动改写或重复判定；产品保持 409/`40905` 阻塞。
3. 人工处理必须走本地受控 CLI/运维流程（设计为 `tools/admin-api/audit_manual_resolve.php` 或等价工具；不暴露 HTTP 解锁接口），至少要求显式提供：
   - `operation_id`、`product_id`、`admin_id`/操作者身份、人工核查说明 `reason`、裁定 `resolved_as=committed|failed`；
   - 操作前展示/记录当前数据库 revision、pending 记录的前后 revision 以及裁定依据；
   - 经 R1 F-02 持久化适配器追加 `result=manual_resolution`、`resolved_as`、`operator`、`resolved_at`、`reason` 到审计文件。
4. 只有 `manual_resolution` 持久化追加成功后，产品门禁才解除；人工流程不得直接改业务表来“修复”UI，也不得通过删除审计行解锁。人工裁定保留原始 pending/unresolved 记录（append-only），不得改写历史。
5. 若人工工具追加失败：门禁保持 BLOCKED，返回错误并告警；下次重试。

## 6. 错误码补充（API 合同修订草案）

| HTTP | code | message | 场景 |
| ---: | ---: | --- | --- |
| 409 | `40905` | `PENDING_RECOVERY` | 目标 product_id 存在未关闭 pending 或 recovery_unresolved，写请求被门禁拒绝 |
| 503 | `50302` | `AUDIT_GATE_UNAVAILABLE` | 审计存储/索引不可读、损坏、启动扫描未完成、全局恢复锁不可用等，无法确定 pending 状态，写请求 fail-closed |

原有错误码保持：`422/42202 NO_CHANGES`、`503/50301 COMMIT_RESULT_UNKNOWN`、`409/40903` revision 冲突、`409/40902` 一致性/保护错误、`422/42201` 校验错误等。合同仍为 `PROPOSED_NOT_FROZEN`。

## 7. 必测项（Stage 2-C，仅隔离测试库与测试替身）

1. **A 提交结果未知后 B 被拒绝**：对产品 P 执行操作 A，模拟“数据库已提交但客户端收到连接异常”，A 返回 503/`50301` 且审计保留 pending_commit；在恢复扫描前对 P 发起操作 B（带正确或错误 revision 均测），断言 B 返回 409/`40905 PENDING_RECOVERY`，产品/搜索表与审计均无 B 的写入。
2. **A 恢复完成后 B 才能继续**：恢复扫描确认 A 为 committed（或 failed）并持久化追加后，再以最新 revision 发起 B，断言 B 可正常完成；若 B 使用旧 revision 则返回 409/`40903`，不能覆盖恢复后状态。
3. **防止 F-10 构造场景**：A pending 期间尝试让 B 把产品字段改回 A.before 或改为 A.expected_after；断言 B 在门禁处被拒绝，不进入事务，恢复程序随后对 A 的判定不受 B 干扰。
4. **服务重启不丢门禁**：写入 pending 后重启 Admin API（或重新初始化服务内存），启动扫描完成前写接口拒绝；扫描发现 pending 后，目标产品写请求被 409/`40905` 拒绝，直到恢复结果持久化。
5. **审计不可读/缺失不能默认无 pending**：将审计文件设为不可读/损坏/目录不可用（测试环境受控注入），写请求返回 503/`50302`，不写数据库；恢复可读后按审计内容重建门禁。
6. **unresolved 不自动解锁**：构造 current_revision 既不等于 before 也不等于 expected_after，恢复追加 `recovery_unresolved`；重启/再次扫描/写请求仍 409/`40905`；只有人工 `manual_resolution` 持久化后门禁才解除；人工记录保留原始 pending/unresolved。
7. **并发同产品写入串行化**：两个并发更新同一产品；一个获得门锁进入 pending/提交，另一个在门锁/门禁/ revision 处被拒绝或冲突，不产生交错覆盖，不绕过 pending 门禁。
8. **create pending 阻塞后续 update**：新增操作提交结果不确定留下 pending 后，针对该新 product_id 的更新返回 409/`40905`；恢复确认后按最新 revision 允许更新；其他新 id 的新增不受误伤（仍遵守唯一键与 PartUrl 锁）。
9. **轮转文件覆盖**：将含未关闭 pending 的记录放在轮转文件中，活动文件为空；写请求仍被阻塞；恢复/门禁扫描覆盖轮转文件；保留期清理不得删除含未关闭 pending/unresolved 的文件。
10. **恢复追加失败**：恢复得到 committed/failed 但审计追加失败（测试替身/权限注入）时，门禁保持阻塞，不释放；下次恢复可重试，不丢原 pending。
11. **锁超时 fail-closed**：产品门锁被占用/不可用且超时，写请求拒绝，不绕过门禁写入；锁文件残留但审计无 pending 时仍需按审计检查，不可因锁文件存在误判或无锁写入。
12. **恢复期间并发写测试必须验证数据库行数与内容**：门禁拒绝的 B 不改变产品/搜索表，不产生 B 的 pending/committed/failed 审计；同时验证只读接口仍可按权限读取（若实现允许）。

## 8. 保留披露与边界

- F-02：PHP 7.4 外部持久化助手仍为设计方案，尚未实现/实测；持久化语义须在 Stage 2-C 实际测试，无法验证则禁用写接口。
- F-06：Stage 1 F-01～F-04 修正仍未进入固定源码提交；F-02 PID 场景仍仅静态检查。
- F-07：R3 清单为实施方自校验；原 Stage 2-A 17 项与 R2 清单未独立复算的披露保留；R1 5/5 独立通过仅记于 R1。
- 本 R3 未写源码、未创建 fixture、未修改任何数据库，未启动 Stage 2-B/C；授权边界保持 `NOT_STARTED` / `NOT_GRANTED`。