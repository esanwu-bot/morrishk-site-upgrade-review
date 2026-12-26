# 常见问题与异常处理手册（LOCAL_TROUBLESHOOTING）

- 适用工单：`WO-DSB-MORRISHK-LOCAL-STARTUP-GUIDE-01`
- 总原则：**绝不**通过删除现有数据、重建数据库、执行迁移、清空目录（如 `rm -rf`、`Remove-Item -Recurse` 删 `vendor`/`node_modules`/`runtime`/`.next`）、覆盖配置文件、清理 worktree、关闭安全检查或强行 kill 无关进程来“解决”问题。遇到无法确认的情况，停止操作并把报错窗口全文交给技术负责人或 Owner 决策。

下文「检查命令」大多可在任意临时 PowerShell 窗口运行（只读检查）；需要重启服务的处置命令已标明在哪个服务窗口执行。

---

## 1. 端口被占用（8090 / 8080 / 3000 启动报 Address already in use）

- **可能原因**：上一次启动的服务窗口未关闭；别的程序占用了端口；旧窗口关闭了但子进程仍在监听。
- **检查命令**（PowerShell，状态：**VERIFIED**）：

  ```powershell
  # 将端口号替换为报错的端口（例如 8080）
  $c = Get-NetTCPConnection -LocalPort 8080 -State Listen -ErrorAction SilentlyContinue
  if ($c) {
    $c | Select-Object LocalAddress, LocalPort, OwningProcess
    $c | ForEach-Object { Get-CimInstance Win32_Process -Filter "ProcessId = $($_.OwningProcess)" | Select-Object ProcessId, Name, CommandLine } | Format-List
  } else {
    'Port 8080 has NO listener'
  }
  ```

- **安全处理方式**：
  1. 若查到的进程就是上次启动的本项目进程（命令行含 `next ... start`、`php.exe -S 127.0.0.1:8080` 或 `admin/run_local.py`）：优先回到对应窗口按 `Ctrl+C` 停止；找不到窗口时确认 PID 后用 `Stop-Process -Id <PID>`（不带 `-Force`）停止。**状态：STATICALLY_CONFIRMED**（常规 PID 定向停止）。
  2. 若占用者是**别的程序**（不属于自己的命令行）：**不要终止它**！改用本机其他空闲端口（例如 Ds Bit Admin 换 `$env:DS_ADMIN_PORT='8091'`；Yii2 换 `-S 127.0.0.1:18080` 并同步把 Next 的 `$env:API_BASE_URL` 改为 `'http://127.0.0.1:18080/api/v1'`；Next 换 `-p 3001`）。改端口的环境变量命令与 `LOCAL_STARTUP_GUIDE.md` 对应块相同（端口换数值，状态 **VERIFIED** 的变量传值机制 + **STATICALLY_CONFIRMED** 的新端口参数）。
- **需要 Owner 决策的情况**：占用进程无法确认归属、属于其他同事/其他重要任务；或者需要永久更换默认端口约定。

## 2. PHP 版本不符合要求 / 启动报类找不到或语法错误

- **可能原因**：直接敲了 `php -S ...` 用了系统默认 `php`（本机 PATH 上是 **PHP 8.0.2**），而本项目基线验收固定使用 **PHP 7.4.3 NTS**；或入口写成了 `web/index.php`（旧站入口会加载 `config/web.php`、Session/后台逻辑，错误）。
- **检查命令**（PowerShell，状态：**VERIFIED**）：

  ```powershell
  php -v
  & 'D:\phpstudy_pro\Extensions\php\php7.4.3nts\php.exe' -v
  # 在 E:\workspace\独立站\morrishk-site-foundation-wt 根目录用 PowerShell 原生解析 vendor 真实路径（不打印任何秘密）
  Resolve-Path '.\vendor\autoload.php' | Select-Object -ExpandProperty Path
  ```

- **安全处理方式**：停止错误进程，按 `LOCAL_STARTUP_GUIDE.md` 第二步使用完整路径 `D:\phpstudy_pro\Extensions\php\php7.4.3nts\php.exe` 与 `-t web/api web/api/router.php` 启动；`Yii2 /api/v1/health` 应返回 `code:0`、`db_configured:false`（状态：**VERIFIED**）。
- **需要 Owner 决策的情况**：若必须统一改用 PHP 8.0 或升级 PHP，需另开兼容性工单评估，不在本手册范围内处理。

## 3. Composer 依赖缺失（`vendor/autoload.php` 找不到、`yii\BaseYii` 不存在）

- **可能原因**：本 worktree 的 `vendor` 是指向主检出 `E:\workspace\独立站\morrishk-site\vendor` 的符号链接，若主检出被移动/删除或 `vendor` 内容被误删，链接失效。
- **检查命令**（在 `E:\workspace\独立站\morrishk-site-foundation-wt` 执行；PowerShell，状态：**VERIFIED**）：

  ```powershell
  Get-Item '.\vendor' | Select-Object FullName, LinkType, Target
  Test-Path '.\vendor\autoload.php'
  Test-Path '.\vendor\yiisoft\yii2\Yii.php'
  Test-Path '.\vendor\yiisoft\yii2\BaseYii.php'
  ```

  预期最后三条 `Test-Path` 均为 `True`（本机实测 `autoload.php` 存在；`realpath` 解析到 `E:\workspace\独立站\morrishk-site\vendor\autoload.php`，Yii 类存在）。注：本手册刻意不在 PowerShell 5.1 中用 `php -r "..."` 内嵌引号执行单行 PHP，因为 PowerShell 5.1 对原生命令内嵌双引号有吞引号缺陷（本次实测会报 PHP Parse error），改用纯 PowerShell 路径检查。
- **安全处理方式**：先恢复主检出目录位置，让符号链接重新指向有效 `vendor`。不要在未确认环境变量下盲目执行 `composer install`（composer 默认可能下载或更新包，且非交互环境容易变更 lock/vendor）。
- **需要 Owner 决策的情况**：确认需要重新安装依赖时，由 Owner 明确授权在指定目录运行 `& 'D:\phpstudy_pro\Extensions\php\php7.4.3nts\php.exe' 'D:\phpstudy_pro\Extensions\composer2.5.8\composer.phar' install`（本手册不主动执行；状态：**NOT_VERIFIED** 本机网络/镜像可达性未验证）。

## 4. Node.js / pnpm 版本不符合要求（`ERR_PNPM_UNSUPPORTED_ENGINE`、`wmic` 拦截、Turbopack 报错）

- **可能原因**：
  - 直接运行全局 `pnpm` / `pnpm dev`：默认 `pnpm` 脚本绑定到 `D:\Program Files (x86)\nodejs\node.exe`（**Node v24.21.0**），超出 `frontend/package.json` 的 `engines.node >=22.0.0 <23.0.0`（且 `.npmrc` 有 `engine-strict=true`），报 `ERR_PNPM_UNSUPPORTED_ENGINE`；非零退出还可能触发沙箱拦截 `wmic.exe`（黑名单程序，不可绕过）。
  - 在跨目录联接的 `node_modules` 下跑 Next 16 默认 Turbopack（`next build` 不带 `--webpack`）：报找不到 `next/package.json` 或触发 `wmic` 拦截。
  - `.nvmrc` / `.node-version` 写的是 `22.22.2`，而本机已装可用版本是 `22.23.4`（满足 `>=22 <23` 范围，非精确 22.22.2 属已披露事实，不影响运行）。
- **检查命令**（PowerShell，状态：**VERIFIED**）：

  ```powershell
  & 'C:\Users\Administrator\.workbuddy-ai\binaries\node\versions\22.23.4-6\node.exe' -v
  & 'C:\Users\Administrator\.workbuddy-ai\binaries\node\versions\22.23.4-6\node.exe' 'D:\Program Files (x86)\nodejs\node_modules\corepack\dist\pnpm.js' --version
  Test-Path '.\node_modules\next\package.json'
  ```

- **安全处理方式**：不使用 `pnpm dev` / `pnpm start` 包装命令；直接按手册用 Node 22 的 `node.exe` 调用 `node_modules\next\dist\bin\next start -p 3000 -H 127.0.0.1`。如必须构建，用 `next build --webpack`（加 `--webpack`，不改 `package.json`）。
- **需要 Owner 决策的情况**：是否要把 `.nvmrc` 从 `22.22.2` 统一为 `22.23.4` 或安装精确 `22.22.2`（需改文件，超出本工单权限）。

## 5. Python 依赖缺失（Ds Bit Admin 报 `ModuleNotFoundError: No module named 'fastapi'` / `uvicorn`）

- **可能原因**：用了系统 `python` 而不是 worktree 自带的 `.venv\Scripts\python.exe`；或虚拟环境被移动破坏（Windows venv 路径硬编码，**不可**直接搬移 `.venv` 文件夹）。
- **检查命令**（在 `E:\workspace\.scratch\dsbit-admin-03-dev` 执行；PowerShell，状态：**VERIFIED**）：

  ```powershell
  Test-Path '.\.venv\Scripts\python.exe'
  & '.\.venv\Scripts\python.exe' --version
  & '.\.venv\Scripts\python.exe' -c "import fastapi, uvicorn, pydantic, jwt; print('OK')"
  ```

- **安全处理方式**：始终用 `& '.\.venv\Scripts\python.exe' 'admin\run_local.py'` 全路径启动。如果 `.venv` 损坏，不要删原 `.venv` 目录，先报告 Owner。
- **需要 Owner 决策的情况**：重建 venv 或执行 `pip install`（需要写环境/网络权限，需 Owner 单独批准；本工单未做也不验证联网安装）。

## 6. 环境变量缺失或配错（模式不生效、前端走内置假数据、503 报错）

- **可能原因**：
  - 在错误的 PowerShell 窗口里设置了 `$env:` 变量——PowerShell 的 `$env:` 只对**当前窗口**及其子进程生效，换窗口不会自动继承；因此手册要求每个服务都在**同一窗口内先设 `$env:` 再启动**。
  - 前端没设 `API_MODE=real`，默认按 `mock` 处理 → 页面显示前端内置假数据（如 `LM358DR`、`Recommended parts`），根本不访问 8080。
  - 误设 `PRODUCT_DATA_PROVIDER=dsbit` 或 `DSBIT_PRODUCT_READ_ENABLED=true` 或 `MOCK_SCENARIO` 非 `normal` → Yii2 返回 `503/50301`。
- **检查命令**（只查变量名与非秘密标志值；**绝不**把任何 `PASSWORD`/`TOKEN`/`KEY` 的值打印出来）：
  - 检查窗口内模式变量（非秘密布尔/模式标志）：**VERIFIED**

  ```powershell
  "PRODUCT_DATA_PROVIDER=$env:PRODUCT_DATA_PROVIDER"
  "MOCK_SCENARIO=$env:MOCK_SCENARIO"
  "DSBIT_PRODUCT_READ_ENABLED=$env:DSBIT_PRODUCT_READ_ENABLED"
  "API_MODE=$env:API_MODE"
  "API_BASE_URL=$env:API_BASE_URL"
  "API_TIMEOUT_MS=$env:API_TIMEOUT_MS"
  ```

  对于运行中的服务，以上窗口变量只能在该服务自己的窗口里回显验证（服务启动后另开的窗口是新环境）；也可以用接口响应交叉验证：
  - 用 `curl.exe -s http://127.0.0.1:8080/api/v1/health` 看 `data.provider` 是否为 `"mock"`（状态：**VERIFIED**）。
- **安全处理方式**：关闭配错的服务窗口，重新打开 PowerShell 窗口严格按 `LOCAL_STARTUP_GUIDE.md` 对应步骤复制整段命令（含 `$env:` 赋值）启动。用接口 `/health` 的 `provider` 字段确认模式已生效。
- **需要 Owner 决策的情况**：Owner 想改测其他 `MOCK_SCENARIO`（如 `empty`/`auth`/`forbidden`/`malformed`）属于正常本地合成场景测试，可自行在窗口 B 停止后改值重启；但**不得**启用 `dsbit` provider 或真实读取开关。

## 7. 数据初始化缺失（Ds Bit 打开产品列表是空的）

- **可能原因**：这是当前代码的**设计事实而非故障**——`create_admin_app` 只调用 `seed_local_test_users` 播种 5 个测试用户（`app.py:88-118`），不预置产品；纯内存 `InMemoryAdminStore` 进程重启后手工数据清空。
- **检查命令**：登录后 `GET /api/auth/local/test-users` 应返回 5 个用户（PowerShell，状态：**VERIFIED**）：

  ```powershell
  Invoke-RestMethod -Uri 'http://127.0.0.1:8090/api/auth/local/test-users' -TimeoutSec 5
  ```

- **安全处理方式**：用 `prod_mgr` 登录在「产品主档」手工创建 1～2 条合成测试产品（见人工测试清单 A-13）。切勿去改数据库、跑迁移或注入 SQL（本应用根本没有配置数据库）。
- **需要 Owner 决策的情况**：Owner 希望内置一批“每次启动都自动存在”的固定演示产品——那需要修改 `seed` 代码，属于新功能改动，须另立工单授权（本工单不改代码）。

## 8. API 连接失败 / 50301 / 空结果判断错误

- **可能原因**：
  - `curl.exe http://127.0.0.1:8080/api/v1/...` 报连接拒绝 → Yii2（8080）没启动或已退出。
  - 返回 HTTP `503` `{"code":50301,...}` → 属于 fail-closed：要么 `MOCK_SCENARIO` 是 `timeout`/`auth`/`forbidden`/`malformed` 或未知值，要么 `PRODUCT_DATA_PROVIDER` / `DSBIT_PRODUCT_READ_ENABLED` 被设成了禁用状态，要么 single-flight 锁等待超时（极少见，见 RUNBOOK）。
  - 浏览器直接访问 `http://127.0.0.1:8080/api/v1`（不带具体路由）或非 `/api/v1` 路径返回 404 `40401` → 路由白名单只有 `health`、`home`、`search`、`models/<mpn>`、`inquiries` 五条。
- **检查命令**（PowerShell，状态：**VERIFIED**）：

  ```powershell
  curl.exe -s -i http://127.0.0.1:8080/api/v1/health
  curl.exe -s -i "http://127.0.0.1:8080/api/v1/search?q=SYNTH"
  # 查看最近 20 行本地白名单审计日志（无密码/Token，只含脱敏字段与错误分类）
  Get-Content 'E:\workspace\独立站\morrishk-site-foundation-wt\runtime\api\logs\api-audit.jsonl' -Tail 20 -ErrorAction SilentlyContinue
  ```

- **安全处理方式**：对照窗口 B 的环境变量值恢复 `PRODUCT_DATA_PROVIDER=mock`、`MOCK_SCENARIO=normal`、`DSBIT_PRODUCT_READ_ENABLED=false` 并重启窗口 B。区分 `items: []`（查询无匹配，HTTP 200，正常空结果）与 `code:50301`（数据源/上游不可用，HTTP 503）。
- **需要 Owner 决策的情况**：持续 503 但环境变量确认全部是 `mock`/`normal`/`false`，需要开发排查 single-flight 锁文件或本地缓存状态（不要自行删除 `runtime/api` 下文件）。

## 9. 前端无法访问后端（页面显示上游不可用 / 内置 Mock 数据混淆）

- **可能原因**：
  - Yii2 未启动（8080 无监听）→ Next 服务端 fetch 连接拒绝，归类为 `network` 错误。
  - 前端漏设 `API_MODE=real`（默认 `mock`）→ 页面**不会报错**，而是悄悄显示内置假数据（特征：首页标题为 `Recommended parts` 且出现非 `SYNTH-` 的 `LM358DR` 等型号，没有 `SYNTH-LM358-001`）。
  - 把 `API_BASE_URL` 末尾多写了斜杠或路径漏了 `/api/v1`（代码会去掉尾部斜杠，但路径必须含 `/api/v1`）。
- **检查命令**（PowerShell，状态：**VERIFIED**）：

  ```powershell
  # 1. 直接绕过前端验证后端本身健康
  curl.exe -s http://127.0.0.1:8080/api/v1/health

  # 2. 用未命中服务端 fetch 缓存的新查询词访问前端页面，并检查内容来源
  $u = 'http://127.0.0.1:3000/de/search?q=SYNTH-CONN-CHECK-7744'
  $r = Invoke-WebRequest -Uri $u -UseBasicParsing -TimeoutSec 15
  "Status=$($r.StatusCode)"
  "HasSyntheticBadge=$($r.Content.Contains('SYNTHETIC DATA / NOT LIVE DSBIT'))"
  "HasBuiltinMockParts=$($r.Content.Contains('LM358DR'))"
  ```

- **安全处理方式**：
  1. 先保证 Yii2（8080）`health` 正常；
  2. 重启窗口 C 的 Next.js 并确认带 `$env:API_MODE = 'real'` 和 `$env:API_BASE_URL = 'http://127.0.0.1:8080/api/v1'`；
  3. **注意服务端 fetch 缓存**（`client.ts` 设置 `/home` revalidate 300s、`/search` revalidate 60s、`/models` revalidate 600s）：刚重启 Yii2 后立刻刷新**同一个 URL** 可能看到缓存中的旧响应（最多 60 秒）。检查“后端已恢复”时，换一个从未请求过的 `q` 关键词（如 `?q=SYNTH-RECOVER-7788`）立即验证，或等待对应秒数 TTL 过期后再刷新。**不要**去删除 `.next/cache` 目录（遵守不清理目录原则）。
- **需要 Owner 决策的情况**：若确认网络配置无误但 Next 持续请求错误地址，需要开发检查代码或 env 配置；禁止把 `API_BASE_URL` 改成公网地址或 `NEXT_PUBLIC_API_BASE_URL`。

## 10. 管理员登录失败（Ds Bit Admin）

- **可能原因与对应处理**：
  1. **输入了错误口令以外的特殊触发词**：本系统本地测试口令只认一个特殊值 `fail`（输入它模拟失败返回 401），其他任意非空口令或留空都通过（`auth.py`）。若看到 `401 UNAUTHENTICATED`，先确认口令框里没有残留 `fail`，清空留空再点登录。
  2. **连续失败达到 5 次被锁定**：`login_max_failures=5`、`login_lock_seconds=300`（锁定 300 秒）。**安全处理**：不要继续重试刷失败次数，等满 300 秒自动解锁；或者如果不需要保留当前内存业务数据，重启 Ds Bit Admin 进程可重置内存状态（**先向 Owner 说明重启会清空已建测试产品**，由 Owner 同意后执行，见 §12）。锁定判断逻辑来自代码 `config.py:41-42`（**STATICALLY_CONFIRMED**）。
  3. **同一账号并发会话超过 2 个被挤下线**：`max_concurrent_sessions=2`（绝对超时 3600s、空闲超时 900s）。开多个标签页或反复登录超过 2 次后，最早的会话会被撤销，旧页面请求返回 401/403。**处理**：重新登录即可；建议同一角色只保留一个活动浏览器窗口。
  4. **按钮点了没反应/提示 403「本地测试身份认证未启用」**：检查是否误把服务启动成了 `local_test_auth_enabled=False` 实例（`run_local.py` 默认是 `True`）。用 `Invoke-RestMethod http://127.0.0.1:8090/api/auth/local/test-users` 验证（返回 403 即说明该实例禁用了本地测试登录，状态：**VERIFIED**）。
- **需要 Owner 决策的情况**：是否要关闭 `local_test_auth_enabled` 进行特定安全测试（默认开启即可，无需 Owner 额外决策）；重启清空测试数据需 Owner 知情同意。

## 11. 服务启动后立即退出（闪退 / 窗口一闪而过 / 命令瞬间返回）

- **可能原因**：
  - **在双击或在脚本包装器里启动**：双击 `.bat` 时窗口报错后立刻关闭，看不到报错文本。务必打开 PowerShell 终端、进入目录后粘贴命令运行，让报错留在屏幕上。
  - **Ds Bit Admin 非回环绑定校验**：`AdminSettings` 强制 `bind_host` 必须是回环 IP（`must_be_loopback` 校验器），设成 `0.0.0.0` 会直接抛 `ValidationError` 退出（已实测拒绝）。
  - **端口占用**：uvicorn / php -S / next start 发现端口被占会直接报错退出（回到本文 §1 排查）。
  - **Python / PHP / Node 二进制路径打错**：路径不存在报“无法识别为 cmdlet”。
- **检查命令**（PowerShell，状态：**VERIFIED**）：

  ```powershell
  Test-Path 'E:\workspace\.scratch\dsbit-admin-03-dev\.venv\Scripts\python.exe'
  Test-Path 'D:\phpstudy_pro\Extensions\php\php7.4.3nts\php.exe'
  Test-Path 'C:\Users\Administrator\.workbuddy-ai\binaries\node\versions\22.23.4-6\node.exe'
  Get-NetTCPConnection -LocalPort 8080 -State Listen -ErrorAction SilentlyContinue
  ```

- **安全处理方式**：把 PowerShell 终端里打印的完整报错文本（含最后 20 行）原样保存下来再处理；按手册核对目录与绝对路径重新启动一次。若再次同样退出，停止重试并上报报错原文。
- **需要 Owner 决策的情况**：代码或依赖环境需要修改才能启动时（本工单明确不修改业务代码，须由 Owner 另派修复任务）。

## 12. 本项目特有现象速查（非故障误判清单）

| 现象 | 定性 | 正确处理 |
|---|---|---|
| 打开 `http://127.0.0.1:3000/`、`/products`、`/search` 一直转圈或报 `ERR_TOO_MANY_REDIRECTS`；抓包看到 `307` + `x-middleware-rewrite: .../en/...` | **基线中间件行为**：Next 16.4.6 + next-intl `localePrefix: "as-needed"` 在完整 `frontend/src/middleware.ts` 下默认英文无前缀路由 307 自跳转（本次已在 `foundation-wt` 实测确认，改 `localhost` Host 或 `NEXT_LOCALE` Cookie 均无效）。`middleware.ts` 未做任何修改 | 直接使用 `/de`（或 `/ja`、`/es`、`/id`）前缀 URL，如 `http://127.0.0.1:3000/de`（HTTP 200 实测通过）。是否修复 `middleware.ts` 由 Owner 另派代码修复工单决策，**本手册不改它** |
| 运行 `php tools/e2e-verify.php --mode=real ...` 输出 `22 passed, 28 failed` 退出码 1 | **上述 307 循环导致的脚本误报**：脚本写死了无前缀 URL（`$base/`、`$base/products` 等），28 个失败项全部是期望 200/404 实收 307；22 个通过项已覆盖 `/health`、`/de/products/...`、sitemap 和全部 6 项询价契约 | 不要因为有 28 failed 就改业务代码或重装依赖；按本手册 §2.1/2.3 的 `/de/...` 地址与 API 直连检查人工核对（本次实测原始输出见 `evidence/03_morrishk_yii2_and_frontend.txt`） |
| `/health` 返回 `"db":"down"`、`"db_configured":false` | **正常安全设计**（本阶段禁用数据库，不注册 `db` 组件） | 只要 `code=0` 且 `data.provider="mock"` 即为正常，**不要**去配置或启动 MySQL |
| 刚把 `MOCK_SCENARIO` 从 `timeout` 切回 `normal`，页面还显示旧错误；或刚改回 `normal` 还有旧缓存数据 | Next 服务端 fetch 缓存 TTL 未到期（search 60s / home 300s / model 600s） | 换一个未请求过的新 `q` 关键词立即验证，或等待 TTL 过期后刷新；**不要**删缓存目录 |
| 在前端按 F12 Network 找不到 `/api/v1` 请求 | 正常架构：请求由 Next.js 服务端发出（RSC / Server Action），不经浏览器网络栈 | 看 Yii2 PowerShell 窗口的访问日志行来确认请求到达后端（命令检查 `curl.exe` 直连 `/api/v1` 另行验证） |
| `foundation-wt` 页面显示了 0.48 USD 价格或 8000 库存 | 夹具自带的固定合成数值（有 `SYNTHETIC DATA / NOT LIVE DSBIT` 徽标），Phase-1 页面未执行 B1 隐藏 | 只做合成标签看待，不作真实报价；若要验收纯询价无价格界面，按 `LOCAL_STARTUP_GUIDE.md` §5.2 用 `/de/product-finder`（需 Owner 决定使用哪个 worktree） |
