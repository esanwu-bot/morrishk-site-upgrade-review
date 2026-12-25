# 交付差异摘要（WO-MORRISHK-SITE-FOUNDATION-01）

## 1. 本轮目标与历史

- 本轮复核目标 commit：`cdefc196e515a13d39a893202ac5b4ac8707a62f`
- 目标 tree：`39ff5b93b45c338886c6aa6f145f1bbca20b32bc`
- 父提交（上一轮复核目标）：`12f1085821125a3d1e3d65168be04bc1f2ab106d`
- 应用基线 commit：`ca9a5615fe24c5882eae6e8286b0073e8afe4524`
- 上一轮审核提交（审核资料分支）：`ec209f3b88b82769934c64649694c76411e2f835`（Reviewer 已核对其 32 项 Blob SHA）
- 实施提交链（自基线，未改写历史）：

```text
cdefc19 fix(api): make refresh lock release atomic with lease guard and inquiry idempotency atomic across processes
12f1085 fix(api): address review F-01/F-02/F-03 (MPN fail-closed, true single-flight, inquiry idempotency)
5f2e4fd docs(morrishk-site): normalize SHA256SUMS to canonical committed tree content
4f5d3ca feat(morrishk-site): implement synthetic mock foundation API and frontend integration
```

## 2. 差异统计

| 对比区间 | 结果 |
|---|---|
| 本轮 `12f1085..cdefc19` | ` 22 files changed, 1198 insertions(+), 210 deletions(-)` |
| 上一修正轮基线 `5f2e4fd..cdefc19` | ` 35 files changed, 2635 insertions(+), 265 deletions(-)` |
| 应用基线 `ca9a5615..cdefc19` | ` 116 files changed, 8194 insertions(+), 108 deletions(-)` |

本轮变更仅涉及：F-02 锁原子释放与租约/刷新预算、F-03 并发幂等（接口、实现、装配、定向测试与测试子进程脚本）、对应文档（ACCEPTANCE_REPORT/DATA_DICTIONARY/RUNBOOK/SYNTHETIC_PUBLICATION_POLICY）与证据日志、`SHA256SUMS.txt`。**未改动 F-01 实现（`ProductMapper.php` 等），未改动前端源码，未改依赖清单。**

## 3. 本轮 `12f1085..cdefc19` 完整文件清单（`git diff --name-status`）

```text
M	config/api.php
M	docs/implementation/WO-MORRISHK-SITE-FOUNDATION-01/ACCEPTANCE_REPORT.md
M	docs/implementation/WO-MORRISHK-SITE-FOUNDATION-01/DATA_DICTIONARY.md
M	docs/implementation/WO-MORRISHK-SITE-FOUNDATION-01/RUNBOOK.md
M	docs/implementation/WO-MORRISHK-SITE-FOUNDATION-01/SHA256SUMS.txt
M	docs/implementation/WO-MORRISHK-SITE-FOUNDATION-01/SYNTHETIC_PUBLICATION_POLICY.md
M	docs/implementation/WO-MORRISHK-SITE-FOUNDATION-01/evidence/codecept-mockapi.log
M	service/products/ArrayInquiryStore.php
M	service/products/ArrayProductCache.php
M	service/products/CacheInquiryStore.php
M	service/products/FileProductCache.php
M	service/products/InquiryStore.php
M	service/products/MockInquiryService.php
M	service/products/ProductCache.php
M	service/products/ProductServiceFactory.php
M	service/products/ProductViewService.php
A	tests/mockapi/InquiryConcurrencyTest.php
M	tests/mockapi/InquiryIdempotencyTest.php
M	tests/mockapi/SingleFlightAndLockTest.php
A	tests/mockapi/support/inquiry_worker.php
A	tests/mockapi/support/lock_release_pause.php
M	tests/mockapi/support/singleflight_leader.php
```

## 4. SHA 与树对应核验记录（执行方复核结果）

1. 实施工作目录 `E:/workspace/独立站/morrishk-site-foundation-wt`：`HEAD=cdefc196e515a13d39a893202ac5b4ac8707a62f`、`git status --short` 0 行（干净）。
2. 只读审核工作目录 `E:/workspace/.scratch/morrishk-site-foundation-impl-review`：以 `core.autocrlf=false` 全新克隆并 `checkout --detach cdefc196e515a13d39a893202ac5b4ac8707a62f`，`git status --short` 0 行；执行 `sha256sum -c docs/implementation/WO-MORRISHK-SITE-FOUNDATION-01/SHA256SUMS.txt` 输出 **115/115 OK**。
3. 交付文件 `SHA256SUMS.txt` 共 115 项（上一轮 112 项 + 本轮新增 3 个测试/脚本 PHP 文件），按提交树/索引 canonical LF blob 计算。
4. 审核包内 `SOURCE_REVIEW/`：本轮 `12f1085..cdefc19` 的 22 个变更文件按原路径保存；由 `git cat-file blob cdefc196e515a13d39a893202ac5b4ac8707a62f:<path>` 直取，逐文件 `git hash-object` == `git rev-parse cdefc196e515a13d39a893202ac5b4ac8707a62f:<path>` 22/22 一致；`SOURCE_REVIEW/SHA256SUMS.txt` 22/22 OK。未在目录内的上一轮变更文件保持 `12f1085` 版本不变。
5. 按 Reviewer 最新指示**未重新上传完整 bundle**；包内 `morrishk-site-foundation-01-12f1085-full.bundle` 保留不变（对应上一轮目标 `12f1085…` 的完整历史与基线 `ca9a5615…`）。Reviewer 可在审核分支内直接以 `git rev-parse HEAD:<path>` 核对 `SOURCE_REVIEW` 下各文件的 Git blob SHA-1 与 `MANIFEST.md` 一致，无需原应用仓库对象。
