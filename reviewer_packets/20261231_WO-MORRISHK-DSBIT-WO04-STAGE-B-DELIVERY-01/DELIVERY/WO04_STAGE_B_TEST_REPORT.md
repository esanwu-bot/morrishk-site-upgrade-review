# WO-04 阶段 B 测试报告

## 1. 测试环境

| 项目 | 值 |
|---|---|
| 日期 | 2026-12-31（Asia/Shanghai） |
| 工作目录 | `E:\workspace\.scratch\dsbit-admin-wo03-s2-api01-04\admin` |
| Python | 3.13.15（`D:\Program Files (x86)\python\python.exe`） |
| pytest | 9.2.0，anyio 4.15.1 |
| 被测提交 | `5cd3ed71db34ebcc17698bf24b361baff313acdf`（分支 `feat/wo-morrishk-dsbit-wo04-stage-b-local`） |
| 测试数据 | 仅 `InMemoryAdminStore` 合成数据与 `LocalSyntheticTokenVerifier` 合成 token；无数据库、无网络、无真实认证、无真实文件读取 |

## 2. 执行结果

| # | 命令 | 结果 | 退出码 | 原始日志 |
|---|---|---|---|---|
| 1 | `python -m pytest tests/business_read/test_wo04_local_api.py -o addopts= -v` | `20 passed, 1 warning in 2.29s` | 0 | `RAW_LOGS/WO04_STAGE_B_TARGETED_TEST.log` |
| 2 | `python -m pytest tests/business_read -o addopts= -q` | `48 passed, 1 warning in 5.27s` | 0 | `RAW_LOGS/WO04_STAGE_B_BUSINESS_READ_TEST.log` |
| 3 | `python -m pytest tests -o addopts= -q --deselect <11 个既有 PostgreSQL 测试>` | `173 passed, 11 deselected, 1 warning in 51.48s` | 0 | `RAW_LOGS/WO04_STAGE_B_NON_DB_TEST.log` |
| 4 | `python -m compileall -q src\dsbit_admin tests\wo04_helpers.py tests\business_read\test_wo04_local_api.py` | 无错误，日志记录 `COMPILEALL_EXIT=0` | 0 | `RAW_LOGS/WO04_STAGE_B_COMPILEALL.log` |

说明：

- 唯一 warning 为 `StarletteDeprecationWarning: Using httpx with starlette.testclient is deprecated; install httpx2 instead.`，来自既有 FastAPI TestClient 使用方式，不是失败。
- 11 个既有 PostgreSQL 集成测试按 S2 记录显式 deselect，未执行；完整测试名清单见 `COMMANDS_AND_EXIT_CODES.txt`。真实数据库仍为 `NOT_GRANTED`。
- 非 PostgreSQL 全量套件包含 S2 既有 153 个测试 + 本次新增 20 个 WO-04 测试 = 173 passed；其中包含既有边界测试 `test_wo03_s1_regression_boundary.py`。

## 3. WO-04 定向测试覆盖

| 测试用例 | 覆盖内容 |
|---|---|
| `test_api05_projection_field_whitelist_and_qc_fail_closed` | API-05 8 字段白名单、外部 Run ID、`qc_summary` 方案 A（warnings `[]`、明确 warning_count）、敏感字段不泄露、缓存头与 correlation ID 回显 |
| `test_api05_qc_and_nullable_fields[4 参数]` | `PASS` 空 warning 计数 0、`FAILED` 空 QC、`RUNNING` 空 QC、`COMPLETED` 无 QC 状态时 `qc_summary=null`、可空时间/版本字段 |
| `test_api05_admin_history_and_archived_visibility_vs_normal_bff` | 普通 BFF 历史 403(b)、Admin 历史/归档 200、无 manifest 原始 warning 的 `warning_count=null`、`PASS_WITH_WARNINGS` 空列表为 null、归档版本 QC 计数 0 |
| `test_api05_hidden_detached_unknown_and_malformed` | 隐藏/解绑文档双身份 403(b)、未知合法格式外部 ID 403(b)、内部 ID/大写/长度/字符非法 400、未定义路由 404 |
| `test_api05_authentication_scope_and_query_validation` | 缺 token/坏 token/过期/缺 azp 401、v4 与通配 Scope 403(a) challenge、仅 artifact scope 调 API-05 403(a)、未知/重复 Query 400 |
| `test_api06_projection_all_six_types_order_exclusions_and_sensitive_fields` | 六类 Artifact、三状态、固定排序及同时间类型 tie-break、11 字段白名单、可空字段、版本级 null 与他 Run Artifact 排除、敏感字段与内部 ID 不泄露 |
| `test_api06_type_filter_validation_page_and_cursor` | 六类过滤精确匹配、非法/空类型 400、limit=2 三页遍历、cursor 绑定过滤/Run、篡改/空 cursor 400、未知/重复 query 与 limit 校验 |
| `test_api06_visibility_scope_history_archived_and_association_failure` | 缺 Scope 403(a) challenge、普通/Admin 历史与归档区分、隐藏/解绑 403(b)、未知/非法 ID、关联不一致 503 |
| `test_api06_service_excludes_null_and_other_run_even_with_sloppy_reader` | 使用忽略 `parser_run_id` 过滤的模拟 reader 验证服务层显式排除版本级 null 与他 Run Artifact，且关联不一致仍 503 |
| `test_history_list_admin_projection_order_and_filters` | Admin 历史列表 7 字段、`started_at DESC NULLS LAST` + 外部 ID DESC、无 manifest/空 warning 的 QC null、`run_status` 精确过滤、归档版本可读 |
| `test_history_list_pagination_cursor_binding_and_query_validation` | 历史列表分页、cursor 绑定版本/状态/排序、篡改 cursor 400、同过滤翻页、非法 query/limit/状态 400 |
| `test_history_list_admin_only_visibility_and_mapping_failure` | 普通/伪造 Admin/非 allowlist Admin 403(b)、Scope 缺失 403(a)、认证 401、Admin 多 token 200、隐藏/解绑/不存在版本 403(b)、非法 version_id 400、映射缺失 503 且不泄露内部 ID |
| `test_admin_history_reads_fail_closed_on_broken_current_pointer` | 当前版本指针指向缺失版本时 Admin API-05/历史列表 503 fail-closed |
| `test_audit_events_are_minimal_and_never_contain_internal_ids` | API-05/06/历史列表事件类型、外部目标、结果数量、correlation ID；事件 JSON 无敏感标记/内部 ID/token/路径 |
| `test_read_only_store_snapshot_unchanged_after_requests` | 混合成功/拒绝请求前后 store 深度快照完全一致 |
| `test_api01_to_api04_regression_smoke_with_wo04_app` | 同一本地 app 上 S2 API-01～04 路由回归 smoke（products、detail、documents、versions） |
| `test_parser_run_id_mapping_validation` | 外部 ID 格式、重复内部映射、空内部值、双向查询与缺失查询 |

## 4. 未执行/不在范围内

- 未运行 11 个 PostgreSQL 集成测试；未连接真实 PostgreSQL 或执行任何 DB/ACL/Role 操作。
- 未执行 OAuth/Keycloak/JWKS、真实网络调用、真实 Artifact 文件读取/下载/完整性校验、真实 API 联调、部署验证。
- 本地合成认证与内存存储结果不得表述为真实数据库或生产集成结果。
