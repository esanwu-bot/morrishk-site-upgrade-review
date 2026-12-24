# D06 测试报告（WP-04）

- 固定提交：`96ec641547880910ec3989c3f797d666291e0067`
- 验证工作树：干净 detached worktree `C:\Users\Administrator\AppData\Local\Temp\wp04-verify-96ec641`，`HEAD=96ec641547880910ec3989c3f797d666291e0067`，工作树干净（不包含原工作区既有脏项）
- 环境：Windows + Python `D:\Program Files (x86)\python\python.exe` + 本机 PostgreSQL 16 合成测试库 `icpdf_wp02_test`
- 所有 pytest 命令使用 `-o addopts=`，原始日志见 `runtime_evidence/`。

## 结果汇总

| 测试组 | 测试目标 | 通过 | 失败 | 跳过 | xfailed | warnings | exit_code | 判定 |
|---|---|---:|---:|---:|---:|---:|---:|---|
| WP-04 定向测试 | `tests/unit/test_wp04_local_client.py`、`tests/integration/test_product_read_wp04_mapping.py`、`tests/integration/test_product_read_wp04_business_integration.py` | 11 | 0 | 0 | 0 | 0 | 0 | PASS |
| WP-02 定向回归 | `tests/unit/test_product_read_jwt_verifier.py`、`tests/unit/test_product_read_config.py`、`tests/integration/test_product_read_audit.py`、`tests/integration/test_product_read_postgres_repository.py`、`tests/integration/test_product_read_postgres_e2e.py` | 84 | 0 | 0 | 0 | 1 | 0 | PASS |
| WP-03 回归 | `tests/integration/test_product_read_wp03_local_e2e.py` | 1 | 0 | 0 | 0 | 0 | 0 | PASS |
| product.read 全部相关测试 | 18 个 product.read/WP-04 测试文件（上列 WP-02 测试 + WP-03 + 其余既有 product.read 测试 + WP-04） | 323 | 0 | 0 | 0 | 9 | 0 | PASS |
| 完整测试套件 | `pytest -o addopts= tests -q` | 1115 | 1 | 21 | 2 | 9 | 1 | 已知既有失败（见下） |

说明：`WP-02 定向回归` 84 项与 WP-03 的 1 项包含在 `product.read 全部相关测试` 的 323 项内；WP-04 新增 11 项使 product.read 组由上一轮 312 项增至 323 项，完整套件通过数由 1104 增至 1115。

## 精确命令

```powershell
# WP-04 targeted
python -m pytest -o addopts= tests/unit/test_wp04_local_client.py tests/integration/test_product_read_wp04_mapping.py tests/integration/test_product_read_wp04_business_integration.py -q

# WP-02 targeted
python -m pytest -o addopts= tests/unit/test_product_read_jwt_verifier.py tests/unit/test_product_read_config.py tests/integration/test_product_read_audit.py tests/integration/test_product_read_postgres_repository.py tests/integration/test_product_read_postgres_e2e.py -q

# WP-03 regression
python -m pytest -o addopts= tests/integration/test_product_read_wp03_local_e2e.py -q

# All product.read related tests (18 files)
python -m pytest -o addopts= tests/unit/test_product_read_jwt_verifier.py tests/unit/test_product_read_config.py tests/integration/test_product_read_audit.py tests/integration/test_product_read_postgres_repository.py tests/integration/test_product_read_postgres_e2e.py tests/integration/test_product_read_api_contract.py tests/integration/test_product_read_auth_contract.py tests/integration/test_product_read_internal_error_path.py tests/integration/test_product_read_output_boundary.py tests/integration/test_product_read_r2_followup.py tests/integration/test_product_read_request_validation.py tests/integration/test_product_read_wp03_local_e2e.py tests/unit/test_product_read_error_model.py tests/unit/test_product_read_model_immutability.py tests/unit/test_product_read_repository.py tests/unit/test_wp04_local_client.py tests/integration/test_product_read_wp04_mapping.py tests/integration/test_product_read_wp04_business_integration.py -q

# Full suite
python -m pytest -o addopts= tests -q

# WP-04 local runner (synthetic loopback environment)
$env:PYTHONPATH = "C:\Users\Administrator\AppData\Local\Temp\wp04-verify-96ec641\src;C:\Users\Administrator\AppData\Local\Temp\wp04-verify-96ec641"
python tools/wp04_business_integration.py --output-dir <packet>\runtime_evidence\wp04_runner_output
```

## 已知唯一全量测试失败归因

```text
FAILED tests/unit/test_assembly.py::test_a1_10_pipeline_py_is_byte_identical_to_the_authorised_snapshot
assert digest == PIPELINE_A3_W1_SHA256
expected: 3394bb66e94c000fd726d466cb5c56ab6a0747c9bcfdfee3f44684a11d4bef0a
actual:   86c0054969572c17f8bc19d5bd14f332053a5926c0a2300777c79ac6ab1b2fa5
```

- 这是 WP-02 之前已存在的 Windows 工作树 CRLF 检出转换问题；`src/icpdf/parser/pipeline.py` 不在 `27e7227ac61a5beb0c6adf73d9284690f4235766..96ec641547880910ec3989c3f797d666291e0067` 变更清单中，WP-04 未修改该文件，也未通过降低测试标准或无关修改掩盖失败；
- 该项不归因于 WP-04；该项也是完整套件唯一失败项，其余 1115 项通过。

## Warnings 说明

- WP-02 定向组 1 个 warning：环境既有 `StarletteDeprecationWarning`（`fastapi.testclient` 对 `httpx` 的弃用提示）；
- product.read / 完整套件 9 个 warnings：1 个上述 Starlette 提示 + 8 个既有 `test_product_read_r2_followup.py` Pydantic serializer warnings（测试故意构造非法嵌套模型检验输出边界，非 WP-04 引入）。

## Runner 直接执行结果

- 退出码 0；`all_pass=true`；映射用例 `8/8`；真实 HTTP 业务/错误场景 `15/15`；客户端检查 `6/6`；`rows_unchanged=true`；`readonly_write_probe_pass=true`；主服务审计记录 12 条且字段白名单/无敏感值检查通过。
- 原始日志：`runtime_evidence/WP04_TEST_TARGETED_OUTPUT.txt`、`WP04_TEST_WP02_TARGETED_OUTPUT.txt`、`WP04_TEST_WP03_TARGETED_OUTPUT.txt`、`WP04_TEST_PRODUCT_READ_ALL_OUTPUT.txt`、`WP04_TEST_FULL_SUITE_OUTPUT.txt`、`WP04_RUNNER_STDOUT_STDERR.txt`。
