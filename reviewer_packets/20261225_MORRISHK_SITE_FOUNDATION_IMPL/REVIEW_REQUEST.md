# Reviewer 审核请求 — WO-MORRISHK-SITE-FOUNDATION-01 实施交付独立复核

> 状态：实施方自检完成，等待独立 Reviewer 复核；**尚未进入 Owner 验收**。
> 复核前约束：不 push、不合并 `main`、不启用真实 Ds Bit Provider、不连接 Keycloak/真实数据库/外部服务。

## 1. 复核目标（固定提交）

| 项目 | 值 |
|---|---|
| 工单 | `WO-MORRISHK-SITE-FOUNDATION-01`（R2 依据 `389d16b87c6b7f5440e76ec190ace58f8c2956dc`） |
| 应用基线 commit | `ca9a5615fe24c5882eae6e8286b0073e8afe4524` |
| 实施分支 | `feat/20261225-morrishk-site-foundation-01` |
| **复核目标 commit** | **`5f2e4fd9482e5052c72bd66d7af131db246a2246`** |
| 目标 tree | `DIFF_SUMMARY.md` 中记录（可由 `git rev-parse 5f2e4fd^{tree}` 复核） |
| 与先前报告 `4f5d3ca6…` 的差异 | 代码完全相同；`5f2e4fd` 仅重新生成 `SHA256SUMS.txt`（13 行哈希，改为按提交树 canonical LF 内容计算），使干净检出可复算 |
| 授权范围 | `LOCAL_SYNTHETIC_MOCK_IMPLEMENTATION`（`OWNER_ACCEPTED` / `AUTHORIZED`） |
| 远程 push / 合并 main | 未执行、未授权 |

## 2. Reviewer 工作目录与审核包

### 2.1 只读审核工作目录（已检出固定提交，工作区干净）

```text
E:\workspace\.scratch\morrishk-site-foundation-impl-review
```

- 以 `git worktree add --detach` 创建，detached HEAD = `5f2e4fd9482e5052c72bd66d7af131db246a2246`。
- 以 `core.autocrlf=false` 检出，文件为提交树 canonical LF 内容；在此目录执行：
  ```bash
  git rev-parse HEAD
  git status --short
  sha256sum -c docs/implementation/WO-MORRISHK-SITE-FOUNDATION-01/SHA256SUMS.txt
  ```
  预期：HEAD 为 `5f2e4fd…`、`git status` 为空、**104/104 OK**（已由执行方复核）。
- 注意：审核工作目录是干净检出，**不含**被 gitignore 的 `vendor/` 与 `frontend/node_modules/`。如需实际运行测试，可使用同一提交的实施工作目录 `E:\workspace\独立站\morrishk-site-foundation-wt`（HEAD 同为 `5f2e4fd…`、工作区干净、已备好 PHP `vendor/` 与前端 `node_modules/`），或将这两项目录以 junction 方式接入审核工作目录。实施工作目录沿用仓库 `core.autocrlf=true` 检出，13 个既有文本文件为 CRLF，故 SHA256SUMS 的权威复算请以审核工作目录（canonical LF）为准。

### 2.2 审核包目录

```text
E:\workspace\.scratch\morrishk-site-foundation-impl-review-packet\20261225_MORRISHK_SITE_FOUNDATION_IMPL
```

包含：
- `REVIEW_REQUEST.md`（本文件）
- `DIFF_SUMMARY.md`（提交链、变更统计、文件清单、目标提交内 SHA256 核验输出）
- `EVIDENCE/`（4 份 E2E 日志、构建日志、12 张响应式截图副本）
- `SHA256SUMS.txt`（审核包自身文件清单）
- `morrishk-site-foundation-01-5f2e4fd-full.bundle`（**完整仓库 bundle**：含目标分支 `feat/20261225-morrishk-site-foundation-01` 的完整历史、基线 `ca9a5615…` 及其全部祖先、实现提交 `4f5d3ca6…` 与目标提交 `5f2e4fd…`，无 prerequisite，可离线独立克隆复核）

> 未推送远程、未创建远程 review 分支；如后续需要远程评审分支，请 Owner 另行明确授权 push 目标与分支名。

### 2.3 完整 bundle 补充说明（针对 R1 前置对象缺口）

- 前一版增量 bundle（`^ca9a5615 refs/heads/feat/...`）缺少基线对象，Reviewer 无法独立克隆；现已**替换为完整 bundle**，并已从审核包移除旧增量包。
- 执行方已用独立克隆验证：
  ```bash
  git clone -b feat/20261225-morrishk-site-foundation-01 \
    morrishk-site-foundation-01-5f2e4fd-full.bundle /tmp/review-clone
  cd /tmp/review-clone
  git rev-parse HEAD          # 5f2e4fd9482e5052c72bd66d7af131db246a2246
  git cat-file -t ca9a5615fe24c5882eae6e8286b0073e8afe4524   # commit
  git rev-parse 5f2e4fd9482e5052c72bd66d7af131db246a2246^{tree} # 41694d1a2b6c487982ef12b0acff4968fb787cc6
  git diff --stat 4f5d3ca6a96298e6804b319d211b4724b41667ba 5f2e4fd9482e5052c72bd66d7af131db246a2246
  # 仅 SHA256SUMS.txt 1 file changed, 13 insertions(+), 13 deletions(-)
  ```
- `git bundle verify` 输出：`is okay`、`records a complete history`，无 prerequisite；`git fsck --full` 无错误。

## 3. 建议重点复核的五个风险点

### 重点 1：真实 Provider 隔离是否全路径 fail-closed

- 关键文件：
  - `config/api.php`、`config/api-test.php`（环境变量读取与默认值）
  - `service/products/ProductServiceFactory.php`（`PRODUCT_DATA_PROVIDER` / `DSBIT_PRODUCT_READ_ENABLED` → `providerBlocked` / `NullProductCache`）
  - `service/products/ProductViewService.php`（`assertProviderUsable()` 位于 `cache->get()` **之前**）
  - `service/dsbit/DsBitProductProvider.php`、`DisabledDsBitProductProvider.php`
  - `controllers/api/v1/HealthController.php`（`dsbit(disabled)` 摘要）
  - `tests/mockapi/ProviderSafetyAndBudgetTest.php`、`StaticBoundaryScanTest.php`
- 已有证据：`e2e-dsbit-verify.log`（2/2）、`e2e-timeout-verify.log`；另在实施记录中手工验证 `PRODUCT_DATA_PROVIDER=mock + DSBIT_PRODUCT_READ_ENABLED=true` 时 search/home/detail 均 503 `50301`、`cache_status=bypass`、审计日志 `error_category=config`。
- 建议复核：是否存在任何入口（home/search/detail/inquiries/health/sitemap 前端调用）绕过 `assertProviderUsable()`；`PRODUCT_DATA_PROVIDER` 大小写/空白/未知值处理；`DSBIT_PRODUCT_READ_ENABLED` 取值解析（`1/true/yes/on` 等）；异常路径是否会回退 Mock 或读取 Mock 缓存；生产 PHP 是否出现 `DsBitProductApiClient`/`TokenProvider`/`ClientCredentialsTokenProvider`/Guzzle/curl 等。

### 重点 2：发布准入正确性（身份准入 + synthetic 发布策略）

- 关键文件：
  - `service/products/DsBitIdentitySnapshot.php`（v4 结构校验、禁用 `lifecycle_status`/`lifecycle`）
  - `service/products/IdentityAdmissibilityPolicy.php`（双 CONFIRMED 时 `uid/pbk1` 非空；否则必须同时 `null`）
  - `service/products/SyntheticPublicationPolicy.php`（`synthetic-20261225-v1`：`synthetic=true` + 技术准入 + `status ∈ {active, inquiry_only}` + 非空 mpn/slug）
  - `service/products/ProductMapper.php`、`ProductLocator.php`
  - `service/products/ProjectionBackedProductRepository.php`（统一公开过滤、歧义 MPN 整体剔除、首页/搜索/list/detail）
  - `service/products/MockFixtures.php`（SYN-001～005、EXTRA-INQUIRY-SPECIAL、SYN-011、SYN-012）
  - `tests/mockapi/MappingAndPublicationTest.php`、`RepositoryContractTest.php`
- 建议复核：空字符串 vs `null` 的 `uid/pbk1` 边界；`draft`/未知展示状态；`inquiry_only` 是否可能带出 `price` 或 JSON-LD `offers`；同一 MPN 多文档歧义是否在 list/search/home/detail/sitemap/缓存全部 fail-closed；首页嵌套条目是否同样过滤；`document_version` 键是否始终保留；`document_id`/`uid`/`pbk1` 是否可能泄漏到公开输出或日志。

### 重点 3：Yii2 独立 API 入口隔离性

- 关键文件：
  - `web/api/index.php`、`web/api/router.php`、`web/api/.htaccess`
  - `config/api.php`、`config/api-test.php`
  - `controllers/api/v1/BaseApiController.php` 及 5 个控制器
  - `components/api/ApiContext.php`、`ApiLogger.php`、`ApiErrorHandler.php`
  - `tests/mockapi/ApiHttpTestCase.php`、`HttpApiContractTest.php`
- 建议复核：是否确实不加载 `config/web.php`/旧站 UrlRules/后台登录/Gii；是否未注册 `db`/`mailer` 组件（测试断言 `app_has_db` / `app_has_mailer` 为 false）；`config/api-test.php` 是否只使用 ArrayCache/内存日志；`web/api/index.php` 是否仅 `MORRISHK_API_DEBUG==='1'` 开启 debug；`/admin` 是否未被 Next middleware 捕获；旧 `web/index.php`、生产 nginx、数据库是否零改动；`runtimePath` 是否隔离到 `runtime/api`。

### 重点 4：错误与缓存语义

- 关键文件：
  - `controllers/api/v1/BaseApiController.php`（400/404/503、`X-Request-Id`、`Cache-Control: no-store`、`nosniff`）
  - `components/api/ApiErrorHandler.php`（兜底 404/405/非法 JSON 统一 JSON ErrorEnvelope）
  - `service/products/ProviderErrorMapper.php`、`ApiLogger.php`（字段白名单与 `correlation_id` 仅日志）
  - `service/products/ProductViewService.php`（仅成功公开结果缓存、单飞锁、TTL 物理删除、无 stale-if-error）
  - `service/products/FileProductCache.php`、`ArrayProductCache.php`、`NullProductCache.php`
  - `tests/mockapi/HttpApiContractTest.php`、`CacheAndLogSecurityTest.php`
- 建议复核：404（未批准/不存在/歧义）与 503（Provider 故障/配置禁用）是否稳定区分且不互相伪装；400 字段错误结构；异常是否绝不写缓存；缓存 key 是否按 locale/query 正确区分、是否存在跨请求/跨 locale 污染；`cache_status` 与日志 `cache_status` 是否一致；响应/日志是否泄漏 `document_id`、URL、email/company、Token、上游原始响应。
- **已知观察（请 Reviewer 判断）**：Yii2 `UrlManager` 可能在 `runtime/api/cache/api-product` 下写入框架内部的路由规则序列化缓存（非产品数据、无租户/请求数据），`cache_status` 对产品响应仍为 `bypass`；该缓存不参与产品读取路径。如 Reviewer 认为应禁用框架路由规则缓存，请记为 finding 交 Owner 决定。

### 重点 5：测试证据与固定提交的对应性

- 审核包 `DIFF_SUMMARY.md` 记录目标 commit、tree、文件清单与 SHA256 核验输出。
- 建议 Reviewer 自行复算（不依赖执行方报告）：
  ```bash
  cd E:/workspace/.scratch/morrishk-site-foundation-impl-review
  git rev-parse HEAD
  git status --short
  sha256sum -c docs/implementation/WO-MORRISHK-SITE-FOUNDATION-01/SHA256SUMS.txt
  ```
- 证据日志位于审核包 `EVIDENCE/` 与审核工作目录 `docs/implementation/WO-MORRISHK-SITE-FOUNDATION-01/evidence/`；截图 12 张覆盖首页/列表/详情/搜索空态 × 360/768/1280（CDP 设备仿真，`innerWidth === scrollWidth`）。
- 若需复跑测试，建议在实施工作目录（同一 HEAD `5f2e4fd…`、干净、已备 `vendor/` 与 `frontend/node_modules/`）执行，命令见 `docs/implementation/WO-MORRISHK-SITE-FOUNDATION-01/RUNBOOK.md` §5；E2E 需按 RUNBOOK 启动本地回环服务并清理缓存。执行方报告的基线结果：PHP 7.4 lint 73 文件通过；Codeception 29 tests / 970 assertions；Vitest 8 files / 54 tests；`next build --webpack` exit 0；E2E real 45/45、timeout 8/8、dsbit 2/2、mock 4/4。

## 4. 已知披露（请保留为验收披露，不单独否定交付）

1. Node 实际版本 `v22.23.4`（非精确 `22.22.2`；本机未预装、官方下载超时），pnpm `9.12.0`；`pnpm install` 被沙箱拦截，`node_modules` 以本地硬链接镜像准备；四份依赖清单哈希未变。
2. 默认 Turbopack `pnpm build` 因沙箱拦截 `wmic.exe` 失败（基线同样失败），验收使用 `next build --webpack`，`package.json` 未改。
3. AC-20：响应式截图通过 CDP 设备仿真完成；键盘操作仅静态语义/焦点检查，未引入 Playwright/Testing Library 自动化逐键验证；loading 状态未单独截图。
4. `DatabaseTest`/`MigrationTest`/Docker 集成测试需真实数据库授权，未执行。
5. `SHA256SUMS.txt` 曾于 `4f5d3ca6` 按混合 CRLF 工作区计算；复核包准备时发现并在 `5f2e4fd` 按提交树 canonical LF 内容重新生成（仅此文件 13 行变化，代码无变化）。当前固定目标为 `5f2e4fd`。

## 5. 请 Reviewer 输出的结论

请按以下格式给出结论与 findings（每条含严重级别、位置、复现/证据、建议）：

```text
REVIEW_TARGET: 5f2e4fd9482e5052c72bd66d7af131db246a2246
REVIEW_DECISION: PASS | PASS_WITH_DISCLOSURE | CHANGES_REQUIRED
FOCUS_1_PROVIDER_ISOLATION: ...
FOCUS_2_PUBLICATION_POLICY: ...
FOCUS_3_YII2_ISOLATION: ...
FOCUS_4_ERROR_CACHE_SEMANTICS: ...
FOCUS_5_EVIDENCE_TRACEABILITY: ...
FINDINGS: ...
```

复核期间请保持只读；不修改实现分支、不 push、不合并 `main`、不启用真实 Ds Bit/凭证/数据库/外部服务。
