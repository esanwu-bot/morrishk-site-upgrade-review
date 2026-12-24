# WP-02 product.read 修正独立复核包（索引）

| 字段 | 内容 |
|---|---|
| 包性质 | 针对上一轮 `CHANGES_REQUIRED`（审核包 `dc50a74`）的修正再复核包；不是验收结论 |
| 编制日期 | 2026-12-24（Asia/Shanghai） |
| 审查对象 | 应用仓库提交 `1bdefc67e72ce52889e7fdfc13b8022228887620` |
| 修正父提交 / 原审查对象 | `fae096862f8e0a9a7fa10eafff41de5ece72e31e` |
| 应用仓库基线 | `818bcadfbf056337df2c2c598c24ac6689415c46` |
| 应用仓库本地分支 | `feat/product-read-wp02-20261224`（未推送远端） |
| Owner 授权记录 | 审核仓库提交 `dd2366f960a23a73bbd3ad6bb1eb82dc7f4eb51f`，副本随包附带，SHA-256 `99d5e0b730dd9e069ab137121a8a63db4c2ad55790aeff72a32e97fb661bc6cf` |

## 当前状态

```text
WP02_IMPLEMENTATION     = LOCALLY_COMMITTED (correction 1bdefc6)
WP02_REVIEW             = PENDING (re-review requested)
APPLICATION_REMOTE_PUSH = NOT_DONE
KEYCLOAK_DEPLOYMENT     = NOT_AUTHORIZED / NOT_DONE
PRODUCTION_INTEGRATION  = NOT_DONE
PRODUCT_READ            = NOT_READY
```

## 对上一轮两项阻塞项的修正结论（执行侧陈述，待独立复核）

| 复核项 | 修正 |
|---|---|
| 数据库连接未限制为本机 | `validate_database_url()` 解析实际 PostgreSQL conninfo 参数：`host` 仅限 `127.0.0.1`/`localhost`/`::1`，`hostaddr` 仅限 `127.0.0.1`/`::1`，必须提供主机，拒绝 `service` 参数，并固定隔离测试库名 `icpdf_wp02_test`；远程主机、远程 `hostaddr`、查询参数覆盖、`service`、错误库名均在配置/启动阶段被拒绝 |
| 审计写入失败仍返回成功 | 成功读取先通过 `_emit_required_audit()` 写入并 `fsync` 审计记录；写入失败返回既有空体 HTTP 500 内部错误路径，不返回产品数据，并输出固定字段的脱敏运维错误日志；新增 ExplodingSink 和真实 JSONL 写入失败两类负向测试 |

详细说明见 `WP02_CORRECTION_SCOPE_AND_CHANGE_SUMMARY_20261224.md`。

## 包内文件

| 文件 | 用途 |
|---|---|
| `WP02_APPLICATION_COMMIT_METADATA.txt` | 修正提交元数据、累计与修正 diff stat、提交后工作树状态 |
| `WP02_CORRECTION_SCOPE_AND_CHANGE_SUMMARY_20261224.md` | 两项阻塞项的修正说明、边界披露与测试覆盖 |
| `WP02_CORRECTION_DIFF_fae0968_to_1bdefc6.patch` | 相对上一审查提交的定向修正 diff（9 文件） |
| `WP02_FULL_DIFF_818bcad_to_1bdefc6.patch` | 相对基线的累计完整 diff（21 文件） |
| `WP02_CHANGED_FILES_SHA256.txt` | 累计 diff 涉及文件在 `1bdefc6` 的 git blob SHA-256 |
| `WP02_CORRECTION_CHANGED_FILES_SHA256.txt` | 本次修正涉及 9 个文件在 `1bdefc6` 的 git blob SHA-256 |
| `OWNER_IMPLEMENTATION_AUTHORIZATION_WP02_PRODUCT_READ_20261224.md` | Owner 授权记录副本（源 `dd2366f`） |
| `WP02_TEST_NEW_TESTS_OUTPUT.txt` | `1bdefc6` 干净 detached worktree 上 WP-02 新增测试输出（80 passed） |
| `WP02_TEST_PRODUCT_READ_OUTPUT.txt` | 干净 worktree 上全部 product.read 测试输出（307 passed） |
| `WP02_TEST_FULL_SUITE_OUTPUT.txt` | 干净 worktree 上完整测试套件输出（1 既有失败，1099 passed） |
| `WP02_PIPELINE_HASH_PROVENANCE.txt` | 既有 pipeline 哈希失败归因（三提交 blob 未变） |
| `WP02_DATABASE_ROLE_AND_READONLY_EVIDENCE.txt` | 本地合成测试库角色与只读事务证据（角色 owner 状态未变） |
| `SHA256SUMS.txt` | 上述全部文件的 SHA-256 清单（不含本文件） |

## Reviewer 重点复核入口

- 数据库边界：`WP02_CORRECTION_DIFF_fae0968_to_1bdefc6.patch` 中 `src/icpdf/api/postgres_repository.py`；对应负向测试在 `tests/integration/test_product_read_postgres_repository.py`、`tests/unit/test_product_read_config.py`、`tests/integration/test_product_read_postgres_e2e.py`。
- 审计可靠性：`WP02_CORRECTION_DIFF_fae0968_to_1bdefc6.patch` 中 `src/icpdf/api/handlers.py`、`src/icpdf/api/audit.py`；负向测试在 `tests/integration/test_product_read_audit.py`。
- 应用仓库仍仅在本地，未推送远端；本包不授权或要求 Reviewer 修改、部署或连接真实环境。

## 测试结果摘要

| 测试运行 | 结果 |
|---|---|
| WP-02 新增测试 | **80 passed**，exit 0 |
| 全部 product.read 测试 | **307 passed**，exit 0 |
| 完整测试套件 | **1099 passed, 21 skipped, 2 xfailed, 1 failed**，exit 1 |

既有失败仍为 `tests/unit/test_assembly.py::test_a1_10_pipeline_py_is_byte_identical_to_the_authorised_snapshot`（Windows 工作树 CRLF 检出转换，`pipeline.py` Git blob 未变，非 WP-02 引入）。

## 保留的非阻塞披露

- 本地合成测试角色 `icpdf_wp02_test_role` 仍为测试库/表 owner，具备写权限；只读事务约束有效，但角色级最小权限未建立。
- 非成功响应路径的审计 Sink 写入失败仍保留契约响应并输出脱敏运维错误日志；本次仅按复核要求将成功读取路径改为 fail-closed。
- `create_app()` 在未注入审计 Sink 时仍不产生审计（既有契约测试默认）；真实本地服务入口始终注入 `JsonLineAuditSink`。
- JWKS 故障对外 HTTP 形态仍属 Owner 未决项，未擅自冻结新契约。