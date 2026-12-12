第五阶段完成：补测已提交、icpdf-extractor 已推送（Codeup）。

## 一、开工核对（§1，全部通过）

```
$ git rev-parse --abbrev-ref HEAD
docs/p0-2-dc-decision-20261125

$ git rev-parse HEAD
1672491434e2a581a1ca8889a46f8ac910ea8c04        ← 与要求一致

$ git fetch origin docs/p0-2-dc-decision-20261125
fetch_exit = 0
From https://codeup.aliyun.com/5f0af04d5fd102f22f6b747c/icpdf-extractor
 * branch            docs/p0-2-dc-decision-20261125 -> FETCH_HEAD

$ git rev-parse origin/docs/p0-2-dc-decision-20261125
2a18577a3dd2861a8baa77834008403e8cf2fed6        ← 仍是 2a18577

$ git status --porcelain=v1
?? aq_product_read_review.patch
?? reviewer/p0_2_dc_decision_20261125/review_verdicts/iq01_independent_review/
（已跟踪改动=0，未跟踪=2）

基线 9 文件 pytest = 223 passed
```

## 二、补测内容

`_request_shape_400_cases()` 新增两种形态，字面值直接沿用 AC-9 表里已有的对应项，保持完全一致：

| id | Authorization 字段值 | AC-9 表中的来源 |
|---|---|---|
| `bare-bearer` | `"Bearer"`（6 个字符，后面什么都没有） | `["Bearer", …]`，AC-9 id = `no-token` |
| `bearer-single-sp` | `"Bearer "`（Bearer + 一个 SP 0x20，之后什么都没有） | 同一参数表的第二项，AC-9 id = `one-space` |

两者都放在形态清单的第 1、2 位，并且都走 M2 既有的配对矩阵：每种形态对 `PRESENT_DOC_ID` 与 `ABSENT_DOC_ID` 各请求一次，断言两个 `_surface()`（状态码 + 除 `correlation_id` 外的 body + `WWW-Authenticate`）完全相同、状态码 400、body 为 `INVALID_REQUEST` / `MESSAGE_INVALID_REQUEST`、challenge 为 `CHALLENGE_INVALID_REQUEST`、`repo.call_count == 0`，debug 开与关各一遍。

第二种在外层 OWS 去除后与第一种字面等价，因此**必然**走同一条“无令牌”分支 —— 这个“两种输入、同一结果”正是被测内容，没有为它加任何特殊处理（代码里两张 sender 各自独立、互不引用）。

清单已从 12 种更新为 14 种，并在注释里补了一段说明这两条是 reviewer 点名的原始输入、去 OWS 后等价、同走“无 token”分支。测试 docstring 的 “12 shapes” 改为 “14 shapes”。

## 三、补测自检（§3，全部通过）

删除行只出现在形态清单注释（12 行，因插入两条而整体重编号）与测试 docstring（1 行，“12”→“14”），**含 assert 的删除行 = 0**：

```
$ git diff -U0 1672491..HEAD | grep -E "^-[^-]" | grep -cE "(^|[^a-zA-Z_])assert([^a-zA-Z_]|$)"
0
```

9 个 product_read 文件：

```
-- Docs: https://docs.pytest.org/en/stable/how-to/capture-warnings.html
======================= 227 passed, 9 warnings in 4.85s =======================
```

新增 4 个节点（2 形态 × debug 两模式），全部 PASSED：

```
tests/integration/test_product_read_auth_contract.py::test_m2_covered_400_shapes_are_identical_regardless_of_resource_existence[debug-off-bare-bearer] PASSED [ 40%]
tests/integration/test_product_read_auth_contract.py::test_m2_covered_400_shapes_are_identical_regardless_of_resource_existence[debug-off-bearer-single-sp] PASSED [ 41%]
tests/integration/test_product_read_auth_contract.py::test_m2_covered_400_shapes_are_identical_regardless_of_resource_existence[debug-on-bare-bearer] PASSED [ 47%]
tests/integration/test_product_read_auth_contract.py::test_m2_covered_400_shapes_are_identical_regardless_of_resource_existence[debug-on-bearer-single-sp] PASSED [ 47%]
```

M2 分组节点数 12×2=24 → **14×2=28**；总数 223 → **227**（恰好 +4）。

附带全仓库回归（不在 §3 门槛内，但推送前做了）：

```
FAILED tests/unit/test_assembly.py::test_a1_10_pipeline_py_is_byte_identical_to_the_authorised_snapshot
1 failed, 1147 passed, 2 xfailed, 9 warnings in 186.54s (0:03:06)
```

唯一失败仍是那个与本任务无关的 `test_assembly.py::test_a1_10_pipeline_py_is_byte_identical_to_the_authorised_snapshot`（`pipeline.py` 自 `2a18577` 起零改动），从第二阶段起一直是这一项，我没有修它。

## 四、`git show --stat HEAD`

```
818bcad test(api): AC-5(i) pairs bare Bearer and Bearer-plus-single-SP (no assertion change)
 .../integration/test_product_read_auth_contract.py | 48 ++++++++++++++++------
 1 file changed, 35 insertions(+), 13 deletions(-)
```

补测提交之前的 HEAD 与父提交：

```
HEAD   = 818bcadfbf056337df2c2c598c24ac6689415c46
HEAD~1 = 1672491434e2a581a1ca8889a46f8ac910ea8c04
```

## 五、完整的补测 diff

```diff
diff --git a/tests/integration/test_product_read_auth_contract.py b/tests/integration/test_product_read_auth_contract.py
index d55aace..8e51698 100644
--- a/tests/integration/test_product_read_auth_contract.py
+++ b/tests/integration/test_product_read_auth_contract.py
@@ -1043,23 +1043,43 @@ def test_m1_non_bearer_scheme_stays_401_even_with_htab_separator() -> None:
 #
 # This is NOT a claim of covering every 400 the contract can produce. The
 # shapes enumerated here are:
-#   1. htab-separator             Bearer + HTAB instead of SP
-#   2. bearer-without-token       `Bearer` + separators, no credential
-#   3. duplicate-authorization    two Authorization fields
-#   4. invalid-character          `$` inside the credential
-#   5. inner-second-token         a second token after the credential
-#   6. comma-separated-credentials  several credentials inside ONE field
-#   7. header-plus-query          Authorization + `access_token` query
-#   8. query-only                 `access_token` query only
-#   9. repeated-query             two `access_token` query parameters
-#  10. form-only                  urlencoded `access_token` body only
-#  11. header-plus-form           Authorization + urlencoded body
-#  12. undecodable-form           urlencoded body that is not UTF-8 (G1)
+#   1. bare-bearer                `Bearer` alone: no separator, no credential
+#   2. bearer-single-sp           `Bearer` + exactly one SP, no credential
+#   3. htab-separator             Bearer + HTAB instead of SP
+#   4. bearer-without-token       `Bearer` + two or more SP, no credential
+#   5. duplicate-authorization    two Authorization fields
+#   6. invalid-character          `$` inside the credential
+#   7. inner-second-token         a second token after the credential
+#   8. comma-separated-credentials  several credentials inside ONE field
+#   9. header-plus-query          Authorization + `access_token` query
+#  10. query-only                 `access_token` query only
+#  11. repeated-query             two `access_token` query parameters
+#  12. form-only                  urlencoded `access_token` body only
+#  13. header-plus-form           Authorization + urlencoded body
+#  14. undecodable-form           urlencoded body that is not UTF-8 (G1)
+#
+# Shapes 1 and 2 are the raw inputs the reviewer named: they differ in the
+# literal only, and BOTH end up with no credential at all. After the outer
+# OWS removal (M1') shape 2 is indistinguishable from shape 1, so they take
+# the same "no token" branch — that identical outcome is part of what is
+# being pinned here, not a special case.
 
 
 def _request_shape_400_cases() -> list[tuple[str, Any]]:
     """One sender per covered 400 shape: `send(client, document_id)`."""
 
+    def _bare_bearer(client: TestClient, document_id: str) -> Any:
+        # Literal copied verbatim from the AC-9 table (`no-token`).
+        return client.get(
+            f"/product/read/{document_id}", headers={"Authorization": "Bearer"}
+        )
+
+    def _bearer_single_sp(client: TestClient, document_id: str) -> Any:
+        # Literal copied verbatim from the AC-9 table (`one-space`).
+        return client.get(
+            f"/product/read/{document_id}", headers={"Authorization": "Bearer "}
+        )
+
     def _htab_separator(client: TestClient, document_id: str) -> Any:
         return client.get(
             f"/product/read/{document_id}",
@@ -1145,6 +1165,8 @@ def _request_shape_400_cases() -> list[tuple[str, Any]]:
         )
 
     cases = [
+        ("bare-bearer", _bare_bearer),
+        ("bearer-single-sp", _bearer_single_sp),
         ("htab-separator", _htab_separator),
         ("bearer-without-token", _bearer_without_token),
         ("duplicate-authorization", _duplicate_authorization),
@@ -1170,7 +1192,7 @@ def _request_shape_400_cases() -> list[tuple[str, Any]]:
 def test_m2_covered_400_shapes_are_identical_regardless_of_resource_existence(
     shape: str, send: Any, debug: bool
 ) -> None:
-    """Each of the 12 shapes listed above, for present and absent resources."""
+    """Each of the 14 shapes listed above, for present and absent resources."""
 
     client, repo = _client(verifier=SyntheticFixedTokenVerifier(), debug=debug)
```

## 六、推送前核对（§4.1）与推送结果

```
$ git fetch origin docs/p0-2-dc-decision-20261125
fetch_exit = 0
$ git rev-parse origin/docs/p0-2-dc-decision-20261125
2a18577a3dd2861a8baa77834008403e8cf2fed6        ← 仍是 2a18577

$ git merge-base --is-ancestor origin/docs/p0-2-dc-decision-20261125 HEAD
ancestor_exit = 0        ← 远端是 HEAD 的祖先，可快进

$ git log --oneline 2a18577..HEAD
818bcad test(api): AC-5(i) pairs bare Bearer and Bearer-plus-single-SP (no assertion change)
1672491 test(api): rename m1 HTAB test after outer-OWS cases moved out (no assertion change)
f62ff78 fix(api): strip outer OWS of Authorization field value before Bearer parsing (RFC 9110 5.5); AC-5(i) adds invalid-char, inner second token, comma-separated credentials
60c7551 fix(api): strict Bearer SP-only separator (HTAB -> 400); exact form media type; non-UTF-8 urlencoded -> 400 (G1); guard 403(a)/(b) construction (G2); AC-5(i) coverage for 400 shapes
2db6ffb feat(api): RS-side auth framework per contract v4 (400/401/403 + WWW-Authenticate, abstract TokenVerifier, fail-closed empty 500 when unconfigured); no JWT verification, no new deps
$ git rev-list --count 2a18577..HEAD
5
```

上面那块是 `git log --oneline` 的原样输出（新→旧）。5 条正好是要求的那 5 个提交；按时间正序即 `2db6ffb`、`60c7551`、`f62ff78`、`1672491`、`818bcad`，与要求一致。

推送（不加 `-f` / `--force-with-lease` / `--tags`，只推这一个分支）：

```
$ git push origin docs/p0-2-dc-decision-20261125
To https://codeup.aliyun.com/5f0af04d5fd102f22f6b747c/icpdf-extractor.git
   2a18577..818bcad  docs/p0-2-dc-decision-20261125 -> docs/p0-2-dc-decision-20261125
push_exit = 0
```

stderr 里有一行 `git-credential-manager.exe: No such file or directory` —— 是推送**成功后** git 试图把凭据交给 credential manager 存盘时找不到该二进制，对结果无影响（下面 ls-remote 可证）。

```
$ git ls-remote origin docs/p0-2-dc-decision-20261125
818bcadfbf056337df2c2c598c24ac6689415c46	refs/heads/docs/p0-2-dc-decision-20261125
lsremote_exit = 0

$ git rev-parse origin/docs/p0-2-dc-decision-20261125
818bcadfbf056337df2c2c598c24ac6689415c46        ← 与本地 HEAD 一致

$ git status --porcelain=v1
?? aq_product_read_review.patch
?? reviewer/p0_2_dc_decision_20261125/review_verdicts/iq01_independent_review/
未跟踪数 = 2，已跟踪改动数 = 0
```

## 七、产物 SHA-256

| 文件 | 大小 | sha256 |
|---|---|---|
| `E:\tmp\f_phase5\git_diff_1672491_HEAD.diff`（`git diff --output=`，UTF-8 / LF-only） | 4251 B / 78 行 | `3fa597cc5bac59434786658fc84af5d94f7087b60e26e53a6683ca19de22e149` |
| `E:\tmp\f_phase5\pytest_output.txt`（`-o addopts= -v --tb=short` 全量） | 33187 B / 255 行 | `819c4d6cc5e2a36616d1985310f9576957cebae0e18afa070526da51ebb0148b` |
| `E:\tmp\f_phase5\AGENT_F_PHASE5_RECEIPT.md`（本文件） | — | 见交付说明 |

## 八、Codeup compare 链接

`https://codeup.aliyun.com/5f0af04d5fd102f22f6b747c/icpdf-extractor/compare/2a18577...818bcadfbf056337df2c2c598c24ac6689415c46`

区间即本次推送的 5 个提交。

## 九、边界确认

- 未改 `pyproject.toml`、未加依赖、未写 JWT/算法/密钥/JWKS/issuer 代码、未做审计/存储/部署。
- 未改写历史、未用 force 类参数、未用 `git add -A` / `git add .`、未动那 2 个未跟踪项。
- 未操作 review 仓库（本轮没有任何 review 仓库的读写）。
- 改动只落在 `tests/integration/test_product_read_auth_contract.py`，`src/` 零改动。
