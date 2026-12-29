# WO-MORRISHK-ADMIN-01 Stage 1 源码提交元数据

- 源码仓库：`E:\workspace\独立站\morrishk-site-foundation-wt`
- 分支：`feat/20261229-wo-morrishk-admin-01-stage1`
- 固定提交：`5631c958bcb8467c4ccdeb7e4db99d76f7f446f5`
- 父提交：`fd25ab5811f9111c24cfd9f7309bcb171f68dbf9`
- 提交主题：feat(admin): stage1 admin auth api and independent vite spa
- 提交位置：仅本地提交；未推送源码仓库、未合并、未部署。

## 文件变更统计

| 状态 | 文件 | 新增行 | 删除行 |
| --- | --- | ---: | ---: |
| M | `.gitignore` | 6 | 1 |
| A | `admin/.env.example` | 10 | 0 |
| A | `admin/index.html` | 13 | 0 |
| A | `admin/package.json` | 31 | 0 |
| A | `admin/pnpm-lock.yaml` | 2173 | 0 |
| A | `admin/src/App.tsx` | 19 | 0 |
| A | `admin/src/api/client.test.ts` | 115 | 0 |
| A | `admin/src/api/client.ts` | 197 | 0 |
| A | `admin/src/auth/AuthContext.tsx` | 75 | 0 |
| A | `admin/src/auth/ProtectedRoute.tsx` | 22 | 0 |
| A | `admin/src/layouts/AdminLayout.tsx` | 87 | 0 |
| A | `admin/src/main.tsx` | 36 | 0 |
| A | `admin/src/pages/DashboardPage.tsx` | 64 | 0 |
| A | `admin/src/pages/LoginPage.tsx` | 135 | 0 |
| A | `admin/src/styles.css` | 204 | 0 |
| A | `admin/src/test/setup.ts` | 17 | 0 |
| A | `admin/tsconfig.json` | 21 | 0 |
| A | `admin/vite.config.ts` | 47 | 0 |
| A | `components/admin/AdminAccess.php` | 88 | 0 |
| A | `components/admin/AdminApiContext.php` | 38 | 0 |
| A | `components/admin/AdminApiErrorHandler.php` | 86 | 0 |
| A | `components/admin/AdminApiException.php` | 24 | 0 |
| A | `components/admin/AdminCsrf.php` | 70 | 0 |
| A | `config/admin-api.php` | 138 | 0 |
| A | `config/admin-db.php` | 22 | 0 |
| A | `controllers/admin/AdminApiController.php` | 139 | 0 |
| A | `controllers/admin/AdminAuthController.php` | 99 | 0 |
| A | `controllers/admin/HealthController.php` | 21 | 0 |
| A | `tests/admin-api/stage1_integration.php` | 439 | 0 |
| A | `tools/admin-api/admin-api.env.example` | 24 | 0 |
| A | `tools/admin-api/setup-test-db.php` | 122 | 0 |
| A | `tools/admin-api/start-stage1.ps1` | 139 | 0 |
| A | `web/admin-api/index.php` | 17 | 0 |
| A | `web/admin-api/router.php` | 32 | 0 |

## 源码提交外本地快照

- `LOCAL_UNTRACKED_start_all.ps1` 是本地未跟踪脚本快照，未包含在固定提交 `5631c958bcb8467c4ccdeb7e4db99d76f7f446f5` 中。
- 该快照 SHA-256：`886fda08dde42d2b903381e773c791fe3b91a1dbed75d28e1e731e0b5dd59c5e`
- STAGE1_SOURCE_COMMIT.patch SHA-256：`fc67f8ed94ca4822285d4e24d2c33c71e6ded566a8a8e5c5ac63da3d48f2b6c2`
- 快照用途：供 Reviewer 查看已追加的独立管理 API（8081）与独立管理后台（5174）启停逻辑；不作为源码提交范围的一部分。
