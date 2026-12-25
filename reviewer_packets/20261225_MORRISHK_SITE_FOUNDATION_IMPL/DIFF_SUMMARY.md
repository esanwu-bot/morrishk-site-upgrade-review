# 交付差异摘要（WO-MORRISHK-SITE-FOUNDATION-01）

- 审核目标 commit：`12f1085821125a3d1e3d65168be04bc1f2ab106d`
- 目标 tree：`68d0bae13637e360974dafdab23108edae07aa6d`
- 父提交（上一轮复核目标）：`5f2e4fd9482e5052c72bd66d7af131db246a2246`
- 固定基线：`ca9a5615fe24c5882eae6e8286b0073e8afe4524`
- 实施分支：`feat/20261225-morrishk-site-foundation-01`
- 本轮性质：针对独立复核 `CHANGES_REQUIRED`（目标 `5f2e4fd…`）的 **F-01 / F-02 / F-03** 三项 P1 做定向修正与定向测试；不重设计架构、不扩大授权范围、不改写既有提交历史。

## 1. 提交链（基线..目标）

```text
12f1085 fix(api): address review F-01/F-02/F-03 (MPN fail-closed, true single-flight, inquiry idempotency)
5f2e4fd docs(morrishk-site): normalize SHA256SUMS to canonical committed tree content
4f5d3ca feat(morrishk-site): implement synthetic mock foundation API and frontend integration
```

## 2. 本轮修正差异（5f2e4fd..12f1085）

```text
 config/api.php                                     |   7 +-
 controllers/api/v1/InquiryController.php           |  13 +-
 .../ACCEPTANCE_REPORT.md                           |  45 ++-
 .../DATA_DICTIONARY.md                             |  22 +-
 .../WO-MORRISHK-SITE-FOUNDATION-01/RUNBOOK.md      |  19 +-
 .../WO-MORRISHK-SITE-FOUNDATION-01/SHA256SUMS.txt  |  54 +--
 .../SYNTHETIC_PUBLICATION_POLICY.md                |  19 +-
 .../evidence/codecept-mockapi.log                  |  58 +++
 .../evidence/e2e-dsbit-verify.log                  |   3 +-
 .../evidence/e2e-real-verify.log                   |   7 +-
 .../evidence/e2e-timeout-verify.log                |   3 +-
 service/products/ArrayInquiryStore.php             |  25 ++
 service/products/ArrayProductCache.php             |  17 +-
 service/products/CacheInquiryStore.php             |  34 ++
 service/products/FileProductCache.php              |  15 +-
 service/products/InquiryConflictException.php      |  23 ++
 service/products/InquiryStore.php                  |  16 +
 service/products/MockInquiryService.php            | 106 ++++-
 service/products/NullProductCache.php              |   7 +-
 service/products/ProductCache.php                  |  12 +-
 service/products/ProductMapper.php                 |  16 +-
 service/products/ProductServiceFactory.php         |   4 +-
 service/products/ProductViewService.php            | 303 +++++++++------
 service/products/ProviderErrorMapper.php           |  10 +
 tests/mockapi/CacheAndLogSecurityTest.php          |  19 +-
 tests/mockapi/HttpApiContractTest.php              | 105 ++++-
 tests/mockapi/InquiryIdempotencyTest.php           | 182 +++++++++
 tests/mockapi/MappingAndPublicationTest.php        | 159 +++++++-
 tests/mockapi/ProviderSafetyAndBudgetTest.php      |   4 +-
 tests/mockapi/SingleFlightAndLockTest.php          | 427 +++++++++++++++++++++
 tests/mockapi/support/singleflight_leader.php      |  61 +++
 tools/e2e-verify.php                               |  71 ++++
 32 files changed, 1624 insertions(+), 242 deletions(-)
```

关键变化：
- **F-01**：`service/products/ProductMapper.php`（可选注入 `ProductLocator`；映射阶段校验身份 MPN 与展示 MPN 归一化后非空且相等，否则 `ProviderProtocolException`）；`service/products/ProjectionBackedProductRepository.php` 既有 `catch (ProviderProtocolException)` 以 `protocol` 类别拒绝并跳过；`tests/mockapi/MappingAndPublicationTest.php` 新增 3 个定向测试。
- **F-02**：`service/products/ProductCache.php`、`ArrayProductCache.php`、`FileProductCache.php`、`NullProductCache.php`（owner-token 锁：`acquireRefreshLock(): ?string` / `releaseRefreshLock(key, token)` compare-and-delete）；`service/products/ProductViewService.php`（`refreshSingleFlight`，仅持锁者调用仓储并写缓存，未持锁者轮询缓存不调用仓储，默认 5000ms 超时 fail-closed，leader 失败后接管；`search`/`detail`/`home` 统一接入；测试可注入等待超时/间隔）；新增 `tests/mockapi/SingleFlightAndLockTest.php`（8 个测试，含跨进程阻塞 leader）与 `tests/mockapi/support/singleflight_leader.php`。
- **F-03**：新增 `service/products/InquiryStore.php`、`ArrayInquiryStore.php`、`CacheInquiryStore.php`、`InquiryConflictException.php`；重写 `service/products/MockInquiryService.php`（同 key 24h 重放返回首次结果 + `replayed=true`；业务指纹 `lower(trim(email))` + 排序去重大写 MPN 集合 10 分钟窗口冲突；窗口过期后新建；`lead_no` 由指纹+key+提交时刻确定性派生，不使用随机数）；`controllers/api/v1/InquiryController.php`（首次 201 / 重放 200 / 冲突 409 `40901` + `data.lead_no`/`created_at`）；`service/products/ProviderErrorMapper.php`（409/40901/`duplicate_fingerprint`）；`config/api.php`、`service/products/ProductServiceFactory.php`（注入 `CacheInquiryStore`）；新增 `tests/mockapi/InquiryIdempotencyTest.php`（5 个测试）并更新 `tests/mockapi/HttpApiContractTest.php` 询盘 HTTP 契约测试。
- 工具与文档：`tools/e2e-verify.php` 增加询盘 201/200/409/新建 201 与 timeout/dsbit 下 SYN-013 断言；更新 `ACCEPTANCE_REPORT.md`、`DATA_DICTIONARY.md`、`RUNBOOK.md`、`SYNTHETIC_PUBLICATION_POLICY.md`、`SHA256SUMS.txt`（112 项）与证据日志（新增 `codecept-mockapi.log`，更新 3 份 E2E 日志）。

## 3. 变更统计（基线..目标）

```text
 113 files changed, 7206 insertions(+), 108 deletions(-)
```

## 4. 文件清单（状态 / 路径，基线..目标）

```text
A	components/api/ApiContext.php
A	components/api/ApiErrorHandler.php
A	components/api/ApiLogger.php
A	config/api-test.php
A	config/api.php
A	controllers/api/v1/BaseApiController.php
A	controllers/api/v1/HealthController.php
A	controllers/api/v1/HomeController.php
A	controllers/api/v1/InquiryController.php
A	controllers/api/v1/ModelController.php
A	controllers/api/v1/SearchController.php
A	docs/implementation/WO-MORRISHK-SITE-FOUNDATION-01/ACCEPTANCE_REPORT.md
A	docs/implementation/WO-MORRISHK-SITE-FOUNDATION-01/BASELINE_AND_DEPENDENCIES.md
A	docs/implementation/WO-MORRISHK-SITE-FOUNDATION-01/DATA_DICTIONARY.md
A	docs/implementation/WO-MORRISHK-SITE-FOUNDATION-01/OWNER_AUTHORIZATION_AND_REVIEW.md
A	docs/implementation/WO-MORRISHK-SITE-FOUNDATION-01/RUNBOOK.md
A	docs/implementation/WO-MORRISHK-SITE-FOUNDATION-01/SHA256SUMS.txt
A	docs/implementation/WO-MORRISHK-SITE-FOUNDATION-01/SYNTHETIC_PUBLICATION_POLICY.md
A	docs/implementation/WO-MORRISHK-SITE-FOUNDATION-01/evidence/codecept-mockapi.log
A	docs/implementation/WO-MORRISHK-SITE-FOUNDATION-01/evidence/e2e-dsbit-verify.log
A	docs/implementation/WO-MORRISHK-SITE-FOUNDATION-01/evidence/e2e-mock-verify.log
A	docs/implementation/WO-MORRISHK-SITE-FOUNDATION-01/evidence/e2e-real-verify.log
A	docs/implementation/WO-MORRISHK-SITE-FOUNDATION-01/evidence/e2e-timeout-verify.log
A	docs/implementation/WO-MORRISHK-SITE-FOUNDATION-01/evidence/frontend-next-build-webpack.log
A	docs/implementation/WO-MORRISHK-SITE-FOUNDATION-01/evidence/screenshots/detail-1280.png
A	docs/implementation/WO-MORRISHK-SITE-FOUNDATION-01/evidence/screenshots/detail-360.png
A	docs/implementation/WO-MORRISHK-SITE-FOUNDATION-01/evidence/screenshots/detail-768.png
A	docs/implementation/WO-MORRISHK-SITE-FOUNDATION-01/evidence/screenshots/home-1280.png
A	docs/implementation/WO-MORRISHK-SITE-FOUNDATION-01/evidence/screenshots/home-360.png
A	docs/implementation/WO-MORRISHK-SITE-FOUNDATION-01/evidence/screenshots/home-768.png
A	docs/implementation/WO-MORRISHK-SITE-FOUNDATION-01/evidence/screenshots/products-1280.png
A	docs/implementation/WO-MORRISHK-SITE-FOUNDATION-01/evidence/screenshots/products-360.png
A	docs/implementation/WO-MORRISHK-SITE-FOUNDATION-01/evidence/screenshots/products-768.png
A	docs/implementation/WO-MORRISHK-SITE-FOUNDATION-01/evidence/screenshots/search-empty-1280.png
A	docs/implementation/WO-MORRISHK-SITE-FOUNDATION-01/evidence/screenshots/search-empty-360.png
A	docs/implementation/WO-MORRISHK-SITE-FOUNDATION-01/evidence/screenshots/search-empty-768.png
M	docs/phase1/03-api-contract.yaml
M	frontend/.env.example
A	frontend/public/mock/parts/synth-ic.svg
M	frontend/src/app/[locale]/categories/[slug]/page.tsx
M	frontend/src/app/[locale]/page.tsx
A	frontend/src/app/[locale]/products/(catalog)/loading.tsx
R089	frontend/src/app/[locale]/products/page.tsx	frontend/src/app/[locale]/products/(catalog)/page.tsx
M	frontend/src/app/[locale]/products/[mpn]/page.tsx
M	frontend/src/app/[locale]/search/page.tsx
A	frontend/src/app/sitemap.test.ts
M	frontend/src/app/sitemap.ts
A	frontend/src/components/ui/SyntheticDataNotice.test.tsx
A	frontend/src/components/ui/SyntheticDataNotice.tsx
A	frontend/src/lib/api/client.test.ts
M	frontend/src/lib/api/client.ts
M	frontend/src/lib/api/schema.d.ts
M	frontend/src/lib/api/types.ts
M	frontend/src/messages/de.json
M	frontend/src/messages/en.json
M	frontend/src/messages/es.json
M	frontend/src/messages/id.json
M	frontend/src/messages/ja.json
M	frontend/src/middleware.ts
A	service/dsbit/DisabledDsBitProductProvider.php
A	service/dsbit/DsBitProductProvider.php
A	service/products/ArrayInquiryStore.php
A	service/products/ArrayProductCache.php
A	service/products/CacheInquiryStore.php
A	service/products/DsBitIdentitySnapshot.php
A	service/products/FileProductCache.php
A	service/products/IdentityAdmissibilityPolicy.php
A	service/products/IdentityRejectedException.php
A	service/products/InMemoryProductProjectionStore.php
A	service/products/InquiryConflictException.php
A	service/products/InquiryStore.php
A	service/products/MockFixtures.php
A	service/products/MockInquiryService.php
A	service/products/MockProductViewRepository.php
A	service/products/MorrishkDisplayData.php
A	service/products/NullProductCache.php
A	service/products/ProductCache.php
A	service/products/ProductLocator.php
A	service/products/ProductMapper.php
A	service/products/ProductProjectionStore.php
A	service/products/ProductServiceFactory.php
A	service/products/ProductView.php
A	service/products/ProductViewRepository.php
A	service/products/ProductViewService.php
A	service/products/ProjectionBackedProductRepository.php
A	service/products/ProviderAuthException.php
A	service/products/ProviderCallBudget.php
A	service/products/ProviderConfigException.php
A	service/products/ProviderErrorMapper.php
A	service/products/ProviderException.php
A	service/products/ProviderForbiddenException.php
A	service/products/ProviderProtocolException.php
A	service/products/ProviderTimeoutException.php
A	service/products/SyntheticPublicationPolicy.php
A	tests/fake/FakeDsBitProductProvider.php
A	tests/fake/FakeProductViewRepository.php
A	tests/mockapi.suite.yml
A	tests/mockapi/ApiHttpTestCase.php
A	tests/mockapi/CacheAndLogSecurityTest.php
A	tests/mockapi/HttpApiContractTest.php
A	tests/mockapi/InquiryIdempotencyTest.php
A	tests/mockapi/MappingAndPublicationTest.php
A	tests/mockapi/ProviderSafetyAndBudgetTest.php
A	tests/mockapi/RepositoryContractTest.php
A	tests/mockapi/SingleFlightAndLockTest.php
A	tests/mockapi/StaticBoundaryScanTest.php
A	tests/mockapi/TestApiErrorHandler.php
A	tests/mockapi/_bootstrap.php
A	tests/mockapi/support/singleflight_leader.php
A	tools/e2e-verify.php
A	web/api/.htaccess
A	web/api/index.php
A	web/api/router.php
```

## 5. 目标提交内 SHA256SUMS 核验（审核工作目录 / 独立 bundle 克隆，canonical LF）

```text
HEAD=12f1085821125a3d1e3d65168be04bc1f2ab106d
TREE=68d0bae13637e360974dafdab23108edae07aa6d
status_lines=0
checked_files=112
mismatches=0
```

## 6. 审核包内 bundle 验证（执行方独立克隆）

```text
git bundle verify morrishk-site-foundation-01-12f1085-full.bundle
# is okay; contains ref 12f1085821125a3d1e3d65168be04bc1f2ab106d refs/heads/feat/20261225-morrishk-site-foundation-01
# records a complete history
git clone -b feat/20261225-morrishk-site-foundation-01 <bundle> /tmp/review-clone-12f1085
# HEAD=12f1085821125a3d1e3d65168be04bc1f2ab106d
# TREE=68d0bae13637e360974dafdab23108edae07aa6d
# git cat-file -t ca9a5615fe24c5882eae6e8286b0073e8afe4524 => commit
# sha256sum -c docs/implementation/WO-MORRISHK-SITE-FOUNDATION-01/SHA256SUMS.txt => 112/112 OK
# git status --short => 0 lines
```
