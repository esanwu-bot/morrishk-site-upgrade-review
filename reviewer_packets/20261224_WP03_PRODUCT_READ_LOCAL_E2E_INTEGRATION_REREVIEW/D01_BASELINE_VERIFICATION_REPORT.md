# D01 基线核验报告（WP-03 修正包）

## 1. 授权与固定提交

| 项目 | 值 |
|---|---|
| 任务 | WP-03 PRODUCT_READ_LOCAL_E2E_INTEGRATION v1 |
| 任务书状态 | `OWNER_ACCEPTED` |
| 实施授权 | `WP-03 IMPLEMENTATION AUTHORIZED`（仅本地合成环境） |
| 授权代码基线 | `1bdefc67e72ce52889e7fdfc13b8022228887620` |
| 上一固定应用提交（原 WP-03 包） | `f85ec7a54a294a6de08e8af6c23a0665c579aaaf` |
| 本次修正固定提交 | `27e7227ac61a5beb0c6adf73d9284690f4235766` |
| 应用仓库 | `https://codeup.aliyun.com/5f0af04d5fd102f22f6b747c/icpdf-extractor.git` |
| 本地检出目录 | `E:\workspace\icpdf-extractor` |
| 执行分支 | `feat/product-read-wp02-20261224` |

## 2. 提交关系核验

- 本次修正提交：`27e7227ac61a5beb0c6adf73d9284690f4235766`
- 父提交：`f85ec7a54a294a6de08e8af6c23a0665c579aaaf`（上一 WP-03 固定提交，未被改写）
- 上一提交父提交：`1bdefc67e72ce52889e7fdfc13b8022228887620`（等于 Owner 授权基线）
- 本次修正提交 Tree：`ebff3ccf07568b3b3aeeb4d5e19b8593d25a2bb6`
- 修正规模（`f85ec7a..27e7227`）：7 个文件，+102 / -14
- 累计规模（`1bdefc6..27e7227`）：7 个文件，+1700 / -12
- 修正提交标题：`fix(api): emit allow-listed D-15 request parameter names in audit`
- 应用远端状态：远端分支 `feat/product-read-wp02-20261224` 仍停留于基线 `1bdefc67e72ce52889e7fdfc13b8022228887620`；`f85ec7a` 与 `27e7227` 均未推送应用仓库远端，等待 Owner 明确指令。
- 本地工作区既有脏项保持原样、未纳入任一提交：
  - 未提交修改：`tests/integration/test_product_read_request_validation.py`
  - 未跟踪：`aq_product_read_review.patch`
  - 未跟踪：`reviewer/p0_2_dc_decision_20261125/review_verdicts/iq01_independent_review/`

## 3. 本次修正范围

仅针对独立 Reviewer 对 `75fceff` 审核包提出的唯一阻塞项：D-15 审计缺少请求参数元数据。未修改其他 WP-02/WP-03 实现、冻结 v3/v4 契约、Q10d 参数、数据库连接边界与只读校验、Q3a/Q10c/Q10d 参数或 `pipeline.py`。

本次修正涉及的 7 个文件：

```text
docs/WP02_PRODUCT_READ_LOCAL_IMPLEMENTATION.md
docs/WP03_PRODUCT_READ_LOCAL_E2E.md
src/icpdf/api/audit.py
src/icpdf/api/handlers.py
tests/integration/test_product_read_audit.py
tests/integration/test_product_read_wp03_local_e2e.py
tools/wp03_local_e2e.py
```

证据文件：
- 修正差异：`WP03_CORRECTION_DIFF_f85ec7a_to_27e7227.patch`
- 累计差异：`WP03_CUMULATIVE_DIFF_1bdefc6_to_27e7227.patch`
- 修正文件 blob SHA-256：`WP03_CORRECTION_CHANGED_FILES_SHA256.txt`
- 累计文件 blob SHA-256：`WP03_CHANGED_FILES_SHA256.txt`
- 原始 Git 证据：`WP03_BASELINE_GIT_EVIDENCE.txt`