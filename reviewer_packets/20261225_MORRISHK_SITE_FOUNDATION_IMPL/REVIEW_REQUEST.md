# WO-MORRISHK-SITE-FOUNDATION-01 独立复核请求（R4：仅 F-02 租约生命周期边界修正）

## 0. 当前状态声明

- 本请求仅提交本轮 **F-02** 定向修正供独立 Reviewer 复核；实施方不自行宣称 F-02 关闭，不请求 Owner 验收（验收由 Reviewer 结论与 Owner 决定）。
- **F-01**：Reviewer 已判 **CLOSED / PASS**，本轮未改动任何 F-01 实现文件（`ProductMapper.php` 等保持原样）。
- **F-03**：Reviewer 已在 `cdefc19` 上判定顺序与并发语义均 **PASS 关闭**，本轮未改动 F-03 实现与测试代码（`MockInquiryService.php`、`InquiryStore.php`、`CacheInquiryStore.php`、`InquiryConcurrencyTest.php`、`InquiryController.php`、`ProviderErrorMapper.php` 等均保持 `cdefc19` 原样）。
- 未扩大授权：仍限本地合成 Mock 闭环；未启用真实 Ds Bit/Keycloak/数据库/凭证；实施分支未 push、未合并 `main`。

## 1. 本轮固定复核目标

| 项目 | 值 |
|---|---|
| 复核目标 commit（REVIEW_TARGET） | `$target` |
| 目标 tree | `$tree` |
| 父提交（上一轮 R3 目标） | `$parent` |
| 原始应用基线 commit | `$origBaseline` |
| 实施分支 | `feat/20261225-morrishk-site-foundation-01` |
| 上一轮审核提交（R3） | `3ce030433a5d805dd7c077d3cfb8e17e235a4d87` |
| 本轮变更规模 | `cdefc19..fd25ab5`：15 files changed（M 14 / A 1），667 insertions(+), 205 deletions(-) |

## 2. 审核资料位置与核验方式

审核资料已推送到审核资料仓库 `esanwu-bot/morrishk-site-upgrade-review` 的审核分支 `review/20261225-morrishk-site-foundation-impl`（具体审核提交 SHA 见交付说明，审核分支 HEAD 即本轮材料）。

审核包目录：`reviewer_packets/20261225_MORRISHK_SITE_FOUNDATION_IMPL/`

- `REVIEW_REQUEST.md`（本文件）、`DIFF_SUMMARY.md`
- `SOURCE_REVIEW/`：本轮 `cdefc19..fd25ab5` 的 **15 个变更文件完整原文**（按原路径保存）+ `MANIFEST.md`（含 commit/tree、每文件 Git blob SHA-1 与 SHA-256）+ `SHA256SUMS.txt`（15 项）
- `EVIDENCE/`：本轮重新执行的 `codecept-mockapi.log`（57 tests / 1323 assertions）及四模式 E2E 日志、既有构建日志与截图
- `SHA256SUMS.txt`：审核包自身文件清单（不含自身）
- `morrishk-site-foundation-01-12f1085-full.bundle`：按 Reviewer 指示**本轮未重新上传 bundle**，既有 bundle 保留原样（仅对应旧目标 `12f1085`，作基线历史参考，不作为 `fd25ab5` 的载体）

复核命令：

```bash
# 1) 审核分支内核对 SOURCE_REVIEW 的 15 项 SHA-256
cd reviewer_packets/20261225_MORRISHK_SITE_FOUNDATION_IMPL/SOURCE_REVIEW
sha256sum -c SHA256SUMS.txt        # 预期 15/15 OK

# 2) 核对 SOURCE_REVIEW 各文件与审核分支提交树内 blob 一致，并与 MANIFEST.md 中 Git blob SHA-1 一致
git rev-parse HEAD:reviewer_packets/20261225_MORRISHK_SITE_FOUNDATION_IMPL/SOURCE_REVIEW/service/products/FileProductCache.php
# 预期等于 MANIFEST.md 对应行：FileProductCache.php 的 Git blob SHA-1

# 3) 审核包整包哈希核验
cd ../ && sha256sum -c SHA256SUMS.txt
```

对应性说明：`SOURCE_REVIEW/` 所有文件由执行方用 `git cat-file blob {$target}:<path>` 从目标提交对象直接读取（canonical LF、非工作区拷贝），提取时逐文件 `git hash-object` 与 `git rev-parse {$target}:<path>` 全部一致；提交到审核分支后，执行方又比对了审核提交树 `HEAD:…/SOURCE_REVIEW/<path>` 与 `{$target}:<path>` 的 blob SHA-1，15/15 一致。

## 3. F-02 修正说明：为什么改用持有式 OS flock 句柄锁

### 3.1 针对的 Reviewer 问题

上一轮 `cdefc19` 虽然做到了“读 token → 比 token → 清 token”的临界区原子释放，但互斥所有权仍依赖“30s 租约 TTL”，而 PHP 预算检查（20s）只在仓储函数返回之后执行，不能中止正在阻塞的同步调用。若 A 阻塞/暂停超过 30s，B 会因租约到期取得新锁开始第二次刷新，A 随后恢复执行——两个刷新任务出现重叠。

### 3.2 本轮方案：互斥绑定实际执行生命周期，不再按时间到期转让锁

- **放弃 TTL 到期抢锁**：移除 `ProductViewService::REFRESH_LEASE_TTL_SECONDS`、`FileProductCache::DEFAULT_LOCK_TTL_SECONDS`、`ArrayProductCache` 的锁 TTL 逻辑与注入时钟抢锁分支（全仓库已无残留引用）。
- **`FileProductCache` 持有式句柄**：
  - `acquireRefreshLock(key)`：非阻塞 `flock(LOCK_EX|LOCK_NB)` 成功后，**保持该文件句柄持续打开**，存入 `$heldLocks[$key]`，直接返回唯一 `token`（不在 acquire 末尾 `flock(LOCK_UN)` / `fclose`）。若已被其他进程持有，`flock` 立即失败并 `fclose` 返回 `null`。Windows 下他人持锁时 `fopen` 可能报 `Permission denied`，仅对 `fopen` 失败做 **50ms** 有界重试，锁占用本身由非阻塞 `flock` 立即判定。
  - 锁文件 `product-locks/<sha1>.lock`（永不 unlink）中仍写入 `token` 和 `lease_expires_at`，但 `lease_expires_at`（参考值 `DEFAULT_LEASE_REFERENCE_SECONDS = 30`）**只是诊断元数据**，加锁/抢锁/释放逻辑均不读取、不比较它。
- **覆盖完整写缓存生命周期**：`ProductViewService` 中 `$this->cache->set(...)` 位于 `$refresh` 闭包内，而 `refreshSingleFlight` 在 `$refresh()` 返回之后才进入 `finally { releaseRefreshLock($key, $token); }`。因此 `FileProductCache` 持有的 OS 排他 `flock` 句柄覆盖 **仓储读取 → 结果过滤 → 写缓存 → 释放句柄** 全过程。新 owner 只能在旧 owner 写完缓存并释放句柄之后取得锁，时间线严格先后，**旧 owner 不可能在新 owner 之后写缓存**。
- **释放安全**：`releaseRefreshLock` 只释放本实例 `$heldLocks[$key]` 中句柄且 `hash_equals` 匹配 token 的记录；其他实例调用、旧 token 迟到释放、错误 token 释放均为严格 no-op。释放钩子 `beforeReleaseCommit` 在自身 `LOCK_UN` 之前执行（句柄仍持锁）。
- **进程崩溃/被杀不死锁**：持有进程若被 `kill` 或异常退出（无 `finally`），PHP 进程终止关闭全部文件句柄，操作系统自动释放 `flock`，其他进程无需等待 30s 即可获锁。
- **预算参数定位调整**：`REFRESH_MAX_DURATION_MS`（20s）仅作为结果发布保护保留（超预算结果不写缓存、按 `ProviderTimeoutException` 抛出），互斥不再依赖“预算 < 租约”数值假设。

### 3.3 明确披露的运行语义（非隐藏限制）

- 若持锁进程**长期挂起但不退出也不释放句柄**，锁不会按 TTL 自动解锁；等待者在 `refreshWaitTimeoutMs`（默认 5000ms）后 fail-closed 抛 `ProviderTimeoutException`（HTTP 503 `50301`），**绝不绕过锁并发调用仓储**。这是刻意选择的 fail-closed 行为，优于锁过期后并发重复刷新。
- 锁为本机文件系统 OS `flock` 语义，不含跨机分布式锁保证（与本轮合成 Mock 边界一致）。
- PHP 无法强制中止正在执行的同步仓储函数体本身，超预算保护保证超预算结果不发布；互斥则由句柄持续持有保证，不依赖超时中止。

## 4. 新增与更新的定向测试（`tests/mockapi/SingleFlightAndLockTest.php`）

1. `testOwnerExecutingPastLeaseBoundaryKeepsMutualExclusionAndResultIntegrity`（新增）：
   - 子进程 A 以参考租约 **1s** 取得锁并阻塞在仓储 **2.0s**（真实越过参考租约边界，脚本直接从锁文件读取真实 `lease_expires_at` 并在结束时断言 `exit_at > lease_expires_at`）。
   - 父进程 B 在等待期间跨越 1s 租约到期时刻，设置等待超时 5000ms。
   - 断言：B 的 `repo->searchCalls === 0`、返回 `cache_status === 'hit'` 且 `total` 与 A 完全一致；共享仓储并发统计文件记录 `max_active === 1`、`total_calls === 1`、`active === 0`；B 的完成时间戳也晚于 A 的参考租约到期时间。
2. `testWaiterTimesOutPastLeaseBoundaryWithoutTakingOverWhileOwnerStillRuns`（新增）：
   - 子进程 A 执行 2.2s（参考租约 1s）；父进程 B 等待超时 1.6s（**B 超时时刻已超过 1s 参考租约到期时间，但 A 仍在执行**）。
   - 断言：B 抛 `ProviderTimeoutException`、B 仓储调用 0 次；在 A 尚未结束时读取共享并发统计 `max_active === 1`、`total_calls === 1`；A 结束后 B 重试直接 `hit` A 的缓存，仓储调用仍为 0。
3. `testOverBudgetLeaderReleasesSequentiallyAndCannotOverwriteNextOwner`（新增）：
   - 子进程 A 预算 150ms、仓储执行 300ms（超预算不写缓存并释放锁）；父进程 B 同时等待。
   - 断言：A 输出 `error=timeout`；B 顺序接管执行 1 次且 B 仓储开始时间 `>=` A 仓储结束时间（区间不重叠）；缓存最终为 B 的结果且可正常命中，`max_active === 1`。
4. `testKilledOwnerReleasesFlockWithoutWaitingForLeaseExpiry`（新增）：
   - 子进程持锁（参考租约 30s）后 `sleep(30)`；父进程确认此时无法抢锁后 `proc_terminate` 强制杀死子进程。
   - 断言：父进程在 **< 2s** 内取得新 token（证明 OS 回收 `flock`，无需等待 30s 租约）；已死进程的 token 迟到释放不影响新持有者。
5. `testStaleOwnerReleaseDoesNotDeleteLaterLock`（重写）：
   - 参考租约 1s 下 A 持锁 `usleep(1150000)` 真实越过 1s 参考边界后 B、C 仍无法获取；错误 token 释放无效；A 释放后 B 获取新 token，A 迟到重复释放与 C 的伪造释放均不能释放 B 的锁。
6. `testReleaseCriticalSectionSerializesWithConcurrentAcquireAcrossProcesses`（更新）与 `testFileProductCacheLockLifecycleConstantsAndNoTtlTakeoverConstant`（更新）：
   - 释放窗口 150ms 内父进程反复非阻塞获取全部返回 `null`，子进程释放后才可获取新 token；断言 `REFRESH_LEASE_TTL_SECONDS` 常量已移除。

保留原有 single-flight 测试（等待者不调用仓储、跨进程阻塞 leader 父进程 `searchCalls=0`、leader 异常释放接管、超预算结果不写缓存等），F-03 的 4 个跨进程并发测试原样保留。

## 5. 执行方验证结果（执行证据，供 Reviewer 独立复核，不替代其复跑）

- PHP 7.4.3 `php -l`：`controllers`、`components`、`service`、`config`、`tests/mockapi`、`tools`、`web/api` 共 **82 个文件 0 失败**。
- Codeception `mockapi`：**OK (57 tests, 1323 assertions)**（R3 为 53/1268）；最终提交代码连续 **10 次**全套运行均 OK（含新增 4 个跨进程边界用例，单次全套约 30s 级别）。
- 四模式 E2E（每模式独立清缓存、启停服务并确认 3000/8080 端口释放）：real **50/50**、timeout **9/9**、dsbit **3/3**、mock **4/4**。前端未改，沿用此前前端测试与构建结论。
- 只读审核工作目录（执行方本机 `E:/workspace/.scratch/morrishk-site-foundation-impl-review`）：`core.autocrlf=false` 全新克隆 detached 于 `{$target}`，`git status --short` 0 行，`SHA256SUMS.txt`（116 项）**116/116 OK**。

## 6. 复核结论格式建议

```text
REVIEW_TARGET: fd25ab5811f9111c24cfd9f7309bcb171f68dbf9
F01_STATUS: CLOSED | OPEN
F03_STATUS: CLOSED | OPEN
F02_STATUS: CLOSED | OPEN
OVERALL: PASS | PASS_WITH_DISCLOSURE | CHANGES_REQUIRED
DISCLOSURES: ...
```