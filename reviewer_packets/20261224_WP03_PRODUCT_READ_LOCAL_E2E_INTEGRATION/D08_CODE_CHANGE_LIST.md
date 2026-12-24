# D08 代码变更清单

- 基线：`1bdefc67e72ce52889e7fdfc13b8022228887620`
- 提交：`f85ec7a54a294a6de08e8af6c23a0665c579aaaf`
- 分支：`feat/product-read-wp02-20261224`（本地提交，未推送应用远端）
- 完整差异：`WP03_FULL_DIFF_1bdefc6_to_f85ec7a.patch`；逐文件 Git blob SHA-256：`WP03_CHANGED_FILES_SHA256.txt`

| 文件路径 | 变更类型 | 修改原因 | 测试依据 |
|---|---|---|---|
| `src/icpdf/api/audit.py` | 修改 | D-15 审计事件增加 `client_ip` 字段（`AuditEvent`、`as_dict`、`make_event`），用于满足 WP-03 D-15 最低字段检查；无敏感字段新增 | WP-02 审计测试 82 passed；WP-03 主服务 12 条审计样本均含 `client_ip=127.0.0.1` |
| `src/icpdf/api/handlers.py` | 修改 | `_write_audit` 从 `request.client.host` 取值填入审计事件的 `client_ip`；同步模块注释说明字段；未改变路由、契约错误、verifier/repository 调用顺序或审计 fail-closed 语义 | WP-03 E2E 16 个 HTTP/边界场景；审计字段断言全部 PASS |
| `tests/integration/test_product_read_audit.py` | 修改 | 增加 `client_ip` 断言；新增 `flush+fsync` 单测；新增非成功路径审计写入失败时保留契约响应与脱敏运维日志的测试 | `test_product_read_audit.py` 全部通过；product.read 310 passed |
| `tools/wp03_local_e2e.py` | 新增 | 可重复执行的 WP-03 本地合成 E2E runner：真实独立服务进程、合成 JWKS、14+2 HTTP 场景、11 JWKS 策略检查、PostgreSQL 只读/权限/URL 边界、审计脱敏输出 | runner exit 0，`all_pass=True`；干净 worktree 输出见 `WP03_TEST_*` |
| `tests/integration/test_product_read_wp03_local_e2e.py` | 新增 | 将 WP-03 runner 纳入 pytest 回归套件并断言核心摘要 | product.read 310 passed；完整套件 1102 passed（仅既有 pipeline 失败） |
| `docs/WP03_PRODUCT_READ_LOCAL_E2E.md` | 新增 | 记录 WP-03 脚本运行方式、环境变量、覆盖范围和披露 | 与 runner/证据一致 |
| `docs/WP02_PRODUCT_READ_LOCAL_IMPLEMENTATION.md` | 修改 | 同步 D-15 审计字段列表新增 `client_ip` | 文档与实现一致 |

## 未修改/未授权清单

- 未修改冻结 product.read v3/v4 契约响应结构、错误码、消息或 challenge 常量。
- 未修改 `src/icpdf/api/jwt_verifier.py` 的 Q10d 参数（RS256、kid、2048-bit、60s TTL、30s cooldown、3s deadline、零 leeway、issuer/audience）。
- 未修改 `src/icpdf/api/postgres_repository.py` 的 loopback/dbname/service 校验与只读查询 SQL。
- 未修改 `src/icpdf/api/server.py`、`config.py`、migrations。
- 未新增 `evidence.read`、写 API 或其他接口。
- 未提交既有未提交测试修改与未跟踪文件。
- 未进行 Keycloak 部署、生产/预发连接、真实凭据操作或公网暴露。