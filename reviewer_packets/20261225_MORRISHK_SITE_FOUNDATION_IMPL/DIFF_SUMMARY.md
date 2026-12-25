# 交付差异摘要（WO-MORRISHK-SITE-FOUNDATION-01）

- 审核目标 commit：`5f2e4fd9482e5052c72bd66d7af131db246a2246`
- 目标 tree：`41694d1a2b6c487982ef12b0acff4968fb787cc6`
- 父提交（实现提交）：`4f5d3ca6a96298e6804b319d211b4724b41667ba`
- 固定基线：`ca9a5615fe24c5882eae6e8286b0073e8afe4524`
- 实施分支：`feat/20261225-morrishk-site-foundation-01`

## 1. 提交链（基线..目标）

```text
5f2e4fd docs(morrishk-site): normalize SHA256SUMS to canonical committed tree content
4f5d3ca feat(morrishk-site): implement synthetic mock foundation API and frontend integration
```

## 2. 变更统计（基线..目标）

```text
 service/products/ProviderProtocolException.php     |  11 +
 service/products/ProviderTimeoutException.php      |  11 +
 service/products/SyntheticPublicationPolicy.php    |  44 +++
 tests/fake/FakeDsBitProductProvider.php            |  62 +++++
 tests/fake/FakeProductViewRepository.php           |  37 +++
 tests/mockapi.suite.yml                            |  12 +
 tests/mockapi/ApiHttpTestCase.php                  | 108 ++++++++
 tests/mockapi/CacheAndLogSecurityTest.php          | 150 +++++++++++
 tests/mockapi/HttpApiContractTest.php              | 251 +++++++++++++++++
 tests/mockapi/MappingAndPublicationTest.php        | 213 +++++++++++++++
 tests/mockapi/ProviderSafetyAndBudgetTest.php      | 162 +++++++++++
 tests/mockapi/RepositoryContractTest.php           |  88 ++++++
 tests/mockapi/StaticBoundaryScanTest.php           | 130 +++++++++
 tests/mockapi/TestApiErrorHandler.php              |  22 ++
 tests/mockapi/_bootstrap.php                       |   9 +
 tools/e2e-verify.php                               | 177 ++++++++++++
 web/api/.htaccess                                  |   7 +
 web/api/index.php                                  |  17 ++
 web/api/router.php                                 |  27 ++
 105 files changed, 5824 insertions(+), 108 deletions(-)
```

## 3. 文件清单（状态 / 路径）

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
A	service/products/ArrayProductCache.php
A	service/products/DsBitIdentitySnapshot.php
A	service/products/FileProductCache.php
A	service/products/IdentityAdmissibilityPolicy.php
A	service/products/IdentityRejectedException.php
A	service/products/InMemoryProductProjectionStore.php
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
A	tests/mockapi/MappingAndPublicationTest.php
A	tests/mockapi/ProviderSafetyAndBudgetTest.php
A	tests/mockapi/RepositoryContractTest.php
A	tests/mockapi/StaticBoundaryScanTest.php
A	tests/mockapi/TestApiErrorHandler.php
A	tests/mockapi/_bootstrap.php
A	tools/e2e-verify.php
A	web/api/.htaccess
A	web/api/index.php
A	web/api/router.php
```

## 4. 目标提交内 SHA256SUMS 核验（审核工作目录，canonical LF）

```text
HEAD=5f2e4fd9482e5052c72bd66d7af131db246a2246
status_lines=0
web/api/.htaccess: OK
web/api/index.php: OK
web/api/router.php: OK
checked_files=104
```
