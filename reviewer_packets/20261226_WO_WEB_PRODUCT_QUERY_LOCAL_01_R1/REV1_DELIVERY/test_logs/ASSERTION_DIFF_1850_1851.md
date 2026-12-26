# Codeception assertions 1850 / 1851 差异说明（R1 证据归档补充）

- 记录日期：2026-12-26
- 背景：随 Rev1 commit `0146cee49adb88cf6cff203b5e8629358ea079a5` 入库的 `evidence_r1/codecept_mockapi_r1.txt` 记录为 `OK (69 tests, 1850 assertions)`；commit 后在干净修订树上复跑的 `test_logs/postcommit_codecept_mockapi.txt` 记录为 `OK (69 tests, 1851 assertions)`。两者退出码均为 0、均为 69 tests 全通过。第二轮独立复核要求说明差 1 的原因。

## 1. 定位方法

在修订 worktree `E:\workspace\.scratch\morrishk-site-wo-product-query-rev1`（HEAD = `0146cee…`，`git status --porcelain` 0 行）连续执行 4 次带 XML 报告的同一套件：

```
cd <rev1 worktree>
php vendor/codeception/codeception/codecept run mockapi --no-colors --xml
```

每次运行后保存 `tests/_output/report.xml` 为 `test_logs/codecept_xml/report_run{1..4}.xml`，并按 `<testcase name assertions>` 逐用例比对断言计数。

## 2. 实测结果

| 运行 | 退出码 | 套件汇总 | 69 个用例中计数有差异的用例 |
| --- | --- | --- | --- |
| run 1 | 0 | OK (69 tests, **1850** assertions) | `SingleFlightAndLockTest::testReleaseCriticalSectionSerializesWithConcurrentAcquireAcrossProcesses` = **16** |
| run 2 | 0 | OK (69 tests, **1850** assertions) | 同上 = **16** |
| run 3 | 0 | OK (69 tests, **1851** assertions) | 同上 = **17** |
| run 4 | 0 | OK (69 tests, **1851** assertions) | 同上 = **17** |

- 4 次运行中，其余 68 个用例的断言计数逐次完全一致；唯一随运行波动的是上述 1 个用例，波动值 16 ↔ 17，总计数 1850 ↔ 1851 与之严格对应（1850 = 其余 68 个用例 1834 + 16；1851 = 1834 + 17）。

## 3. 根因（该用例自身的时间窗轮询循环）

`tests/mockapi/SingleFlightAndLockTest.php` 第 154–158 行（`testReleaseCriticalSectionSerializesWithConcurrentAcquireAcrossProcesses`）：

```php
$windowStart = microtime(true);
while (microtime(true) - $windowStart < 0.15) {
    $this->assertNull($parentCache->acquireRefreshLock($key), 'Lock must remain held during A release window');
    usleep(5000);
}
```

- 该用例在子进程 350ms 释放窗口内做“0.15 秒墙钟时间窗”的轮询，**每次循环迭代执行 1 个 `assertNull` 断言**；迭代次数由真实耗时决定（每次迭代 = 5ms `usleep` + 一次文件锁获取的磁盘开销，在 Windows 本机实测每次迭代约 15ms 量级）。
- 该用例另有固定 7 个断言（`assertIsResource`、`assertFileExists`、`assertNotSame('', $tokenA)`、`assertSame(0, $exit)`、`assertIsString($tokenB)`、`assertNotSame($tokenA,$tokenB)`、`assertNull('B now holds lock')`）；因此用例断言数 = 7 + 循环迭代次数 = **16（9 次迭代）或 17（10 次迭代）**，全部断言均为通过。
- 结论：差异来自该既有基线用例按真实时间窗计数的轮询循环，属断言计数随调度耗时波动，**不是测试行为变化、不是功能缺陷、也不是本轮修订引入**（未发现失败断言、跳过或行为分支变化）。

## 4. 与 R1 修订无关的证据

| 核验项 | 结果 |
| --- | --- |
| `git diff 3283f66..0146cee -- tests/` | 空（Rev1 未改任何 `tests/` 文件） |
| 该测试文件的 blob 哈希（基线 `fd25ab5` / 原始交付 `3283f66` / Rev1 `0146cee`） | 三处均为 `c0e630db34f71eb135bbaeef535e992f666aecd3`（逐字节未变） |
| `git diff fd25ab5..0146cee -- tests/` | 仅新增原始交付已有的 `tests/mockapi/LocalProductQueryTest.php`（+418），未触及 `SingleFlightAndLockTest.php` |
| Rev1 改动文件 | 仅 4 个前端/工具文件 + 文档证据（见 `REVISION_NOTES.md` §2），无后端生产代码与 PHP 测试 |

## 5. 归档补充的 3 份 commit 后日志（此前已在本目录，未随首次交付说明单列）

| 文件 | 大小 | 对应命令（cwd = 修订 worktree） | 退出码 | 结果 |
| --- | --- | --- | --- | --- |
| `postcommit_tsc.txt` | 0 字节（无输出） | `frontend`: `<node22> node_modules/typescript/bin/tsc --noEmit` | 0 | 0 error |
| `postcommit_vitest.txt` | 见本目录 | `frontend`: `<node22> node_modules/vitest/vitest.mjs run` | 0 | 10 files / 69 passed |
| `postcommit_codecept_mockapi.txt` | 见本目录 | 仓库根：`php vendor/codeception/codeception/codecept run mockapi --no-colors` | 0 | OK (69 tests, 1851 assertions) |

执行顺序说明：commit `0146cee` 后，在干净修订 worktree（`status --porcelain` 0 行）依次执行上述 3 条命令；随后为定位断言差异又执行 4 次带 `--xml` 的 Codeception（见 §2）。所有命令均在本地修订 worktree 内，未触碰原始交付目录、原始 worktree 与本机之外资源。