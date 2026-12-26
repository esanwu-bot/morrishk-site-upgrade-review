# WO-WEB-PRODUCT-QUERY-LOCAL-01 审核资料包（原始交付 + 修订 R1）

- 包目录：`reviewer_packets/20261226_WO_WEB_PRODUCT_QUERY_LOCAL_01_R1/`
- 审核仓库：`esanwu-bot/morrishk-site-upgrade-review`，审核分支：`review/20261226-wo-web-product-query-local-01-r1`（本包唯一提交；分支 HEAD 即本包材料）
- 编制日期：2026-12-26
- 推送依据：Owner 本轮明确指令“推送审核仓库”。本次仅向审核资料仓库推送本材料包；源码仓库（本地 `E:\workspace\独立站\morrishk-site`）未 push、未合并、未部署。
- 包内字节冻结：`reviewer_packets/20261226_WO_WEB_PRODUCT_QUERY_LOCAL_01_R1/.gitattributes` 为 `* -text`，包内所有文件按原字节提交（不做行尾转换），`SHA256SUMS.txt` 哈希对提交树内 blob 同样成立。

## 0. 当前状态声明（严格区分角色与结论）

| 事项 | 状态 | 说明 |
| --- | --- | --- |
| 原始交付 | 已交付，原样保留 | commit `3283f66…`、原始交付目录 5 个文件哈希经 `SHA256SUMS.txt` 复算一致，未改写、未覆盖；原始 worktree `status --porcelain` 0 行 |
| 修订 R1 | 已本地提交并交付 | commit `0146cee…`（父 `3283f66…`），仅处理 Reviewer P2-01 / P3-01 / P3-02 + 2 项回归测试 |
| 独立 Reviewer（首轮复审）结论 | `PASS_WITH_DISCLOSURE`（已披露项见其报告） | 该结论由独立 Reviewer 给出，非本执行方自判 |
| 第二层复核意见 | 认可 Reviewer 结论，建议不再开 Rev2；要求归档前补齐 3 份 postcommit 日志并说明 Codeception assertions 1850/1851 差异 | 该意见明确声明“未直接读取 Rev1 仓库/交付文件或运行测试”；3 份日志与差异说明已在本包 `REV1_DELIVERY/test_logs/` |
| Owner 验收（`OWNER_ACCEPTED`） | **尚未作出** | 本包与推送不自行宣称 Owner 验收；是否接受由 Owner 明确决定 |
| R1-P3-01（候选品牌按钮缺 `disabled={loading}` / 陈旧响应覆盖风险） | 未修，待 Owner 决定登记为非阻断 Backlog | 按二轮意见不启动 Rev2；后续修复需同时处理旧响应覆盖新结果竞态，不仅补 `disabled` |
| WP-A | `BLOCKED / NOT_GRANTED`（未变） | 未因本轮本地合成闭环而解锁 |
| WP-03 | `NOT_GRANTED`（未变） | 未获授权、未实施 |

## 1. 固定复核对象（源码仓库 `E:\workspace\独立站\morrishk-site` 本地对象；未 push 源码仓库）

| 角色 | commit | tree | parent |
| --- | --- | --- | --- |
| 基线 | `fd25ab5811f9111c24cfd9f7309bcb171f68dbf9` | `7135c7b9…`（基线自身） | — |
| 原始交付 | `3283f66fb3658906805e063758fecf248f0cf98b` | `1b965ba48a3458c752432700c40eef2d0eaf1a5c` | `fd25ab5…` |
| 修订 R1 | `0146cee49adb88cf6cff203b5e8629358ea079a5` | `473d7ec6b3afe6515571e846d93c206b35c19a10` | `3283f66…` |

- 原始分支 `feat/wo-web-product-query-local-01` 仍指向 `3283f66…`（未移动）；修订分支（仅本地）`feat/wo-web-product-query-local-01-rev1` → `0146cee…`。
- R1 提交信息：`fix(web,test): rollback finder cursor stack on page failure and align E2E sample URLs (WO-WEB-PRODUCT-QUERY-LOCAL-01 R1)`；变更规模 17 files（M 7 / A 10），+495 / −46。

## 2. 包内结构

```
reviewer_packets/20261226_WO_WEB_PRODUCT_QUERY_LOCAL_01_R1/
├── .gitattributes                  # `* -text` 字节冻结
├── REVIEW_HANDOFF.md               # 本文件
├── SHA256SUMS.txt                  # 本包全部文件（不含自身）SHA-256，GNU 格式 `<hash> *<相对路径>`（相对包根）
├── ORIGINAL_DELIVERY/              # 原始交付（3283f66）原始 5 文件，逐字节副本
│   ├── 0001-wo-web-product-query-local-01.patch
│   ├── DELIVERY.md
│   ├── SHA256SUMS.txt
│   ├── wo-web-product-query-local-01.bundle
│   └── wo-web-product-query-local-01.diff
└── REV1_DELIVERY/                  # 修订 R1 交付（0146cee），原始交付之外的新目录
    ├── REVISION_NOTES.md           # 修订说明（commit/parent/tree、变更清单、测试、边界）
    ├── GIT_VERIFICATION.txt        # 原始交付只读核验 + bundle/patch/diff 还原实测记录
    ├── SHA256SUMS.txt              # REV1 交付自身文件清单（23 项）
    ├── 0002-wo-web-product-query-local-01-r1.patch      # 修订 commit format-patch（父 3283f66）
    ├── wo-web-product-query-local-01-r1.diff            # 增量 diff 3283f66..0146cee
    ├── wo-web-product-query-local-01-r1-cumulative.diff # 累积 diff fd25ab5..0146cee
    ├── wo-web-product-query-local-01-r1.bundle          # 增量 bundle（前置 fd25ab5；含 orig+rev1 两分支）
    └── test_logs/
        ├── ASSERTION_DIFF_1850_1851.md   # Codeception 1850/1851 assertions 差异根因说明
        ├── postcommit_tsc.txt            # commit 后干净树复跑（0 字节 = 无输出）
        ├── postcommit_vitest.txt         # commit 后干净树复跑
        ├── postcommit_codecept_mockapi.txt
        ├── codecept_xml/report_run1..4.xml
        └── committed_evidence_r1/        # 随 0146cee 入库的 evidence_r1/（9 个文件）
```

对应关系：`ORIGINAL_DELIVERY/` = `E:\workspace\.scratch\wo-web-product-query-local-01-delivery` 的逐字节副本；`REV1_DELIVERY/` = `E:\workspace\.scratch\wo-web-product-query-local-01-rev1-delivery`（含 3 份 postcommit 日志、断言差异说明与 4 份 XML）的逐字节副本。两份子目录各自的 `SHA256SUMS.txt` 均已复算通过（`sha256sum -c` exit 0）。

## 3. 核验方式（建议 Reviewer 执行）

```bash
PKT=reviewer_packets/20261226_WO_WEB_PRODUCT_QUERY_LOCAL_01_R1

# 1) 包整包哈希（提交树内 blob 与包内文件一致，* -text 保证无行尾转换）
cd "$PKT" && sha256sum -c SHA256SUMS.txt

# 2) 原始交付 / Rev1 交付自身哈希
(cd "$PKT/ORIGINAL_DELIVERY" && sha256sum -c SHA256SUMS.txt)   # 4/4 OK
(cd "$PKT/REV1_DELIVERY" && sha256sum -c SHA256SUMS.txt)       # 23/23 OK

# 3) bundle 校验与恢复（需要一个含基线 fd25ab5 的仓库）
git bundle verify "$PKT/REV1_DELIVERY/wo-web-product-query-local-01-r1.bundle"
#   → 含两分支引用：feat/wo-web-product-query-local-01 = 3283f66…、feat/…-rev1 = 0146cee…；
#     前置依赖 fd25ab5…；exit 0
git fetch "$PKT/REV1_DELIVERY/wo-web-product-query-local-01-r1.bundle" \
  refs/heads/feat/wo-web-product-query-local-01:refs/heads/r-orig \
  refs/heads/feat/wo-web-product-query-local-01-rev1:refs/heads/r-rev1
#   → r-orig tree = 1b965ba4…；r-rev1 tree = 473d7ec6…；r-rev1^ = 3283f66…

# 4) 以 patch 从原始交付 commit 恢复到修订 tree（无需 bundle）
git checkout -b rev 3283f66fb3658906805e063758fecf248f0cf98b
git am "$PKT/REV1_DELIVERY/0002-wo-web-product-query-local-01-r1.patch"
git rev-parse 'HEAD^{tree}'   # → 473d7ec6b3afe6515571e846d93c206b35c19a10（committer 时间不同会使 commit sha 不同）

# 5) 以 diff 恢复
git apply --index "$PKT/REV1_DELIVERY/wo-web-product-query-local-01-r1.diff"      # 在 3283f66 上 → tree 473d7ec6…
git apply --index "$PKT/REV1_DELIVERY/wo-web-product-query-local-01-r1-cumulative.diff"  # 在 fd25ab5 上 → tree 473d7ec6…
```

上述 3)、4)、5) 已在编制期于全新 `git init` 临时仓库逐项实测，记录见 `REV1_DELIVERY/GIT_VERIFICATION.txt`（`bundle verify` 与 `git am`/`git apply` 均 exit 0，还原 tree 与源一致）。披露：`git am` 应用 patch 时有 5 处 “new blank line at EOF” 风格提示，仍 exit 0、tree 一致。

## 4. R1 修订内容（逐项对应 Reviewer 意见）

| 编号 | 文件 | 修订 |
| --- | --- | --- |
| P2-01 翻页失败 `cursorStack` 未回滚 | `frontend/src/components/product-finder/ProductFinder.tsx` | 游标栈只在请求成功时提交（Next/Prev 失败不追加不弹出＝回滚）；分页 `service_unavailable` 失败保留上次成功列表页与分页按钮状态，新增受控提示 `finder-page-error`（复用既有 `serviceUnavailable` 文案 + `request_id`，可原游标重试）；分页字段级错误仍走原字段错误路径且栈不变；重置类查询仅在成功时置 `[null]` |
| 回归测试 | `frontend/src/components/product-finder/ProductFinder.test.tsx` | 新增 2 项：Next 失败回滚＋同游标重试成功入栈再 Prev；Prev 失败回滚（停留第 2 页、不误弹栈）＋重试回退首页 |
| P3-01 malformed 文案 | `frontend/tools/product-finder-live/LiveFlow.test.tsx` | `live-step8-malformed` waitFor 诊断提示 `step8 forbidden error box` → `step8 malformed error box` |
| P3-02 采样 URL | `tools/e2e-local-product-query.php` | 采样 URL 与实际 `httpGetLocal()` 请求共用同一变量；E1 未发布记录完整 64 位 hex 业务键 URL（不再截断）；S-12 page 2 记录完整 `mpn=SYNQ-PAGE&brand=SYNBRAND-A&limit=2&cursor=…`（不再省略 `mpn`/`brand`）；重跑本地回环服务重新生成 `evidence/api_samples.json`（14 条样本） |
| 文档证据 | `docs/work-orders/WO-WEB-PRODUCT-QUERY-LOCAL-01/` | 新增 `REVISION_NOTES.md`、`evidence_r1/`（9 文件）；`IMPLEMENTATION_REPORT.md` 追加 §11；`LOCAL_START_GUIDE.md` 期望计数 67→69；更新 `evidence/api_samples.json` |

变更清单明细见 `REV1_DELIVERY/REVISION_NOTES.md` §2。

## 5. 修订后测试与证据补件

| 测试 | 退出码 | 结果 | 日志位置（`REV1_DELIVERY/test_logs/`） |
| --- | --- | --- | --- |
| `tsc --noEmit`（commit 前 / commit 后） | 0 / 0 | 0 error | `committed_evidence_r1/tsc_r1.txt`、`postcommit_tsc.txt` |
| `vitest run` 默认离线（commit 前 / commit 后） | 0 / 0 | 10 files / **69 passed**（原 67 + 回归 2） | `committed_evidence_r1/vitest_r1.txt`、`postcommit_vitest.txt` |
| `codecept run mockapi --no-colors`（commit 前 / commit 后） | 0 / 0 | OK (69 tests, 1850 assertions) / OK (69 tests, 1851 assertions) | `committed_evidence_r1/codecept_mockapi_r1.txt`、`postcommit_codecept_mockapi.txt` |
| LiveFlow 真实 HTTP（normal / timeout / forbidden / malformed） | 0 ×4 | 7+1+1+1 passed，跨批去重 10/10 | `committed_evidence_r1/live_*_r1.txt` |
| `php tools/e2e-local-product-query.php …`（Next 生产模式 + 4 回环 BFF） | 0 | **23 passed / 0 failed** | `committed_evidence_r1/php_e2e_r1.txt` |

**Codeception 1850/1851 差异结论**（详见 `REV1_DELIVERY/test_logs/ASSERTION_DIFF_1850_1851.md`）：
- 在干净修订树连续 4 次 `codecept run mockapi --no-colors --xml`，总计 1850 / 1850 / 1851 / 1851，每次 69 tests OK、exit 0。
- 唯一波动用例：`tests\mockapi\SingleFlightAndLockTest::testReleaseCriticalSectionSerializesWithConcurrentAcquireAcrossProcesses`（断言数 16 / 16 / 17 / 17），其余 68 个用例逐次一致（其余用例合计 1834）。
- 根因：该用例在 `tests/mockapi/SingleFlightAndLockTest.php` L154–158 以 0.15s 墙钟时间窗轮询 `acquireRefreshLock()`，每次迭代执行 1 个 `assertNull`，实测迭代 9 或 10 次，外加 7 个固定断言 → 16 / 17 个断言，全部通过。差异=轮询迭代次数随耗时波动，非功能行为变化。
- 与该修订无关：该测试文件 blob 在 `fd25ab5` / `3283f66` / `0146cee` 均为 `c0e630db34f71eb135bbaeef535e992f666aecd3`；`git diff 3283f66..0146cee -- tests/` 为空。4 份 XML 原件见 `test_logs/codecept_xml/`。

## 6. 披露（不隐瞒的事项）

1. 4 批实时 HTTP 联调与 PHP 验收在 commit `0146cee` 之前的工作区执行（当时工作区为 Git 检出的 CRLF 行尾，入库为同一文本的 LF）；commit 后在干净树复跑了离线三项（tsc / vitest / codecept）并通过；实时联调与 PHP 验收未在 commit 后重复执行。
2. `git am` 有 5 处 “new blank line at EOF” 风格提示（不影响应用与 tree 一致性）。
3. bundle 为增量 bundle，需要基线 `fd25ab5` 对象；审核仓库本身不含该基线对象，因此 bundle 的完整恢复需在含该基线的源码仓库或按其提供基线对象的环境执行（`GIT_VERIFICATION.txt` 记录了在全新仓库注入基线后的完整恢复实测）。
4. 源码仓库未 push；“远端是否发生过源码推送”在本包中仅以执行方声明呈现（本轮与上一轮均未对源码仓库执行 push/合并/部署）。
5. 独立 Reviewer 的 `PASS_WITH_DISCLOSURE` 结论与第二层复核意见均不是 `OWNER_ACCEPTED`；本包不包含 Owner 验收决定。

## 7. 授权与验收边界

- 本材料包内容仅覆盖：**本地合成数据（Mock Provider）产品查询与详情闭环**、Rev1 修订后的分页失败恢复/重试行为、本地测试日志、代码与交付包；原始交付与 Rev1 交付分目录保留。
- 不得被解释为：真实 Ds Bit 上游集成已完成；真实产品数据或生产环境已验证；源码远端 push / 合并 / 部署已获授权；WP-A 阻塞解除；WP-03 实施获得授权；`/evidence`、Keycloak、数据库、DDL 或真实凭证相关工作获得授权。
- 本次对审核资料仓库的推送仅用于递送本审核材料包，不改变源码仓库分支、不构成实施授权或验收决定。