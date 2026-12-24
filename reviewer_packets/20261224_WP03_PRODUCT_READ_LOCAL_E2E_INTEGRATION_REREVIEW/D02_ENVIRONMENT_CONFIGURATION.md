# D02 环境配置说明（脱敏）

## 1. 隔离边界

WP-03 修正复跑仅使用本机 loopback 资源，与首次执行一致：

- HTTP 服务：`python -m icpdf.api.server`，固定绑定 `127.0.0.1`，端口由运行脚本分配本机空闲端口。
- PostgreSQL：本机 PostgreSQL 16，测试数据库 `icpdf_wp02_test`，角色 `icpdf_wp02_test_role`，仅合成数据。
- JWT/JWKS：运行脚本进程内临时生成 2048-bit RSA 合成密钥对、合成 Token；临时 `ThreadingHTTPServer` 在 `127.0.0.1` 提供合成 JWKS。私钥仅在内存中生成，不写入磁盘、日志、报告或 Git。
- 审计：每次运行使用独立目录下的 JSONL 文件（`runtime_evidence/wp03_*_audit.jsonl`）。
- 实际复跑工作树：干净 detached worktree `C:\Users\Administrator\AppData\Local\Temp\wp03-review-checkout-27e7227`，HEAD 固定为 `27e7227ac61a5beb0c6adf73d9284690f4235766`。
- 未使用 Keycloak、生产/预发 environment、真实凭据、真实业务数据或公网/局域网监听。

## 2. 环境变量（仅本地测试值）

| 变量 | 值 |
|---|---|
| `ICPDF_PRODUCT_READ_ISSUER` | 临时 `http://127.0.0.1:<jwks_port>/realms/dsbit-business-api` |
| `ICPDF_PRODUCT_READ_DATABASE_URL` | `postgresql://icpdf_wp02_test_role@127.0.0.1:5432/icpdf_wp02_test`（不含密码，使用本机角色认证） |
| `ICPDF_PRODUCT_READ_AUDIT_LOG` | `runtime_evidence/wp03_primary_audit.jsonl`（各子服务使用同目录独立文件） |
| `ICPDF_PRODUCT_READ_HOST` | `127.0.0.1` |
| `ICPDF_PRODUCT_READ_PORT` | 运行时分配的本机空闲端口 |

脚本在启动子进程前清理从父进程继承的所有 `ICPDF_PRODUCT_READ_*` 变量，仅注入上表本地测试值，避免生产配置泄漏进入测试进程。

## 3. 启动与重复执行方式

```powershell
cd <clean-worktree-at-27e7227>
$env:PYTHONPATH = "<worktree>\src;<worktree>"
python tools/wp03_local_e2e.py --output-dir <evidence-directory>
```

脚本步骤：

1. 调用 `reset_and_migrate()` 与 `seed_synthetic_data()` 重建隔离测试库 schema 并写入合成 confirmed/pending 记录；
2. 启动临时本地 JWKS HTTP 服务；
3. 启动真实独立 `python -m icpdf.api.server` 子进程（主服务 + DB 探测服务 + JWKS 不可用服务）；
4. 通过真实 `httpx.Client` 向 `127.0.0.1` 服务发起 HTTP 请求，逐项读取审计 JSONL 与响应契约，并校验每条审计的 `request_parameter_names == ["document_id"]`；
5. 运行 jwks 策略检查（含缓存、刷新、并发、deadline、fail-closed）与数据库只读/权限/URL 边界检查；
6. 结束所有子进程与临时服务，清理并重置合成测试库。

清理与幂等：每次运行都先 TRUNCATE/重建 schema，结束后再次 `reset_and_migrate()`；测试服务只监听 `127.0.0.1` 且使用随机端口，不依赖任何生产服务。

## 4. 本次修正复跑证据

- 脚本源码：`D03_wp03_local_e2e.py`（与提交 `27e7227:tools/wp03_local_e2e.py` 字节一致）。
- 运行原始输出：`WP03_E2E_RUNNER_STDOUT_STDERR.txt`。
- 结构化结果：`runtime_evidence/wp03_e2e_results.json`。
- 摘要：`runtime_evidence/wp03_e2e_summary.txt`。
- 审计样例：`runtime_evidence/wp03_primary_audit.jsonl`、`wp03_db_failure_audit.jsonl`、`wp03_jwks_unavailable_audit.jsonl`。

所有日志/审计/结果均经脚本字段限制，不包含 Token、RSA 私钥、数据库 URL 凭据、文档 ID、uid、pbk1 或异常堆栈。