# Agent D 回执：product.read R2 定点修订（R2-R1 ～ R2-R4）

> 来源：Agent D 于 2026-12-12 提交 `cc75a99` 时输出的回执原文。
> 本文件只做两处删减：第 3 节的完整 diff 正文移出，改为指向 `r2_followup_D_cc75a99.diff`；
> 第 4 节的 pytest 全文移出，改为指向 `test_run.txt`。其余章节逐字保留，未改写或补充。

分支 `docs/p0-2-dc-decision-20261125`，起点 `da7c339`，本次提交 `cc75a99`。

## 1. git rev-parse HEAD / git status --porcelain=v1 / git log --oneline -6

```
cc75a99fb5fc4c4f9265ddb7f8a1cc09299157c2
--- git status --porcelain=v1 ---
?? aq_product_read_review.patch
?? reviewer/p0_2_dc_decision_20261125/review_verdicts/iq01_independent_review/
--- git log --oneline -6 ---
cc75a99 fix(api): recursively plainify repository payload before output revalidation; cover repository wiring in empty-body 500; narrow 403 docstring
da7c339 docs(api): clarify storage stage-A basis, unimplemented auth/D-15 audit, and deployment prohibition
58abd27 fix(api): pin ErrorDetail.code to FORBIDDEN; explicit empty-body 500 for internal errors
695d3ab fix(api): revalidate product.read response at HTTP output boundary; freeze response models
da95f6d fix(api): enforce uid/pbk1 null-unless-fully-confirmed at model construction
ed7819f feat(api): minimal product.read local HTTP handler (FastAPI)
```

## 2. git show --stat HEAD

```
commit cc75a99fb5fc4c4f9265ddb7f8a1cc09299157c2
Author: esan <esan.wu@gmail.com>
Date:   Sat Dec 12 09:55:19 2026 +0800

    fix(api): recursively plainify repository payload before output revalidation; cover repository wiring in empty-body 500; narrow 403 docstring

 src/icpdf/api/handlers.py                          | 126 +++++--
 tests/integration/test_product_read_r2_followup.py | 365 +++++++++++++++++++++
 2 files changed, 463 insertions(+), 28 deletions(-)
```

## 3. git diff da7c339..HEAD（完整内容）

（本节原为 `git diff da7c339..HEAD`（即 `git diff da7c339..cc75a99`）的完整 diff 正文。
为避免与同目录材料重复，此处删去正文；完整内容见 `r2_followup_D_cc75a99.diff`
（该文件是 `git show cc75a99` 的原始输出，diff 部分与本节一致，另含 6 行提交头）。）

## 4. pytest -v（8 个 product_read 测试文件）完整输出

（本节原为 8 个 product_read 测试文件的 `pytest -v` 完整输出（95 passed, 9 warnings）。
为避免与同目录材料重复，此处删去正文；完整输出见 `test_run.txt`，其第一行即所用命令。）

## 5. 修复前反证（da7c339 临时 worktree，已删除）

做法：`git worktree add E:/tmp/d_r2_pre da7c339 --detach`，把新测试文件复制进去后运行；
未在该 worktree 提交任何内容，运行完 `git worktree remove --force` 删除。
该 worktree 里 `handlers.py` 仍是 da7c339 版本（`_to_plain_payload` 的 dict 分支原样返回、接线检查在 try 之外）。

命令：`D:/Program Files (x86)\python\python.exe -m pytest tests/integration/test_product_read_r2_followup.py -q`（退出码 1，6 项失败）

```
FFFF..........FF....                                                     [100%]
================================== FAILURES ===================================
______ test_f1_nested_model_construct_enum_in_dict_is_blocked[debug-off] ______

debug = False

    @DEBUG_MODES
    def test_f1_nested_model_construct_enum_in_dict_is_blocked(debug: bool) -> None:
        """F1: `IdentityStatus.model_construct(brand_status="ALIEN")` nested in a
        legal top-level dict, uid/pbk1 null."""
    
        illegal_status = IdentityStatus.model_construct(
            brand_status=ILLEGAL_ENUM_VALUE,
            mpn_status=MpnStatus.PENDING,
        )
        payload = {
            **_base_payload(),
            "uid": None,
            "pbk1": None,
            "identity_status": illegal_status,
        }
    
        response = _client(payload, debug).get(f"/product/read/{DOC_ID}")
    
>       _assert_empty_500(response)

tests\integration\test_product_read_r2_followup.py:130: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _

response = <Response [200 OK]>

    def _assert_empty_500(response: Any) -> None:
>       assert response.status_code == 500, (
            f"expected empty-body 500, got {response.status_code}: {response.text!r}"
        )
E       AssertionError: expected empty-body 500, got 200: '{"uid":null,"pbk1":null,"brand":"texas instruments","mpn":"lm358dr","identity_status":{"brand_status":"ALIEN","mpn_status":"PENDING"},"document_id":"doc-synthetic-r2-followup-001","document_version":null,"normalizer_version":"b5-min-v0.2"}'
E       assert 200 == 500
E        +  where 200 = <Response [200 OK]>.status_code

tests\integration\test_product_read_r2_followup.py:97: AssertionError
______ test_f1_nested_model_construct_enum_in_dict_is_blocked[debug-on] _______

debug = True

    @DEBUG_MODES
    def test_f1_nested_model_construct_enum_in_dict_is_blocked(debug: bool) -> None:
        """F1: `IdentityStatus.model_construct(brand_status="ALIEN")` nested in a
        legal top-level dict, uid/pbk1 null."""
    
        illegal_status = IdentityStatus.model_construct(
            brand_status=ILLEGAL_ENUM_VALUE,
            mpn_status=MpnStatus.PENDING,
        )
        payload = {
            **_base_payload(),
            "uid": None,
            "pbk1": None,
            "identity_status": illegal_status,
        }
    
        response = _client(payload, debug).get(f"/product/read/{DOC_ID}")
    
>       _assert_empty_500(response)

tests\integration\test_product_read_r2_followup.py:130: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _

response = <Response [200 OK]>

    def _assert_empty_500(response: Any) -> None:
>       assert response.status_code == 500, (
            f"expected empty-body 500, got {response.status_code}: {response.text!r}"
        )
E       AssertionError: expected empty-body 500, got 200: '{"uid":null,"pbk1":null,"brand":"texas instruments","mpn":"lm358dr","identity_status":{"brand_status":"ALIEN","mpn_status":"PENDING"},"document_id":"doc-synthetic-r2-followup-001","document_version":null,"normalizer_version":"b5-min-v0.2"}'
E       assert 200 == 500
E        +  where 200 = <Response [200 OK]>.status_code

tests\integration\test_product_read_r2_followup.py:97: AssertionError
______ test_f2_nested_object_setattr_enum_in_dict_is_blocked[debug-off] _______

debug = False

    @DEBUG_MODES
    def test_f2_nested_object_setattr_enum_in_dict_is_blocked(debug: bool) -> None:
        """F2: a legally constructed IdentityStatus, then `object.__setattr__`
        rewrites brand_status to "ALIEN" while it sits inside a dict.
    
        uid/pbk1 stay null so the model-level uid/pbk1 rule cannot be what rejects
        the payload: only re-validating the enum can.
        """
    
        mutated_status = IdentityStatus(
            brand_status=BrandStatus.CONFIRMED,
            mpn_status=MpnStatus.CONFIRMED,
        )
        object.__setattr__(mutated_status, "brand_status", ILLEGAL_ENUM_VALUE)
    
        payload = {
            **_base_payload(),
            "uid": None,
            "pbk1": None,
            "identity_status": mutated_status,
        }
    
        response = _client(payload, debug).get(f"/product/read/{DOC_ID}")
    
>       _assert_empty_500(response)

tests\integration\test_product_read_r2_followup.py:157: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _

response = <Response [200 OK]>

    def _assert_empty_500(response: Any) -> None:
>       assert response.status_code == 500, (
            f"expected empty-body 500, got {response.status_code}: {response.text!r}"
        )
E       AssertionError: expected empty-body 500, got 200: '{"uid":null,"pbk1":null,"brand":"texas instruments","mpn":"lm358dr","identity_status":{"brand_status":"ALIEN","mpn_status":"CONFIRMED"},"document_id":"doc-synthetic-r2-followup-001","document_version":null,"normalizer_version":"b5-min-v0.2"}'
E       assert 200 == 500
E        +  where 200 = <Response [200 OK]>.status_code

tests\integration\test_product_read_r2_followup.py:97: AssertionError
_______ test_f2_nested_object_setattr_enum_in_dict_is_blocked[debug-on] _______

debug = True

    @DEBUG_MODES
    def test_f2_nested_object_setattr_enum_in_dict_is_blocked(debug: bool) -> None:
        """F2: a legally constructed IdentityStatus, then `object.__setattr__`
        rewrites brand_status to "ALIEN" while it sits inside a dict.
    
        uid/pbk1 stay null so the model-level uid/pbk1 rule cannot be what rejects
        the payload: only re-validating the enum can.
        """
    
        mutated_status = IdentityStatus(
            brand_status=BrandStatus.CONFIRMED,
            mpn_status=MpnStatus.CONFIRMED,
        )
        object.__setattr__(mutated_status, "brand_status", ILLEGAL_ENUM_VALUE)
    
        payload = {
            **_base_payload(),
            "uid": None,
            "pbk1": None,
            "identity_status": mutated_status,
        }
    
        response = _client(payload, debug).get(f"/product/read/{DOC_ID}")
    
>       _assert_empty_500(response)

tests\integration\test_product_read_r2_followup.py:157: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _

response = <Response [200 OK]>

    def _assert_empty_500(response: Any) -> None:
>       assert response.status_code == 500, (
            f"expected empty-body 500, got {response.status_code}: {response.text!r}"
        )
E       AssertionError: expected empty-body 500, got 200: '{"uid":null,"pbk1":null,"brand":"texas instruments","mpn":"lm358dr","identity_status":{"brand_status":"ALIEN","mpn_status":"CONFIRMED"},"document_id":"doc-synthetic-r2-followup-001","document_version":null,"normalizer_version":"b5-min-v0.2"}'
E       assert 200 == 500
E        +  where 200 = <Response [200 OK]>.status_code

tests\integration\test_product_read_r2_followup.py:97: AssertionError
___________ test_f7_unwired_repository_returns_empty_500[debug-off] ___________

debug = False

    @DEBUG_MODES
    def test_f7_unwired_repository_returns_empty_500(debug: bool) -> None:
        """F7: `app.state.product_read_repository` missing entirely.
    
        Previously this RuntimeError was raised outside the handler's try and hit
        the framework's default path; under debug=True that body is a traceback
        naming `product_read_repository`.
        """
    
        app = create_app(SyntheticFixedPayloadRepository(_base_payload()))
        del app.state.product_read_repository
        app.debug = debug
    
        response = TestClient(app, raise_server_exceptions=False).get(f"/product/read/{DOC_ID}")
    
>       _assert_empty_500(response)

tests\integration\test_product_read_r2_followup.py:317: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _

response = <Response [500 Internal Server Error]>

    def _assert_empty_500(response: Any) -> None:
        assert response.status_code == 500, (
            f"expected empty-body 500, got {response.status_code}: {response.text!r}"
        )
        assert response.status_code != 403
>       assert response.text == "", f"500 body must be empty, got {response.text!r}"
E       AssertionError: 500 body must be empty, got 'Internal Server Error'
E       assert 'Internal Server Error' == ''
E         
E         + Internal Server Error

tests\integration\test_product_read_r2_followup.py:101: AssertionError
___________ test_f7_unwired_repository_returns_empty_500[debug-on] ____________

debug = True

    @DEBUG_MODES
    def test_f7_unwired_repository_returns_empty_500(debug: bool) -> None:
        """F7: `app.state.product_read_repository` missing entirely.
    
        Previously this RuntimeError was raised outside the handler's try and hit
        the framework's default path; under debug=True that body is a traceback
        naming `product_read_repository`.
        """
    
        app = create_app(SyntheticFixedPayloadRepository(_base_payload()))
        del app.state.product_read_repository
        app.debug = debug
    
        response = TestClient(app, raise_server_exceptions=False).get(f"/product/read/{DOC_ID}")
    
>       _assert_empty_500(response)

tests\integration\test_product_read_r2_followup.py:317: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _

response = <Response [500 Internal Server Error]>

    def _assert_empty_500(response: Any) -> None:
        assert response.status_code == 500, (
            f"expected empty-body 500, got {response.status_code}: {response.text!r}"
        )
        assert response.status_code != 403
>       assert response.text == "", f"500 body must be empty, got {response.text!r}"
E       AssertionError: 500 body must be empty, got 'Traceback (most recent call last):\n  File "D:\\Program Files (x86)\\python\\Lib\\site-packages\\starlette\\middleware\\errors.py", line 164, in __call__\n    await self.app(scope, receive, _send)\n  File "D:\\Program Files (x86)\\python\\Lib\\site-packages\\fastapi\\telemetry\\_asgi.py", line 151, in __call__\n    await self.app(scope, receive, send)\n  File "D:\\Program Files (x86)\\python\\Lib\\site-packages\\starlette\\middleware\\exceptions.py", line 63, in __call__\n    await wrap_app_handling_exceptions(self.app, conn)(scope, receive, send)\n  File "D:\\Program Files (x86)\\python\\Lib\\site-packages\\starlette\\_exception_handler.py", line 53, in wrapped_app\n    raise exc\n  File "D:\\Program Files (x86)\\python\\Lib\\site-packages\\starlette\\_exception_handler.py", line 42, in wrapped_app\n    await app(scope, receive, sender)\n  File "D:\\Program Files (x86)\\python\\Lib\\site-packages\\fastapi\\middleware\\asyncexitstack.py", line 18, in __call__\n    await self.app(scope, receive, send)\n  File "D:\\Program Files (x86)\\python\\Lib\\site-packages\\starlette\\routing.py", line 683, in __call__\n    await self.middleware_stack(scope, receive, send)\n  File "D:\\Program Files (x86)\\python\\Lib\\site-packages\\fastapi\\routing.py", line 2811, in app\n    await route.handle(scope, receive, send)\n  File "D:\\Program Files (x86)\\python\\Lib\\site-packages\\fastapi\\routing.py", line 1839, in handle\n    await self.original_router.handle(scope, receive, send)\n  File "D:\\Program Files (x86)\\python\\Lib\\site-packages\\fastapi\\routing.py", line 2894, in handle\n    await included_router._handle_selected(scope, receive, send)\n  File "D:\\Program Files (x86)\\python\\Lib\\site-packages\\fastapi\\routing.py", line 1865, in _handle_selected\n    await original_route.handle(scope, receive, send)\n  File "D:\\Program Files (x86)\\python\\Lib\\site-packages\\fastapi\\routing.py", line 1328, in handle\n    await effective_context.app(scope, receive, send)\n  File "D:\\Program Files (x86)\\python\\Lib\\site-packages\\fastapi\\routing.py", line 166, in app\n    await wrap_app_handling_exceptions(app, request)(scope, receive, send)\n  File "D:\\Program Files (x86)\\python\\Lib\\site-packages\\starlette\\_exception_handler.py", line 53, in wrapped_app\n    raise exc\n  File "D:\\Program Files (x86)\\python\\Lib\\site-packages\\starlette\\_exception_handler.py", line 42, in wrapped_app\n    await app(scope, receive, sender)\n  File "D:\\Program Files (x86)\\python\\Lib\\site-packages\\fastapi\\routing.py", line 152, in app\n    response = await f(request)\n               ^^^^^^^^^^^^^^^^\n  File "D:\\Program Files (x86)\\python\\Lib\\site-packages\\fastapi\\routing.py", line 745, in app\n    raw_response = await run_endpoint_function(\n                   ^^^^^^^^^^^^^^^^^^^^^^^^^^^^\n    ...<3 lines>...\n    )\n    ^\n  File "D:\\Program Files (x86)\\python\\Lib\\site-packages\\fastapi\\routing.py", line 374, in run_endpoint_function\n    return await run_in_threadpool(\n           ^^^^^^^^^^^^^^^^^^^^^^^^\n        _run_sync_endpoint, function=dependant.call, arguments=values\n        ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^\n    )\n    ^\n  File "D:\\Program Files (x86)\\python\\Lib\\site-packages\\starlette\\concurrency.py", line 34, in run_in_threadpool\n    return await anyio.to_thread.run_sync(func)\n           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^\n  File "D:\\Program Files (x86)\\python\\Lib\\site-packages\\anyio\\to_thread.py", line 65, in run_sync\n    return await get_async_backend().run_sync_in_worker_thread(\n           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^\n        func, args, abandon_on_cancel=abandon_on_cancel, limiter=limiter\n        ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^\n    )\n    ^\n  File "D:\\Program Files (x86)\\python\\Lib\\site-packages\\anyio\\_backends\\_asyncio.py", line 2706, in run_sync_in_worker_thread\n    return await future\n           ^^^^^^^^^^^^\n  File "D:\\Program Files (x86)\\python\\Lib\\site-packages\\anyio\\_backends\\_asyncio.py", line 1100, in run\n    result = context.run(func, *args)\n  File "D:\\Program Files (x86)\\python\\Lib\\site-packages\\fastapi\\telemetry\\_api.py", line 244, in _run_sync_endpoint\n    return function(**arguments)\n  File "E:\\tmp\\d_r2_pre\\src\\icpdf\\api\\handlers.py", line 171, in read_product\n    repository = get_product_read_repository(request)\n  File "E:\\tmp\\d_r2_pre\\src\\icpdf\\api\\handlers.py", line 156, in get_product_read_repository\n    raise RuntimeError(\n    ...<2 lines>...\n    )\nRuntimeError: product_read_repository is not configured on app.state; this is a wiring error, not a contract-defined response\n'
E       assert 'Traceback (m...ed response\n' == ''
E         
E         + Traceback (most recent call last):
E         +   File "D:\Program Files (x86)\python\Lib\site-packages\starlette\middleware\errors.py", line 164, in __call__
E         +     await self.app(scope, receive, _send)
E         +   File "D:\Program Files (x86)\python\Lib\site-packages\fastapi\telemetry\_asgi.py", line 151, in __call__
E         +     await self.app(scope, receive, send)
E         +   File "D:\Program Files (x86)\python\Lib\site-packages\starlette\middleware\exceptions.py", line 63, in __call__...
E         
E         ...Full output truncated, use '-vv' to show

tests\integration\test_product_read_r2_followup.py:101: AssertionError
============================== warnings summary ===============================
D:\Program Files (x86)\python\Lib\site-packages\fastapi\testclient.py:1
  D:\Program Files (x86)\python\Lib\site-packages\fastapi\testclient.py:1: StarletteDeprecationWarning: Using `httpx` with `starlette.testclient` is deprecated; install `httpx2` instead.
    from starlette.testclient import TestClient as TestClient  # noqa

tests/integration/test_product_read_r2_followup.py::test_f1_nested_model_construct_enum_in_dict_is_blocked[debug-off]
tests/integration/test_product_read_r2_followup.py::test_f1_nested_model_construct_enum_in_dict_is_blocked[debug-on]
tests/integration/test_product_read_r2_followup.py::test_f2_nested_object_setattr_enum_in_dict_is_blocked[debug-off]
tests/integration/test_product_read_r2_followup.py::test_f2_nested_object_setattr_enum_in_dict_is_blocked[debug-on]
tests/integration/test_product_read_r2_followup.py::test_f6_model_payload_with_illegal_nested_model_is_blocked[debug-off]
tests/integration/test_product_read_r2_followup.py::test_f6_model_payload_with_illegal_nested_model_is_blocked[debug-on]
  D:\Program Files (x86)\python\Lib\site-packages\pydantic\main.py:520: UserWarning: Pydantic serializer warnings:
    PydanticSerializationUnexpectedValue(Expected `enum` - serialized value may not be as expected [field_name='brand_status', input_value='ALIEN', input_type=str])
    return self.__pydantic_serializer__.to_python(

-- Docs: https://docs.pytest.org/en/stable/how-to/capture-warnings.html
=========================== short test summary info ===========================
FAILED tests/integration/test_product_read_r2_followup.py::test_f1_nested_model_construct_enum_in_dict_is_blocked[debug-off]
FAILED tests/integration/test_product_read_r2_followup.py::test_f1_nested_model_construct_enum_in_dict_is_blocked[debug-on]
FAILED tests/integration/test_product_read_r2_followup.py::test_f2_nested_object_setattr_enum_in_dict_is_blocked[debug-off]
FAILED tests/integration/test_product_read_r2_followup.py::test_f2_nested_object_setattr_enum_in_dict_is_blocked[debug-on]
FAILED tests/integration/test_product_read_r2_followup.py::test_f7_unwired_repository_returns_empty_500[debug-off]
FAILED tests/integration/test_product_read_r2_followup.py::test_f7_unwired_repository_returns_empty_500[debug-on]
```

## 6. 说明

### 6.1 F1–F8 与测试函数对应

| 项 | 测试函数（`tests/integration/test_product_read_r2_followup.py`） |
| --- | --- |
| F1 | `test_f1_nested_model_construct_enum_in_dict_is_blocked[debug-off|debug-on]` |
| F2 | `test_f2_nested_object_setattr_enum_in_dict_is_blocked[debug-off|debug-on]` |
| F3 | `test_f3_legal_nested_model_in_dict_still_returns_200[debug-off|debug-on]`（同时断言 dict 路径与直接返回模型的响应体完全一致） |
| F4 | `test_f4_unsupported_object_in_dict_is_blocked[plain-object|custom-class-instance][debug-off|debug-on]` |
| F5 | `test_f5_nested_dict_with_illegal_model_is_blocked[debug-off|debug-on]` |
| F6 | `test_f6_model_payload_with_illegal_nested_model_is_blocked[debug-off|debug-on]` |
| F7 | `test_f7_unwired_repository_returns_empty_500[debug-off|debug-on]` |
| F8 | `test_f8_not_found_still_returns_403[debug-off|debug-on]` |
| 额外（非 F1–F8） | `test_extra_self_referencing_payload_does_not_hang[debug-off|debug-on]`：自引用 dict 必须在深度上限处终止为空体 500，用于覆盖 R2-R1 要求的深度上限（否则该限制无测试覆盖） |

全部使用 `TestClient(app, raise_server_exceptions=False)`，每个用例都在 `app.debug = False` 与 `app.debug = True` 下各跑一次（共 20 项）。

### 6.2 递归转换允许的类型与深度上限

`_to_plain_payload(value)` 只做顶层判定，然后交给 `_plainify(value, 0)` 递归：

- 顶层仍只接受 `BaseModel` 或 `dict`，其他类型直接判为边界失败（与修订前一致）。
- 递归中「原样返回」：`str`、`int`、`float`、`bool`、`None`、`Enum` 实例（含 `BrandStatus` 这类 `str` 子类枚举）。
- 递归进入：`BaseModel` → `model_dump(mode="python")` 后继续递归其结果；`dict` → 逐值递归，**键不是 `str` 即判边界失败**；`list` / `tuple` → 逐元素递归（`tuple` 以 list 形式返回）。
- 其他任何类型一律抛 `_ProductReadOutputBoundaryError`，不强制转换、不字符串化、不部分读取。
- 深度上限：`_MAX_PLAINIFY_DEPTH = 32`，判定条件 `depth > 32` 即失败，等价于最多允许 33 层容器/模型嵌套；自引用结构会在第 33 层终止为边界失败，不会抛 `RecursionError`。
- 未使用 `revalidate_instances="always"`，`models.py` 未改。若后续仍想加该配置，建议另行讨论：它能兜住"嵌套模型未展开"这一整类问题，但会改变模型的全局校验语义，不适合作为本轮的定点修复。

### 6.3 修复前反证的实际结果（如实说明一处与 Prompt 预期不符）

在 `da7c339` 的临时 worktree 中，新测试 20 项里 **6 项失败**：

- F1（debug-off / debug-on）：失败形态正是缺陷本身 —— 返回 **200**，响应体含 `"identity_status":{"brand_status":"ALIEN","mpn_status":"PENDING"}`。
- F2（debug-off / debug-on）：同上，原因是 `object.__setattr__` 写进去的值没有被重新校验（uid/pbk1 特意留空，排除 uid/pbk1 规则干扰）。
- F7（debug-off / debug-on）：debug-off 返回 500 但体是 `Internal Server Error`（非空）；debug-on 返回完整 traceback，含 starlette 路径与 `product_read_repository`。

**与 Prompt 预期不符的一点**：Prompt 把 F5 列为应失败的项，实际 F5 在修复前**通过**。原因：本契约所有模型都是 `extra="forbid"`，把 `model_construct` 构造的 `IdentityStatus` 塞进 `identity_status` 的 dict 里（`{"brand_status": <model>, "mpn_status": ...}`），旧实现的 `model_validate` 也会因为该字段拿到模型实例而非枚举/字符串而失败，所以旧实现同样返回 500。同理 F4、F6 修复前也通过：F6 走 BaseModel 分支，`model_dump` 本来就会递归展开子模型；F4 的对象类型会在 `model_validate` 阶段被拒绝。

因此 F4 / F5 / F6 的定位是**回归守卫**：它们会抓住"递归被改浅、被去掉、或只在顶层展开"的退化（那类退化会让旧行为复活），但不是本次缺陷的复现用例。真正复现缺陷的是 F1 / F2 / F7。

### 6.4 仍然保留的边界

1. **`_forbidden_response` 构造失败的路径**：403 体在 `except ProductNotFoundError` 分支内由 `ErrorResponse` / `ErrorDetail` 构造。若该构造本身抛异常，异常发生在"处理另一异常"期间，不会被同级 `except` 子句捕获，仍会走到框架默认路径。当前不可能触发（`code` 是固定字面量，`message` 是该分支内的字面量，`correlation_id` 是本模块生成的 uuid4 字符串）。Reviewer 已判为非阻断，本轮不处理，已在 `handlers.py` 模块 docstring 中写明为真实缺口而非"安全"。
2. **认证（P1-2）与 D-15 审计（P1-3）仍未实现**。403 只是 D-28 的存在性隐藏；`correlation_id` 只是响应字段，不代表审计已落地。
3. **500 的具体响应格式仍待 Owner 另行裁定**。本轮保持"500 + 空体 + 不泄露"，没有把它写成契约行为。
4. **无日志**：内部错误在本地运行时没有可观测信号（日志持久化未授权）。
5. **pydantic 自身的 serializer warning**：dump 一个已经非法的模型（`brand_status="ALIEN"`）时 pydantic 会发 `UserWarning`（本次 9 条）。这是 pydantic 的行为，本轮未抑制（`model_dump(mode="python")` 保持原样调用）。
6. **422 请求校验**仍是 FastAPI 默认，未覆盖。
7. 只在 `TestClient` 的 HTTP 层验证，未起真实服务（禁止部署与监听）。

### 6.5 改动范围与回归

- 改动 2 个文件：`src/icpdf/api/handlers.py`（R2-R1 / R2-R2 / R2-R3）与新增 `tests/integration/test_product_read_r2_followup.py`。
- `models.py`、`repository.py`、`pyproject.toml`、契约/裁定/授权文件均未改；morrishk-site-upgrade-review 仓库未触碰。
- 原有 75 项测试全部通过，**断言一行未改**；B 的测试里不存在"依赖接线 RuntimeError 走框架默认路径"的断言（`RuntimeError` 仅作为 repository 抛出的异常出现在 E4/E5b），所以 R2-R2 不需要改动任何既有测试。
- 本地一个 commit `cc75a99`，未推送，未改写历史。两个既有未跟踪项未动。
