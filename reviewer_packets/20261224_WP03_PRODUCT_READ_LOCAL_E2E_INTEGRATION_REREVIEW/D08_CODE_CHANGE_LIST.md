# D08 代码变更清单（WP-03 修正包）

- 授权基线：`1bdefc67e72ce52889e7fdfc13b8022228887620`
- 上一 WP-03 实现提交：`f85ec7a54a294a6de08e8af6c23a0665c579aaaf`
- 本次修正固定提交：`27e7227ac61a5beb0c6adf73d9284690f4235766`
- 修正提交父提交：`f85ec7a54a294a6de08e8af6c23a0665c579aaaf`
- 分支：`feat/product-read-wp02-20261224`（本地提交，未推送应用远端）
- 修正差异：`WP03_CORRECTION_DIFF_f85ec7a_to_27e7227.patch`（7 文件，+102 / -14）
- 累计差异：`WP03_CUMULATIVE_DIFF_1bdefc6_to_27e7227.patch`（7 文件，+1700 / -12）
- 逐文件 Git blob SHA-256：`WP03_CHANGED_FILES_SHA256.txt`（累计）与 `WP03_CORRECTION_CHANGED_FILES_SHA256.txt`（本次修正）

## 本次修正（`f85ec7a..27e7227`）文件清单

| 文件路径 | 变更类型 | 修改原因 | 测试依据 |
|---|---|---|---|
| `src/icpdf/api/audit.py` | 修改 | 新增 `ALLOWED_REQUEST_PARAMETER_NAMES = frozenset({"document_id"})`；`AuditEvent` 新增 `request_parameter_names` 字段及白名单校验；`as_dict()` 输出 JSON 数组；`make_event()` 接受白名单名称元数据；更新模块文档。 | 审计单测 12 passed；E2E 12+3+1 条审计均含 `["document_id"]` |
| `src/icpdf/api/handlers.py` | 修改 | 增加代码拥有的固定常量 `_AUDIT_REQUEST_PARAMETER_NAMES = ("document_id",)`，`_write_audit` 将其传入 `make_event`；更新注释说明仅记录名称、不记录值/查询串/完整 URL。 | 成功、认证失败、scope 不足、资源不存在、DB 失败、JWKS 不可用路径审计断言 |
| `tests/integration/test_product_read_audit.py` | 修改 | 增加成功/认证失败/缺凭证/格式错误/scope 不足/资源不存在等路径的 `request_parameter_names` 断言；新增查询串+自定义请求头不得进入审计的成功路径测试；新增白名单外名称被 `make_event` 拒绝测试；JSONL 测试断言固定字段且不含 `DOC_ID`。 | WP-02 定向 84 passed；product.read 312 passed |
| `tests/integration/test_product_read_wp03_local_e2e.py` | 修改 | 断言 runner 摘要 `primary_audit_schema_and_secret_check.request_parameter_names_fixed_on_all_records` 为 True。 | product.read 312 passed；完整套件 1104 passed（仅既有 pipeline 失败） |
| `tools/wp03_local_e2e.py` | 修改 | `ALLOWED_AUDIT_KEYS` 增加 `request_parameter_names`；`EXPECTED_REQUEST_PARAMETER_NAMES = ["document_id"]`；`_audit_snapshot()` 输出该字段；`_check_audit_event()` 强制精确匹配；主服务 12 条审计逐条校验并写入 schema check 字段；输出新运行证据。 | runner exit 0，`all_pass=True`，14/14 + 2/2 + 11/11 |
| `docs/WP02_PRODUCT_READ_LOCAL_IMPLEMENTATION.md` | 修改 | 同步审计字段说明：记录固定白名单名称 `request_parameter_names: ["document_id"]`，不记录参数值、查询串、完整 URL。 | 文档与实现一致 |
| `docs/WP03_PRODUCT_READ_LOCAL_E2E.md` | 修改 | 同步 E2E 覆盖说明：校验 `request_parameter_names: ["document_id"]`，不记录参数值、Token、查询串或完整 URL。 | 文档与 runner/证据一致 |

## 未修改/未授权清单

- 未修改冻结 product.read v3/v4 契约响应结构、错误码、消息或 challenge 常量。
- 未修改 `src/icpdf/api/jwt_verifier.py` 的 Q10d 参数（RS256、kid、2048-bit、60s TTL、30s cooldown、3s deadline、零 leeway、issuer/audience）。
- 未修改 `src/icpdf/api/postgres_repository.py` 的 loopback/dbname/service 校验与只读查询 SQL。
- 未修改 `src/icpdf/api/server.py`、`config.py`、migrations、`pipeline.py`。
- 未新增 `evidence.read`、写 API 或其他接口。
- 未提交既有未提交测试修改与未跟踪文件（`tests/integration/test_product_read_request_validation.py`、`aq_product_read_review.patch`、`reviewer/p0_2_dc_decision_20261125/review_verdicts/iq01_independent_review/`）。
- 未进行 Keycloak 部署、生产/预发连接、真实凭据操作或公网暴露。