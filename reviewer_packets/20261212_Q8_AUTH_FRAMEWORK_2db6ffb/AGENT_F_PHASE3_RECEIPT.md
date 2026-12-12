第三阶段完成，本地提交 `60c7551a9f237d6f71ca12bfbe6c8032b8ebfdb3`，**未推送**（本阶段 Prompt 未要求 push，我没碰远端）。回执如下。

## 一、HEAD / 状态 / 日志

```
$ git rev-parse HEAD
60c7551a9f237d6f71ca12bfbe6c8032b8ebfdb3

$ git rev-parse HEAD~1
2db6ffb26037b0ce5026e0f117e25b5443a3be57

$ git status --porcelain=v1
?? aq_product_read_review.patch
?? reviewer/p0_2_dc_decision_20261125/review_verdicts/iq01_independent_review/
已跟踪改动=0   未跟踪=2（仍是原来那两项，一个字都没动）

$ git log --oneline -3
60c7551 fix(api): strict Bearer SP-only separator (HTAB -> 400); exact form media type; non-UTF-8 urlencoded -> 400 (G1); guard 403(a)/(b) construction (G2); AC-5(i) coverage for 400 shapes
2db6ffb feat(api): RS-side auth framework per contract v4 (400/401/403 + WWW-Authenticate, abstract TokenVerifier, fail-closed empty 500 when unconfigured); no JWT verification, no new deps
2a18577 docs(api): restore fixed 403 body structure in handlers docstring; no auth implied

origin/docs/p0-2-dc-decision-20261125 = 2a18577…   本地领先远端 2 个提交（2db6ffb、60c7551），本次未推送
```

## 二、`git show --stat HEAD`

```
60c7551 fix(api): strict Bearer SP-only separator (HTAB -> 400); exact form media type; non-UTF-8 urlencoded -> 400 (G1); guard 403(a)/(b) construction (G2); AC-5(i) coverage for 400 shapes
 src/icpdf/api/auth.py                              | 153 ++++++--
 src/icpdf/api/handlers.py                          |  64 +++-
 .../integration/test_product_read_auth_contract.py | 409 +++++++++++++++++++++
 3 files changed, 586 insertions(+), 40 deletions(-)
```

## 三、完整的 `git diff 2db6ffb..HEAD`

用 `git diff --output=` 直接生成，UTF-8 / LF-only，未做任何裁剪、重排或转写：

```
路径   : E:/tmp/f_phase3/git_diff_2db6ffb_HEAD.diff
大小   : 30968 字节 / 741 行
行尾   : LF-only（全文 0 处 CRLF）
sha256 = 3af855b6d8c24e5a36bba7275b8ca2c9d027a8b96624ed719c9bf1b270d571ab
```

`git diff --numstat`（added / deleted / path）：

```
124	29	src/icpdf/api/auth.py
53	11	src/icpdf/api/handlers.py
409	0	tests/integration/test_product_read_auth_contract.py
```

**断言未改的证明**（`tests/` 侧删除行总数 = 0，所以断言一行都不可能被改）：

```
$ git diff --numstat 2db6ffb..HEAD -- tests/
409     0       tests/integration/test_product_read_auth_contract.py

$ git diff -U0 2db6ffb..HEAD -- tests/ | grep -E "^-[^-]" | grep -cE "(^|[^a-zA-Z_])assert([^a-zA-Z_]|$)"
0
```

`src/` 部分的 diff 逐字贴在本回执第七节；消息正文里同样贴的是这一段。测试新增 409 行的字节级原文在 `.diff` 文件里，sha256 已固定——不是裁剪，文件本身就是 `git diff` 的原始输出。

## 四、M1 / M2 / M3 / G1 / G2 落点（行号基于 60c7551）

| 项 | 文件:行 | 内容 |
|---|---|---|
| M1 | `src/icpdf/api/auth.py:87` | `_TOKEN_CHARS`（RFC 9110 §5.6.2 token 字符集） |
| M1 | `src/icpdf/api/auth.py:278` | `_split_scheme()`：逐字扫描 scheme，两端都不 strip |
| M1 | `src/icpdf/api/auth.py:261` | `if not remainder or remainder[0] != " "` → MALFORMED |
| M1 | `src/icpdf/api/auth.py:266` | `token = remainder.lstrip(" ")`（只去 SP，不去 HTAB） |
| M2 | `tests/.../test_product_read_auth_contract.py:1005` | `_request_shape_400_cases()`：9 种 400 形态 |
| M3 | `src/icpdf/api/auth.py:83` | `_FORM_MEDIA_TYPE` 常量（原 `_FORM_CONTENT_TYPE_PREFIX` 已删） |
| M3 | `src/icpdf/api/auth.py:296` | `_is_form_media_type()`：解析 media type 后相等比较，非前缀 |
| G1 | `src/icpdf/api/auth.py:168` | `_FormTokenState`（`decode_failed` 一等结果） |
| G1 | `src/icpdf/api/auth.py:227` | `if form.decode_failed: return MALFORMED`，优先于所有传输规则 |
| G2 | `src/icpdf/api/handlers.py:272` | `_contract_error_or_internal()` 新增 |
| G2 | `src/icpdf/api/handlers.py:519` / `:536` | 403(a) / 403(b) 改为经 wrapper 构造 |
| G2 | `src/icpdf/api/handlers.py:90` | docstring「Known residual boundary」段改写为「CLOSED by G2」 |

新增测试函数（共 45 个用例节点）：

| 组 | 用例数 | 函数 |
|---|---|---|
| M1 | 8 | `test_m1_non_sp_separator_or_trailing_whitespace_is_400`（5 参数：htab-separator / sp-then-htab / trailing-htab / trailing-sp / leading-ows）、`test_m1_scheme_and_token_without_any_separator_is_401_not_400`、`test_m1_multiple_sp_after_scheme_is_still_accepted`、`test_m1_non_bearer_scheme_stays_401_even_with_htab_separator` |
| M2 | 18 | `test_m2_every_400_shape_is_identical_regardless_of_resource_existence`（9 形态 × debug off/on） |
| M3 | 8 | `test_m3_non_matching_media_type_body_is_not_a_form_transport`（4 参数）、`test_m3_exact_media_type_with_parameters_or_case_is_a_form_transport`（4 参数） |
| G1 | 5 | `test_g1_non_utf8_urlencoded_body_is_400_not_500`（with-header / without-header × debug off/on）、`test_g1_undecodable_body_does_not_leak_decoder_detail` |
| G2 | 6 | `test_g2_403_construction_failure_returns_empty_500`（403a / 403b × debug off/on）、`test_g2_403_construction_is_used_on_the_happy_rejection_paths`（× debug off/on） |

M2 的 9 种形态：`htab-separator`、`bearer-without-token`、`duplicate-authorization`、`header-plus-query`、`query-only`、`repeated-query`、`form-only`、`header-plus-form`、`undecodable-form`。每种形态对 `PRESENT_DOC_ID` 与 `ABSENT_DOC_ID` 各请求一次，断言两个 `_surface()`（状态码、除 `correlation_id` 外的 body、`WWW-Authenticate`）完全相同，且 `repo.call_count == 0`。

## 五、测试结果

9 个 product_read 相关文件，`-v --tb=short`，完整输出落盘：

```

-- Docs: https://docs.pytest.org/en/stable/how-to/capture-warnings.html
======================= 215 passed, 9 warnings in 5.61s =======================

路径   : E:/tmp/f_phase3/pytest_output.txt
大小   : 31221 字节 / 243 行
sha256 = b1c3f69455915a3ba119948ad258547ae5237bcc722dd5ad8acf6f0335de203a
```

分组计数（从该文件的 `PASSED` 行统计）：

```
m1: 8    m2: 18    m3: 8    g1: 5    g2: 6     合计 45
总 PASSED: 215      FAILED/ERROR: 0
```

第二阶段结束时是 170 passed，本次 170 → 215，增量正好是新增的 45 项，没有任何既有用例被删或被跳过。

**仍需如实报告的旁证**：全仓库 `pytest` 是 `1 failed, 1135 passed, 2 xfailed`。失败项仍是同一个与本任务无关的
`tests/unit/test_assembly.py::test_a1_10_pipeline_py_is_byte_identical_to_the_authorised_snapshot`。再次核实：`git diff --stat 2a18577 -- src/icpdf/pipeline.py` 为空、`git status --porcelain=v1 -- src/icpdf/pipeline.py` 为空，本任务从头到尾没有碰过 `pipeline.py`。我没有修它，也没有为了让它通过而调整任何东西。

## 六、G2 的「红先」证据（探针原始输出）

在写断言之前，先用探针模拟「没有 G2 wrapper」的旧实现（把 `_contract_error_or_internal` 换成直通，并让 `_contract_error_response` 抛异常），两种 debug 模式各跑一次：

```
debug=False status=500 body_len=21 leak=False traceback=False
debug=True  status=500 body_len=4246 leak=True  traceback=True
```

- `debug=True`：**4246 字节的 traceback 体**，且含探针塞进去的内部标记——正是 docstring 里描述的那个缺口；此时 `response.content == b""`、`LEAK_MARKER not in text`、`"Traceback" not in text` 三条断言同时不成立。
- `debug=False`：21 字节的 `Internal Server Error` 纯文本，`content == b""` 这条同样不成立。

加上 wrapper 后两种模式都回到 `content == b""`。所以 `test_g2*` 是真的会失败，不是恒真断言。探针脚本：`E://tmp//f_probe_phase3//probe_g2.py`。

## 七、`src/` 的完整 diff（逐字）

```diff
diff --git a/src/icpdf/api/auth.py b/src/icpdf/api/auth.py
index 404354b..c5d6a08 100644
--- a/src/icpdf/api/auth.py
+++ b/src/icpdf/api/auth.py
@@ -76,7 +76,19 @@ CHALLENGE_INSUFFICIENT_SCOPE: Final[str] = (
 # Request token transports this RS does NOT accept (§2.6) still name the
 # parameter the same way RFC 6750 does, so their presence can be detected.
 _ACCESS_TOKEN_PARAMETER: Final[str] = "access_token"
-_FORM_CONTENT_TYPE_PREFIX: Final[str] = "application/x-www-form-urlencoded"
+
+# The accepted form media type (§2.6). Matched EXACTLY against the parsed
+# media type — a suffix such as `application/x-www-form-urlencoded-evil` is a
+# different media type and must not be treated as a form body (M3).
+_FORM_MEDIA_TYPE: Final[str] = "application/x-www-form-urlencoded"
+
+# `auth-scheme` / token characters per RFC 9110 §5.6.2. Used to find the end
+# of the scheme name in the Authorization field value.
+_TOKEN_CHARS: Final[frozenset[str]] = frozenset(
+    "!#$%&'*+-.^_`|~0123456789"
+    "abcdefghijklmnopqrstuvwxyz"
+    "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
+)
 
 # b64token per RFC 6750 §2.1: one or more base64url/base64 characters,
 # optionally followed by `=` padding. Used only to decide "this is a
@@ -152,13 +164,28 @@ class AuthRequestClassificationError(Exception):
     """
 
 
+@dataclass(frozen=True)
+class _FormTokenState:
+    """What a (possibly absent) form body contributes to the classification.
+
+    `decode_failed` is a first-class outcome rather than an exception: an
+    urlencoded body that is not valid UTF-8 is a malformed authentication
+    request (400 `INVALID_REQUEST`, Owner decision G1), not an internal
+    error.
+    """
+
+    values: tuple[str, ...] = ()
+    decode_failed: bool = False
+
+
 async def classify_auth_request(request: Request) -> AuthRequestClassification:
     """Classify a request per contract v4 §2.6.
 
     Only the Authorization header is an accepted transport. The precedence
     below is deliberate and does not depend on the target resource:
 
-      1. Conflicting / repeated credentials -> MALFORMED (400).
+      1. Undecodable / repeated form parameter, or conflicting transports,
+         or repeated Authorization fields -> MALFORMED (400).
       2. A single Authorization header that is not a Bearer scheme -> 401
          path (§2.6: "no usable Bearer authentication information").
       3. A Bearer credential with bad syntax -> MALFORMED (400).
@@ -166,21 +193,49 @@ async def classify_auth_request(request: Request) -> AuthRequestClassification:
 
     A form body is only inspected to see whether it carries a token; its
     mere presence is NOT an error (D3).
+
+    Bearer separator (M1, RFC 6750 §2.1: `"Bearer" 1*SP b64token`):
+    the field value is parsed VERBATIM — nothing is stripped, at either end,
+    before or after the split. `"Bearer"` (no separator) is malformed; the
+    separator may only be one or more SP (0x20); HTAB or any other
+    whitespace there, or trailing whitespace after the token, is malformed.
+    Whitespace is never removed to repair a broken separator: doing so would
+    turn `Bearer\tTOKEN` or `Bearer TOKEN\t` into a well-formed credential.
+
+    One consequence worth stating, because it is a 401 and not a 400:
+    `"BearerTOKEN"` (no separator and no space anywhere) is a single
+    `token` per RFC 9110, i.e. its auth-scheme is `BearerTOKEN`, which is
+    not Bearer — so it takes the non-Bearer path below (401
+    `MISSING_CREDENTIALS`), the same as `Basic ...`. It is not "repaired";
+    there is simply no Bearer scheme to parse a separator for.
+
+    Consequence, stated so it is not a surprise: a leading OWS before the
+    scheme name is also not stripped, so `" Bearer TOKEN"` is malformed
+    rather than accepted. Real HTTP servers are free to trim OWS around a
+    field value before a framework sees it; this module simply does not rely
+    on that trimming in either direction.
     """
 
-    auth_values = [value for value in request.headers.getlist("authorization")]
+    auth_values = list(request.headers.getlist("authorization"))
     query_values = request.query_params.getlist(_ACCESS_TOKEN_PARAMETER)
-    form_values = await _form_access_token_values(request)
+    form = await _form_token_state(request)
+
+    # Owner decision G1: an urlencoded body that cannot be decoded is a
+    # malformed authentication request. It is rejected even when a valid
+    # Authorization header is also present, because the body cannot be shown
+    # to be token-free.
+    if form.decode_failed:
+        return AuthRequestClassification(AuthRequestForm.MALFORMED, None)
 
     # Repeated parameters are invalid_request (§2.6 / P-4).
-    if len(query_values) > 1 or len(form_values) > 1:
+    if len(query_values) > 1 or len(form.values) > 1:
         return AuthRequestClassification(AuthRequestForm.MALFORMED, None)
 
     # Several Authorization fields: reject, never pick one (§2.6).
     if len(auth_values) > 1:
         return AuthRequestClassification(AuthRequestForm.MALFORMED, None)
 
-    transported_out_of_band = bool(query_values) or bool(form_values)
+    transported_out_of_band = bool(query_values) or bool(form.values)
 
     if not auth_values:
         if transported_out_of_band:
@@ -192,49 +247,89 @@ async def classify_auth_request(request: Request) -> AuthRequestClassification:
     if transported_out_of_band:
         return AuthRequestClassification(AuthRequestForm.MALFORMED, None)
 
-    scheme, separator, remainder = auth_values[0].strip().partition(" ")
+    split = _split_scheme(auth_values[0])
+    if split is None:
+        # No `auth-scheme` production at all (empty value, or the value
+        # starts with whitespace / a non-token character).
+        return AuthRequestClassification(AuthRequestForm.MALFORMED, None)
+
+    scheme, remainder = split
     if scheme.lower() != "bearer":
         # e.g. `Basic ...`: treated as "no usable Bearer information".
         return AuthRequestClassification(AuthRequestForm.NO_CREDENTIALS, None)
 
-    token = remainder.strip() if separator else ""
-    # One or more spaces after the scheme are allowed (§2.2); an inner
-    # whitespace-separated second token is not, and means either a malformed
-    # credential or several credentials in one field — both are 400 (§2.6).
-    if not token or " " in token or "\t" in token:
+    if not remainder or remainder[0] != " ":
+        # `Bearer` alone, `Bearer\tTOKEN`, `Bearer \tTOKEN`: the separator
+        # must be 1*SP. HTAB is not accepted and is never replaced by a SP.
+        return AuthRequestClassification(AuthRequestForm.MALFORMED, None)
+
+    token = remainder.lstrip(" ")
+    if not token:
+        # `Bearer   ` — separators but no credential.
         return AuthRequestClassification(AuthRequestForm.MALFORMED, None)
     if _B64TOKEN.fullmatch(token) is None:
+        # Includes trailing whitespace after the token, inner whitespace,
+        # a second credential in the same field, and illegal characters.
         return AuthRequestClassification(AuthRequestForm.MALFORMED, None)
 
     return AuthRequestClassification(AuthRequestForm.BEARER, token)
 
 
-async def _form_access_token_values(request: Request) -> list[str]:
-    """Return the `access_token` fields carried by a urlencoded form body.
+def _split_scheme(value: str) -> tuple[str, str] | None:
+    """Split a field value into `(scheme, rest)` at the end of the scheme.
+
+    Returns `None` when the value does not start with a `token` (so there is
+    no `auth-scheme` to compare). The value is taken VERBATIM: no leading
+    whitespace is skipped and no trailing whitespace is removed, because
+    doing so would repair separators that M1 requires to be rejected.
+    """
+
+    if not value or value[0] not in _TOKEN_CHARS:
+        return None
+
+    index = 0
+    while index < len(value) and value[index] in _TOKEN_CHARS:
+        index += 1
+    return value[:index], value[index:]
+
+
+def _is_form_media_type(content_type: str) -> bool:
+    """True only for the exact accepted form media type (M3).
 
-    Returns an empty list when there is no body, a different content type, or
-    no such field — i.e. a request that merely has a body is not treated as
-    an authentication request.
+    The media type is parsed out of the field value (parameters such as
+    `charset` are dropped, surrounding whitespace and case are normalised)
+    and then compared for equality — never by prefix. `application/
+    x-www-form-urlencoded-evil` is a different media type and must not be
+    treated as a form body.
+    """
+
+    media_type = content_type.split(";", 1)[0].strip().lower()
+    return media_type == _FORM_MEDIA_TYPE
+
+
+async def _form_token_state(request: Request) -> _FormTokenState:
+    """Collect the `access_token` fields a urlencoded form body carries.
 
-    Raises `AuthRequestClassificationError` if the body cannot be decoded.
-    That shape is not defined by contract v4; it is surfaced as an internal
-    error (empty-body 500) rather than silently classified as a client error.
+    An absent body, a different media type, or a body without the parameter
+    all yield the empty state: a request that merely has a body is not
+    treated as an authentication request (D3).
+
+    A body that is urlencoded but cannot be decoded as UTF-8 yields
+    `decode_failed=True` (G1). `AuthRequestClassificationError` is reserved
+    for genuinely unexpected parser failures, which stay internal errors.
     """
 
-    content_type = request.headers.get("content-type", "")
-    if not content_type.lower().startswith(_FORM_CONTENT_TYPE_PREFIX):
-        return []
+    if not _is_form_media_type(request.headers.get("content-type", "")):
+        return _FormTokenState()
 
     raw = await request.body()
     if not raw:
-        return []
+        return _FormTokenState()
 
     try:
         text = raw.decode("utf-8")
-    except UnicodeDecodeError as exc:
-        raise AuthRequestClassificationError(
-            "urlencoded form body is not valid UTF-8"
-        ) from exc
+    except UnicodeDecodeError:
+        return _FormTokenState(decode_failed=True)
 
     try:
         parsed = urllib.parse.parse_qs(
@@ -245,4 +340,4 @@ async def _form_access_token_values(request: Request) -> list[str]:
             "urlencoded form body could not be parsed"
         ) from exc
 
-    return list(parsed.get(_ACCESS_TOKEN_PARAMETER, []))
+    return _FormTokenState(values=tuple(parsed.get(_ACCESS_TOKEN_PARAMETER, ())))
diff --git a/src/icpdf/api/handlers.py b/src/icpdf/api/handlers.py
index 8081c08..3dba0a8 100644
--- a/src/icpdf/api/handlers.py
+++ b/src/icpdf/api/handlers.py
@@ -87,16 +87,28 @@ Internal errors (NOT contract-defined — read this before touching it):
   Regression: `tests/integration/test_product_read_r2_followup.py::test_f7*`
   (asserted in both debug modes).
 
-  Known residual boundary, still open and NOT handled here: the contract
-  error bodies are assembled by `_contract_error_response` ->
-  `ErrorResponse` / `ErrorDetail` inside the `except` branches. If that
+  Contract-error construction failures (formerly a residual boundary; now
+  CLOSED by Owner decision G2). The contract error bodies are assembled by
+  `_contract_error_response` -> `ErrorResponse` / `ErrorDetail`. If that
   construction itself raised, the exception would surface while another is
-  being handled, so it is not caught by the sibling `except` clauses below
-  and would reach the framework's default path. It cannot fire today (all
-  `code`/`message`/challenge values are fixed literals; `correlation_id` is
-  a uuid4 produced in this module), but the empty-body guarantee does not
-  cover it. Reviewer classified this as non-blocking; it is recorded here
-  as a real gap rather than assumed safe.
+  being handled, so it would not be caught by the sibling `except` clauses
+  below and would reach the framework's default path. Two different
+  protections now cover both situations:
+    - 400 and 401 are constructed inside the main `try`, so a construction
+      failure falls through to `except Exception` and yields the
+      empty-body 500;
+    - 403(a) and 403(b) are constructed inside an `except` clause, where
+      that catch-all cannot help, so they go through
+      `_contract_error_or_internal`, which builds the response and falls
+      back to the empty-body 500 if construction raises.
+  The guarantee therefore holds uniformly: a failure to build ANY contract
+  error body — 400, 401 or 403 — ends up as the empty-body 500, and none of
+  them can leak a traceback or an exception message. It cannot fire today
+  (all `code`/`message`/challenge values are fixed literals;
+  `correlation_id` is a uuid4 produced in this module), but the empty-body
+  guarantee no longer depends on that being true. Regression:
+  `tests/integration/test_product_read_auth_contract.py::test_g2*`
+  (both 403 branches, in both debug modes).
 """
 
 from __future__ import annotations
@@ -257,6 +269,28 @@ def _contract_error_response(
     )
 
 
+def _contract_error_or_internal(**kwargs: object) -> Response:
+    """Build a contract error response, falling back to the empty-body 500.
+
+    Owner decision G2. Only needed by the 403(a) and 403(b) branches: they
+    run INSIDE an `except` block, where an exception raised while handling
+    another exception is not caught by the sibling `except` clauses and would
+    reach Starlette's error layer (a traceback body under `app.debug = True`).
+
+    The 400 and 401 branches do not need this wrapper: they run inside the
+    main `try`, so a construction failure there already lands in
+    `except Exception` below and yields the same empty-body 500.
+
+    With this wrapper, a failure to build ANY contract error body (400, 401,
+    403) ends up as an empty-body 500, and none of them can leak a traceback.
+    """
+
+    try:
+        return _contract_error_response(**kwargs)  # type: ignore[arg-type]
+    except Exception:
+        return _internal_error_response()
+
+
 def _internal_error_response() -> Response:
     """HTTP 500 with an empty body, for internal errors only.
 
@@ -477,7 +511,12 @@ async def read_product(document_id: str, request: Request) -> Response:
     except _ScopeInsufficientError:
         # 403(a): same body as 403(b), plus the fixed insufficient_scope
         # challenge (§2.3, CC-4 = B).
-        return _contract_error_response(
+        #
+        # Constructed through `_contract_error_or_internal`, not directly:
+        # this runs inside an `except` clause, so a construction failure here
+        # would not be caught by the sibling clauses and would reach
+        # Starlette's error layer (Owner decision G2).
+        return _contract_error_or_internal(
             status_code=403,
             code="FORBIDDEN",
             message=MESSAGE_FORBIDDEN,
@@ -491,7 +530,10 @@ async def read_product(document_id: str, request: Request) -> Response:
         # caller/scope situation): do not distinguish "does not exist" from
         # "no permission" — always 403, and no challenge header. This holds
         # in debug mode too.
-        return _contract_error_response(
+        #
+        # Same G2 wrapper as 403(a): construction happens inside an `except`
+        # clause, so it needs its own protection against leaking upward.
+        return _contract_error_or_internal(
             status_code=403,
             code="FORBIDDEN",
             message=MESSAGE_FORBIDDEN,
```

## 八、一个必须说清的取舍：`BearerTOKEN`

M1 的原始表述是「`"Bearer"`（无分隔符）是 malformed」。我实现后跑测试发现还有第二种「无分隔符」：

- `Bearer`（单独一个 scheme，后面什么都没有）→ `_split_scheme` 得到 `("Bearer", "")`，`remainder` 为空 → **400**。
- `Bearer<synthetic-test-token-0000000001>`（token 直接拼在 scheme 上）→ RFC 9110 语法里整段是一个 `token`，所以 scheme 是 `Bearer<synthetic-test-token-0000000001>`，**不是 Bearer** → 走「无可用 Bearer 信息」→ **401 MISSING_CREDENTIALS**，和 `Basic …` 同一条路。

后者不是「被修复」，而是根本没有 Bearer scheme 可以解析分隔符。我把它单独钉成
`test_m1_scheme_and_token_without_any_separator_is_401_not_400`，并在 `auth.py` docstring 里写明，免得以后被当成漏判。如果你要求它也必须是 400，那需要改的是「非 Bearer scheme」这条规则本身（会影响 `Basic …`），得你来定，我没擅自改。

## 九、仍未做 / 仍待决

- **未推送**：本阶段没有任何 `push` / `fetch`，远端仍是 `2a18577…`。
- **`TokenVerifier` 仍未实现**：Q10c（issuer）、Q10d（验签方式）仍 OPEN，`src/` 里依旧没有任何实现、没有 JWT/算法/密钥/JWKS/issuer 代码。
- **D-15 审计仍未实现**：失败原因不记录、不落库，`correlation_id` 只是响应字段。
- **内部错误的线格式仍未定**：空体 500 是停损措施，不是契约响应；G2 只是把「构造失败也落到这条停损」补上了。
- **`_plainify` 的深 payload CPU 成本**：仍在事件循环上（仓库调用已在线程池），契约未规定大小上限，需单独授权。
- **`" Bearer TOKEN"`（前导 OWS）判 400**：真实服务器可能先修剪 OWS；本模块逐字解析、不依赖这个修剪，已在 docstring 里写明为已知后果。
