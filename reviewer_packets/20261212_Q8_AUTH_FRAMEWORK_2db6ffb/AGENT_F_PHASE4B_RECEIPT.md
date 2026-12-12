小修完成，本地提交 `1672491434e2a581a1ca8889a46f8ac910ea8c04`，未推送。

## 〇、开工核对（全部通过）

```
branch                               = docs/p0-2-dc-decision-20261125
git rev-parse HEAD                   = f62ff7827f7e5cf14174afe8859905afe958cf6e   ← 与要求一致
git rev-parse origin/docs/p0-2-dc-…  = 2a18577…                                    ← 仍是 2a18577
git status --porcelain=v1            = 2 项未跟踪，已跟踪改动 0
基线 9 文件 pytest                    = 223 passed
```

## 一、HEAD 与父提交

```
$ git rev-parse HEAD
1672491434e2a581a1ca8889a46f8ac910ea8c04

$ git rev-parse HEAD~1
f62ff7827f7e5cf14174afe8859905afe958cf6e
```

## 二、`git show --stat HEAD`

```
1672491 test(api): rename m1 HTAB test after outer-OWS cases moved out (no assertion change)
 tests/integration/test_product_read_auth_contract.py | 2 +-
 1 file changed, 1 insertion(+), 1 deletion(-)
```

## 三、完整 diff（就是这一行）

```diff
diff --git a/tests/integration/test_product_read_auth_contract.py b/tests/integration/test_product_read_auth_contract.py
index 212279a..d55aace 100644
--- a/tests/integration/test_product_read_auth_contract.py
+++ b/tests/integration/test_product_read_auth_contract.py
@@ -926 +926 @@ def test_authenticated_and_scoped_request_still_returns_the_contract_200() -> No
-def test_m1_non_sp_separator_or_trailing_whitespace_is_400(
+def test_m1_non_sp_separator_is_400(
```

**没有 docstring 需要改**：该函数本来就没有 docstring；紧邻它上方的分节注释我也逐行看过，里面唯一的 "trailing" 是描述解析器差异的那句（"the parsers disagree at the trailing end (httptools keeps trailing OWS, h11 strips it)"），讲的是传输层实测结果、不是这个用例的覆盖范围，仍然成立，所以没动。参数列表、两个 id、断言、其他函数、`src/` 全部未触碰。

## 四、自检结果

自检 1（`git diff -U0 f62ff78..HEAD`）：

```
-def test_m1_non_sp_separator_or_trailing_whitespace_is_400(
+def test_m1_non_sp_separator_is_400(
其中含 assert 的 -/+ 行 = 0
```

自检 2：

```
======================= 223 passed, 9 warnings in 4.96s =======================

tests/integration/test_product_read_auth_contract.py::test_m1_non_sp_separator_is_400[htab-separator] PASSED
tests/integration/test_product_read_auth_contract.py::test_m1_non_sp_separator_is_400[sp-then-htab] PASSED

旧函数名在输出中出现次数 = 0
```

223 passed 不变，新函数名下正好 2 个参数化节点，旧名已消失。

## 五、产物

| 文件 | 大小 | sha256 |
|---|---|---|
| `E:\tmp\f_phase4b\git_diff_f62ff78_HEAD.diff`（`git diff --output=`，LF-only，UTF-8） | 583 B / 13 行 | `de2147a8af07c9db9def457c011257eea4852750e1ba7234e166301243c139ad` |
| `E:\tmp\f_phase4b\pytest_output.txt`（`-v --tb=short` 全量） | 32515 B / 251 行 | `32321245caf95613048d325eb41b05a9a191fcb085d954613b0eea8031df5c4c` |

收尾状态：`git status` 仍是那 2 个未跟踪项，已跟踪改动 0；远端仍 `2a18577`；未推送、未用 `git add -A`、未动那 2 项。
