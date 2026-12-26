# 两个项目本地启动操作手册（LOCAL_STARTUP_GUIDE）

- 工单：`WO-DSB-MORRISHK-LOCAL-STARTUP-GUIDE-01`
- 编写日期：2026-12-26（Windows 本机实测盘点）
- 交付性质：仅本地启动与人工进度测试操作说明。**不修改业务代码、不合并分支、不推送远程、不连接真实上游/真实数据库/真实 Keycloak/真实凭证。**

## 0. 命令验证状态标签约定

每条（或每组紧密不可拆的）命令上方均标注状态：

- `VERIFIED`：已在当前机器实际运行验证（完整常驻服务进程在相同绝对路径的可执行文件、相同入口脚本、相同参数与环境变量下启动并通过 HTTP 实测；PowerShell `$env:` + `&` 调用语法亦用相同二进制单独实测通过，详见 `VALIDATION_EVIDENCE.md` §2 的精确说明）。
- `STATICALLY_CONFIRMED`：已从当前代码或配置核实正确，但本次未作为进程实际启动执行。
- `NOT_VERIFIED`：本次尚未核实或未启动验证，仅供 Owner 参考，不要当作已验证命令直接依赖。

所有 PowerShell 命令均面向 **Windows PowerShell 5.1**（开始菜单「Windows PowerShell」），不使用 `&&`（PowerShell 5.1 不支持），不使用会被沙箱拦截的 `wmic.exe`。

## 0.1 开始前的五个必读实测结论（非常重要）

1. **Ds Bit Admin 正确入口与端口**：
   - 目录 `E:\workspace\.scratch\dsbit-admin-03-dev`，启动脚本 `admin\run_local.py`，应用工厂 `dsbit_admin.app:create_admin_app`（**不是** `dsbit_admin.app:create_app`）。
   - 默认只绑回环 `127.0.0.1:8090`（环境变量 `DS_ADMIN_PORT` 可覆盖端口）。Python 虚拟环境在 `E:\workspace\.scratch\dsbit-admin-03-dev\.venv`（Python 3.13.14）。
   - 纯内存存储：启动只自动创建 5 个测试用户，**不预置任何产品**；进程停止后手工新增的产品、用户修改和审计记录全部清空。
2. **Morrishk 人工测试主 worktree 的 commit 与 `/product-finder` 不在同一分支**：
   - 本工单目标候选目录 `E:\workspace\独立站\morrishk-site-foundation-wt` 当前分支 `feat/20261225-morrishk-site-foundation-01`，HEAD 为 `fd25ab5`（干净）。
   - 新做的产品查询闭环 `/product-finder` 位于另一个独立 worktree `E:\workspace\.scratch\morrishk-site-wo-product-query`（分支 `feat/wo-web-product-query-local-01`，commit `3283f66`）。**本工单明确禁止合并分支**，因此本手册主流程按 `morrishk-site-foundation-wt` 实测编写，两者区别见 §5 与人工测试清单。
3. **实测基线 307 跳转循环（非 Mock 数据故障）**：`morrishk-site-foundation-wt` 完整保留中间件启动时，**默认英文无前缀地址**（`/`、`/products`、`/search`、`/rfq`、`/products/<mpn>`）全部返回 `307` 自跳转（浏览器表现为反复跳转或打不开）；改 `localhost` Host 或加 Cookie 均无效。**非默认语言前缀地址（`/de`、`/ja`、`/es`、`/id`）全部返回 HTTP 200 正常渲染**。因此请直接用 `http://127.0.0.1:3000/de` 等地址访问（手册中所有页面链接已写成可用的 `/de` 前缀地址）。
4. **Morrishk 安全 Mock 闭环**：本工单目标模式是前端 `API_MODE=real`（Next.js 服务端请求 Yii2，**不是**连真实 Ds Bit）+ Yii2 `PRODUCT_DATA_PROVIDER=mock` + `DSBIT_PRODUCT_READ_ENABLED=false` + `MOCK_SCENARIO=normal`。`PRODUCT_DATA_PROVIDER=dsbit` 或 `DSBIT_PRODUCT_READ_ENABLED=true` 在当前代码中不会连真实上游，而是直接 fail-closed 返回 `503/50301`（本手册主流程严禁开启，仅作安全配置说明）。
5. **价格/库存边界如实说明（B1 纯询价差异）**：
   - `foundation-wt` 属于 Phase-1 旧版页面，公开合成型号 `SYNTH-LM358-001`、`SYNTH-OPTO-005` 的夹具里**写有合成美元阶梯价（如 0.60/0.52/0.48 USD）与合成库存数（8000/1200）**，页面会显示这些数字，但页面上有常驻 `SYNTHETIC DATA / NOT LIVE DSBIT` 徽标，它们**不是真实价格/库存/报价**。只有 `SYNTH-SPECIAL+1/2` 是 `inquiry_only`（纯询价徽标、不显示价格阶梯）。
   - 严格执行 B1「完全不展示价格/库存/报价」的查询页面是另一 worktree 上的 `/product-finder`（见 §5.2）。按本工单 §8「不修改业务代码、不合并分支」，手册只如实披露，不改动 `foundation-wt`。

## 1. 端口与地址总表（已实测核实）

| 服务 | 监听地址与端口 | 默认端口来源 | 浏览器访问地址（实测可用） | 健康检查地址 | 停止方式 |
|---|---|---|---|---|---|
| Ds Bit Admin（实例 1，默认） | `127.0.0.1:8090` | `admin/run_local.py` 读 `DS_ADMIN_PORT`，默认 `8090` | `http://127.0.0.1:8090/` | `http://127.0.0.1:8090/api/health` | 对应 PowerShell 窗口按 `Ctrl+C` |
| Ds Bit Admin（可选实例 2） | `127.0.0.1:8091` | 显式设 `$env:DS_ADMIN_PORT='8091'` | `http://127.0.0.1:8091/` | `http://127.0.0.1:8091/api/health` | 对应窗口按 `Ctrl+C` |
| Morrishk Yii2 API/BFF | `127.0.0.1:8080` | 命令行 `-S 127.0.0.1:8080`（与工单已知端口一致，实测当前有效） | 不直接在浏览器使用（禁止浏览器直连，无 CORS） | `http://127.0.0.1:8080/api/v1/health`（命令行检查） | 对应 PowerShell 窗口按 `Ctrl+C` |
| Morrishk Next.js 前端 | `127.0.0.1:3000` | 命令行 `-p 3000 -H 127.0.0.1`（显式绑回环；不加 `-H` 默认绑 `0.0.0.0`） | **首页** `http://127.0.0.1:3000/de`（其他前缀：`/ja`、`/es`、`/id`） | `http://127.0.0.1:3000/de`（HTTP 200） | 对应 PowerShell 窗口按 `Ctrl+C` |

> 实测端口在 2026-12-26 盘点与测试后均为空闲（`Get-NetTCPConnection` 无 Listen）。

## 2. 启动前检查（分别执行）

在打开正式服务窗口前，可在任意一个 PowerShell 窗口先跑一遍检查。以下检查全部是只读的。

### 2.1 Ds Bit Admin 检查（PowerShell）

**状态：VERIFIED**

```powershell
# 1. 进入目录并确认当前路径
Set-Location -LiteralPath 'E:\workspace\.scratch\dsbit-admin-03-dev'
Get-Location

# 2. Git 分支、HEAD 与工作区状态（status --porcelain 无输出 = 干净；有未提交内容不要清理覆盖）
git branch --show-current
git rev-parse HEAD
git status --porcelain

# 3. Python 版本与依赖检查（预期 Python 3.13.14，deps ok 输出）
& '.\.venv\Scripts\python.exe' --version
& '.\.venv\Scripts\python.exe' -c "import fastapi, uvicorn, pydantic, jwt, httpx; print('deps ok', fastapi.__version__, uvicorn.__version__, pydantic.__version__)"

# 4. 入口与配置文件存在性（均应输出 True）
Test-Path '.\admin\run_local.py'
Test-Path '.\admin\src\dsbit_admin\app.py'
Test-Path '.\admin\src\dsbit_admin\static\index.html'

# 5. 端口占用检查（无输出 = 8090 未被占用）
Get-NetTCPConnection -LocalPort 8090 -State Listen -ErrorAction SilentlyContinue

# 6. 敏感环境变量检查：只列变量名，绝不打印值（无输出 = 未设置相关变量）
Get-ChildItem Env: | Where-Object { $_.Name -match '^(KEYCLOAK|DSBIT|OIDC)' } | Select-Object -ExpandProperty Name
```

预期参考值：分支 `feat/dsbit-admin-local-dev-wo03`，HEAD `2b4ae719bfc96aedb02633b51cf39a9570971331`。

### 2.2 Morrishk 检查（PowerShell）

**状态：VERIFIED**

```powershell
# 1. 进入目录并确认路径
Set-Location -LiteralPath 'E:\workspace\独立站\morrishk-site-foundation-wt'
Get-Location

# 2. Git 分支、HEAD、工作区状态
git branch --show-current
git rev-parse HEAD
git status --porcelain

# 3. 运行时版本检查（注意：系统默认 php 是 8.0.2，验收指定用 7.4.3，必须写全路径）
& 'D:\phpstudy_pro\Extensions\php\php7.4.3nts\php.exe' -v
& 'D:\phpstudy_pro\Extensions\php\php7.4.3nts\php.exe' 'D:\phpstudy_pro\Extensions\composer2.5.8\composer.phar' --version
& 'C:\Users\Administrator\.workbuddy-ai\binaries\node\versions\22.23.4-6\node.exe' -v
& 'C:\Users\Administrator\.workbuddy-ai\binaries\node\versions\22.23.4-6\node.exe' 'D:\Program Files (x86)\nodejs\node_modules\corepack\dist\pnpm.js' --version

# 4. 依赖安装状态与入口文件检查（全部应输出 True）
Test-Path '.\vendor\autoload.php'
Test-Path '.\web\api\index.php'
Test-Path '.\web\api\router.php'
Test-Path '.\config\api.php'
Test-Path '.\frontend\node_modules\next\package.json'
Test-Path '.\frontend\.next\BUILD_ID'

# 5. 端口占用检查（无输出 = 8080 / 3000 均空闲）
Get-NetTCPConnection -LocalPort 8080 -State Listen -ErrorAction SilentlyContinue
Get-NetTCPConnection -LocalPort 3000 -State Listen -ErrorAction SilentlyContinue

# 6. 敏感配置文件存在性（只检查是否存在，不打开不打印；本次实测全部 False，Mock 模式不需要 .env）
Test-Path '.\.env'
Test-Path '.\frontend\.env'
Test-Path '.\frontend\.env.local'

# 7. 敏感/模式相关环境变量名检查（只列变量名不打印值）
Get-ChildItem Env: | Where-Object { $_.Name -match '^(MORRISHK_|DSBIT_|PRODUCT_DATA_PROVIDER$|API_MODE$|MOCK_SCENARIO$)' } | Select-Object -ExpandProperty Name
```

预期参考值：分支 `feat/20261225-morrishk-site-foundation-01`，HEAD `fd25ab5811f9111c24cfd9f7309bcb171f68dbf9`；PHP `7.4.3`、Composer `2.5.8`、Node `v22.23.4`、pnpm `9.12.0`。

## 3. 安全模式与环境变量准确含义（已从代码核实）

### 3.1 Morrishk 前端变量（Next.js 服务端读取，读取点 `frontend/src/lib/api/client.ts:28-30`）

| 变量 | 本次应设值 | 准确含义 |
|---|---|---|
| `API_MODE` | `real` | `real` = Next.js **服务端**（RSC 页面 / Server Actions）向 `API_BASE_URL` 发 HTTP 请求（拓扑 `Browser → Next.js → Yii2`）；`mock` = 只用前端内置 8 个型号假数据、**完全不请求 Yii2**。`real` 不表示连真实 Ds Bit。 |
| `API_BASE_URL` | `http://127.0.0.1:8080/api/v1` | 仅 Next.js 服务端使用；代码里没有暴露成 `NEXT_PUBLIC_*`，也不让浏览器直连。 |
| `API_TIMEOUT_MS` | `8000` | 服务端请求超时毫秒数；超时归类为 timeout 错误，不伪装 404/空结果。 |

### 3.2 Morrishk Yii2 BFF 变量（`config/api.php:98-102` 与 `service/products/ProductServiceFactory.php:20-41`）

| 变量 | 本次应设值 | 准确含义与 fail-closed 行为 |
|---|---|---|
| `PRODUCT_DATA_PROVIDER` | `mock` | 默认即 `mock`：用本地合成 `MockProductViewRepository`。若为 `dsbit` 或任何非 `mock` 值，`providerBlocked=true` 且不构造 Mock 回退，`/home` `/search` `/models/<mpn>` 在读缓存前抛 `ProviderConfigException` → **HTTP 503 code 50301**。 |
| `DSBIT_PRODUCT_READ_ENABLED` | `false`（或未设置） | 设为 `true`/`1`/`yes`（不区分大小写）时即使 provider 是 `mock` 也强制 fail-closed → **HTTP 503 code 50301**，不回退 Mock。 |
| `MOCK_SCENARIO` | `normal` | 可选 `normal` / `empty` / `timeout` / `auth` / `forbidden` / `malformed`；未知值不启动崩溃也不回落 normal，而是在请求时返回 **503/50301**（已实测 `bogus-unknown` 返回 50301）。只由服务端环境变量控制，浏览器 URL 带 `scenario`/`MOCK_SCENARIO` 参数无效（已实测忽略）。 |
| `MORRISHK_API_DEBUG` | 不设置（或删除） | 仅等于 `'1'` 时开 `YII_DEBUG`；即便开调试错误处理也不输出堆栈。本地验收保持不设置。 |

**静态确认（未在本工单启动该环境验证，遵守 §8 禁止将 Mock 切到真实 Provider）**：
- `STATICALLY_CONFIRMED`：`PRODUCT_DATA_PROVIDER=dsbit` 和 `DSBIT_PRODUCT_READ_ENABLED=true` 均连接不到任何真实 Ds Bit/Keycloak——`service/dsbit/DisabledDsBitProductProvider.php` 是零网络 I/O 禁用实现，且 `ProductServiceFactory` 在任何读取前进入 blocked 分支。

## 4. 四步启动操作（按顺序执行）

> 建议打开 **3 个独立的 PowerShell 窗口**（或 Windows Terminal 的 3 个标签页）：窗口 A 跑 Ds Bit Admin，窗口 B 跑 Yii2 BFF，窗口 C 跑 Next.js。每个服务都在各自窗口前台运行，日志直接显示在窗口里。

### 第一步：启动 Ds Bit Admin（窗口 A）

- 执行目录：`E:\workspace\.scratch\dsbit-admin-03-dev`
- 状态：`VERIFIED`

```powershell
Set-Location -LiteralPath 'E:\workspace\.scratch\dsbit-admin-03-dev'
# 可选：确认端口为 8090（不设时默认就是 8090）
$env:DS_ADMIN_PORT = '8090'
& '.\.venv\Scripts\python.exe' 'admin\run_local.py'
```

- **正常启动预期输出**（横幅 + uvicorn 启动行）：

```text
========================================================================
Ds Bit Admin 本地开发版（合成数据 · 非生产）
打开地址: http://127.0.0.1:8090/
接口文档: http://127.0.0.1:8090/api/docs
注意: WP-A 准入仍为 BLOCKED（P0 1/15，G-07 未豁免）；本地功能验证不代表上线或 WP-A 通过。
========================================================================
INFO:     Uvicorn running on http://127.0.0.1:8090 (Press CTRL+C to quit)
INFO:     Application startup complete.
```

- **本地访问地址**：`http://127.0.0.1:8090/`（接口文档 `http://127.0.0.1:8090/api/docs`）。
- **健康检查**（另开一个临时 PowerShell 窗口执行，或在服务启动前已确认无占用）：**状态：VERIFIED**（等价 HTTP GET 实测返回如下 JSON）

```powershell
Invoke-RestMethod -Uri 'http://127.0.0.1:8090/api/health' -TimeoutSec 5
# 或：curl.exe -s http://127.0.0.1:8090/api/health
```

预期输出（`curl.exe` 原始文本）：`{"status":"ok","environment":"local-synthetic","service":"dsbit-admin-local"}`。若只显示 HTTP 200 但 `status` 非 `ok` 则说明不对。

- **管理员登录方式与本地测试账号**（无需初始化密码，无真实密码存储）：
  1. 浏览器打开 `http://127.0.0.1:8090/`，页面列出 5 个固定测试身份卡片，每个卡片上有「测试口令(留空通过)」输入框和「登录」按钮。
  2. **口令框留空**，点击对应卡片上的「登录」即可直接登录（例如产品主档增改请选 **`prod_mgr`（R2 产品管理员）**；系统用户/角色管理选 **`admin_sys`（R1）**）。
  3. 若要模拟一次登录失败，在口令框输入 **`fail`**（小写）再点登录：返回 `401 UNAUTHENTICATED`。**注意：连续失败 5 次会锁定该账号 300 秒**，测试失败场景只试 1～2 次即可。
  4. 页面上还提供「模拟 OIDC 授权码流程」入口（本地 `.invalid` 模拟器，不出网）。

| 用户名 | 角色 | 登录后主要可见/可做能力 |
|---|---|---|
| `admin_sys` | R1 系统管理员 | 用户与角色（启停/改角色，不可停自己）、本地配置、全量审计查询、L1/L8 归档；**不能**做产品主档写/身份确认/审核/发布 |
| `prod_mgr` | R2 产品管理员 | 产品主档新建/修改、身份提交/补 Brand/标冲突、文档与版本登记；**不能**做身份确认、审核通过、发布 |
| `prod_rev` | R3 产品审核员 | 身份确认/驳回/冲突裁决、审核动作；**不能**做产品写、发布/撤回 |
| `pub_mgr` | R4 发布管理员 | 生命周期发布/暂停/撤回/恢复、对账重试/人工处理；**无身份读取权限**（产品列表自动隐藏 MPN/Brand 身份字段） |
| `viewer` | R5 只读人员 | 只读查看产品/文档/工作台、全量审计查询 |

- **本地测试数据来源与准备**：
  - 来自进程内存 `InMemoryAdminStore`（纯合成，不连任何数据库）。
  - 启动时仅播种上述 5 个用户；**产品列表初始为空（0 条）**，这是正常现象不是故障。准备测试数据：用 `prod_mgr` 登录 → 「产品主档」→ 新建产品（如 MPN `SYN-DEMO-001`、Brand `SYNBRAND`、标签 `测试运放`）→ 保存即可在内存中看到。
- **如何判断启动成功**：`http://127.0.0.1:8090/api/health` 返回 `status: "ok"` 且浏览器首页能列出 5 个测试身份。
- **停止命令**：在窗口 A 按 **`Ctrl+C`** 一次。若窗口被直接关闭，可在其他 PowerShell 窗口按端口找精确 PID 停止（见 §7）。
- **异常时安全退出**：端口占用或配置校验报错导致退出时，直接保留报错文本，不要删除文件或改代码；查看 `LOCAL_TROUBLESHOOTING.md`。

### 第二步：启动 Morrishk Yii2 API/BFF（窗口 B）

- 执行目录：`E:\workspace\独立站\morrishk-site-foundation-wt`
- 状态：`VERIFIED`（二进制、入口、环境变量值、参数完全一致实测通过；PowerShell `$env:` 与 `&` 写法实测确认 PHP `getenv()` 正确读到值）

```powershell
Set-Location -LiteralPath 'E:\workspace\独立站\morrishk-site-foundation-wt'

# 强制指定本地合成 Mock 安全模式（绝不可设为 dsbit / true）
$env:PRODUCT_DATA_PROVIDER = 'mock'
$env:MOCK_SCENARIO = 'normal'
$env:DSBIT_PRODUCT_READ_ENABLED = 'false'
Remove-Item Env:\MORRISHK_API_DEBUG -ErrorAction SilentlyContinue

# 必须用 PHP 7.4.3 绝对路径（系统默认 php 是 8.0.2），只监听 127.0.0.1:8080
& 'D:\phpstudy_pro\Extensions\php\php7.4.3nts\php.exe' -S 127.0.0.1:8080 -t web/api web/api/router.php
```

- **正常启动预期输出**：

```text
[Sat Dec 26 ...] PHP 7.4.3 Development Server (http://127.0.0.1:8080) started
```

之后每次有 API 请求，窗口里会出现 `[...] [::ffff:127.0.0.1] GET /api/v1/...` 之类的访问日志行——**这就是验证前端确实访问了本地后端的最直接证据**。

- **健康检查与接口验证**（另开临时 PowerShell 窗口执行）：**状态：VERIFIED**

```powershell
curl.exe -s http://127.0.0.1:8080/api/v1/health
curl.exe -s "http://127.0.0.1:8080/api/v1/search?q=SYNTH"
```

预期 `/health` 返回（`request_id` 每次随机）：

```json
{"code":0,"message":"ok","data":{"status":"ok","db":"down","migration":"not_applicable","version":"1.0.0-phase1","db_configured":false,"provider":"mock"},"request_id":"req_...","data_source":{"provider":"mock","synthetic":true,...}}
```

> **重要提醒**：`/health` 里 `db: "down"` 和 `db_configured: false` 是**正常的安全设计**（本模式禁止数据库），`provider` 必须是 `"mock"`，顶层 `code` 必须是 `0`。
> 预期 `search?q=SYNTH` 返回 `"code":0`，`data.items` 有 **3 条**公开合成型号（`SYNTH-LM358-001`、`SYNTH-OPTO-005`、`SYNTH-SPECIAL+1/2`）。

- **监听地址**：`http://127.0.0.1:8080`（非 `/api/v1` 前缀路径一律由 `web/api/router.php` 返回 JSON `404/40401`）。
- **如何判断启动成功**：`/api/v1/health` 返回 `code:0`、`provider:"mock"`、`db_configured:false`；`/api/v1/search?q=SYNTH` 返回 3 条合成结果。
- **停止命令**：在窗口 B 按 **`Ctrl+C`** 一次。

### 第三步：启动 Morrishk Next.js 前端（窗口 C）

- 执行目录：`E:\workspace\独立站\morrishk-site-foundation-wt\frontend`
- 现有预构建产物：`.next` 已存在且本次用它实测通过（`next start` 直接可用，无需重新 build）。
- 状态：`VERIFIED`

```powershell
Set-Location -LiteralPath 'E:\workspace\独立站\morrishk-site-foundation-wt\frontend'

# 使用 Node 22（直接调 node.exe，绕开会自动用 Node 24 并报引擎错误的 pnpm 包装脚本）
$env:Path = 'C:\Users\Administrator\.workbuddy-ai\binaries\node\versions\22.23.4-6;' + $env:Path

# API_MODE=real：Next.js 服务端请求本地 Yii2 BFF；API_BASE_URL 仅限服务端使用
$env:API_MODE = 'real'
$env:API_BASE_URL = 'http://127.0.0.1:8080/api/v1'
$env:API_TIMEOUT_MS = '8000'

# 启动生产构建，显式绑定回环 127.0.0.1 与端口 3000
& 'C:\Users\Administrator\.workbuddy-ai\binaries\node\versions\22.23.4-6\node.exe' node_modules\next\dist\bin\next start -p 3000 -H 127.0.0.1
```

- **正常启动预期输出**：

```text
   ▲ Next.js 16.4.6
   - Local:        http://127.0.0.1:3000
   ✓ Ready in ...ms
```

- **本地浏览器访问地址（请直接复制带 `/de` 的地址，避开基线无前缀 307 自跳转）**：
  - 首页：`http://127.0.0.1:3000/de`（日语 `http://127.0.0.1:3000/ja`、西语 `/es`、印尼语 `/id`）
  - 产品列表：`http://127.0.0.1:3000/de/products`
  - 搜索页：`http://127.0.0.1:3000/de/search?q=SYNTH`
  - 详情示例：`http://127.0.0.1:3000/de/products/SYNTH-LM358-001`
  - 询价页：`http://127.0.0.1:3000/de/rfq`

- **前端如何连接本地 API/BFF 及验证确实访问了本地后端**：
  - 链路固定为 `浏览器 → Next.js 服务端（RSC / Server Action）→ http://127.0.0.1:8080/api/v1`。
  - **注意**：浏览器按 F12 打开 Network 面板时**看不到** `/api/v1/...` 请求（因为是 Next.js 服务端发的，不是浏览器发的），只能看到对 `127.0.0.1:3000` 的页面/RSC 请求——这是设计使然，不是没连后端。
  - 验证「前端确实访问了本地 Yii2 后端」的三种可靠方法：
    1. **看窗口 B 的 PHP 控制台**：刷新 `http://127.0.0.1:3000/de` 或 `/de/search?q=SYNTH` 时，窗口 B 会新打印出对应的 `GET /api/v1/home`、`GET /api/v1/search?q=SYNTH` 访问行。
    2. **看页面内容差异**：`API_MODE=real` 首页显示来自 Yii2 的标题文案 `Recommended synthetic parts`（而 `API_MODE=mock` 内置假数据显示的是 `Recommended parts`，且内置 mock 列表不含 `SYNTH-LM358-001`）。
    3. **停 BFF 对照测试（临时）**：停止窗口 B（`Ctrl+C`），用**未缓存的新地址或清浏览器缓存强制刷新**访问 `/de/search?q=SYNTH-特殊测试串`（搜索请求默认 revalidate 60 秒），页面会进入「暂时不可用 / Search is temporarily unavailable」错误提示而非正常结果；随后重新按第二步启动窗口 B 即可恢复。

- **健康检查 / 判断启动成功**：**状态：VERIFIED**

```powershell
$r = Invoke-WebRequest -Uri 'http://127.0.0.1:3000/de' -UseBasicParsing -TimeoutSec 15
$r.StatusCode
($r.Content -match 'SYNTHETIC DATA / NOT LIVE DSBIT')
($r.Content -match 'SYNTH-LM358-001')
```

预期：`200`、`True`、`True`。（`Invoke-WebRequest` 在 PowerShell 5.1 带进度条输出属正常，可设 `$ProgressPreference='SilentlyContinue'` 关闭。）

- **停止命令**：在窗口 C 按 **`Ctrl+C`** 一次。

### 第四步：验证两个项目独立运行

- 验证目标：Ds Bit Admin（8090）与 Morrishk（3000 + 8080）各自独立运行、互不依赖。
- 检查命令（在任意临时 PowerShell 窗口执行）：**状态：VERIFIED**

```powershell
# 1. 三个端口都在 127.0.0.1 上监听
Get-NetTCPConnection -LocalPort 8090,8080,3000 -State Listen -ErrorAction SilentlyContinue | Select-Object LocalAddress,LocalPort,OwningProcess

# 2. 三个独立业务/健康探针（注意：HTTP 200 不等于业务正确，须核对内容）
curl.exe -s http://127.0.0.1:8090/api/health
curl.exe -s http://127.0.0.1:8080/api/v1/health
curl.exe -s http://127.0.0.1:8080/api/v1/models/SYNTH-LM358-001
```

**通过标准（不是只看进程活着）**：
1. Ds Bit Admin：health 返回 `service: "dsbit-admin-local"`，且浏览器能用 `prod_mgr` 登录看到「产品主档」菜单。
2. Yii2 BFF：health 返回 `code:0`、`provider:"mock"`、`db_configured:false`，且详情接口返回合成型号 `SYNTH-LM358-001`。
3. Next.js：`/de` 与 `/de/products/SYNTH-LM358-001` 返回 HTTP 200，含 `SYNTHETIC DATA / NOT LIVE DSBIT` 徽标，且窗口 B 同步出现访问日志。
4. **独立性验证**：停止窗口 A（Ds Bit Admin）后刷新 `http://127.0.0.1:3000/de` 仍应返回 200 并显示合成型号；反之停止 Yii2（8080）不影响 Ds Bit Admin（8090）的正常使用。

## 5. 双实例与补充启动说明

### 5.1 Ds Bit Admin 双实例启动与 `local_test_auth_enabled=False` 变体

此前 R1 复审已做过双实例 HTTP Smoke Test（当时用 `DS_ADMIN_PORT=8098` 默认实例 + `8099` 关闭本地测试认证的实例）。本次核实当前冻结代码（`2b4ae71`）**仍完全支持**：

- **方式 A：两个 `run_local.py` 实例**（各自独立纯内存库、互不影响）。本次已实测在 `8090` 和 `8091` 同时运行并隔离数据：
  - 实例 2 命令（在窗口 D 的 PowerShell 执行）：**状态：VERIFIED**

  ```powershell
  Set-Location -LiteralPath 'E:\workspace\.scratch\dsbit-admin-03-dev'
  $env:DS_ADMIN_PORT = '8091'
  & '.\.venv\Scripts\python.exe' 'admin\run_local.py'
  ```

- **方式 B：关闭本地测试认证的实例**（复现 R1 Smoke 实例 2；`run_local.py` 本身不提供环境变量关闭 `local_test_auth_enabled`，需通过 `create_admin_app(AdminSettings(...))` 传入）：
  - 单行长命令（不含换行缩进，可直接复制）：状态：创建 app 与权限开关逻辑 **VERIFIED**（PowerShell 实测 `APP_FACTORY_OK` 创建成功，且进程内 TestClient 实测三个入口返回 403、health 返回 200）；末尾 `uvicorn.run(...)` 监听参数与 `run_local.py` 完全相同 **STATICALLY_CONFIRMED**（注：`sys.path` 必须同时加入 `admin/src` 和仓库根 `src`，否则找不到 `icpdf` 包，已在实测中发现并修正）

  ```powershell
  Set-Location -LiteralPath 'E:\workspace\.scratch\dsbit-admin-03-dev'
  & '.\.venv\Scripts\python.exe' -c "import sys, uvicorn; sys.path.insert(0, 'admin/src'); sys.path.insert(0, 'src'); from dsbit_admin.app import create_admin_app; from dsbit_admin.config import AdminSettings; uvicorn.run(create_admin_app(AdminSettings(local_test_auth_enabled=False)), host='127.0.0.1', port=8099, log_level='info')"
  ```

  该实例上 `/api/health` 仍返回 200，但页面测试用户列表与本地登录按钮相关接口返回 `403`（`/api/auth/local/test-users`、`/api/auth/local-login`）。

### 5.2 如需测试带 B1 纯询价和游标分页的 `/product-finder`（可选，不属于本次合并范围）

- 如果 Owner 希望验证**没有价格/库存显示、有完整分页和详情多文档**的产品查询闭环，可另行选择直接启动**已经存在的** worktree（无需合并任何分支）：
  - 路径：`E:\workspace\.scratch\morrishk-site-wo-product-query`
  - 分支/HEAD：`feat/wo-web-product-query-local-01` / `3283f66fb3658906805e063758fecf248f0cf98b`
  - 前提：先停掉当前占用 `8080` 和 `3000` 的 `foundation-wt` 两个服务（§7），再在同一组端口启动该 worktree 的 Yii2 BFF 和 Next.js。
- 本工单**未**在本次启动验证中重启该 worktree，命令状态标记为 **`STATICALLY_CONFIRMED`**（依据：同一 commit `3283f66` 在上一工单已于本机通过 23 项端到端脚本与浏览器组件联调，且本次核实该 worktree 干净、HEAD 未变、依赖仍在）：

```powershell
# 终端 B'（Yii2 BFF 8080）
Set-Location -LiteralPath 'E:\workspace\.scratch\morrishk-site-wo-product-query'
$env:PRODUCT_DATA_PROVIDER = 'mock'
$env:MOCK_SCENARIO = 'normal'
$env:DSBIT_PRODUCT_READ_ENABLED = 'false'
& 'D:\phpstudy_pro\Extensions\php\php7.4.3nts\php.exe' -S 127.0.0.1:8080 -t web/api web/api/router.php

# 终端 C'（Next.js 3000，注意用 --webpack 如要重建；该 worktree 已有构建产物可直接 next start）
Set-Location -LiteralPath 'E:\workspace\.scratch\morrishk-site-wo-product-query\frontend'
$env:Path = 'C:\Users\Administrator\.workbuddy-ai\binaries\node\versions\22.23.4-6;' + $env:Path
$env:API_MODE = 'real'
$env:API_BASE_URL = 'http://127.0.0.1:8080/api/v1'
$env:API_TIMEOUT_MS = '8000'
& 'C:\Users\Administrator\.workbuddy-ai\binaries\node\versions\22.23.4-6\node.exe' node_modules\next\dist\bin\next start -p 3000 -H 127.0.0.1
```

对应访问地址：`http://127.0.0.1:3000/de/product-finder`（初始推荐测试值：`MPN=SYNQ-100` + 品牌 `SYNBRAND-A`；无品牌候选 `MPN=SYNQ-200` 等完整值表见该 worktree 内 `docs/work-orders/WO-WEB-PRODUCT-QUERY-LOCAL-01/LOCAL_START_GUIDE.md`）。注意 `foundation-wt` 与 `wo-product-query` 共享同一个基线中间件行为，也请用 `/de/product-finder` 而非 `/product-finder`。

## 6. 如需重新构建前端（仅当代码更新后需要）

日常人工测试用现有 `.next` 即可。若确需重新构建，**必须加 `--webpack`**（本机沙箱拦截 Turbopack 的 `wmic.exe`），且不修改 `package.json`：

- 状态：**STATICALLY_CONFIRMED**（`RUNBOOK.md` 及上一工单已验证的构建参数，本次未在 `foundation-wt` 重新构建）

```powershell
Set-Location -LiteralPath 'E:\workspace\独立站\morrishk-site-foundation-wt\frontend'
$env:Path = 'C:\Users\Administrator\.workbuddy-ai\binaries\node\versions\22.23.4-6;' + $env:Path
& 'C:\Users\Administrator\.workbuddy-ai\binaries\node\versions\22.23.4-6\node.exe' node_modules\next\dist\bin\next build --webpack
```

## 7. 停止与恢复（对应工单 §7）

### 7.1 正常关闭顺序

推荐顺序为下游消费者优先：**Next.js（3000，窗口 C） → Yii2 BFF（8080，窗口 B） → Ds Bit Admin（8090/8091，窗口 A/D）**。由于两个项目运行上相互独立，严格顺序不影响数据安全，但先停前端可避免浏览器请求打到刚关闭的 BFF。

操作方式：分别在窗口 C、B、A、D 中按一次 **`Ctrl+C`**，等待命令行提示符重新出现（`PS ...>`）。
因为本手册全部直接调用 `.exe`（而不是 `.cmd`/`.bat` 包装器），**不会**出现 `Terminate batch job (Y/N)?` 提示。

### 7.2 窗口已被关闭或 `Ctrl+C` 无响应时的精确停止方式

**严禁**使用 `taskkill /F /IM node.exe`、`taskkill /F /IM php.exe`、`Stop-Process -Name php -Force` 这类按进程名一刀切强杀（会误杀其他 Node/PHP 程序）。

正确做法（按端口找到唯一监听 PID → 核对命令行 → 只停该 PID）：

- 查 PID 与确认命令行：**状态：VERIFIED**

```powershell
$port = 3000   # 或 8080 / 8090 / 8091
$conn = Get-NetTCPConnection -LocalPort $port -State Listen -ErrorAction SilentlyContinue | Select-Object -First 1
if ($conn) {
  $ownerPid = $conn.OwningProcess
  Get-CimInstance Win32_Process -Filter "ProcessId = $ownerPid" | Select-Object ProcessId, Name, CommandLine | Format-List
}
```

确认打印出的 `CommandLine` 确实是本次启动的 `next ... start`、`php.exe -S 127.0.0.1:8080` 或 `admin/run_local.py` 后，执行停止（普通停止不加 `-Force`）：**状态：STATICALLY_CONFIRMED**（常规 PID 定向停止命令；本次验证使用工具托管的后台任务停止，实测全部成功）

```powershell
Stop-Process -Id $ownerPid
```

### 7.3 如何确认端口已释放

- 状态：**VERIFIED**

```powershell
Get-NetTCPConnection -LocalPort 3000 -State Listen -ErrorAction SilentlyContinue
Get-NetTCPConnection -LocalPort 8080 -State Listen -ErrorAction SilentlyContinue
Get-NetTCPConnection -LocalPort 8090 -State Listen -ErrorAction SilentlyContinue
```

三条命令**全部无任何输出**即为端口已释放（处于 `TIME_WAIT` 短暂残留记录不影响 `-State Listen` 检查）。

### 7.4 如何确认停止操作没有修改 Git 工作区

- 状态：**VERIFIED**

```powershell
git -C 'E:\workspace\.scratch\dsbit-admin-03-dev' status --porcelain
git -C 'E:\workspace\独立站\morrishk-site-foundation-wt' status --porcelain
```

预期两条命令**均无输出**（本次启动验证前后均实测为空）。
说明：运行过程中服务会自动往 `.gitignore` 忽略的目录写临时缓存/日志（如 Yii2 的 `runtime/api/cache/`、`runtime/api/logs/api-audit.jsonl`，Next 的 `.next/cache/`，Python 的 `__pycache__`），这些**不会**让 `git status --porcelain` 变脏，**请勿**为了“清理”去删除它们或执行 `git clean` / `git checkout -- .`。

### 7.5 重新启动步骤

1. 按 §7.3 确认端口已释放；
2. 按 §4 第一步 → 第二步 → 第三步顺序打开 3 个 PowerShell 窗口重新启动（注意：Ds Bit Admin 进程重启后，上次手工创建的产品全部消失、回到只有 5 个种子用户的初始状态；Yii2 的缓存文件仍在本地 `runtime/api/cache/`）；
3. 若刚切换过 `MOCK_SCENARIO` 或排查到前端显示了上一次场景的旧数据，不要急着重装依赖，按 `LOCAL_TROUBLESHOOTING.md` §12「本项目特有现象速查」中的「`MOCK_SCENARIO` 切回 `normal` 后页面仍显示旧错误/旧缓存数据」条目处理（换未请求过的新 `q` 关键词或等待 TTL 过期，不要删缓存目录）。
