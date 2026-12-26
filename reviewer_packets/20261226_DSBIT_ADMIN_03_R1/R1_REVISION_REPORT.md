# WO-DSB-ADMIN-03｜R1 定向修复复审交付报告（F-01～F-05）

- 工单：`WO-DSB-ADMIN-03`（`OWNER_AUTHORIZED`，2026-12-26，P0）
- 交付日期：2026-12-26
- 交付性质：针对 Reviewer 独立代码复核结论 `RETURN_FOR_REVISION` 的**只围绕 F-01～F-05 定向修复交付**，未扩大本地开发功能范围。本报告为交付方自测与变更说明，**不代表 Reviewer 复审通过或 Owner 最终验收**。
- 治理与准入边界保持不变：WP-A 仍为 `BLOCKED`、P0 `1/15`、`G-07` 未豁免；21 份 EC 继续保持 `PREPARED_NOT_SENT`（未发送任何 EC）；未触碰生产/预生产、真实环境/凭据、Keycloak Client 注册、真实 DB/MySQL/DDL/迁移，未开发 `/evidence`。
- 初审交付包 `reviewer_packets/20261226_DSBIT_ADMIN_03/`（含原增量 bundle、24 个完整 bundle 分片、初版 `DELIVERY_REPORT.md` 与 `SHA256SUMS.txt`）**全部保持原样未改动**，便于对照审查。

---

## 1. 固定提交 SHA 与历史完整性

分支：`feat/dsbit-admin-local-dev-wo03`（Ds Bit 代码仓库 `icpdf-extractor`）
本地开发工作区：`E:\workspace\.scratch\dsbit-admin-03-dev`

提交链（在初审提交之上**纯追加**两个新提交，`144b9a0` 与 `f278b5e` 哈希未变、未做任何 rebase/amend/force push）：

| 顺序 | 用途 | Commit SHA | 说明 |
| --- | --- | --- | --- |
| 基线 | 仓库基线（未改动） | `96ec641547880910ec3989c3f797d666291e0067` | `product.read` WP-04 基线 |
| 初审 | 初审应用代码提交（未改动） | `144b9a0a45312bb3964443f16b29e9c0da3a95bc` | Reviewer 初审已核验 |
| 初审 | 初审测试提交（未改动） | `f278b5ea1908ed403b5b38ae9c1e6d868310b4f7` | Reviewer 初审独立复跑 62 passed 的 HEAD |
| **R1** | **R1 修复应用代码提交** | **`c8c67d9ec941fe9bda3b87a4ec2a9990faa7f8fd`** | 仅改 `admin/` 下 6 个文件（`service.py`、`app.py`、`auth.py`、`business_api.py`、`static/app.js`、`README.md`） |
| **R1** | **R1 修复测试提交（分支当前 HEAD）** | **`b31222ee4920c248085c61b5984b315054f9e752`** | 新增 `admin/tests/test_r1_review_fixes.py`（14 项测试）+ 调整 `test_w6_lifecycle.py` 一处 R4 响应断言（见 §3 说明） |

范围核验（已实测）：
- `git diff --stat f278b5e..b31222ee4920c248085c61b5984b315054f9e752`：仅 8 个文件，全部位于 `admin/`。
- `git diff --stat 96ec641547880910ec3989c3f797d666291e0067..b31222ee4920c248085c61b5984b315054f9e752 -- pyproject.toml src/`：输出为空（根 `pyproject.toml` 与 `src/icpdf/**` 零改动）。
- `git diff --check`：通过；`node --check admin/src/dsbit_admin/static/app.js`：通过。
- Codeup 推送状态更新（2026-12-26 13:20 后更新）：初审时通过 HTTPS 推送 Codeup 因无凭据失败（原初审报告如实保留该历史记录）；现经 Owner 提供 SSH 公钥确认，已使用本机匹配的 SSH 密钥（`~/.ssh/id_ed25519`）向 Codeup SSH 地址 **`git@codeup.aliyun.com:5f0af04d5fd102f22f6b747c/icpdf-extractor.git`** 以**非强制**方式新建并推送分支 **`feat/dsbit-admin-local-dev-wo03`**。`git ls-remote` 实测该远端分支当前指向 **`b31222ee4920c248085c61b5984b315054f9e752`**（含 `c8c67d9` 与全部初审提交）；Codeup 远端 `main` 保持 `853a80dd664c79ef90baaac53eefb9bbc2155dde` 未变。Reviewer 也可直接从 Codeup SSH 克隆/拉取该分支做独立复审（git bundle 方式继续同时保留）。本次**不改动审核分支已推送历史**。

## 2. 源码恢复方式（供 Reviewer 选择）

### 方式 A：增量 bundle（已随本报告推送至审核仓库，10,202 字节，推荐）

文件：`reviewer_packets/20261226_DSBIT_ADMIN_03_R1/dsbit-admin-wo03-r1.bundle`
SHA-256：`46b6f5b8ac04ce2b0ef81aee70471e6a3fcadd6ff62c81cdc194e3e7076d52bb`
前置依赖：`f278b5ea1908ed403b5b38ae9c1e6d868310b4f7`（Reviewer 初审已通过完整 bundle 本地克隆持有该提交，因此增量 bundle 仅 10 KB，单个普通小提交即可直接推送审核仓库，无需再切 2 MiB 分片）。

在 Reviewer 初审已有的本地仓库克隆（已含 `f278b5e`）中执行：

```bash
git fetch /path/to/dsbit-admin-wo03-r1.bundle feat/dsbit-admin-local-dev-wo03
# 校验 FETCH_HEAD 必须等于 b31222ee4920c248085c61b5984b315054f9e752
git rev-parse FETCH_HEAD
git checkout -b review/dsbit-admin-03-r1 b31222ee4920c248085c61b5984b315054f9e752
git rev-parse HEAD   # b31222ee4920c248085c61b5984b315054f9e752
git log --oneline -4 # b31222e / c8c67d9 / f278b5e / 144b9a0
```

### 方式 B：R1 完整历史 bundle（零前置依赖，供聊天附件直接上传）

因 Reviewer 环境文本读取接口无法从二进制分片还原 bundle，且初审已验证“聊天直接上传完整 bundle 文件”可一次性还原，本次另生成一份含 R1 新提交的完整历史 bundle，**本地路径（未推 GitHub 以避免 47 MB 单 blob 上行断流）**：

- 本地路径：`E:\workspace\.scratch\dsbit-admin-wo03-r1-full-history.bundle`
- 字节数：`49,184,869`（约 46.9 MiB）
- SHA-256：`f31791a2b6db566c39a61fa6d9589b93d8d8f46d86c8cb0bfa846f0fe4934d2f`
- 内容：包含 `HEAD` 与分支 `feat/dsbit-admin-local-dev-wo03` 引用，零前置依赖；已实测裸 `git clone <bundle>` 直接检出 `b31222ee4920c248085c61b5984b315054f9e752`（工作树干净）。

```bash
git clone /path/to/dsbit-admin-wo03-r1-full-history.bundle review-r1
cd review-r1
git rev-parse HEAD   # b31222ee4920c248085c61b5984b315054f9e752
```

### 依赖版本与运行命令（锁定版本，含 `[crypto]` extra）

初审与 R1 自测 `.venv` 实测精确版本：Python `3.13.14`、`fastapi==0.168.5`、`starlette==1.11.2`、`pydantic==2.14.4`、`pydantic-core==2.50.5`、`pyjwt==2.15.1`、`cryptography==51.0.1`、`pytest==9.2.0`、`httpx==0.29.0`、`uvicorn==0.58.0`、`python-multipart==0.0.37`、`anyio==4.16.0`。

安装建议：`pip install "fastapi==0.168.5" "uvicorn==0.58.0" "pydantic==2.14.4" "PyJWT[crypto]==2.15.1" "httpx==0.29.0" "pytest==9.2.0" "python-multipart==0.0.37"`

```bash
cd admin
python -m pytest tests/ -v --tb=short   # 期望 76 passed
python run_local.py                     # 仅绑定 127.0.0.1:8090（可用 DS_ADMIN_PORT 覆盖）
```

## 3. F-01～F-05 逐项修复说明与对应测试

### F-01（P1）R4 身份数据读取隔离（产品读与身份读分开授权）

修改文件：`service.py`、`static/app.js`、`README.md`；测试：`test_r1_review_fixes.py` 前 3 个测试函数（5 个用例）及 `test_w6_lifecycle.py` 断言对齐。

- 新增 `_can_read_identity(principal)`（`roles_have_permission(roles, P_IDENTITY_READ)`；`R1/R2/R3/R5` 有 `identity.read`，`R4` 无）。
- `list_products`：无权限时不返回行级 `mpn_raw/mpn_norm/brand_raw/brand_norm/identity_state` 字段，并显式返回 `identity_fields_included: false`；**若携带 `mpn` 或 `brand` 查询参数直接抛统一 `ForbiddenError()`（403，无 `details`）**，与查询不存在的 MPN/Brand 响应体完全一致（仅 `request_id` 不同），消除通过产品接口间接枚举/探测身份的 oracle；非身份的 `stage` 筛选仍可正常使用。
- `product_detail`：无权限时返回 `identity: null`、`identity_redacted: true`，不泄露 MPN/Brand/确认人/确认时间/冲突说明等；`transitions` 过滤 `submit_identity`/`identity_confirmed` 并给出 `transitions_redacted_count`；`public_visibility` 只保留 `internal_stage_is_L6`、`last_publication_sync`、`present_in_local_public_projection`、`note`，不暴露身份派生的 `identity_confirmed_active` 与 `triple_gate_passed` 内部明细。
- `dashboard`：无权限时 `pending_identity_review` 返回 `None`（前端显示“无身份读取权限”），不泄露待确认身份计数。
- 前端 `app.js`：无 `identity.read` 权限时隐藏 MPN/Brand 筛选输入、清空 `state.prodQuery.mpn/brand`、隐藏产品表格 MPN/Brand/身份状态三列、身份详情块显示权限提示，且不再渲染 `triple_gate_passed` 等门控明细。
- 初审测试调整说明：`test_w6_lifecycle.py` 中 `R4` 执行 `publish` 后原先断言 R4 响应 `public_visibility.triple_gate_passed is True`，该字段按 F-01 属身份派生信息不再向 R4 暴露；现改为断言 R4 响应不含 `identity_confirmed_active` 且 `last_publication_sync == "SYNCED"`、本地投影可见，再用具备 `identity.read` 的 `R5` 查询详情核验 `triple_gate_passed is True`。业务断言强度未降低（原初审 62 项测试仍全部执行并通过）。
- 回归覆盖：R4 列表/详情无身份字段及敏感字符串、无身份 transitions、防 MPN/Brand 探测 oracle（真实与不存在 MPN 返回体除 `request_id` 外逐字节一致）、`stage` 筛选 200、`R1/R2/R3/R5` 仍正常返回完整身份数据、前端静态标记存在性。

### F-02（P1）`local_test_auth_enabled=False` 时本地认证入口全部拒绝

修改文件：`app.py`、`auth.py`、`README.md`；测试：`test_f02_*`（2 项测试）。

- 路由层 `POST /api/auth/local-login`：入口先检查 `settings.local_test_auth_enabled`，为 `False` 抛 `ForbiddenError("本地测试身份认证未启用")`（403）。
- 服务层 `AuthContext.login_local_test()`：查用户与失败计数之前先检查同一开关，关闭即拒绝（直接调用服务层也无法绕过，且失败计数不变）。
- `LocalTestOidcSimulator.exchange_code()`：授权码兑换处同样强制检查 `local_test_auth_enabled`；开关开启时签发的授权码，在关闭开关后也无法通过 `/api/auth/oidc/callback` 换取会话。
- 测试覆盖：开关关闭时 `GET /api/auth/local/test-users`、`POST /api/auth/local-login`（无口令与错误口令）、`POST /api/auth/local/simulate-oidc-code` 全部 403，`failed_login_count` 不变；服务层直接调用抛 `ForbiddenError`；预先签发的授权码在关闭后回调兑换 403；默认开启正常及运行中动态切换开关即时生效。

### F-03（P1）`request_change_review`（L6→L4）生命周期与公开投影一致性

修改文件：`service.py`、`README.md`；测试：`test_f03_*`（2 项测试）。

- 移除原裸调用 `self.projection.apply_effect("archive", ...)` 的独立分支，将 `request_change_review` 并入统一的 `_run_publication_effect(...)`，与发布/暂停/撤回/恢复完全同一套异常捕获、任务登记与对账原则；任务类型为 `CHANGE_REVIEW_EFFECT`。
- 正常成功：本地公开投影移除该 `product_id`，`last_publication_sync="SYNCED"`。
- 投影移除失败：内部阶段保留（已为 L4），`last_publication_sync` 置 `"MISMATCH"`（副作用未成功绝不标 `SYNCED`），任务记录为 `FAILED`，并沿用 fail-safe 兜底策略尝试通过 `"pause"` 移除本地投影；若兜底也失败导致本地投影仍在，`product_detail.public_visibility.present_in_local_public_projection` 与 `/api/reconciliation` 的 `mismatches` 如实反映该公开可见项。
- 对账重试一致性（`resolve_task`）：`CHANGE_REVIEW_EFFECT` 重试执行 `request_change_review` 投影移除，成功后**额外校验本地投影是否确实不存在该 `product_id`**（不存在才置 `SUCCESS` 并恢复 `last_publication_sync="SYNCED"`，同时持久化产品同步状态）；仍异常则保持 `FAILED` + `MISMATCH`。
- 测试覆盖：注入 `request_change_review` 失败 → 内部 L4 + `MISMATCH` + `FAILED` 任务 + 兜底后投影不可见；故障未清除时 `R4` 重试仍 `FAILED`/`MISMATCH`，清除故障后重试 `SUCCESS`/`SYNCED` 且投影不可见；双重故障（`request_change_review` + 兜底 `pause` 均失败）下本地投影仍在但如实显示为可见且 `MISMATCH`、进入 `mismatches` 列表，`R2` 无权 resolve；无故障正常变更重审 `SYNCED` 且投影移除。

### F-04（P2）当前文档版本有效性规则澄清

修改文件：`service.py`、`README.md`；测试：`test_f04_has_valid_doc_checks_current_version_not_historical_versions`（1 项测试）。

- **规则选定并明确**：要求“当前版本有效”——`_has_valid_doc` 现在只检查关联文档 `current_version_id` 所指向的那一个版本的 `version_state == DocumentVersionState.VALID`，不再扫描所有历史版本是否有任意 `VALID`；`_check_review_materials` 报错信息明确写为 `current_version_id 指向版本`。
- `README.md` W6 条目同步写明：文档完整性只看 `current_version_id` 指向的当前版本是否为 `VALID`，历史版本 `VALID` 不计。
- 测试覆盖：v1 `VALID` 关联后新增 v2 `REGISTERED`（`current_version_id` 指向 v2）→ `submit_review` 返回 409 `REQUIRED_DOCUMENT_MISSING`；v2 转为 `VALID` 后提审通过；审核驳回至 L3 后再加 v3 `VALID`（成为当前版本）再次通过。

### F-05（P2）拒绝重复的精确搜索参数

修改文件：`business_api.py`、`README.md`；测试：`test_f05_*`（参数化 5 组 + 纯函数 1 项，共 6 个测试项）。

- 新增 `_param_values`（优先 `params.getlist(name)`，同时兼容 dict 列表/元组/标量值），对 `q`、`brand`、`limit`、`cursor` 统一检查参数值个数：`len > 1` 一律返回 422 `VALIDATION_ERROR`，不再让 `params.get("q")` 静默取最后一个值；`q` 缺失同样 422。
- 测试覆盖：`q=ONE&q=TWO`、`q=ONE&q=ONE`（同值重复也拒绝）、重复 `limit`、重复 `cursor`、重复 `brand` 全部 422 `VALIDATION_ERROR`；纯函数传入 list 值同样拒绝；合法单值查询正常通过（实测 HTTP 200）。

## 4. 实际测试与冒烟结果（真实原始输出）

### 4.1 全量 pytest 回归

- 测试规模：初审 62 项 + R1 新增 `test_r1_review_fixes.py` **14 项** = **76 项**（`test_w6_lifecycle.py` 文件内项数不变，仍为 6 项）。
- 干净克隆复跑（交付复核口径）：
  - 方式：从本地分支路径 `git clone --no-hardlinks -c core.autocrlf=true` 到全新目录，`HEAD` 实测为 `b31222ee4920c248085c61b5984b315054f9e752`，`git status --short` 为空。
  - 环境：Windows，Python `3.13.14`，pytest `9.2.0`（复用同一依赖 `.venv`）。
  - 命令：`python -m pytest tests/ -v --tb=short`，退出码 `0`。
  - 真实结果：**`76 passed, 1 warning in 20.88s`**（唯一 warning 为 Starlette `httpx` TestClient 弃用提示，与初审一致）。
  - 完整原始输出：本目录 `pytest_r1_actual_output.txt`。
- 补充：开发工作区全量 `-v` 运行同为 `76 passed, 1 warning in 21.28s`；初审 62 项单独未删改逻辑（除 §3 F-01 说明的 `test_w6_lifecycle.py` 一处断言适配脱敏字段并改用 R5 核验外）全部保留通过。Reviewer 初审环境（Python 3.13.5、pytest 9.0.2）独立复跑结果以 Reviewer 本机为准。

### 4.2 本地 uvicorn HTTP 冒烟（真实子进程、仅回环 127.0.0.1）

原始记录：`smoke_r1_output.txt`。两个独立 uvicorn 进程均启动、验证并关闭（验证端口关闭确认无残留服务）：

1. 默认实例（`python admin/run_local.py`，`DS_ADMIN_PORT=8098`）：`/api/health` 200；`R4` 登录后产品列表 `identity_fields_included=False`；`R4` 带 `mpn` 查询返回 403；`search-preview?q=ONE&q=TWO` 返回 422、单值 `q` 返回 200。
2. `local_test_auth_enabled=False` 实例（`create_admin_app(AdminSettings(local_test_auth_enabled=False))` 于 `127.0.0.1:8099`）：`/api/auth/local/test-users`、`/api/auth/local-login`、`/api/auth/local/simulate-oidc-code` 三个入口 HTTP 实测全部 **403**。

## 5. 变更范围之外未做事项与真实阻塞

- 未做：生产/预生产部署、真实 Keycloak/OIDC 联调、真实数据库/DDL/迁移、EC 外发、`/evidence` 开发。（Codeup 功能分支推送已于 2026-12-26 改用 SSH 完成，见 §1。）
- 仍未解除的治理状态：WP-A 准入 `BLOCKED`、P0 `1/15`、`G-07` 未豁免。本次交付仅申请 Reviewer 对固定提交 `c8c67d9`（应用）与 `b31222e`（测试）复核 F-01～F-05 及完整测试回归。
