# SOURCE_REVIEW 源码审查包清单 — WO-MORRISHK-SITE-FOUNDATION-01（F-01/F-02/F-03 修正轮）

> 用途：供独立 Reviewer 直接逐文件复核 F-01 / F-02 / F-03 的实现。本目录是固定提交 `12f1085…` 的 **Git tree 对象内容的普通文本副本**，按实施仓库原路径保存，**不是工作区当前文件的拷贝**。

## 1. 固定提交信息

| 项目 | 值 |
|---|---|
| 目标 commit | `12f1085821125a3d1e3d65168be04bc1f2ab106d` |
| 目标 tree | `68d0bae13637e360974dafdab23108edae07aa6d` |
| 父提交（上一轮复核目标） | `5f2e4fd9482e5052c72bd66d7af131db246a2246` |
| 应用基线 commit | `ca9a5615fe24c5882eae6e8286b0073e8afe4524` |
| 实施分支 | `feat/20261225-morrishk-site-foundation-01` |
| 本包文件数 | 32（M 24 / A 8），即 `5f2e4fd..12f1085` 全部变更文件 |
| tree 对应校验 | 32/32 PASS（`git hash-object` == `git rev-parse 12f1085…:<path>`） |

## 2. 文件清单（状态 / 原路径 / Git blob SHA-1 / SHA-256 / 字节）

| # | 状态 | 路径（相对实施仓库根，即本目录内相对路径） | Git blob SHA-1 | SHA-256 | 字节 |
|---:|---|---|---|---|---:|
| 1 | M | `config/api.php` | `2b25ea9214d6f1c99c7171ba8df1f9451c7f946c` | `dd0d45c91e76d7501e8b015ed4ae7584d267ed54d9886344a3d0c1aa1f31a8cb` | 3616 |
| 2 | M | `controllers/api/v1/InquiryController.php` | `82943dcf1e4015a14011ee4ffae882fccfc579d3` | `b06f9912e9fc38e05f18f9d3a0a8afd4509701fdf9ee4324da74bfde18f918ee` | 5712 |
| 3 | M | `docs/implementation/WO-MORRISHK-SITE-FOUNDATION-01/ACCEPTANCE_REPORT.md` | `2c7ca5e03409e8a8a96e5c2b775097a553757d55` | `17db24443a7ab5191d71e3b9bd7b8d865c7ae616152a6d4b28263ff782e0301a` | 17403 |
| 4 | M | `docs/implementation/WO-MORRISHK-SITE-FOUNDATION-01/DATA_DICTIONARY.md` | `e40bec3be93ccf1264ba163d0ca94f7b55143296` | `ba120accacb3d1d7905224a794f8349cb18a65753c300be194447121a61db310` | 12011 |
| 5 | M | `docs/implementation/WO-MORRISHK-SITE-FOUNDATION-01/RUNBOOK.md` | `3acac9cfd936ba85b7f8acc90f32b67080d2487e` | `be58838d55a38594482a6b26fcfb17cec615f1563ff53d2db1e9607469364821` | 10855 |
| 6 | M | `docs/implementation/WO-MORRISHK-SITE-FOUNDATION-01/SHA256SUMS.txt` | `231ef4288bb1ee85c9cb45c8072f3440bf175379` | `dc1fdeb97891df8dd4ce86ce82f47781841d1b91dc2dfe6fcfb3990680dad0b0` | 12771 |
| 7 | M | `docs/implementation/WO-MORRISHK-SITE-FOUNDATION-01/SYNTHETIC_PUBLICATION_POLICY.md` | `ff1dc87b8a94cc31dd3a54b86ceb114479fedca8` | `3a9e7e68b76568a051942dc93a8a47bf386a58dc5c7d167f61f0f40920a201ce` | 7157 |
| 8 | A | `docs/implementation/WO-MORRISHK-SITE-FOUNDATION-01/evidence/codecept-mockapi.log` | `c23780958108abbfa9ce846200ba3e6690519aff` | `7f653bc270f2ceabdd97a2dc0ab8b190b33b1fc6bfc8b47a80940319924e173a` | 4763 |
| 9 | M | `docs/implementation/WO-MORRISHK-SITE-FOUNDATION-01/evidence/e2e-dsbit-verify.log` | `4c1dc2318493c49c6df634edc0a72d4410ec5a66` | `8677e61cf2ba22693901122af4da7600883a80f46de035ec1169a87b5b068d0d` | 360 |
| 10 | M | `docs/implementation/WO-MORRISHK-SITE-FOUNDATION-01/evidence/e2e-real-verify.log` | `e2773a727dba0cc76baf431c8083254d5e701b53` | `bd6c48d19951b8c0bfe6c7282f10551f46f44a9c83ffd5a50ff1090dc29eac6d` | 2942 |
| 11 | M | `docs/implementation/WO-MORRISHK-SITE-FOUNDATION-01/evidence/e2e-timeout-verify.log` | `298084d30d95f29267e0ff6d37153bc5b337c0d0` | `9b815dc8143eb0c8f13af57ac96b045759398b8d86d4130bbd74a245dae09c3d` | 697 |
| 12 | A | `service/products/ArrayInquiryStore.php` | `829c7ff78e4afc1449b8c7e5b354c5addf2ca3f8` | `3ab7acb3004d0dd4aabe6bcc198ed925d5f93c36498a5928c2afe50d50032b53` | 582 |
| 13 | M | `service/products/ArrayProductCache.php` | `1b4814ebaa3ed82700e566bcb1e6387639870cd2` | `5ac787b4f8bb4b3fedbe69b7de775d7b5fadd6046914a6519580977f64ea4379` | 2198 |
| 14 | A | `service/products/CacheInquiryStore.php` | `4e3c1655ef1e05e877352b7740085780cf8b4e76` | `fd6b95674474a845e75923ceca96b4ecf32039f380e2259b9e22565044c2e361` | 872 |
| 15 | M | `service/products/FileProductCache.php` | `45f4842b39da87f19bded91e6c6e624e2787bc70` | `5a38aa77abed2dd8e5b6089b8c80e735cce32593ddda54d157a27d39f3dc1f90` | 2739 |
| 16 | A | `service/products/InquiryConflictException.php` | `5602091d39f2169c822ee9c0f74bcb87f4074157` | `57a5103e6a3d852675bc01b93117af593d4144880eaa62e9d75ccd037d0fd09c` | 602 |
| 17 | A | `service/products/InquiryStore.php` | `b664c33aa58a68e39558520253bd2aabce2628a3` | `3b69078a9a873f4d59e56cfb758fa159606bbe41bcb8850c95dfd3268f8ab33c` | 469 |
| 18 | M | `service/products/MockInquiryService.php` | `38cd5a21e885d5d50a2f970e9fabebccb67a40e6` | `0ce03864c221d4f72ff8fe271cb42555e647b96c6ea21da042122c0ad13100ec` | 5563 |
| 19 | M | `service/products/NullProductCache.php` | `894b37483f5157e9ceb577b28a8f2f2a35ebb257` | `3184ec19558d465dfbd3db6f246cd7fd5074fa07ee4853d7581163ddea2a52c7` | 749 |
| 20 | M | `service/products/ProductCache.php` | `b49867caeec2fe315652359c188284bc1a9df0ea` | `dda5a8cd297879a100c9d78d1fa97f696efbaa49336afcddd0825467c80d58be` | 895 |
| 21 | M | `service/products/ProductMapper.php` | `46af860250fee698ea0ee0ad96683753426b14ab` | `d62e1e12c1c9930737642b2237c482e94b910b8e6312e9e7612d1d45941d4147` | 1963 |
| 22 | M | `service/products/ProductServiceFactory.php` | `f2038ce9f4e771e56019021a02c58e404173802b` | `626e00fb848fdcfd35f8b33734489f71adf79a07d0740c86e3cc43b50b3a2efa` | 2228 |
| 23 | M | `service/products/ProductViewService.php` | `ff9df770465ecbdfb57734842a074a7323ab6e08` | `06c565bc68f0748faa5dca2e099e02bbe8b8ffaae2e3d1984c996a91ffb417d5` | 11957 |
| 24 | M | `service/products/ProviderErrorMapper.php` | `4760e865bbb336b61660ab1d5311e60d97178f2c` | `36b006448d64c96670ddc8c05d82c6e4dd6e276ca8cc125e78205bc2c4b6408b` | 3567 |
| 25 | M | `tests/mockapi/CacheAndLogSecurityTest.php` | `6df437af817a475207cef1ee1bb966bf891a8f68` | `5998a9489a537c6b44f21aa4f1651bfc1c559b7a2ada5606e655617ebb9cfb66` | 7503 |
| 26 | M | `tests/mockapi/HttpApiContractTest.php` | `266be7f4e7c6a30075a6a492b8c5d32a23a5b2b7` | `a2bbe5a99df8394057478e5d4dc14a220ee4e70eec9907e726686a0b6540948f` | 19145 |
| 27 | A | `tests/mockapi/InquiryIdempotencyTest.php` | `75858ad9a2811d5a955ccd709406b798454cbdc7` | `fa48041efce1dd25bdf19bc31249bdd8486f4e3cf24113c3655c8ca26aed8f75` | 8323 |
| 28 | M | `tests/mockapi/MappingAndPublicationTest.php` | `1ffc3cb0a504797b80e6402dc616371bea50f1ac` | `d48dc83e5c0525a48fe2100e4081107b759508bcbe7ee233b79f0e9717b25762` | 16821 |
| 29 | M | `tests/mockapi/ProviderSafetyAndBudgetTest.php` | `fcfd64fcce55c72de847b8b2c4724e9495a50197` | `3f2e671ffd78d14d870f9508b731ad46764d9a83cdcdd9e0bb2be27a7cd33e5b` | 7213 |
| 30 | A | `tests/mockapi/SingleFlightAndLockTest.php` | `f17f4adb6e492960eec5203f2c419c006d8387cc` | `4f8f76833ef7edd6846730394e688dd1ec2f58d5349efc414af04f9a3c10bb56` | 16163 |
| 31 | A | `tests/mockapi/support/singleflight_leader.php` | `867a99b411bd441d18df5139693e3252bb54deec` | `8e39d17480d81859240c1603c16eabfff47b410d12fbbcd8a9bddb8e8872079a` | 2103 |
| 32 | M | `tools/e2e-verify.php` | `1f96af0488f360c1e44a72832d9e8b950274b597` | `80c3b39afacf538947f26c4c0e94f579813530f6b88b04fee226453f06f9cc1f` | 13956 |

## 3. 提取方式与与固定提交 tree 的对应性

- 提取方式：`git cat-file blob 12f1085…:<path> > SOURCE_REVIEW/<path>`，直接读取提交对象中的 blob，**不读取工作区、不应用 smudge/eol 过滤器**；因此文件字节与提交树中存储的 canonical 内容完全一致（LF）。
- 逐项校验：对每个文件执行 `git hash-object SOURCE_REVIEW/<path>`，结果与 `git rev-parse 12f1085…:<path>`（该路径在目标 tree 中的 blob 对象 ID）逐一相等，32/32 通过；表中 SHA-256 由执行方按文件字节复算。
- 独立复核命令（在本目录执行）：

```bash
cd <审核分支>/reviewer_packets/20261225_MORRISHK_SITE_FOUNDATION_IMPL/SOURCE_REVIEW
sha256sum -c SHA256SUMS.txt      # 预期 32/32 OK
```

- 与 Git tree 比对（在任一含 `12f1085…` 的仓库或 bundle 克隆中，将本目录文件当作工作区外的独立副本）：

```bash
git rev-parse 12f1085…^{tree}   # 68d0bae13637e360974dafdab23108edae07aa6d
git rev-parse 12f1085…:<path>   # 与本表 Git blob SHA-1 一致
```

- 范围说明：本目录仅收录 `5f2e4fd..12f1085` 差异内的 32 个文件（PHP 源码、测试、配置、文档与证据日志），其余未变更文件以固定提交 tree 或完整 bundle 为准。其中 `docs/implementation/WO-MORRISHK-SITE-FOUNDATION-01/SHA256SUMS.txt` 与 `evidence/*.log` 也按提交树原样收录（其内容属于固定提交本身）。
- 行尾：本目录所有文件均为提交树中的 LF 字节；审核仓库 `.gitattributes` 的 `* text=auto eol=lf` 不会改变其内容。
