# Reviewer 审核请求 — WO-MORRISHK-SITE-FOUNDATION-01 实施交付独立复核（R3 定向修正：F-02 原子释放/租约、F-03 并发幂等；F-01 已关闭）

> 状态：实施方已按最新独立复核 `CHANGES_REQUIRED`（审核提交 `ec209f3b88b82769934c64649694c76411e2f835`、实施目标 `12f1085821125a3d1e3d65168be04bc1f2ab106d`）完成 **F-02 锁释放原子性与租约、F-03 并发幂等** 两处并发正确性定向修正与跨进程并发测试；**F-01 已获 Reviewer 复核 PASS 关闭，本轮未改动**。等待 Reviewer 复核，尚未进入 Owner 验收。
> 约束保持：实施分支不 push、不合并 `main`、不启用真实 Ds Bit Provider、不连接 Keycloak/真实数据库/外部服务；本轮仍限定在本地合成 Mock 闭环。

## 1. 复核目标（固定提交）

| 项目 | 值 |
|---|---|
| 工单 | `WO-MORRISHK-SITE-FOUNDATION-01`（R2 依据 `389d16b87c6b7f5440e76ec190ace58f8c2956dc`） |
| 应用基线 commit | `ca9a5615fe24c5882eae6e8286b0073e8afe4524` |
| 实施分支 | `feat/20261225-morrishk-site-foundation-01`（未 push 远端、未合并 `main`） |
| **本轮复核目标 commit** | **`cdefc196e515a13d39a893202ac5b4ac8707a62f`** |
| 目标 tree | `39ff5b93b45c338886c6aa6f145f1bbca20b32bc`（`git rev-parse cdefc196e515a13d39a893202ac5b4ac8707a62f^{tree}`） |
| 父提交（上一轮复核目标） | `12f1085821125a3d1e3d65168be04bc1f2ab106d` |
| 本轮差异（`12f1085..cdefc19`） | 22 files changed, 1198 insertions(+), 210 deletions(-)（M 19 / A 3；仅 F-02/F-03 实现、定向测试/子进程脚本、对应文档/证据与 `SHA256SUMS.txt`） |
| 累计差异（`5f2e4fd..cdefc19` / `ca9a5615..cdefc19`） | `5f2e4fd..cdefc19`：35 files changed, 2635 insertions(+), 265 deletions(-)；基线 `ca9a5615..cdefc19`：116 files changed, 8194 insertions(+), 108 deletions(-) |
| 提交链（未改写历史） | `4f5d3ca6` → `5f2e4fd9` → `12f10858` → **`cdefc196`** |
| F-01 状态 | 上一轮 Reviewer `PASS` 关闭；本轮 diff 不含 `ProductMapper.php` / `MappingAndPublicationTest.php` 等 F-01 文件 |

## 2. Reviewer 材料、只读目录与源码审查包

### 2.1 只读审核工作目录（本机可直接进入，canonical LF）

```text
E:\workspace\.scratch\morrishk-site-foundation-impl-review
```

- detached HEAD = `cdefc196e515a13d39a893202ac5b4ac8707a62f`，`core.autocrlf=false` 全新克隆检出，工作区干净：
  ```bash
  cd E:/workspace/.scratch/morrishk-site-foundation-impl-review
  git rev-parse HEAD     # cdefc196e515a13d39a893202ac5b4ac8707a62f
  git status --short     # 空
  sha256sum -c docs/implementation/WO-MORRISHK-SITE-FOUNDATION-01/SHA256SUMS.txt   # 115/115 OK（执行方已复核）
  ```
- 不含 `vendor/` 与 `frontend/node_modules/`；如需复跑测试可使用实施工作目录 `E:\workspace\独立站\morrishk-site-foundation-wt`（同一 HEAD `cdefc19`、工作区干净，备有 `vendor/` 与 `frontend/node_modules/`；其工作区按 `core.autocrlf=true` 部分文件为 CRLF，SHA 复算请以审核目录或 `SOURCE_REVIEW` 为准）。

### 2.2 审核包内容（审核分支 `reviewer_packets/20261225_MORRISHK_SITE_FOUNDATION_IMPL/`）

- `REVIEW_REQUEST.md`（本文件）
- `DIFF_SUMMARY.md`（本轮与累计差异统计、完整文件清单、SHA 核验记录）
- `EVIDENCE/`：更新后的 `codecept-mockapi.log`（53 tests / 1268 assertions）与四模式 `e2e-*-verify.log`（real 50 / timeout 9 / dsbit 3 / mock 4），以及前端构建日志和 12 张截图（前端未改，沿用）
- `SOURCE_REVIEW/`（**本轮逐文件复核主材料**）：本轮 `12f1085..cdefc19` 的 **22 个变更文件**按原路径保存的提交 blob 原文副本 + `MANIFEST.md` + `SHA256SUMS.txt`
- `SHA256SUMS.txt`：审核包自身全部文件清单（含 `SOURCE_REVIEW/` 与既有 bundle），审核包根目录执行 `sha256sum -c SHA256SUMS.txt` 预期全部 OK
- `morrishk-site-foundation-01-12f1085-full.bundle`：**按 Reviewer 指示本轮未重新上传 bundle**；该 bundle 仍为上一轮目标 `12f1085…` 的完整 bundle（含基线 `ca9a5615…` 完整历史），仅作基线/历史参考。本轮 `cdefc19` 的对象对应性通过 `SOURCE_REVIEW/` 中的 Git blob SHA-1、SHA-256 与审核分支内 `git rev-parse HEAD:<path>` 逐项核验（无需解包新 bundle 或原应用仓库）。

### 2.3 普通文本源码审查包 `SOURCE_REVIEW/`（固定提交原文，22 项）

- 路径：`reviewer_packets/20261225_MORRISHK_SITE_FOUNDATION_IMPL/SOURCE_REVIEW/`
- 提取方式：`git cat-file blob cdefc196e515a13d39a893202ac5b4ac8707a62f:<path>` 直接读取目标提交树 blob 字节写入 `SOURCE_REVIEW/<path>`，不读工作区、不过 eol/smudge 过滤器。
- 执行方校验（Reviewer 可独立复算）：
  - `git hash-object SOURCE_REVIEW/<path>` == `git rev-parse cdefc19…:<path>`：**22/22 一致**；
  - `SOURCE_REVIEW/` 内 `sha256sum -c SHA256SUMS.txt`：**22/22 OK**；
  - 在审核分支工作目录内 `git rev-parse HEAD:reviewer_packets/20261225_MORRISHK_SITE_FOUNDATION_IMPL/SOURCE_REVIEW/<path>` 与 `MANIFEST.md` 中的 Git blob SHA-1 完全一致（审核分支提交本身保证了 blob 对应性）。
- 未在本目录内的上一轮变更文件（如已关闭的 F-01 `ProductMapper.php`）保持 `12f1085` 版本不变，可在上一轮 `SOURCE_REVIEW` 或包内 bundle 核对。

## 3. 本轮定向修正说明（对应 Reviewer §4 五条要求）

### 3.1 要求 1：修复 `FileProductCache` 原子锁释放竞态（消除 `get()` + `hash_equals()` + `delete()` 分离操作）

- 修改文件：`service/products/FileProductCache.php`（重写锁实现），`service/products/ProductCache.php`（接口契约注释）。
- 实现要点：
  1. 锁状态不再存于 Yii `$cache`（不再使用 `pcl_*` 缓存项），而是存于独立锁文件 `product-locks/<sha1(key)>.lock`（避免 `clear()` 的 `flushValues` 误清锁）。内容仅为 JSON `{"token":"…","expires_at":…}`。
  2. 新增 `private function openCriticalSectionHandle(string $path, int $maxWaitMs = 1000)`：`fopen($path, 'c+')` 与 `flock($fh, LOCK_EX | LOCK_NB)` 放在**同一有界重试循环**内（间隔 2ms，最长 1000ms，每轮前 `clearstatcache()`），拿不到临界区就重试。兼容 Windows 下“他人持 `flock` 时 `fopen` 直接返回 `Permission denied`”的系统行为。
  3. `acquireRefreshLock` 与 `releaseRefreshLock` 的**读锁状态、比较、`writeLockState` 全部在同一 `flock` 临界区内执行**，且**锁文件从不 unlink**（释放时写入 `token=''`、`expires_at=0`），消除了 inode 删除/重建竞态和“读到 token 后、删除前锁过期”的 TOCTOU 窗口：
     - 若 A 的临界区先于 B 的 acquire 执行：A 只可能清除自己的 token，B 之后才取得新锁，无冲突；
     - 若 B 已先取得锁（A 临界区后于 B 执行）：A 在临界区内读到的当前 token 为 B 的 token，`hash_equals` 失败，不清除。

### 3.2 要求 2：补充锁租约与刷新最大执行时间的保护

- 修改文件：`service/products/FileProductCache.php`、`service/products/ArrayProductCache.php`、`service/products/ProductViewService.php`、`service/products/ProductServiceFactory.php`。
- 实现要点：
  1. **租约**：`FileProductCache::DEFAULT_LOCK_TTL_SECONDS = 30`、`ProductViewService::REFRESH_LEASE_TTL_SECONDS = 30`（`ArrayProductCache` 亦实现 30s 租约过期语义；`FileProductCache` 支持注入时钟与 `getLockTtlSeconds()` 供测试/核对）。`ProductServiceFactory` 用 `REFRESH_LEASE_TTL_SECONDS` 显式构造 `FileProductCache` 并指定 `runtime/api/product-locks`。
  2. **刷新执行预算**：`ProductViewService::REFRESH_MAX_DURATION_MS = 20000`（20s，小于 30s 租约，留 10s 安全余量），构造函数新增第 7 个可选参数 `int $refreshMaxDurationMs`。
  3. **超预算保护**：`refreshSingleFlight` 记录 `$this->refreshDeadlineAt`；`search`/`detail`/`home` 闭包在写 `$this->cache->set(...)` 前检查 `isRefreshWithinBudget()`，超预算不写缓存；`$refresh()` 返回后若超预算，抛 `ProviderTimeoutException('Refresh exceeded max execution budget')`（fail-closed 为 503，旧结果不返回给调用方）；`finally` 清 deadline 并按 owner token 释放锁。注：PHP 无法强制中止正在执行的同步 PHP 函数体本身，本保护确保超预算执行的结果不被发布/写缓存，并在文档中如实披露。
  4. **跨进程缓存可见性**：测试中发现 Windows/PHP 对 `filemtime`/`is_file` 的负向 stat 缓存会使并发等待者轮询时看不到 leader 刚写入的 `FileCache` 文件，已在 `FileProductCache::get` 入口加 `clearstatcache()` 修正，避免 leader 释放后等待者误判缓存未命中而重复调用仓储。

### 3.3 要求 3 & 4：修复询盘并发幂等/指纹竞争并增加并发测试

- 修改/新增文件：
  - `service/products/InquiryStore.php`：新增 `withExclusiveLock(callable $callback)` 端口方法。
  - `service/products/ArrayInquiryStore.php`：实现可重入计数临界区。
  - `service/products/CacheInquiryStore.php`：构造函数新增可选 `?string $lockDir = null`（默认系统临时目录 `morrishk-inquiry-locks`）与 `int $lockWaitTimeoutMs = self::LOCK_WAIT_TIMEOUT_MS`（3000ms）。互斥锁文件 `<lockDir>/inquiry-idem-mutex.lock`（不 unlink，内容不写 PII）；`fopen('c+')` 与 `flock(LOCK_EX | LOCK_NB)` 在同一有界非阻塞重试循环内（间隔 5ms，最长 3000ms），超时抛 `ProviderTimeoutException`（`ProviderErrorMapper` 映射为 503 `50301`，fail-closed，绝不双建）；`finally` 解锁并关闭句柄。
  - `service/products/MockInquiryService.php`：`createSyntheticResult` 把“读幂等键记录 → 读业务指纹记录 → 判定重放/冲突 → 生成响应 → 写 `idem` 与 `fp` 两条记录”整体包进 `$this->store->withExclusiveLock(...)`；冲突异常在临界区内抛出并由存储 `finally` 释放锁。
  - `config/api.php`、`service/products/ProductServiceFactory.php`：显式传入锁目录 `runtime/api/inquiry-locks`（记录值仍在本地 `FileCache` 的 `inq_<sha1>` 键，不落邮箱/型号原文）。
- 为什么不用“分别 `add` 幂等键与指纹键”：两个键的多次独立 `add` 无法同时原子，仍有多键交错问题；单一互斥临界区包住整个检查+占位写入序列，避免多键锁顺序死锁且保证跨键原子性。
- 新增并发测试（`tests/mockapi/InquiryConcurrencyTest.php` + `tests/mockapi/support/inquiry_worker.php`）：
  - `testConcurrentSameKeyDifferentPayloadCreatesOnceAndReplaysAll`：5 个独立 PHP 子进程基于共享 `FileCache` + `CacheInquiryStore`（同一锁目录）在同一 `start.flag` 放行下并发提交**同一 Idempotency-Key、不同请求体** → 恰好 **1 个 `created`（201）+ 4 个 `replay`（200）**，5 个响应 `lead_no` 与 `data` 全等；后续再以新体重放仍 200 同 `lead_no`。
  - `testConcurrentDifferentKeysSameFingerprintCreatesOneAndConflictsOthers`：5 个独立子进程并发提交**不同幂等键、相同业务指纹**（邮箱大小写/空白、型号大小写/顺序/重复不同）→ 恰好 **1 个 `created`（201）+ 4 个 `conflict`（409）**，所有冲突响应的 `lead_no`/`created_at` 与赢家一致；冲突请求均未写入自身 `idem:` 记录。
  - `testCriticalSectionBlocksConcurrentInquiryUntilReservationCommitted`：子进程在 `withExclusiveLock` 内持有 350ms 后写入占位记录，父进程在其临界区未结束时发起同 key 提交 → 父进程阻塞等待并返回 `replayed=true` 和该占位结果（未双建）。
  - `testServicePerformsAllStoreReadsAndWritesInsideExclusiveLock`：spy `InquiryStore` 断言所有 `get`/`set` 均发生在临界区内（含重放与指纹冲突抛异常路径），锁计数 `lockCalls == unlockCalls`。
- F-02 新增/更新并发与租约测试（`tests/mockapi/SingleFlightAndLockTest.php` + `tests/mockapi/support/lock_release_pause.php`）：
  - `testStaleOwnerReleaseDoesNotDeleteLaterLock`（重写）：注入时钟 + 10s 租约，A 在 t=1000 取锁，t=1009.9 他人取锁失败，t=1010.5 锁过期 B 取得新 token，A 迟到释放不误删 B；B 释放后 C 可取得。
  - `testReleaseCriticalSectionSerializesWithConcurrentAcquireAcrossProcesses`（新增）：子进程在释放临界区内暂停 350ms（`beforeReleaseCommit` 测试接缝），父进程并发 `acquireRefreshLock` 阻塞 ≥0.2s 直到临界区结束才取得新 token，且取得后他人取锁失败。
  - `testOverBudgetRefreshFailsClosedAndDoesNotWriteCache`（新增）：预算 50ms、仓储耗时 ~120ms → 抛 `ProviderTimeoutException`、`setCalls = 0`（未写缓存）、按 token 释放锁。
  - `testFileProductCacheLockDirIsolationAndLeaseDefaults`（新增）：断言 `30s 租约 > 20s 预算` 常量关系。
  - 跨进程阻塞 leader 测试（`testCrossProcessBlockedLeaderSingleFlightWait`）适配独立 `lockDir`，继续断言父进程 `searchCalls = 0`、命中 `hit`、结果与 leader 一致。

### 3.4 要求 4：测试与 E2E 结果

- PHP 7.4.3 lint：相关目录 **81 个 PHP 文件** 0 失败。
- Codeception mockapi：**OK（53 tests, 1268 assertions）**（上一轮 46/1158，本轮净增 7 tests / 110 assertions）；最终代码**连续 20 次全套运行全部 OK**（日志 `EVIDENCE/codecept-mockapi.log`）。如实披露开发过程中曾出现两类跨进程环境细节并已定位修复：① PHP 负向 stat 缓存导致跨进程轮询缓存不可见（已在 `FileProductCache::get` 加 `clearstatcache()`）；② Windows 下他人持 `flock` 时新 `fopen` 报 `Permission denied`（已把 `fopen` 与 `flock` 放入同一非阻塞重试循环，并确保释放临界区等待上限覆盖测试交错窗口）；修复后 20/20 无失败。
- E2E（本地回环，每次清理 `runtime/api/cache/api-product`、`runtime/api/product-locks`、`frontend/.next/cache/fetch-cache` 与审计日志，结束后确认 3000/8080 端口释放）：
  - real：**50 passed, 0 failed**；timeout：**9 passed, 0 failed**；dsbit：**3 passed, 0 failed**；mock：**4 passed, 0 failed**。
- 前端未改动（本轮 diff 不含前端文件），上一轮 `tsc` / Vitest 54 tests / `next build --webpack` 结论不变。

## 4. 披露与范围边界（请 Reviewer 判断是否需保留为验收披露）

1. **锁与互斥的作用域为本机单机**：刷新锁临界区（`product-locks/<sha1>.lock`）与询盘互斥（`inquiry-locks/inquiry-idem-mutex.lock`）均基于本机 `flock`（内核文件锁），未引入 Redis/分布式锁/跨机一致性；并发保证在本机共享同一缓存与锁目录的多进程范围内成立。跨机多实例并发去重仍属冻结的 M3 范围。
2. **锁文件不 unlink**：刷新锁文件与互斥锁文件长期保留在各自目录（单个不足 100 字节或为空文件），状态在临界区内覆盖写；避免因 unlink 导致另一进程锁住旧 inode 的竞态。`FileProductCache::clear()` 只 `flushValues()` 清产品缓存，不清锁。
3. **询盘存储非持久化、非事务**：幂等/指纹值存于本地 `FileCache`（`inq_`+sha1）或测试 `ArrayInquiryStore`，清理缓存即重置 24h/10min 窗口；并发保证依赖所有请求都经 `InquiryStore`/`MockInquiryService` 入口。真实 DB 落库去重不在本轮范围。
4. **HTTP E2E 与并发测试边界**：本地 HTTP E2E 使用 Windows PHP 内建服务器（`php -S`，单进程模型，不支持 `PHP_CLI_SERVER_WORKERS`），故 E2E 证明顺序 HTTP 契约（201/200/409）与 Provider 隔离，不作为 HTTP 层并发证明；并发保证由 `InquiryConcurrencyTest` 与 `SingleFlightAndLockTest` 中独立 `proc_open` PHP 子进程对共享 `FileCache`/`flock` 的测试证明。
5. **测试证据来源**：测试与 E2E 由实施方在本机工作区执行；Reviewer 可在实施工作目录（HEAD `cdefc19`，已备 `vendor/`）独立复跑 `vendor/bin/codecept run mockapi`。
6. 原有披露（Node 22.23.4 / Turbopack `wmic.exe` 限制用 `--webpack` / CDP 截图仿真 / DB 测试未执行 / 首页基线营销文案）保持不变。

## 5. 请 Reviewer 输出的结论

```text
REVIEW_TARGET: cdefc196e515a13d39a893202ac5b4ac8707a62f
REVIEW_DECISION: PASS | PASS_WITH_DISCLOSURE | CHANGES_REQUIRED
F01_STATUS: CLOSED（上一轮 Reviewer 已通过，本轮未改动，供核对）
F02_STATUS: CLOSED | OPEN
F03_STATUS: CLOSED | OPEN
F03_SEQUENTIAL_SEMANTICS: ...
F03_CONCURRENCY_SEMANTICS: ...
FINDINGS: ...
```

复核期间请保持只读；不修改实施分支、不 push 实施分支、不合并 `main`、不启用真实 Ds Bit/凭证/数据库/外部服务。
