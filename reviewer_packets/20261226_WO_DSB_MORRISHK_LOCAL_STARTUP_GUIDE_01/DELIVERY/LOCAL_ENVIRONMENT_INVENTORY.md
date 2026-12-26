# 本地环境盘点清单（LOCAL_ENVIRONMENT_INVENTORY）

- 工单：`WO-DSB-MORRISHK-LOCAL-STARTUP-GUIDE-01`
- 盘点时间：2026-12-26（全部数值来自本机只读命令实测，非历史报告照搬）
- 盘点方式：只读 Git/文件/进程端口/运行时版本检查，未修改任何文件或仓库状态。

## 1. Ds Bit Admin 盘点

| 项目 | 实测值 |
|---|---|
| 工作区绝对路径 | `E:\workspace\.scratch\dsbit-admin-03-dev` |
| 所属主仓库（Git dir） | worktree `.git` 文件指向 `E:/workspace/icpdf-extractor/.git/worktrees/dsbit-admin-03-dev`（即 `icpdf-extractor` 仓库的 linked worktree，不是 `morrishk-site` 仓库） |
| 当前分支 | `feat/dsbit-admin-local-dev-wo03` |
| HEAD commit | `2b4ae719bfc96aedb02633b51cf39a9570971331`（与 WO-DSB-ADMIN-03 已 `OWNER_ACCEPTED` 冻结测试提交一致） |
| 工作区状态 | 干净（`git status --porcelain` 输出为空；仅 `.pytest_cache`、`__pycache__` 等被 `.gitignore` 忽略的目录） |
| 正确启动入口 | `E:\workspace\.scratch\dsbit-admin-03-dev\admin\run_local.py`（脚本内部自动把 `admin/src` 与仓库根 `src` 插入 `sys.path`） |
| 应用工厂 | `dsbit_admin.app:create_admin_app`（位于 `admin/src/dsbit_admin/app.py:103`；`dsbit_admin.app:create_app` **不存在**，不得使用） |
| 启动参数来源 | `run_local.py` 仅读服务端环境变量 **`DS_ADMIN_PORT`**（整数，默认 `8090`）；`bind_host` 在代码中硬编码为 `127.0.0.1`，且 `AdminSettings` 的 Pydantic 校验器拒绝任何非回环 IP（实测传 `0.0.0.0` 抛 `ValidationError`） |
| Python 虚拟环境路径 | `E:\workspace\.scratch\dsbit-admin-03-dev\.venv`（注意在**仓库根下** `.venv`，不是 `admin/.venv`） |
| Python 版本 | `3.13.14`（`admin/pyproject.toml` 声明 `requires-python = ">=3.12"`，当前 3.13.14 满足） |
| 依赖安装状态（实测可 import） | `fastapi 0.168.5`、`uvicorn 0.58.0`、`pydantic 2.14.4`，另有 `PyJWT`、`httpx`、`pytest`（pyproject 依赖声明：`fastapi>=0.115`、`pydantic>=2.7`、`PyJWT>=2.8,<3`、dev 含 `pytest>=8.0`、`httpx>=0.27`、`uvicorn>=0.30`） |
| 前端形态 | 无需 Node/Next 构建：FastAPI 进程同源挂载 `/static` 并返回 `static/index.html`（原生 HTML/CSS/JS SPA） |
| 配置文件与环境变量 | 无 `.env` 文件需求；`AdminSettings` 内置默认值（`local_test_auth_enabled=True`、`session_absolute_ttl_seconds=3600`、`session_idle_ttl_seconds=900`、`max_concurrent_sessions=2`、`login_max_failures=5`、`login_lock_seconds=300`）。`run_local.py` **不读取**环境变量覆盖 `local_test_auth_enabled`，该开关只能通过代码参数传入 |
| 监听地址与端口 | 默认 `127.0.0.1:8090`（`DS_ADMIN_PORT` 覆盖）；实测盘点时 8090、8091 均空闲，测试结束后已释放 |
| 健康检查 | `GET /api/health` → `{"status":"ok","environment":"local-synthetic","service":"dsbit-admin-local"}`（实测 HTTP 200） |
| 接口自文档 | `http://127.0.0.1:8090/api/docs`（OpenAPI JSON 位于 `/api/openapi.json`） |
| 管理员登录入口与初始化 | 页面 `/` 提供本地测试身份卡片登录（`POST /api/auth/local-login`，字段 `username` + `test_password`，口令留空通过、填 `fail` 模拟 401 失败）与模拟 OIDC 授权码流程（`/api/auth/oidc/login-url` → `simulate-oidc-code` → `/api/auth/oidc/callback`） |
| 本地测试账号（启动时播种） | `seed_local_test_users` 固定播种 5 个：`admin_sys`(R1)、`prod_mgr`(R2)、`prod_rev`(R3)、`pub_mgr`(R4)、`viewer`(R5)，无真实密码存储 |
| 本地测试数据来源 | 纯内存 `InMemoryAdminStore` + 纯内存 `InMemoryAuditSink`；**只播种 5 个用户、不播种产品**（实测 `GET /api/products` 初始 `total=0`）；产品/身份/文档由用户在页面上手工创建合成记录；进程停止后全部内存数据消失 |
| 存储/网络/上游边界 | 零数据库驱动、零 SQL、零外部连接；OIDC issuer 为 `.invalid` 保留域名（`https://dsbit-admin-oidc.local.invalid/realms/dsbit-admin`）；默认 `product_read_transport` 为 `_UnconfiguredTransport`（未配置上游直接 fail-closed） |
| 双实例支持 | 支持：已通过两个独立 `run_local.py` 进程（`DS_ADMIN_PORT=8090` 与 `DS_ADMIN_PORT=8091`）实测同时运行且内存库互相隔离；`local_test_auth_enabled=False` 变体已通过进程内 `TestClient` 实测三个本地登录入口返回 403。此前 R1 Smoke 报告（`smoke_r1_output.txt`）也曾用 8098/8099 双实例完成验证 |

## 2. Morrishk 候选人工测试 worktree 盘点（主目标）

| 项目 | 实测值 |
|---|---|
| 工作区绝对路径 | `E:\workspace\独立站\morrishk-site-foundation-wt` |
| 所属主仓库（Git dir） | worktree `.git` 文件指向 `E:/workspace/独立站/morrishk-site/.git/worktrees/morrishk-site-foundation-wt` |
| 当前分支 | `feat/20261225-morrishk-site-foundation-01` |
| HEAD commit | `fd25ab5811f9111c24cfd9f7309bcb171f68dbf9` |
| 工作区状态 | 干净（`git status --porcelain` 输出为空；测试前后 HEAD 与状态均未改变） |
| 后端入口 | 本地 API 入口脚本：`web\api\index.php`（独立 Yii2 Web Application 入口，加载 `config/api.php`，`baseUrl=/api/v1`，默认 `YII_ENV=prod`、`YII_DEBUG=false` 除非 `MORRISHK_API_DEBUG=1`）；内置服务器路由器：`web\api\router.php`（只把 `/api/v1` 前缀交给 `index.php`，其余直接返回 JSON `404/40401`）。**不使用** `web/index.php`（旧站入口） |
| 前端入口 | Next.js App Router 项目：`frontend/`（包名 `morrishk-web`，`next@16.4.6`、`react@19.3.1`、`next-intl@4.15.1`），页面位于 `frontend/src/app/[locale]/`（`page.tsx` 首页、`products/(catalog)/page.tsx` 列表、`products/[mpn]/page.tsx` 详情、`search/page.tsx` 搜索、`categories/[slug]/page.tsx` 分类、`rfq/page.tsx` 询价），RSC/Server Action 调 `frontend/src/lib/api/client.ts` |
| PHP 版本要求与实测 | `composer.lock` platform `"php": ">=5.6.0"`、`composer.json` `yiisoft/yii2: ~2.0.14`；仓库验收手册 `RUNBOOK.md` 指定 **PHP 7.4.3 NTS**（`D:\phpstudy_pro\Extensions\php\php7.4.3nts\php.exe`，实测存在且为 `PHP 7.4.3`）。注意：系统默认 `php` 命令解析为 **PHP 8.0.2**（`D:\phpstudy_pro` 下另有 `php7.3.4nts`、`php8.0.2nts`），故命令必须写 PHP 7.4.3 绝对路径 |
| Composer 版本与路径 | `D:\phpstudy_pro\Extensions\composer2.5.8\composer.phar`（实测 `Composer version 2.5.8`）；`PATH` 中的 `composer` 是无 `.bat` 扩展的 shell 包装脚本，直接 `php <path>\composer` 无法解析，应调用 `.phar` |
| PHP 依赖状态 | `vendor` 为符号链接 `-> /e/workspace/独立站/morrishk-site/vendor`；`realpath('vendor/autoload.php')` = `E:\workspace\独立站\morrishk-site\vendor\autoload.php`，`class_exists('yii\BaseYii')` 为 `true`。**依赖已安装，无需运行 composer install**。副作用：若主检出 `E:\workspace\独立站\morrishk-site` 的 `vendor` 被移动或删除，`foundation-wt` 会受影响 |
| Node.js 版本要求与实测 | `package.json` `engines.node` 为 `>=22.0.0 <23.0.0`，`.npmrc` 含 `engine-strict=true`；`.node-version`/`.nvmrc` 文件值为 `22.22.2`。本机验收使用并实测通过 `C:\Users\Administrator\.workbuddy-ai\binaries\node\versions\22.23.4-6\node.exe`（`v22.23.4`）。`D:\Program Files (x86)\nodejs` 下全局 node 为 **v24.21.0**（不符合 engines） |
| pnpm 版本与正确调用 | 要求 `>=9.0.0 <10.0.0`（`packageManager: pnpm@9.12.0`）。实测 `& node.exe 'D:\Program Files (x86)\nodejs\node_modules\corepack\dist\pnpm.js' --version` 在 Node 22 下输出 `9.12.0`。直接运行全局 `pnpm` 会走到 Node 24 并报引擎错误 |
| 前端依赖状态 | `frontend/node_modules` 已存在（内部包为指向主检出 `morrishk-site/frontend/node_modules/.pnpm/...` 的符号链接）；`frontend/.next/BUILD_ID` 已存在（值 `IvKI0rvAVLC5jPHIFph68`，本次直接 `next start` 实测可正常提供服务） |
| `.env` 与本地配置文件 | 根目录 `.env`、`.env.local`、`frontend/.env`、`frontend/.env`（实际无）、`frontend/.env.local`、`frontend/.env.production` **全部不存在**（仅有 `.env.example` 模板）。Mock 模式下完全靠启动时 `$env:` 进程环境变量驱动，不需要创建 `.env` 文件。`config/api.php` **不加载** `config/web.php`，也不注册 `db`/`mailer`/debug/gii，不开放 CORS |
| 安全模式变量 | 前端 `API_MODE=real`、`API_BASE_URL=http://127.0.0.1:8080/api/v1`、`API_TIMEOUT_MS=8000`；Yii2 `PRODUCT_DATA_PROVIDER=mock`、`MOCK_SCENARIO=normal`、`DSBIT_PRODUCT_READ_ENABLED=false`（含义与 fail-closed 机制详见启动手册 §3） |
| 监听地址与端口（工单待核实值复核） | 工单给出的 `Yii2 127.0.0.1:8080` 与 `Next 127.0.0.1:3000` **核实仍然有效且可用**：本次以该端口实测启动成功并返回正常响应；盘点与测试后两端口均已释放。Next `start` 不加 `-H` 时默认监听 `0.0.0.0`，建议显式加 `-H 127.0.0.1` 只监听回环（本次已用 `-H 127.0.0.1` 实测） |
| 浏览器访问地址 | 实测 HTTP 200 地址：`http://127.0.0.1:3000/de`（首页）、`/de/products`、`/de/search?q=SYNTH`、`/de/products/SYNTH-LM358-001`、`/de/rfq`（`/ja`、`/es`、`/id` 前缀亦 200）。无前缀 `/`、`/products` 等实测 **307 自跳转** |
| 健康检查与可用测试值 | Yii2 `GET http://127.0.0.1:8080/api/v1/health`（`db_configured=false`、`provider="mock"`）；公开合成型号：`SYNTH-LM358-001`、`SYNTH-OPTO-005`（版本 null）、`SYNTH-SPECIAL+1/2`（纯询价 `inquiry_only`）；未公开返回 404 型号：`SYNTH-PEND-BOTH-002`、`SYNTH-PEND-BRAND-003`、`SYNTH-PEND-MPN-004`、`SYNTH-ILLEGAL-011`、`SYNTH-MULTIDOC-012` |
| 敏感配置与环境变量检查 | 当前 WorkBuddy shell 环境中无 `MORRISHK_*`、无 Keycloak、无 Ds Bit 业务凭证（仅匹配到宿主自身的 `CODEBUDDY_*_TOKEN` 等工具 token，名称已记录于 evidence，未打印任何值）；`.env.example` 中的 DB/SMTP/Cloudflare 键在 `config/api.php` 中完全不被读取 |

## 3. 与「产品查询闭环 worktree」的对照（避免混淆）

| 对比项 | `morrishk-site-foundation-wt`（本手册主目标） | `morrishk-site-wo-product-query`（WO-WEB-PRODUCT-QUERY-LOCAL-01 交付） |
|---|---|---|
| 绝对路径 | `E:\workspace\独立站\morrishk-site-foundation-wt` | `E:\workspace\.scratch\morrishk-site-wo-product-query` |
| 分支 | `feat/20261225-morrishk-site-foundation-01` | `feat/wo-web-product-query-local-01` |
| HEAD commit | `fd25ab5811f9111c24cfd9f7309bcb171f68dbf9` | `3283f66fb3658906805e063758fecf248f0cf98b`（父 commit 正是左侧 `fd25ab5`） |
| 工作区 dirty | 0 | 0 |
| `/api/v1` 路由数 | 5 条（`health`、`home`、`search`、`models/<mpn>`、`inquiries`） | 7 条（保留左侧 5 条 + 新增 `products/query`、`products/detail/<key>`） |
| 产品查询页面 | `/de/search`、`/de/products`、`/de/products/<mpn>`（Phase-1 旧页） | 新增 `/de/product-finder`（品牌前置、多文档、主文档 null 等） |
| UI 游标分页 | `/search` 页大小固定 20、公开项仅 3 → 按钮禁用，且 `/de` 下 href 拼成 `/de/de/search` | 支持页大小 1/2/3/20，Next/Prev 游标透传实测可用（`SYNQ-PAGE` 系列数据） |
| B1 价格/库存/报价 | 部分公开合成夹具带合成美元价格与库存数字并显示（有 `SYNTHETIC` 徽标） | 完全不展示价格/库存/报价（严格 B1 纯询价） |
| 是否推送远程 | 分支未因本工单发生任何 push | Q9 裁定仅本地交付，**未推送任何远程**（bundle/patch 在仓库外目录） |
| 两者能否合并 | 本工单 §8 禁止合并分支，本次未合并、未修改任何代码 | 如需测试该列，直接单独启动该 worktree 即可（见启动手册 §5.2） |

## 4. 运行时版本与敏感环境核对摘要（实测原始记录见 evidence）

| 组件 | 默认 PATH 解析到的版本 | 手册指定使用的绝对路径与版本 | 验证状态 |
|---|---|---|---|
| `php` | `8.0.2` | `D:\phpstudy_pro\Extensions\php\php7.4.3nts\php.exe` → `7.4.3` | VERIFIED |
| `composer` | shell 脚本包装（直接 php 执行失败） | `D:\phpstudy_pro\Extensions\composer2.5.8\composer.phar` → `2.5.8` | VERIFIED |
| `node` | `v24.21.0`（来自 `D:\Program Files (x86)\nodejs`） | `C:\Users\Administrator\.workbuddy-ai\binaries\node\versions\22.23.4-6\node.exe` → `v22.23.4` | VERIFIED |
| `pnpm` | 包装脚本触发 Node 24 引擎错误 | 经 Node 22 执行 `corepack/dist/pnpm.js` → `9.12.0` | VERIFIED（仅版本查询，未用于安装/启动包装） |
| `python`（Ds Bit） | 系统 Python（未使用） | `E:\workspace\.scratch\dsbit-admin-03-dev\.venv\Scripts\python.exe` → `3.13.14` | VERIFIED |
| `curl` | — | 系统 `curl.exe` → `8.13.0` | VERIFIED |
