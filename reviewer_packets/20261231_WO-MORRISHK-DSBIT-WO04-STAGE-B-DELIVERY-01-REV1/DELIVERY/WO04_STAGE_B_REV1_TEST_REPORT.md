# WO-04 阶段 B REV1 测试报告

## 1. 测试环境

| 项目 | 值 |
|---|---|
| 日期 | 2026-12-31（Asia/Shanghai） |
| 工作目录 | `E:\workspace\.scratch\dsbit-admin-wo03-s2-api01-04\admin` |
| Python | 3.13.15（`D:\Program Files (x86)\python\python.exe`） |
| pytest | 9.2.0，anyio 4.15.1 |
| 被测提交 | `fb95a1a1e0b1846f8a9911855812146ce4d6fafe`（父提交 `5cd3ed71db34ebcc17698bf24b361baff313acdf`，分支 `feat/wo-morrishk-dsbit-wo04-stage-b-local`） |
| 测试数据 | 仅 `InMemoryAdminStore` 合成数据与 `LocalSyntheticTokenVerifier` 合成 token；无数据库、无网络、无真实认证、无真实文件读取 |

## 2. 执行结果

| # | 命令 | 结果 | 退出码 | 原始日志 |
|---|---|---|---|---|
| 1 | `python -m pytest tests/business_read/test_wo04_local_api.py -o addopts= -v` | `21 passed, 1 warning in 2.33s` | 0 | `RAW_LOGS/WO04_STAGE_B_REV1_TARGETED_TEST.log` |
| 2 | `python -m pytest tests/business_read -o addopts= -q` | `49 passed, 1 warning in 5.62s` | 0 | `RAW_LOGS/WO04_STAGE_B_REV1_BUSINESS_READ_TEST.log` |
| 3 | `python -m pytest tests -o addopts= -q --deselect <11 个既有 PostgreSQL 测试>` | `174 passed, 11 deselected, 1 warning in 61.36s` | 0 | `RAW_LOGS/WO04_STAGE_B_REV1_NON_DB_TEST.log` |
| 4 | `python -m compileall -q src\dsbit_admin tests\wo04_helpers.py tests\business_read\test_wo04_local_api.py` | 无错误，日志记录 `COMPILEALL_EXIT=0` | 0 | `RAW_LOGS/WO04_STAGE_B_REV1_COMPILEALL.log` |

说明：

- 唯一 warning 为 `StarletteDeprecationWarning: Using httpx with starlette.testclient is deprecated; install httpx2 instead.`，来自既有 FastAPI TestClient 使用方式，不是失败。
- 11 个既有 PostgreSQL 集成测试按 S2 记录显式 deselect，未执行；完整测试名清单见 `COMMANDS_AND_EXIT_CODES_REV1.txt`。真实数据库仍为 `NOT_GRANTED`。
- 非 PostgreSQL 全量套件包含 S2 既有 153 个测试 + REV1 后共 21 个 WO-04 测试 = 174 passed。

## 3. REV1 变更覆盖

| 测试/断言 | 覆盖内容 |
|---|---|
| `test_qc_warning_count_always_null_in_local_stage`（新增） | 对 `current_pass_warn`、`current_pass`、`hist_1`、`hist_2`、`hist_emptywarn`、`arch` 的 API-05 响应及 `VER-HIST` 历史列表逐项断言：非空 `qc_summary` 的 `warning_count is None`、`warnings == []`、无原始 warning/敏感字段泄露 |
| `test_api05_projection_field_whitelist_and_qc_fail_closed`（更新） | `PASS_WITH_WARNINGS` 且存在 manifest/非空原始 warning 时，`warning_count` 仍为 `null`；响应字段集合与敏感字段断言保持通过 |
| `test_api05_qc_and_nullable_fields`（更新） | `PASS`、`FAILED`、`RUNNING`、无 QC 状态各场景中，非空 `qc_summary` 的 `warning_count` 为 `null`；`FAILED`/`RUNNING`/无 QC 的 `qc_summary` 仍为 `null` |
| `test_api05_admin_history_and_archived_visibility_vs_normal_bff`（更新） | 历史/归档 Run 的 `warning_count` 均为 `null`，普通/Admin 可见性边界保持不变 |
| `test_history_list_admin_projection_order_and_filters`（更新） | 历史列表项 `warning_count` 均为 `null`，排序、过滤与可见性保持不变 |

## 4. 未执行/不在范围内

- 未运行 11 个 PostgreSQL 集成测试；未连接真实 PostgreSQL 或执行任何 DB/ACL/Role 操作。
- 未执行 OAuth/Keycloak/JWKS、真实网络调用、真实 Artifact 文件读取/下载/完整性校验、真实 API 联调、部署验证。
- 本地合成认证与内存存储结果不得表述为真实数据库或生产集成结果。
