# Stage 2-A R1 技术修订规范（F-01～F-05）

- 日期：2026-12-29
- 基线：Stage 2-A 原固定审核包 `bda7870e49c866115dfc346eaae87971c4ebf09d`
- 性质：规范性设计修订；仅用于 Stage 2 后续实施与复审，**未编写实现代码、未执行测试库 DDL、未连接生产数据库**
- 效力：与原 `STAGE2A_DATA_CONSISTENCY_AND_DB_IMPACT.md`、`STAGE2A_PRODUCT_API_CONTRACT_DRAFT.md`、`STAGE2A_DATA_MODEL_AND_FIELD_RULES.md` 冲突时，在 Stage 2 设计范围内以本文件为准；原审核包字节不变
- 合同状态：仍为 `PROPOSED_NOT_FROZEN`

## 1. 环境事实复核（2026-12-29 本地）

| 项目 | 复核结果 |
| --- | --- |
| PHP | `PHP 7.4.3 (cli) NTS Visual C++ 2017 x64` |
| `fsync()` | **不存在**（`function_exists('fsync') === false`） |
| `fflush()` | 存在 |
| MySQL | `5.7.26`，`Win64` |

该复核只读执行，不修改任何数据库或源码。F-02 的持久化设计据此修订。

## 2. F-01：MySQL 5.7 命名锁名称规范

### 2.1 规范

1. 锁名长度必须 **不超过 64 字符**（MySQL 5.7 限制，按字节/字符的 ASCII 输出均为 49）。
2. 固定格式：

```text
mka_purl_<sha1_hex_40>
```

- 前缀 `mka_purl_` 固定 9 字符。
- `<sha1_hex_40>` = `sha1('morrishk-admin:parturl-v1:' . $partUrl)` 的小写 40 位十六进制；`$partUrl` 为服务端按 `Str::getLinks(PartNumber)` 生成的派生值（UTF-8 原样参与哈希）。
- 总长度固定 49 字符，不使用可变前缀或拼接原始 `PartUrl`。
3. 代码必须显式断言 `strlen($lockName) <= 64`；断言失败视为服务端配置/实现错误，拒绝写操作（不截断锁名，避免碰撞）。
4. `GET_LOCK($lockName, 5)` 返回值处理：
   - `1`：取得锁，进入 `try/finally`，在事务结束（提交或回滚）后无论成败都 `RELEASE_LOCK($lockName)`；
   - `0`：等待超时，回滚事务，返回 409/`40902`（一致性忙/锁超时），不得继续写入；
   - `NULL`：发生错误，回滚事务，返回 409/`40902` 或脱敏 500，不得继续写入。
5. 锁只在新增时用于 `PartUrl` 串行化查重与插入；编辑不改变 `PartNumber`/`PartUrl`，不使用该锁。
6. 注意 `GET_LOCK` 不是事务作用域锁：必须在 `finally` 释放，不能依赖 `ROLLBACK` 释放；应用连接断开时由 MySQL 释放。

### 2.2 必测项（Stage 2-C，仅在隔离测试库/连接上执行）

1. 单元/静态断言：不同 `PartUrl` 生成的锁名长度均 <= 64，且格式为 `mka_purl_[0-9a-f]{40}`。
2. **MySQL 5.7.26 真实集成测试**（两个独立数据库连接，不操作 `morris`）：
   - 连接 A 获取 `lock(A)`；连接 B 以 1 秒超时请求 `lock(A)`，断言返回 `0`（同 `PartUrl` 互斥）；
   - 连接 B 以 1 秒超时请求 `lock(B)`，断言返回 `1`（不同 `PartUrl` 锁名不意外冲突），随后释放；
   - 连接 A/B 释放后，连接 B 可重新获取 `lock(A)` 返回 `1`；
   - 校验 `IS_FREE_LOCK` / `IS_USED_LOCK` 的释放结果。
3. HTTP 并发测试：两个并发 `POST /api/admin/products` 使用相同 `PartNumber`/`PartUrl`，断言恰好一个 201、一个 409/40901 或 409/40902，不产生重复行；两个不同 `PartUrl` 可并发成功（若测试夹具允许）。
4. 测试记录锁名长度、超时与释放；不得通过截断锁名绕过 64 字符限制。

## 3. F-02：PHP 持久化能力与 JSONL 审计写入适配器

### 3.1 明确结论

- 当前本地 Admin API 运行环境为 PHP 7.4.3，**没有原生 `fsync()`**；不得在实现中直接调用 `fsync()`，也不得在不存在时静默跳过同步后声称审计记录已持久化。
- `fflush()` 仅刷新 PHP 用户态缓冲到操作系统，不等于落盘持久化；**单独使用 `fflush()` 不能作为满足崩溃恢复要求的审计持久化原语**。

### 3.2 双路径持久化适配器（`AuditDurableAppender` 契约）

Stage 2-C 实现前必须二选一并通过验证：

**路径 A（推荐用于未来生产/受支持运行时）：PHP >= 8.1 原生 `fsync`**

- 文件以追加模式打开；`flock($handle, LOCK_EX)` 获取独占锁；
- `fwrite()` 写入一行 JSON；检查写入字节数等于预期长度；
- `fflush($handle)`；随后 `fsync($handle)` 并断言返回 `true`；
- `flock($handle, LOCK_UN)` 并关闭；任何一步失败均按 §3.3 失败策略处理。

**路径 B（当前 PHP 7.4.3 本地环境的受控替代）：外部持久化追加助手**

- 提供独立、可验证的本地助手（Stage 2-C 计划实现 `tools/admin-api/audit_append.ps1`，由本地 Windows PowerShell 执行）：
  - 通过标准输入接收单行 JSON（不经命令行参数，避免引号/长度/敏感参数暴露）；
  - 使用 .NET `System.IO.FileStream` 以追加方式打开审计文件（`FileMode.Append`、`FileAccess.Write`、`FileOptions.WriteThrough`，并配合命名互斥锁串行化写入）；
  - 写入 UTF-8 字节后调用 `$stream.Flush($true)`（将文件缓冲刷新到磁盘）并关闭；
  - 成功退出码 0；打开/锁/写入/刷新/关闭任一失败返回非 0，并在 stderr 输出脱敏错误；
  - PHP 通过 `proc_open` 调用并检查退出码、超时与 stderr；非 0/超时/不可执行一律视为写入失败。
- 该助手及其持久化语义必须在 Stage 2-C 实现时由真实集成测试验证；在此之前不得把 `fflush` 声明为已落盘。
- 如无法提供/验证路径 A 或路径 B，Stage 2-C 写操作必须 fail-closed 拒绝（409/`40902`），而不是降级跳过同步。

### 3.3 启动前探针与失败策略

1. Admin API 启动（或首个写请求前的持久化能力检查）必须运行一次探针写入：对 `runtime/admin-api/` 下专用探针文件追加一行并执行所选路径的落盘操作，验证退出/返回成功；探针失败则记录脱敏错误并**禁用全部产品写接口**（返回 409/`40902`），读接口可继续按既有权限运行。
2. 每次审计写入（`pending_commit`、`committed`、`failed`、`recovery_*`）失败处理：
   - 提交前 `pending_commit` 写入失败 → 回滚业务事务，返回 409/`40902` 或 500/`50000`，不返回成功、不留下数据修改；
   - 提交后 `committed` 确认写入失败 → 不回滚已提交事务，记录错误日志并触发可观测告警；已有 `pending_commit` 提供可追踪性，下一次启动/恢复扫描按 §5 核对并补记或标记待人工核查。
3. 审计记录字段保持原规范，不得包含密码、Cookie、Session ID、CSRF Token、数据库凭据、完整路径或敏感值。
4. Stage 2-C 必测：
   - 在 PHP 7.4.3 环境下验证路径 B 助手成功写入并返回 0；验证探针失败会禁用写接口；
   - 模拟助手非 0/超时/不可用：`pending_commit` 写入失败时业务回滚、数据库无残留、响应非成功；
   - 验证审计文件中不出现敏感字段；验证文件锁/并发追加不产生交错 JSON 行。

## 4. F-03：搜索索引状态冻结（编辑）

### 4.1 唯一允许的实现策略

编辑事务内，锁定产品行并通过 `revision` 校验后，按以下顺序处理 `snsii_product_search`：

1. **读取旧产品关键字段**：记录当前（更新前）`PartNumber`、`BigCat`、`SmallCat`、`Mid`。
2. **锁定搜索索引行**：`SELECT id, PartNumber, BigCat, SmallCat, Mid FROM snsii_product_search WHERE id = :id FOR UPDATE`。
3. 分支处理：
   - **恰好 1 行且关键字段与旧产品行完全一致**：执行产品白名单更新；随后在同一事务内更新搜索行；断言 `UPDATE` 影响行数为 1（若为 0 视为异常回滚 409/`40902`）；提交。
   - **0 行（搜索行缺失）**：执行产品白名单更新；在同一事务内 `INSERT` 新的搜索行（使用产品 id 与新关键字段）；记录 `search_index_repaired` 异常审计事件并触发告警；提交。若 `INSERT` 失败（如主键冲突/数据库错误）→ 回滚整个事务，返回 409/`40902`。
   - **恰好 1 行但关键字段与旧产品行不一致**：**拒绝修改**，回滚事务，返回 409/`40902`；记录异常审计/告警；不得自动覆盖/修复未知状态。
   - **多于 1 行或查询异常**（防御性；`id` 为主键理论上不应出现）：拒绝修改，回滚，返回 409/`40902`，告警，不自动处理。
4. 新增流程保持：插入产品主档 → 使用返回 id 插入搜索行；任何一步失败回滚。若搜索行主键冲突（异常），回滚并返回 409/`40902`。

### 4.2 异常与测试

- “修复”仅允许用于**搜索行缺失**这一种明确可判定状态；关键字段不一致/重复行/查询异常均 fail-closed，不允许自动修复或覆盖。
- Stage 2-C 必测：
  1. 正常编辑：产品与搜索行同步更新；
  2. 删除测试库中某产品的搜索行后编辑：同一事务内补建成功，产品与搜索行恢复一致，审计/告警记录包含 `search_index_repaired`；
  3. 篡改测试库搜索行关键字段（如 `Mid` 与产品不一致）后编辑：返回 409/`40902`，产品与搜索行均保持原样；
  4. 强制搜索行更新/插入失败：整个事务回滚，产品与搜索行均无半提交；
  5. 断言 `search_index_repaired` 仅发生在缺失分支，且审计不含敏感值。

## 5. F-04：JSONL 预写崩溃窗口与恢复机制

### 5.1 `pending_commit` 记录必需字段

```json
{
  "timestamp": "2026-12-29T12:00:00+08:00",
  "event_id": "uuid-v4",
  "operation_id": "uuid-v4",
  "request_id": "...",
  "admin_id": 1,
  "action": "product.create|product.update",
  "product_id": 10001,
  "before_revision": "sha256-... 或 null(create)",
  "expected_after_revision": "sha256-...",
  "changed_fields": ["Mid", "Quantity"],
  "result": "pending_commit"
}
```

- `product_id`：新增在 `INSERT` 产品行取得自增 id 后、提交前写入；编辑使用路径 id。
- `before_revision`：编辑为事务内 `SELECT ... FOR UPDATE` 后的当前 revision；新增为 `null`。
- `expected_after_revision`：按编辑后的字段计算出的目标 revision；新增按插入行计算出的 revision（可从事务内更新后行计算；不得依赖客户端提供）。
- `event_id`/`operation_id` 为 UUID v4；同一业务操作的所有记录共享 `operation_id`。

### 5.2 正常写入时序（保持修订后的两阶段）

```text
BEGIN
  校验/锁/写产品主档与搜索索引（业务 SQL，尚未提交）
  生成 operation_id、before_revision、expected_after_revision
  追加 pending_commit（经 F-02 持久化适配器并同步）  <-- 失败则 ROLLBACK，返回失败
  COMMIT                                                <-- 失败则尝试追加 failed 并回滚
  追加 committed（同 operation_id，经持久化适配器）      <-- 失败则错误日志+告警，保留 pending_commit
```

### 5.3 启动/恢复扫描

1. 恢复程序位置：Admin API 启动时执行一次恢复扫描；同时提供显式 CLI 入口（例如 `php tools/admin-api/audit_recover.php`）供运维手动运行；使用独立锁文件/互斥锁确保同一时刻仅一个恢复进程，拿不到锁则跳过并记录告警。
2. 扫描 `audit-YYYYMMDD.log` 等当前保留的审计文件（按操作保留/轮转规则；不删除未解决记录）：
   - 解析 JSONL；若遇到无法解析/截断行，不自动删除、不截断文件；记录告警并停止对该文件的自动恢复，保留人工核查；
   - 以 `operation_id` 分组，识别存在 `pending_commit` 且不存在 `committed`、`failed`、`recovery_unresolved` 的操作；
   - 对每个未确认操作，先仅针对隔离测试库做只读查询（恢复程序自身不得写业务表，也不得访问 `morris`）：按 `product_id` 读取当前产品行并计算当前 revision；
3. 判定规则：
   - `action=product.update` 且当前 revision == `expected_after_revision` → 可确认已提交：追加 `committed` 记录，带 `recovered=true`、`recovered_at`、`reason=revision_matches_after`；
   - `action=product.update` 且当前 revision == `before_revision` → 可确认未生效：追加 `failed` 记录，带 `recovered=true`、`reason=revision_matches_before`；
   - `action=product.create` 且按 `product_id` 找到记录且其 revision == `expected_after_revision` → 追加 `committed`（`recovered=true`）；
   - `action=product.create` 且按 `product_id` 未找到记录 → 追加 `failed`（`recovered=true`，`reason=product_absent`）；
   - 记录/产品不存在但无法按上述唯一条件判定、查询失败、revision 既不等于 before 也不等于 after、发现多条同 id/数据异常 → 追加 `recovery_unresolved`，写入告警；**不自动认定成功或失败，保留待人工核查**；后续自动扫描跳过已标记 `recovery_unresolved` 的 operation，直到人工处理（人工处理需独立记录，不在自动恢复中臆断）。
4. 恢复追加写入同样经 F-02 持久化适配器；恢复追加失败则保留原 `pending_commit` 不变，记录告警，等待下次恢复尝试。
5. 恢复扫描只能追加审计记录、不得修改 `snsii_product`/`snsii_product_search`/`snsii_product_category`；不得把未确认记录直接改写成 committed。

### 5.4 必测项（Stage 2-C）

1. 正常成功：存在 pending_commit 且 DB 行 revision == expected_after → 恢复追加 committed（recovered=true）；
2. 正常回滚/未生效：pending_commit 且 DB 行 revision == before_revision → 恢复追加 failed（recovered=true）；
3. 新增 pending_commit 且产品行存在且 revision 匹配 → committed；产品行不存在 → failed；
4. 记录存在但 revision 与 before/after 均不匹配 → 追加 recovery_unresolved，不改业务表、不标 committed/failed；
5. 两个恢复进程并发启动只允许一个执行，另一个跳过并告警；
6. 损坏/截断 JSONL 行 → 不删除文件、不自动修正，告警并停止该文件自动恢复；
7. 恢复追加失败 → pending 保留、告警、下次可重试；
8. 审计与恢复日志不含密码、Cookie、Session ID、CSRF Token、数据库凭据。

## 6. F-05：分页性能与 collation 一致性

### 6.1 Stage 2-B 查询与分页要求

1. 初期仍保留：`pageSize` 1..100（默认 20）、`page` 最小 1、最大偏移上限 100,000、固定 `ORDER BY id ASC`、只读隔离合成测试库（不得擅自读取生产数据）。
2. Stage 2-B 实现/验收必须提供查询计划与响应时间证据（仅针对隔离测试库合成数据，不能冒称千万级生产性能）：
   - 对 `WHERE id = ?`、`WHERE PartNumber LIKE 'prefix%' ORDER BY id ASC LIMIT ...`、`WHERE BigCat = ?`、`WHERE SmallCat = ?`、`WHERE Mid = ?` 以及 `COUNT(*)` 统计查询记录 `EXPLAIN` 输出与执行时间；
   - 记录是否出现全表扫描/文件排序，以及原因；将结果写入 Stage 2-B 报告；
   - 不因测试库数据量小就宣称千万级表查询已优化；如后续获准接触只读数据源，须另行授权并记录真实查询计划。
3. 深分页风险保持披露；游标分页仅作为后续候选，不在 Stage 2-B 擅自引入。

### 6.2 Collation 对齐

1. 本地 `morris.snsii_product` 为 `utf8_general_ci`；为避免测试库 `utf8mb4_unicode_ci` 与现库行为差异，Stage 2-C fixture 的三张表应使用与观察到的现库一致的 `CHARACTER SET utf8 COLLATE utf8_general_ci`（表级明确指定；若后续生产 DDL 核实不同则另做决策）：
   - `snsii_product`：`DEFAULT CHARSET=utf8 COLLATE=utf8_general_ci`
   - `snsii_product_search`：`DEFAULT CHARSET=utf8 COLLATE=utf8_general_ci`
   - `snsii_product_category`：`DEFAULT CHARSET=utf8 COLLATE=utf8_general_ci`
2. 必须新增测试覆盖（仅隔离测试库）：
   - `PartNumber` 唯一性在大小写差异下（如 `SYN-ABC` 与 `syn-abc`）被预检/唯一键拒绝；
   - 前置/尾随空格行为按 MySQL 5.7 `utf8_general_ci` 实际行为记录测试断言，避免测试环境与实际生产不一致；
   - 中文 `Description` 与中英文混合值可正确存取；
   - `PartNumber` 前缀查询大小写不敏感行为（如 `LIKE 'syn-%'` 匹配 `SYN-0001`）写入契约测试预期；
   - 排序如需使用（本 API 固定 `ORDER BY id ASC`），记录 `id` 排序与 collation 无关；若未来增加按 `PartNumber` 排序，必须先重新评估 collation/索引。
3. 任何测试结果必须在 Stage 2-B/C 报告中注明所用 fixture collation 与生产观察值一致；不得在未实测时声明已验证 collation 行为。

## 7. 修订算法补充（D2A-05 关联）

原文档的 `revision` 方案保持不变并补充精确规范：

- 输入为数据库当前/目标行的全部 20 个字段，按固定顺序：
  `id, PartNumber, PartUrl, BigCat, SmallCat, Mid, Description, Quantity, InStock, UnitPrice, ImgId, PdfId, DataAttr, PriceNew, Md5, Image, Pdf, IsPut, Lifecycle, RoHS`
- 规范化：字段名按固定顺序组成 JSON 对象；整数/小整数按十进制字符串（或整数，但在 PHP/MySQL 之间统一转换规则后固定）；`UnitPrice` 按数据库精确字符串（如 `12.50000`）；`NULL` 保持 JSON `null`，不把 `NULL` 与空串混同；`Image`/`Pdf` 即使不对外返回原始值仍参与内部哈希计算（使只读字段变化也可检测）；数组使用 `JSON_UNESCAPED_UNICODE | JSON_UNESCAPED_SLASHES` 紧凑编码（不插入多余空格）；对 UTF-8 字节串计算 SHA-256。
- 输出：`sha256-<64位小写hex>`。
- 编辑流程必须在事务内 `SELECT ... FOR UPDATE` 后重新计算数据库当前 revision 与客户端 `revision` 比较；不一致即回滚并返回 409/`40903`。不得采信前端给出的“新 revision”。
- `expected_after_revision` 必须由服务端事务内由实际将写入的值计算，不取自请求体；用于审计恢复核对。

## 8. 测试前置与阶段边界

本 R1 不执行上述 Stage 2-C 测试，只将其列为 Stage 2-C 实施与验收的必测项；当前未建立 fixture、未编写 Stage 2-B/C 代码。所有测试与实现都必须等待 Owner 对 D2A-01～06 的最终决定、Stage 2-B 授权及后续阶段授权。