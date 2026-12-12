第四阶段完成，本地提交 `f62ff7827f7e5cf14174afe8859905afe958cf6e`，**未推送**。回执如下。

## 〇、开工核对（全部通过）

```
branch                               = docs/p0-2-dc-decision-20261125
git rev-parse HEAD                   = f62ff7827f7e5cf14174afe8859905afe958cf6e
                                       要求 60c7551a9f237d6f71ca12bfbe6c8032b8ebfdb3（提交后 HEAD~1 = 60c7551）
git rev-parse origin/docs/p0-2-dc-…  = 2a18577…    ← 仍是 2a18577
git status --porcelain=v1            = 2 项未跟踪，已跟踪改动 0
基线 9 文件 pytest                    = 215 passed
```

三项一致，未触发停止条件。

## 一、HEAD / 状态 / 日志（提交后）

```
$ git rev-parse HEAD
f62ff7827f7e5cf14174afe8859905afe958cf6e

$ git rev-parse HEAD~1
60c7551a9f237d6f71ca12bfbe6c8032b8ebfdb3

$ git status --porcelain=v1
?? aq_product_read_review.patch
?? reviewer/p0_2_dc_decision_20261125/review_verdicts/iq01_independent_review/
已跟踪改动=0；未跟踪仍是原来那 2 项，未动

$ git log --oneline -3
f62ff78 fix(api): strip outer OWS of Authorization field value before Bearer parsing (RFC 9110 5.5); AC-5(i) adds invalid-char, inner second token, comma-separated credentials
60c7551 fix(api): strict Bearer SP-only separator (HTAB -> 400); exact form media type; non-UTF-8 urlencoded -> 400 (G1); guard 403(a)/(b) construction (G2); AC-5(i) coverage for 400 shapes
2db6ffb feat(api): RS-side auth framework per contract v4 (400/401/403 + WWW-Authenticate, abstract TokenVerifier, fail-closed empty 500 when unconfigured); no JWT verification, no new deps

origin/docs/p0-2-dc-decision-20261125 = 2a18577…   本地领先远端 3 个提交（2db6ffb、60c7551、f62ff78），本次未推送
```

## 二、`git show --stat HEAD`

```
f62ff78 fix(api): strip outer OWS of Authorization field value before Bearer parsing (RFC 9110 5.5); AC-5(i) adds invalid-char, inner second token, comma-separated credentials
 src/icpdf/api/auth.py                              |  59 +++++++----
 .../integration/test_product_read_auth_contract.py | 114 ++++++++++++++++++---
 2 files changed, 141 insertions(+), 32 deletions(-)
```

`git diff --numstat 60c7551..HEAD`：

```
41	18	src/icpdf/api/auth.py
100	14	tests/integration/test_product_read_auth_contract.py
```

`tests/` 侧删除行总数 = **14**，其中含独立单词 `assert` 的行 = **0**（第四节逐行清单）。

## 三、M1' 的传输层实测（本次要说明的那件事）

**问题**：Starlette / h11 在实际 HTTP 栈里是否已经去掉了字段值两端的 OWS？TestClient 下能否构造出这类请求？

**做法**：起真实 uvicorn，用**裸 socket** 发送带前导/尾随空白的 `Authorization` 头（绕开任何客户端归一化），让一个裸 ASGI app 把收到的值以十六进制原样吐回。两种解析器各跑一遍。本机装了 httptools 0.9.0，所以 uvicorn `http="auto"` 实际选的是 httptools，不是 h11。探针：`E:\tmp\f_probe_phase4\probe_ows3.py`。

```
### parser=httptools (auto would pick httptools here)
  leading-2sp   app_saw_hex=42656172657220616263            decoded=b'Bearer abc'
  leading-tab   app_saw_hex=42656172657220616263            decoded=b'Bearer abc'
  trailing-1sp  app_saw_hex=4265617265722061626320          decoded=b'Bearer abc '
  trailing-tab  app_saw_hex=4265617265722061626309          decoded=b'Bearer abc\t'
  inner-tab     app_saw_hex=42656172657209616263            decoded=b'Bearer\tabc'
### parser=h11 (auto would pick httptools here)
  leading-2sp   app_saw_hex=42656172657220616263            decoded=b'Bearer abc'
  leading-tab   app_saw_hex=42656172657220616263            decoded=b'Bearer abc'
  trailing-1sp  app_saw_hex=42656172657220616263            decoded=b'Bearer abc'
  trailing-tab  app_saw_hex=42656172657220616263            decoded=b'Bearer abc'
  inner-tab     app_saw_hex=42656172657209616263            decoded=b'Bearer\tabc'
```

结论，逐条：

1. **冒号后的前导 OWS：两个解析器都吃掉了**。raw `Authorization:  Bearer abc` 与 `Authorization:` + TAB + `Bearer abc`，到应用都是 `Bearer abc`。这在语法层面就成立：RFC 9110 的 `header-field = field-name ":" OWS field-value OWS`，冒号后那串空白不属于字段值，解析器当分隔符消耗掉了。所以 `" Bearer TOKEN"` 在真实栈里根本到不了我们的函数。
2. **尾随 OWS：两个解析器不一致**。httptools（llhttp）把 `Bearer abc `、`Bearer abc` + TAB **原样**交给应用；h11 0.16 两端都去掉。我另外直接对了 h11 的 `header_field` 正则：`(field_name):[ \t]*(field_value)[ \t]*`，`field_value` 分组在尾随 `[ \t]*` 之外，对 `b"Authorization: Bearer abc "` 匹配出的 `field_value` 就是 `b"Bearer abc"`。与实测一致。
3. 所以**不能依赖传输层**：同一份代码在 `http="auto"`（httptools）下会收到尾随空白，在 `http="h11"` 下不会。M1' 由我们自己 `strip(" \t")`，两种栈行为就对齐了。
4. **Starlette 本身不动头值**：它把 ASGI `scope["headers"]` 原样包成 `Headers`，没有 strip 逻辑。
5. **TestClient 能构造出这类请求**：它走 httpx 的 ASGI transport，**完全没有 HTTP 解析器**，头部值字符串直接进 `scope["headers"]`。实测 `" Bearer abc"`、`"Bearer abc "`、`"Bearer abc" + TAB`、`"Bearer" + TAB + "abc"` 四种都原样到达应用（`probe_ows.py` part B）。所以测试能造出前导/尾随 OWS，而且 TestClient 比真实栈更严格——这正是 `test_m1_outer_ows_*` 有意义的原因。

一个必须点明的后果：真实栈已在冒号后吃掉前导 OWS，所以**生产环境里 `" Bearer TOKEN"` 与 `Bearer TOKEN` 无法区分**；我们 strip 的是"万一到了应用层"的那一份。这不改变任何契约行为，只是把两种栈对齐。

## 四、测试文件中**所有** `-` 行（共 14 行，其中 assert 0 行）

```
$ git diff -U0 60c7551..HEAD -- tests/ | grep -E "^-[^-]"
-# M1: the Bearer separator is 1*SP, parsed verbatim (RFC 6750 §2.1)
-# SP only. HTAB is not a separator there, and it is never repaired into one.
-# Every value below is sent exactly as written — nothing upstream strips or
-# normalises it in this test transport (verified against the real ASGI
-# transport, so these cases exercise the classifier, not httpx).
-        f"Bearer {TEST_TOKEN}\t",
-        f"Bearer {TEST_TOKEN} ",
-        f" Bearer {TEST_TOKEN}",
-        "trailing-htab",
-        "trailing-sp",
-        "leading-ows",
-# M2: AC-5(i) covers every 400 shape, not just the ones sampled before
-    """One sender per 400 shape: `send(client, document_id) -> response`."""
-def test_m2_every_400_shape_is_identical_regardless_of_resource_existence(
```

逐行归类：

| # | 行 | 归类 |
|---|---|---|
| 1–5 | `# M1: the Bearer separator is 1*SP, parsed verbatim…` 起 5 行注释 | **注释**，非断言。旧注释写"没有任何上游会 strip 两端空白"，M1' 之后这句已不成立，必须改写 |
| 6 | `f"Bearer {TEST_TOKEN}" + TAB` 那一行参数 | **第 2 节允许**：外层 OWS 参数移出 400 列表 |
| 7 | `f"Bearer {TEST_TOKEN} "` | 同上 |
| 8 | `f" Bearer {TEST_TOKEN}"` | 同上 |
| 9 | `"trailing-htab"` | 同上（对应 #6 的 id） |
| 10 | `"trailing-sp"` | 同上（对应 #7 的 id） |
| 11 | `"leading-ows"` | 同上（对应 #8 的 id） |
| 12 | `# M2: AC-5(i) covers every 400 shape…` | **第 1 节 M2' 明确要求**：不再写 "every 400 shape" |
| 13 | `_request_shape_400_cases` 的 docstring（`One sender per 400 shape…`） | 同上 |
| 14 | `def test_m2_every_400_shape_is_identical_regardless_of_resource_existence(` | **第 1 节 M2' 明确允许**改名 → `test_m2_covered_400_shapes_…` |

**第 2 节批准的两件事只占 #6–#11 六行**（三组参数 + 三个 id）。内部 HTAB 那两组参数（`htab-separator`、`sp-then-htab`）**仍在** 400 参数列表里，其断言一字未动。#1–#5、#12–#13 是注释/文档订正，#14 是 M2' 授权改名。**没有任何断言被修改。**

一个遗留的观感问题，请示：`test_m1_non_sp_separator_or_trailing_whitespace_is_400` 这名字后半截已不准确（trailing-whitespace 的用例移到了 `test_m1_outer_ows_is_removed_before_parsing`），它现在只剩内部 HTAB 两组参数。第 2 节没授权改名，所以我**没改**，只在此标出；要改说一声。

## 五、`src/` 的完整 diff

```diff
diff --git a/src/icpdf/api/auth.py b/src/icpdf/api/auth.py
index c5d6a08..562850e 100644
--- a/src/icpdf/api/auth.py
+++ b/src/icpdf/api/auth.py
@@ -195,12 +195,35 @@ async def classify_auth_request(request: Request) -> AuthRequestClassification:
     mere presence is NOT an error (D3).
 
     Bearer separator (M1, RFC 6750 §2.1: `"Bearer" 1*SP b64token`):
-    the field value is parsed VERBATIM — nothing is stripped, at either end,
-    before or after the split. `"Bearer"` (no separator) is malformed; the
-    separator may only be one or more SP (0x20); HTAB or any other
-    whitespace there, or trailing whitespace after the token, is malformed.
-    Whitespace is never removed to repair a broken separator: doing so would
-    turn `Bearer\tTOKEN` or `Bearer TOKEN\t` into a well-formed credential.
+    see the two paragraphs below — outer OWS is removed first, and what is
+    left is checked verbatim.
+
+    Outer OWS (M1', RFC 9110 §5.5 `OWS`, RFC 9112 §5.1): SP and HTAB at the
+    TWO ENDS of the Authorization field value are not part of the field
+    value, so they are removed before anything else is parsed
+    (`value.strip(" \t")`). Everything after that removal is checked
+    VERBATIM — the separator is never repaired:
+      - `" Bearer TOKEN"`, `"Bearer TOKEN "` and `"Bearer TOKEN\t"` are normal
+        Bearer credentials; only outer OWS was removed;
+      - `"Bearer"` alone (scheme, no separator, no credential) is malformed;
+      - the separator must be 1*SP (0x20) and nothing else, so
+        `"Bearer\tTOKEN"` and `"Bearer \tTOKEN"` are malformed (400). HTAB is
+        not a separator there and is never replaced by SP;
+      - whitespace INSIDE the value stays significant: `"Bearer TOKEN x"`
+        (a second token) and `"Bearer TOKEN, Bearer TOKEN"` (several
+        credentials in one field) are malformed (400).
+
+    Why the outer strip is ours to do, measured rather than assumed: the OWS
+    immediately after the colon is consumed by the HTTP parser, and both
+    parsers tried here drop it (uvicorn + httptools 0.9 / llhttp, and uvicorn
+    + h11 0.16). They DISAGREE on the trailing end — httptools delivers
+    `"Bearer TOKEN "` and `"Bearer TOKEN\t"` to the application unchanged,
+    h11 strips them. The transport therefore cannot be relied on to satisfy
+    §5.5, and Starlette copies the ASGI headers without touching the value.
+    `TestClient` uses httpx's ASGI transport with no HTTP parser at all, so a
+    test can send either leading or trailing OWS and it reaches this function
+    verbatim; the `test_m1_outer_ows_*` cases and the phase-4 probe rely on
+    exactly that.
 
     One consequence worth stating, because it is a 401 and not a 400:
     `"BearerTOKEN"` (no separator and no space anywhere) is a single
@@ -208,12 +231,6 @@ async def classify_auth_request(request: Request) -> AuthRequestClassification:
     not Bearer — so it takes the non-Bearer path below (401
     `MISSING_CREDENTIALS`), the same as `Basic ...`. It is not "repaired";
     there is simply no Bearer scheme to parse a separator for.
-
-    Consequence, stated so it is not a surprise: a leading OWS before the
-    scheme name is also not stripped, so `" Bearer TOKEN"` is malformed
-    rather than accepted. Real HTTP servers are free to trim OWS around a
-    field value before a framework sees it; this module simply does not rely
-    on that trimming in either direction.
     """
 
     auth_values = list(request.headers.getlist("authorization"))
@@ -247,10 +264,14 @@ async def classify_auth_request(request: Request) -> AuthRequestClassification:
     if transported_out_of_band:
         return AuthRequestClassification(AuthRequestForm.MALFORMED, None)
 
-    split = _split_scheme(auth_values[0])
+    # §5.5: OWS at the two ends of a field value is not part of the value,
+    # so it is gone before any parsing (M1'). Only SP and HTAB, only at the
+    # ends — nothing inside the value is touched here, which is why
+    # `Bearer\tTOKEN` still fails below.
+    split = _split_scheme(auth_values[0].strip(" \t"))
     if split is None:
-        # No `auth-scheme` production at all (empty value, or the value
-        # starts with whitespace / a non-token character).
+        # No `auth-scheme` production at all: the value is empty once outer
+        # OWS is removed, or its first character is not a `tchar`.
         return AuthRequestClassification(AuthRequestForm.MALFORMED, None)
 
     scheme, remainder = split
@@ -279,9 +300,11 @@ def _split_scheme(value: str) -> tuple[str, str] | None:
     """Split a field value into `(scheme, rest)` at the end of the scheme.
 
     Returns `None` when the value does not start with a `token` (so there is
-    no `auth-scheme` to compare). The value is taken VERBATIM: no leading
-    whitespace is skipped and no trailing whitespace is removed, because
-    doing so would repair separators that M1 requires to be rejected.
+    no `auth-scheme` to compare). The input is already outer-OWS-free: the
+    caller removes leading and trailing SP / HTAB first (§5.5, M1'). Nothing
+    beyond that is trimmed here — no whitespace inside the value is skipped
+    or removed, because doing so would repair separators that M1 requires to
+    be rejected.
     """
 
     if not value or value[0] not in _TOKEN_CHARS:
```

## 六、测试侧 diff（供定位）

```diff
diff --git a/tests/integration/test_product_read_auth_contract.py b/tests/integration/test_product_read_auth_contract.py
index 684fb4f..212279a 100644
--- a/tests/integration/test_product_read_auth_contract.py
+++ b/tests/integration/test_product_read_auth_contract.py
@@ -896,14 +896,20 @@ def test_authenticated_and_scoped_request_still_returns_the_contract_200() -> No
 
 
 # --------------------------------------------------------------------------
-# M1: the Bearer separator is 1*SP, parsed verbatim (RFC 6750 §2.1)
+# M1 / M1': outer OWS is removed first; the separator itself must be 1*SP
 # --------------------------------------------------------------------------
 #
 # RFC 6750 §2.1 is `credentials = "Bearer" 1*SP b64token`: the separator is
-# SP only. HTAB is not a separator there, and it is never repaired into one.
-# Every value below is sent exactly as written — nothing upstream strips or
-# normalises it in this test transport (verified against the real ASGI
-# transport, so these cases exercise the classifier, not httpx).
+# SP only. RFC 9110 §5.5 puts SP/HTAB at the two ends of a field value
+# OUTSIDE the field value, so those are removed before parsing (M1'); what is
+# left is then read verbatim, and a HTAB separator is never repaired into a
+# SP one.
+#
+# The values below reach the app exactly as written: `TestClient` goes through
+# httpx's ASGI transport, which has no HTTP parser. Measured on real uvicorn,
+# the parsers disagree at the trailing end (httptools keeps trailing OWS, h11
+# strips it), so the test double is the stricter of the three and the
+# classifier has to do the §5.5 removal itself.
 
 
 @pytest.mark.parametrize(
@@ -911,16 +917,10 @@ def test_authenticated_and_scoped_request_still_returns_the_contract_200() -> No
     [
         f"Bearer\t{TEST_TOKEN}",
         f"Bearer \t{TEST_TOKEN}",
-        f"Bearer {TEST_TOKEN}\t",
-        f"Bearer {TEST_TOKEN} ",
-        f" Bearer {TEST_TOKEN}",
     ],
     ids=[
         "htab-separator",
         "sp-then-htab",
-        "trailing-htab",
-        "trailing-sp",
-        "leading-ows",
     ],
 )
 def test_m1_non_sp_separator_or_trailing_whitespace_is_400(
@@ -941,6 +941,46 @@ def test_m1_non_sp_separator_or_trailing_whitespace_is_400(
     assert repo.call_count == 0
 
 
+@pytest.mark.parametrize(
+    "raw_authorization",
+    [
+        f" Bearer {TEST_TOKEN}",
+        f"Bearer {TEST_TOKEN} ",
+        f"Bearer {TEST_TOKEN}\t",
+        f"\tBearer {TEST_TOKEN}",
+        f"  Bearer {TEST_TOKEN}  ",
+    ],
+    ids=[
+        "leading-sp",
+        "trailing-sp",
+        "trailing-htab",
+        "leading-htab",
+        "both-ends",
+    ],
+)
+def test_m1_outer_ows_is_removed_before_parsing(raw_authorization: str) -> None:
+    """M1': SP / HTAB at the two ends of the field value are not part of it.
+
+    RFC 9110 §5.5 defines OWS around a field value; RFC 9112 §5.1 is why it
+    may be present. Removing it must leave the credential untouched — so
+    these authenticate normally (200, repository reached), and the only thing
+    that changed is the OWS. Note that this is *not* a repair of the
+    separator: the `Bearer\tTOKEN` cases above stay 400.
+    """
+
+    client, repo = _scoped_client()
+
+    response = client.get(
+        f"/product/read/{PRESENT_DOC_ID}", headers={"Authorization": raw_authorization}
+    )
+
+    assert response.status_code == 200, (
+        f"Authorization={raw_authorization!r} carries outer OWS only and must "
+        f"authenticate; got {response.status_code}"
+    )
+    assert repo.call_count == 1
+
+
 def test_m1_scheme_and_token_without_any_separator_is_401_not_400() -> None:
     """`BearerTOKEN` has no separator to repair — but it is not `Bearer`.
 
@@ -992,7 +1032,7 @@ def test_m1_non_bearer_scheme_stays_401_even_with_htab_separator() -> None:
 
 
 # --------------------------------------------------------------------------
-# M2: AC-5(i) covers every 400 shape, not just the ones sampled before
+# M2 / M2': AC-5(i) over the 400 shapes covered here (a named list, not "all")
 # --------------------------------------------------------------------------
 #
 # AC-5(i): the response must not vary with whether the target resource
@@ -1000,10 +1040,25 @@ def test_m1_non_bearer_scheme_stays_401_even_with_htab_separator() -> None:
 # Each shape below is sent twice — once for an existing document id, once
 # for an absent one — and the two surfaces must be identical except for
 # `correlation_id`.
+#
+# This is NOT a claim of covering every 400 the contract can produce. The
+# shapes enumerated here are:
+#   1. htab-separator             Bearer + HTAB instead of SP
+#   2. bearer-without-token       `Bearer` + separators, no credential
+#   3. duplicate-authorization    two Authorization fields
+#   4. invalid-character          `$` inside the credential
+#   5. inner-second-token         a second token after the credential
+#   6. comma-separated-credentials  several credentials inside ONE field
+#   7. header-plus-query          Authorization + `access_token` query
+#   8. query-only                 `access_token` query only
+#   9. repeated-query             two `access_token` query parameters
+#  10. form-only                  urlencoded `access_token` body only
+#  11. header-plus-form           Authorization + urlencoded body
+#  12. undecodable-form           urlencoded body that is not UTF-8 (G1)
 
 
 def _request_shape_400_cases() -> list[tuple[str, Any]]:
-    """One sender per 400 shape: `send(client, document_id) -> response`."""
+    """One sender per covered 400 shape: `send(client, document_id)`."""
 
     def _htab_separator(client: TestClient, document_id: str) -> Any:
         return client.get(
@@ -1022,6 +1077,32 @@ def _request_shape_400_cases() -> list[tuple[str, Any]]:
             headers=repeated_authorization_headers(TEST_TOKEN, OTHER_TEST_TOKEN),
         )
 
+    def _invalid_character(client: TestClient, document_id: str) -> Any:
+        # `$` is a token character but not a b64token character (RFC 6750
+        # §2.1: ALPHA / DIGIT / "-" / "." / "_" / "~" / "+" / "/" / "=").
+        return client.get(
+            f"/product/read/{document_id}",
+            headers={"Authorization": f"Bearer {TEST_TOKEN}$c"},
+        )
+
+    def _inner_second_token(client: TestClient, document_id: str) -> Any:
+        return client.get(
+            f"/product/read/{document_id}",
+            headers={"Authorization": f"Bearer {TEST_TOKEN} b"},
+        )
+
+    def _comma_separated_credentials(
+        client: TestClient, document_id: str
+    ) -> Any:
+        # Several credentials inside ONE field value — a different shape from
+        # two Authorization fields, and it must reach the same 400.
+        return client.get(
+            f"/product/read/{document_id}",
+            headers={
+                "Authorization": f"Bearer {TEST_TOKEN}, Bearer {OTHER_TEST_TOKEN}"
+            },
+        )
+
     def _header_plus_query(client: TestClient, document_id: str) -> Any:
         return client.get(
             f"/product/read/{document_id}?access_token={OTHER_TEST_TOKEN}",
@@ -1067,6 +1148,9 @@ def _request_shape_400_cases() -> list[tuple[str, Any]]:
         ("htab-separator", _htab_separator),
         ("bearer-without-token", _bearer_without_token),
         ("duplicate-authorization", _duplicate_authorization),
+        ("invalid-character", _invalid_character),
+        ("inner-second-token", _inner_second_token),
+        ("comma-separated-credentials", _comma_separated_credentials),
         ("header-plus-query", _header_plus_query),
         ("query-only", _query_only),
         ("repeated-query", _repeated_query),
@@ -1083,9 +1167,11 @@ def _request_shape_400_cases() -> list[tuple[str, Any]]:
     ids=[shape for shape, _ in _request_shape_400_cases()],
 )
 @DEBUG_MODES
-def test_m2_every_400_shape_is_identical_regardless_of_resource_existence(
+def test_m2_covered_400_shapes_are_identical_regardless_of_resource_existence(
     shape: str, send: Any, debug: bool
 ) -> None:
+    """Each of the 12 shapes listed above, for present and absent resources."""
+
     client, repo = _client(verifier=SyntheticFixedTokenVerifier(), debug=debug)
 
     present = _surface(send(client, PRESENT_DOC_ID))
```

## 七、pytest 汇总

9 个 product_read 文件，`-v --tb=short`：

```
-- Docs: https://docs.pytest.org/en/stable/how-to/capture-warnings.html
======================= 223 passed, 9 warnings in 5.15s =======================
```

计数 **215 → 223 passed**（净 +8）。算式：契约文件 120 → 128 = **−3**（移出的三组外层 OWS 参数）+ **+5**（新 `test_m1_outer_ows_is_removed_before_parsing` 的 5 组参数）+ **+6**（新增 3 种 M2 形态 × debug 双模式）；其余 8 个文件不变。

全仓库：`1 failed, 1143 passed, 2 xfailed`。失败项仍是无关的 `tests/unit/test_assembly.py::test_a1_10_pipeline_py_is_byte_identical_to_the_authorised_snapshot`；`git diff --stat 2a18577 -- src/icpdf/pipeline.py` 为空。未修。

## 八、产物 SHA-256

| 文件 | 大小 | sha256 |
|---|---|---|
| `E:\tmp\f_phase4\git_diff_60c7551_HEAD.diff`（`git diff --output=`，UTF-8 / LF-only） | 13707 B / 278 行 | `90940973622df1fde5f86d12eb018a55370c2391d713dd6752edc056fd824f82` |
| `E:\tmp\f_phase4\pytest_output.txt`（`-v --tb=short` 全量） | 32561 B / 251 行 | `10ba9fd9e22341e1e931cad6c6f302dc91e9cad5613afaf35bf720072b350e67` |

回执自身无法自引用哈希；它落盘后再算，见交付说明中给出的值。

## 九、本轮未做

未推送、未 fetch、未改 `pyproject.toml`、未加依赖、未写 JWT/算法/密钥/JWKS/issuer 代码、未做审计/存储/部署、未用 `git add -A`/`git add .`、未动那 2 个未跟踪项。
`TokenVerifier` 仍无实现（Q10c/Q10d OPEN）；D-15 审计仍未实现；内部错误的线格式仍未定。
