# WO-DSB-ADMIN-03｜Ds Bit Admin 本地开发交付报告（阶段 A～F）

- 工单：`WO-DSB-ADMIN-03`（`OWNER_AUTHORIZED`，2026-12-26，优先级 P0）
- 交付日期：2026-12-26
- 修订记录（R1，2026-12-26）：仅更正测试分布计数笔误——§4.1 与 §5 阶段 B 中 `test_w2_auth_permissions.py` 由“5 项”更正为实际的 **6 项**（各文件实际为 `6/6/6/4/5/6/4/25`，合计 62 项）。本次仅改 `DELIVERY_REPORT.md` 并重算 `SHA256SUMS.txt`；代码提交 `144b9a0`、测试提交 `f278b5e`、增量 `dsbit-admin-wo03.bundle` 与 `pytest_actual_output.txt` **均未改动**（回应 Reviewer 第一轮材料核验反馈）。
- 修订记录（R2，2026-12-26）：为消除 Reviewer 本机未克隆 `icpdf-extractor`（缺前置基线 `96ec641`）导致增量 bundle 无法直接恢复的障碍，提供零前置依赖的完整历史 bundle（49176077 字节，约 47 MB，`SHA-256` = `c3cd9f219f8a7b426bbe35e66df437232e5b98699e52e6c57b982aa2c1f592c8`）。因当前上行链路单 pack 超过约 5 MiB 即被远端断连，该完整 bundle 以 **24 个 2 MiB 分片**（`full_bundle_parts/part-00.part` ～ `part-23.part`）存放，附一键合并与哈希校验脚本 `reassemble_full_bundle.py`。合并后得到的原始完整 bundle 含 `HEAD` 指向 `f278b5e`，已实测裸 `git clone` 直接检出该 SHA 并 `62 passed`。原增量 `dsbit-admin-wo03.bundle` 与代码/测试提交保持完全不变。
- 交付性质：**本地可运行、可重复测试的开发版本**（合成数据、内存存储、模拟 OIDC），**不是生产上线交付，不代表 WP-A 准入通过**。
- 代码分支：`feat/dsbit-admin-local-dev-wo03`（基于 Ds Bit 代码仓库 `icpdf-extractor` 的 `96ec641547880910ec3989c3f797d666291e0067`）
- 独立开发工作区：`E:\workspace\.scratch\dsbit-admin-03-dev`（独立 `.venv`，包全部位于新增 `admin/` 目录）
- 治理与准入边界保持不变：WP-A 仍为 `BLOCKED`、P0 `1/15`、`G-07` 未豁免；21 份 EC 继续保持 `PREPARED_NOT_SENT`（本次未发送任何 EC）；`ede1b4e` 固定基线及 Reviewer `PASS_WITH_DISCLOSURE`（含 `EC-OPS-05` 定稿只保留所选环境域名的外发前规则）未做任何改动。

---

## 1. 仓库与技术栈检查及复用决策（W1 / 环境规则第 1、2 条）

先检查现有仓库再决定，结论如下：

1. **Ds Bit 侧现有代码仓库**：`icpdf-extractor`（Python ≥ 3.12、FastAPI、Pydantic v2、PyJWT、pytest、httpx、uvicorn），已包含冻结 `product.read` v4/v3 模型与只读仓储抽象 `src/icpdf/api/models.py`、`src/icpdf/api/repository.py`（分支 `feat/product-read-wp04-functional-integration-20261224` @ `96ec641`）。
2. **原 R02 规划中的“后台仓库/技术栈未定”约束**：`OD-DSB-ADMIN-04` 选择③暂缓最终部署环境与技术栈；本工单 `WO-DSB-ADMIN-03` 明确授权本地开发并要求“优先复用现有仓库和已存在的技术栈、使用独立开发分支或工作区”。因此在本地开发范围内选定复用上述现有 Python/FastAPI 仓库与技术栈，**不重复搭建独立后端基础设施，也不预先锁定最终生产部署环境**。
3. **前端选型**：同一 FastAPI 进程同源挂载零外部依赖原生 SPA（HTML/CSS/JS `fetch` 调用 REST API），避免引入未经确认或审批的 Node/Next.js 工具链与外部 CDN。
4. **已验收交付零修改**：原主检出 `E:\workspace\icpdf-extractor` 仍停留在其原分支，原有未提交文件保持原样未触碰；根 `pyproject.toml` 与 `src/icpdf/**` **零改动**；代码 100% 位于新增 `admin/` 子目录。

## 2. 提交 SHA 清单与代码获取方式

### 2.1 提交 SHA（均为完整 40 位哈希）

| 用途 | Commit SHA | 说明 |
| --- | --- | --- |
| 基线提交（未改动） | `96ec641547880910ec3989c3f797d666291e0067` | 原仓库 `product.read` WP-04 基线 |
| 应用代码提交（阶段 A～E） | `144b9a0a45312bb3964443f16b29e9c0da3a95bc` | `admin/pyproject.toml`、`run_local.py`、`README.md` 及 `admin/src/dsbit_admin/**`（含后端模块与前端 SPA）；已在干净检出上独立启动验证 |
| 测试提交（阶段 F，分支当前 HEAD） | `f278b5ea1908ed403b5b38ae9c1e6d868310b4f7` | `admin/tests/`（`conftest.py` + 8 个测试文件，共 62 项测试） |

**关于阶段提交方式的如实说明**：工单允许“阶段可以并行开发，但必须满足模块依赖和集成验收要求”。本次开发在独立工作区内按模块并行编写（存储/模型 → 认证/权限/身份/文档/状态机 → 接口/前端 → 测试整合），后端 `app.py` 直接依赖全部 W2–W8 服务，因此**未伪造“逐阶段串行且每个中间提交均可独立通过后续全部测试”的历史**，而是整合为上述两个真实提交；应用代码提交 `144b9a0` 已单独验证可实例化 `create_admin_app()` 并通过 `/api/health`、登录、静态页与产品接口冒烟。

### 2.2 Codeup 推送状态披露与增量 Bundle

- 已尝试对 `origin`（`https://codeup.aliyun.com/5f0af04d5fd102f22f6b747c/icpdf-extractor`）执行**非强制推送** `feat/dsbit-admin-local-dev-wo03`，远端重定向到阿里云账号登录页（`account.aliyun.com/login`），当前环境无 codeup 写凭据，推送失败。**未尝试绕过认证或使用任何外部凭据。**
- 代码同时保留在独立本地分支（路径见文首），并打包为 bundle 在本目录提供（`SHA256SUMS.txt` 记录所有分片与轻量增量 bundle 的 SHA-256）：

1. **完整历史 bundle 分片（推荐，零前置依赖，可直接恢复成原始完整 bundle）**：`full_bundle_parts/part-00.part` ～ `part-23.part`（每片 2 MiB，共 24 片；合计 49176077 字节）。合并后为完整 bundle（SHA-256 = `c3cd9f219f8a7b426bbe35e66df437232e5b98699e52e6c57b982aa2c1f592c8`），含完整提交历史与 `HEAD` 引用，**不要求本地预先存在 `96ec641`，也不需要 Codeup 访问权限**。
2. **轻量增量 bundle**：`dsbit-admin-wo03.bundle`（约 91 KB，SHA-256 `658de3427cf098a1a835b433a8e928f53602bfa0d21849dc3ac2b5c18b78b42d`），仅含上述 2 个新增提交，前置依赖 `96ec641`。

> 分片原因（如实披露）：本环境到 GitHub 的 SSH 上行带宽约 80–160 KiB/s 且单 pack 在约 5 MiB 处被对端断开，47 MB 单 blob 无法一次 push 成功（未对远端做任何强推或历史改写；远端分支从 `0094615` 起逐提交快推）。分片后每次 push 仅传输 2 MiB，稳定送达，Reviewer 合并后字节与原始完整 bundle 完全一致。

**方式 A（完整 bundle，无需任何既有克隆）——在本目录执行：**

```bash
# 方法 A1：用随附脚本一键合并 + 自动核对 SHA-256
python reassemble_full_bundle.py

# 方法 A2（或手工拼接）：Git Bash / Linux 用 cat；Windows CMD 用 copy /b
# cat full_bundle_parts/part-*.part > dsbit-admin-wo03-full-history.bundle

# 然后直接克隆（无需任何远端或基线仓库），自动检出 f278b5ea1908ed403b5b38ae9c1e6d868310b4f7
git clone dsbit-admin-wo03-full-history.bundle dsbit-admin-wo03-src
cd dsbit-admin-wo03-src
git rev-parse HEAD
git cat-file -t 144b9a0a45312bb3964443f16b29e9c0da3a95bc
```

**方式 B（增量 bundle，已有含 `96ec641` 的克隆）**：

```bash
git bundle verify dsbit-admin-wo03.bundle
git fetch dsbit-admin-wo03.bundle feat/dsbit-admin-local-dev-wo03:refs/remotes/bundle/dsbit-admin-wo03
git checkout -B verify-dsbit-admin-03 f278b5ea1908ed403b5b38ae9c1e6d868310b4f7
```

---

## 3. 一条可重复的本地启动与测试流程

依赖准备（若新环境无现成 venv；本次在独立工作区使用 Python 3.13.14 创建 `.venv` 并用 `uv pip install` 安装了 `fastapi==0.168.5`、`uvicorn`、`pydantic==2.14.4`、`PyJWT[crypto]`、`pytest==9.2.0`、`httpx`、`python-multipart`）：

```bash
python -m venv .venv
.venv/Scripts/python.exe -m pip install fastapi uvicorn "pydantic>=2.7" "PyJWT>=2.8,<3" pytest httpx python-multipart
```

启动本地后台（仅监听回环地址）：

```bash
python admin/run_local.py
# 浏览器打开 http://127.0.0.1:8090/ ；接口文档 http://127.0.0.1:8090/api/docs
# 默认使用 8090 端口，可用 DS_ADMIN_PORT=8091 覆盖；非回环 bind_host 会被配置层拒绝。
```

执行自动化测试：

```bash
cd admin
../.venv/Scripts/python.exe -m pytest tests/ -v
```

本地测试身份（无密码存储、无真实凭据）：`admin_sys`(R1)、`prod_mgr`(R2)、`prod_rev`(R3)、`pub_mgr`(R4)、`viewer`(R5)。页面支持一键测试会话登录与完整“模拟 OIDC 授权码（含 `state` 与一次性 `code`）”登录两种流程；测试口令框输入 `fail` 可模拟认证失败。

## 4. 实际测试与运行验证结果（真实执行记录）

### 4.1 自动化测试实跑结果

| 运行环境 | Commit SHA | 结果 | 耗时 |
| --- | --- | --- | --- |
| 开发工作区 `.venv`（首次全绿） | `f278b5e` 工作树 | **62 passed, 1 warning** | 21.08s |
| `autocrlf=true` 全新临时 worktree 干净检出 | `f278b5ea1908ed403b5b38ae9c1e6d868310b4f7` | **62 passed, 1 warning** | 18.23s |
| 开发工作区复跑（原始输出保存于本目录 `pytest_actual_output.txt`） | `f278b5ea1908ed403b5b38ae9c1e6d868310b4f7` | **62 passed, 1 warning** | 21.77s |

唯一 warning 为 Starlette 当前版本自带的 `httpx` / `httpx2` 弃用提示（第三方库内部提示，与业务代码无关）。

测试分布（8 个测试文件，共 62 项）：

- `test_w1_skeleton_and_static.py`（6 项）：健康检查/元信息/安全响应头、回环绑定强校验（拒绝 `0.0.0.0` 与内网非回环 IP）、静态页与脚本样式可访问、无外部 CDN、无分类/价格/库存筛选控件、统一异常信封、422 不回显敏感原始输入、未捕获异常 500 不泄露堆栈/密码/内网地址且 `category="system"`。
- `test_w2_auth_permissions.py`（6 项）：R1～R5 权限矩阵逐模块验证（含 `R4` 无身份读权限 `D06 M03`、`R1` 无产品写/审核/发布）、越权 403 响应不区分对象存在性、`R3`+`R4` 同账号合并拒绝（409 `R3_R4_SEPARATION_CONFLICT`）、防自我改角色/自我停用、OIDC `state` 与一次性授权码防重放、角色变更/停用立即撤销全部会话、令牌自带 `scope`/`roles` 声明被忽略、`mfa_verified=false` 与非 `admin` Client 令牌拒绝、并发会话上限 2 撤销最旧、空闲 900s/绝对 3600s 超时（注入时钟测试）、连续 5 次失败锁定 300s、登出撤销会话。
- `test_w3_products.py`（6 项）：`mpn_raw` 逐字保留（含首尾空格原样保存）、控制字符/空白/额外字段 422、重复 MPN 409 提示与显式覆盖及归档后不再提示、精确 MPN 查询与分页边界、分类/价格/库存/包装/sort/facets 参数 400 `UNSUPPORTED_FILTER` 与多值 Brand/MPN 拒绝、`L1/L3` 外禁止直接改基础字段与 `expected_version` 乐观锁、幂等键重放不新增记录。
- `test_w4_identity.py`（4 项）：提交规范化绑定 `normalizer_version` 且**绝不自动 CONFIRMED**（进入内部 `PENDING_REVIEW`）、`PENDING_BRAND` 补 Brand 流程与非法 MPN 判 `INVALID`、OD-DSB-ADMIN-03 唯一性仅作用于 `CONFIRMED` 且 `active=true`（非确认身份撞键不自动判冲突也不自动合并；确认撞键返回 409 `IDENTITY_UNIQUENESS_CONFLICT` 且原记录不被改动；非 active 的已确认记录释放键位）、冲突标记与 `INVALIDATE` 裁决、CONFIRMED 身份禁止直接驳回。
- `test_w5_documents.py`（5 项）：文档元数据与指纹（不含任何证据内容字段）、跨文档相同 SHA-256 指纹提示、文档版本状态转换矩阵与原因必填（含 `R2/R4` 撤回标记权限）、绝不自动设 `PRIMARY`（默认 `SUPPORTING`；手动 `PRIMARY` 必须填依据原因）、多文档关联/解绑与重复关联拒绝、文档撤回后停止本地公开投影并标记 `MISMATCH` 且**不静默改生命周期阶段**。
- `test_w6_lifecycle.py`（6 项）：D03 合法全链路流转与非法流转拒绝不改数据、本地完整性规则（无 `VALID` 文档不能 `L3→L4`/发布，正式清单未冻结）、审核驳回需原因+二次确认、撤回 `confirm_impact=true` 与 `PERMANENT_RECALL` 禁恢复、`OPERATOR_HOLD` 仅可 `L8→L4` 申请重审（绝不 `L8→L6`）、**全量 5 角色 × 9 阶段归档矩阵穷举测试（45 个组合）**、身份未确认或冲突未裁决审核通过被拦、发布对账故障注入下 `MISMATCH` 不显示已生效及 `R4` 重试恢复/重试仍失败、撤回同步失败 fail-safe 移除本地公开投影。
- `test_w7_audit.py`（4 项）：审计接口仅 `append/query`（无 update/delete 方法）且事件模型 `frozen=True`、口令/Token/密钥/Cookie/evidence 键名自动 `<redacted>`、`AUD-ADM-001`～`007`/`009`/`010` 事件实际触发核对、审计查询自身产生 `AUD-ADM-009` 留痕、响应体不含 Bearer Token、`source_ip=None` 默认不记、`R1/R5` 查全部而 `R2/R3/R4` 仅查本人操作。
- `test_w8_business_api_and_integration.py`（25 项，含参数化用例）：`product.read` 适配直接复用 `ProductReadResponse` 与 `ProductReadRepository` 接口、非双 CONFIRMED 携带 `uid` 的非法响应判 503 fail-closed 且不入缓存、TTL 内正常命中缓存而 TTL 过期后上游超时**绝不回退过期缓存**、上游未找到抛 404 与默认未配置传输 503 `category="system"`、OD-WPA-04 搜索参数守卫 21 组参数化用例（禁 `*`/`%` 通配、禁多 Brand、禁分类/Package/Stock/Price/sort/facets、未知参数拒绝、`limit` 1..50、`cursor` 白名单且不限制 `synth:` 前缀）、公开搜索只出三重门控通过的条目且剥离内部标记、`AdminStore` 接口隔离与 `save_all` 快照回滚验证、`/evidence` 各路径均 404、端到端主管理流程（创建→身份→确认→关联文档→提审→审核→发布→公开检索→暂停→恢复→撤回→申请恢复重审）及流转/审核/发布记录数量核对。

### 4.2 真实进程级 HTTP 冒烟结果

通过 `subprocess` 启动真实 `python admin/run_local.py`（`uvicorn` 监听 `127.0.0.1:8090`）后实测：

- `GET /api/health` → 200，`{"status": "ok", "environment": "local-synthetic", ...}`
- `GET /` 与 `/static/app.js`、`/static/styles.css` → 200（前端脚本另经 `node --check` 语法检查通过）
- `GET /api/auth/oidc/login-url` → 200 → `simulate-oidc-code` → `POST /api/auth/oidc/callback` 全部 200
- 携带该会话 Token `POST /api/products` → 201（生成 `PRD-...`），`GET /api/products` → 200 且 `total=1`
- `GET /api/business-api/search-preview?q=SMOKE&category=x` → 400 `UNSUPPORTED_FILTER`
- `GET /evidence` → 404
- 冒烟结束后子进程正常终止，端口释放。

## 5. 阶段 A～F 对照表（代码、变更说明、测试结果、SHA、未完成项）

| 阶段 | 对应 W 范围与变更说明 | 自动化测试（实跑结果） | 对应 Commit SHA | 未完成项 / 真实阻塞 |
| --- | --- | --- | --- | --- |
| **A 骨架** | W1：`admin/pyproject.toml`（独立包与 pytest `pythonpath`）、`config.py`（回环强校验、OIDC 独立 Client 配置）、`errors.py`（统一 `business/system/auth` 错误信封）、`app.py` 中间件与安全响应头、`static/index.html`+`styles.css`（登录页、主框架、按权限导航、统一异常提示条/弹窗）、`run_local.py`（一条命令启动） | W1 测试 6 项全过；干净 worktree 单独检出 `144b9a0` 启动冒烟通过 | `144b9a0a45312bb3964443f16b29e9c0da3a95bc`（代码）<br>`f278b5ea1908ed403b5b38ae9c1e6d868310b4f7`（测试） | 无本地阻塞；最终生产部署形态不在本工单决定 |
| **B 登录权限** | W2：`auth.py`（OIDC 本地模拟器、一次性授权码、`.invalid` issuer、MFA 与 `client_kind` 断言、会话超时/并发/锁定/撤销、`HTTPBearer` 集成）、`permissions.py`（D06 矩阵、R3/R4 禁合并）、用户/角色/启停接口 | W2 测试 6 项全过（权限、越权一致性、会话策略、防自我提权全覆盖） | 同上两个 SHA | 真实 Keycloak 部署、Client 注册与凭据属未授权真实环境操作，本地用受控模拟替代 |
| **C 产品主档与身份** | W3：`service.py` 产品创建/编辑/查重/分页/乐观锁/禁用筛选守卫；W4：Brand 单选、MPN 原文保留与 `normalizer.py` 版本化规范化接口（本地替身 `LOCAL-STUB-NORM-v1`）、人工复核/补 Brand/冲突裁决、`CONFIRMED`+`active` 唯一性、`pbk1` 不伪造；前端产品主档、详情、身份队列页 | W3 测试 6 项 + W4 测试 4 项全过 | 同上两个 SHA | 正式 MPN 规范化规范（EC-DSB-06 系列）与 `pbk1` 编码规则未冻结，本地显式使用标注替身且不生成伪 `pbk1` |
| **D 文档与生命周期** | W5：文档元数据与版本状态机、SHA-256 指纹重复提示、关联/解绑（默认 `SUPPORTING`、手动 `PRIMARY` 需依据、绝不自动主文档）、文档撤回/失效公开投影重评估；W6：`WF_SPECS` 12 动作 `L1`～`L9` 状态机、精确归档矩阵、三重门控发布、撤回类型与恢复规则、发布对账任务与 `MISMATCH`；前端文档、操作弹窗、对账页 | W5 测试 5 项 + W6 测试 6 项（含 45 格归档矩阵）全过 | 同上两个 SHA | 正式资料完整性清单与撤回分类官方枚举未冻结（本地规则与 `WithdrawalKind` 已明确标为本地/内部口径） |
| **E 审计与 Business API 边界** | W7：`audit.py` 追加写接口、`frozen` 事件、键名脱敏、前后值 diff、角色查询范围、保留期/IP 不自行设定；W8：`business_api.py`（复用 `ProductReadResponse` 与 `ProductReadRepository` 的适配器、校验后短缓存与重新校验、fail-closed、`OD-WPA-04` 查询参数守卫、公开投影端口）；前端审计查询与 Business API 边界验证页 | W7 测试 4 项 + W8 适配/守卫测试全过 | 同上两个 SHA | 上游 `product.read` 未真实联通（未授权真实环境）；搜索契约 v1 未冻结；`AUD-ADM-008` 为预留事件枚举 |
| **F 集成测试与交付** | 集成测试 62 项（含端到端全流程、存储回滚、无 `/evidence`）、真实 `uvicorn` 进程冒烟、`README.md` 运行说明与边界清单、增量 bundle 与本交付报告 | 全量 62/62 通过（干净检出复跑亦 62/62）；真实进程冒烟通过 | `f278b5ea1908ed403b5b38ae9c1e6d868310b4f7`（代码+测试完整树）；审核交付 commit 见推送记录 | 代码仓库 Codeup 无写凭据，分支推送被拒（详见 §2.2，已通过 bundle 完整提供提交） |

## 6. 工单禁止事项与验收边界核对

| 禁止/约束项 | 实际执行结果 |
| --- | --- |
| 生产或预生产部署、真实环境操作 | 未执行；服务仅绑定 `127.0.0.1`（代码层拒绝非回环 IP） |
| 真实凭据配置、真实 Keycloak 部署/Client 注册 | 未执行；OIDC issuer 使用保留 `.invalid` 域名，测试 JWT 使用每进程内存随机临时密钥 |
| 真实业务数据导入、真实 DB / 旧站 MySQL 连接、真实 DDL/迁移/备份恢复 | 未执行；仅依赖接口隔离的纯内存 `InMemoryAdminStore`，无数据库驱动与 SQL 执行 |
| 对外服务发布、发布真实 Business API | 未执行；`/api/business-api/*` 仅为登录后本地边界验证预览接口，带 `local_only_notice` |
| 对外发送 EC 确认函 | 未发送；21 份 EC 保持 `PREPARED_NOT_SENT` |
| 开发或暴露 `/evidence` / 公开原始证据 | 未开发；所有 `/evidence` 路径返回 404；文档模型不含证据内容字段；审计含 `evidence` 键名自动脱敏 |
| 修改已验收既有交付 | 未修改；代码在原仓库全新 `admin/` 目录、全新分支，审核报告在全新 `20261226_DSBIT_ADMIN_03/` 目录 |
| 本地功能通过等同于 WP-A 准入通过 | 严格未等同；页眉、工作台与元信息持续显示 WP-A `BLOCKED`（P0 `1/15`，`G-07` 未豁免） |
| 分类树/分类筛选、价格/库存筛选 | 模型无相关字段（`extra="forbid"` 注入即 422），前端无相关控件，查询参数命中直接 400 |
| 低置信度 MPN 自动确认、自动合并身份、自动指定主文档 | 代码层杜绝；相关测试逐项断言未确认、未合并、未自动设 `PRIMARY` |

## 7. 本目录文件清单

- `DELIVERY_REPORT.md`：本报告（不含自哈希）
- `pytest_actual_output.txt`：交付前最后一次全量 pytest 原始输出（62 passed）
- `dsbit-admin-wo03.bundle`：轻量增量 git bundle（SHA-256 `658de342…`，未变；前置依赖 `96ec641`）
- `full_bundle_parts/part-00.part` ～ `part-23.part`：完整历史独立 bundle 的 2 MiB 分片（合并后 SHA-256 = `c3cd9f219f8a7b426bbe35e66df437232e5b98699e52e6c57b982aa2c1f592c8`）
- `reassemble_full_bundle.py`：一键合并分片并强制校验上述完整 SHA-256 的脚本（纯标准库）
- `SHA256SUMS.txt`：目录内上述所有文件（含 `.gitattributes` 与各分片，不含 `SHA256SUMS.txt` 自身）的 SHA-256 清单
- `.gitattributes`：`* -text`（确保跨平台分片与哈希文件字节完全一致）
