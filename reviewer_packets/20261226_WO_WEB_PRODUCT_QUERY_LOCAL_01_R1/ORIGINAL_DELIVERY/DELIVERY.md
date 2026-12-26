# WO-WEB-PRODUCT-QUERY-LOCAL-01 本地交付说明（DELIVERY）

- 交付时间：2026-12-26
- 交付方式：**仅本地交付**（遵循 Owner Q9 裁定：未推送 Codeup、GitHub 或任何远程分支；未修改审核仓库；未启动 WP-03）

## 1. Git 提交信息

| 项 | 值 |
|---|---|
| 仓库（Yii2 + Next.js 单体仓 `morrishk-site`） | `E:\workspace\独立站\morrishk-site`（公共 Git 目录） |
| 本地实施 worktree | `E:\workspace\.scratch\morrishk-site-wo-product-query` |
| 本地分支 | `feat/wo-web-product-query-local-01`（无 upstream，未推送任何远程） |
| 基线 commit（Owner Q2 指定） | `fd25ab5811f9111c24cfd9f7309bcb171f68dbf9` |
| 交付 commit SHA | **`3283f66fb3658906805e063758fecf248f0cf98b`** |
| commit tree SHA | `1b965ba48a3458c752432700c40eef2d0eaf1a5c` |
| 父 commit | `fd25ab5811f9111c24cfd9f7309bcb171f68dbf9`（仅 1 个提交，基于基线直接叠加） |
| 变更规模 | 39 个文件，`+4706 / -6`；所有提交 blob 零 CR（纯 LF） |
| 工作区状态 | `git status --porcelain` 为空；`vendor/`、`node_modules`、`.next` 均被 `.gitignore` 忽略 |

## 2. 交付物清单与 SHA-256

以本目录下 `SHA256SUMS.txt` 为准（可用 `sha256sum -c SHA256SUMS.txt` 校验）：

- `wo-web-product-query-local-01.bundle`：Git 增量 bundle（含 ref `refs/heads/feat/wo-web-product-query-local-01` → `3283f66`）。**前置依赖**：审阅方本地须已有 `fd25ab5811f9111c24cfd9f7309bcb171f68dbf9`（bundle 体积约 84 KB）。
- `0001-wo-web-product-query-local-01.patch`：`git format-patch -1 --stdout` 输出，可用 `git am` 或 `git apply --index` 应用（保留提交信息与作者元数据）。
- `wo-web-product-query-local-01.diff`：`git diff --binary fd25ab5..HEAD` 输出，供 `git apply` 或审阅 diff 使用。
- `DELIVERY.md`：本说明文件。

> 注：`git apply` 对上述两个补丁仅提示 5 条 `new blank line at EOF` 的 whitespace warning（源自 5 份 i18n JSON 文件末尾空行），非错误，`--check` 与 `--index` 均返回 0。

## 3. Reviewer 独立恢复与核验步骤

```bash
# 方式 A：增量 bundle（在已含 fd25ab5 的本地 morrishk-site 仓库执行）
git bundle verify wo-web-product-query-local-01.bundle
git fetch wo-web-product-query-local-01.bundle \
  refs/heads/feat/wo-web-product-query-local-01:refs/heads/review/wo-web-product-query-local-01
git checkout review/wo-web-product-query-local-01
# 预期 HEAD = 3283f66fb3658906805e063758fecf248f0cf98b
# 预期 tree = 1b965ba48a3458c752432700c40eef2d0eaf1a5c

# 方式 B：干净基线 checkout 上应用补丁
git checkout -b review/wo-web-product-query-local-01 fd25ab5811f9111c24cfd9f7309bcb171f68dbf9
git apply --check --index 0001-wo-web-product-query-local-01.patch
git apply --index 0001-wo-web-product-query-local-01.patch   # 或 wo-web-product-query-local-01.diff
# git write-tree 预期为 1b965ba48a3458c752432700c40eef2d0eaf1a5c
```

**本方独立恢复实测结果**（在全新 `git init` 空仓库中仅从本地源拉取 `fd25ab5` 模拟 Reviewer 环境）：

- `git bundle verify` 通过，拉取恢复后 `HEAD = 3283f66fb3658906805e063758fecf248f0cf98b`，`tree = 1b965ba48a3458c752432700c40eef2d0eaf1a5c`；
- 干净 `fd25ab5` 检出上 `git apply --check --index` + `apply --index` 应用 `.patch` 与 `.diff` 后，`git write-tree` 均为 `1b965ba48a3458c752432700c40eef2d0eaf1a5c`。

## 4. 测试结果汇总（均为真实执行）

### 4.1 提交后（LF 归一化后）最新离线复跑

| 测试项 | 命令（本机运行环境注意点见启动说明） | 结果 |
|---|---|---|
| 后端默认 mockapi 套件 | `php vendor/codeception/codeception/codecept run mockapi --no-colors` | **OK（69 tests, 1850 assertions）**：基线 57 项原样全过（含 `StaticBoundaryScanTest`、`HttpApiContractTest` 0 修改通过）+ 新增 `LocalProductQueryTest` 12 项 |
| 前端 TS 类型检查 | `node node_modules/typescript/bin/tsc --noEmit`（Node 22.23.4） | **exit 0** |
| 前端默认离线单测 | `node node_modules/vitest/vitest.mjs run`（Node 22.23.4） | **10 个文件 67 passed (67)**（基线 54 + 新增 `client-product-finder.test.ts` 5 + `ProductFinder.test.tsx` 8） |

### 4.2 实时 HTTP 联调（提交前同一代码内容实测通过，原始日志已随提交入库 `docs/work-orders/WO-WEB-PRODUCT-QUERY-LOCAL-01/evidence/`）

- **React UI → 真实 Server Action → 真实 `client.ts` → 回环 TCP HTTP → Yii2 BFF**（`LiveFlow.test.tsx`，不 mock fetch / 不 mock action）：
  按服务端场景分 4 批门控运行，跨批去重 **10 个测试全部执行且 10 passed / 0 failed**（常规批 7 passed / 3 门控 skipped；`LIVE_SCENARIO=timeout` / `forbidden` / `malformed` 三批各 1 passed / 9 skipped）。
- **PHP 端到端验收脚本 `tools/e2e-local-product-query.php`**（在完整保留 `middleware.ts` 的 `next start --webpack`（`API_MODE=real`）+ 4 个独立场景 BFF 实例上）：**23 passed / 0 failed**（覆盖 SSR 200 与预填值、常驻合成徽标、§7.2 九步、E1 未发布/撤回/不存在响应除 `request_id` 外字节一致、公开 scenario 开关拒绝、S-12 分页游标透传）。

详细命令、URL 与结果见提交内：

- `docs/work-orders/WO-WEB-PRODUCT-QUERY-LOCAL-01/IMPLEMENTATION_REPORT.md`
- `docs/work-orders/WO-WEB-PRODUCT-QUERY-LOCAL-01/LOCAL_START_GUIDE.md`
- `docs/work-orders/WO-WEB-PRODUCT-QUERY-LOCAL-01/API_CONTRACT_LOCAL.md`
- `docs/work-orders/WO-WEB-PRODUCT-QUERY-LOCAL-01/evidence/`

## 5. 必须向 Reviewer 披露的事项

1. **基线 307 中间件循环（非本工单引入）**：完整保留基线 `middleware.ts`（与 `fd25ab5` blob 完全一致）时，Next 16.4.6 + next-intl `localePrefix: "as-needed"` 在默认 `en` 无前缀路径（`/product-finder` 以及基线既有 `/search`）下产生 307 自跳转循环（同时返回 `location: /product-finder...` 与 `x-middleware-rewrite: .../en/...`）。非默认语言前缀路由 `/de/product-finder`、`/ja/product-finder`、`/es/product-finder`、`/id/product-finder` 返回 HTTP 200，本次 SSR 与九步联调基于 `/de/product-finder` 完成。`middleware.ts` 与 `next-env.d.ts` 均未改动。
2. **B1 纯询价制与合成数据边界**：所有结果携带 `MOCK / SYNTHETIC` 与 `SYNTHETIC DATA / NOT LIVE DSBIT` 标识；不展示价格、库存、虚构报价；主文档未确认保持 `null`；多文档 `document_ids` 以中性 `ref` 完整保留且顺序不变，内部文档标识与自由 `role` 不出网。
3. **边界未触碰**：
   - WP-A 仍为 `BLOCKED`（P0 1/15，`G-07` 未豁免）；本地 Mock 不解除阻塞，不触及真实上游、Token、Keycloak、数据库、DDL、凭证、`/evidence` 或部署；公开异常切换参数一律拒绝（`40001`）。
   - 已验收 `wp-a-local-provider.zip` 未改动，SHA-256 仍为 `2bca4e4e963a08b78f231d426e11fa7c73c9265b583139476fa1d3b7c3a549bb`。
   - 冻结 Ds Bit Admin worktree（`E:\workspace\.scratch\dsbit-admin-03-dev`）HEAD 仍为 `2b4ae719bfc96aedb02633b51cf39a9570971331`、dirty 0。
   - 审核仓库 worktree HEAD 仍为 `e796ada4342ba860ea397ab679f9d613e4f20912`、dirty 0（未提交、未 push）。
   - **WP-03**（Python 骨架 P2/P3 修正 R1）未授权，未实施。
