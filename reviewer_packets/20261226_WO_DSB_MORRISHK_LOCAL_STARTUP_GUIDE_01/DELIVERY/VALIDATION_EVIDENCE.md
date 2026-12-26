# 启动命令验证情况与证据（VALIDATION_EVIDENCE）

- 工单：`WO-DSB-MORRISHK-LOCAL-STARTUP-GUIDE-01`
- 验证日期：2026-12-26（本机 Windows，PowerShell 5.1 + Git Bash + 原生 Python/PHP/Node）
- 执行纪律：本次只做只读盘点、文档编写与工单 §8 允许的有限本地启动可行性检查。**零业务代码修改、零数据库/迁移操作、零真实上游/真实凭证/真实 Keycloak/真实 DB 连接、零分支合并、零 `git push`、零 worktree 清理。**

## 1. 验证标签定义与执行方式诚实披露

- **`VERIFIED`**：在本机实际执行并得到记录中的结果。
  - 对于文档中的「完整常驻服务 PowerShell 启动块」，需要精确披露其验证构成：
    1. **服务进程本身**（可执行文件绝对路径、入口脚本相对路径、监听地址/端口参数、全部环境变量值）在**本次会话中实际启动运行并通过回环 HTTP 业务检查**，但当时是在工具托管的 **Git Bash 后台任务**中启动（PowerShell 工具同步运行前台常驻进程会被自动转后台/难控停止，故选择可精确管理的后台任务机制，关闭用 `TaskStop`）。
    2. **PowerShell 封装语法**（`Set-Location -LiteralPath`、`$env:KEY = 'value'` 环境变量赋值、`& '<exe路径>' ...` 调用运算符、参数传递）在 **PowerShell 工具**中用**完全相同的可执行文件**单独实测通过（确认 Python 收到 `DS_ADMIN_PORT`、PHP `getenv()` 收到 `PRODUCT_DATA_PROVIDER`/`MOCK_SCENARIO`/`DSBIT_PRODUCT_READ_ENABLED`、Node `process.env` 收到 `API_MODE`/`API_BASE_URL`）。
    3. 因此这些 PowerShell 启动块本身不是一次原封不动粘贴进 PowerShell 跑完再 Ctrl+C 的整体录像，而是「真实进程启动与业务响应」+「PowerShell 传参与调用语法」两部分实测拼合验证，特此如实说明。其余健康检查、HTTP 业务请求、配置校验、端口检查均直接执行验证。
- **`STATICALLY_CONFIRMED`**：只读了当前代码或配置文件确认逻辑/参数正确，本次没有作为运行进程执行该完整命令。
- **`NOT_VERIFIED`**：本次未做核实或未执行，仅供 Owner 参考。

## 2. 已实际验证（VERIFIED）事项清单

### 2.1 只读环境与端口盘点

| 验证项 | 实际执行方式 | 结果摘要 | 原始证据 |
|---|---|---|---|
| 三个 worktree 分支/HEAD/dirty | `git branch --show-current`、`git rev-parse HEAD`、`git status --porcelain` | `dsbit-admin-03-dev` → `feat/dsbit-admin-local-dev-wo03` / `2b4ae71…` / clean；`foundation-wt` → `feat/20261225-morrishk-site-foundation-01` / `fd25ab5…` / clean；`wo-product-query` → `feat/wo-web-product-query-local-01` / `3283f66…` / clean | `evidence/01_git_and_ports_and_runtime.txt` |
| 端口占用检查命令与结果 | PowerShell `Get-NetTCPConnection -LocalPort ... -State Listen` | 启动前 3000/8080/8090/8091/18086 均无监听（FREE） | 同上 |
| PHP / Composer / Node / pnpm / Python 版本 | 调用各绝对路径二进制 `--version`（pnpm 经 Node 22 执行 `pnpm.js --version`） | PHP 7.4.3 与默认 8.0.2 均确认；Composer 2.5.8；Node v22.23.4；pnpm 9.12.0；venv Python 3.13.14 | 同上 |
| Python 依赖 import 检查 | `python -c "import fastapi, uvicorn, pydantic, jwt, httpx, pytest"` | 成功，打印 fastapi 0.168.5 / uvicorn 0.58.0 / pydantic 2.14.4 | 同上 |
| PHP autoload 与符号链接真实指向 | `php7.4.3 -r "realpath('vendor/autoload.php'); require ...; class_exists('yii\\BaseYii')"` | realpath 为主检出 `E:\workspace\独立站\morrishk-site\vendor\autoload.php`，Yii 类存在（`YII_OK`） | 同上 |
| `.env` 存在性（仅查 Test-Path 不打印值）与敏感变量名过滤 | `Test-Path` 多路径、`Get-ChildItem Env: \| Where-Object ... \| Select-Object -ExpandProperty Name` | 5 个 `.env*` 均 ABSENT；环境变量中无 `MORRISHK_`/`KEYCLOAK` 配置（仅宿主自身工具 token 名） | 同上 |
| PowerShell `$env:` + `&` 向三种运行时传参 | 在 PowerShell 工具中设 `$env:` 后运行 python `-c`、php 临时脚本、node `-e` 回读 | `PY_SEES_DS_ADMIN_PORT=8095`、`PHP_SEES=mock/normal/false`、`NODE_SEES=real/http://127.0.0.1:8080/api/v1 node=v22.23.4` | 同上 + `evidence/ps_env_check.php` |

### 2.2 Ds Bit Admin 启动与功能/安全 HTTP 实测

实际后台启动命令（cwd `E:\workspace\.scratch\dsbit-admin-03-dev`）：
- 实例 1：`./.venv/Scripts/python.exe admin/run_local.py`（`DS_ADMIN_PORT` 未设，默认 8090）
- 实例 2：`DS_ADMIN_PORT=8091 ./.venv/Scripts/python.exe admin/run_local.py`

实测结果（全部经 Python `urllib` 发起真实回环 TCP HTTP 请求）：

| 验证项 | 实测结果 |
|---|---|
| 实例 1 `GET /api/health` | HTTP 200，`{"status":"ok","environment":"local-synthetic","service":"dsbit-admin-local"}` |
| 实例 1 `GET /`（SPA 页面） | HTTP 200，HTML 含登录视图 `login-view` |
| `GET /api/auth/local/test-users` | HTTP 200，返回 5 个固定种子用户 `admin_sys, prod_mgr, prod_rev, pub_mgr, viewer` |
| 模拟登录失败（`test_password='fail'`） | HTTP 401，错误码 `UNAUTHENTICATED`（只测 1 次未触发锁定） |
| 空口令登录（`prod_mgr`） | HTTP 200，返回 `access_token`、`token_type`、`session_id` |
| `GET /api/auth/me`（Bearer） | HTTP 200，`username='prod_mgr'`、`roles=['R2']` |
| 初始产品列表 `GET /api/products` | HTTP 200，`total=0`、`items=[]`（证实只播种用户不播种产品） |
| `POST /api/products` 新建合成产品 | HTTP 201，返回 `product.product_id`、`lifecycle_stage='L1'`、`row_version`（验证时首次因脚本取错响应层级未带正确 `product_id` 导致一次 PATCH 404，修正取 `created['product']['product_id']` 后下面编辑验证通过；已如实记录） |
| `PATCH /api/products/<id>` 修改标签 | HTTP 200，标签成功更新，阶段保持 `L1` |
| 复用旧 `row_version` 再 PATCH | HTTP 409，错误码 `STALE_VERSION`（乐观锁验证通过） |
| `POST /api/auth/logout` | HTTP 200，`{"logged_out":true}` |
| 实例 2（8091）同时运行与数据隔离 | 8091 health 200；在 8090 已建 2 个产品时，8091 `GET /api/products` 仍为 `total=0`（两个进程内存库互相隔离） |
| 进程内安全校验（脚本 `evidence/admin_inprocess_checks.py`，用项目 venv 执行，无端口/无子进程） | 1) `AdminSettings(bind_host="0.0.0.0")` 被拒绝抛出 `ValidationError`；2) `AdminSettings(local_test_auth_enabled=False)` 下 `/api/health` 仍 200，而 `/api/auth/local/test-users`、`/api/auth/local-login`、`/api/auth/local/simulate-oidc-code` **三个入口全部返回 403** |

### 2.3 Morrishk Yii2 BFF 与 Next.js 启动及 HTTP 实测

实际后台启动命令：
- Yii2（cwd `foundation-wt`）：`PRODUCT_DATA_PROVIDER=mock MOCK_SCENARIO=normal DSBIT_PRODUCT_READ_ENABLED=false "D:/phpstudy_pro/Extensions/php/php7.4.3nts/php.exe" -S 127.0.0.1:8080 -t web/api web/api/router.php`
- Next.js（cwd `foundation-wt/frontend`，PATH 前缀 Node 22.23.4）：`API_MODE=real API_BASE_URL=http://127.0.0.1:8080/api/v1 API_TIMEOUT_MS=8000 node node_modules/next/dist/bin/next start -p 3000 -H 127.0.0.1`

实测结果：

| 验证项 | 实测结果 |
|---|---|
| Yii2 `GET /api/v1/health` | HTTP 200，`code=0`，`data.db="down"`、`db_configured=false`、`provider="mock"`，`data_source.synthetic=true` |
| `GET /api/v1/search?q=SYNTH` | HTTP 200 `code=0`，返回 3 个公开型号 |
| `GET /api/v1/models/SYNTH-LM358-001` | HTTP 200 `code=0` |
| `GET /api/v1/search?q=SYNTH-PEND` | HTTP 200 `code=0`，`items=0`（空结果与异常区分正常） |
| API 游标分页 | `limit=2` → 2 条、`next="synth:2"`、`has_more=true`；`limit=2&cursor=synth%3A2` → 1 条 `SYNTH-SPECIAL+1/2`、`has_more=false`、`next=null` |
| URL 参数伪造故障场景 | 请求 `/api/v1/search?q=SYNTH&MOCK_SCENARIO=timeout&scenario=timeout` 在 normal 实例上仍返回 **200 code=0（3 条正常结果）**，浏览器无法通过 URL 参数切场景 |
| 临时 `MOCK_SCENARIO=timeout` 实例（端口 18086，纯 Mock 故障注入） | `/api/v1/search?q=SYNTH` 与详情接口均返回 **503 code 50301**（`data:null`，不伪装 404/空列表）；验证完在脚本内终止该临时子进程，端口随后确认释放 |
| 临时未知 `MOCK_SCENARIO=bogus-unknown` 实例（端口 18086） | 返回 **503 code 50301**（不静默回落 normal），验证完释放 |
| Next 前端默认英文无前缀页面 | `/`、`/en`、`/products`、`/products/SYNTH-LM358-001`、`/search?q=SYNTH`、`/rfq` **全部返回 HTTP 307 自跳转**（`location` 指向自身，`x-middleware-rewrite` 为 `http://localhost:3000/en/...`）。换 `localhost:3000` Host 或 `Cookie: NEXT_LOCALE=en` 均仍为 307 |
| Next 前端非默认语言前缀页面 | `http://127.0.0.1:3000/de`（200，含 `SYNTH-LM358-001`）、`/de/products`（200）、`/de/products/SYNTH-LM358-001`（200）、`/de/products/SYNTH-OPTO-005`（200）、`/de/search?q=SYNTH`（200）、`/de/search?q=SYNTH-PEND`（200）、`/de/categories/analog-ics`（200）、`/de/rfq`（200）、`/ja/products`（200）、`/es/search?q=SYNTH`（200）均正常；`/de` HTML 含 `SYNTHETIC DATA / NOT LIVE DSBIT` 徽标。`/de/`（多尾斜杠）为正常 308 跳转 `/de` |
| Next 前端未公开型号与未知分类 | `/de/products/SYNTH-PEND-BOTH-002` 与 `/de/categories/not-a-real-slug` 均返回 **HTTP 404**（含 404 页面内容，无型号 H1/JSON-LD 泄露） |
| 前端分页按钮 HTML（PowerShell `Invoke-WebRequest` 实测） | `http://127.0.0.1:3000/de/search` 返回 200，其底部 `<nav>` 内「上一页/下一页」两个 `<a>` 均带 `aria-disabled="true"` 与 `pointer-events-none`，`href="/de/de/search"`（记录基线分页与链接瑕疵） |
| 仓库自带 `tools/e2e-verify.php --mode=real` | 实测运行输出 `=== RESULT: 22 passed, 28 failed ===`（退出码 1）：22 个 PASS 覆盖 `/health`、`/de` 详情、sitemap、全部 6 项询价契约（201 首提、200 同幂等键重放同 `lead_no`、409/40901 同指纹不同键、201 新指纹）以及 8 项 HTML 泄漏排除；28 个 FAIL 全部是无前缀 URL 收到 307 而非 200/404 |
| 合成夹具价格/库存字段（纯 PHP 进程内 `ProductViewService::detail()`，不开端口） | `SYNTH-LM358-001`：`price` USD 0.60/0.52/0.48、`stock` qty 8000；`SYNTH-OPTO-005`：`price` USD 0.25（from 0.21）、`stock` qty 1200；`SYNTH-SPECIAL+1/2`：`status="inquiry_only"`、`price=null`、`stock` out_of_stock qty 0 |

### 2.4 停止与恢复后状态检查（VERIFIED）

- 停止顺序：Next.js（3000，`c2x5Fl`）→ Yii2（8080，`ozjNp3`）→ Ds Bit 8091（`uDEGba`）→ Ds Bit 8090（`tp2Dm3`），全部由任务管理器停止完成。
- 停止后 PowerShell `Get-NetTCPConnection` 检查：3000、8080、8090、8091、8092、18086 全部 FREE（无 `Listen`）。
- 停止后 `Win32_Process` 查询：无残留 `php.exe` 服务进程、无残留 `run_local.py`/`uvicorn` Python 进程。
- 停止后三个 worktree `git rev-parse HEAD` 与 `git status --porcelain`：HEAD 与启动前完全一致，`status --porcelain` 均为空（零代码改动）。
- 停止后清理：仅将我们本次在 `E:\workspace\.scratch\` 根下新建的 2 个临时验证小脚本移入交付目录 `evidence/` 归档（未清理或删除任何既有目录/资产）。
- 证据文件：`evidence/04_shutdown_and_cleanliness.txt`。

### 2.5 交付前补充的 PowerShell 精确命令实测与勘误（已写入最终手册）

为避免 PowerShell 5.1 语法细节坑，交付前在 PowerShell 工具中对文档里的具体命令片段做了原样执行（证据 `evidence/05_powershell_exact_command_checks.txt`）：
- `Invoke-RestMethod -Uri 'http://127.0.0.1:8090/api/health' -TimeoutSec 5` 原样执行成功，返回 `{"status":"ok","environment":"local-synthetic","service":"dsbit-admin-local"}`。
- M-11 游标分页两行 `curl.exe` 命令、`$cur = [uri]::EscapeDataString('synth:2')` 编码、以及联合检查里的 `curl.exe -s -D - ... -o $env:TEMP\morrishk_search_sample.json` + `Get-Content` 均原样执行通过（确认返回头含 `X-Request-Id`、`Cache-Control: no-store`、`X-Content-Type-Options: nosniff`，临时下载的 sample JSON 已删）。
- 发现 PowerShell 5.1 会吞掉 `php -r` 单/双引号参数里的内嵌双引号（两种常见写法均实测报 PHP warning / Parse error），故将 `LOCAL_TROUBLESHOOTING.md` §2/§3 中的 `php -r` 检查全部改为纯 PowerShell `Resolve-Path` / `Test-Path`（已原样实测返回正确路径与三个 `True`），全文不再有任何 `php -r` 可复制命令。
- 发现并修正 §5.1 `local_test_auth_enabled=False` 单行命令 `sys.path` 漏加根 `src` 导致 `No module named 'icpdf'` 的问题，修正后已原样实测 app 创建成功。
- 该轮补充检查临时启动的 8090（任务 `lVH3GH`）与 8080（任务 `Dwl9h3`）随后已通过任务管理器停止，停止后再次确认 3000/8080/8090/8091/8099/18086 端口全部 FREE、无残留 `php.exe` 进程、三个 worktree `git rev-parse HEAD` 不变且 `git status --porcelain` 均为空。

### 2.6 接手后的最终干净性复检（2026-12-26 19:35 +08:00，VERIFIED）

上一轮执行在最终收尾前被中断，接手后只做只读复检与文档收尾，未启动任何服务：
- 端口 `Get-NetTCPConnection -LocalPort <p> -State Listen`：3000、8080、8090、8091、8092、8099、18086 **全部 FREE**；
- `Win32_Process` 按命令行匹配 `run_local.py|uvicorn|php.exe -S 127.0.0.1|next start|next-server`：**无匹配进程**；
- 三个 worktree 的 `git rev-parse HEAD` / `branch --show-current` / `git status --porcelain`：与 Evidence 01 启动前基线完全一致，porcelain 行数均为 0（`dsbit-admin-03-dev`=`2b4ae71…`、`morrishk-site-foundation-wt`=`fd25ab5…`、`morrishk-site-wo-product-query`=`3283f66…`）；
- 本轮接手未启动服务、未修改任何业务文件、未创建提交、未合并、未 push；仅做文档收尾（修正启动手册 1 处交叉引用、追加本复检记录并生成 `DELIVERY.md` 与 `SHA256SUMS.txt`）。原始记录见 `evidence/04_shutdown_and_cleanliness.txt` 末尾「Final handover re-check」。

## 3. 静态确认但未启动执行（STATICALLY_CONFIRMED）事项

| 项 | 静态代码/配置依据 | 未作为进程执行的原因 |
|---|---|---|
| `PRODUCT_DATA_PROVIDER=dsbit` 服务实例返回 503/50301 | `config/api.php` 读 `PRODUCT_DATA_PROVIDER`；`ProductServiceFactory.php:33-36` 非 mock 即置 `providerBlocked=true` + `NullProductCache`；`ProductViewService::assertProviderUsable()` 在读缓存前抛 `ProviderConfigException`；`service/dsbit/DisabledDsBitProductProvider.php` 零网络 I/O | 本工单 §8 明确禁止「将 Mock 切换为真实 Provider」和「连接真实 Ds Bit 上游」，即便代码是 fail-closed 也不做实际启动切换 |
| `DSBIT_PRODUCT_READ_ENABLED=true` 服务实例返回 503/50301 | `config/api.php` `$envBool` 解析；`ProductServiceFactory.php:33-36` `dsbitFlag` 同分支阻断；既有 `SYNTHETIC_PUBLICATION_POLICY.md` 记载 | 本工单 §2C/§8 禁止将该开关置为 true 用于本次人工测试 |
| `local_test_auth_enabled=False` 通过单行 `python -c "...uvicorn.run(...)"` 启动为 8099 常驻服务 | `create_admin_app(AdminSettings(...))` 与 `uvicorn.run` 均为当前 `run_local.py` 同款调用 | 已在 PowerShell 实测 `sys.path` 同时含 `'admin/src'` 与 `'src'` 时 `create_admin_app(AdminSettings(local_test_auth_enabled=False))` 成功创建（输出 `APP_FACTORY_OK Ds Bit 管理后台（本地开发版）`；初稿漏加根 `'src'` 导致 `No module named 'icpdf'`，已修正并在 `evidence/05_powershell_exact_command_checks.txt` 记录），仅末尾 `uvicorn.run` 常驻监听步骤未单独启动该端口 |
| `next build --webpack` 在 `foundation-wt` 重新构建 | `package.json` `build` 脚本为 `next build`（Next 16 默认 Turbopack），`RUNBOOK.md` §4.2/§5.2 指定本机沙箱下加 `--webpack` | 现有 `.next` 已存在且本次 `next start` 实测通过，未额外重建以节省时间并避免改写构建缓存 |
| 可选 worktree `morrishk-site-wo-product-query` 的启动命令块与 `/de/product-finder` 访问 | 本次核实该目录存在、HEAD=`3283f66`、分支正确、工作区干净 | 本工单以 `foundation-wt` 为主目标，未在本次重启该 worktree（该 worktree 的端到端验证属于前一工单 `WO-WEB-PRODUCT-QUERY-LOCAL-01` 的测试结果） |
| 停服备用命令 `Stop-Process -Id $ownerPid`（无 `-Force`） | PowerShell 5.1 标准进程停止命令，配合端口 PID 查询块 | 本次进程停止全部由工具 `TaskStop` 执行（结果已 VERIFIED），未额外用 `Stop-Process` 杀进程 |
| `composer install` 命令示例（未在故障手册中执行） | `composer.phar` 路径与版本已 VERIFIED | 当前依赖完整无需安装，且工单禁止擅自联网/变更依赖环境 |

## 4. 未验证事项（NOT_VERIFIED）

1. **真实浏览器点击式 UI 自动化测试（Playwright/CDP 模拟鼠标点击按钮填表）**：本工单未代 Owner 执行浏览器自动点击验收，也未启动 GUI 浏览器。页面的按钮可见性、角色菜单过滤、表单交互步骤已依据静态代码（`static/app.js`、`permissions.py`、React 页面源码）与后端 HTTP 实测给出，最终页面人工点击结果须由 Owner 本人按 `LOCAL_MANUAL_TEST_CHECKLIST.md` 确认。
2. **Morrishk `/de/rfq` 页面表单通过浏览器 UI 点击提交产生 `lead_no`**：后端 `POST /api/v1/inquiries` 契约与 Server Action 代码逻辑已核实（其中后端接口由自带 `e2e-verify.php` 在本次运行中实测 6/6 通过），但本次未通过浏览器点击表单完整走一遍 UI 流程（标记为 UI 步骤待 Owner 验证）。
3. **307 中间件循环的根因修复效果**：未修改 `middleware.ts`（本工单禁止改代码），仅确认非默认语言前缀路由（`/de` 等）可正常访问；无法给出“默认英文无前缀 URL 可用”的承诺。
4. **系统默认 Node 24 / pnpm 包装命令的可用性**：已验证全局 Node 是 `v24.21.0` 不符合 `engines`（并知悉 `wmic` 拦截），未按受支持路径以外的方式去运行 `pnpm dev`/`pnpm build`。
5. **联网安装缺失依赖的恢复流程**（如 `composer install` 或 `pip install` 完整安装过程）：当前依赖完整无需安装，本工单未执行联网安装，其离线/镜像可用性为 `NOT_VERIFIED`。
6. **长时间稳定性（数小时挂起、超时过期边界）**：本次启动验证持续约 3～4 分钟，未验证超过会话超时（Ds Bit 空闲 900s / 绝对 3600s）后的 UI 表现（仅静态代码参数确认）。

## 5. 验收标准对照（AC-01 ～ AC-11）

| AC | 对应交付位置 | 满足说明 |
|---|---|---|
| AC-01 Ds Bit 路径/入口/依赖/启动明确 | 启动手册 §2.1/§4 第一步；盘点文档 §1 | 已核实绝对路径、`admin/run_local.py`、`create_admin_app`、`.venv` Python 3.13.14 |
| AC-02 Morrishk 后端路径/入口/依赖/启动明确 | 启动手册 §2.2/§4 第二步；盘点文档 §2 | `web/api/router.php` + `web/api/index.php`，PHP 7.4.3 绝对路径，vendor 符号链接状态披露 |
| AC-03 Morrishk 前端路径/入口/依赖/启动明确 | 启动手册 §4 第三步；盘点文档 §2 | `frontend/`、Node 22 `node.exe` 直调 `next start` 及 webpack 构建说明 |
| AC-04 监听地址/端口/浏览器地址明确 | 启动手册 §1 端口总表；盘点文档 §1/§2 | 8090、8080、3000 实测可用，浏览器地址明确写 `/de` 前缀避开基线 307 |
| AC-05 合成 Mock 模式明确且不误连真实上游 | 启动手册 §3；清单 Q-05/J-01～J-04 | `API_MODE=real` + `PRODUCT_DATA_PROVIDER=mock` + 双开关 fail-closed 代码级证明与实测 |
| AC-06 登录方式与本地测试数据准备明确 | 启动手册 §4 第一步登录表；清单 A-01～A-21 | 5 个测试账号、口令留空/`fail` 规则、初始无产品的实测事实与手工创建步骤 |
| AC-07 可复制的启动/健康检查/停止命令 | 启动手册 §4/§7 | 全部 PowerShell 5.1 语法（`$env:`、`&`、`Invoke-WebRequest`、`curl.exe`、`Get-NetTCPConnection`） |
| AC-08 可直接使用的人工测试清单 | `LOCAL_MANUAL_TEST_CHECKLIST.md` | 覆盖工单 §5 全部要求点，含联合检查与接口关系说明 |
| AC-09 常见启动问题处理说明 | `LOCAL_TROUBLESHOOTING.md` | 覆盖工单 §6 全部 11 类 + 本项目特有 307/缓存/锁号等 7 类现象，均给原因/检查命令/安全处理/Owner 决策点 |
| AC-10 实际验证与未验证事项明确区分 | 本文件 + 各手册逐条标签 | 严格区分 `VERIFIED` / `STATICALLY_CONFIRMED` / `NOT_VERIFIED`，并披露 PowerShell 验证构成 |
| AC-11 未改业务代码/未远程推送/未部署/未连真实上游 | §2.4 与 evidence 04 | 测试前后三处 worktree HEAD 不变、`git status --porcelain` 为空，无任何 push 或外网业务连接 |
