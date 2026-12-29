# 4. MCP Server 安装和启动说明

## 4.1 前置条件

- Windows + PowerShell 7（或任意可运行 Python 3.13 的本机环境）
- 项目目录：`E:\workspace\xgPmSys`（如路径不同，替换命令中的绝对路径）
- Python 虚拟环境：`E:\workspace\xgPmSys\.venv`
- MySQL 5.7 已在本机运行（默认 `127.0.0.1:3306`）
- xgPmSys REST API 已在本机回环地址启动（默认 `http://127.0.0.1:8000`）
- 依赖安装：MCP 依赖已写入 `requirements.txt`（`mcp>=1.9,<2`），安装命令：

```powershell
cd E:\workspace\xgPmSys
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

> 本工单不执行生产部署、公网开放或远程 Push；仅本地使用。

## 4.2 环境变量配置

从 `.env.example` 复制 `.env`（已有 `.env` 则直接编辑），至少确认以下配置。**不要把真实 `.env` 提交到 Git，也不要在文档/工单中写真实密码。**

| 变量 | 用途 | 示例/说明 |
| --- | --- | --- |
| `XGPMS_DATABASE_URL` | 后端数据库（仅后端使用，MCP Server 不读取） | `mysql+pymysql://root:root@127.0.0.1:3306/xgpmsys?charset=utf8mb4` |
| `XGPMS_MCP_READER_PASSWORD` | `scripts/init_db.py` 创建/校准 `mcp_reader` 账号的密码 | 替换为本地强密码 |
| `XGPMS_MCP_WRITER_PASSWORD` | `scripts/init_db.py` 创建/校准 `mcp_writer` 账号的密码 | 替换为本地强密码，且与只读密码不同 |
| `XGPMS_API_BASE_URL` | MCP Server 访问的 REST 地址 | 仅允许 `http://127.0.0.1:8000` / `localhost` / `::1` |
| `XGPMS_MCP_READ_USERNAME` | MCP 只读账号 | 默认 `mcp_reader` |
| `XGPMS_MCP_READ_PASSWORD` | MCP 只读账号密码 | **与 `XGPMS_MCP_READER_PASSWORD` 保持一致** |
| `XGPMS_MCP_WRITE_USERNAME` | MCP 写入账号 | 默认 `mcp_writer` |
| `XGPMS_MCP_WRITE_PASSWORD` | MCP 写入账号密码 | **与 `XGPMS_MCP_WRITER_PASSWORD` 保持一致**；不能与只读账号/密码相同 |
| `XGPMS_MCP_ENABLE_WRITE` | 写入总开关 | 默认 `0`（关闭）；仅需要 `sync_import` 时设 `1` |
| `XGPMS_MCP_CLIENT_ID` | 写入批次记录的客户端标识 | 如 `zcode-local-agent` |
| `XGPMS_MCP_AUDIT_LOG` | 审计日志路径（相对项目根或绝对路径） | 默认 `logs/mcp_audit.jsonl` |
| `XGPMS_MCP_HTTP_TIMEOUT` | 可选，HTTP 超时秒数 | 默认 `20` |

## 4.3 初始化/升级数据库（幂等）

对主库 `xgpmsys` 执行（不会改动既有项目/模块/功能点/工单数据）：

```powershell
cd E:\workspace\xgPmSys
.\.venv\Scripts\python.exe scripts\init_db.py
```

脚本会幂等补齐：

- 新增表 `mcp_sync_batch`、`mcp_sync_item`（表总数 14）；
- 角色 `mcp_reader`、`mcp_writer`；
- 账号 `mcp_reader`、`mcp_writer`（密码来自 `XGPMS_MCP_*ER_PASSWORD` 环境变量）；
- 配置项 `mcp_sync_enabled`。

> 如果只想联调、不想在主库产生测试数据，请像本轮一样使用独立隔离库（例如 `xgpmsys_mcp_it`）并设置 `XGPMS_DATABASE_URL` 指向它，再跑 `init_db.py` 与 `import_seed.py`。

## 4.4 启动 xgPmSys REST API

```powershell
cd E:\workspace\xgPmSys
.\.venv\Scripts\python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 8000
```

健康检查：

```powershell
Invoke-WebRequest -UseBasicParsing http://127.0.0.1:8000/api/health
```

（也可直接执行项目根目录 `start.ps1`，它会幂等初始化、导入种子并启动 8000 服务。）

## 4.5 启动 MCP Server

MCP Server 使用 **stdio** 传输，通常由 Agent 宿主作为子进程启动；也可在终端做启动自检：

```powershell
cd E:\workspace\xgPmSys
.\.venv\Scripts\python.exe E:\workspace\xgPmSys\mcp_server\server.py
```

- 正常时在 stderr 打印：`[xgPmSys MCP] stdio server starting; api=http://127.0.0.1:8000; read_user=mcp_reader; write_enabled=False`，随后等待 stdin 的 MCP JSON-RPC 消息；
- stdout 仅用于 MCP 协议，不要向 stdout 输出日志或调试信息；
- 若 `XGPMS_API_BASE_URL` 不是回环地址，启动立即报错退出；
- 按 `Ctrl+C` 结束。

## 4.6 使用官方 SDK 客户端做联调（推荐验证方式）

准备一个隔离 API 服务（端口 8011）+ 隔离库 `xgpmsys_mcp_it` 后执行：

```powershell
cd E:\workspace\xgPmSys
.\.venv\Scripts\python.exe scripts\mcp_smoke_client.py `
  --api-base-url http://127.0.0.1:8011 `
  --output docs\mcp\evidence\mcp_smoke_result.json
```

脚本会以官方 `mcp` Python SDK stdio 客户端启动 `mcp_server/server.py`，读取本地 `.env` 中的 MCP 服务账号密码，完成 8 个工具发现、只读查询、预览、首次导入、重复导入幂等回放、更新、REST/MCP 一致性、关闭写入开关拒绝写入、审计脱敏共 30 项断言。

> 该脚本会向目标 API 所连接的数据库写入测试功能点 `MCP-IT-001` 与测试工单 `WO-20261229-0001`；**不要对生产库或未经授权的主库执行**。

## 4.7 关闭写入 / 开启写入

- 默认关闭：`.env` 中 `XGPMS_MCP_ENABLE_WRITE=0`。此时所有只读工具和 `sync_preview` 可用，`sync_import` 在 MCP 侧直接拒绝并审计 `denied`；
- 需要导入时：设置 `XGPMS_MCP_ENABLE_WRITE=1`，并确认读写账号不同、写账号密码已配置；建议只在隔离环境或明确授权的本地同步场景开启；
- 修改 `.env` 后需重新启动 MCP Server 进程（配置在进程启动时加载）。

## 4.8 常见问题

| 现象 | 处理 |
| --- | --- |
| 启动报 `XGPMS_API_BASE_URL 仅允许本机回环地址` | 将 `XGPMS_API_BASE_URL` 改为 `http://127.0.0.1:PORT`（或 `localhost`/`::1`） |
| 调用返回 `MCP 只读服务账号未配置` / `身份认证失败` | 检查 `.env` 中 `XGPMS_MCP_READ_USERNAME/PASSWORD` 与 `init_db.py` 使用的 `XGPMS_MCP_READER_PASSWORD` 一致，且数据库已执行初始化 |
| 返回 `MCP 写入工具未授权` | 确认 `XGPMS_MCP_ENABLE_WRITE=1` 并重启 MCP Server |
| 返回 `REST API 拒绝访问（HTTP 403）` | 检查账号角色：写入需 `mcp_writer`（或 `admin`），预览需 `mcp_reader/mcp_writer/manager/admin` |
| Agent 未发现 MCP Server | 检查 Agent 配置中 `command` 是否为 Python 绝对路径、`args` 是否为 `server.py` 绝对路径、cwd 是否项目根；查看 MCP Server stderr |
| 重启后写入仍被拒绝 | `.env` 是启动时读取；确认启动 MCP Server 的宿主环境传入的 `XGPMS_MCP_ENABLE_WRITE` 已更新 |