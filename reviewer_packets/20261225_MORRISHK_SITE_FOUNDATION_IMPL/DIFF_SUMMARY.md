# 交付差异摘要（WO-MORRISHK-SITE-FOUNDATION-01 · R4）

## 1. 目标与历史

- 本轮复核目标 commit：`fd25ab5811f9111c24cfd9f7309bcb171f68dbf9`
- 目标 tree：`7135c7b938587b04acd502377651151589339c4b`
- 父提交（上一轮 R3 目标）：`cdefc196e515a13d39a893202ac5b4ac8707a62f`
- 原始应用基线 commit：`ca9a5615fe24c5882eae6e8286b0073e8afe4524`
- 上一轮审核提交：`3ce030433a5d805dd7c077d3cfb8e17e235a4d87`
- 实施提交链（自基线，未改写历史）：

```text
fd25ab5 fix(api): hold refresh flock handle across full execution lifecycle to close lease boundary (F-02)
cdefc19 fix(api): make refresh lock release atomic with lease guard and inquiry idempotency atomic across processes
12f1085 fix(api): address review F-01/F-02/F-03 (MPN fail-closed, true single-flight, inquiry idempotency)
5f2e4fd docs(morrishk-site): normalize SHA256SUMS to canonical committed tree content
4f5d3ca feat(morrishk-site): implement synthetic mock foundation API and frontend integration
```

## 2. 差异统计

| 对比区间 | 结果 |
|---|---|
| 本轮 `cdefc19..fd25ab5` | ` 15 files changed, 667 insertions(+), 205 deletions(-)` |
| `5f2e4fd..fd25ab5` | ` 36 files changed, 3095 insertions(+), 263 deletions(-)` |
| 应用基线 `ca9a5615..fd25ab5` | ` 117 files changed, 8656 insertions(+), 108 deletions(-)` |

本轮变更只涉及 F-02 持有式锁实现（`FileProductCache`、`ArrayProductCache`、`ProductCache` 注释、`ProductViewService` 常量/注释、`ProductServiceFactory` 参数）与 F-02 测试/脚本及对应交付文档和日志。**F-01 文件、F-03 业务与存储代码文件均未改动。**

## 3. 本轮 `cdefc19..fd25ab5` 完整文件清单（`git diff --name-status`）

```text
M	docs/implementation/WO-MORRISHK-SITE-FOUNDATION-01/ACCEPTANCE_REPORT.md
M	docs/implementation/WO-MORRISHK-SITE-FOUNDATION-01/DATA_DICTIONARY.md
M	docs/implementation/WO-MORRISHK-SITE-FOUNDATION-01/RUNBOOK.md
M	docs/implementation/WO-MORRISHK-SITE-FOUNDATION-01/SHA256SUMS.txt
M	docs/implementation/WO-MORRISHK-SITE-FOUNDATION-01/SYNTHETIC_PUBLICATION_POLICY.md
M	docs/implementation/WO-MORRISHK-SITE-FOUNDATION-01/evidence/codecept-mockapi.log
M	service/products/ArrayProductCache.php
M	service/products/FileProductCache.php
M	service/products/ProductCache.php
M	service/products/ProductServiceFactory.php
M	service/products/ProductViewService.php
M	tests/mockapi/SingleFlightAndLockTest.php
A	tests/mockapi/support/lock_crash_holder.php
M	tests/mockapi/support/lock_release_pause.php
M	tests/mockapi/support/singleflight_leader.php
```

## 4. SHA 与树对应核验记录（执行方）

1. 实施工作目录 HEAD=`fd25ab5811f9111c24cfd9f7309bcb171f68dbf9`，`git status --short` 0 行（干净）。
2. 只读审核工作目录以 `core.autocrlf=false` 全新克隆并 detached 到 `fd25ab5811f9111c24cfd9f7309bcb171f68dbf9`，`git status --short` 0 行，`SHA256SUMS.txt` **116/116 OK**（较上轮新增 `tests/mockapi/support/lock_crash_holder.php` 1 项）。
3. `SOURCE_REVIEW/` 收录本轮 15 个变更文件（M 14 / A 1），由 `git cat-file blob fd25ab5811f9111c24cfd9f7309bcb171f68dbf9:<path>` 直取，提取时 `git hash-object` 与目标树 blob 15/15 一致；提交审核分支后再次核对提交树内 blob 15/15 一致。
4. 按 Reviewer 指示未重新上传完整 bundle；包内旧 `12f1085` bundle 保留原样未改动。
