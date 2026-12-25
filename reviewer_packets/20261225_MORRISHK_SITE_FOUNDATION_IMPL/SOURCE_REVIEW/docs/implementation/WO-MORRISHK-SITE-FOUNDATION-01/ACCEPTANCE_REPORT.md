# 验收报告（WO-MORRISHK-SITE-FOUNDATION-01）

> 实施分支：`feat/20261225-morrishk-site-foundation-01`（worktree：`E:\workspace\独立站\morrishk-site-foundation-wt`）
> 固定基线：`ca9a5615fe24c5882eae6e8286b0073e8afe4524`（`phase2/runtime-api-readiness-20261125`）
> 授权范围：`LOCAL_SYNTHETIC_MOCK_IMPLEMENTATION`（`OWNER_ACCEPTED` / `AUTHORIZED`，依据 R2 固定提交 `389d16b87c6b7f5440e76ec190ace58f8c2956dc`）
> 交付 commit：本分支最终交付提交（SHA 见交付回复；基线以上所有变更均在实施分支本地提交，未 push、未合并 `main`）
> 本轮修正（R4 租约生命周期边界修正）：F-01 已由 Reviewer 复核 PASS 关闭（不动），F-03 已由 Reviewer 在 R3 复核 PASS 关闭（本轮不改 F-03 代码）。本轮仅针对 Reviewer 在 `cdefc196e515a13d39a893202ac5b4ac8707a62f`（审核提交 `3ce0304…`）上指出的 **F-02 租约到期与刷新执行生命周期不一致**（30s 租约 < 长耗时刷新时，B 可能在 A 仍执行时接管）做定向修正：刷新锁改为**持有式 OS `flock` 句柄锁（覆盖实际执行全生命周期，不随参考租约时间转让）**。未重设计架构，未扩大授权范围。

## 1. 结果摘要

| 检查项 | 命令 / 方式 | 结果 |
|---|---|---|
| PHP 7.4 语法检查 | PHP 7.4.3 NTS `php -l`，相关目录 81 个 PHP 文件 | 全部通过（0 失败） |
| Codeception（Mock-only） | `vendor/bin/codecept run mockapi` | **OK（57 tests, 1323 assertions）**（R3 为 53 / 1268；本轮净增 4 tests / 55 assertions；最终代码连续 10 次全套运行均 OK） |
| 前端类型检查 | Node 22.23.4 `tsc --noEmit` | 通过（exit 0；本轮未改前端） |
| 前端单测 | Node 22.23.4 `vitest run` | **8 files / 54 tests 通过**（本轮未改前端） |
| 前端生产构建 | `next build --webpack` | **exit 0**，编译/TS/静态页面生成（29/29）通过（本轮未改前端） |
| E2E real 模式 | `tools/e2e-verify.php --mode=real` | **50 passed, 0 failed**（新增 5 项询盘 201/200/409/新建 201 断言） |
| E2E timeout 模式 | `tools/e2e-verify.php --mode=timeout` | **9 passed, 0 failed**（新增 SYN-013 询盘在 Provider 超时时仍 201） |
| E2E dsbit 模式 | `tools/e2e-verify.php --mode=dsbit` | **3 passed, 0 failed**（新增 SYN-013 询盘在 Provider 禁用时仍 201） |
| E2E mock 模式 | `tools/e2e-verify.php --mode=mock`（无 Yii2 监听） | **4 passed, 0 failed** |
| 依赖清单锁定 | `sha256sum` 对比变更前 | `composer.lock` / `composer.json` / `pnpm-lock.yaml` / `package.json` 哈希全部未变 |
| 响应式截图 | CDP 设备仿真 360/768/1280 | 12 张截图，`innerWidth === scrollWidth`，无横向溢出（本轮未改前端） |

证据文件位于 `docs/implementation/WO-MORRISHK-SITE-FOUNDATION-01/evidence/`：
`codecept-mockapi.log`、`frontend-next-build-webpack.log`、`e2e-real-verify.log`、`e2e-timeout-verify.log`、`e2e-dsbit-verify.log`、`e2e-mock-verify.log`、`screenshots/*.png`。

## 2. AC-01～AC-22 逐条核对

| # | 验收项 | 状态 | 证据 / 说明 |
|---|---|---|---|
| AC-01 | 前端 Mock 独立启动 | PASS | `API_MODE=mock`、无 Yii2 监听（`YII2_PORT_LISTENING=0`）下 E2E mock 4/4：首页内置 Mock（`Recommended parts`/`LM358DR`）、列表、搜索、SyntheticDataNotice；无业务 API 外呼 |
| AC-02 | Yii2 Mock 闭环 | PASS | `API_MODE=real` + `PRODUCT_DATA_PROVIDER=mock` E2E real 45/45；拓扑 `Browser → Next.js → Yii2 /api/v1`；`/health` `db_configured=false`、`db=down`；Next 响应不含 `127.0.0.1:8080`；无 DB/Ds Bit 连接 |
| AC-03 | 工具链 | PASS_WITH_DISCLOSURE | typecheck/test/build 均通过；实际 Node 为 **v22.23.4**（非精确 22.22.2，本机未预装且官方下载超时）、pnpm 9.12.0；默认 Turbopack `pnpm build` 因沙箱拦截 `wmic.exe` 失败（基线同样失败），验收使用 `next build --webpack`；`pnpm install --frozen-lockfile` 被沙箱 SIGTERM，`node_modules` 采用本地硬链接+junction 镜像，未改 lockfile/package.json |
| AC-04 | PHP 兼容 | PASS | 82 个 PHP 文件 `php -l`（7.4.3）通过；Codeception mockapi 57 tests / 1323 assertions OK |
| AC-05 | 正常闭环 | PASS | SYN-001 首页/列表/详情/搜索可见；`SYNTH-SPECIAL+1/2`（`%2B`/`%2F`）详情 HTTP 200 且渲染正确；详情 `<dd>rev-synth-1.0</dd>` 与 JSON-LD 存在 |
| AC-06 | 发布过滤 | PASS | SYN-002/003/004、SYN-011、SYN-012 在公开 API、首页、列表、搜索、详情、sitemap、JSON-LD、公开缓存均不可见；E2E 断言 DOM/raw 不含 `SYNTH-PEND`/`SYNTH-MULTIDOC`/`SYNTH-ILLEGAL`/`document_id`；Codeception 对 list/detail/search/home/sitemap/JSON-LD/缓存逐入口断言 |
| AC-07 | 非法身份组合 | PASS | SYN-011 在 `ProductMapper` 映射前抛 `IdentityRejectedException`，不形成 ProductView、不缓存；E2E 详情 HTTP 404、无 H1/JSON-LD；F-01 另在映射阶段校验身份 MPN 与展示 MPN 规范化一致，不一致抛 `ProviderProtocolException` 并按 `protocol` 类别拒绝 |
| AC-08 | 多文档安全 | PASS | SYN-012 双文档由 `ProductLocator` fail-closed，公开视图整体剔除；E2E 详情 HTTP 404；Repository 契约测试覆盖；F-01 测试验证身份/展示 MPN 不一致记录在映射阶段即被拒绝，不参与多文档分组、不能借展示 MPN 泄漏或制造误判歧义 |
| AC-09 | 可选字段 | PASS | SYN-005 `document_version=null` 保留，页面显示 `Version not provided` 与 `No image available`；摘要/搜索 `document_version` 键始终存在（可为 null） |
| AC-10 | 空结果 | PASS | 搜索 `SYNTH-PEND` 返回 200 空态 `No matching part numbers`，不显示 Provider 错误；`MOCK_SCENARIO=empty` 测试覆盖 |
| AC-11 | Provider 异常 | PASS | timeout E2E 8/8：API 503 `50301`，前端显示可恢复错误（`Data source is temporarily unavailable.` / `Search is temporarily unavailable`），不伪装空结果/404、不回退 Mock；auth/forbidden/malformed 由 Codeception 覆盖为 503 `50301`、不重试 |
| AC-12 | 替换能力 | PASS | `MockProductViewRepository` 与仅测试目录 `tests/fake/FakeDsBitProductProvider` + `FakeProductViewRepository` 通过同一 `RepositoryContractTest`；生产代码无 HTTP/Token 实现 |
| AC-13 | 前端解耦 | PASS | 静态扫描：组件无 Ds Bit Client/上游 DTO/Token 引用、UI 无 `document_id`/`Bearer `/`NEXT_PUBLIC_API`；`client.ts` 去注释后无 `NEXT_PUBLIC_`；`"use client"` 不 import `client.ts`；浏览器不直连 Yii2 |
| AC-14 | 配置安全 | PASS | `PRODUCT_DATA_PROVIDER=dsbit` E2E 2/2（Yii2 503、前端错误态不回退内置 Mock，`/health` `provider=dsbit(disabled)`）；`DSBIT_PRODUCT_READ_ENABLED=true` 额外验证：search/home/detail 均 503 `50301`、缓存 `bypass`、审计日志 `error_category=config`；静态扫描生产 PHP 无 `DsBitProductApiClient`/`TokenProvider`/`ClientCredentialsTokenProvider`/Guzzle/curl |
| AC-15 | fake 超时/重试 | PASS | `ProviderSafetyAndBudgetTest`：fake Token 单独 1 次 500ms 不重试不计业务次数；业务读取最多 2 次（2000ms/次，第 2 次前退避 200ms）；共享 5000ms deadline（最坏 4700ms）；剩余不足不启动下一次；400/401/403/非法 JSON/身份/配置错误不重试 |
| AC-16 | 缓存安全 | PASS | 仅缓存成功公开结果；异常/未公开不缓存；TTL 到期物理删除、无 stale-if-error；`cache_status` `miss/hit/bypass`；Codeception 覆盖异常不缓存、未批准不缓存、超时/未公开不泄露。**F-02 修正后（R4 执行生命周期锁）**：刷新锁为覆盖实际执行生命周期的持有式 `flock` 锁（`acquireRefreshLock(): ?string` / `releaseRefreshLock(key, token)`）；`FileProductCache` 在独立锁文件 `runtime/api/product-locks/<sha1(key)>.lock`（永不 unlink）上通过 `flock(LOCK_EX|LOCK_NB)` 加锁后**持续持有该文件句柄不关闭**，贯穿仓储读取、过滤、写缓存直到 finally `releaseRefreshLock` 才 `LOCK_UN` + `fclose`；**锁是否被占用只看 OS `flock` 状态，不看墙钟租约时间**：文件内 `lease_expires_at`（`DEFAULT_LEASE_REFERENCE_SECONDS=30`）仅为诊断参考元数据，不再参与任何抢锁/释放判定，因此刷新执行超过该参考租约边界也不会被他人接管；旧 token 或非本实例持有 token 的释放为严格 no-op；若持有进程被杀死或崩溃退出，OS 自动关闭句柄回收 `flock`（无需等待 TTL）。`REFRESH_MAX_DURATION_MS=20000` 预算仅保留为结果发布保护（超预算不写缓存且抛 `ProviderTimeoutException`），不再作为互斥依据；`FileProductCache::get` 前 `clearstatcache()`；`refreshSingleFlight` 等待者只轮询缓存、不调用仓储，等待超过 5000ms fail-closed。定向测试覆盖越过 1s 参考租约边界的真实跨进程执行接管验证（B 等待跨越租约到期、最终 `hit` A 的缓存、B 仓储调用 0、共享并发统计 `max_active=1`）、B 等待在租约边界后超时且 A 仍在运行时 B 抛超时且从不调用仓储、超预算 A 顺序释放后 B 才串行接管（时间戳不重叠）、kill 持锁进程后 OS 立即释放锁（无需等 30s）、旧 token 迟到释放不影响新 owner |
| AC-17 | 日志关联 | PASS | 每个响应含 `request_id`（`req_<16hex>` 且回填 `X-Request-Id`）；错误日志含白名单字段，`correlation_id` 仅日志（SYN-007～010）；日志不含 email/company/URL/Token/原始响应；文件模式与内存模式均有测试；F-03 的 409 冲突同样写白名单日志（`status=409`、`error_category=duplicate_fingerprint`，不含邮箱/型号原文） |
| AC-18 | 凭证边界 | PASS | 未创建/读取/使用任何真实凭证；生产与测试无 secret/token；日志与响应经测试断言无敏感值；Git 工作区无凭证文件 |
| AC-19 | 既有功能 | PASS | 五语种文案更新且 `locales.test.ts` 19 tests 通过；德语详情页 E2E 200；RFQ 页面 200；`POST /api/v1/inquiries` 满足契约：**首次 201**、同一 `Idempotency-Key` 24h 内重放 **200 + 首次结果（同 `lead_no`，不同请求体也返回首次结果）**、不同 key 但同业务指纹（邮箱 + 型号集合，大小写/空白/顺序归一化）10 分钟内重复 **409 `40901` + 已有 `lead_no`/`created_at`**、不同 key 不同指纹 201 新 `lead_no`；幂等/指纹记录仅存于既有本地缓存（键为哈希，不落邮箱/型号原文），不接 DB/邮件/真实商机；**并发语义（F-03 R3 修正后）**：读取幂等键 → 读取业务指纹 → 写入幂等记录与指纹记录全程在 `InquiryStore::withExclusiveLock` 互斥临界区内原子执行（`CacheInquiryStore` 用专用互斥锁文件 `flock` 跨进程串行化），因此在本地单节点范围内同 key 并发（含不同请求体）仅 1 个请求新建（201）、其余重放（200）返回首次结果，不同 key 同指纹并发仅 1 个请求新建、其余收到 409 与赢家 `lead_no`；由单元测试、HTTP 契约测试、**5 进程同时并发测试**及 E2E real 5 项询盘断言覆盖；搜索 `noindex` 保持；未修改后台登录、`web/index.php`、`config/web.php`、生产入口 |
| AC-20 | 人工体验 | PASS_WITH_DISCLOSURE | CDP 设备仿真截图覆盖首页/列表/详情/搜索空态 × 360/768/1280 共 12 张，`scrollWidth === innerWidth` 无横向溢出；空态与错误态有截图/日志（timeout E2E）；键盘可达性基于语义化标签、skip link、原生表单控件与 focus 样式静态检查，**未引入 Playwright/Testing Library 做自动化逐键验证**（依赖需另批）；loading 边界仅保留 `products/(catalog)/loading.tsx` |
| AC-21 | 真实联调禁止 | PASS | 全过程仅访问 `127.0.0.1`（E2E 脚本硬校验回环地址）；未连接 Ds Bit/Keycloak/真实 DB；DsBit Provider 仍禁用；无真实凭证创建 |
| AC-22 | 交付追溯 | PASS | 固定基线 + 实施分支提交；文件清单见 `SHA256SUMS.txt`（覆盖本次交付文件）；测试输出/截图/日志齐全（含 `codecept-mockapi.log` 与四模式 E2E 最新日志）；F-01/F-02/F-03 修正以新固定 commit 提交，未改写 `5f2e4fd` 历史；未决事项见 §4 |

## 3. 关键实现与验收发现

1. **双入口隔离**：新增 `web/api/index.php` + `config/api.php`（`controllerNamespace` → `app\controllers\api\v1`，`runtimePath` → `runtime/api`），不加载 `config/web.php`/旧站 UrlRules/后台登录；不注册 `db`/`mailer`。`config/api-test.php` 使用 `ArrayCache` 与内存日志，不触库。
2. **双开关 fail-closed**：`PRODUCT_DATA_PROVIDER` 与 `DSBIT_PRODUCT_READ_ENABLED` 任一指向真实读取时，`ProductViewService` 在读缓存前抛 `ProviderConfigException`，对外 503 `50301`，绝不回退 Mock/Mock 缓存。
3. **Next.js 路由 404 修复**：Next 16 的 `loading.tsx` 边界会把 `notFound()` 软化为 HTTP 200。将 `products/page.tsx` 与 `products/loading.tsx` 移入路由组 `products/(catalog)/` 以隔离列表 loading 边界，并删除 `products/[mpn]/loading.tsx`，未批准详情恢复真实 HTTP 404（E2E 5 个未批准 MPN 全部 404）。
4. **特殊 MPN 往返修复**：Next.js 对包含 `%2F` 的动态段保留原始百分号编码（`SYNTH-SPECIAL%2B1%2F2`），页面与 `generateMetadata` 拿到的参数编码不一致，导致二次编码 404。详情页统一对路由参数 `decodeURIComponent` 一次后再交由 `client.ts` 做唯一一次 `encodeURIComponent`；后端归一化仍唯一由 Yii2 负责。
5. **sitemap / 动态渲染**：`app/[locale]/page.tsx` 与 `app/sitemap.ts` 设置 `export const dynamic = "force-dynamic"`，避免构建期 Mock 目录被静态烘焙；sitemap 在 real 模式游标分页枚举公开结果，失败时仅输出静态/分类页，不泄露未批准型号。
6. **独立复核修正（F-01 / F-02 / F-03，均 P1）**：
   - **F-01 身份 MPN / 展示 MPN 一致性 fail-closed**：`ProductMapper::map` 在 `assertLegal` 后按 `ProductLocator::normalizeMpn`（`strtoupper(trim())`）比较身份 MPN 与展示 MPN，任一为空或不相等即抛 `ProviderProtocolException`，由 `ProjectionBackedProductRepository` 以 `protocol` 类别拒绝并跳过，不形成公开视图、不进入缓存、不参与多文档分组；`ProductMapper` 构造函数可选注入 `ProductLocator`。测试覆盖不一致拒绝、规范化后一致放行、空白 MPN 拒绝、不一致记录不公开且不干扰真实多文档歧义、`ProductLocator` 归一化歧义检测。
   - **F-02 真正 single-flight 与执行生命周期持有式锁（R4 更新）**：`ProductCache` 锁接口仍为 `acquireRefreshLock(string $key): ?string` / `releaseRefreshLock(string $key, string $token): void`；`FileProductCache` 彻底移除按 TTL/时钟到期抢锁的逻辑（移除 `REFRESH_LEASE_TTL_SECONDS`、`DEFAULT_LOCK_TTL_SECONDS` 与 `ArrayProductCache` 锁 TTL）：`acquireRefreshLock` 对独立锁文件执行 `fopen(c+)`（仅对瞬时共享冲突做 50ms 有界重试以兼容 Windows 的 `Permission denied`）+ 非阻塞 `flock(LOCK_EX|LOCK_NB)`，一旦成功即将该文件句柄存入 `$heldLocks[$key]` 持续保持打开，**不在 acquire 末尾释放/关闭句柄**；锁文件写入的 `lease_expires_at` 只是诊断参考时间。`releaseRefreshLock` 只检查并操作本实例 `$heldLocks[$key]` 中句柄且 `hash_equals` 匹配 token 的记录：先执行测试接缝钩子（此时句柄仍持有锁），再清空文件 token 字段、`flock(LOCK_UN)`、`fclose` 并从 `$heldLocks` 移除——由于全程操作本实例已持有的句柄，不存在外部 `get`+`delete` 竞态，其他实例/旧 token 的释放请求直接返回。互斥覆盖 `ProductViewService` 的整个 `$refresh` 闭包（含 `$this->cache->set` 写缓存）直到 finally 释放，因此新 owner 必然在旧 owner 完成写入并释放之后才取得锁，两者严格串行，旧 owner 不可能在新 owner 之后覆盖缓存。进程被杀/异常退出由 OS 回收句柄，不会永久死锁。测试覆盖：1s 参考租约边界被 2.0s A 实际执行跨过后 B 长时间等待仍不接管（最终 `hit`，`max_active=1`）；B 在 1.6s 超时（已过 1s 参考租约、A 2.2s 未完成）抛 `ProviderTimeoutException` 且 `searchCalls=0`；超预算 leader（300ms 执行 / 150ms 预算）释放后 B 才串行执行（`B.enterAt >= A.exit_at`）；kill 持锁进程后 <2s 内重新获锁（不等 30s）；释放窗口内其他进程仍拿不到锁；以及既有 single-flight / 失败接管测试。
   - **F-03 询盘幂等与重复提交契约**：新增 `InquiryStore` 端口与 `ArrayInquiryStore`/`CacheInquiryStore`（仅本地缓存/内存，键 `inq_`+sha1，不落邮箱/型号原文）、`InquiryConflictException`；`MockInquiryService::createSyntheticResult` 实现同 key 24h 重放（返回首次结果 + `replayed=true`）、业务指纹（`lower(trim(email))` + 排序去重大写 MPN 集合）10 分钟窗口冲突（`InquiryConflictException` 携带已有 `lead_no`/`created_at`）、窗口过期后重新创建（`lead_no` 由指纹+key+提交时刻确定性派生，不使用随机数）；`InquiryController` 首次 201、重放 200、冲突 409 `40901`（`data.lead_no`/`created_at`）并写 `duplicate_fingerprint` 审计日志；`ProviderErrorMapper` 增加 409 映射；`config/api.php` 与 `ProductServiceFactory` 注入 `CacheInquiryStore`。测试覆盖同 key 同体/不同体重放、24h 边界、不同 key 同指纹冲突、10min 边界、不同邮箱不冲突、存储脱敏（含互斥锁文件不含 PII）、HTTP 201/200/409/新建 201 与日志白名单、所有读写均处于 `withExclusiveLock` 内（含异常后解锁），以及 `InquiryConcurrencyTest`（4 个跨进程并发测试，子进程脚本 `tests/mockapi/support/inquiry_worker.php`）：①5 进程同 key 不同体同时提交 → 1 个 `created`（201）+ 4 个 `replay`（200），`lead_no`/`data` 全等；②5 进程不同 key 同指纹（邮箱大小写/空白、型号顺序/大小写/重复变化）同时提交 → 1 个 `created`（201）+ 4 个 `conflict`（409）指向同一赢家 `lead_no`/`created_at`，冲突方不写自身 idem 记录；③持锁方临界区未提交完时新请求阻塞等待并命中其已提交记录（`replayed=true`）。

## 4. 未决事项与披露

1. **未授权事项（保持禁止）**：`PRODUCT_DATA_PROVIDER=dsbit` 真实启用、真实 Ds Bit/Keycloak/外部服务连接、真实凭证创建/使用、真实数据库连接与读写、生产 Ds Bit Client/TokenProvider/Client Credentials 实现、真实联调、生产部署、合并 `main`、push 远端（实施分支不 push；审核资料按 Owner 指示推送至审核资料仓库审核分支）。
2. **真实发布规则待 Owner 决定**：本轮仅实现 `synthetic-20261225-v1`；真实产品发布策略、`lifecycle_status`/ACTIVE 映射与真实公开权限未建立。
3. **工具链披露**：实际 Node 版本 `v22.23.4`（非精确 `22.22.2`）；pnpm `9.12.0`；Turbopack 构建受沙箱 `wmic.exe` 策略限制，使用 `next build --webpack` 验收；`pnpm install` 被沙箱拦截，`node_modules` 以本地镜像方式准备，四份依赖清单哈希未变。
4. **人工验收披露**：响应式截图通过 CDP 设备仿真完成（Edge 无头窗口最小宽度约 492px，直接 `--window-size=360` 会裁剪，已改用 CDP `Emulation.setDeviceMetricsOverride`）；键盘操作未做自动化逐键验证，仅静态语义/焦点检查；loading 状态未单独截图（由代码与测试覆盖）。
5. **未执行的测试范围**：`DatabaseTest`、`MigrationTest`、Docker 集成测试需要真实数据库授权，本轮未执行，属预期范围外。
6. **Evidence 说明**：E2E 与截图均为本地回环合成数据，不含真实客户/凭证/上游响应；日志中的 `correlation_id` 仅用于 synthetic 场景关联。
7. **F-02 / F-03 合成范围披露**：
   - 锁与互斥均为**单机本地文件锁语义**（刷新锁 `product-locks/<sha1>.lock` 的持有式 `flock` 句柄与询盘互斥 `inquiry-locks/inquiry-idem-mutex.lock` 的 `flock`），未引入 Redis/跨机分布式锁/真实数据库；跨机部署不在本轮范围。**刷新互斥不依赖租约 TTL 转让所有权**：锁在持有进程整个刷新与写缓存期间持续由 OS `flock` 保护，只有主动释放或进程退出/被杀时 OS 回收才解除，因此“长耗时刷新期间租约到期被新请求接管”在结构上已不可能发生。披露：若持锁进程长期挂起（非崩溃但永久阻塞）且不释放句柄，其他等待者不会并发刷新，而是在 `refreshWaitTimeoutMs`（默认 5000ms）后 fail-closed 返回 503 `50301`；PHP 不能强制中断正在阻塞的仓储函数体本身，`REFRESH_MAX_DURATION_MS`（20s）仅作超预算结果丢弃/不发布的防御保护。刷新锁目录基于本机文件系统，不保证跨机器 NFS/共享盘锁语义。
   - 询盘幂等/指纹记录为本地缓存（`runtime/api/cache/api-product`，键 `inq_`+sha1）或测试内存实现，**不是持久化存储**，清理缓存即重置 24h/10min 窗口（互斥锁文件本身不含窗口数据、不 unlink）；非数据库事务。并发保证范围为本机多进程在同一 `CacheInquiryStore` 互斥锁目录下执行的请求（已通过 5 进程并发测试证明同 key 只建 1 次、同指纹只建 1 次）；`InquiryController` 等外部进程若绕过 `InquiryStore` 直接改缓存不在保护内。M3 真实落库与分布式去重仍属已冻结范围；不写真实商机、不发邮件、不接 DB。
   - **并发测试证据边界**：并发正确性测试使用独立 `proc_open` PHP 子进程直接访问共享本地 `FileCache`/`flock` 存储（真实多进程并发）；本地 HTTP E2E 运行在 Windows PHP 内建服务器（单进程，不支持 `PHP_CLI_SERVER_WORKERS`），因此 E2E 只验证顺序 HTTP 契约（201/200/409），不将其当作 HTTP 层并发证明。
   - 测试证据由实施方在同一工作区执行产生（Codeception 进程内 HTTP 管道、跨进程 `proc_open` 子进程与本地回环 E2E），Reviewer 可独立复跑；`SyntheticDataNotice` 首页营销文案等基线既有内容保持原披露。
