# WP-01 缺失 document_id 路径段 404 回归测试证据

- **工单：** `WO-PRODUCT-READ-REMEDIATION-01`
- **依据决定：** `OWNER DECISION — WP-00 接受及 WP-01 范围调整`（2026-12-24，签署人 wuxiaoxian），D-01 / D-02 / D-03
- **核实日期：** 2026-12-24（Asia/Shanghai）
- **应用仓库：** `E:\workspace\icpdf-extractor`
- **基线：** 分支 `docs/p0-2-dc-decision-20261125`，HEAD `818bcadfbf056337df2c2c598c24ac6689415c46`（本轮未改变）
- **最终状态：** `WP-01 COMPLETED` —— 现有实现符合 D-02（缺失路径段返回 HTTP 404），已补充并执行回归测试；未修改应用业务源码或路由实现，未提交/推送应用仓库

## 1. D-02 行为核对（只读检查）

使用 `TestClient` 对当前 `create_app` 在“未注入 TokenVerifier”和“注入合成 TokenVerifier”两种接线状态下，对以下路径发起 GET，设置 `follow_redirects=False`：

| 路径 | 状态码 | 响应头 `WWW-Authenticate` | 响应体 | 是否符合 D-02 |
|---|---:|---|---|---|
| `/product/read` | 404 | 无 | FastAPI 默认 `{"detail":"Not Found"}` | 符合 |
| `/product/read/` | 404 | 无 | FastAPI 默认 `{"detail":"Not Found"}` | 符合 |
| `/product/read//` | 404 | 无 | FastAPI 默认 `{"detail":"Not Found"}` | 符合 |
| `/product/read/?q=1` | 404 | 无 | FastAPI 默认 `{"detail":"Not Found"}` | 符合 |

两种 TokenVerifier 接线状态结果相同；404 由路由未匹配产生，未进入 `read_product` Handler，未返回 `INVALID_REQUEST`，未增加 `WWW-Authenticate` challenge。响应体为框架默认 JSON，未增加自定义错误体；按 D-02，该行为不构成 v3/v4 契约违约，无需修复路由实现。

## 2. 测试变更

仅修改与回归测试直接相关的测试文件：

```text
M tests/integration/test_product_read_request_validation.py
diff stat: 1 file changed, 43 insertions(+), 15 deletions(-)
工作树文件 SHA-256: a3f52ae07fc61143888d8afd31ec83ffa2892531d5b30e32e83d374bd456d99c
```

变更内容：

1. **模块文档更新**：移除原先把缺失路径参数描述为“HTTP 422 默认行为/待定问题”的文字，改为记录 D-02：缺失 `document_id` 路径段为 HTTP 404，无需自定义 JSON 错误体，不新增错误码、不复用 `INVALID_REQUEST`、不增加 `WWW-Authenticate` challenge。
2. **原有回归测试加强**：保留 `test_missing_document_id_path_segment_does_not_match_route`，将断言从 `status_code != 200` 收紧为 `status_code == 404` 且无 `WWW-Authenticate` 响应头，并使用 `follow_redirects=False`。
3. **新增参数化回归测试**：`test_missing_document_id_path_segment_returns_404_without_contract_error_semantics`，参数组合为 4 个缺失路径段 × 2 种 TokenVerifier 接线状态（`no_verifier` / `with_verifier`），共 8 个用例；断言：
   - `response.status_code == 404`
   - 响应头不含 `WWW-Authenticate`
   - 响应文本不含 `INVALID_REQUEST`

未修改任何业务源码、路由、认证、Repository、配置、数据库或契约文件。

## 3. 测试执行

### 3.1 目标测试文件

```powershell
$py = 'D:\Program Files (x86)\python\python.exe'
$env:PYTHONDONTWRITEBYTECODE = '1'
Set-Location 'E:\workspace\icpdf-extractor'
& $py -m pytest tests/integration/test_product_read_request_validation.py `
  -o addopts='' -q -p no:cacheprovider
```

结果：

```text
10 passed, 1 warning in 1.42s
PYTEST_EXIT=0
```

原始日志：`pytest_request_validation_10.txt`

### 3.2 product.read 全量测试（9 个测试文件）

```powershell
$py = 'D:\Program Files (x86)\python\python.exe'
$env:PYTHONDONTWRITEBYTECODE = '1'
Set-Location 'E:\workspace\icpdf-extractor'
& $py -m pytest `
  tests/unit/test_product_read_error_model.py `
  tests/unit/test_product_read_model_immutability.py `
  tests/unit/test_product_read_repository.py `
  tests/integration/test_product_read_api_contract.py `
  tests/integration/test_product_read_auth_contract.py `
  tests/integration/test_product_read_internal_error_path.py `
  tests/integration/test_product_read_output_boundary.py `
  tests/integration/test_product_read_r2_followup.py `
  tests/integration/test_product_read_request_validation.py `
  -o addopts='' -q -p no:cacheprovider
```

结果：

```text
235 passed, 9 warnings in 4.80s
PYTEST_EXIT=0
```

原始日志：`pytest_product_read_full_235.txt`

说明：基线原有 227 个用例名称全部保留并执行（其中 1 个缺失路径参数测试加强断言）；本次新增 8 个参数化用例，合计 235 个用例。1 条 warning 为 `StarletteDeprecationWarning`（TestClient 使用 httpx）；9 条全量 warning 中包含既有测试故意触发 `model_construct`/`object.__setattr__` 产生的 Pydantic serializer warning，均非本轮回归失败。

## 4. 证据与变更范围

| 文件 | 说明 |
|---|---|
| `WP01_MISSING_DOCUMENT_ID_404_TEST_EVIDENCE.md` | 本报告 |
| `wp01_missing_document_id_404_test.diff` | 仅含 `tests/integration/test_product_read_request_validation.py` 的测试变更补丁 |
| `pytest_request_validation_10.txt` | 目标测试文件执行日志 |
| `pytest_product_read_full_235.txt` | product.read 全量测试日志 |
| `SHA256SUMS.txt` | 以上交付文件 SHA-256 清单 |

应用仓库状态核验：

```text
HEAD: 818bcadfbf056337df2c2c598c24ac6689415c46
git diff --name-only HEAD:
tests/integration/test_product_read_request_validation.py
```

除该测试文件外，无其他已跟踪文件变更；既有未跟踪项 `aq_product_read_review.patch` 与 `reviewer/p0_2_dc_decision_20261125/review_verdicts/iq01_independent_review/` 未触碰。应用仓库未创建提交、未推送；测试变更保留在本地工作树并附补丁供复核。

## 5. 边界确认

- 未修改应用业务源码或路由实现；
- 未修改 v3/v4 契约；
- 未新增错误码、响应字段或认证 challenge；
- 未修改认证、Repository、数据库、配置或凭据；
- 未部署、未推送应用仓库、未连接生产服务；
- WP-02、WP-03、WP-04、WP-05 状态不变，未因本轮工作获得任何实施授权。

```text
WP-01_ROUTE_READ_CHECK: CONFORMS_TO_D-02 (HTTP 404)
WP-01_TEST_ONLY_CHANGE: COMPLETED
TARGET_TEST_RESULT: 10 PASSED / 0 FAILED
FULL_PRODUCT_READ_TEST_RESULT: 235 PASSED / 0 FAILED
APP_SOURCE_OR_ROUTE_CHANGED: NO
APP_REPO_COMMITTED_OR_PUSHED: NO
BLOCKING_DEFECT_FOUND: NO
NEXT_STATUS: WAITING_FOR_REVIEWER_REVIEW
```