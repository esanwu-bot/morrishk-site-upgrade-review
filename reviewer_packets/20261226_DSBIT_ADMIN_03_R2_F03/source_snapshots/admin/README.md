# Ds Bit Admin 本地开发版（WO-DSB-ADMIN-03）

状态：`OWNER_AUTHORIZED`（仅限本地开发）· 环境标签：**本地隔离环境 · 合成数据（非生产）**

> **边界声明**：本版本仅证明后台本地功能可运行、可测试，**不代表生产上线授权，也不代表 WP-A 准入通过**（WP-A 仍为 `BLOCKED`，P0 `1/15`，`G-07` 未豁免）。不连接真实 Keycloak/OIDC Provider、真实数据库/旧站 MySQL，不执行真实 DDL/迁移，不配置真实凭据，不开发或暴露 `/evidence`，不对外发送 EC 确认函。

## 1. 技术栈与复用说明

先检查后决定，复用 Ds Bit 现有 `icpdf-extractor` 仓库技术栈（Python ≥ 3.12 + FastAPI + Pydantic v2 + PyJWT + pytest/httpx/uvicorn）：

- **包位置**：`admin/`（独立包名 `dsbit_admin`，自带 `admin/pyproject.toml`；**不修改根 `pyproject.toml`、不修改已验收 `src/icpdf/**`**）。
- **直接复用现有冻结模型与仓储接口**：
  - `icpdf.api.models.ProductReadResponse`（`product.read` 冻结契约 8 字段模型，含“非双 CONFIRMED 时 `uid`/`pbk1` 必须为 null”校验）；
  - `icpdf.api.repository.ProductReadRepository` / `ProductNotFoundError`（只读仓储接口抽象，通过 `RepositoryProductReadTransport` 适配）。
- **存储隔离**：所有持久化读写通过 `dsbit_admin.store.AdminStore` 接口；默认实现为纯内存 `InMemoryAdminStore`（带锁与 `save_all` 快照回滚）。当前**零数据库驱动、零 SQL、零外部连接**。
- **前端**：由同一 FastAPI 进程同源提供零外部依赖的原生 SPA（`static/index.html`、`styles.css`、`app.js`），不引入未经确认的 Node/Next.js 构建链。

## 2. 一条命令启动与测试

以下命令在**独立开发工作区根目录**（本仓库根）执行；虚拟环境位于该工作区的 `.venv`（已含 `fastapi`、`uvicorn`、`pydantic`、`PyJWT`、`pytest`、`httpx`）。

```bash
# Windows Git Bash / PowerShell 对应路径：
# .venv\Scripts\python.exe admin/run_local.py
python admin/run_local.py
```

- 打开 `http://127.0.0.1:8090/`（强制仅监听回环地址 `127.0.0.1`；非回环 IP 会被配置校验直接拒绝）。
- 接口文档（本地开发自文档）：`http://127.0.0.1:8090/api/docs`。
- 修改端口（可选）：`DS_ADMIN_PORT=8091 python admin/run_local.py`。

运行自动化测试：

```bash
# 在仓库根目录执行（pyproject 位于 admin/ 下）
cd admin
../.venv/Scripts/python.exe -m pytest tests/ -v
```

## 3. 本地测试身份与 OIDC 模拟

固定种子测试用户（无任何真实密码存储）：

| 角色 | 本地用户名 | 职责边界摘要 |
| --- | --- | --- |
| R1 系统管理员 | `admin_sys` | 用户/角色/本地配置管理、归档 L1/L8、审计全量受控查询；**无**产品写/身份确认/审核/发布权限 |
| R2 产品管理员 | `prod_mgr` | 产品主档写、身份提交/补 Brand/标记冲突、文档管理；**无**身份确认/审核/发布权限；归档 L1/L2/L5/L7/L8 |
| R3 产品审核员 | `prod_rev` | 身份确认/驳回/冲突裁决、审核通过/驳回；**无**发布/撤回/产品写权限；不可归档；与 R4 禁同账号合并 |
| R4 发布管理员 | `pub_mgr` | 发布/暂停/撤回/恢复、对账任务重试与人工处理、文档撤回联动标记；**无**产品写与身份读权限（D06 M03）；不可归档 |
| R5 只读人员 | `viewer` | 只读查看 + 审计受控查询 |

登录方式（页面提供两种）：

1. **本地测试身份会话**：选择测试身份直接登录（在口令框输入 `fail` 可模拟一次认证失败，连续 5 次锁定 300 秒）。受 `local_test_auth_enabled` 开关强制约束：关闭时测试身份列表、本地登录接口、`AuthContext.login_local_test()` 及模拟授权码签发/兑换均拒绝（403）。
2. **模拟 OIDC 授权码流程**：`login-url` 生成随机 `state` → 本地模拟器签发一次性 `code`（120s 有效、一次性） → `callback` 换取内部会话 Bearer Token。模拟 JWT 强制校验 `mfa_verified=true` 与 `client_kind="admin"`（MFA 由身份服务统一执行；非本后台 Client 令牌禁入）。Bearer Token 仅以 SHA-256 哈希存于内存会话表。

会话与权限规则：

- 会话绝对超时 3600s、空闲超时 900s、默认并发上限 2（超限撤销最旧会话）、停用/改角色立即撤销该用户全部会话。
- 权限映射**忽略令牌内的 `scope`/`roles` 声明**，每请求按 `sub` 实时读取服务端 `AdminUser.roles`；角色变更立即生效。
- 禁止自我改角色与自我停用；无权限访问统一返回固定 403 体（不区分对象是否存在，不泄露 details）。

## 4. W1～W8 实现要点

- **W1**：独立入口、登录页、主框架、按权限生成的导航、统一异常信封 `{"error": {code, message, category, request_id, details?}}`（区分 `business` / `system` / `auth`，422 不回显原始输入值，500 不泄露堆栈/路径）。
- **W2**：见上节 OIDC/会话/权限矩阵实现。
- **W3**：产品 CRUD、MPN 原始值逐字保留、重复 MPN 提示（409 `SIMILAR_PRODUCT_EXISTS` 附相似记录，可显式 `allow_similar_duplicate` 覆盖；归档产品不再触发）、乐观锁 `row_version` / `expected_version`（`STALE_VERSION`）、MPN 精确查询 + Brand 单值 + 阶段筛选 + 分页、明确空态/异常态。**无分类树/分类筛选、无价格/库存/Package 筛选**（查询带这些键返回 400 `UNSUPPORTED_FILTER`）。
- **W4**：Brand 单值展示；`mpn_raw` 永不被覆盖，`mpn_norm`/`brand_norm` 绑定 `normalizer_version`；状态含内部 `PENDING_REVIEW`（明确标注为内部工作流状态，不冒充对外冻结枚举）；绝不自动确认或合并；人工确认/驳回/裁决须原因 + `confirm=true`；唯一性仅约束 `CONFIRMED` 且 `active=True` 的 `(mpn_norm, brand_norm)`（冲突 409 `IDENTITY_UNIQUENESS_CONFLICT`）；`product_business_key` 因编码未冻结始终为 `None`。**产品接口同样执行身份读取隔离**（R1 修订）：无 `identity.read` 权限的角色（R4）在产品列表/详情中不返回 `identity` 对象、`mpn_*`/`brand_*`/`identity_state` 字段及身份流转明细，也不能用 MPN/Brand 查询参数探测（403 统一响应），前端同步隐藏对应列与输入。
- **W5**：文档元数据 + SHA-256 指纹（同指纹跨文档提示）、版本状态转换矩阵（`REGISTERED/VALID/SUPERSEDED/INVALIDATED/WITHDRAWN/ARCHIVED`，失效/撤回须原因）；多对多关联默认 `SUPPORTING`，无权威排序不自动设 `PRIMARY`（手动指定 `PRIMARY` 须填依据原因）；文档撤回/失效触发公开投影重评估（本地投影撤下 + `MISMATCH` + `REEVALUATE_DOC` 任务，不静默改生命周期阶段）；**无 `/evidence`**，文档模型不含任何证据内容字段。
- **W6**：完整实现 D03 `L1`～`L9` 与 12 个生命周期动作（`WF_SPECS`）的角色/来源阶段/原因/二次确认守卫；归档严格按角色×阶段矩阵；审核通过要求身份 `CONFIRMED`+`active` 且无未裁决冲突，文档完整性只看各关联文档 `current_version_id` 指向的当前版本是否为 `VALID`（历史版本 `VALID` 不计）；发布/恢复须过三重门控（可在配置中标注本地规则调整）；变更重审 `request_change_review`（`L6→L4`）的公开投影移除与发布/暂停/撤回共用同一副作用与对账机制（`CHANGE_REVIEW_EFFECT`），失败保留内部阶段、置 `MISMATCH`、任务 `FAILED` 并尝试 fail-safe 兜底移除；撤回须 `confirm_impact=true`，区分 `OPERATOR_HOLD`（可申请 `L8→L4` 重审）与 `PERMANENT_RECALL`（禁止恢复申请），绝不直接 `L8→L6`；公开生效失败保留内部阶段、置 `last_publication_sync="MISMATCH"`、任务 `FAILED`，绝不显示“已生效”；对账支持 `retry` / `manual_resolved`（仅 R4，原因+二次确认+审计，重试后核验本地投影可见性与期望一致才置回 `SYNCED`）。**公开读取路径二次防护（R2 修订）**：公开搜索（`/api/business-api/search-preview`、`projection.search_public`）与公开详情读取（`projection.get_public`）在读取时实时校验当前产品必须处于 `L6` 且 `last_publication_sync == "SYNCED"` 且通过三重门控，任一不满足即不返回（即使底层投影因双重故障残留未删成功）；`contains_public` 与详情 `present_in_local_public_projection` 保留底层物理残留事实（不伪称撤下成功），并另给 `publicly_readable` 字段标明公开查询实际是否可读；`manual_resolved` 不自动清除 `MISMATCH`，恢复公开可读须重试成功并核验一致。
- **W7**：追加写审计接口仅暴露 `append`/`query`，事件模型 `frozen=True`；敏感键（password/token/secret/authorization/cookie/evidence 等）自动替换为 `<redacted>`；前后值仅记录变化字段 diff；覆盖 `AUD-ADM-001`～`010`（其中 `008` 为 API Client 预留枚举，`009` 审计查询自身留痕，`010` 配置变更）；`R1`/`R5` 查全部，`R2`/`R3`/`R4` 仅查本人操作；`audit_retention_days=None`、`record_source_ip=False` 均不提供配置入口。
- **W8**：`ProductReadAdapter` 仅缓存通过严格校验的响应、每次命中重新校验；上游超时/异常/契约不符一律 fail-closed 抛 503 `UPSTREAM_UNAVAILABLE`（`category="system"`），上游明确不存在抛 404，**不回退 Mock、不伪造空结果、不返回过期缓存**；未注入 transport 时默认 `_UnconfiguredTransport` 同样 fail-closed。查询参数守卫按 OD-WPA-04 拒绝分类/包装/库存/价格/排序/facets（400）与未知参数（400），`q` 仅精确 MPN（禁通配），`brand` 单值，`limit` 1..50，`cursor` 不透明可打印 ASCII（不限制 `synth:` 前缀）；`q`/`brand`/`limit`/`cursor` 重复传参一律拒绝（422 `VALIDATION_ERROR`），不静默取最后一个值。

## 5. 未完成项与真实阻塞项（不属本工单本地可解决范围）

| 项 | 当前本地处理 | 真实阻塞/外部依赖 |
| --- | --- | --- |
| 正式 MPN 规范化规则（EC-DSB-06 系列） | 显式标注 `LOCAL-STUB-NORM-v1` 替身，通过 `MpnNormalizer` 协议可注入正式实现 | 正式规范化规范/测试向量未经外部确认冻结 |
| `product_business_key`（pbk1）编码规则 | 保持 `None` 并在界面显示未冻结，不伪造编码 | pbk1 编码规则未冻结 |
| 正式资料完整性清单与部分内部枚举 | 本地默认 `require_valid_doc_for_review=True`（可本地配置）；`PENDING_REVIEW`、`WithdrawalKind` 标为内部工作流分类 | 正式字段清单/撤回分类枚举需上游冻结确认 |
| 持久化数据库方案与 DDL/迁移 | 通过 `AdminStore` 接口隔离，当前为纯内存合成实现 | 数据库选型/部署方案未获本工单授权，禁止执行真实 DDL/迁移/连接 |
| 真实 Keycloak / OIDC Client 注册与可信代理链 | 本地模拟器 + `.invalid` issuer + 临时内存密钥；`source_ip` 默认不记 | 真实身份服务 Client 注册、凭据与代理链属于真实环境配置（未授权） |
| 审计保留期 | 固定 `None`，接口不可改 | 合规/法务保留策略未决定 |
| `product.read` 上游真实联通与搜索契约 v1 | 仅书面冻结 `product.read` 8 字段模型适配 + 本地投影预览（标 `local_only_notice`） | 上游接口未联通；搜索契约 v1 尚未冻结；WP-A 实施授权未下发（`BLOCKED`） |
