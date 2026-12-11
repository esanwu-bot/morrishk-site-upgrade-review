# Agent A、C 回执原文（Handler 转录）

说明：本文件由 Local Handler 从 Owner 在对话中转发的执行 Agent 回执中转录，内容逐字保留。按 WB Prompt 第 2.8 条，删去了回执里重复的完整 diff 正文，完整 diff 见同目录 `r2_A_695d3ab.diff`、`r2_C_da7c339.diff`。Agent B 的回执原文由 WB 从磁盘取得并另行收录。

---

## Agent A 回执（提交 695d3ab，2026-12-11 18:31 +0800）

已完成 Agent A 任务并本地提交（未推送）。开工核对通过：分支 `docs/p0-2-dc-decision-20261125`、HEAD `da95f6d…`、已跟踪文件无改动；仅两个指定未跟踪项保持原样。提交后工作区只剩这两项未跟踪。

### 1) `git rev-parse HEAD` / `git status --porcelain=v1`
```text
695d3abbed0af51f3dbdf1d4757ebe766fc0fb17
```
```text
?? aq_product_read_review.patch
?? reviewer/p0_2_dc_decision_20261125/review_verdicts/iq01_independent_review/
```

### 2) `git show --stat HEAD`
```text
commit 695d3abbed0af51f3dbdf1d4757ebe766fc0fb17
Author: esan <esan.wu@gmail.com>
Date:   Fri Dec 11 18:31:27 2026 +0800

    fix(api): revalidate product.read response at HTTP output boundary; freeze response models

 src/icpdf/api/handlers.py                          |  63 ++++-
 src/icpdf/api/models.py                            |  17 +-
 .../test_product_read_output_boundary.py           | 313 +++++++++++++++++++++
 tests/unit/test_product_read_model_immutability.py |  99 +++++++
 4 files changed, 488 insertions(+), 4 deletions(-)
```

### 3) `git diff da95f6d..HEAD`
〔Handler 注：完整 diff 正文从略，见 `r2_A_695d3ab.diff`。〕

### 4) pytest 完整输出
```text
============================= test session starts =============================
platform win32 -- Python 3.13.15, pytest-9.2.0, pluggy-1.7.0
rootdir: E:\workspace\icpdf-extractor
configfile: pyproject.toml
plugins: anyio-4.15.1
collected 45 items

tests\unit\test_product_read_repository.py .......                       [ 15%]
tests\unit\test_product_read_model_immutability.py ......                [ 28%]
tests\integration\test_product_read_api_contract.py .......              [ 44%]
tests\integration\test_product_read_request_validation.py ..             [ 48%]
tests\integration\test_product_read_output_boundary.py ................. [ 86%]
......                                                                   [100%]

============================== warnings summary ===============================
D:\Program Files (x86)\python\Lib\site-packages\fastapi\testclient.py:1
  D:\Program Files (x86)\python\Lib\site-packages\fastapi\testclient.py:1: StarletteDeprecationWarning: Using `httpx` with `starlette.testclient` is deprecated; install `httpx2` instead.
    from starlette.testclient import TestClient as TestClient  # noqa

-- Docs: https://docs.pytest.org/en/stable/how-to/capture-warnings.html
======================== 45 passed, 1 warning in 1.89s ========================
```

### 5) `python --version` 与依赖版本行
```text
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
环境说明：PATH 上默认的 `python` 是 WorkBuddy 自带的 3.13.12，**不含 fastapi**。上述结果使用项目既有的验证解释器 `D:\Program Files (x86)\python\python.exe`（3.13.15）运行，pytest 头部的 `platform win32 -- Python 3.13.15` 与之对应。

### 6) 修复说明
**实现方式**：`read_product` 在 403 分支之后、序列化之前，先调用 `_to_plain_payload()`：BaseModel 转为 `model_dump(mode="python")`，dict 原样保留，其他类型直接判为边界失败。然后用 `ProductReadResponse.model_validate(payload)` 完整重新校验，只对新对象执行 `model_dump(mode="json")` 输出。校验失败时抛出内部 `_ProductReadOutputBoundaryError`（不是 HTTPException，也不是业务错误码），走 FastAPI 默认的未处理异常路径，得到 500。响应体是框架默认的纯文本，不含异常详情、对象内容、uid 或 pbk1。`IdentityStatus` 与 `ProductReadResponse` 加了 `frozen=True`，注释中明确标注「不能替代输出边界校验」。

**T1–T7 对应**：

| 项 | 测试函数 |
|---|---|
| T1 | `test_t1_uid_assignment_is_rejected`、`test_t1_pbk1_assignment_is_rejected`、`test_t1_frozen_config_is_enabled_on_response_model` |
| T2 | `test_t2_nested_brand_status_assignment_is_rejected`、`test_t2_nested_mpn_status_assignment_is_rejected`、`test_t2_replacing_nested_identity_status_is_rejected` |
| T3 | `test_t3_model_construct_bypass_cannot_reach_200` |
| T4 | `test_t4_object_setattr_top_level_bypass_cannot_reach_200`、`test_t4_object_setattr_nested_bypass_cannot_reach_200` |
| T5 | `test_t5_illegal_dict_payload_cannot_reach_200`、`test_t5_legal_dict_payload_still_returns_200`、`test_t5_non_model_non_dict_payload_cannot_reach_200` |
| T6 | `test_t6_status_and_identity_matrix`（2×2×4 = 16 组合） |
| T7 | 原有 16 项未改动，用同一命令重跑；45 = 16 + 6 + 23 |

**需要 Reviewer 判断的一点**：`dict` 返回值目前仍被接受（合法 dict 返回 200，非法 dict 返回 500）。这是保留的兼容行为，不是契约要求。如果认为 repository 只应返回模型、dict 也应一律判失败，可以改为只接受 BaseModel。

**已知局限**：
- 认证/OAuth 未实现（B 负责），D-15 审计未实现（C 负责），两者均不属于本任务。
- 500 响应体为框架默认，没有写入契约。如果将来要固定 500 的形状，需要另行裁定。
- `frozen=True` 不能防住 `model_construct`/`object.__setattr__`，只是纵深防御。
- 未接入真实存储（存储实施未授权），未做并发/性能验证。

未推送，未改写历史，未触碰两个指定的未跟踪项。

---

## Agent C 回执（提交 da7c339，2026-12-11 18:49 +0800）

### 开工核对（已通过）
- HEAD = 58abd27df1724de5cdac6c98c6c7ff31f1f3a85b，分支 docs/p0-2-dc-decision-20261125
- 已跟踪文件无改动；未跟踪项仅 aq_product_read_review.patch 与 reviewer/p0_2_dc_decision_20261125/review_verdicts/iq01_independent_review/
- 未执行 reset / checkout / stash / clean；未推送；未新增文件

### HEAD / status / log
```text
$ git rev-parse HEAD
da7c3398578a8ec9ca93069baec6ef6fbefe4ce8

$ git status --porcelain=v1
?? aq_product_read_review.patch
?? reviewer/p0_2_dc_decision_20261125/review_verdicts/iq01_independent_review/

$ git log --oneline -5
da7c339 docs(api): clarify storage stage-A basis, unimplemented auth/D-15 audit, and deployment prohibition
58abd27 fix(api): pin ErrorDetail.code to FORBIDDEN; explicit empty-body 500 for internal errors
695d3ab fix(api): revalidate product.read response at HTTP output boundary; freeze response models
da95f6d fix(api): enforce uid/pbk1 null-unless-fully-confirmed at model construction
ed7819f feat(api): minimal product.read local HTTP handler (FastAPI)
```

### git show --stat HEAD
```text
commit da7c3398578a8ec9ca93069baec6ef6fbefe4ce8
Author: esan
Date:   Fri Dec 11 18:49:52 2026 +0800

    docs(api): clarify storage stage-A basis, unimplemented auth/D-15 audit, and deployment prohibition

 src/icpdf/api/__init__.py                           | 16 ++++++++++++++++
 src/icpdf/api/app.py                                |  4 +++-
 src/icpdf/api/handlers.py                           |  6 ++++++
 src/icpdf/api/repository.py                         | 20 ++++++++++++++------
 tests/integration/test_product_read_api_contract.py |  8 ++++----
 tests/unit/test_product_read_repository.py          |  8 +++++---
 6 files changed, 48 insertions(+), 14 deletions(-)
```
D2 核对：`git diff 58abd27..HEAD --stat` 与上面完全一致，只含清单内 6 个文件（models.py 未改，理由见下文改动说明）。

### git diff 58abd27..HEAD
〔Handler 注：完整 diff 正文从略，见 `r2_C_da7c339.diff`。〕

### pytest（7 文件，-v）完整输出
命令：`"D:\Program Files (x86)\python\python.exe" -m pytest tests/unit/test_product_read_repository.py tests/unit/test_product_read_error_model.py tests/unit/test_product_read_model_immutability.py tests/integration/test_product_read_api_contract.py tests/integration/test_product_read_internal_error_path.py tests/integration/test_product_read_output_boundary.py tests/integration/test_product_read_request_validation.py -v`
```text
============================= test session starts =============================
platform win32 -- Python 3.13.15, pytest-9.2.0, pluggy-1.7.0
rootdir: E:\workspace\icpdf-extractor
configfile: pyproject.toml
plugins: anyio-4.15.1
collected 75 items

tests\unit\test_product_read_repository.py .......                       [  9%]
tests\unit\test_product_read_error_model.py ................             [ 30%]
tests\unit\test_product_read_model_immutability.py ......                [ 38%]
tests\integration\test_product_read_api_contract.py .......              [ 48%]
tests\integration\test_product_read_internal_error_path.py ............. [ 65%]
.                                                                        [ 66%]
tests\integration\test_product_read_output_boundary.py ................. [ 89%]
......                                                                   [ 97%]
tests\integration\test_product_read_request_validation.py ..             [100%]

============================== warnings summary ===============================
D:\Program Files (x86)\python\Lib\site-packages\fastapi\testclient.py:1
  D:\Program Files (x86)\python\Lib\site-packages\fastapi\testclient.py:1: StarletteDeprecationWarning: Using httpx with starlette.testclient is deprecated; install httpx2 instead.
    from starlette.testclient import TestClient as TestClient  # noqa

-- Docs: https://docs.pytest.org/en/stable/how-to/capture-warnings.html
======================== 75 passed, 1 warning in 2.10s ========================
```
D1：75 collected / 75 passed，数量与基线一致（改动前同样是 75 项通过）。

### D3 检索
（检索正则：`STORAGE_AUTHORIZATION|1b1a7aa|authenticat|D-15|deploy|re-derive|construction time`，使用 ripgrep -n，按路径分别执行）
```text
src\icpdf\api\__init__.py:9:Implementation status / deployment prohibition:
src\icpdf\api\__init__.py:10:  - This is a local implementation skeleton with NO caller authentication
src\icpdf\api\__init__.py:12:  - Caller authentication (P1-2) is NOT implemented. The current 403 is
src\icpdf\api\__init__.py:13:    only D-28's existence-disclosure policy, not authentication and not an
src\icpdf\api\__init__.py:15:  - The D-15 audit (P1-3) is NOT implemented. Generating a
src\icpdf\api\__init__.py:17:    dependency that must be completed before any deployment.
src\icpdf\api\app.py:3:This module only wires routing; it does not configure authentication,
src\icpdf\api\app.py:4:gateways, deployment, or production infrastructure. There is no
src\icpdf\api\app.py:5:__main__/uvicorn launcher here by design — launching as a deployed
src\icpdf\api\app.py:7:deployment facilities"). It must not be exposed by listening externally
src\icpdf\api\app.py:8:through uvicorn or any other server: caller authentication and the D-15
src\icpdf\api\handlers.py:18:  caller authentication or access authorization has been implemented.
src\icpdf\api\handlers.py:20:  the D-15 audit has been implemented. Caller authentication (P1-2) and
src\icpdf\api\handlers.py:21:  the D-15 audit (P1-3) both remain unimplemented deployment prerequisites
src\icpdf\api\handlers.py:27:  instruction. If a future caller-authentication-failure case needs a
src\icpdf\api\models.py:64:    STORAGE_AUTHORIZATION/B-1 boundary. Enforcing it in the model means
src\icpdf\api\repository.py:3:CRITICAL BOUNDARY: STORAGE_AUTHORIZATION is AUTHORIZED (stage A design
src\icpdf\api\repository.py:5:1b1a7aa). DDL execution, database-connection implementation,
src\icpdf\api\repository.py:7:deployment is NOT_AUTHORIZED as well; no actual storage layer exists in
tests\unit\test_product_read_repository.py:6:this codebase (STORAGE_AUTHORIZATION is stage-A-design-only per review
tests\unit\test_product_read_repository.py:7:repo commit 1b1a7aa; DDL execution and storage implementation are
tests\unit\test_product_read_repository.py:98:    at model-construction time, not left to the caller to remember; the
tests\integration\test_product_read_api_contract.py:（无匹配 — "re-derive" 过时表述已删除）
```
补充检索（大小写/连字符容忍）：
```text
src\icpdf\api\models.py:47:    # Construction-time bypasses still exist (model_construct(),
src\icpdf\api\models.py:82:    # Construction-time bypasses still exist (model_construct(),
src\icpdf\api\repository.py:64:        and mpn_status are CONFIRMED (contract v3 §3). Construction-time
```
说明：handlers.py:27 的 "caller-authentication-failure" 是 B 原有的注释，按工单保留未改。它的意思是"将来如果需要区分认证失败的状态码，属于 Owner 待决问题"，与新增的"认证未实现"不冲突。

### 各文件改动说明
- **repository.py**：模块 docstring 保留 `AUTHORIZED (stage A design only)`，补上依据 1b1a7aa（review repo），并列明以下几点：
  - DDL 执行、数据库连接实施、迁移、存储实施及部署均为 NOT_AUTHORIZED；
  - 本库没有实际存储层；
  - 阶段 A 授权不扩大 API 编写授权（8539f81）。

  `get_by_document_id` 的 docstring 改为：构造时校验只是第一道防线，`model_construct`/`object.__setattr__` 可以绕过它，最终保证在 `handlers.read_product` 的 HTTP 输出边界重新校验。
- **__init__.py**：新增 "Implementation status / deployment prohibition" 一节，写明：
  - 这是本地骨架，没有认证；
  - 403 不等于认证；
  - D-15 未实现，且是部署前的依赖项；
  - 正式隔离测试环境尚未指定；
  - 禁止部署和对外暴露，Morrishk 不得调用。
- **app.py**：模块 docstring 补充"不得以 uvicorn 等方式对外监听；认证与 D-15 审计未实现，见 `__init__.py`"。
- **handlers.py**：只在模块 docstring 的 403 说明处补一句：403 只是 D-28 的存在性隐藏，不代表已实现认证或授权；correlation_id 只是响应字段，不表示 D-15 审计已实现。其余注释（包括 B 的 "Known residual boundary"）和代码都没有动。
- **models.py**：未改。第 64 行的 "not storage or business logic, so it does not touch the STORAGE_AUTHORIZATION/B-1 boundary" 与事实一致（这是响应形状约束，不属于存储实施），不需要修正。
- **test_product_read_api_contract.py**：只改注释。删除过时的 "does not independently re-derive" 表述，改为"该规则现在由模型构造时校验与 HTTP 输出边界重校验双重保证（见 test_product_read_output_boundary.py）"。代码和断言都没有动。
- **test_product_read_repository.py**：模块 docstring 补上依据 1b1a7aa 和"存储实施未授权"；目标用例的 docstring 补上"最终输出边界另有重校验"。代码和断言都没有动。

### D4 自查（两层）
1. 用 `git diff -w` 人工逐个 hunk 核对：所有 -/+ 行都落在模块/方法/函数 docstring 的三引号字符串内，或者是 # 注释行。import、断言、测试参数和可执行语句都没有变化。
2. AST 级机器比对：对每个文件用 `git show HEAD:` 取出基线，剥离 Module/ClassDef/FunctionDef 的首个字符串常量（即 docstring）后比较 `ast.dump(...)`：
```text
src/icpdf/api/__init__.py                              CODE_AST_IDENTICAL
src/icpdf/api/app.py                                   CODE_AST_IDENTICAL
src/icpdf/api/handlers.py                              CODE_AST_IDENTICAL
src/icpdf/api/repository.py                            CODE_AST_IDENTICAL
tests/integration/test_product_read_api_contract.py    CODE_AST_IDENTICAL
tests/unit/test_product_read_repository.py             CODE_AST_IDENTICAL
ALL_IDENTICAL
```

### 其他声明
- 未修改契约、冻结裁定和授权文件，未触碰 morrishk-site-upgrade-review 仓库。
- 未新增 README 或其他文件。
- 未推送，未改写历史；`git add` 按 6 个文件名逐个执行；两个未跟踪项未动。
- 本回执只是技术执行记录与建议，不代表 Owner 已作决定，也不代表 Reviewer 已通过。
