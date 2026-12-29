# 贤戈项目管理系统 · xgPmSys

基于 **FastAPI + MySQL 5.7** 的轻量项目管理平台，面向 Morrishk、Ds Bit 及后续项目统一管理：

```text
项目 Project → 模块 Module → 功能点 FunctionPoint → 工单 WorkOrder
```

- 功能点是长期业务需求，一个模块可有 **N 个功能点**（0 个也可以先存在）。
- 工单是完成功能点的具体开发、修复、优化、测试、部署任务。
- 一个功能点可关联多个工单，一个工单也可关联多个功能点。
- **Owner 验收状态与 Agent 开发状态分开记录，互不覆盖。**
- 第一版不做甘特图、工时统计、自动派单、审批流，聚焦四件事：功能有地方登记、功能状态清楚、开发工作有工单和执行记录、交付有提交 SHA / 测试结果 / Owner 验收结果。

---

## 1. 快速启动

### 前置条件

- Windows + PowerShell 7
- Python 3.13（项目使用 `.venv` 已安装全部依赖）
- MySQL 5.7 已运行：`127.0.0.1:3306`，`root / root`（本地既有环境）
- `mysql.exe` / `mysqldump.exe`：`D:\phpstudy_pro\Extensions\MySQL5.7.26\bin\`

### 一键启动

```powershell
cd E:\workspace\xgPmSys
.\start.ps1
```

或双击 `start.bat`。启动脚本会依次执行（均为幂等操作）：

1. 如缺少 `.venv` 则创建并安装 `requirements.txt`；
2. `scripts\init_db.py`：创建 `xgpmsys` 数据库、14 张表、角色（含 `mcp_reader` / `mcp_writer`）、默认账号和系统配置；
3. `scripts\import_seed.py`：导入 `docs/seed/` 下三份清单；
4. 启动 Uvicorn：`http://127.0.0.1:8000/`，API 文档：`http://127.0.0.1:8000/docs`。

### 手动分步执行

```powershell
cd E:\workspace\xgPmSys
.\.venv\Scripts\python.exe scripts\init_db.py
.\.venv\Scripts\python.exe scripts\import_seed.py
.\.venv\Scripts\python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 8000
```

### 本地默认账号

| 用户名 | 密码 | 角色 | 能力 |
| --- | --- | --- | --- |
| admin | `XgPm@2026` | 系统管理员 | 全部功能，含用户管理、删除工单 |
| manager | `XgPm@2026` | 项目经理 | 项目/模块/功能点/工单管理 |
| developer | `XgPm@2026` | 开发/执行 | 创建和编辑工单、日志、附件、交付、验收记录 |
| viewer | `XgPm@2026` | 只读成员 | 只读查看 |

> 默认密码可通过 `.env` 的 `XGPMS_DEFAULT_PASSWORD` 调整；仅用于本地开发环境，上线前必须更换。登录页提供四个初始账号的快捷填充按钮。

---

## 2. 数据库设计

数据库：`xgpmsys`（MySQL 5.7.26，显式 `utf8mb4 / utf8mb4_unicode_ci`，所有表 `ENGINE=InnoDB`）。
结构已导出至 [`sql/schema.sql`](sql/schema.sql)。

| 表 | 用途 | 关键点 |
| --- | --- | --- |
| `sys_user` | 用户与登录信息 | PBKDF2-SHA256 密码哈希，状态 1/0，最近登录时间 |
| `sys_role` | 角色 | `admin` / `manager` / `developer` / `viewer` |
| `sys_user_role` | 用户角色关系 | 唯一约束 `(user_id, role_id)` |
| `project` | 项目 | 编号唯一、负责人、状态、进度、起止日期 |
| `project_module` | 项目模块 | `(project_id, code)` 唯一；允许 0 个功能点 |
| `function_point` | 模块下的功能点 | 功能编号、名称、描述、所属项目/模块、优先级、规范状态、合同范围、验收标准、版本、原始状态/来源文件/章节、Owner 确认、排序 |
| `work_order` | 开发工单 | 工单号、标题、描述、项目/模块、类型、优先级、执行 Agent、负责人、开发状态、计划/完成日期、分支、提交 SHA、测试结果、Reviewer 结果、**Owner 验收状态/备注/验收时间** |
| `work_order_function` | 工单与功能点多对多 | 唯一约束 `(work_order_id, function_point_id)` |
| `work_order_log` | 工单状态及处理记录 | 创建、状态变更、Owner 验收变更、字段更新、关联变更、附件上传、评论 |
| `work_order_attachment` | 工单附件/交付包/测试报告 | 保存原始文件名、本地存储路径、大小、SHA-256、分类、说明 |
| `project_member` | 项目成员 | `(project_id, user_id)` 唯一，项目内角色 |
| `system_config` | 系统配置 | 键值对 |
| `mcp_sync_batch` | MCP 同步批次 | 幂等键唯一、来源/执行方/客户端、计数、请求 SHA-256、响应摘要 |
| `mcp_sync_item` | MCP 同步条目 | 每条功能点的动作、变更字段、前后快照、来源/评估状态、证据 URL/SHA-256 |

> MCP 同步相关表仅记录受控同步批次与证据；不修改 Owner 验收状态，不允许导入 `已验收` 或 `owner_confirmed`。

### 核心枚举

- 功能点状态：`未实现 / 开发中 / 待测试 / 已实现 / 已验收 / 暂停`
- 优先级：`P0 / P1 / P2 / P3`
- 工单类型：`开发 / 修复 / 优化 / 测试 / 部署`
- 工单开发状态：`待处理 / 进行中 / 待审核 / 待验收 / 已完成 / 阻塞 / 取消`
- Owner 验收状态（独立字段）：`NOT_SUBMITTED / PENDING / OWNER_ACCEPTED / OWNER_ACCEPTED_WITH_DISCLOSURE / OWNER_REJECTED`
- 项目状态：`规划中 / 进行中 / 暂停 / 已完成 / 已归档`；模块状态：`启用 / 停用`
- 进度权重（仅平台统计辅助口径）：未实现 0、开发中 30、待测试 60、已实现 80、已验收 100、暂停 0。

---

## 3. 三份清单种子导入

### 源文件（同时保留原始内容，作为导入源归档）

位于 `docs/seed/`：

| 文件 | 对应模块 | 功能点数 |
| --- | --- | --- |
| `Morrishk独立站功能清单.md` | `Morrishk 独立站`（`MORRISHK_SITE`） | 34 |
| `DsBit功能清单.md` | `Ds Bit`（`DSBIT`） | 46 |
| `Morrishk对接DsBit开发清单.md` | `Morrishk-Ds Bit 对接`（`MORRISHK_DSBIT_INTEGRATION`） | 48 |
| **合计** | 项目 `MORRISHK_DSBIT`：`Morrishk + Ds Bit 产品数据系统` | **128** |

### 解析与保留口径

- `scripts/seed_parser.py` 针对 pandoc 定宽表格按**东亚显示宽度**（全角计 2，半角计 1）切片，正确处理多行折行、紧凑无空行表格、`\[ \]` 复选框。
- 原样保留：`function_code`（M/D/I 原编号）、`name`、`source_status`（原始状态全文）、`acceptance_criteria`（验收要点）、`source_file`、`source_section`。
- 规范 `status` 为**保守辅助映射**，用于筛选与统计；原始状态仍以 `source_status` 为准：
  - 含未授权/未纳入/首期排除/首期未确认/延后/非默认能力 → `暂停`；
  - 含待现场验收/待现场核验/待验收/待真实联调 → `待测试`；
  - 含“部分”/阶段性/持续工作 → `开发中`；
  - 含已接受/已由 Owner 接受/已实现/已有交付/已有本地 Admin 交付/已有本地环境 → `已实现`；
  - 含阶段性登记/追溯/隔离候选/本地测试基线等 → `待测试`；
  - 其余仅规划、设计、待确认、待核验 → `未实现`。
- **不自动标记「已验收」**，也不将规划功能自动标记为已实现。
- `in_contract` 推断口径：包含“是否纳入合同待确认”章节的 5 个功能点设为 `NULL`（待确认）；“后续扩展（不属于默认首期）”的 6 个功能点设为 `0`；其余为 `1`。
- `priority` 默认 `P2`，`owner_confirmed` 依据源复选框，三份清单均为 `0`（未勾选）。
- 导入脚本幂等：已存在功能编号跳过；`--refresh-source` 可刷新来源派生字段（不删除工单关联）。

### 导入结果（当前库）

| 模块 | 功能点数 | 未实现 | 开发中 | 待测试 | 已实现 | 已验收 | 暂停 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Morrishk 独立站 | 34 | 21 | 2 | 6 | 4 | 0 | 1 |
| Ds Bit | 46 | 25 | 8 | 7 | 3 | 0 | 3 |
| Morrishk-Ds Bit 对接 | 48 | 35 | 0 | 4 | 0 | 0 | 9 |
| **合计** | **128** | **81** | **10** | **17** | **7** | **0** | **13** |

完整导入报告（含每个模块源文件 SHA-256、功能编号列表、状态分布）见 `docs/seed/import_report.json`。

---

## 4. 功能与界面

单页应用（原生 HTML/CSS/JS，无外部 CDN 依赖），入口 `http://127.0.0.1:8000/`：

- **登录 / 退出**：HttpOnly Cookie 会话（`xgpmsys_token`），同时支持 `Authorization: Bearer`。
- **项目概览**：项目/模块/功能点/工单统计，功能点状态分布，项目进度，工单状态与 Owner 验收独立统计，模块功能概览。
- **项目与模块**：项目列表、新建/编辑项目、项目详情、成员管理、模块新增/编辑/删除（有功能点的模块禁止删除）、项目工单列表。
- **功能点**：按项目/模块/状态/优先级/合同范围/关键词筛选；新增/编辑/详情；详情展示来源文件、章节、原始状态全文、验收要点与关联工单；支持从功能点直接新建关联工单。
- **开发工单**：筛选、新建（多选关联功能点、按项目自动过滤）、详情、编辑；开发状态与 Owner 验收独立操作；交付信息（分支、推送 SHA、测试结果、Reviewer 结果）；处理记录时间线与手动备注；附件/测试报告/交付包上传下载并记录 SHA-256。
- **用户与角色**：用户列表、角色权限说明；仅管理员可新建/编辑用户、分配角色、启停账号、重置密码。

界面按钮按角色权限显隐，**后端接口同时校验权限**，只读账号直接访问 URL 或调用写接口仍返回 403。

---

## 5. API 概览

完整交互式文档：`/docs`（Swagger UI）与 `/openapi.json`。

| 方法 | 路径 | 权限 | 说明 |
| --- | --- | --- | --- |
| GET | `/api/health` | 公开 | 服务与 MySQL 版本 |
| POST | `/api/auth/login` | 公开 | 登录并设置 Cookie |
| POST | `/api/auth/logout` | 登录 | 退出 |
| GET | `/api/auth/me` | 登录 | 当前用户与角色 |
| GET | `/api/meta/options` | 登录 | 枚举、角色与权限说明 |
| GET | `/api/users` / `/api/roles` | 登录 | 用户/角色列表 |
| POST/PATCH | `/api/users` `/api/users/{id}` | admin | 用户管理 |
| GET | `/api/dashboard` | 登录 | 概览统计 |
| GET/POST | `/api/projects` | 读：登录；写：manager+ | 项目列表/创建 |
| GET/PATCH | `/api/projects/{id}` | 读：登录；写：manager+ | 项目详情（含模块、成员）/编辑 |
| POST/PATCH/DELETE | `/api/projects/{id}/members` `/api/project-members/{id}` | manager+ | 项目成员 |
| GET/POST | `/api/projects/{id}/modules` | 读：登录；写：manager+ | 模块列表/创建 |
| PATCH/DELETE | `/api/modules/{id}` | manager+ | 编辑/删除模块 |
| GET | `/api/function-points` `/api/function-points/{id}` | 登录 | 功能点筛选列表/详情（含关联工单） |
| POST/PATCH/DELETE | `/api/function-points` `/api/function-points/{id}` | manager+ | 功能点管理（已关联工单不可删） |
| GET | `/api/work-orders` `/api/work-orders/{id}` | 登录 | 工单筛选列表/详情（含日志、附件） |
| POST/PATCH | `/api/work-orders` `/api/work-orders/{id}` | developer+ | 新建/编辑工单；状态变更与 Owner 验收变更自动记日志 |
| DELETE | `/api/work-orders/{id}` | admin | 删除工单（仅管理员） |
| POST | `/api/work-orders/{id}/logs` | developer+ | 添加处理记录 |
| POST/GET | `/api/work-orders/{id}/attachments` | 读：登录；写：developer+ | 附件列表/上传 |
| GET | `/api/attachments/{id}/download` | 登录 | 下载附件 |
| POST | `/api/mcp/sync/preview` | `mcp_reader` / `mcp_writer` / `manager` / `admin` | MCP 同步只读预览（不写库） |
| POST | `/api/mcp/sync/import` | `mcp_writer` / `admin` | MCP 同步幂等导入（批次级事务、冲突 409 整批回滚） |

### 关键业务规则

- 功能编号在项目内唯一；模块编号在项目内唯一；项目编号全局唯一；工单号自动生成 `WO-YYYYMMDD-0001`。
- 创建/编辑工单时校验关联功能点存在且属于工单所属项目。
- 工单状态变为 `已完成` 且未填实际完成日期时自动补当天日期。
- Owner 验收状态变更时服务端记录 `owner_accepted_at`（验收通过/带披露通过/不通过），重置为未提交/待验收时清空。
- 工单日志记录：`created`、`status_changed`、`owner_acceptance_changed`、`functions_linked`、`updated`、`attachment_added`、用户评论 `comment`。
- 附件上传大小默认 20MB，可配置 `XGPMS_MAX_UPLOAD_BYTES`；存储目录 `uploads/<work_order_id>/`，下载时做路径越界校验。
- MCP 同步只允许导入 `function_point`，按 `(project_id, function_code)` 匹配；`source + agent + 规范化 items` 生成 SHA-256 幂等键，重复请求回放原批次；`owner_confirmed` / `owner_acceptance_*` 等字段被请求模型拒绝，`evaluation_status=已验收` 被阻断。

---

## 6. 目录结构

```text
E:\workspace\xgPmSys
├─ app/
│  ├─ main.py              # FastAPI 入口：路由注册、静态资源、异常处理
│  ├─ config.py            # 环境配置
│  ├─ database.py          # SQLAlchemy engine / Session / Base
│  ├─ models.py            # 14 张表 ORM 模型（含 MCP 同步批次/条目）
│  ├─ constants.py         # 状态、优先级、角色、权限、进度权重
│  ├─ schemas.py           # Pydantic 请求模型
│  ├─ security.py          # PBKDF2 密码、HMAC-SHA256 签名 Token
│  ├─ deps.py              # 认证与角色依赖
│  ├─ services.py          # 进度、序列化、日志、编号、校验服务
│  ├─ mcp_sync.py          # MCP 同步预览/导入/幂等/证据服务
│  ├─ routers/             # auth / projects / modules / functions / work_orders / users / meta / mcp
│  ├─ static/              # index.html + app.css + app.js（管理后台 SPA）
│  └─ templates/           # 预留目录
├─ mcp_server/             # 独立 MCP Server（FastMCP stdio，经 REST API 访问）
├─ docs/seed/              # 三份原始清单 Markdown + import_report.json
├─ docs/mcp/               # MCP 现状评估、架构、工具、安装、Agent 配置、测试报告与证据
├─ scripts/
│  ├─ init_db.py           # 建库、建表、角色、默认账号、配置
│  ├─ seed_parser.py       # 三份 pandoc 清单解析与状态映射
│  ├─ import_seed.py       # 幂等导入与导入报告
│  └─ mcp_smoke_client.py  # 官方 MCP SDK stdio 客户端端到端联调
├─ sql/schema.sql          # MySQL 5.7 表结构导出（14 表）
├─ tests/                  # pytest + TestClient 自动化测试（使用独立 xgpmsys_test 库）
├─ uploads/                # 附件本地存储目录
├─ .env / .env.example     # 本地配置样例
├─ requirements.txt
├─ start.ps1 / start.bat   # 一键启动
└─ README.md
```

---

## 7. 自动化测试与验收

### 测试命令

```powershell
cd E:\workspace\xgPmSys
.\.venv\Scripts\python.exe -m pytest -q tests\test_api.py
```

- 测试使用独立数据库 `xgpmsys_test`（不会触碰主库 `xgpmsys`）与 `tests/_uploads` 上传目录。
- 覆盖：健康检查、认证、只读账号权限拒绝、角色边界、项目/模块/功能点 CRUD 与进度计算、工单完整生命周期、Owner 验收与开发状态分离、日志、附件上传下载与 SHA-256、筛选查询、校验错误、用户管理、三份清单解析结果。

### 已执行验收

- MySQL 5.7.26：`xgpmsys` 建库成功，14 张表均为 `InnoDB + utf8mb4_unicode_ci`。
- 种子导入：128 个功能点完整入库（34 / 46 / 48），原编号、原始状态、验收要点完整保留，`已验收=0`。
- 后端测试：`16 passed`（pytest；含 API、MCP 同步权限/幂等/冲突与 MCP 安全单元测试），日志见 `tests/pytest_output.txt`。
- MCP 端到端联调：官方 MCP Python SDK stdio 客户端对隔离库 `xgpmsys_mcp_it`（API `http://127.0.0.1:8011`）完成 8 个工具发现与调用，30 项断言全部通过；结果见 `docs/mcp/evidence/mcp_smoke_result.json`，审计日志见 `logs/mcp_smoke_audit.jsonl`。写入联调只在隔离库执行，主库历史业务数据未改动。
- 主库 `xgpmsys` 新增 2 张 MCP 同步表、2 个角色与 2 个服务账号；未改动既有项目/模块/功能点/工单历史数据。

---

## 8. MCP 接入

详见 [`docs/mcp/README.md`](docs/mcp/README.md)。核心约定：

- 固定链路：`Agent（ZCode / Gemini 等）→ MCP Server（stdio）→ xgPmSys REST API → MySQL`，MCP 不直接操作 MySQL。
- 8 个工具：`project_list`、`module_list`、`feature_list`、`feature_get`、`workorder_list`、`workorder_get`、`sync_preview`（只读）；`sync_import`（写入，需 `XGPMS_MCP_ENABLE_WRITE=1` 且读写账号分离）。
- 启动：

```powershell
E:\workspace\xgPmSys\.venv\Scripts\python.exe E:\workspace\xgPmSys\mcp_server\server.py
```

- Agent 配置示例见 `docs/mcp/agent-config.example.json`；真实本地测试账号密码从 `.env` 读取，`.agents/mcp.json` 已忽略、不提交。
- 安全边界：仅允许回环 API 地址；不提供任意 SQL、文件读写或代码执行工具；审计 JSONL 递归脱敏；不允许 Agent 修改 Owner 验收结论。

---

## 9. 边界与说明

- 本系统不包含：甘特图、工时统计、自动派单、审批流、消息通知、生产部署与远程推送。
- 本项目为 `xgPmSys` 独立本地应用，`xgpmsys` 库与其他既有数据库（如 `morrishk_admin_test`、`morris`）完全隔离，不修改任何既有数据库或账号权限。
- `.env` 为本地开发配置（MySQL root/root、默认密钥），不应直接用于生产；生产化需单独配置最低权限数据库账号、强随机 `XGPMS_SECRET_KEY`、HTTPS 与反向代理。
- 附件当前存本地 `uploads/`，尚未接入对象存储；删除工单时会同步清理对应附件文件。
- 主库当前含历史工单（38 条，初始化前既有数据），未在本次 MCP 工单中修改或清理。
- MCP 工单（WO-XGPMSYS-MCP-001）仅本地提交，不执行远程 Push、生产部署或公网开放；本地 `8011` 联调服务为临时隔离服务，交付后已停止。
