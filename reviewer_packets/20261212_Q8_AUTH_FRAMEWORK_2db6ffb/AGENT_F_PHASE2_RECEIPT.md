第二阶段完成，已在本地提交 `2db6ffb`，**未推送**。回执如下。

## 一、HEAD / 状态 / 日志

```
$ git rev-parse HEAD
2db6ffb26037b0ce5026e0f117e25b5443a3be57

$ git status --porcelain=v1
?? aq_product_read_review.patch
?? reviewer/p0_2_dc_decision_20261125/review_verdicts/iq01_independent_review/
已跟踪改动=0   未跟踪=2（仍是原来那两项，未动）

$ git log --oneline -3
2db6ffb feat(api): RS-side auth framework per contract v4 (400/401/403 + WWW-Authenticate, abstract TokenVerifier, fail-closed empty 500 when unconfigured); no JWT verification, no new deps
2a18577 docs(api): restore fixed 403 body structure in handlers docstring; no auth implied
cc75a99 fix(api): recursively plainify repository payload before output revalidation; cover repository wiring in empty-body 500; narrow 403 docstring

origin/docs/p0-2-dc-decision-20261125 = 2a18577…   本地领先远端 1 个提交（未推送）
```

## 二、`git show --stat HEAD`

```
commit 2db6ffb26037b0ce5026e0f117e25b5443a3be57
Author: esan <esan.wu@gmail.com>
Date:   Sat Dec 12 14:50:13 2026 +0800

    feat(api): RS-side auth framework per contract v4 (400/401/403 + WWW-Authenticate,
    abstract TokenVerifier, fail-closed empty 500 when unconfigured); no JWT
    verification, no new deps

 src/icpdf/api/__init__.py                          |  40 +-
 src/icpdf/api/app.py                               |  39 +-
 src/icpdf/api/auth.py                              | 248 ++++++
 src/icpdf/api/handlers.py                          | 347 ++++++--
 src/icpdf/api/models.py                            |  40 +-
 tests/integration/_product_read_auth_doubles.py    | 104 +++
 tests/integration/_www_authenticate_parser.py      | 153 ++++
 .../integration/test_product_read_api_contract.py  |  10 +-
 .../integration/test_product_read_auth_contract.py | 895 +++++++++++++++++++++
 .../test_product_read_internal_error_path.py       |  43 +-
 .../test_product_read_output_boundary.py           |  12 +-
 tests/integration/test_product_read_r2_followup.py |  27 +-
 .../test_product_read_request_validation.py        |  10 +-
 tests/unit/test_product_read_error_model.py        |  32 +-
 14 files changed, 1863 insertions(+), 137 deletions(-)
```

## 三、完整的 `git diff 2a18577..HEAD`

97,947 字节 / 2,381 行，已原样落盘并附上（左起第一个文件 `git_diff_2a18577_HEAD.diff`），可直接核对：

```
sha256 = 366f5bbccf817f26761501468ef08cf4d51f517212d0eb51c1455c8c27227a7f
```

之所以不在这里整段贴出，是因为 2,381 行里约 1,500 行是新增测试正文；贴进来会淹没真正需要你看的 `src/` 部分。文件是 `git diff` 的原始字节透传，未做任何裁剪或转写。

## 四、断言未改的证明

对 6 个文件跑 `git diff -U0 2a18577..HEAD -- <file>`，只保留以 `+`/`-` 开头且含独立单词 `assert` 的行：

```
--- tests/integration/test_product_read_api_contract.py
    （无 assert 行改动）
--- tests/integration/test_product_read_internal_error_path.py
    （无 assert 行改动）
--- tests/integration/test_product_read_output_boundary.py
    （无 assert 行改动）
--- tests/integration/test_product_read_r2_followup.py
    （无 assert 行改动）
--- tests/integration/test_product_read_request_validation.py
    （无 assert 行改动）
--- tests/unit/test_product_read_error_model.py
-    assert get_args(annotation) == ("FORBIDDEN",)
+    assert set(get_args(annotation)) == {
```

**除 D1 那一处之外，一行断言都没有改动。** 两点补充说明：

- `test_product_read_api_contract.py` 的 diff 里有一行注释含 "assertion" 一词（"No assertion in this module is changed by that."），用 `assert` 单词边界过滤后不算命中，不是断言改动。
- 新增的 `+    assert set(...) == {` 下面那 4 行是这一个断言的续行（4 个字符串常量），属于同一条断言的语法展开，不是 5 条断言。

D1 的唯一改动本体（含 docstring 同步）：

```diff
-    assert get_args(annotation) == ("FORBIDDEN",)
+    assert set(get_args(annotation)) == {
+        "FORBIDDEN",
+        "MISSING_CREDENTIALS",
+        "INVALID_TOKEN",
+        "INVALID_REQUEST",
+    }
```

## 五、65 处准备代码修改的逐处清单

改动集中在 **13 个构造点**（6 个 helper + 7 处内联），按测试函数落到 65 项。缩写：**替身**=`token_verifier=SyntheticFixedTokenVerifier()`；**头**=`AUTH_HEADERS`（client 级默认头，请求行一字未动）。

| 文件::函数（项数） | 改了什么 |
|---|---|
| api_contract::test_normal_read_returns_200_with_full_contract_shape | 经 `_build_client`：替身 + 头 |
| api_contract::test_identity_status_has_two_independent_fields | 同上 |
| api_contract::test_document_version_present_with_value | 同上 |
| api_contract::test_document_version_present_as_null_when_unavailable | 同上 |
| api_contract::test_unknown_document_id_returns_403_fixed_minimal_body | 同上 |
| api_contract::test_correlation_id_is_present_and_well_formed_on_error | 同上 |
| api_contract::test_error_response_does_not_leak_resource_existence_hint | 同上 |
| internal_error_path::test_e3_not_found_still_returns_403_with_the_fixed_body（2） | 内联构造点 P1：替身 + 头 |
| internal_error_path::test_e3_not_found_body_carries_no_internal_detail | 内联构造点 P2：替身 + 头 |
| internal_error_path::test_e4_non_not_found_repository_exception_returns_empty_500（4） | 经 `_client_for_exception`：替身 + 头 |
| internal_error_path::test_e4_exception_from_output_boundary_helper_is_also_empty_500 | 内联构造点 P3：替身 + 头 |
| internal_error_path::test_e5a_output_boundary_failure_is_empty_500_under_debug_true | 内联构造点 P4：替身 + 头 |
| internal_error_path::test_e5b_repository_exception_is_empty_500_under_debug_true（3） | 经 `_client_for_exception`：替身 + 头 |
| internal_error_path::test_e5c_not_found_still_returns_403_under_debug_true | 经 `_client_for_exception`：替身 + 头 |
| internal_error_path::test_e5_legal_payload_still_returns_200_under_debug_true | 内联构造点 P5：替身 + 头 |
| output_boundary::test_t3_model_construct_bypass_cannot_reach_200 | 经 `_client`：替身 + 头 |
| output_boundary::test_t4_object_setattr_top_level_bypass_cannot_reach_200 | 同上 |
| output_boundary::test_t4_object_setattr_nested_bypass_cannot_reach_200 | 同上 |
| output_boundary::test_t5_illegal_dict_payload_cannot_reach_200 | 同上 |
| output_boundary::test_t5_legal_dict_payload_still_returns_200 | 同上 |
| output_boundary::test_t5_non_model_non_dict_payload_cannot_reach_200 | 同上 |
| output_boundary::test_t6_status_and_identity_matrix（16） | 同上 |
| output_boundary::test_legal_model_payload_still_returns_200 | 同上 |
| r2_followup::test_f1_nested_model_construct_enum_in_dict_is_blocked（2） | 经 `_client(payload, debug)`：替身 + 头 |
| r2_followup::test_f2_nested_object_setattr_enum_in_dict_is_blocked（2） | 同上 |
| r2_followup::test_f3_legal_nested_model_in_dict_still_returns_200（2） | 同上 |
| r2_followup::test_f4_unsupported_object_in_dict_is_blocked（4） | 同上 |
| r2_followup::test_f5_nested_dict_with_illegal_model_is_blocked（2） | 同上 |
| r2_followup::test_f6_model_payload_with_illegal_nested_model_is_blocked（2） | 同上 |
| r2_followup::test_extra_self_referencing_payload_does_not_hang（2） | 同上 |
| r2_followup::test_f7_unwired_repository_returns_empty_500（2） | 内联构造点：替身 + 头（仍 `del app.state.product_read_repository`） |
| r2_followup::test_f8_not_found_still_returns_403（2） | 内联构造点：替身 + 头 |
| request_validation::test_empty_repository_returns_403_not_500_for_any_id | 内联构造点：替身 + 头 |
| （不计入 65）request_validation::test_missing_document_id_path_segment_does_not_match_route | **未改**，路由不匹配、到不了 handler |

合计：7+14+23+20+1 = **65**。另外每文件各加一行 import（`from _product_read_auth_doubles import …`），不含断言。

## 六、测试结果

逐文件（`python -m pytest <file> -p no:warnings`）：

```
 16  16 passed in 0.47s   tests/unit/test_product_read_error_model.py
  6  6 passed in 0.41s    tests/unit/test_product_read_model_immutability.py
  7  7 passed in 0.42s    tests/unit/test_product_read_repository.py
  7  7 passed in 1.55s    tests/integration/test_product_read_api_contract.py
 14  14 passed in 1.62s   tests/integration/test_product_read_internal_error_path.py
 23  23 passed in 1.63s   tests/integration/test_product_read_output_boundary.py
 20  20 passed in 1.59s   tests/integration/test_product_read_r2_followup.py
  2  2 passed in 1.34s    tests/integration/test_product_read_request_validation.py
 75  75 passed in 2.69s   tests/integration/test_product_read_auth_contract.py   ← 新增
170  合计
```

合并运行 stdout 原文（260 字节，全文附上）：

```
........................................................................ [ 42%]
........................................................................ [ 84%]
..........................                                               [100%]
170 passed in 3.73s
```

原有 8 个文件仍是 16/6/7/7/14/23/20/2 = **95 项，一项不多一项不少**；新增 75 项。

**一个必须如实报告的旁证**：跑全仓库 `pytest` 时有 1 项失败，与本任务无关——

```
tests/unit/test_assembly.py::test_a1_10_pipeline_py_is_byte_identical_to_the_authorised_snapshot
AssertionError: assert '86c00549…' == '3394bb66…'
```

证据：该测试校验 `src/icpdf/parser/pipeline.py` 的 SHA256，而该文件相对 HEAD **未被改动**（`git diff --stat 2a18577 -- …/pipeline.py` 为空；HEAD blob 与 worktree blob 同为 `9eae913…`），即这条失败在 `2a18577` 上原本就存在，不在 8 个 product_read 测试文件范围内，本次没有触碰它，也没有修它。

## 七、禁止词扫描

```
$ grep -rn -iE "jwt|jwk|rs256|hs256|es256|issuer|private_key|public_key" src/icpdf/api
src/icpdf/api/auth.py:15:  - It does NOT verify tokens. There is no JWT parsing, no signature
src/icpdf/api/auth.py:16:    algorithm, no key material, no JWKS, no issuer configuration, and no
src/icpdf/api/auth.py:17:    credential storage anywhere in this repository. `Q10c` (issuer) and
src/icpdf/api/auth.py:103:    audience/issuer mismatch, disabled client).
src/icpdf/api/handlers.py:15:  `TokenVerifier` in this repository, and none can exist yet: Q10c (issuer)
src/icpdf/api/handlers.py:16:  and Q10d (verification method) are OPEN, and no JWT parsing, signature
src/icpdf/api/handlers.py:17:    algorithm, key material or JWKS code is authorized here. `auth.py` holds
src/icpdf/api/__init__.py:16:    anywhere in this repository, and none can exist before Q10c (issuer)
src/icpdf/api/__init__.py:17:    and Q10d (verification method) are decided: no JWT parsing, signature
src/icpdf/api/__init__.py:18:    algorithm, key material or JWKS code exists here. Only `tests/` supplies
```

**10 条命中全部是 docstring 里的"未实现"声明，没有一行是可执行代码。** 逐条性质：

| 位置 | 性质 |
|---|---|
| auth.py:15-17 | "It does NOT verify tokens. There is no JWT parsing… no JWKS, no issuer configuration" —— 否定式声明，说明 Q10c/Q10d 仍 OPEN |
| auth.py:103 | `TokenInvalidError` 的 docstring 列举 Token 值无效的**原因类别**（含 audience/issuer mismatch），是 AC-2 要求"所有原因同一出口"的说明，没有 issuer 配置 |
| handlers.py:15-17 | "none can exist yet: Q10c (issuer) and Q10d … no JWT parsing, signature algorithm, key material or JWKS code is authorized here" |
| __init__.py:16-18 | 同上，模块状态段 |

若把这三处 docstring 的说明性文字删掉反而失去审计线索，故保留；代码中零命中：没有 `import jwt`、没有 `jwks`、没有密钥常量、没有任何算法标识符。

## 八、`git diff 2a18577..HEAD -- pyproject.toml`

```
（空输出）
```

依赖文件一字未改，`fastapi/starlette/pydantic/httpx` 全是既有依赖；`run_in_threadpool` 来自已在依赖树里的 starlette，`urllib.parse` 是标准库。

## 九、AC 对照、D1–D3 落点、仍保留的边界

**AC 对照**（`tests/integration/test_product_read_auth_contract.py`，75 项）：

| AC | 覆盖方式 |
|---|---|
| AC-1 | `test_ac1_*`：401 + `MISSING_CREDENTIALS` + 固定 message + `Bearer realm="dsbit-business-api"`（无 error / 无 error_description），两种 debug 模式；repository 计数 0 |
| AC-2 | `test_ac2_*`：7 种原因走同一个 `except TokenInvalidError` 出口，响应除 `correlation_id` 外逐字节相同；原因字符串不落 body/header |
| AC-3 | `test_ac3_*`：403 + `FORBIDDEN` + `insufficient_scope` 且 `scope="product.read"`；repository 计数 0 |
| AC-4 | `test_ac4_*`：资源层拒绝 → 403 且**不带**挑战头；与"不存在"按比较口径完全一致 |
| AC-5 | (i) 401 / 401-invalid / 403(a) 三种前置失败，对"存在 / 不存在"两种 document_id 响应相同且 repository 计数 0；(ii) 403(b) 两种情形相同 |
| AC-6 | `test_ac6_*`：token、`client_id` 均不出现在 body 与所有 header 值中 |
| AC-7 | 400/401/403 的 `correlation_id` 非空；连续 10 次请求无重复 |
| AC-8 | 由既有 95 项保证（断言零改动） |
| AC-9 | 无头 / `Basic` → 401 `MISSING_CREDENTIALS`；`Bearer` 空、仅空白、非法字符、两个 token、一段两个凭证 → 400 `INVALID_REQUEST`；`Bearer` 后多空格合法 → 200 |
| AC-10 | 多 Authorization 字段、头+查询、仅查询、重复查询参数、仅表单体、头+表单体，六种一律 400 |
| AC-11 | 四种挑战头全部经 `_www_authenticate_parser.py` 做语法解析：单 challenge、scheme=Bearer、无重复参数、仅可打印 ASCII、无 CR/LF；请求输入（引号/逗号/CRLF/分号）不出现在头里 |
| AC-12 | 400/401/401/403a/403b 的 status+code+挑战头与 §4 表格逐行对照 |

**D1–D3 落点**：

- **D1** → `src/icpdf/api/models.py` `ErrorDetail.code` 的 4 值 `Literal`；断言改动在 `tests/unit/test_product_read_error_model.py::test_e1_error_code_literal_is_single_valued`（第四节点那条）。
- **D2** → `handlers._verifier_not_configured_response()`（唯一决定形状的函数），由 `except _VerifierNotConfiguredError` 分支选中；`get_product_read_token_verifier` 只在 `app.state` 取不到时抛该异常，**不回退任何默认校验器**；`create_app` 把 `None` 原样存进 state。测试 `test_d2_*` 两种 debug 模式，repository 计数 0，且带合法头也照样 500。
- **D3** → `handlers.read_product` 改为 `async def`；`auth.classify_auth_request` 用 `urllib.parse.parse_qs` 解析 urlencoded 表单体（仅用于判断是否携带 token）；repository 经 `await run_in_threadpool(repository.get_by_document_id, document_id)` 调，测试 `test_d3_repository_runs_in_a_worker_thread_not_on_the_event_loop` 断言调用时**没有** running event loop；输出边界的 `_plainify` → `model_validate` 留在事件循环内（纯 CPU，无 I/O）。

**仍然保留的边界（未因本次实现而消失）**：

1. **Token 验签不存在**：仓库里没有真实 `TokenVerifier`，`src/` 里连一个实现都没有。这一层是"框架 + 端口"，不是可用的认证系统。
2. **D-15 审计未实现**：`correlation_id` 只是响应字段；任何失败原因都没有记录、没有落盘、没有打印。
3. **部署与对外暴露仍禁止**：没有 AS、没有凭证签发、没有存储、没有 uvicorn 启动入口。
4. **既有空体 500 边界的残余缺口未变**：`_contract_error_response` 内部构造 `ErrorResponse` 若本身抛异常，仍不被同级 `except` 捕获（现在它服务于四条错误路径，缺口面比之前宽一点，但触发条件仍要求固定字面量构造失败，今天不可能发生）——docstring 里照旧记为真实缺口，未当作安全。
5. **`read_product` 变 async 后的阻塞风险**：仓库调用已移入线程池，但 `_plainify`/`model_validate` 对超大 payload 仍是同步 CPU 工作；本次未加大小上限（契约没有该项），如需上限应走单独授权。
6. **§2.6 的一个未定义角落**：非 urlencoded（例如 `application/json`）的请求体既不读也不判 400，按"无凭证"→401 处理；urlencoded 体但非 UTF-8 则按分类器异常 → 空体 500。两者都不在契约文字内，我在 `auth.py` 里显式记录，没有替你做决定。

本轮未做的：未推送、未改 `pyproject.toml`、未加依赖、未写 JWT/算法/密钥/JWKS/issuer 相关代码、未连 AS、未写存储或审计、未部署、未用 `git add -A`/`git add .`、未动那 2 个未跟踪项。
