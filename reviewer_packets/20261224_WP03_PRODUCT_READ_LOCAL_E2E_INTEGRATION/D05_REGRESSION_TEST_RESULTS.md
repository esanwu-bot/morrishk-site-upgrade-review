# D05 回归测试结果

执行环境：干净 detached worktree `C:\Users\Administrator\AppData\Local\Temp\wp03-review-checkout-f85ec7a`，HEAD 固定为 `f85ec7a54a294a6de08e8af6c23a0665c579aaaf`。命令均使用 `python -m pytest -o addopts= <targets> -q`。

## 结果汇总

| 测试组 | 命令目标 | 通过 | 失败 | 跳过 | xfailed | warnings | exit_code | 结果 |
|---|---|---:|---:|---:|---:|---:|---:|---|
| WP-02 定向测试（含 WP-03 审计补充） | 5 个 WP-02 测试文件 | **82** | 0 | 0 | 0 | 1 | 0 | PASS |
| product.read 相关测试（含 WP-03 本地 E2E） | 14 个 product.read 测试文件 | **310** | 0 | 0 | 0 | 9 | 0 | PASS |
| 完整测试套件 | 全仓库 | **1102** | **1** | **21** | **2** | **9** | 1 | 已知既有失败 |

原始输出：
- `WP03_TEST_WP02_TARGETED_OUTPUT.txt`
- `WP03_TEST_PRODUCT_READ_OUTPUT.txt`
- `WP03_TEST_FULL_SUITE_OUTPUT.txt`

## 失败测试与归因

唯一失败：

```text
FAILED tests/unit/test_assembly.py::test_a1_10_pipeline_py_is_byte_identical_to_the_authorised_snapshot
```

- 这是 WP-02 之前已存在的 Windows 工作树 CRLF 检出转换问题：`src/icpdf/parser/pipeline.py` 的 Git blob 在 `818bcad`、`fae0968`、`1bdefc6` 中一致；本次 WP-03 提交 `f85ec7a` 的文件清单不含 `pipeline.py`，`git diff 1bdefc6 f85ec7a -- src/icpdf/parser/pipeline.py` 为空。
- 预期 LF 原始字节哈希：`3394bb66e94c000fd726d466cb5c56ab6a0747c9bcfdfee3f44684a11d4bef0a`；Windows 工作树 CRLF 检出后 `Path.read_bytes()` 得 `86c0054969572c17f8bc19d5bd14f332053a5926c0a2300777c79ac6ab1b2fa5`。
- 未修改 `pipeline.py`、未降低测试标准、未通过无关文件掩盖失败。

## Warnings 说明

- 1 个 warning（WP-02 定向组）：`StarletteDeprecationWarning`（`fastapi.testclient` 对 `httpx` 的弃用提示），环境既有。
- product.read / 完整套件 9 个 warnings：1 个上述 Starlette 提示 + 8 个既有 `test_product_read_r2_followup.py` Pydantic serializer warnings（测试构造非法嵌套模型检验输出边界，非 WP-03 引入）。

## WP-03 新增回归测试

- `tests/integration/test_product_read_wp03_local_e2e.py::test_wp03_local_e2e_runner_all_checks_pass`：调用同一 `tools/wp03_local_e2e.py` runner，验证 14 HTTP + 2 边界 + 11 JWKS 策略 + 数据库检查全部通过。
- `tests/integration/test_product_read_audit.py` 新增/更新：`client_ip` 断言、`flush+fsync` 调用断言、非成功路径审计故障保留契约响应并输出去敏日志。