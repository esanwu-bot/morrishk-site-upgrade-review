# PREFLIGHT_REPORT — WO-DSBIT-ADMIN-OAUTH-N6-C-LOCAL-INTEGRATION-01 工单 REV4

| 项目 | 结果 |
|---|---|
| 执行时间（Asia/Shanghai） | 2027-01-01（本轮执行） |
| 执行依据 | 工单 REV4（`OWNER_ACCEPTED_WITH_DISCLOSURE`）+ Owner `GRANTED` A-1、A-2、A-3、A-4 |
| Owner 授权状态 | A-1 `GRANTED`、A-2 `GRANTED`、A-3 `GRANTED`、A-4 `GRANTED`；A-5～A-11 `NOT_GRANTED` |
| A-4 授权时序门 | 通过：A-4 已在本轮任何可能触发 PostgreSQL 连接/审计写入的 A-2/A-3 步骤开始前获得 Owner 明确授权 |
| Preflight 只读边界 | 未连接 PostgreSQL、未执行 SQL、未读取凭据内容、未访问 Keycloak Admin REST、未启动/停止任何服务 |

## 1. 工作区与 Git 基线

| 检查项 | 实测结果 | 是否符合 |
|---|---|---|
| worktree | `E:\workspace\.scratch\dsbit-readiness-01-admin` | 是 |
| 分支 | `feat/wo-dsbit-readiness-01-n5-runtime-config` | 是 |
| HEAD | `54ed51f3dfa3d46fb11e2c0a162bd6efdf0ed97b` | 是（N5 基线） |
| `git status --short` | ` M admin/src/dsbit_admin/admin_oidc.py`；`?? admin/tests/test_n6b_oidc_failure_paths.py` | 是（仅 N6-B 两文件） |
| `git diff --stat` | `admin_oidc.py`：28 insertions(+), 18 deletions(-) | 是 |
| `admin_oidc.py` SHA-256 | `d7025fc43d25ae8bb3f8f85135b92b187548a75cc3e4581903fe82eabb32bd06` | 是（与工单 REV4 记录一致） |
| `test_n6b_oidc_failure_paths.py` SHA-256 | `6808c1243615776b70c4e297450cc6e9e9ca33f0f9274d5e0b9b90aa53cffa86` | 是（与工单 REV4 记录一致） |
| 文件元数据（只读） | `admin_oidc.py` size=26546 mtime=2027-01-01 17:26:17；`test_n6b_oidc_failure_paths.py` size=9142 mtime=2027-01-01 17:26:26 | 已记录 |

## 2. 端口与进程状态

| 目标 | 状态 | 说明 |
|---|---|---|
| `127.0.0.1:5432` | LISTENING，PID 4948（`[::1]:5432` 同 PID） | PostgreSQL 运行中；Preflight 未连接 |
| `127.0.0.1:8081` | 未监听 | Keycloak 未运行，需 A-1 启动 |
| `127.0.0.1:8090` | 未监听 | Admin 未运行，需 A-2 启动 |
| `127.0.0.1:8092` | 未监听 | 无其他本地 Admin |
| `127.0.0.1:8000` | 未监听 | xgPmSys 未运行（本工单不操作） |
| `java.exe` 进程数 | 0 | Keycloak 当前未运行 |

## 3. Keycloak 安装目录与既有 H2 数据目录（只读元数据确认）

| 检查项 | 实测结果 |
|---|---|
| Keycloak 安装目录 | `E:\workspace\keycloak-local\keycloak-26.8.4` 存在 |
| `kc.bat` 实际路径 | `E:\workspace\keycloak-local\keycloak-26.8.4\bin\kc.bat` 存在（size=7827，mtime=2026-12-21 07:53:02） |
| 路径披露 | 工单 REV4 A-1 写“工作目录 `E:\workspace\keycloak-local\keycloak-26.8.4` + 命令 `kc.bat ...`”；实测 `kc.bat` 位于该目录下 `bin\kc.bat`。本轮按工作目录 `E:\workspace\keycloak-local\keycloak-26.8.4` 执行 `bin\kc.bat start-dev --http-host=127.0.0.1 --http-port=8081 --db=dev-file`，参数与 REV4 完全一致，未修改任何配置。 |
| 既有 H2 数据目录 | `E:\workspace\keycloak-local\keycloak-26.8.4\data` 存在；含 `h2\` 与 `transaction-logs\` |
| H2 主数据文件元数据 | `data\h2\keycloakdb.mv.db` 存在，size=2859008，mtime=2027-01-01 14:39:38（仅记录元数据，未打开/修改/删除/重建/迁移/清理） |
| H2 trace 文件元数据 | `data\h2\keycloakdb.trace.db` 存在，size=137950，mtime=2027-01-01 01:42:47 |
| 配置目录元数据 | `conf\keycloak.conf`、`conf\cache-ispn.xml` 存在（未读取或修改配置内容） |

## 4. 配置与凭据文件存在性（仅元数据，未读取内容）

| 文件 | 状态 | 读取授权边界 |
|---|---|---|
| `E:\workspace\keycloak-local\secrets\dsbit-admin-login.secret` | 存在，size=86 | 仅允许由 Admin BFF 进程按路径读取；TRAE 测试进程不得读取内容（A-3/A-5） |
| `E:\workspace\keycloak-local\secrets\n4-test-user.txt` | 存在，size=138 | 仅允许测试进程内存读取 `prod_mgr` 密码/TOTP 材料（A-3）；不打印/不落盘 |
| `E:\workspace\keycloak-local\secrets\admin-password.txt` | 未检查、未读取 | A-11 `NOT_GRANTED`，禁止读取 |

## 5. Python 环境与依赖

| 项目 | 结果 |
|---|---|
| Python | Python 3.13.15（`D:\Program Files (x86)\python\python.exe`） |
| 依赖可用性 | `httpx=True`、`psycopg=True`、`pyotp=False`、`jwt=True`、`bs4=True`、`requests=True`、`fastapi=True`、`uvicorn=True` |
| TOTP 说明 | 未安装 pyotp；按标准 RFC 6238 HMAC-SHA1 在测试脚本内实现 TOTP 计算，动态码不输出/不落盘 |

## 6. 证据目录

- 已创建：`E:\workspace\.scratch\n6c-evidence\`
- 已创建子目录：`E:\workspace\.scratch\n6c-evidence\evidence\`
- 本报告及后续证据均写入该目录；不进入业务 Git 仓库。

## 7. Preflight 结论

- 工作区、Git 状态、N6-B 两文件 SHA-256 与工单 REV4 基线一致。
- Keycloak 当前未运行、8081 空闲；Admin 8090 空闲；PostgreSQL 5432 运行中且本轮未连接。
- A-1～A-4 已获 Owner 授权，A-4 授权时序门通过。
- 可以进入 A-1（启动 Keycloak 一次）。若启动失败，按工单停止并提交 Owner 决策，不自行重试或更换方式。
