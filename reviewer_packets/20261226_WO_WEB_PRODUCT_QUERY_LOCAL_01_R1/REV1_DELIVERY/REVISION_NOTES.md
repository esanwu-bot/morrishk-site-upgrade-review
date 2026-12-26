# WO-WEB-PRODUCT-QUERY-LOCAL-01 修订交付 R1（响应独立 Reviewer 反馈）

- 交付日期：2026-12-26
- 原始交付（原样保留，未改写、未覆盖）：`E:\workspace\.scratch\wo-web-product-query-local-01-delivery`，commit `3283f66fb3658906805e063758fecf248f0cf98b`（父 `fd25ab5811f9111c24cfd9f7309bcb171f68dbf9`，tree `1b965ba48a3458c752432700c40eef2d0eaf1a5c`）。经 `SHA256SUMS.txt` 逐项复算 4 个文件哈希全部一致；原 worktree `E:\workspace\.scratch\morrishk-site-wo-product-query` 的 `HEAD`/tree 未变、`status --porcelain` 为 0 行。
- 本修订交付（新目录，独立于原交付目录）：`E:\workspace\.scratch\wo-web-product-query-local-01-rev1-delivery`

## 1. Git 身份（本地仓库 `E:\workspace\独立站\morrishk-site`）

| 项 | 值 |
| --- | --- |
| 修订分支（新增） | `feat/wo-web-product-query-local-01-rev1` |
| 新 commit | `0146cee49adb88cf6cff203b5e8629358ea079a5` |
| 新 commit parent | `3283f66fb3658906805e063758fecf248f0cf98b`（= 原始交付 commit，未改写） |
| 新 commit tree | `473d7ec6b3afe6515571e846d93c206b35c19a10` |
| 祖父提交 | `fd25ab5811f9111c24cfd9f7309bcb171f68dbf9` |
| 原始分支 | `feat/wo-web-product-query-local-01` 仍指向 `3283f66fb3658906805e063758fecf248f0cf98b`（tree `1b965ba4…`），未移动 |
| 提交者 / 时间 | esan <esan.wu@gmail.com> / 2026-12-26 19:05:49 +0800 |
| 提交信息 | `fix(web,test): rollback finder cursor stack on page failure and align E2E sample URLs (WO-WEB-PRODUCT-QUERY-LOCAL-01 R1)` |
| 提交后 worktree 状态 | 修订 worktree `E:\workspace\.scratch\morrishk-site-wo-product-query-rev1`，`status --porcelain` 0 行 |

## 2. 变更清单（父 `3283f66…` → `0146cee…`，17 个文件，+495 / −46）

代码（4）：

| 状态 | 文件 | 对应意见 |
| --- | --- | --- |
| M | `frontend/src/components/product-finder/ProductFinder.tsx` | P2-01：游标栈仅在请求成功时提交（Next/Prev 失败即不提交＝回滚）；分页 `service_unavailable` 失败时保留上次成功列表页与分页按钮状态，新增 `finder-page-error` 受控提示（复用既有 `serviceUnavailable` 文案 + `request_id`，可原游标重试）；清空/后续成功请求清除该提示 |
| M | `frontend/src/components/product-finder/ProductFinder.test.tsx` | 回归测试 +2 项：Next 失败回滚＋同游标重试成功入栈；Prev 失败回滚＋重试回退首页 |
| M | `frontend/tools/product-finder-live/LiveFlow.test.tsx` | P3-01：`live-step8-malformed` 的 waitFor 提示文案 `step8 forbidden error box` → `step8 malformed error box` |
| M | `tools/e2e-local-product-query.php` | P3-02：采样 URL 改为与实际 `httpGetLocal()` 请求使用同一变量；E1 未发布不再截断为 `pbk1_77f7...`（完整 64 位 hex 业务键）；S-12 page 2 记录完整 `mpn=SYNQ-PAGE&brand=SYNBRAND-A&limit=2&cursor=c_Tzl4cBXXMAb7NCOPLVg8CK0t`（不再省略 `mpn`/`brand`） |

文档 / 证据（13）：

| 状态 | 文件 |
| --- | --- |
| A | `docs/work-orders/WO-WEB-PRODUCT-QUERY-LOCAL-01/REVISION_NOTES.md` |
| M | `docs/work-orders/WO-WEB-PRODUCT-QUERY-LOCAL-01/IMPLEMENTATION_REPORT.md`（追加 §11 修订记录 R1） |
| M | `docs/work-orders/WO-WEB-PRODUCT-QUERY-LOCAL-01/LOCAL_START_GUIDE.md`（默认 vitest 期望计数 67 → 69） |
| M | `docs/work-orders/WO-WEB-PRODUCT-QUERY-LOCAL-01/evidence/api_samples.json`（用修订后脚本对本地回环服务重跑重新生成，14 条样本 `request_url` 均为实际完整请求 URL） |
| A | `docs/work-orders/WO-WEB-PRODUCT-QUERY-LOCAL-01/evidence_r1/`：`TEST_COMMANDS_AND_RESULTS_R1.txt`、`tsc_r1.txt`、`vitest_r1.txt`、`codecept_mockapi_r1.txt`、`live_normal_r1.txt`、`live_timeout_r1.txt`、`live_forbidden_r1.txt`、`live_malformed_r1.txt`、`php_e2e_r1.txt` |

未改：后端生产代码 / 路由 / 契约 / Mock 夹具 / `middleware.ts` / `next.config.ts` / `package.json` / 语言包 / 既有测试断言；`evidence/` 下除 `api_samples.json` 外的原文件均未改。

## 3. 测试（实际命令、退出码、结果）

完整日志见本目录 `test_logs/`（`committed_evidence_r1/` = 随 commit `0146cee` 入库的 `evidence_r1/` 副本；`postcommit_*` = commit 后在干净修订树上复跑）。

| # | 测试 | 命令（cwd） | 退出码 | 结果 | 日志 |
| --- | --- | --- | --- | --- | --- |
| 1 | 前端类型检查 | `<node22> node_modules/typescript/bin/tsc --noEmit`（`frontend`） | 0 | 0 error | `committed_evidence_r1/tsc_r1.txt`、`postcommit_tsc.txt` |
| 2 | 前端默认离线 vitest | `<node22> node_modules/vitest/vitest.mjs run`（`frontend`） | 0 | 10 files / **69 passed**（原 67 + 回归 2） | `committed_evidence_r1/vitest_r1.txt`、`postcommit_vitest.txt` |
| 3 | 后端 Codeception mockapi | `php vendor/codeception/codeception/codecept run mockapi --no-colors`（仓库根） | 0 | **OK (69 tests, 1850 assertions)**；commit 后复跑为 **OK (69 tests, 1851 assertions)** | `committed_evidence_r1/codecept_mockapi_r1.txt`、`postcommit_codecept_mockapi.txt` |
| 4 | 实时 HTTP 联调 normal | `LIVE_API_BASE_URL=http://127.0.0.1:18081/api/v1 <node22> node_modules/vitest/vitest.mjs run --config tools/product-finder-live/vitest.live.config.mts` | 0 | 7 passed / 3 skipped | `committed_evidence_r1/live_normal_r1.txt` |
| 5 | 实时 HTTP 联调 timeout | 同上 + `LIVE_SCENARIO=timeout`、`…:18082/api/v1`（服务端 `MOCK_SCENARIO=timeout`） | 0 | 1 passed / 9 skipped | `committed_evidence_r1/live_timeout_r1.txt` |
| 6 | 实时 HTTP 联调 forbidden | 同上 + `LIVE_SCENARIO=forbidden`、`…:18083/api/v1` | 0 | 1 passed / 9 skipped | `committed_evidence_r1/live_forbidden_r1.txt` |
| 7 | 实时 HTTP 联调 malformed | 同上 + `LIVE_SCENARIO=malformed`、`…:18084/api/v1` | 0 | 1 passed / 9 skipped | `committed_evidence_r1/live_malformed_r1.txt` |
| 8 | PHP SSR + 九步 HTTP 验收 | `php tools/e2e-local-product-query.php --base=http://127.0.0.1:13001 --next-path=de/product-finder --api=…:18081/api/v1 --api-timeout=…:18082/api/v1 --api-forbidden=…:18083/api/v1 --api-malformed=…:18084/api/v1 --json-out=runtime/r1-logs/api_samples_r1.json` | 0 | **23 passed / 0 failed** | `committed_evidence_r1/php_e2e_r1.txt` |

披露 / 备注：
- 第 4–8 项在修订 worktree 中先 `next build --webpack`、`next start -H 127.0.0.1 -p 13001`（`API_MODE=real`、中间件与基线一致），并启动 4 个本机回环 `php -S` 实例；跑完后 5 个进程全部停止，端口 18081–18084、13001 复查无监听。
- 实时联调跨 4 批去重后 `LiveFlow.test.tsx` 定义的 10 个测试全部实际执行且通过（0 失败）。
- Codeception 在 commit 前（`evidence_r1/` 入库日志）为 1850 assertions、commit 后在干净树复跑为 1851 assertions；两次均 `OK`、69 tests、exit 0。**差异原因已定位**（见 `test_logs/ASSERTION_DIFF_1850_1851.md`）：`SingleFlightAndLockTest::testReleaseCriticalSectionSerializesWithConcurrentAcquireAcrossProcesses`（`tests/mockapi/SingleFlightAndLockTest.php` L154–158）在 0.15 秒墙钟时间窗内循环 `assertNull(...)`，每次迭代 1 个断言，迭代次数（9 或 10）随真实耗时波动 → 该用例断言数 16/17、总计 1850/1851；4 次带 XML 实测 1850/1850/1851/1851 仅此用例波动，其余 68 用例计数恒定。该测试文件在基线 `fd25ab5` / 原始 `3283f66` / Rev1 `0146cee` 的 blob 哈希均为 `c0e630db…` 且 `git diff 3283f66..0146cee -- tests/` 为空，与 R1 改动无关；所有运行均 69 tests OK / 0 失败。
- `git am` 应用 `0002-…patch` 时 Git 给出 5 处 "new blank line at EOF" 空白提示，应用仍 exit 0、tree 与修订 commit 完全一致（属新增日志/文档文件尾部空行的风格提示，非内容差异）。
- 本轮未重跑与三项意见无关的其它 WP-03 验证（生产连接、DB、DDL、`/evidence` 等均未触碰）。

## 4. 本目录文件

| 文件 | 说明 |
| --- | --- |
| `REVISION_NOTES.md` | 本修订说明 |
| `GIT_VERIFICATION.txt` | 原始交付只读核验 + bundle verify + 全新临时目录用 bundle / patch(`git am`) / 增量 diff / 累积 diff 还原出 `473d7ec6…` 的实测记录 |
| `wo-web-product-query-local-01-r1.bundle` | 增量 bundle（前置 `fd25ab5`；含 `feat/wo-web-product-query-local-01` → `3283f66` 与 `feat/wo-web-product-query-local-01-rev1` → `0146cee`）；`git bundle verify` exit 0 |
| `0002-wo-web-product-query-local-01-r1.patch` | 修订 commit 的 `format-patch`（父 = `3283f66…`），可 `git am` 到原始交付 commit 之上，还原 tree `473d7ec6…` |
| `wo-web-product-query-local-01-r1.diff` | 增量 `git diff --binary 3283f66..0146cee`，`git apply --index` 到 `3283f66` 还原 tree `473d7ec6…` |
| `wo-web-product-query-local-01-r1-cumulative.diff` | 累积 `git diff --binary fd25ab5..0146cee`，`git apply --index` 到基线 `fd25ab5` 还原 tree `473d7ec6…` |
| `test_logs/committed_evidence_r1/` | 随 commit `0146cee` 入库的 `evidence_r1/` 9 个日志文件副本 |
| `test_logs/postcommit_*.txt` | commit 后在干净修订树上复跑的 tsc / vitest / codecept 日志（3 个，已单独列于 `test_logs/ASSERTION_DIFF_1850_1851.md` §5） |
| `test_logs/ASSERTION_DIFF_1850_1851.md` | Codeception 1850/1851 assertions 差异的定位说明（含 4 次 XML 实测与根因代码位置） |
| `test_logs/codecept_xml/report_run1..4.xml` | 上述 4 次 `--xml` 运行的逐用例断言计数原始报告 |
| `SHA256SUMS.txt` | 本目录全部交付文件（不含其自身）的 SHA-256，GNU 格式 `<hash> *<相对路径>`，可在目录内 `sha256sum -c SHA256SUMS.txt` |

说明：4 批实时联调与 PHP 验收（第 4–8 项）在 commit 前的工作区执行（当时工作区文件行尾符为 Git 检出时的 CRLF，入库为同一文本的 LF）；commit 后又在干净树（LF）复跑了离线三项（tsc / vitest / codecept）且结果通过；实时联调与 PHP 验收未在 commit 后重复执行。

## 5. 授权边界声明（本轮实际遵守）

- 仅本地修订、本地测试、本地 commit、本地 bundle/patch 交付；**未执行任何 `git push`/合并/部署**，远程（如有）未触碰；原始分支未移动。
- 未访问真实上游（仅 `127.0.0.1` 回环 Mock BFF）；未使用凭证、未连接 Keycloak、未连接数据库、未执行 DDL、未触碰 `/evidence`。
- 未改变 WP-A（仍 `BLOCKED`）与 WP-03（仍未授权、未实施）的现有授权状态；未触碰其它冻结 worktree 或审核仓库。
- 仅使用新增修订 worktree `E:\workspace\.scratch\morrishk-site-wo-product-query-rev1`（及交付目录、临时核验目录 `E:\workspace\.scratch\wo-local01-git-verify-20261226`、`wo-local01-rev1-verify-20261226`）进行写入；原始交付目录与原始 worktree 未被写入。