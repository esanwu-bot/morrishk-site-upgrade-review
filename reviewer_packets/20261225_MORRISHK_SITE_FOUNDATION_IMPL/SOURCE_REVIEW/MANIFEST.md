# SOURCE_REVIEW 源码审查包清单 — WO-MORRISHK-SITE-FOUNDATION-01（F-02 原子释放/租约与 F-03 并发幂等修正轮）

> 用途：供独立 Reviewer 逐文件复核本轮针对 R3 `CHANGES_REQUIRED` 的两处并发修正（F-02 锁释放原子性/租约、F-03 并发幂等）。
> 本目录文件由固定提交 `cdefc196e515a13d39a893202ac5b4ac8707a62f` 的 **Git blob 对象直取**（`git cat-file blob`）写入原相对路径，**不是工作区当前文件拷贝**。

## 1. 固定提交信息

| 项目 | 值 |
|---|---|
| 本轮目标 commit | `cdefc196e515a13d39a893202ac5b4ac8707a62f` |
| 目标 tree | `39ff5b93b45c338886c6aa6f145f1bbca20b32bc` |
| 本轮比较基线（父提交，上一轮复核目标） | `12f1085821125a3d1e3d65168be04bc1f2ab106d` |
| 应用原始基线 commit | `ca9a5615fe24c5882eae6e8286b0073e8afe4524` |
| 上一轮审核提交（Reviewer 已核对） | `ec209f3b88b82769934c64649694c76411e2f835`（审核分支提交） |
| 实施分支 | `feat/20261225-morrishk-site-foundation-01` |
| 差异范围 | `12f1085821125a3d1e3d65168be04bc1f2ab106d..cdefc196e515a13d39a893202ac5b4ac8707a62f` 全部变更文件 |
| 本包文件数 | 22（M 19 / A 3） |
| tree 对应校验 | 22/22 PASS（`git hash-object` == `git rev-parse cdefc19…:<path>`） |

## 2. 文件清单（状态 / 原路径 / Git blob SHA-1 / SHA-256 / 字节）

| # | 状态 | 路径（相对实施仓库根，即本目录内相对路径） | Git blob SHA-1 | SHA-256 | 字节 |
|---:|---|---|---|---|---:|
| 1 | M | `config/api.php` | `6b6a6a763fd94f616a318696ed62e59e4842a0c1` | `ed57349265a2e11b4b7c04b24594910f5c894dbe8ad60bbc99dece898eeac9f7` | 3762 |
| 2 | M | `docs/implementation/WO-MORRISHK-SITE-FOUNDATION-01/ACCEPTANCE_REPORT.md` | `70bc9139aa065afb1207d919607b9752d813bb7b` | `7863a3b59ca568c3ebb66cd5332ba559448669139bf2f1f4c9ac39166488833e` | 20623 |
| 3 | M | `docs/implementation/WO-MORRISHK-SITE-FOUNDATION-01/DATA_DICTIONARY.md` | `fd9179c63e3524668bd411a10e20d6a123bbd93a` | `366468468c286c48110d1c678fd592068084d55574a0f3795e16e39759a43f59` | 13032 |
| 4 | M | `docs/implementation/WO-MORRISHK-SITE-FOUNDATION-01/RUNBOOK.md` | `b3d940123269327127d3c1e33c70e95481830172` | `a6a5d405c51d541629bfb6e2e8899f320d9a2f3fbacb2a58c831b55c38e09041` | 11561 |
| 5 | M | `docs/implementation/WO-MORRISHK-SITE-FOUNDATION-01/SHA256SUMS.txt` | `ec6a42a703d14ac9b696f1011cfb5b64f4db073c` | `698f8647d37a9d0e4885320a6f5378c51239503e004d7763fcf65a1883bf640e` | 13096 |
| 6 | M | `docs/implementation/WO-MORRISHK-SITE-FOUNDATION-01/SYNTHETIC_PUBLICATION_POLICY.md` | `37507162c9376c049d781ea211dcf94dd0ca0aa5` | `3431e7d4b0e3bc2598150566b8907c11414f7aee3b8e2e7b157060790cedabc9` | 7619 |
| 7 | M | `docs/implementation/WO-MORRISHK-SITE-FOUNDATION-01/evidence/codecept-mockapi.log` | `79f32bb13dccab207bfef590cea084157bcfde7d` | `ccba532c16215d6f60335c15580ea7617e6a8fb8ba9eac9b1f30009e1f3845a0` | 7531 |
| 8 | M | `service/products/ArrayInquiryStore.php` | `ed6dfb24365fbb1dc815b119e1cdb89ed45539a3` | `bf28d63eebe8e1450f1faefc6811989d8a3d20f81d1e2172f8f8e84164892028` | 1106 |
| 9 | M | `service/products/ArrayProductCache.php` | `21799a3b51a3497ec691c645a9bee666edb4ad06` | `a367df438e60291fd59b1ae89c793aaaa13dbcef4ca74484f9587c1a9565bcbe` | 2720 |
| 10 | M | `service/products/CacheInquiryStore.php` | `7109df599b292dc3301756e75325151743e90ee9` | `8b4df3a8b6725067603361597852169717da1f106e59591cc3317334af70c550` | 4013 |
| 11 | M | `service/products/FileProductCache.php` | `df5f1d7ef36be463c2585c8dad0ecd700f06cb4d` | `57ee6a834e734c86cc1b89c999e04b3fe96592927647e21176ff37d6858ee84b` | 8135 |
| 12 | M | `service/products/InquiryStore.php` | `2e299843b01448a56ab5f0887c7334f82209a98a` | `20892cd1674864dbdea36ab013336655d23477b0ca21ec69f0e87012bcda42b8` | 968 |
| 13 | M | `service/products/MockInquiryService.php` | `6a8d7c01aaf874f16d209ed521f5d1d1156687d1` | `fecfdbfefd43fdd75414cc3b64f03023dd6493a28123db724c3696846c75e293` | 6552 |
| 14 | M | `service/products/ProductCache.php` | `3a0da97fd37bef83ad0d0cc612442d76e36c0755` | `f75346cc9e4577b93e8250328cae238522f9cd609bf1958a02160d67c5bbd655` | 1168 |
| 15 | M | `service/products/ProductServiceFactory.php` | `ec9af41ffede5d75784a07d638125e3fd0deb56d` | `1f7976e212fa7c2fb0a1c0b133e2818f966ee99ceba0d94e7d02e6d67aebaa0a` | 2692 |
| 16 | M | `service/products/ProductViewService.php` | `d530fe5efb260ff874bee77b3a4393596696512e` | `b0768d70bb8d4d42cc24a6781eb1ac4ba3ddbdf0a2d6d58a0d4d30f9327a3d1b` | 13769 |
| 17 | A | `tests/mockapi/InquiryConcurrencyTest.php` | `4524173a9608fbdfb47e27b4e3ce046f2b344784` | `aa389633bb94f7b89589fd97286e4ee0facd82f019106fbf4fe553be38dc05ea` | 15493 |
| 18 | M | `tests/mockapi/InquiryIdempotencyTest.php` | `2c170bb1291d5d4433e7881992a9a91f0ad1ed1e` | `e60d878fdd38a3679ced43d709c5d576b2639492f8b57c8b1eb282bf73aac51a` | 8971 |
| 19 | M | `tests/mockapi/SingleFlightAndLockTest.php` | `97c1746b43ce5cfa352ea674cf12e479b3e2ca39` | `e2ee44d87db18ca640ea555fa4f2b03b1958d424cef648d76b46fa2c1cedfba6` | 22925 |
| 20 | A | `tests/mockapi/support/inquiry_worker.php` | `b2dd58e478d7fa799d148e822237ef679c0036cb` | `e87a9461d1a127ffd7b00aea7a2e0ddf58777d4ab56aa573dd73d76e90758e95` | 2691 |
| 21 | A | `tests/mockapi/support/lock_release_pause.php` | `9f707134fbfb9505c5c53408e5092428505f2b07` | `deb9342c7f7a1a29df383141885dfcb7b9492661401900837d840426e378615d` | 1521 |
| 22 | M | `tests/mockapi/support/singleflight_leader.php` | `c8d309494ece08b97120fab125df9a5dc85e97c9` | `ebc20b3a610507968becdcb4ec4e66df3de047f160c56419b31f37572b4233b1` | 2194 |

## 3. 与固定提交 tree 的对应性证明及独立复核方法

- 提取方式：对每个 `<path>` 执行 `git cat-file blob cdefc196e515a13d39a893202ac5b4ac8707a62f:<path>`，将标准输出字节原样写入 `SOURCE_REVIEW/<path>`；不读取实施工作区文件、不应用 eol/smudge 过滤器，内容为提交树 canonical 字节（LF）。
- 提取后逐项校验（执行方已做）：
  1. `git hash-object SOURCE_REVIEW/<path>` 与 `git rev-parse cdefc196e515a13d39a893202ac5b4ac8707a62f:<path>` 逐一相等：**22/22 通过**；
  2. 文件字节 SHA-256 与 `git cat-file blob` 输出 SHA-256 一致：**22/22 通过**；
  3. 本包更新到审核分支提交后，Reviewer 还可在审核分支内直接验证：`git rev-parse <审核commit>:reviewer_packets/20261225_MORRISHK_SITE_FOUNDATION_IMPL/SOURCE_REVIEW/<path>` 与上表 **Git blob SHA-1** 完全一致（无需原应用仓库即可核对 blob 同一性）。

- 独立复核命令（在审核分支工作目录的 `SOURCE_REVIEW/` 内执行）：

```bash
sha256sum -c SHA256SUMS.txt     # 预期 22/22 OK
git rev-parse HEAD:reviewer_packets/20261225_MORRISHK_SITE_FOUNDATION_IMPL/SOURCE_REVIEW/service/products/FileProductCache.php
# 输出应与上表 FileProductCache.php 行的 Git blob SHA-1 一致
```

## 4. 范围与未改动文件说明

- 本目录仅含本轮 `12f1085821125a3d1e3d65168be04bc1f2ab106d..cdefc196e515a13d39a893202ac5b4ac8707a62f` 的 22 个变更文件。上一轮 `5f2e4fd..12f1085821125a3d1e3d65168be04bc1f2ab106d` 的其余变更文件（含 F-01 的 `service/products/ProductMapper.php`、`tests/mockapi/MappingAndPublicationTest.php`）本轮**未改动**，仍为 `12f1085` / 上一轮审核提交 `ec209f3…` 的 `SOURCE_REVIEW/` 中版本；如 Reviewer 需要，可在 bundle 中核对 `12f1085`。
- `docs/implementation/WO-MORRISHK-SITE-FOUNDATION-01/SHA256SUMS.txt`（115 项）与 `evidence/codecept-mockapi.log` 属固定提交本身的内容，也按原样收录在本目录。
- 按 Reviewer 最新指示本轮**未重新上传 bundle**；包内保留的 `morrishk-site-foundation-01-12f1085-full.bundle` 对应上一轮目标 `12f1085…`（含基线 `ca9a5615…` 与完整历史）。
