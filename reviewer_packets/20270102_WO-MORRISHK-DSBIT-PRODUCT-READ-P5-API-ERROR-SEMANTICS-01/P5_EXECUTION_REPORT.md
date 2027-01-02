# P5 REV2 执行报告 — Ds Bit product.read API 异常语义核对

| 项 | 内容 |
|---|---|
| 工单 | `WO-MORRISHK-DSBIT-PRODUCT-READ-P5-API-ERROR-SEMANTICS-01 REV2` |
| 授权状态 | `OWNER_AUTHORIZED / EXECUTION_PENDING` → 本报告交付后待 Owner 复核 |
| 执行日期 | 2027-01-02（Asia/Shanghai） |
| 执行范围 | 本地 Ds Bit `product.read` API 异常语义核对、符合既定契约的必要修复、自动化测试、证据交付 |
| 证据目录 | `E:\workspace\.scratch\dsbit-product-read-p5-api-error-semantics-01\` |

## 1. 结论摘要（按核对项区分状态）

| 项 | 结论 | 说明 |
|---|---|---|
| 不存在文档（已认证且具备 `product.read` scope）的响应 | **PASS** | v4 契约 §2.3(b) / AC-4 明确要求 403(b) `FORBIDDEN` 且不带 `WWW-Authenticate`；`handlers.py` L707-L730 实现与之一致，无需修改；**不应**改为 404 |
| 冲突/重复记录（`ProductReadAmbiguityError`）的响应语义 | **BLOCKED** | v4 契约未定义冲突/重复记录语义（第 26 行明确“500 空体 / 422 / `lifecycle_status` 仍不在契约内”）；REV2 禁止自行新增错误码、状态码或业务语义；现状为契约外最小安全措施：空 body 500。未修改生产代码，提交 Owner 决策 |
| 契约未定义情形下是否存在可执行的“必要代码修复” | **无（BLOCKED）** | 403 项实现已符合契约；冲突项缺少契约依据，按 REV2 边界停止该项，不发明语义 |
| DB-free 自动化测试与回归 | **PASS** | 252 passed（含本工单新增 2 个冲突路径安全属性用例），原始日志见 `P5_PYTEST_DB_FREE_RAW.log` |
| 实时 HTTP 验证运行中的 Ds Bit API（PID 78144） | **NOT_EXECUTED（受边界限制）** | REV2 禁止停止/重启/替换 PID 78144，且不授权启动临时实例；未对该进程发起请求。响应样例来自源码路径与 DB-free synthetic TestClient |
| **P5 总体状态** | **BLOCKED** | 403 语义 PASS；冲突/重复记录异常语义因契约未定义而 BLOCKED，等待 Owner 决策。**不得**将冲突空 500 标记为 PASS 或契约行为 |

## 2. 契约与源码核对（只读）

### 2.1 冻结契约

- 仓库：`E:\workspace\独立站\morrishk-site-upgrade-review`
- 当前 HEAD（只读记录）：`ca9a777638f6f0826e1be419521ae0835cc92fa5`
- 契约文件（commit `7d237049b9772f134e90417574fc825e89ecbc0b`）：`reviewer_packets/20261212_P1-2_AUTH_AND_CONTRACT_v4/PRODUCT_READ_CONTRACT_DRAFT_v4_20261212.md`
- SHA-256：`ac0750604f3efec51c7f4f8f9b908c3a3ad297f76a4809e0aa2ab9cf08199171`（17742 bytes，经 `git show` blob 重新计算核对一致）
- 关键条款：
  - 第 26 行：`| 500 空体 / 422 / lifecycle_status | 不在契约内 | 仍不在契约内 |`
  - §2.3 L58-L69：403 适用范围包含 (a) scope 不足、(b) 已通过 L1/L2 后资源层拒绝（含“资源不存在”）；(b) 响应体与 (a) 相同，`code` 固定 `"FORBIDDEN"`；(b) 不带 `WWW-Authenticate`
  - §2.4 L79：403(b) 挑战头为“不带”
  - AC-4 L150：已认证并具备 scope，但资源不存在、或在资源层被拒绝时，返回 403(b)，响应体与 AC-3 相同，均不带挑战头
  - AC-5 L151-L153：防枚举，资源不存在与资源层拒绝按比较口径完全相同
  - 全文未出现 409，未定义“重复记录/冲突”的 HTTP 状态码、错误码或响应体；500 仅出现在第 26 行“不在契约内”的表述

### 2.2 Ds Bit 源码

- `E:\workspace\icpdf-extractor\src\icpdf\api\postgres_repository.py`
  - L111-L129 `get_by_document_id`：事务内 `SET TRANSACTION READ ONLY`；0 行 → `ProductNotFoundError(document_id)`（L121-L122）；`len(rows) > 1` → `ProductReadAmbiguityError("multiple product.read records match the requested document")`（L123-L128），消息固定、不含 document_id 或行数据
- `E:\workspace\icpdf-extractor\src\icpdf\api\repository.py`
  - L29-L36 `ProductNotFoundError`
  - L39-L49 `ProductReadAmbiguityError(RuntimeError)`；docstring 明确“the handler's existing generic internal-error path turns this into an empty-body 500 without leaking record data”
- `E:\workspace\icpdf-extractor\src\icpdf\api\handlers.py`
  - L20-L35 模块说明：D-28 存在性隐藏 → 403(b) 固定 body、无挑战头
  - L50-L61 模块说明：内部错误（NOT contract-defined），非 `ProductNotFoundError` 的仓库异常由 `read_product` 内显式捕获并返回空 body 500；明确“no business error code is introduced for it”“the exact body/format for internal errors still needs a separate Owner decision”
  - L267-L275 `_contract_error_response`：`challenge is None` 时不带 `WWW-Authenticate`
  - L300-L316 `_internal_error_response()` → `Response(status_code=500)`（空 body）
  - L707-L730 `except ProductNotFoundError`：403 `FORBIDDEN`，`challenge=None`（403(b)），位于 `except Exception` 之前
  - L756-L772 `except Exception`：兜底记录 `internal_error` 审计并返回 `_internal_error_response()`；`ProductReadAmbiguityError` 未被单独捕获，落入此分支
- `E:\workspace\icpdf-extractor\src\icpdf\api\auth.py`
  - L40 `PRODUCT_READ_SCOPE = "product.read"`；L51 `MESSAGE_FORBIDDEN = "The caller is not authorized to access this resource."`

### 2.3 逐项判定

- 不存在文档：契约 AC-4 / §2.3(b) 明确要求 403(b)，实现一致 → **PASS**，无代码改动。
- 冲突/重复记录：契约无任何定义；实现现状空 500 是 Owner 此前接受的最小安全措施，且源码注释明确它不是契约响应、wire format 需 Owner 另行决定。按 REV2“若契约未定义……不得自行新增错误码、状态码或业务语义”“无法确认的部分标记为 BLOCKED” → **BLOCKED**，停止该项代码修改。
- 依据优先级：结论以契约文本为准；DB-free 测试仅证明当前实现行为与最小安全属性，不替代契约依据（REV2 明确“不得以测试通过替代契约依据”）。

## 3. 修改清单

- 生产代码：**无修改**（`handlers.py`、`postgres_repository.py`、`repository.py`、`auth.py`、契约文件、Morrishk、Keycloak、DB Schema 均未改动）
- 新增测试（本地工作树，未提交）：
  - `E:\workspace\icpdf-extractor\tests\integration\test_product_read_p5_ambiguity_semantics.py`
  - 内容：synthetic repository 抛 `ProductReadAmbiguityError`，经真实 FastAPI/TestClient HTTP 层，在 `debug=False/True` 两种模式下断言最小安全属性：到达 repository（L1/L2 已通过）、HTTP 500、非 200/403、空 body（0 字节）、无 `WWW-Authenticate`、不泄漏 document_id / 异常消息 / 类名 / Traceback
  - 文件内明确声明：v4 契约未定义冲突响应，本测试不建立契约形状，仅固化现有 fail-closed 内部错误路径的安全属性；是否赋予契约响应由 Owner 决策
  - SHA-256：`D9F6B72E2DDBE4EFA3CF961E355986D0D27C26AE9E097CD5716822A606B8B33C`（3279 bytes）
- 证据包（本目录）：见第 7 节

## 4. 测试与回归结果

- 环境：Windows，系统 `python`（`D:\Program Files (x86)\python\python.exe`），无 `.venv`；设置 `PYTHONDONTWRITEBYTECODE=1`，pytest 使用 `-p no:cacheprovider` 避免产生缓存文件
- 命令（cwd `E:\workspace\icpdf-extractor`）：

```powershell
python -m pytest -p no:cacheprovider `
  tests/integration/test_product_read_p5_ambiguity_semantics.py `
  tests/integration/test_product_read_internal_error_path.py `
  tests/integration/test_product_read_auth_contract.py `
  tests/integration/test_product_read_output_boundary.py `
  tests/unit/test_product_read_error_model.py `
  tests/unit/test_product_read_repository.py `
  tests/unit/test_product_read_config.py `
  tests/unit/test_product_read_jwt_verifier.py `
  tests/unit/test_product_read_model_immutability.py
```

- 结果：`252 passed, 1 warning in 12.92s`，`EXIT_CODE=0`（唯一 warning 为 `StarletteDeprecationWarning: Using httpx with starlette.testclient is deprecated`，与本次改动无关）
- 首次基线（新增用例前，8 个文件）：`250 passed, 1 warning in 13.42s`，`EXIT_CODE=0`
- 覆盖说明：
  - 403(b) 不存在文档：`test_product_read_internal_error_path.py` E3/E5c；`test_product_read_auth_contract.py` AC-4/AC-5（403、`FORBIDDEN`、无挑战头、debug 两模式）
  - 内部错误空 500：`test_product_read_internal_error_path.py` E4/E5（RuntimeError/KeyError/ValueError/自定义异常，debug 两模式）
  - 冲突/重复记录：新增 `test_product_read_p5_ambiguity_semantics.py`（2 个参数化用例）确认现状行为与安全属性（非契约形状）
- 未纳入本次运行：`tests/integration/test_product_read_wp04_mapping.py` —— 其 `db_url` fixture 调用 `reset_and_migrate` / `reset_and_seed_wp04`（数据库写入/重建），违反 REV2“禁止数据库写入、Schema 修改及测试数据持久化”，未运行。该文件中 `test_wp04_cross_table_document_id_conflict_fails_closed_as_ambiguity`（L170-L176）在仓库层断言冲突抛 `ProductReadAmbiguityError` 且消息不含 document_id，属于需要 DB 写入 fixture 的既有覆盖，本工单不执行、不改动。

## 5. 脱敏响应样例

详见 `P5_RESPONSE_EVIDENCE_REDACTED.md` 与原始捕获 `P5_RESPONSE_SAMPLES_SYNTHETIC_RAW.txt`。

- 不存在文档（已认证 + scope）：HTTP 403，`application/json`，body `{"error":{"code":"FORBIDDEN","message":"The caller is not authorized to access this resource.","correlation_id":"<runtime-uuid>"}}`，无 `WWW-Authenticate` → 契约 403(b)
- 冲突/重复记录：HTTP 500，`content-length: 0`，空 body，无 JSON、无错误码、无挑战头 → 非契约响应（契约外内部错误最小安全措施）
- 来源声明：以上样例由 DB-free synthetic TestClient 捕获（synthetic 固定 Token 校验器 + synthetic repository），**不是**对运行中 PID 78144 的实时调用/抓包；`correlation_id` 为运行时生成的 UUID，本报告以占位符表示。

## 6. 边界遵守与未执行项

- PID 78144：只读 `Get-Process -Id 78144` 确认仍为 `python` 进程运行中（StartTime 2027-01-02 14:30:35）；**未停止、未重启、未替换**；未启动临时 API 实例；未向该进程发起 HTTP 请求。
- 数据库：未连接数据库、未写入、未修改 Schema、未持久化测试数据；未运行依赖 DB 写入的 fixture/测试。
- Git：未执行任何 Git 写操作（无本地 commit、无分支创建、无 reset/rebase/push/PR/merge）。Ds Bit HEAD 保持 `96ec641547880910ec3989c3f797d666291e0067`；工作树中 `tests/integration/test_product_read_request_validation.py`（mtime 2026-12-24 10:42:08）、`aq_product_read_review.patch`（mtime 2026-12-03 15:37:55）、`reviewer/p0_2_dc_decision_20261125/review_verdicts/iq01_independent_review/` 为**既有未提交状态**，非本工单产生；本工单在工作树中仅新增 `tests/integration/test_product_read_p5_ambiguity_semantics.py`。契约仓库仅执行只读 `git rev-parse` / `git show`。
- 未访问 Keycloak、未请求/铸造 Token、未访问生产/xgPmSys、未修改 Morrishk 业务仓库代码（仅本报告所在 `.scratch` 证据目录）。
- 未实时验证运行中服务对新请求的响应；因本工单未修改任何生产代码，运行中 PID 78144 所载生产代码与当前工作树生产代码一致（仅新增测试文件不参与运行时），但实时响应证据仍按边界标为未执行。

## 7. 证据包清单（本目录）

| 文件 | 说明 |
|---|---|
| `P5_EXECUTION_REPORT.md` | 本报告 |
| `P5_RESPONSE_EVIDENCE_REDACTED.md` | 脱敏响应语义与依据 |
| `P5_UNRESOLVED_AND_OWNER_DECISIONS.md` | 未解决事项与 Owner 决策请求 |
| `P5_PYTEST_DB_FREE_RAW.log` | DB-free 回归测试原始日志（252 passed） |
| `P5_RESPONSE_SAMPLES_SYNTHETIC_RAW.txt` | synthetic TestClient 捕获的脱敏 HTTP 响应样例 |
| `P5_GIT_STATE.txt` | Ds Bit / 契约仓 Git 与工作树状态快照 |
| `P5_CODE_CHANGES.md` | 代码变更说明（生产代码无修改；仅新增 1 个 DB-free 测试文件） |
| `P5_WORKTREE_TEST_DIFF.patch` | 新增测试文件的 unified diff（业务仓库未提交，仅随审核包提供） |
| `SHA256SUMS.txt` | 上述证据文件 SHA-256 清单（不含自身） |

## 8. 复现方式

```powershell
cd E:\workspace\icpdf-extractor
$env:PYTHONDONTWRITEBYTECODE='1'
python -m pytest -p no:cacheprovider `
  tests/integration/test_product_read_p5_ambiguity_semantics.py `
  tests/integration/test_product_read_internal_error_path.py `
  tests/integration/test_product_read_auth_contract.py `
  tests/integration/test_product_read_output_boundary.py `
  tests/unit/test_product_read_error_model.py `
  tests/unit/test_product_read_repository.py `
  tests/unit/test_product_read_config.py `
  tests/unit/test_product_read_jwt_verifier.py `
  tests/unit/test_product_read_model_immutability.py
```
