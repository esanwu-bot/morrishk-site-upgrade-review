# WP-03 D-15 请求参数元数据阻塞项修正说明

## 复核来源

独立 Reviewer 对审核包 `75fceff7d8d4dc20989360c597e108e3fe0f3075`（应用提交 `f85ec7a`）给出 `CHANGES_REQUIRED`，唯一阻塞项为：

> WP-03 任务书要求 D-15 审计包含“request parameters（仅允许的最小字段）”，但当前实现没有任何请求参数元数据字段；D04/D07 仅披露不记录 `document_id` 等参数值。建议不记录实际值，增加固定白名单的请求参数元数据（如 `request_parameter_names: ["document_id"]`），不接受任意请求头、Token、完整 URL 或其他未经批准参数值进入审计，并补充成功、认证失败、资源不存在等路径测试。

## 本次最小修正

| 项目 | 修正内容 |
|---|---|
| 应用提交 | `27e7227ac61a5beb0c6adf73d9284690f4235766`（父提交 `f85ec7a54a294a6de08e8af6c23a0665c579aaaf`） |
| 新字段 | `request_parameter_names`，固定白名单值 `["document_id"]` |
| 白名单位置 | `src/icpdf/api/audit.py` 中 `ALLOWED_REQUEST_PARAMETER_NAMES = frozenset({"document_id"})`，`AuditEvent.__post_init__` 强制校验 |
| 审计来源 | `src/icpdf/api/handlers.py` 中代码拥有常量 `_AUDIT_REQUEST_PARAMETER_NAMES = ("document_id",)`，不读取请求输入 |
| 不记录内容 | `document_id` 实际值、查询串、完整 URL、请求头、Token、响应正文、异常堆栈 |
| 失败路径 | 成功、400、401（缺失凭证/格式错误/错误 Token）、403 scope、403 resource_not_found、500 DB/JWKS 失败等 handler 路径均输出固定名称元数据 |
| 未扩大范围 | 未修改冻结 v3/v4 契约、Q10d 参数、PostgreSQL 边界、迁移、`evidence.read` 或 Keycloak/生产操作 |

## 新增测试与证据

- `test_request_parameter_metadata_is_allowlisted_names_only`：请求带 `?document_id=<DOC_ID>&extra=must-not-be-audited` 和自定义请求头，审计仍仅含 `["document_id"]`，且不含文档 ID 值/查询值/请求头/Token。
- `test_make_event_rejects_unapproved_request_parameter_names`：传入 `("document_id", "authorization")` 被拒绝（`ValueError`）。
- 既有成功、缺凭证、请求格式错误、错误 Token、scope 不足、资源不存在测试均增加 `request_parameter_names == ["document_id"]` 与无敏感值断言。
- E2E runner 在 14 个主 HTTP 场景 + 2 个边界场景及 12+3+1 条审计记录上校验固定元数据。
- 修正后干净 worktree 复跑：WP-02 定向 `84 passed`；product.read `312 passed`；全量 `1104 passed, 1 failed, 21 skipped, 2 xfailed`（唯一失败仍为既有 `pipeline.py` CRLF 哈希测试）。
- 新运行证据：`runtime_evidence/wp03_primary_audit.jsonl` 每条均包含 `"request_parameter_names":["document_id"]`；`wp03_e2e_results.json` 中 `request_parameter_names_fixed_on_all_records=true`。

## 审核包入口

- 本目录 `D09_SHA256SUMS.txt` 覆盖包内除自身外所有文件。
- 修正差异 `WP03_CORRECTION_DIFF_f85ec7a_to_27e7227.patch`；累计差异 `WP03_CUMULATIVE_DIFF_1bdefc6_to_27e7227.patch`。