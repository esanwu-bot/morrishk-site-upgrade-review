# D05 回归测试结果（WP-03 修正包）

执行环境：干净 detached worktree `C:\Users\Administrator\AppData\Local\Temp\wp03-review-checkout-27e7227`，HEAD 固定为 `27e7227ac61a5beb0c6adf73d9284690f4235766`。命令均使用 `python -m pytest -o addopts= <targets> -q`。

## 结果汇总

| 测试组 | 命令目标 | 通过 | 失败 | 跳过 | xfailed | warnings | exit_code | 结果 |
|---|---|---:|---:|---:|---:|---:|---:|---|
| WP-02 定向测试（含 WP-03 审计补充） | 5 个 WP-02 测试文件 | **84** | 0 | 0 | 0 | 1 | 0 | PASS |
| product.read 相关测试（含 WP-03 本地 E2E） | 14 个 product.read 测试文件 | **312** | 0 | 0 | 0 | 9 | 0 | PASS |
| 完整测试套件 | 全仓库 | **1104** | **1** | **21** | **2** | **9** | 1 | 已知既有失败 |

与上一审核包（`f85ec7a`）相比，三组通过数分别由 82 / 310 / 1102 增至 84 / 312 / 1104，新增 2 个审计请求参数元数据相关测试。

原始输出：
- `WP03_TEST_WP02_TARGETED_OUTPUT.txt`
- `WP03_TEST_PRODUCT_READ_OUTPUT.txt`
- `WP03_TEST_FULL_SUITE_OUTPUT.txt`

## 失败测试与归因

唯一失败：

```text
FAILED tests/unit/test_assembly.py::test_a1_10_pipeline_py_is_byte_identical_to_the_authorised_snapshot
```

- 这是 WP-02 之前已存在的 Windows 工作树 CRLF 检出转换问题：`src/icpdf/parser/pipeline.py` 的 Git blob 在 `818bcad`、`fae0968`、`1bdefc6`、`f85ec7a`、`27e7227` 中一致；本次 `27e7227` 的文件清单不含 `pipeline.py`。
- 预期 LF 原始字节哈希：`3394bb66e94c000fd726d466cb5c56ab6a0747c9bcfdfee3f44684a11d4bef0a`；Windows 工作树 CRLF 检出后 `Path.read_bytes()` 得 `86c0054969572c17f8bc19d5bd14f332053a5926c0a2300777c79ac6ab1b2fa5`。
- 未修改 `pipeline.py`、未降低测试标准、未通过无关文件掩盖失败。

## 本次修正新增测试

`tests/integration/test_product_read_audit.py`：
- `test_request_parameter_metadata_is_allowlisted_names_only`：带额外查询参数和自定义请求头请求成功路径，断言审计仅含 `request_parameter_names: ["document_id"]`，不含文档 ID 值、查询串、请求头名/值或 Token。
- `test_make_event_rejects_unapproved_request_parameter_names`：向 `make_event` 传入 `("document_id", "authorization")` 时抛出 `ValueError`，证明白名单之外名称不能进入审计。

既有路径断言补充：
- 成功、认证失败（缺失凭证/格式错误/错误 Token）、scope 不足、资源不存在等路径均验证 `request_parameter_names == ["document_id"]` 且不含 `document_id` 实际值。

## Warnings 说明

- 1 个 warning（WP-02 定向组）：`StarletteDeprecationWarning`（`fastapi.testclient` 对 `httpx` 的弃用提示），环境既有。
- product.read / 完整套件 9 个 warnings：1 个上述 Starlette 提示 + 8 个既有 `test_product_read_r2_followup.py` Pydantic serializer warnings（测试构造非法嵌套模型检验输出边界，非本次修正引入）。