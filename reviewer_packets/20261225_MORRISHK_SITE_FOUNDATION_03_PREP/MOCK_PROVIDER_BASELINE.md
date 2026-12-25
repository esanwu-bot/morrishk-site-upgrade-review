# WP-01 现有 Mock Provider 实现基线（MOCK_PROVIDER_BASELINE）

| 项 | 值 |
|---|---|
| 所属工单 | `WO-MORRISHK-SITE-FOUNDATION-03`（Owner 本人于 2026-12-25 会话内明确签发“我本人签发”；批准范围：方案 A，审核资料仓库独立分支/独立目录，仅本地分析、9 份文档、本地提交，暂不 push） |
| 交付分支 / 目录 | `review/20261225-morrishk-site-foundation-03-prep` / `reviewer_packets/20261225_MORRISHK_SITE_FOUNDATION_03_PREP/` |
| 分析对象（固定实施提交） | `morrishk-site` `fd25ab5811f9111c24cfd9f7309bcb171f68dbf9`（tree `7135c7b938587b04acd502377651151589339c4b`），分支 `feat/20261225-morrishk-site-foundation-01`（已按 WO-02 推送 Codeup 远端同名分支，`PUSH_VERIFIED`） |
| 基线治理状态 | Owner `OWNER_ACCEPTED`；独立 Reviewer `PASS_WITH_DISCLOSURE`（F-01/F-02/F-03 均 `CLOSED`） |
| 核验方式 | 全程只读（`git rev-parse` / `git status --porcelain` / `git show <commit>:<path>` / `git ls-tree`）；实施工作区 HEAD 为固定提交且 `status --porcelain` 为 0 行，未混入任何未验收变更 |
| 本文状态 | `INTEGRATION_PREPARATION_DELIVERED` 准备材料。不代表 `REAL_PROVIDER_IMPLEMENTATION_AUTHORIZED`、`REAL_AUTHENTICATION_CONFIGURED`、`REAL_SERVICE_CONNECTED`、`E2E_INTEGRATION_VERIFIED` 或 `PRODUCTION_RELEASE_APPROVED` |

**本工单合规声明**：本文仅梳理固定提交的代码事实与既有测试证据；未修改任何源码/配置，未启动真实 HTTP Client 或 TokenProvider，未连接 Ds Bit、Keycloak、数据库或外部网络，未读取或生成任何凭证。

---

## 1. 总体架构与调用拓扑

固定提交的站点运行拓扑（`ACCEPTANCE_REPORT.md` AC-01/AC-02）：

- 前端内置 Mock 模式（`API_MODE=mock`）：Next.js 直接返回内置 Mock 数据，不访问 Yii2（E2E `mock` 4/4 通过）。
- 前端联调模式（`API_MODE=real` + `PRODUCT_DATA_PROVIDER=mock`）：
  `Browser → Next.js（server 侧 client.ts，不向浏览器暴露 Yii2 地址）→ Yii2 独立 /api/v1 入口 → ProductViewService → ProductViewRepository（MockProductViewRepository）→ 内存合成投影 → ProductMapper / SyntheticPublicationPolicy / ProductLocator → ProductView → JSON Envelope`。

关键物理隔离事实（`config/api.php`、`web/api/index.php`、`web/api/router.php`、`BaseApiController`）：

- `/api/v1` 是**独立的 Yii2 console/web 应用配置**（应用 id `morrishk-api-v1`），**不加载** `config/web.php`、旧站 `UrlRules`、旧后台 Session/登录或 `db`/`mailer` 组件；不启用 debug/gii、不开启 CORS、不启用 CSRF（`enableCsrfValidation = false`）、禁用 Cookie 校验。
- 数据源与场景只读取服务端环境变量：`PRODUCT_DATA_PROVIDER`（默认 `mock`）、`MOCK_SCENARIO`（默认 `normal`）、`DSBIT_PRODUCT_READ_ENABLED`（默认 `false`）。浏览器请求参数**无法**切换数据源或注入故障场景。
- 实际注册的 URL 规则仅 5 条（`config/api.php` `urlManager.rules`，`enableStrictParsing=true`）：
  - `GET health` → `health/index`
  - `GET home` → `home/index`
  - `GET search` → `search/index`
  - `GET models/<mpn:.+>` → `model/view`
  - `POST inquiries` → `inquiry/create`

---

## 2. Provider、Repository、Service 接口与调用关系

### 2.1 核心接口清单（`fd25ab5`）

| 层 / 类型 | 接口或类 | 关键方法签名 | 职责与约束 |
|---|---|---|---|
| 上游单文档端口（应用抽象） | `app\service\dsbit\DsBitProductProvider`（interface） | `readByDocumentId(string $documentId): array` | 只读单个文档的 v4 契约数组；失败抛 `ProviderException`；不绑定 HTTP/传输实现 |
| 上游禁用实现（生产唯一绑定） | `DisabledDsBitProductProvider` | `readByDocumentId(...)` → 抛 `ProviderConfigException` | 零 I/O：对象 0 属性，不持有 HTTP Client、URL 或 Secret；`ProductServiceFactory` 固定实例化它并作为返回值第 3 项返回 |
| 应用查询端口 | `app\service\products\ProductViewRepository` | `findPublicByMpn(string $mpn): ?ProductView`；`searchPublic(array $query): array` | 只返回通过发布策略的公开条目；未找到/不可公开返回 `null`；Provider 故障必须抛 `ProviderException`，不得返回空列表或部分数据伪装正常 |
| Mock 仓储 | `MockProductViewRepository`（extends `ProjectionBackedProductRepository`） | 构造参数 `string $scenario='normal', ?ProductProjectionStore $store=null, ?callable $onRejected=null` | 在公开视图读取前执行 `guardProviderRead()` 注入故障场景；`empty` 场景返回空公开集 |
| 投影仓储基类 | `ProjectionBackedProductRepository` | `publicViews()` / `findPublicByMpn()` / `searchPublic()` / `matchLevel()` | 执行 Mapper 映射、发布策略过滤、MPN 多文档歧义剔除、条件过滤、排序、facets 与游标分页 |
| 用例编排 Service | `ProductViewService` | `search(array $query): array`；`detail(string $mpn): ?array`；`home(string $locale, ?string $sectionsParam = null): array` | 缓存读写、持有式锁单飞刷新、结果预算保护、`data_source` 组装、真实 Provider 禁用 fail-closed |
| 装配工厂 | `ProductServiceFactory` | `create(array $params, YiiCache $yiiCache, ?ProductCache $cacheAdapter = null): array`；`createViewService(...)` | 非 `mock` provider 或 `dsbitReadEnabledFlag=true` 时返回 `providerBlocked=true` + `NullProductCache` 的阻断服务，绝不构造真实 HTTP Client，也不以 Mock 替代 |
| 缓存与锁端口 | `ProductCache` | `get` / `set(key, value, ttlSeconds, documentIds=[])` / `invalidateDocument` / `clear` / `acquireRefreshLock(key): ?string` / `releaseRefreshLock(key, token)` | 实现：`FileProductCache`（Yii FileCache + 独立 OS `flock` 锁文件）、`ArrayProductCache`（内存）、`NullProductCache`（禁用旁路） |
| 内部视图聚合 | `ProductView` | `toSummary()` / `toDetail()` / `toDataSource()` | 组合 `DsBitIdentitySnapshot`（v4 身份元数据）与 `MorrishkDisplayData`（站点自有展示字段）；不对外暴露 `document_id` |

### 2.2 必须强调的架构事实：`DsBitProductProvider` 当前未接入站点读取链路

1. 站点公开查询链路（`search`/`detail`/`home`）的入口是 **`ProductViewRepository`**，生产装配注入的是 **`MockProductViewRepository`**。
2. **`DsBitProductProvider` 接口在 `fd25ab5` 生产代码中没有任何调用方**：`ProductServiceFactory` 虽创建 `DisabledDsBitProductProvider` 并返回，但未把它传给 `ProductViewService` 或 `MockProductViewRepository`。
3. 唯一消费 `DsBitProductProvider::readByDocumentId` 的代码在**测试目录** `tests/fake/FakeProductViewRepository.php`：
   - 它调用 `FakeDsBitProductProvider::fixtureDocumentPairs()` 取得**预先知道的全量 `(document_id, display)` 列表**，在构造函数里循环调用 `readByDocumentId($documentId)` 填充 `InMemoryProductProjectionStore`，再复用父类 `ProjectionBackedProductRepository` 的全部映射/发布/过滤逻辑。
   - 这意味着“通过 `DsBitProductProvider` 替换 `MockProductViewRepository`”在 `fd25ab5` 中**只是一个离线契约可替换性验证（AC-12）**，并不等价于真实运行时已经可以通过单文档端口驱动搜索、详情和首页（真实上游不会预先提供全量 `document_id` 清单和 Morrishk `display` 数组）。详见 `REAL_PROVIDER_GAP_ANALYSIS.md` §1、§5。

---

## 3. Mock 数据来源与 SYN-001～SYN-013 场景

数据来源：`MockFixtures::records()`（`InMemoryProductProjectionStore` 内存数组），全部为 `SYNTH-` 前缀型号、固定文档 ID、固定时间 `2026-12-25T00:00:00Z`（`FIXED_FETCHED_AT`），不含真实客户、真实 PDF 或真实上游数据。

每条投影记录由两部分拼成：
- `v4`：模拟 v4 契约八字段身份快照（`brand` 固定为 `'SYNTH Analog'`）；
- `display`：`MorrishkDisplayData` 站点展示字段。`MockFixtures::display()` 默认基底提供：`brand={id:9001, name:'SYNTH Analog', slug:'synth-analog'}`、`category={id:102, name:'Analog ICs', slug:'analog-ics', ...}`、`package='SOIC-8'`、`stock={status:'in_stock', qty:100, ...}`、`price`（默认 USD `1.0000`，`inquiry_only` 时被清为 `null`）、`rohs='compliant'`、`synthetic=true`、`docs_state='missing'`（各场景可传 overrides 覆盖，如 SYN-005 把 `package`/`image_url` 置 null）。包装类 `MorrishkDisplayData` 自身的缺省回退规则为：未传 `synthetic` 时为 `false`、`rohs` 默认 `'unknown'`、`docs_state` 非 `'available'` 即归一为 `'missing'`。

| 场景编号 | 载体 / 触发方式 | 数据或行为构造 | 预期公开结果 |
|---|---|---|---|
| SYN-001 | 投影记录 | 双 `CONFIRMED`，`uid-synth-000001`/`pbk1-synth-000001`，`document_version='rev-synth-1.0'`，带 USD 阶梯价与库存 | 正常公开（详情含 `rev-synth-1.0` 与 JSON-LD） |
| SYN-002 | 投影记录 | `PENDING_BRAND` + `PENDING`，`uid/pbk1=null` | 不公开（列表/搜索/详情/sitemap/JSON-LD/缓存均不可见） |
| SYN-003 | 投影记录 | `PENDING_BRAND` + `CONFIRMED`，`uid/pbk1=null` | 不公开 |
| SYN-004 | 投影记录 | `CONFIRMED` + `PENDING`，`uid/pbk1=null` | 不公开 |
| SYN-005 | 投影记录 | 双 `CONFIRMED`，`document_version=null`、`package=null`、`image_url=null` | 公开；`document_version` 键保留为 `null`（AC-09） |
| EXTRA-INQUIRY-SPECIAL | 额外公开投影记录 | MPN 为 `SYNTH-SPECIAL+1/2`（含 `+`/`/`），`status='inquiry_only'`，`out_of_stock` | 公开；`inquiry_only` **不输出 `price`**；URL `%2B`/`%2F` 详情 200 |
| SYN-011 | 投影记录（非法组合） | `PENDING_BRAND` + `PENDING` 却携带非空 `uid-illegal-0011`/`pbk1-illegal-0011` | `IdentityAdmissibilityPolicy` 在 `ProductMapper` 内抛 `IdentityRejectedException`，形成不了 `ProductView`，按 `identity_rejected` 拒绝，详情 404 |
| SYN-012-A / B | 投影记录（歧义） | 同一 MPN `SYNTH-MULTIDOC-012` 对应两个不同 `document_id`（Mock 中亦设为不同 uid/pbk1），各自满足身份条件 | `ProductLocator` 检出同一规范化 MPN 对应 distinct `document_id > 1`，整组从全部公开出口剔除（fail-closed），详情 404 |
| SYN-006 | `MOCK_SCENARIO=empty` | `publicViews()` 直接返回 `[]` | 搜索/首页返回 200 正常空态（不报错）；详情返回 404 |
| SYN-007 | `MOCK_SCENARIO=timeout` | 逻辑预算模拟最多 2 次 2000ms 尝试（第 2 次前退避 200ms，共享 5000ms deadline），抛 `ProviderTimeoutException`（`corr-synth-007-timeout`） | 对外 HTTP 503 + `code=50301`；不缓存、不回退、前端显示可恢复错误态（E2E timeout 8/8） |
| SYN-008 | `MOCK_SCENARIO=auth` | 抛 `ProviderAuthException`（模拟上游 401 `MISSING_CREDENTIALS`，`corr-synth-008-auth`） | 对外 HTTP 503 + `code=50301`（不透传上游 401） |
| SYN-009 | `MOCK_SCENARIO=forbidden` | 抛 `ProviderForbiddenException`（注释明确：上游 403(a) 与 403(b) 统一归为权限拒绝，`corr-synth-009-forbidden`） | 对外 HTTP 503 + `code=50301` |
| SYN-010 | `MOCK_SCENARIO=malformed` | `json_decode('{"uid": invalid')` 失败抛 `ProviderProtocolException`（`corr-synth-010-protocol`） | 对外 HTTP 503 + `code=50301` |
| SYN-013 | `MockInquiryService`（非产品仓储） | 合成询盘幂等/指纹场景 | `POST /api/v1/inquiries`：首次 201；同 `Idempotency-Key` 24h 内重放 200（不同体也返回首次结果）；不同 key 同业务指纹（邮箱+型号集合归一）10min 内 409 `40901` + 赢家 `lead_no`/`created_at` |

补充：未知 `MOCK_SCENARIO` 不在 `ALLOWED_SCENARIOS`（`normal, empty, timeout, auth, forbidden, malformed`）内时，构造函数直接抛 `ProviderConfigException`（fail-closed，不默默回落 `normal`）。

---

## 4. 数据读取、映射、缓存与异常处理流程

### 4.1 公开视图生成管线（`ProjectionBackedProductRepository::publicViews()`）

按严格顺序执行：

1. **Provider 读取闸门**：先调用 `guardProviderRead()`。若故障场景抛 `ProviderException`，整个读取立即失败冒泡（绝不返回部分投影或空数组伪装成功）。
2. **记录级结构与身份映射**（对每条 `$row`）：
   - 若缺 `v4` 或 `display` 或非数组 → `notifyRejected('protocol')`，跳过该行；
   - `ProductMapper::map($row['v4'], new MorrishkDisplayData($row['display']), $providerName, FIXED_FETCHED_AT, $policyVersion)`：
     - `DsBitIdentitySnapshot::fromV4Array` 校验：
       - 8 个键必须全部存在（用 `array_key_exists`，因此允许值为 `null` 的键也必须存在）：`uid, pbk1, brand, mpn, identity_status, document_id, document_version, normalizer_version`；
       - **显式拒绝**夹带 `lifecycle_status` 或 `lifecycle` 键（防把非契约字段当作 ACTIVE 依据）；
       - `identity_status` 必须为含 `brand_status`/`mpn_status` 的数组，枚举分别限 `CONFIRMED|PENDING_BRAND` 与 `CONFIRMED|PENDING`；
       - 类型校验：`uid/pbk1/document_version` 为 string 或 null；`brand/mpn/normalizer_version` 为 string 且 `mpn !== ''`；`document_id` 为非空 string；
     - `IdentityAdmissibilityPolicy::assertLegal` 组合不变量：双 `CONFIRMED` 时 `uid`、`pbk1` 必须非空；任一非 `CONFIRMED` 时 `uid`、`pbk1` 必须同时为 `null`；违反抛 `IdentityRejectedException`；
     - F-01 一致性校验：`normalizeMpn(identity->mpn)`（`strtoupper(trim(...))`）必须等于 `normalizeMpn(display->mpn)` 且非空，否则抛 `ProviderProtocolException`（防止搜索键与详情定位键不一致）。
   - `catch (IdentityRejectedException)` → `notifyRejected('identity_rejected')` 后 `continue`；`catch (ProviderProtocolException)` → `notifyRejected('protocol')` 后 `continue`。**注意：单行身份/协议异常在记录级被隔离剔除，不会让整个目录读取失败；只有 `guardProviderRead` 抛出的 `ProviderException` 才导致整次读取失败。**
3. **发布策略过滤**（`SyntheticPublicationPolicy`，版本 `synthetic-20261225-v1`）：
   - 必须 `$view->synthetic === true` 且 `$view->display->synthetic === true`（`MorrishkDisplayData` 默认 `synthetic=false`，仅显式 `true` 放行）；
   - `IdentityAdmissibilityPolicy::isTechnicallyAdmissible`（合法组合 + 双 `CONFIRMED` + 非空 uid/pbk1）；
   - `display->status ∈ {'active', 'inquiry_only'}`（`draft` 永不公开；`status` 是站点展示状态，与 Ds Bit `ACTIVE` 无关）；
   - `mpn !== ''` 且 `slug !== ''`。
4. **多文档歧义全局剔除**：按 `normalizeMpn(display->mpn)` 分组，调用 `ProductLocator::countDistinctDocumentsForMpn`（按 `identity->mpnText` 匹配并统计不同 `identity->documentId` 个数），若 `> 1` 则 `notifyRejected('ambiguous_document')` 并整组剔除；同一 `document_id` 的多行投影只取首个公开视图。

### 4.2 搜索、详情与首页行为

- **详情 `findPublicByMpn($mpn)`**：在 `publicViews()` 中经 `ProductLocator::resolveUnique` 定位——仅当规范化 MPN 匹配且恰好对应 **1 个** `document_id` 时返回视图，0 个或多个均返回 `null`。`ModelController::actionView` 要求 `mpn !== ''`、长度 ≤64 字节、不含 `\0`，由路由层做一次 URL 解码后不再二次解码；`null` 统一走 `notFound()`（注释明确：统一 404，不暴露是身份未确认、多文档歧义、draft 还是真实不存在）。
- **搜索 `searchPublic($query)`**：
  - `q` 仅对 `display->mpn` 做匹配（`matchLevel`）：空串为 `loose`；全等 `exact`；前缀 `prefix`；子串包含 `loose`；不匹配返回 `null`。**不匹配描述、品牌名或参数。**
  - 过滤器：`brand`（按 `display->brand['slug']`）、`category`（按 `display->category['slug']`）、`package`（按字符串）、`stock`（按 `stock.status`）、`price_min`/`price_max`（`inquiry_only` 或无 price 时 `priceFrom=null`，若指定价格区间则排除）。
  - `SearchController` 参数约束：`q` ≤120 字符；`brand/category/package` 支持重复参数与 `key[]=...`（`explode=true`），单值 1–100 字节；`stock ∈ {in_stock, low_stock, out_of_stock, eol}`；`sort ∈ {relevance, price_asc, price_desc, stock_desc, newest}`（默认 `relevance`）；`limit` 为 1–50 整数（默认 20）；`price_min/max` 为非负数且 `min <= max`；`cursor` ≤512 字节且匹配 `/^synth:\d+$/`。
  - 排序：`relevance` 先按 `exact(0) < prefix(1) < loose(2)` 再按 MPN `strcmp`；`price_asc/price_desc` 先比价（无价置 `PHP_INT_MAX`）再按 MPN；`stock_desc` 按 `stock.qty` 降序再按 MPN；**`newest` 虽在 Controller 允许枚举中，但仓储未为其写专门分支，实际落回 MPN `strcmp`**（基线事实，真实接入时排序语义需另行确认）。`meta.match_level` 为命中集合整体最高层级（`exact` > `prefix` > `loose`，空结果为 `none`）；每个 item 另带自身 `match_level`。
  - 分页：offset 型游标 `synth:<offset>`（非法格式抛 `InvalidArgumentException` → 400 `40001`）；`total` 为过滤后总数；返回 `cursor_next`（`has_more` 时）与 `has_more`。`total` 在 Service 中映射为 `data.total_estimate`。
  - Facets：基于**全部匹配项**（非仅当前页）按 `brand/category/package/stock` 聚合计数，按 `count` 降序、`label` 字典序排列。
- **首页 `home($locale, $sectionsParam)`**：
  - `locale` 允许 `en, zh, ja, de, es, id`（注意 `docs/phase1/03-api-contract.yaml` `/models/{mpn}` 的 locale 枚举为 `en,de,ja,zh,fr,es` 含 `fr` 不含 `id`，与 Home 的 `id` 不同——属既有契约/实现枚举不一致，仅作基线记录）；`sections` ≤200 字符。
  - 推荐区取 `searchPublic(['limit'=>20,'sort'=>'relevance'])`；分类列表（id 102/101/103/104 硬编码）与 banner/entry 分区文案均为固定合成内容（含 `SYNTHETIC DATA / NOT LIVE DSBIT` 标识）；支持 `sections` 逗号过滤。

### 4.3 缓存、单飞刷新与并发互斥（R4 已验收状态）

- **缓存键与 TTL**（`ProductViewService::CACHE_TTL_SECONDS = 60`）：
  - `search:` + `sha256(json_encode($query, JSON_UNESCAPED_UNICODE))`（注意：键取决于查询数组键顺序，`SearchController` 构造顺序固定）；
  - `model:` + `strtoupper(trim($mpn))`（与 `ProductLocator` 规范化一致）；
  - `home:` + `locale` + `:` + `md5(sectionsParam)`。
- **只缓存成功公开结果**：`null` 详情不缓存；任何异常不写缓存；TTL 到期物理删除，**无 stale-if-error**（不把过期数据当降级兜底返回）。
- **写缓存位置**：`$this->cache->set(...)` 位于 `refreshSingleFlight` 的 `$refresh` 闭包内、`isRefreshWithinBudget()` 为真时才写入；闭包返回后才进入 `finally` 释放锁，保证“读仓储→过滤→写缓存→释放锁”在同一互斥边界内完成。
- **持有式 OS `flock` 锁（`FileProductCache`）**：
  - 锁文件位于 `runtime/api/product-locks/<sha1(key)>.lock`（独立目录，与缓存值分离，永不 unlink）；`acquireRefreshLock` 用 `flock(LOCK_EX|LOCK_NB)` 成功后把句柄存入实例 `$heldLocks[$key]`，返回 owner token 但**不 `LOCK_UN`、不 `fclose`**。
  - 锁是否被占用**只看 OS `flock`**；文件内 `lease_expires_at`（`DEFAULT_LEASE_REFERENCE_SECONDS = 30`）仅为诊断元数据，不用于抢锁或接管判定。
  - `releaseRefreshLock` 仅释放**本实例持有且 token `hash_equals` 匹配**的句柄，旧 token 或非本实例 token 为严格 no-op；进程崩溃/被 kill 时由 OS 回收句柄。
  - `REFRESH_MAX_DURATION_MS = 20000` 仅作结果发布保护（超预算不写缓存并抛 `ProviderTimeoutException`），不承担互斥职责。
  - 未抢到锁的等待者每 10ms（`REFRESH_WAIT_INTERVAL_MS`）轮询缓存并重试抢锁，最长等 `REFRESH_WAIT_TIMEOUT_MS = 5000`ms；超时抛 `ProviderTimeoutException`（fail-closed 503），绝不绕过锁并发打仓储。
  - **范围披露（R4 Reviewer 披露延续）**：该锁为**单机本机 `flock`**，多主机/多容器部署之间不互斥；若持锁进程长期挂起，等待者 5000ms 后返回 503（不会永远等待）。
- **缓存标签与主动失效**：`detail` 写缓存时传入 tags `[$view->identity->documentId]`；`ProductCache` 接口定义了 `invalidateDocument(string $documentId)`，但**在 `service/` 与 `controllers/` 生产代码中没有任何调用点**（只读检索确认：仅接口声明、3 个实现类中存在）。因此当前数据新鲜度完全依赖 60s TTL 自然过期，不存在上游撤回触发主动失效的机制。

### 4.4 异常层级、预算与错误映射

- 异常体系（均位于 `service/products/`）：
  - `ProviderException`（基类，携带 `category`、`correlationId`、`isRetryable()`）
    - `ProviderTimeoutException`（上游超时/单飞等待超时/刷新超预算）
    - `ProviderAuthException`（模拟上游 401）
    - `ProviderForbiddenException`（模拟上游 403）
    - `ProviderProtocolException`（上游响应非合法 JSON、缺字段、类型/枚举错、非法 `uid/pbk1` 结构、身份与展示 MPN 不一致；注意 `IdentityRejectedException` 用于合法结构下的身份组合拒绝）
    - `ProviderConfigException`（Provider 禁用、非 mock 配置、未知 `MOCK_SCENARIO`；不可重试）
  - `IdentityRejectedException`：在 `publicViews()` 映射循环内被捕获并跳过，不外溢为 HTTP 错误。
- **预算工具 `ProviderCallBudget`**：默认 deadline 5000ms；`canStart(operationTimeoutMs, backoffBeforeMs)` 要求 `backoff + timeout <= remainingMs`。
  - 当前代码中它只在 `MockProductViewRepository::simulateBoundedTimeout()`（纯逻辑计时 `consume()`）与 `ProviderSafetyAndBudgetTest`（fake Token 1 次 500ms 不独立重试 + 业务最多 2 次 × 2000ms + 200ms 退避 = 最坏 4700ms ≤ 5000ms；剩余预算不足不启动下一次）中被使用。**生产代码尚无真实 HTTP 请求在循环中消费该预算。**
- **对外映射 `ProviderErrorMapper::toPublicError`**：

| 异常类型 | HTTP | `code` | `message` | `category`（仅内部日志） | `correlation_id`（仅内部日志） |
|---|---:|---:|---|---|---|
| `InquiryConflictException` | 409 | `40901` | `Duplicate inquiry` | `duplicate_fingerprint` | `null` |
| 任意 `ProviderException` 子类（timeout/auth/forbidden/protocol/config） | 503 | `50301` | `Service temporarily unavailable` | `$e->getCategory()`（如 `timeout`/`config`） | `$e->getCorrelationId()`（如 `corr-synth-007-timeout`） |
| `InvalidArgumentException` | 400 | `40001` | `Validation failed`（参数错误另带 `data.fields`，只含字段名与原因、不含原始输入值） | `invalid_argument` | `null` |
| `HttpException` 4xx | 原 4xx | 404→`40401`，其余→`40001` | `Not found` / `Method not allowed` / `Bad request` | `http_<status>` | `null` |
| 其他未预期 `Throwable` | 500 | `50001` | `Internal server error` | `internal_error` | `null` |

- **响应头与关联 ID**（`BaseApiController`）：
  - 所有响应：`Content-Type: application/json; charset=UTF-8`、`X-Request-Id: <request_id>`（`ApiContext` 生成 `req_<16hex>`）、`Cache-Control: no-store`、`X-Content-Type-Options: nosniff`。
  - 成功包：`{code:0, message:'ok', data, request_id, meta?, data_source?}`；`/search` 的 `meta` 在顶层。`data_source` 包含 `provider`（`'mock'`）、`synthetic`（`true`）、`fetched_at`、`mapping_version`（`v4-mapper-1.0`）、`publication_policy_version`（`synthetic-20261225-v1`）、`cache_status`（`hit|miss`）。当 `PRODUCT_DATA_PROVIDER=dsbit` 被阻断时 `/health` 报告 `provider=dsbit(disabled)`。
  - 错误包：`{code, message, data, request_id}`；**绝不**向浏览器返回上游 `WWW-Authenticate`、上游 `correlation_id`、上游 URL、原始响应体或堆栈。
- **日志白名单**（`ProviderErrorMapper::logContext` → `apiLogger` 写 `@runtime/logs/api-audit.jsonl`）：严格 9 个键：
  `time, route, status, duration_ms, provider, cache_status, request_id, correlation_id, error_category`。
  不记录原始 exception message、堆栈、URL、请求头、Token、邮箱或 `document_id`。Morrishk 内部关联靠 `request_id`，上游关联靠日志中的 `correlation_id` 与 `request_id` 同行落盘实现桥接。

---

## 5. 当前测试覆盖与既有证据梳理（T0 输入）

以下证据来自 `fd25ab5` 内 `docs/implementation/WO-MORRISHK-SITE-FOUNDATION-01/ACCEPTANCE_REPORT.md` 与测试源码清单（本工单未重跑测试，仅核对文件与报告记录）：

| 维度 | 已记录证据 | 覆盖的正常 / 异常 / 边界场景 |
|---|---|---|
| PHP 语法 | PHP 7.4.3 NTS `php -l` 通过（报告总表记 81 个 PHP 文件，AC-04 记 82 个——同一报告内两处统计口径略有差异，如实披露，不影响 0 失败结论） | 语法零失败 |
| Codeception（Mock-only） | `vendor/bin/codecept run mockapi`：**OK（57 tests, 1323 assertions）**，R4 最终代码连续 10 次全套通过 | 见下方测试类明细 |
| 前端类型 / 单测 / 构建 | Node v22.23.4（非文档目标精确 22.22.2，报告已披露）`tsc --noEmit` 通过；`vitest run` **8 files / 54 tests** 通过（含 `locales.test.ts` 19 tests）；`next build --webpack` exit 0、静态生成 29/29（默认 Turbopack 因沙箱拦截 `wmic.exe` 失败，基线同样失败，已披露） | 前端 client 解耦、五语种文案、静态页面构建 |
| E2E（HTTP 层） | `API_MODE=mock` 4/4；`API_MODE=real` 45/45；`MOCK_SCENARIO=timeout` 8/8；`PRODUCT_DATA_PROVIDER=dsbit` 2/2；`DSBIT_PRODUCT_READ_ENABLED=true` 断言 search/home/detail 503 `50301` 且缓存 `bypass` | 正常闭环、身份过滤、多文档 404、特殊字符 URL、上游超时 503 不回退内置 Mock、真实 Provider 禁用 fail-closed |
| 响应式与体验 | CDP 设备仿真截图 360/768/1280 共 12 张无横向溢出 | 键盘可达性仅做语义/焦点静态检查（未引入 Playwright/Testing Library 逐键自动化，AC-20 披露） |

`tests/mockapi/` 测试类及覆盖要点：

| 测试文件 | 主要覆盖 |
|---|---|
| `HttpApiContractTest.php` | 5 条已实现路由的成功包/错误包、`X-Request-Id` 与响应头、参数校验 400 `40001` + `fields`（不含原始值）、统一 404 `40401`（不区分未确认/歧义/draft/不存在）、405、方法与安全响应头、未知路由 |
| `MappingAndPublicationTest.php` | SYN-001～005/011/012 与 `EXTRA-INQUIRY-SPECIAL` 的映射与发布过滤；`document_version=null` 键保留；`inquiry_only` 无 `price`；身份 MPN 与 display MPN 不一致拒绝；拒绝 `lifecycle_status`；`document_id` 不外泄；sitemap/JSON-LD/详情不泄露 |
| `RepositoryContractTest.php` | `assertContract` 同时跑 `MockProductViewRepository` 与 `FakeProductViewRepository`（后者经 `FakeDsBitProductProvider::readByDocumentId` 预取构建）：公开集合恰好 3 个 MPN、游标翻页确定性、`FakeDsBitProductProvider` 离线确定性与 `readCalls` 记录 |
| `ProviderSafetyAndBudgetTest.php` | `DisabledDsBitProductProvider` 0 属性零副作用抛 `ProviderConfigException`（`isRetryable=false`）；`productDataProvider≠mock` 或 `dsbitReadEnabledFlag=true` 时 **spy cache 断言 `get` 调用 0 次**（缓存读取前即阻断）；`ProviderCallBudget` 共享 5000ms deadline 与 4700ms 最坏预算、剩余不足不启动；400/401/403/非法 JSON/身份/配置错误不重试语义 |
| `CacheAndLogSecurityTest.php` | 只缓存成功公开结果；异常/`null`/未公开不缓存；TTL 到期物理删除无 stale-if-error；`cache_status` `miss/hit/bypass`；9 字段日志白名单与敏感值（email/company/URL/Token/原始响应）不出现；`correlation_id` 仅入服务端日志；文件与内存 logger 模式 |
| `SingleFlightAndLockTest.php`（15 tests） | R4 单飞互斥：`max_active=1`；A 持有锁跨越参考租约边界时 B 不接管（B 最终 `hit` 且仓储调用 0）；B 等待超 5000ms（测试用短等待注入）在 A 仍运行时 fail-closed 且不调用仓储；A 超预算不写缓存顺序释放后 B 串行接管（时间戳不重叠）；kill 持锁进程 OS 立即释放锁；旧 token 迟到释放不影响新 owner。跨进程脚本 `support/singleflight_leader.php`、`lock_release_pause.php`、`lock_crash_holder.php` 通过 `proc_open` 多进程 CLI 提供并发证据 |
| `InquiryIdempotencyTest.php` / `InquiryConcurrencyTest.php` | SYN-013 幂等键 24h/指纹 10min 规则；R3 `InquiryStore::withExclusiveLock` 互斥临界区；5 进程 `support/inquiry_worker.php` 并发下同 key 仅 1 建、同指纹仅 1 建 |

测试边界披露（沿用已验收报告）：
- Windows 本机 PHP 内建服务器为单进程模型，HTTP E2E 只证明顺序契约；并发证据来自 `proc_open` 多进程 CLI。
- 询盘幂等/指纹数据保存在本地 Yii `FileCache`（键哈希），非数据库事务，清缓存即重置窗口；并发保证限于同一台机器同一 `inquiry-locks` 目录。
- 静态边界扫描 `StaticBoundaryScanTest` 断言生产 PHP 代码无 `DsBitProductApiClient`/`TokenProvider`/`ClientCredentialsTokenProvider`/Guzzle/curl，前端无 `document_id`/`Bearer `/`NEXT_PUBLIC_API` 直连。

---

## 6. 内部 OpenAPI 契约与已实现代码的路由差异（基线观察）

`docs/phase1/03-api-contract.yaml`（在 `fd25ab5` 中）声明了 9 条路径，而 `config/api.php` 实际只注册 5 条：

| OpenAPI 路径 | `config/api.php` 是否实现 | 说明 |
|---|---|---|
| `/health` | 是（`GET health`） | 返回健康状态，`db_configured=false`、`db=down` |
| `/home` | 是（`GET home`） | 已实现（locale 枚举含 `id`，yaml 中 home 也是 `en,zh,ja,de,es,id`） |
| `/search` | 是（`GET search`） | 已实现 |
| `/models/{mpn}` | 是（`GET models/<mpn:.+>`） | 已实现；yaml 该接口 `locale` 参数枚举为 `[en,de,ja,zh,fr,es]`，而 `ModelController` 不读取 `locale` 参数 |
| `POST /inquiries` | 是（`POST inquiries`） | 已实现 |
| `/models`（批量取型号，BOM 场景） | **未注册** | yaml 声明 `operationId: getModelsBatch`，当前 404 |
| `/suggest`（型号联想 Top 10） | **未注册** | yaml 声明 `operationId: suggest`，当前 404 |
| `/categories/{slug}`（分类信息+面包屑+分面） | **未注册** | yaml 声明 `operationId: getCategory`，当前 404（首页分类为 Service 内硬编码） |
| `/inquiries/{leadNo}`（查询提交结果） | **未注册** | yaml 声明 `operationId: getInquiry`，当前 404 |

说明：本工单不改变既有验收结论（F-01～F-03 已关闭，本轮验收范围以已批准工单与 AC 为准），仅如实记录 yaml 与运行路由的差异，供下一阶段真实接入时核对前端/BOM 场景是否需要额外上游或本地数据源。另注意 `config/api.php` 的 `models/<mpn:.+>` 使用贪婪 `.+`，`/api/v1/models`（无尾斜杠与参数）不会命中该规则。

---

## 7. Mock 专有行为 vs 真实 Provider 必须保持一致的行为

### 7.1 Mock 专有（仅用于本轮合成验证，不可误当真实契约或真实行为）

| Mock 专有行为 | 为什么不能带入真实实现 |
|---|---|
| `SyntheticPublicationPolicy` 要求 `synthetic === true`（view 与 display 双重） | 真实 Ds Bit 响应不含 `synthetic` 字段；真实发布规则（`release` / 发布闸门 / `visible_state`）尚未冻结确认，直接沿用会把真实数据全部过滤掉或被迫伪造 `synthetic=true`（严重安全违规） |
| `MockFixtures` 全量内存列表 + `FakeDsBitProductProvider::fixtureDocumentPairs()` 预取全部 `document_id` | 真实 `DsBitProductProvider` 只有 `readByDocumentId`，上游不会提供本地全量文档清单或预绑定 `display` 数组 |
| `MOCK_SCENARIO` 服务端故障注入（`normal/empty/...`） | 生产环境不得存在可被配置触发模拟上游故障的隐藏通道（即便只读服务端 env，真实实现也不应实现该开关） |
| `provider='mock'`、`synthetic=true`、`SYNTHETIC DATA / NOT LIVE DSBIT` 文案、固定 `fetched_at=2026-12-25T00:00:00Z` | 真实接入后 `data_source.provider`（OpenAPI 枚举 `[mock, dsbit_product_read]`）、`synthetic=false`、真实抓取时间必须如实反映，且不得在真实模式下误展示合成标识或漏展示真实来源 |
| `synth:<offset>` 游标格式与本地 offset 切片 | 候选上游游标为不透明游标（格式未冻结）；若透传上游游标，站点 `SearchController` 的 `/^synth:\d+$/` 白名单会 100% 拒绝真实游标 |
| 本地 `strtoupper(trim())` MPN 规范化与本地子串/前缀匹配、本地 facet 聚合 | IQ-01 要求版本化 `MpnNormalizer`（规则未固定）；上游候选搜索参数体系完全不同（见 WP-03），本地聚合在大数据量下不可扩展 |
| 首页硬编码 4 个分类与合成 banner/entry | 真实分类须遵循 IQ-02（Ds Bit 技术分类 vs Morrishk 业务导航分类分离，PM 种子未交） |
| `ProviderErrorMapper` 中 `provider` 取自配置字符串写日志、`took_ms=0` 固定值 | 真实实现应记录真实上游耗时与脱敏 provider 标识，`took_ms` 应反映真实测量或按契约处理 |

### 7.2 未来真实 Provider 必须保持一致的安全不变量（已在 `fd25ab5` 验证）

1. **上游故障绝不伪装正常**：`ProviderTimeoutException`/`ProviderAuthException`/`ProviderForbiddenException`/`ProviderProtocolException` 必须冒泡到 `ProviderErrorMapper` 映射为对外 503 `50301`，绝不返回 200 空列表、绝不把上游 403/404 直接暴露成站点“无此型号”404（除非 Owner 与契约另行裁定明确规则）。
2. **绝不回退 Mock**：配置选择真实 Provider 但真实链路失败/禁用时，fail-closed 返回错误，不返回 `MockFixtures` 数据、不返回内置前端 Mock（当前 `providerBlocked` + `NullProductCache` + E2E `dsbit` 模式 503 已验证此原则）。
3. **未公开/未确认身份不可见**：双 `CONFIRMED` 且 `uid/pbk1` 非空的技术准入检查（`DsBitIdentitySnapshot` / `IdentityAdmissibilityPolicy`）可复用；非法身份组合不形成公开视图、不写入缓存。
4. **`document_id` 不出公开边界**：`ProductView::toSummary()`/`toDetail()`、JSON-LD、sitemap、公开缓存值与日志白名单中均不含 `document_id`；`document_id` 仅作内部缓存标签或上游读取定位用。
5. **可选字段形状稳定**：`document_version` 键始终存在（值可为 `null`）；`inquiry_only`（或对应非公开报价状态）不返回 `price`；可选缺失字段按契约保留 null/空数组而非省略键（以 OpenAPI 为准）。
6. **缓存纪律**：只缓存成功公开结果；异常不写缓存；不使用 stale-if-error 掩盖上游故障；多请求并发刷新同一 key 时保持单飞与超时 fail-closed（多实例部署要求升级为共享互斥，需后续设计）。
7. **对外错误与日志脱敏**：浏览器只收到固定 `code`/`message`/`request_id`；不透传 `WWW-Authenticate`、上游 `correlation_id`（只进服务端日志并与 `request_id` 关联）、上游响应体、Token、Secret、内部异常堆栈或用户输入原值。
8. **服务端配置唯一权威**：数据源切换只能由服务端受控配置决定，浏览器查询参数/Header 不能切换上游、不能注入 `MOCK_SCENARIO`、不能触发调试旁路。

---

## 8. 小结

`fd25ab5` 已经构建了一个边界清晰、故障 fail-closed、脱敏严格、并发单飞互斥经过跨进程测试验证的 **合成数据闭环**：`ProductViewService`（缓存+锁）与 `ProjectionBackedProductRepository`（映射+准入+歧义剔除+搜索）分层合理，`DsBitIdentitySnapshot` 严格实现了 v4 八字段快照校验。

但其与真实 Ds Bit 之间存在三个结构性断层（详细分析见 WP-02/WP-03）：
1. **端口断层**：生产链路消费的是全量内存列表 `ProductViewRepository`，而唯一的上游抽象 `DsBitProductProvider` 只有单文档 `readByDocumentId`，且未接入生产链路；测试 Fake 靠“预先知道全部 document_id + 本地 display”模拟了并不存在的发现能力。
2. **数据断层**：v4 只提供 8 个身份/文档元数据字段，站点 `ProductView` 所需的展示/库存/价格/参数/分类/SEO 字段全部来自 `MorrishkDisplayData`，上游来源未冻结。
3. **规则断层**：`SyntheticPublicationPolicy`（要求 `synthetic=true`）、`ProductLocator`（同 MPN 多 `document_id` 即整组剔除）与 IQ-01 身份规则（同一 `(mpn_norm, brand_norm)` 多来源文档可关联同一产品身份）及真实发布规则之间存在冲突，必须在真实实施前由 Owner/Ds Bit 明确裁定，不得由执行 Agent 自行改写。
