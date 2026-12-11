# Agent B 回执：product.read 错误模型固定与内部错误路径（P2-1 / P2-2）

> 来源：Agent B 于 2026-12-11 提交 `58abd27` 时输出的回执原文。
> 本文件只做一处删减：第 3 节的大段 diff 正文移出，改为指向 `r2_B_58abd27.diff`；
> 其余章节（1、2、4、5、6）与原文逐字一致，未做改写或补充。

分支 `docs/p0-2-dc-decision-20261125`，起点 `695d3ab`，本次提交 `58abd27`。

## 1. git rev-parse HEAD / git status --porcelain=v1 / git log --oneline -4

```
58abd27df1724de5cdac6c98c6c7ff31f1f3a85b
--- git status --porcelain=v1 ---
?? aq_product_read_review.patch
?? reviewer/p0_2_dc_decision_20261125/review_verdicts/iq01_independent_review/
--- git log --oneline -4 ---
58abd27 fix(api): pin ErrorDetail.code to FORBIDDEN; explicit empty-body 500 for internal errors
695d3ab fix(api): revalidate product.read response at HTTP output boundary; freeze response models
da95f6d fix(api): enforce uid/pbk1 null-unless-fully-confirmed at model construction
ed7819f feat(api): minimal product.read local HTTP handler (FastAPI)
```

## 2. git show --stat HEAD

```
commit 58abd27df1724de5cdac6c98c6c7ff31f1f3a85b
Author: esan <esan.wu@gmail.com>
Date:   Fri Dec 11 18:41:57 2026 +0800

    fix(api): pin ErrorDetail.code to FORBIDDEN; explicit empty-body 500 for internal errors

 src/icpdf/api/handlers.py                          | 134 ++++++---
 src/icpdf/api/models.py                            |  25 +-
 .../test_product_read_internal_error_path.py       | 308 +++++++++++++++++++++
 .../test_product_read_output_boundary.py           |   7 +-
 tests/unit/test_product_read_error_model.py        | 198 +++++++++++++
 5 files changed, 633 insertions(+), 39 deletions(-)
```

## 3. git diff 695d3ab..HEAD（完整内容）

（本节原为 `git diff 695d3ab..HEAD`（= `695d3ab..58abd27`）的完整 diff 正文，776 行。
为避免与同目录材料重复，此处删去正文；本回执其余章节逐字保留。）

完整内容见：`r2_B_58abd27.diff`

- 该文件是 `git show 58abd27` 的原始输出；其中 `diff --git` 起始之后的部分与本回执原第 3 节
  逐字节一致（已用 `cmp` 核对，双方均 776 行）。多出的只是 `git show` 的提交头 6 行
  （commit / Author / Date / 空行 / 提交说明 / 空行）。
- 若需区间形式，等价于 `git diff 695d3ab..58abd27`。

## 4. pytest 完整输出

```
============================= test session starts =============================
platform win32 -- Python 3.13.15, pytest-9.2.0, pluggy-1.7.0
rootdir: E:\workspace\icpdf-extractor
configfile: pyproject.toml
plugins: anyio-4.15.1
collected 75 items

tests\unit\test_product_read_repository.py .......                       [  9%]
tests\unit\test_product_read_model_immutability.py ......                [ 17%]
tests\unit\test_product_read_error_model.py ................             [ 38%]
tests\integration\test_product_read_api_contract.py .......              [ 48%]
tests\integration\test_product_read_request_validation.py ..             [ 50%]
tests\integration\test_product_read_output_boundary.py ................. [ 73%]
......                                                                   [ 81%]
tests\integration\test_product_read_internal_error_path.py ............. [ 98%]
.                                                                        [100%]

============================== warnings summary ===============================
D:\Program Files (x86)\python\Lib\site-packages\fastapi\testclient.py:1
  D:\Program Files (x86)\python\Lib\site-packages\fastapi\testclient.py:1: StarletteDeprecationWarning: Using `httpx` with `starlette.testclient` is deprecated; install `httpx2` instead.
    from starlette.testclient import TestClient as TestClient  # noqa

-- Docs: https://docs.pytest.org/en/stable/how-to/capture-warnings.html
======================== 75 passed, 1 warning in 2.22s ========================
```

## 5. 解释器与依赖版本

```
Python 3.13.15
Name: fastapi
Version: 0.162.0
Name: pydantic
Version: 2.14.1
Name: starlette
Version: 1.10.0
Name: httpx
Version: 0.28.1
Name: pytest
Version: 9.2.0
```

## 6. 说明

### 6.1 E1–E7 与测试函数对应

| 验收项 | 测试函数 |
| --- | --- |
| E1 | `tests/unit/test_product_read_error_model.py::test_e1_default_code_is_forbidden_when_omitted`、`test_e1_explicit_forbidden_code_is_accepted`、`test_e1_any_other_code_is_rejected[other-code/lowercase/empty/new-business-code/trailing-space]`、`test_e1_code_rejects_non_string_values`、`test_e1_error_code_literal_is_single_valued` |
| E2 | `tests/unit/test_product_read_error_model.py::test_e2_frozen_config_is_enabled_on_error_models`、`test_e2_error_detail_assignment_is_rejected`、`test_e2_error_detail_code_cannot_be_rewritten_to_another_code`、`test_e2_error_response_assignment_is_rejected`、`test_e2_error_response_nested_assignment_is_rejected` |
| E3 | 模型层：`test_e3_error_response_serializes_to_the_fixed_403_shape`、`test_e3_error_models_still_forbid_extra_fields`；HTTP 层：`tests/integration/test_product_read_internal_error_path.py::test_e3_not_found_still_returns_403_with_the_fixed_body[debug-off|debug-on]`、`test_e3_not_found_body_carries_no_internal_detail`；原有 `test_product_read_api_contract.py::test_unknown_document_id_returns_403_fixed_minimal_body`、`test_correlation_id_is_present_and_well_formed_on_error`、`test_error_response_does_not_leak_resource_existence_hint`、`test_product_read_request_validation.py::test_empty_repository_returns_403_not_500_for_any_id` 继续通过 |
| E4 | `tests/integration/test_product_read_internal_error_path.py::test_e4_non_not_found_repository_exception_returns_empty_500[runtime-error/key-error/value-error/custom-error]`、`test_e4_exception_from_output_boundary_helper_is_also_empty_500` |
| E5 | `test_e5a_output_boundary_failure_is_empty_500_under_debug_true`（a）、`test_e5b_repository_exception_is_empty_500_under_debug_true[runtime-error/key-error/custom-error]`（b）、`test_e5c_not_found_still_returns_403_under_debug_true`（c）、`test_e5_legal_payload_still_returns_200_under_debug_true`（对照） |
| E6 | `tests/integration/test_product_read_output_boundary.py` 全部 23 项（A 的 T3/T4/T5/T6 与两个 200 对照）继续通过，且 `_assert_blocked` 增加空体断言 |
| E7 | 原有 16 项（`test_product_read_repository.py` 7 + `test_product_read_api_contract.py` 7 + `test_product_read_request_validation.py` 2）文件零改动、断言零改动，全部通过 |

### 6.2 对 A 的测试改动（逐行，仅 3 处 / +6 −1）

文件唯一改动为 `tests/integration/test_product_read_output_boundary.py`：

1. 第 115 行（原单行 docstring）改为两行：
   - 旧：`"""Assert the response is a non-200, non-403, leak-free failure."""`
   - 新：`"""Assert the response is a non-200, non-403, empty-body, leak-free` / `    failure."""`
2. 第 126 行（`body = response.text` 之后）新增 3 行注释：
   `# Tightened per Owner direction (2026-12-11): the internal-error 500 has` / `# an empty body. Pipeline B added this; no assertion above was relaxed` / `# and the leak checks below are kept as-is.`
3. 紧随其后新增 1 行断言：
   `assert body == "", f"internal-error body must be empty, got {body!r}"`

为什么只收紧、没有放宽：新增断言把"响应体必须为空"变成硬要求，原先没有任何断言对 body 内容做相等判断（最接近的只有 token 黑名单，空体下会自然通过）。其余既有断言——`!= 200`、`!= 403`、`== 500`、敏感值黑名单、内部 token 黑名单——一行未改，期望值与判定条件均未放宽；docstring 只是对新行为的准确描述。

### 6.3 B-3 Owner 约束的落实方式

- B-3.1/3.2：没有注册任何全局 `Exception` 处理器。整段（repository 调用 → `_to_plain_payload` → `ProductReadResponse.model_validate` → 构造 200 `JSONResponse`）被单个 `try` 包住，在路由函数内 `return Response(status_code=500)`，异常逃不出路由函数。
- 已验证"只注册全局处理器"会失败（可选验证项，已做，未提交）：仓库外临时探针（`/tmp/e5probe/probe.py`，验证后已删除）模拟"路由不捕获 + `app.add_exception_handler(Exception, ...)`"，`debug=False` 时 body 长 0、无泄漏；`debug=True` 时 **body 长 3917 字节，含特征串、`Traceback` 与异常类名**。这与 Starlette 1.10.0 `ServerErrorMiddleware.__call__` 的实现一致：`if self.debug:` 分支先于 `self.handler` 分支，debug 打开时注册的处理器被绕过。因此 E5 在该实现下必然失败。
- B-3.3：`except ProductNotFoundError` 位于 `except Exception` 之前；E5c 在 `app.debug = True` 下断言 403 且键集合/`code` 不变。
- B-3.4：`_to_plain_payload` 未改，`dict` 仍被接受并仍经完整 `model_validate`。
- B-3.5：**选择"保持原样"**——`get_product_read_repository` 的 `RuntimeError` 留在 `try` 之外，已在 `handlers.py` 模块 docstring 的 "Known residual boundary" 段落写明，并在路由函数内就地注释。理由：该错误只在 repository 未接线时发生（配置错误，不是数据路径），消息不含 uid/pbk1/payload，debug 下可见更利于定位；若要统一，把它移入同一 `try` 即可，一行改动。

### 6.4 已知局限

1. `get_product_read_repository` 抛出的 `RuntimeError` 仍走框架默认路径（见 6.3 B-3.5），`debug=True` 下会返回 traceback 响应；该路径不含数据。
2. 500 的具体响应格式仍待 Owner 另行裁定。本轮只固定"500 + 空体 + 不泄漏"三项最小性质，未把它写成契约行为，也未新增 `INTERNAL_ERROR` 之类的业务码。
3. 完全未加日志：内部错误在本地运行时没有任何可观测信号，仅能通过状态码判断（按 §2 B-2.5 要求）。
4. `_to_plain_payload` 仍接受 `dict`（B-3.4），是否应统一为 `BaseModel` 留待 Reviewer。
5. 未覆盖 FastAPI 自身的请求校验失败（422）路径，仍是框架默认，与上一轮交付说明中的 open question 一致。
6. 只在 `TestClient` 的 HTTP 层验证，未在真实 uvicorn 下验证（§4 禁止部署与对外监听）。
7. `app.debug = True` 的设置在 `create_app` 之后、首个请求之前完成；FastAPI 的中间件栈是懒构建的，因此该设置会生效（E5a/E5b 的失败→通过过程可佐证）。

### 6.5 提交与工作区状态

- commit：`58abd27` `fix(api): pin ErrorDetail.code to FORBIDDEN; explicit empty-body 500 for internal errors`
- 改动文件 5 个：`src/icpdf/api/models.py`、`src/icpdf/api/handlers.py`、`tests/unit/test_product_read_error_model.py`（新增）、`tests/integration/test_product_read_internal_error_path.py`（新增）、`tests/integration/test_product_read_output_boundary.py`（E6 收紧）。
- 未改动：`repository.py`、`app.py`、`pyproject.toml`、契约/裁定/授权文件、A 的其他测试文件。
- 未跟踪项仍只有 `aq_product_read_review.patch` 与 `reviewer/p0_2_dc_decision_20261125/review_verdicts/iq01_independent_review/`，均未触碰。
- 未推送、未改写历史；按文件名逐个 `git add`。
