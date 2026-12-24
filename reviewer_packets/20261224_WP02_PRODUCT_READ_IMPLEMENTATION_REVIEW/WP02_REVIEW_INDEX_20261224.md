# WP-02 product.read 实现独立复核包（索引）

| 字段 | 内容 |
|---|---|
| 包性质 | 独立 Reviewer 只读复核包；不是验收结论，不构成推送或部署授权 |
| 编制日期 | 2026-12-24（Asia/Shanghai） |
| 审查对象 | 应用仓库提交 `fae096862f8e0a9a7fa10eafff41de5ece72e31e` |
| 应用仓库基线 | `818bcadfbf056337df2c2c598c24ac6689415c46`（`fae0968` 的父提交） |
| 应用仓库本地分支 | `feat/product-read-wp02-20261224`（未推送远端） |
| Owner 授权记录 | 审核仓库提交 `dd2366f960a23a73bbd3ad6bb1eb82dc7f4eb51f`，路径 `reviewer_packets/20261224_OWNER_IMPLEMENTATION_AUTHORIZATION_WP02/OWNER_IMPLEMENTATION_AUTHORIZATION_WP02_PRODUCT_READ_20261224.md`；副本随包附带，SHA-256 `99d5e0b730dd9e069ab137121a8a63db4c2ad55790aeff72a32e97fb661bc6cf` |

## 当前状态

```text
WP02_IMPLEMENTATION     = LOCALLY_COMMITTED
WP02_REVIEW             = PENDING
APPLICATION_REMOTE_PUSH = NOT_DONE
KEYCLOAK_DEPLOYMENT     = NOT_AUTHORIZED / NOT_DONE
PRODUCTION_INTEGRATION  = NOT_DONE
PRODUCT_READ            = NOT_READY
```

## 包内文件

| 文件 | 用途 |
|---|---|
| `WP02_APPLICATION_COMMIT_METADATA.txt` | 应用仓库基线/审查提交、tree/parent、提交信息、diff stat、提交后工作树状态 |
| `WP02_FULL_DIFF_818bcad_to_fae0968.patch` | `git diff 818bcad fae0968` 完整差异（21 个文件） |
| `WP02_CHANGED_FILES_SHA256.txt` | `fae0968` 提交中每个变更/新增文件按 git blob 原始字节计算的 SHA-256 |
| `OWNER_IMPLEMENTATION_AUTHORIZATION_WP02_PRODUCT_READ_20261224.md` | Owner 授权记录副本（源 `dd2366f`） |
| `WP02_TEST_NEW_TESTS_OUTPUT.txt` | 干净 detached worktree（`fae0968`）上 WP-02 新增测试输出 |
| `WP02_TEST_PRODUCT_READ_OUTPUT.txt` | 干净 detached worktree 上全部 product.read 相关测试输出 |
| `WP02_TEST_FULL_SUITE_OUTPUT.txt` | 干净 detached worktree 上完整测试套件输出 |
| `WP02_PIPELINE_HASH_PROVENANCE.txt` | 既有 `test_a1_10_pipeline_py_is_byte_identical_to_the_authorised_snapshot` 失败归因证据 |
| `WP02_DATABASE_ROLE_AND_READONLY_EVIDENCE.txt` | 本地隔离 PostgreSQL 测试库角色属性、表权限、只读事务与写入拦截实测 |
| `WP02_REVIEW_FOCUS_DISCLOSURE_20261224.md` | 执行侧对 JWKS/D-15 审计/数据库边界等复核重点的披露 |
| `SHA256SUMS.txt` | 上述全部文件的 SHA-256 清单（本文件不在自身清单内） |

## 测试证据摘要（来源：`fae0968` 干净 detached worktree）

| 测试运行 | 结果 |
|---|---|
| WP-02 新增测试 | **61 passed**，exit 0 |
| 全部 product.read 相关测试 | **288 passed**，exit 0 |
| 完整测试套件 | **1080 passed, 21 skipped, 2 xfailed, 1 failed**，exit 1 |

说明：先前在脏工作树运行的 product.read 计数包含既有未提交的 `tests/integration/test_product_read_request_validation.py` 修改，因此不是 `fae0968` 的干净提交证据；本包以干净 detached worktree 的结果为准。该既有未提交修改、`aq_product_read_review.patch` 与未跟踪目录均未纳入 `fae0968`。

## 既有失败归因（只读核查）

- 失败测试：`tests/unit/test_assembly.py::test_a1_10_pipeline_py_is_byte_identical_to_the_authorised_snapshot`
- 预期哈希：`3394bb66e94c000fd726d466cb5c56ab6a0747c9bcfdfee3f44684a11d4bef0a`（见 `docs/PHASE1_4_S2B_A3_W1_EVIDENCE.md:286,317,392` 与 `reviewer/p0_2_dc_decision_20261125/P0_2_OWNER_DECISION_EVIDENCE_PACKET.md:330,339,340`）
- `818bcad` 与 `fae0968` 的 `src/icpdf/parser/pipeline.py` git blob OID 均为 `9eae913533c31769b54e4a31c084064cfd33dbc6`，两提交间 diff 为空。
- git blob 原始 LF 字节 SHA-256 正好等于预期值；Windows 工作树检出时被转换为 CRLF（198 处），`Path.read_bytes()` 读取的是 CRLF 字节，得到 `86c005...`，因此该测试在 Windows 检出上失败。该失败先于 WP-02 存在，本次未修改 `pipeline.py`。

## Reviewer 重点复核入口

- JWT/JWKS：`src/icpdf/api/jwt_verifier.py`；测试 `tests/unit/test_product_read_jwt_verifier.py`
- 服务入口与配置：`src/icpdf/api/server.py`、`src/icpdf/api/config.py`、`src/icpdf/api/app.py`
- PostgreSQL 只读访问：`src/icpdf/api/postgres_repository.py`、`src/icpdf/api/migrations/001_product_read_schema.sql`；测试 `tests/integration/test_product_read_postgres_repository.py`
- D-15 审计：`src/icpdf/api/audit.py`、`src/icpdf/api/handlers.py`；测试 `tests/integration/test_product_read_audit.py`
- 独立进程端到端：`tests/integration/test_product_read_postgres_e2e.py`

请独立判断授权范围、实际差异、安全边界与测试证据是否充分；本包不预设 `PASS`，也不授权任何修正、推送、Keycloak 部署或生产集成。