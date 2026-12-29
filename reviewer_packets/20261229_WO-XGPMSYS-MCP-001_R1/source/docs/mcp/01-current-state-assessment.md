# 1. xgPmSys 现状评估报告（MCP 接入前盘点）

- 工单：`WO-XGPMSYS-MCP-001`
- 盘点基线：Git 提交 `713d3ac07078d93a1ff9f4dd5a391fb2719c770b`（`main`）
- 盘点日期：2026-12-29
- 方法：只读阅读仓库源码、SQL 结构与本地运行配置；未修改 Morrishk、Ds Bit 源码或数据库，未修改 xgPmSys 历史业务数据。

## 1.1 系统与运行环境

| 项目 | 现状 |
| --- | --- |
| 框架 | FastAPI + SQLAlchemy + PyMySQL |
| 数据库 | MySQL 5.7.26，主机 `127.0.0.1:3306` |
| 主库 | `xgpmsys`（InnoDB / utf8mb4_unicode_ci） |
| 测试库 | `xgpmsys_test`（pytest 使用） |
| 隔离集成库 | `xgpmsys_mcp_it`（本轮 MCP 写入联调使用） |
| 默认本地服务 | `http://127.0.0.1:8000` |
| 认证方式 | 登录返回 HMAC-SHA256 签名 Token；支持 HttpOnly Cookie `xgpmsys_token` 与 `Authorization: Bearer` |
| 前端 | 原生 HTML/CSS/JS 单页应用，由 FastAPI 静态托管 |

## 1.2 REST API 盘点（接入前）

FastAPI OpenAPI 共 26 个路径（24 个业务 API 路径 + `/` + `/favicon.ico`），覆盖：

- 健康检查、登录/登出/当前用户、枚举与角色权限说明；
- 项目 CRUD、项目成员、模块 CRUD；
- 功能点列表/详情/新增/编辑/删除（含项目、模块、状态、优先级、合同范围、关键词过滤）；
- 工单列表/详情/新增/编辑/删除、处理日志、附件上传下载；
- 用户与角色管理。

**已有能力可复用**：项目/模块/功能点/工单查询接口均已存在，且带有统一角色校验和标准响应结构，可直接作为 MCP 只读工具的底层接口，无需新建读取接口。

**接入前缺口**：

1. 没有受控的 Agent 同步预览接口与幂等导入接口；
2. 没有 MCP 专用只读/写入服务账号与角色，原有 `developer` 可写工单，权限粒度过大；
3. 没有同步批次与逐条证据持久化表；
4. 没有 MCP Server 进程与 Agent 侧工具封装、审计脱敏、写入开关、读写凭据分离；
5. 后端 `get_current_user` 读取身份时 **优先 Cookie，其次 Bearer**：同一 `httpx.Client` 先登录只读账号再登录写入账号时，Cookie 会覆盖写入 Bearer。MCP 客户端因此必须按读/写分离独立 HTTP 客户端并在登录后清空 Cookie（未修改 `app/deps.py`，避免影响既有 Web 登录行为）。

## 1.3 鉴权与权限现状

- 密码：PBKDF2-SHA256 加盐哈希存储于 `sys_user.password_hash`。
- Token：`app/security.py` 使用 HMAC-SHA256 签名，前端既可用 Cookie 也可用 Bearer。
- 角色（接入前）：`admin`、`manager`、`developer`、`viewer`。
- 权限代码集中在 `app/constants.py`，角色权限采用固定映射；`require_roles` 对 `admin` 自动放行。
- 原有写权限边界：项目管理允许 `manager`；工单写操作允许 `developer`；用户管理仅 `admin`。没有“只能同步功能点、不能操作工单 Owner 验收”的窄权限角色。

**本轮新增角色与账号**（仅 `scripts/init_db.py` 幂等创建）：

| 用户名 | 角色 | 权限 |
| --- | --- | --- |
| `mcp_reader` | `mcp_reader` | 只读查询 + 同步预览 |
| `mcp_writer` | `mcp_writer` | 只读查询 + 同步预览 + 同步导入（仅 `admin` 与 `mcp_writer` 可调用导入） |

说明：账号密码必须来自 `.env` 环境变量（空值、模板占位符或读写同密码会导致 `init_db.py` 失败退出），不在文档中记录明文；`viewer` 仍不能预览/导入，`manager` 可预览但不能导入，`mcp_reader` 不能导入。后端另有 `system_config.mcp_sync_enabled` 写入门禁，新建库默认关闭，需显式开启后 `mcp_writer/admin` 才能导入。

## 1.4 数据模型与约束

接入前 12 张表：`sys_user`、`sys_role`、`sys_user_role`、`project`、`project_module`、`function_point`、`work_order`、`work_order_function`、`work_order_log`、`work_order_attachment`、`project_member`、`system_config`。

关键约束：

- `project.code` 全局唯一；
- `project_module(project_id, code)` 唯一；
- `function_point(project_id, function_code)` 唯一，`function_point.module_id` 外键；
- `work_order` 工单号 `WO-YYYYMMDD-0001` 自动生成；`owner_acceptance_status` 与开发 `status` 分离；
- `work_order_function(work_order_id, function_point_id)` 唯一。

本轮新增 2 张表（共 14 表）：

| 表 | 用途 |
| --- | --- |
| `mcp_sync_batch` | 同步批次头：`batch_no`、`idempotency_key` 唯一、`source`、`agent`、`client_id`、操作人、计数、`request_sha256`、`summary_json`、时间戳 |
| `mcp_sync_item` | 同步条目：`batch_id` 外键、条目序号、功能点定位、`action`、`changed_fields_json`、`before_json`、`after_json`、来源/评估状态、证据 `url/sha256/note/captured_at` |

## 1.5 事务与幂等现状

- 现有业务写接口在单个 SQLAlchemy Session 中完成写入并 `commit()`；
- `scripts/import_seed.py` 具备初始化导入的幂等性（按功能编号跳过，支持 `--refresh-source`），但它面向文件种子导入，不是通用 Agent 同步接口；
- 现有系统没有请求级幂等键、冲突整批回滚、同步前后快照与证据审计。

**设计结论**：

1. 复用现有 REST API 读取能力，不重构既有业务路由；
2. 仅新增 2 个必要 REST 接口：`POST /api/mcp/sync/preview`（只读）与 `POST /api/mcp/sync/import`（写入）；
3. 新增 `mcp_sync_batch` / `mcp_sync_item` 与 `mcp_reader` / `mcp_writer` 角色及服务账号；
4. MCP Server 独立进程（stdio），通过 httpx 调用 REST API，不连接 MySQL；
5. 同步只处理 `function_point` 元数据与证据，严格禁止修改 `owner_confirmed`、工单 `owner_acceptance_status`，禁止写入 `evaluation_status=已验收`。

## 1.6 是否足够支撑 MCP

**结论：部分足够，需要补充受控同步接口与专用账号后可支撑。**

- 查询类工具所需 REST 接口全部已有，可直接复用；
- 写入类工具缺少最小权限、幂等、证据与 Owner 验收隔离机制，若不补充而直接暴露现有功能点写接口，Agent 可修改不属于同步范围的字段，且无请求级幂等与同步证据；
- 本轮按最小变更补齐上述缺口，未做无关重构。

## 1.7 接入前主库数据基线

- 项目 1（`MORRISHK_DSBIT`）、模块 3、功能点 128（34 / 46 / 48）、工单 38；
- 角色 4、用户 4；
- **本轮实施后主库**：表 14、角色 6、用户 6；项目 1、模块 3、功能点 128、工单 38 保持不变；`mcp_sync_batch=0`、`mcp_sync_item=0`（未在主库执行写入联调）。
- **主库变更授权记录说明（R1 更正）**：主库新增的 2 表、2 角色、2 服务账号与 `mcp_sync_enabled` 配置属于此前实施对主库的结构/账号变更；在现有 `WO-XGPMSYS-MCP-001` 授权文字中没有单独明确列出的主库 schema/服务账号变更批准记录。该事项保留 Owner 授权范围判断，不写成已获批准，也不由实施方或 Reviewer 补签；本轮修订不修改主库 schema、账号或历史业务数据。
