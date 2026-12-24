# PRODUCT_READ_SOURCE_INVENTORY

- **工单：** `WO-PRODUCT-READ-VERIFICATION-01`
- **核实对象：** Ds Bit Business API `product.read`
- **核实日期：** 2026-12-24（Asia/Shanghai）
- **核实性质：** 只读源码现状与测试可行性核实；未修改应用源码、配置、数据库、凭据或运行环境
- **源码定位结论：** `SOURCE_WORKTREE: LOCATED`；`SOURCE_RELATION_TO_REVIEW_REPO: 应用源码位于独立仓库，审核仓库保存契约/决定/复核材料与冻结引用`

## 1. 真实应用源码工作树

| 字段 | 值 |
|---|---|
| 应用仓库 | `icpdf-extractor` |
| 远程仓库 | `https://codeup.aliyun.com/5f0af04d5fd102f22f6b747c/icpdf-extractor.git`（未在报告中输出任何凭据） |
| 本地工作树 | `E:\workspace\icpdf-extractor` |
| 当前分支 | `docs/p0-2-dc-decision-20261125` |
| HEAD | `818bcadfbf056337df2c2c598c24ac6689415c46` |
| HEAD 父提交 | `1672491434e2a581a1ca8889a46f8ac910ea8c04` |
| HEAD 提交时间/标题 | 2026-12-12 17:13:32 +08:00；`test(api): AC-5(i) pairs bare Bearer and Bearer-plus-single-SP (no assertion change)` |
| 远程跟踪分支 | `origin/docs/p0-2-dc-decision-20261125` = `818bcadfbf056337df2c2c598c24ac6689415c46` |
| 已跟踪工作区状态 | `CLEAN`（`git diff --name-only HEAD` 为空） |
| 工作区未跟踪项 | `DIRTY_UNTRACKED_ONLY`：`aq_product_read_review.patch`（27,667 B，2026-12-03 遗留补丁）与 `reviewer/p0_2_dc_decision_20261125/review_verdicts/iq01_independent_review/`；本轮未修改、未使用、未删除 |
| 是否有 `.venv` | 未发现；测试使用本机 Python 环境 `D:\Program Files (x86)\python\python.exe`（3.13.15） |

工作区说明：HEAD 完整包含 `product.read` 的 API 框架与测试；未跟踪的 `aq_product_read_review.patch` 不是当前代码基线，也不能作为源码事实来源。本轮测试未产生已跟踪文件变化，未改动上述未跟踪项。

## 2. 核实基线对应关系

| 材料 | 位置/提交 | 说明 |
|---|---|---|
| 契约 v3 冻结裁定 | 审核仓库 `morrishk-site-upgrade-review` 提交 `f1626dc4ed9a5f4eae713aabe9fae7c0006dbc79` | 冻结 `product.read` v3 契约；不授权实现 |
| API 编写授权 | 审核仓库提交 `8539f8116b33dc575583170a5553c31a91ca1bf0` | `PRODUCT_READ_API_IMPLEMENTATION = AUTHORIZED`，仅限编写；部署/生产/凭证/写操作仍排除 |
| v3 契约草案正文 | 审核仓库提交 `cd120ef` 的 `reviewer_packets/20261203_PRODUCT_READ_CONTRACT_DRAFT_v3/PRODUCT_READ_CONTRACT_DRAFT_v3_20261203.md` | 200 响应结构与字段规则依据 |
| `product.read` 实现 | 应用仓库 `E:\workspace\icpdf-extractor`，HEAD `818bcad` | 实际可读应用源码；包含 v3 响应模型与 v4 认证框架 |
| Q8 认证框架复核材料 | 审核仓库分支 `review/20261212-q8-auth-framework` 提交 `18afee9`（以及 `4651992`） | 审核仓库中的源码快照、diff、测试记录；不是可写应用工作树 |

关系结论：审核仓库中的 `after_HEAD_*.py`、diff 和测试记录是冻结审核材料，不能替代 `E:\workspace\icpdf-extractor` 工作树；本次以应用仓库 HEAD `818bcad` 的实际文件和实际测试执行为准。

## 3. `product.read` 源文件清单（应用仓库 HEAD）

| 文件 | 字节数 | SHA-256（工作树原始字节） | 作用 |
|---|---:|---|---|
| `src/icpdf/api/__init__.py` | 1,904 | `9c3d657b2946681e303a83f0931cfcaeaab57cfff0d0b84175bdec33bd3989b6` | API 包边界与实现/部署限制声明 |
| `src/icpdf/api/app.py` | 1,948 | `eacd498f7cee30bd5e4e1582e55facbb548cf4217d638c8d289b8bf71958e02f` | `create_app(repository, *, token_verifier=None)`；无独立 uvicorn/`__main__` 启动入口 |
| `src/icpdf/api/auth.py` | 15,870 | `ef09077e0199c47b8f42f92472e747f6c21b523afbb826b023c186f2ad185f1d` | v4 认证请求形态分类、`TokenVerifier` 抽象接口、`VerifiedCaller`、挑战头常量 |
| `src/icpdf/api/handlers.py` | 25,970 | `fab92b00803ea443f91616f61c2126c7ff9d98a39dbb9b418636e38c711ff95f` | `GET /product/read/{document_id}`、L1/L2/L3 顺序、错误映射、输出边界重校验 |
| `src/icpdf/api/models.py` | 5,832 | `fabeb8f3dc2b03803356650d0a25cd8eb0bf5a157666fee37fa3b32bdaf3b24a` | v3 200 响应模型、v4 错误模型、字段空值与冻结校验 |
| `src/icpdf/api/repository.py` | 4,244 | `f655bb86b57fcb22d8c54e7735464871bb485abd336ecaea490551583a79ebf4` | `ProductReadRepository` 抽象接口、`ProductNotFoundError`、测试用 `SyntheticProductReadRepository` |

补充：`pyproject.toml` 定义 `requires-python = ">=3.12"`，运行依赖含 `fastapi>=0.115`，开发依赖含 `pytest>=8.0`、`httpx>=0.27`；`pythonpath = ["src"]`。

## 4. 测试文件清单与采集数量

| 测试文件 | 采集用例数 | 用途 |
|---|---:|---|
| `tests/integration/test_product_read_api_contract.py` | 7 | 200 响应字段、identity_status、document_version、403 固定错误体、correlation_id |
| `tests/integration/test_product_read_auth_contract.py` | 132 | 400/401/403、scope、挑战头、调用顺序、错误防泄漏、参数化请求形态 |
| `tests/integration/test_product_read_internal_error_path.py` | 14 | Repository 异常、输出边界失败、`app.debug=True` 下空响应 500 |
| `tests/integration/test_product_read_output_boundary.py` | 23 | `model_construct`/`object.__setattr__`/非法 dict 绕过、状态矩阵 |
| `tests/integration/test_product_read_r2_followup.py` | 20 | 嵌套模型、递归深度、Repository 未接线、异常路径补充 |
| `tests/integration/test_product_read_request_validation.py` | 2 | 缺少 document_id 路由非 200、空 Repository 403 |
| `tests/unit/test_product_read_error_model.py` | 16 | 错误模型冻结、code 字面量、固定 403 结构 |
| `tests/unit/test_product_read_model_immutability.py` | 6 | 响应模型冻结与不可变性 |
| `tests/unit/test_product_read_repository.py` | 7 | 合成 Repository 行为、document_version=null、identity_status、lifecycle_status 拒绝、uid/pbk1 约束 |
| `tests/integration/_product_read_auth_doubles.py` | 0（测试替身） | `SyntheticFixedTokenVerifier`、计数 Repository 等测试专用替身 |
| **合计** | **227** | 本轮成功执行全部 227 个用例 |

测试数据说明：所有示例记录、Token、client_id 均明确标注为 synthetic（如 `synthetic-test-token-0000000001`、`doc-synthetic-*`），不包含生产数据或真实凭据；真实 OAuth Authorization Server、真实数据库和真实产品数据均未接入。

## 5. 结论

- `SOURCE_WORKTREE: LOCATED`，实际可读工作树为 `E:\workspace\icpdf-extractor`，HEAD `818bcad`。
- `product.read` 源码存在于 `src/icpdf/api/` 六个文件；对应测试存在于 `tests/unit/` 与 `tests/integration/`。
- 审核仓库保存的是契约、Owner 决定、Reviewer 包和冻结引用材料，不能当作可写源码；本轮未把审核快照或部署副本冒充工作树。
- 真实 OAuth 校验实现、真实持久化 Repository、D-15 审计实现目前不在源码中（详见 `PRODUCT_READ_IMPLEMENTATION_VERIFICATION.md`）。