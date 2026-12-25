# F-02 租约边界修正源码审查包（SOURCE_REVIEW）

本目录只包含**本轮（R4，`cdefc196e515a13d39a893202ac5b4ac8707a62f` → `fd25ab5811f9111c24cfd9f7309bcb171f68dbf9`）**发生变更的 15 个文件完整原文，全部按原仓库相对路径保存。

## 1. 固定提交与树标识

- 目标实施 commit：`fd25ab5811f9111c24cfd9f7309bcb171f68dbf9`
- 目标 tree：`7135c7b938587b04acd502377651151589339c4b`
- 父提交（上一轮 R3 目标）：`cdefc196e515a13d39a893202ac5b4ac8707a62f`
- 原始应用基线 commit：`ca9a5615fe24c5882eae6e8286b0073e8afe4524`
- 实施分支：`feat/20261225-morrishk-site-foundation-01`（未 push、未合并 `main`）
- 审核资料分支：`review/20261225-morrishk-site-foundation-impl`

## 2. 来源与对应性（关键）

- 所有文件内容均通过 `git cat-file blob fd25ab5811f9111c24cfd9f7309bcb171f68dbf9:<path>` 从固定提交对象直接读取（非工作区拷贝、不经过 eol/smudge 过滤，canonical LF 字节）。
- 提取后逐文件执行 `git hash-object --stdin` 与 `git rev-parse fd25ab5811f9111c24cfd9f7309bcb171f68dbf9:<path>` 对比，15/15 完全一致。
- **范围说明**：Reviewer 已 PASS 关闭的 **F-01 文件本轮零改动**（自 `12f1085` 起未变），Reviewer 已 PASS 关闭的 **F-03 代码文件本轮零改动**（自 `cdefc19` 起未变，如 `MockInquiryService.php`、`CacheInquiryStore.php`、`InquiryStore.php`、`InquiryConcurrencyTest.php`、`InquiryController.php`、`ProviderErrorMapper.php` 等）；因此本目录仅含本轮 R4 的 15 个变更文件，可在审核分支 git 历史（`3ce0304` / `ec209f3`）与只读审核目录中对照未变更文件。按 Reviewer 指示未重新上传完整 bundle，包内既有 `morrishk-site-foundation-01-12f1085-full.bundle` 保留原样未变。

## 3. 文件清单（含 Git blob SHA-1 与 SHA-256）

| 状态 | 原路径 | Git blob SHA-1 | SHA-256 | 字节数 |
|---|---|---|---|---|
| M | `docs/implementation/WO-MORRISHK-SITE-FOUNDATION-01/ACCEPTANCE_REPORT.md` | `b59133b8ec4c8841881b4edabfeb8a583e363348` | `8d7a518d228aaf030e12dcc1c29b21742f435b663ccfc3d86d816488c3d93d43` | 22354 |
| M | `docs/implementation/WO-MORRISHK-SITE-FOUNDATION-01/DATA_DICTIONARY.md` | `406f19b9a5c4ba54dc1162ad0d6b9e0fcb45e1b4` | `888fd02e4db8145938bb56c647a48328167226ba53a184bdffcd62c8d67e4ea5` | 13397 |
| M | `docs/implementation/WO-MORRISHK-SITE-FOUNDATION-01/RUNBOOK.md` | `9c723be2d7268b7a2a3432559e8a40b19110759d` | `7ed6d123520ffc88862948bf71dc20389440c3fb5d24288e56dc250beabbab2e` | 12052 |
| M | `docs/implementation/WO-MORRISHK-SITE-FOUNDATION-01/SHA256SUMS.txt` | `5cd83c34688b4f31e3f4a28e7c3fb71fdefcf008` | `53e16a442766585110efc9aaf5e364eac94569a9efb89bccf46007e762776cf8` | 13206 |
| M | `docs/implementation/WO-MORRISHK-SITE-FOUNDATION-01/SYNTHETIC_PUBLICATION_POLICY.md` | `99a70b2f681aa5df753b4558c3f48c03401fa062` | `de6dcc8ca277736c708344146c56220bb81ecfc364d3cbb3fb91866ff5a1eb2c` | 7717 |
| M | `docs/implementation/WO-MORRISHK-SITE-FOUNDATION-01/evidence/codecept-mockapi.log` | `061c07ff4e81a141eaff6c4a1cd7ed8cd1f2746a` | `365a8276e8b6714021cda0774d5df916887f386a0ba4837c68a1391bbee3528a` | 8142 |
| M | `service/products/ArrayProductCache.php` | `d1c26585209a3abb3a3d0cca305709678f4ad5e0` | `e79cc63933e545f22577ea3818bb49c7fa68e08b563ea817dbbb26e0d0a5b42f` | 2344 |
| M | `service/products/FileProductCache.php` | `e320bfe7de4cd7d3c6a946aa90feb73242ea0e0b` | `c67b932fc811d140f332fc1e0860984c0d863ca0a9c91ff15d776c6f30a0d02a` | 8494 |
| M | `service/products/ProductCache.php` | `57746ed95cf7caf25e581efd4a701239db037268` | `66a2affe39e84b38a9011a385e94a131117ad59b02ea8916d68a86b2903a9792` | 1318 |
| M | `service/products/ProductServiceFactory.php` | `07d1cfd065dd6859e5497ee9830517660f81d0bf` | `3b239ee59df9f2ec3940ed60943202b9351331a2bbb2931b331d02984605f178` | 2696 |
| M | `service/products/ProductViewService.php` | `7b7f734ff8ea18667d9fa305e2f0e4fc599c90d7` | `6dd969653cd1e863c1cf22403ce73f044ed6c55ed906640f9e7548ac90da97bd` | 13806 |
| M | `tests/mockapi/SingleFlightAndLockTest.php` | `c0e630db34f71eb135bbaeef535e992f666aecd3` | `29b9ef9939ee0d3527b623c7e40983c1ee40804e087ba526e1fc280131da3d20` | 40430 |
| A | `tests/mockapi/support/lock_crash_holder.php` | `616d633d5b09d8ed5c520f384578183f6f4e821e` | `70dbd9ae085d82872550cc4348db8b0aab32dac9bfedf4f2969f716fc404b2a3` | 996 |
| M | `tests/mockapi/support/lock_release_pause.php` | `38cfdc868ed0dde1d57f69c47d12f5ac6136544a` | `674ca29346fc01d6595171b4a1283d6a5c0e44fe378be58c072a0cec8df1feab` | 1535 |
| M | `tests/mockapi/support/singleflight_leader.php` | `bbcecc568e91186a0371d1e899ad1d605695904f` | `5ecf30fab33b3ccc7f9894bb4e0b34f9ac4cbc51a630518c9ee28492ffb1fdd6` | 5128 |

## 4. Reviewer 复核命令

```bash
# 1) 在审核分支本目录校验 SHA-256（15 项）
cd SOURCE_REVIEW && sha256sum -c SHA256SUMS.txt
# 2) 在审核分支提交树内直接核对 blob SHA 与上表一致（无需原应用仓库对象）
git rev-parse HEAD:reviewer_packets/20261225_MORRISHK_SITE_FOUNDATION_IMPL/SOURCE_REVIEW/<path>
# 3) 若有实施仓库只读对象访问，与目标提交树 blob 对照
git rev-parse fd25ab5811f9111c24cfd9f7309bcb171f68dbf9:<path>
```
