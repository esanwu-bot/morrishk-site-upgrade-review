# Reviewer 审核请求 — WO-MORRISHK-SITE-FOUNDATION-01 实施交付独立复核（F-01/F-02/F-03 修正轮）

> 状态：实施方已按上一轮独立复核 `CHANGES_REQUIRED`（目标 `5f2e4fd9482e5052c72bd66d7af131db246a2246`）完成 **F-01 / F-02 / F-03** 三项 P1 定向修正与定向测试，等待 Reviewer 复核；**尚未进入 Owner 验收**。
> 复核前约束：实施分支不 push、不合并 `main`、不启用真实 Ds Bit Provider、不连接 Keycloak/真实数据库/外部服务。

## 1. 复核目标（固定提交）

| 项目 | 值 |
|---|---|
| 工单 | `WO-MORRISHK-SITE-FOUNDATION-01`（R2 依据 `389d16b87c6b7f5440e76ec190ace58f8c2956dc`） |
| 应用基线 commit | `ca9a5615fe24c5882eae6e8286b0073e8afe4524` |
| 实施分支 | `feat/20261225-morrishk-site-foundation-01` |
| **复核目标 commit** | **`12f1085821125a3d1e3d65168be04bc1f2ab106d`** |
| 目标 tree | `68d0bae13637e360974dafdab23108edae07aa6d`（可由 `git rev-parse 12f1085^{tree}` 复核） |
| 父提交（上一轮复核目标） | `5f2e4fd9482e5052c72bd66d7af131db246a2246` |
| 与 `5f2e4fd…` 的差异 | 32 files changed, 1624 insertions(+), 242 deletions(-)：仅 F-01/F-02/F-03 修正、定向测试、对应文档/证据与 `SHA256SUMS.txt`；未改写 `5f2e4fd` 及更早历史，未改前端源码，未改依赖清单 |
| 授权范围 | `LOCAL_SYNTHETIC_MOCK_IMPLEMENTATION`（`OWNER_ACCEPTED` / `AUTHORIZED`） |
| 远程 push / 合并 main | 实施分支未 push、未合并 `main`；审核包按 Owner 指示推送至审核资料仓库 `morrishk-site-upgrade-review` 的审核分支 `review/20261225-morrishk-site-foundation-impl` |

## 2. Reviewer 工作目录与审核包

### 2.1 只读审核工作目录（已检出固定提交，工作区干净）

```text
E:\workspace\.scratch\morrishk-site-foundation-impl-review
```

- detached HEAD = `12f1085821125a3d1e3d65168be04bc1f2ab106d`（已从上一轮 `5f2e4fd…` 更新）。
- 以 `core.autocrlf=false` 检出，文件为提交树 canonical LF 内容；在此目录执行：
  ```bash
  git rev-parse HEAD
  git status --short
  sha256sum -c docs/implementation/WO-MORRISHK-SITE-FOUNDATION-01/SHA256SUMS.txt
  ```
  预期：HEAD 为 `12f1085…`、`git status` 为空、**112/112 OK**（已由执行方复核）。
- 注意：审核工作目录是干净检出，**不含**被 gitignore 的 `vendor/` 与 `frontend/node_modules/`。如需实际运行测试，可使用同一提交的实施工作目录 `E:\workspace\独立站\morrishk-site-foundation-wt`（HEAD 同为 `12f1085…`、工作区干净、已备好 PHP `vendor/` 与前端 `node_modules/`），或将这两项目录以 junction 方式接入审核工作目录。实施工作目录沿用仓库 `core.autocrlf=true` 检出，部分既有文本文件为 CRLF，故 SHA256SUMS 的权威复算请以审核工作目录（canonical LF）或 bundle 独立克隆（`core.autocrlf=false`）为准。

### 2.2 审核包目录

```text
E:\workspace\.scratch\morrishk-site-foundation-impl-review-packet\20261225_MORRISHK_SITE_FOUNDATION_IMPL
```

包含：
- `REVIEW_REQUEST.md`（本文件）
- `DIFF_SUMMARY.md`（提交链、本轮 `5f2e4fd..12f1085` 与基线..目标差异统计、完整文件清单、目标提交内 SHA256 核验与 bundle 克隆验证输出）
- `EVIDENCE/`（`codecept-mockapi.log`、4 份最新 E2E 日志、构建日志、12 张响应式截图副本）
- `SOURCE_REVIEW/`（**新增，供逐文件源码复核**：`5f2e4fd..12f1085` 的 32 个变更文件按原路径保存的固定提交 tree 原文副本，另含 `MANIFEST.md` 与 `SHA256SUMS.txt`；详见 §2.4）
- `SHA256SUMS.txt`（审核包自身文件清单，55 项，含完整 bundle 与 `SOURCE_REVIEW/` 全部文件）
- `morrishk-site-foundation-01-12f1085-full.bundle`（**完整仓库 bundle**：含目标分支 `feat/20261225-morrishk-site-foundation-01` 完整历史、基线 `ca9a5615…` 及全部祖先、`4f5d3ca6…`、`5f2e4fd…`、目标 `12f1085…`，无 prerequisite，可离线独立克隆复核）

> 旧增量包与上一轮 `morrishk-site-foundation-01-5f2e4fd-full.bundle` 已从审核包移除，替换为新的完整 bundle。审核资料按 Owner 指示通过 `E:\workspace\独立站\morrishk-site-upgrade-review` 推送到审核分支；实施仓库本身未 push、未合并 `main`。

### 2.3 完整 bundle 验证（执行方独立克隆）

```bash
git bundle verify morrishk-site-foundation-01-12f1085-full.bundle
# is okay; contains ref 12f1085821125a3d1e3d65168be04bc1f2ab106d refs/heads/feat/20261225-morrishk-site-foundation-01
# records a complete history

git -c core.autocrlf=false clone -b feat/20261225-morrishk-site-foundation-01 \
  morrishk-site-foundation-01-12f1085-full.bundle /tmp/review-clone-12f1085
cd /tmp/review-clone-12f1085
git rev-parse HEAD            # 12f1085821125a3d1e3d65168be04bc1f2ab106d
git rev-parse HEAD^{tree}     # 68d0bae13637e360974dafdab23108edae07aa6d
git cat-file -t ca9a5615fe24c5882eae6e8286b0073e8afe4524   # commit
git status --short            # 0 行
sha256sum -c docs/implementation/WO-MORRISHK-SITE-FOUNDATION-01/SHA256SUMS.txt
# 112/112 OK
git fsck --full               # 无错误
```

### 2.4 普通文本源码审查包（`SOURCE_REVIEW/`，按固定提交 tree 提取）

为便于直接逐文件复核 F-01/F-02/F-03 实现，审核包新增：

```text
reviewer_packets/20261225_MORRISHK_SITE_FOUNDATION_IMPL/SOURCE_REVIEW/
```

- 内容：`5f2e4fd…..12f1085…` 差异内 **32 个文件**（M 24 / A 8）的完整文本内容，按实施仓库原路径保存（如 `SOURCE_REVIEW/service/products/ProductMapper.php`、`SOURCE_REVIEW/service/products/ProductViewService.php`、`SOURCE_REVIEW/tests/mockapi/SingleFlightAndLockTest.php`）；另含 `MANIFEST.md`（目标 commit / tree / 父提交、逐文件状态、Git blob SHA-1、SHA-256、字节数）与 `SHA256SUMS.txt`（32 项，`sha256sum -c` 格式）。
- **来源固定为提交对象，不是工作区拷贝**：全部文件由 `git cat-file blob 12f1085…:<path>` 直接读取目标提交树中的 blob 生成，不读取工作区、不经过 smudge/eol 过滤器，内容即提交树 canonical LF 字节。
- 对应性校验（执行方已做，Reviewer 可独立复算）：
  - 逐文件 `git hash-object SOURCE_REVIEW/<path>` 与 `git rev-parse 12f1085…:<path>`（该路径在目标 tree 中的 blob 对象 ID）相等：**32/32 PASS**；
  - `sha256sum -c` 在 `SOURCE_REVIEW/` 内：**32/32 OK**；
  - `MANIFEST.md` 记录目标 commit `12f1085821125a3d1e3d65168be04bc1f2ab106d`、tree `68d0bae13637e360974dafdab23108edae07aa6d`、父提交 `5f2e4fd9482e5052c72bd66d7af131db246a2246` 及每文件 blob SHA-1 / SHA-256。
- 复核命令：
  ```bash
  cd <审核分支>/reviewer_packets/20261225_MORRISHK_SITE_FOUNDATION_IMPL/SOURCE_REVIEW
  sha256sum -c SHA256SUMS.txt     # 32/32 OK
  # 对照目标 tree（在只读审核工作目录或 bundle 克隆中执行）：
  git rev-parse 12f1085821125a3d1e3d65168be04bc1f2ab106d^{tree}   # 68d0bae13637e360974dafdab23108edae07aa6d
  git rev-parse 12f1085821125a3d1e3d65168be04bc1f2ab106d:service/products/ProductMapper.php
  # 输出应与 MANIFEST.md 中该路径的 Git blob SHA-1 一致
  ```
- 审核包 `SHA256SUMS.txt` 已同步更新为 **55 项**（含 `SOURCE_REVIEW/` 的 34 个文件：32 个源码/文档/证据 + `MANIFEST.md` + `SOURCE_REVIEW/SHA256SUMS.txt`）；在审核包目录执行 `sha256sum -c SHA256SUMS.txt` 预期 **55/55 OK**。
- 本补充仅追加审核资料（新增 `SOURCE_REVIEW/` 并更新 `REVIEW_REQUEST.md`、`SHA256SUMS.txt`），**不改动**实施提交 `12f1085…`、bundle 内容与既有证据日志。

## 3. 上一轮 findings 修正说明（F-01 / F-02 / F-03）

### F-01（P1）：身份 MPN 与展示 MPN 不一致时 fail-closed

- 修改文件：`service/products/ProductMapper.php`（新增可选 `ProductLocator` 依赖，默认 `new ProductLocator()`；`map()` 在 `assertLegal` 后比较 `normalizeMpn($snapshot->mpnText)` 与 `normalizeMpn($display->mpn)`，任一为空或不相等即抛 `ProviderProtocolException('Identity mpn does not match display mpn')`）。`ProjectionBackedProductRepository::publicViews()` 既有 `catch (ProviderProtocolException)` 以脱敏类别 `protocol` 拒绝并跳过该记录，不形成 `ProductView`、不进入公开出口、不写缓存。
- 关键点：
  - 比较使用后端唯一归一化规则 `strtoupper(trim())`，不是简单字符串比较（大小写/首尾空白差异规范化后一致允许映射）。
  - 不一致记录在映射阶段即被拒绝，**不参与多文档分组**：既不能借展示 MPN 公开，也不能使合法记录被误判歧义；`ProductLocator` 的歧义计数/唯一解析仍按归一化 `identity.mpnText` 匹配 `document_id`。
- 新增定向测试（`tests/mockapi/MappingAndPublicationTest.php`）：
  - `testIdentityAndDisplayMpnMismatchFailsClosedInMapper`：不一致拒绝、规范化后一致放行、空白 MPN 拒绝。
  - `testMismatchedMpnRecordRejectedBeforePublicExitsAndMultiDocumentDetection`：不一致记录在任一 MPN 下详情/搜索均不可见；真实多文档歧义仍 fail-closed；合法记录不受影响且展示 MPN 相同的非法记录不泄漏；拒绝类别恰为 2 个 `protocol` + 1 个 `ambiguous_document`，不含 `document_id`。
  - `testProductLocatorAmbiguityUsesNormalizedIdentityMpn`：`ProductLocator` 按归一化身份 MPN 计数不同 `document_id`，唯一解析/歧义 fail-closed。
- 既有测试更新：`testNonSyntheticAndDraftNeverPublishableEvenIfIdentityConfirmed` 的展示 MPN 改为与身份 MPN 一致，确保继续命中发布策略路径而非 F-01 映射拒绝。

### F-02（P1）：缓存刷新锁未实现真正 single-flight

- 修改文件：
  - `service/products/ProductCache.php`：锁接口改为 owner-token 语义 `acquireRefreshLock(string $key): ?string`（成功返回唯一 token，已有刷新返回 `null`）、`releaseRefreshLock(string $key, string $token): void`。
  - `ArrayProductCache`：锁表保存 `key => token`，释放时 `hash_equals` 校验；`FileProductCache`：`Cache::add('pcl_'.sha1($key), $token, 10)` 取锁，释放时读取当前值并 `hash_equals` 后删除（compare-and-delete）；`NullProductCache`：返回唯一 token（仅禁用保护路径使用）。
  - `service/products/ProductViewService.php`：新增 `refreshSingleFlight(string $key, callable $refresh)`：
    - 取得 token 的请求执行 `$refresh()`（内部调用仓储并写缓存），`finally` 按 token 释放；
    - 未取得锁的请求**不调用仓储**，按 `REFRESH_WAIT_INTERVAL_MS=10ms` 轮询缓存，命中返回 `cache_status='hit'`；
    - leader 失败/返回不可缓存结果并释放锁后，等待者重新竞争锁并自行刷新；
    - 等待超过 `REFRESH_WAIT_TIMEOUT_MS=5000ms` 抛 `ProviderTimeoutException('Timed out waiting for concurrent refresh')`（fail-closed，不并发打上游）。
    - `search`/`detail`/`home` 统一经该路径；构造函数新增可选 `$refreshWaitTimeoutMs` / `$refreshWaitIntervalMs`（默认 5000/10，仅测试注入更短值）。
- 新增定向测试（`tests/mockapi/SingleFlightAndLockTest.php`，8 个）：
  - `testRefreshLockOwnerTokenSemanticsOnArrayCache`：唯一 token、二次取锁失败、错误 token 不释放、正确 token 释放后可重取且新 token 不同。
  - `testStaleOwnerReleaseDoesNotDeleteLaterLock`：模拟 A 锁过期、B 取得新锁后，A 的迟到释放不删除 B 的锁。
  - `testWaiterReturnsLeaderCachedResultWithoutCallingRepository` / `testDetailWaiterAlsoReturnsLeaderCachedResultWithoutCallingRepository`：等待者不调用仓储（调用次数 0）、不写缓存、不释放锁，返回 leader 写入的缓存（`hit`）。
  - `testWaiterTakesOverRefreshWhenLeaderReleasesWithoutCache`：leader 释放后等待者重试取得 token，仅其调用仓储一次并写入缓存。
  - `testWaiterFailsClosedWithTimeoutWhenRefreshLockNeverClears`：超时抛 `ProviderTimeoutException`、仓储调用 0、耗时受控。
  - `testLeaderExceptionReleasesLockForNextRequest`：leader 抛异常后 `finally` 释放锁，后续请求正常刷新并命中。
  - `testCrossProcessBlockedLeaderSingleFlightWait`：`proc_open` 启动 `tests/mockapi/support/singleflight_leader.php` 子进程，使用共享临时目录 `FileCache` + `FileProductCache`，子进程持锁并阻塞在仓储 700ms（写 marker 文件），父进程等待后调用 `search`，断言父进程仓储调用次数 0、返回 `hit` 且结果与 leader 一致、确实等待 leader（>100ms 且 <3000ms）。
- 既有测试更新：`ProviderSafetyAndBudgetTest` 的 spy `ProductCache` 适配新签名；`CacheAndLogSecurityTest` 锁断言改为 token 语义。

### F-03（P1）：询盘幂等行为未满足 API 契约

- 新增/修改文件：
  - `service/products/InquiryStore.php`（端口 `get(string $key): ?array` / `set(string $key, array $value, int $ttlSeconds): void`）、`ArrayInquiryStore.php`（测试内存）、`CacheInquiryStore.php`（既有 Yii 缓存组件，键 `inq_`+sha1，不落邮箱/型号原文）、`InquiryConflictException.php`（携带 `leadNo` / `createdAt`）。
  - `service/products/MockInquiryService.php`：`createSyntheticResult(array $payload, string $idempotencyKey): array{data, replayed}`（保留 `createSynthetic()` 兼容入口）；`IDEMPOTENCY_TTL_SECONDS=86400`、`FINGERPRINT_WINDOW_SECONDS=600`；可注入 `InquiryStore` 与时钟（默认 `time()`）。
    - 处理顺序：① 同 `Idempotency-Key` 且 `now - recorded_at < 86400` → 返回首次存储结果（`replayed=true`，不比较请求体）；② 业务指纹 = `sha256(lower(trim(email)) . '|' . implode(',', sorted unique upper(trim(mpn))))`，若该指纹在 `< 600s` 内已存在 → 抛 `InquiryConflictException(已有 lead_no, created_at)`；③ 新建：`lead_no` 由 `sha256(fingerprint . '|' . idempotencyKey . '|' . now)` 确定性派生（不使用随机数），`created_at` 保持固定合成时间；写入幂等记录（TTL 86400）与指纹记录（TTL 600）。
  - `controllers/api/v1/InquiryController.php`：首次 201；`replayed=true` 返回 200 + 首次 `data`；捕获 `InquiryConflictException` 返回 409 + `data={lead_no, created_at}`（经统一 `errorResponse` 写审计日志）。
  - `service/products/ProviderErrorMapper.php`：新增 `PUBLIC_CODE_CONFLICT=40901`，`InquiryConflictException` → HTTP 409、`code=40901`、`message="Duplicate inquiry"`、`category="duplicate_fingerprint"`、`correlation_id=null`。
  - `config/api.php`、`service/products/ProductServiceFactory.php`：`MockInquiryService` 注入 `CacheInquiryStore(Yii::$app->get('cache'))`（与产品缓存共用本地 FileCache/测试 ArrayCache，键前缀不同，不接 DB/Redis/邮件/真实商机）。
- 新增/更新定向测试：
  - `tests/mockapi/InquiryIdempotencyTest.php`（5 个）：同 key 同体/不同体重放、23h59m59s 仍重放、满 24h 后重新创建且新 `lead_no`；不同 key 同指纹（大小写/空白/顺序变化）冲突、9m59s 仍冲突、满 10 分钟后可新建、不同邮箱不冲突；同 key 重放优先于指纹冲突；`CacheInquiryStore` 仅哈希键且缓存值不含邮箱/型号原文、跨服务实例重放；409 映射与日志类别。
  - `tests/mockapi/HttpApiContractTest.php`：`testInquiryDeterministicSyntheticAndValidation` 与 `testInquiryReplayConflictAndFingerprintWindowOverHttp`（共享 `ArrayCache` 跨请求）覆盖 201/200/409 `40901`/新建 201、同 key 不同体仍 200、409 响应结构与日志白名单、409 后原 key 重放仍 200、Provider 超时下重放 200 与新建 201、400 校验与非法 JSON。
- E2E 更新（`tools/e2e-verify.php`）：real 模式新增 5 项询盘断言（首次 201、`synthetic=true`、同 key 200 同 `lead_no`、不同 key 同指纹 409 `40901` + 已有 `lead_no`、新指纹 201 新 `lead_no`）；timeout 与 dsbit 模式各新增 1 项 SYN-013 询盘独立可用断言。

## 4. 建议重点复核的风险点（保留上一轮五项并指向修正）

### 重点 1：真实 Provider 隔离是否全路径 fail-closed

- 关键文件：`config/api.php`、`config/api-test.php`、`service/products/ProductServiceFactory.php`、`service/products/ProductViewService.php`（`assertProviderUsable()` 仍在 `cache->get()` 之前）、`service/dsbit/*`、`controllers/api/v1/HealthController.php`、`tests/mockapi/ProviderSafetyAndBudgetTest.php`、`StaticBoundaryScanTest.php`。
- 证据：`EVIDENCE/e2e-dsbit-verify.log`（3/3，含询盘独立 201）、`EVIDENCE/e2e-timeout-verify.log`（9/9）；`ProviderSafetyAndBudgetTest` 断言禁用/开关路径 `cache->get` 调用 0 次。
- 建议复核：修正后是否仍无任何入口绕过 `assertProviderUsable()`；询盘服务不读取产品 Provider 是否符合 SYN-013 预期；是否出现真实 HTTP/Token/DB 调用。

### 重点 2：发布准入正确性（身份准入 + synthetic 发布策略 + F-01 一致性）

- 关键文件：`DsBitIdentitySnapshot.php`、`IdentityAdmissibilityPolicy.php`、`SyntheticPublicationPolicy.php`、`ProductMapper.php`、`ProductLocator.php`、`ProjectionBackedProductRepository.php`、`MockFixtures.php`、`MappingAndPublicationTest.php`、`RepositoryContractTest.php`。
- 建议复核：F-01 是否真正在形成 `ProductView` 之前拒绝（含规范化规则）；不一致记录是否确实无法进入 list/search/home/detail/sitemap/缓存或多文档分组；`inquiry_only` 不输出 `price`/JSON-LD `offers`；`document_id`/`uid`/`pbk1` 不泄漏。

### 重点 3：Yii2 独立 API 入口隔离性

- 关键文件：`web/api/index.php`、`web/api/router.php`、`web/api/.htaccess`、`config/api.php`、`config/api-test.php`、`controllers/api/v1/*`、`components/api/*`、`tests/mockapi/ApiHttpTestCase.php`、`HttpApiContractTest.php`。
- 建议复核：不加载 `config/web.php`/旧站 UrlRules/后台登录/Gii；未注册 `db`/`mailer`；`config/api-test.php` 仅 ArrayCache/内存日志；询盘 `CacheInquiryStore` 是否仅使用既有本地缓存组件。

### 重点 4：错误、缓存与单飞/询盘语义（F-02 / F-03）

- 关键文件：`ProductCache.php`、`ArrayProductCache.php`、`FileProductCache.php`、`NullProductCache.php`、`ProductViewService.php`、`ProviderErrorMapper.php`、`InquiryStore.php`、`ArrayInquiryStore.php`、`CacheInquiryStore.php`、`InquiryConflictException.php`、`MockInquiryService.php`、`InquiryController.php`、`BaseApiController.php`、`ApiLogger.php`。
- 建议复核：
  - 锁是否只在持锁者执行仓储刷新；等待者是否完全不调用仓储；释放是否 compare-and-delete（错误/过期 token 不误删新锁）；leader 异常是否释放锁；等待超时是否 fail-closed；`search`/`detail`/`home` 是否全部走同一路径。
  - 询盘顺序是否满足契约（同 key 重放优先于指纹冲突；24h / 10min 边界；指纹归一化；409 响应 `code=40901` 与 `data.lead_no`/`created_at`；日志 `duplicate_fingerprint` 且不含邮箱/型号/company 原文）。
  - 已知边界（请 Reviewer 判断是否构成 finding）：`FileProductCache` 的锁基于本地 `FileCache::add`（单机文件语义，非分布式原子锁）；`CacheInquiryStore` 为本地缓存非持久化、非事务存储，清理缓存即重置窗口，极高并发同指纹不保证严格只落 1 条（真实落库并发去重属已冻结 M3 范围，本轮不实现）。

### 重点 5：测试证据与固定提交的对应性

- 审核包 `DIFF_SUMMARY.md` 记录目标 commit、tree、`5f2e4fd..12f1085` 差异统计、完整文件清单、SHA256 核验与 bundle 克隆验证输出。
- 逐文件源码审查包 `SOURCE_REVIEW/`（§2.4）：32 个变更文件按固定提交 tree 原路径保存的普通文本副本，附目标 commit / tree 与逐文件 Git blob SHA-1 / SHA-256，可直接逐文件复核 F-01/F-02/F-03，无需解包 bundle。
- 建议 Reviewer 自行复算（不依赖执行方报告）：
  ```bash
  cd E:/workspace/.scratch/morrishk-site-foundation-impl-review
  git rev-parse HEAD
  git status --short
  sha256sum -c docs/implementation/WO-MORRISHK-SITE-FOUNDATION-01/SHA256SUMS.txt
  ```
- 证据日志：`EVIDENCE/codecept-mockapi.log`、`EVIDENCE/e2e-{real,timeout,dsbit,mock}-verify.log`、`EVIDENCE/frontend-next-build-webpack.log`、12 张截图（本轮前端未改，截图与构建日志沿用上一轮同一提交内容）。
- 若需复跑测试，建议在实施工作目录（同一 HEAD `12f1085…`、干净、已备 `vendor/` 与 `frontend/node_modules/`）执行，命令见 `docs/implementation/WO-MORRISHK-SITE-FOUNDATION-01/RUNBOOK.md` §5；E2E 需按 RUNBOOK 启动本地回环服务并清理缓存。
- 执行方本轮报告结果：PHP 7.4 lint 相关目录 80 个 PHP 文件通过（含新增 7 个）；Codeception **46 tests / 1158 assertions** OK（上一轮 29 / 970，新增 17 tests / 188 assertions）；E2E real **50/50**、timeout **9/9**、dsbit **3/3**、mock **4/4**；前端未修改（上一轮 tsc/vitest 54 tests/next build exit 0 结论保持）；`SHA256SUMS.txt` 112 项按提交树 canonical LF 计算，审核工作目录/独立克隆均 112/112 OK。

## 5. 已知披露（请保留为验收披露，不单独否定交付）

1. Node 实际版本 `v22.23.4`（非精确 `22.22.2`）、pnpm `9.12.0`；`pnpm install` 被沙箱拦截，`node_modules` 以本地镜像准备；四份依赖清单哈希未变（本轮未改）。
2. 默认 Turbopack `pnpm build` 因沙箱拦截 `wmic.exe` 失败（基线同样失败），验收使用 `next build --webpack`，`package.json` 未改（本轮未改）。
3. AC-20：响应式截图通过 CDP 设备仿真完成；键盘操作仅静态语义/焦点检查，未引入 Playwright/Testing Library 自动化逐键验证；loading 状态未单独截图。
4. `DatabaseTest`/`MigrationTest`/Docker 集成测试需真实数据库授权，未执行。
5. `SHA256SUMS.txt` 曾于 `4f5d3ca6` 按混合 CRLF 工作区计算，后在 `5f2e4fd` 修正为按提交树 canonical LF 内容计算；本轮 `12f1085` 继续按索引/提交树 canonical LF 重算为 112 项（新增 7 个 PHP 文件与 `codecept-mockapi.log`，更新既有交付文件哈希）。
6. F-02 / F-03 合成范围披露：single-flight 跨进程验证使用本地 `FileCache`（单机文件锁，非分布式锁/Redis）；询盘幂等与指纹窗口仅存于本地缓存/内存（`inq_`+sha1 键，不落邮箱/型号原文），清理缓存即重置 24h/10min 窗口，非持久化、非事务存储；不接 DB/邮件/真实商机。真实 M3 落库与并发去重仍属冻结范围。
7. 首页营销文案等基线既有内容保持不变（沿用上一轮披露）；测试证据由实施方在同一工作区产生，Reviewer 可独立复跑（含 `tests/mockapi/support/singleflight_leader.php` 跨进程用例）。

## 6. 请 Reviewer 输出的结论

请按以下格式给出结论与 findings（每条含严重级别、位置、复现/证据、建议；如 F-01/F-02/F-03 已关闭请明确标注）：

```text
REVIEW_TARGET: 12f1085821125a3d1e3d65168be04bc1f2ab106d
REVIEW_DECISION: PASS | PASS_WITH_DISCLOSURE | CHANGES_REQUIRED
FOCUS_1_PROVIDER_ISOLATION: ...
FOCUS_2_PUBLICATION_POLICY: ...
FOCUS_3_YII2_ISOLATION: ...
FOCUS_4_ERROR_CACHE_SEMANTICS: ...
FOCUS_5_EVIDENCE_TRACEABILITY: ...
F01_STATUS: CLOSED | OPEN
F02_STATUS: CLOSED | OPEN
F03_STATUS: CLOSED | OPEN
FINDINGS: ...
```

复核期间请保持只读；不修改实现分支、不 push、不合并 `main`、不启用真实 Ds Bit/凭证/数据库/外部服务。
