# WO03-S0-06 — D-15 Morrishk 前台分支基线只读比较

| 字段 | 内容 |
|---|---|
| 文档编号 | `WO03-S0-06-D15-BRANCH-BASELINE-COMPARISON.md` |
| 执行工单 | `WO-MORRISHK-DSBIT-WO03-S0`（只读技术盘点） |
| 授权状态 | `OWNER_AUTHORIZED_LIMITED_SCOPE`（仅只读比较；D-15 保持 `OWNER_DECISION_REQUIRED`） |
| 判断基准 | Business API v1 R03 @ `e84940b0b5b98c395b1302c3e30cc76e0cfc9c39` |
| 检查日期 | 2026-12-30（Asia/Shanghai） |
| 限制遵守 | 仅 `git status/log/rev-parse/diff` 只读操作；未切换分支、未 checkout/merge/rebase/cherry-pick、未修改或清理工作区、未创建 Worktree |

## 1. 两个候选基线的提交信息

| 项目 | foundation-wt | rev1 |
|---|---|---|
| 工作目录 | `E:\workspace\独立站\morrishk-site-foundation-wt` | `E:\workspace\.scratch\morrishk-site-wo-product-query-rev1` |
| 当前分支 | `feat/20261229-wo-morrishk-admin-02-stage2c-product-write` | `feat/wo-web-product-query-local-01-rev1` |
| HEAD | `058d4c3111a7a7820ddec56d02197d5f1cdfab78` | `0146cee49adb88cf6cff203b5e8629358ea079a5` |
| 共同祖先 | `fd25ab5811f9111c24cfd9f7309bcb171f68dbf9` | 同左 |
| 分叉后提交数 | 5 个提交 | 2 个提交 |
| 工作区状态 | 有既有未提交修改/未跟踪项（未触碰）：`M admin/src/pages/LoginPage.tsx`、`M tools/admin-api/setup-test-db.php`、`?? $c[`、`?? docs/implementation/WO-MORRISHK-ADMIN-02/`、`?? start_all.ps1`、`?? tests/admin-api/stage1_hardening.php`、`?? tests/admin-ui/` | clean（`git status --porcelain` 无输出） |
| 分叉后差异（相对 fd25ab5） | 88 文件，+14891/-1 | 49 文件，+5155/-6 |
| 两分支差异文件路径重叠 | **0 个文件重叠**（无直接同文件冲突，但存在语义/依赖整合需求） | 同左 |

### 分叉后提交日志摘要

foundation（fd25ab5 之后，由旧到新）：
- `12d82c7` feat(admin): stage2c readiness persistence audit recovery concurrency harness
- `19d9b86` fix(readiness): coordinate product writes and audit recovery (R4 F-R01)
- `e37fd99` feat(admin): Stage 2-C product edit write API and create/edit SPA
- `ab7acbc` WO-MORRISHK-ADMIN-02 Stage 2-C R5: finalize product create and R4 audit integration
- `058d4c3` feat(admin-ui): enable Stage 2-C product write UI

rev1（fd25ab5 之后，由旧到新）：
- `3283f66` feat(api,web): local synthetic product query closed loop (WO-WEB-PRODUCT-QUERY-LOCAL-01)
- `0146cee` fix(web,test): rollback finder cursor stack on page failure and align E2E sample URLs (WO-WEB-PRODUCT-QUERY-LOCAL-01 R1)

## 2. 文件差异清单（按目录/模块）

### 2.1 foundation 独有增量（88 文件）

| 目录/文件组 | 文件数 | 主要内容 |
|---|---:|---|
| `admin/` | 26 | Morrishk 管理后台 SPA 页面/组件/API 封装；Stage 2-C 产品写 UI |
| `components/` | 26 | 独立管理 BFF 的错误处理、审计日志、CSRF、产品读取/写入/修订/就绪协调 |
| `tests/` | 17 | Admin API 集成/并发/权限/故障恢复测试与 worker |
| `tools/` | 10 | Admin 测试数据库初始化、fixture、启动脚本、审计恢复/检查工具、环境模板 |
| `controllers/` | 4 | `controllers/admin/{AdminApiController,AdminAuthController,HealthController,ProductController}.php` |
| `config/` | 2 | `config/admin-api.php`、`config/admin-db.php` |
| `web/` | 2 | `web/admin-api/index.php`、`web/admin-api/router.php` |
| `.gitignore` | 1 | 忽略项调整 |

说明：foundation 的 `Admin BFF` 是 Morrishk 本地管理后台（Session/CSRF，读写本地 MySQL），不包含 Ds Bit OAuth Client 或 Ds Bit API 调用。

### 2.2 rev1 独有增量（49 文件）

| 目录/文件组 | 文件数 | 主要内容 |
|---|---:|---|
| `docs/` | 24 | `WO-WEB-PRODUCT-QUERY-LOCAL-01` 实现报告、本地 API 合同、启动指南、R1 修订记录、两轮测试证据（含 api samples、Codeception、Vitest、tsc、E2E 输出） |
| `frontend/` | 15 | `product-finder` 页面/Server Actions/组件/测试；`lib/api/client.ts` 新增本地产品查询函数；`types.ts`；六语言 messages |
| `service/` | 6 | `service/products/query/{ProductQueryProvider,MockProductQueryProvider,MockProductQueryFixtures,ProductQueryService,ProductQueryMapper,ProductQueryValidationException}.php` |
| `config/` | 1 | `config/api.php` 新增 2 条本地查询路由与 `productQueryProvider`/`productQueryService` DI |
| `controllers/` | 1 | `controllers/api/v1/ProductQueryController.php` |
| `tests/` | 1 | `tests/mockapi/LocalProductQueryTest.php` |
| `tools/` | 1 | `tools/e2e-local-product-query.php` |

### 2.3 未改动但共同继承的关键能力

- Foundation/rev1 共同祖先 `fd25ab5` 已包含原始公开 `/api/v1` 联合（`/health`、`/home`、`/search`、`/models/{mpn}`、`/inquiries`）、`ProductViewService`（60s FileCache 单飞、无 stale-if-error）、`ProductServiceFactory` fail-closed、`DisabledDsBitProductProvider`、`ProviderErrorMapper`（统一 503/50301）。
- 两分支都未实现真实 Ds Bit Provider、OAuth Client Credentials、API-01～04、Mode R 真实链路或 Admin BFF 历史版本调用。

## 3. 与 R03、现有 Provider 和前台功能的兼容性分析

| 维度 | foundation @ 058d4c3 | rev1 @ 0146cee | 兼容性判断 |
|---|---|---|---|
| R03 `product_business_key` 格式（`prd_`+26 Crockford） | 无产品业务键路径；仅 MPN 查询；未引入冲突格式 | 显式 `pbk1_[0-9a-f]{64}` 校验与 fixtures；`ProductQueryService::PBK_PATTERN`、`ProductQueryMapper::assertPublicRow` | **foundation 中性/可扩展；rev1 与 R03 D-02 明确冲突，不可直接作为 R03 实现** |
| R03 字段白名单（C-01/F-01/F-02） | 现有公开 API 为 Mock 展示字段，无 Ds Bit API-01～04 白名单 | 额外暴露 `brand_key`、`summary`、`attributes`、`identity_state`、`documents.ref/version/label/type` 等本地 DTO | rev1 需要 DTO 重映射并剔除本地字段；foundation 后续新增 v1 DTO 更容易隔离 |
| 现有 Provider 端口（v4 单文档） | `DsBitProductProvider::readByDocumentId` + `DisabledDsBitProductProvider`；非 mock fail-closed | 未改 `service/dsbit`，新增平行的 `query/ProductQueryProvider`（仅 Mock，强制 mock-only） | 二者都缺 R03 Provider；rev1 的 `ProductQueryProvider` 是另一套独立端口，后续需统一/重设计，不能直接充当 R03 Provider |
| Provider 配置/开关 | `PRODUCT_DATA_PROVIDER` 默认 mock、`DSBIT_PRODUCT_READ_ENABLED` 默认关闭，非 mock fail-closed | 继承相同开关；`ProductQueryController` 调 `assertMockProviderOnly()`，非 mock/开关 true 抛 `ProviderConfigException` | 两分支安全默认一致；rev1 本地查询额外强制 mock-only |
| 前台现有功能（搜索/型号详情） | 保留 `/search`、`/models/{mpn}` 页面与 `client.ts` 既有端点；新增 Admin SPA | 在保留旧 5 条 BFF 路由/旧前端的基础上新增 `/[locale]/product-finder` 与两个新 API；`client.ts` 增量修改 | rev1 明确声明不破坏旧路由且 R1 修复 finder 分页异常；无直接文件重叠，但 `client.ts`/messages 等未来与 admin UI 需联合验证 |
| 文档与版本展示 | 无 Ds Bit 文档/版本模型展示 | 详情仅有合成 `documents[].ref/version/label/type`，无 `version_id/version_state/is_archived` | 两分支均不满足 R03 API-03/04 展示 |
| Admin BFF | 完整 Stage 1/2B/2C 本地 Admin API + SPA（26+ 文件与测试） | **无**（分叉早于 Admin 实施） | rev1 若作为唯一基线会丢失已完成的 Admin 产品写/审计/权限能力；foundation 是当前较完整的运营线 |
| 工作区可交付状态 | 88 文件提交干净，但工作区有既有未提交/未跟踪项；不能假设可直接合并 | clean；带完整本地 Mock 测试证据 | foundation 需先由 Owner 决定既有脏项处置；rev1 可作为查找器参考/特性移植来源 |

## 4. 推荐基线与风险

### 推荐基线（供 Owner 决策，不自动生效）

**推荐以 foundation @ `058d4c3111a7a7820ddec56d02197d5f1cdfab78` 作为后续 Morrishk 前台/BFF 集成的规范基线；rev1 @ `0146cee49adb88cf6cff203b5e8629358ea079a5` 作为只读参考特性分支，不作为 R03 基线直接采用。**

理由：
1. foundation 包含已实施的 Morrishk Admin Stage 1/2B/2C 与就绪/审计/并发测试资产，是更完整的运营基线；rev1 不含这些 88 文件增量。
2. foundation 未引入与 R03 冲突的 `pbk1_...` 产品键格式或旧本地 DTO；rev1 的 `pbk1_` 与 `summary/brand_key/attributes` 等需要系统性改造。
3. foundation 的 Provider 边界保持严格的 v4 fail-closed 安全默认，后续可在 S4 授权下新增独立 R03 客户端/提供者，不影响既有公开 API。
4. rev1 的 `product-finder` 可作为 UX/本地 Mock 测试参考，在 D-15 决定和 S4 独立源码授权后再评估移植，不宜把其旧合同作为基线。

### 风险与未决项

| 编号 | 风险 | 说明 |
|---|---|---|
| D15-R1 | foundation 工作区既有脏项 | `LoginPage.tsx`、`setup-test-db.php` 修改及未跟踪测试/文档/脚本等属于既有工作，S0 未触碰；后续选择 foundation 前必须由 Owner 决定提交/忽略/清理策略，不能默认带入交付 |
| D15-R2 | 功能整合成本 | 两分支路径零重叠但共享 `config/api.php`、`client.ts`、messages 等演进区域；后续移植 rev1 查找器需合同改造（PBK/字段/错误/缓存）并联合回归 |
| D15-R3 | rev1 旧合同污染 | 任何直接采用 rev1 为基线的方案都必须先移除/改造 `pbk1_` 校验、旧 DTO 字段和本地文档参考语义，否则与 R03 冻结键规则冲突 |
| D15-R4 | 测试证据均为历史 Mock | rev1 测试是本地 Mock/Synthetic；foundation Admin 测试不验证 Ds Bit 集成；不能把历史测试当成 R03 验收通过 |
| D15-R5 | 共享代码回归 | 无论选哪一基线，旧 `/search`、`/models/{mpn}` 与 Admin API 都需在后续 S4/S5 回归，不能用新增功能破坏既有能力 |

## 5. 结论

两分支自 `fd25ab5811f9111c24cfd9f7309bcb171f68dbf9` 分叉：foundation 独有 88 文件（+14891/-1，Admin Stage 1/2B/2C），rev1 独有 49 文件（+5155/-6，本地合成产品查找器）。路径零重叠但语义与合同存在关键冲突（rev1 使用 `pbk1` 旧键，R03 冻结 `prd_` Crockford 键）。本报告仅推荐 foundation 作为规范基线、rev1 作为参考；**D-15 仍为 `OWNER_DECISION_REQUIRED`，未选择、未合并、未切换、未修改任何分支或代码。**
