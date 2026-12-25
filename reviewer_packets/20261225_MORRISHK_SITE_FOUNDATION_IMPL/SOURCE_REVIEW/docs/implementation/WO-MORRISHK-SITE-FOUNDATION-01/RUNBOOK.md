# 运行手册（RUNBOOK）— Mock-only 本地验收

> 适用分支：`feat/20261225-morrishk-site-foundation-01`（基线 `ca9a5615fe24c5882eae6e8286b0073e8afe4524`）
> 范围：本地 synthetic / Mock-only 验收。**不包含**真实 Ds Bit、Keycloak、数据库、凭证、生产部署或浏览器直连 Yii2。

## 1. 环境与工具链

| 工具 | 路径 / 版本 | 说明 |
|---|---|---|
| PHP | `D:\phpstudy_pro\Extensions\php\php7.4.3nts\php.exe`（PHP 7.4.3 NTS） | 系统默认 `php` 为 8.0.2，验收命令必须显式使用 7.4.3 路径 |
| Node | `C:\Users\Administrator\.workbuddy-ai\binaries\node\versions\22.23.4-6\node.exe`（v22.23.4） | 全局 Node 24 不满足 `engines.node >=22 <23` 且 `engine-strict=true`；实际验证版本为 22.23.4（非精确 22.22.2，见验收报告披露） |
| pnpm | 9.12.0，经 `node "D:/Program Files (x86)/nodejs/node_modules/corepack/dist/pnpm.js"` 调用 | 不修改 `package.json` / `pnpm-lock.yaml` |
| Edge（可选） | `C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe` | 仅用于 CDP 响应式截图；无头模式默认最小布局宽度约 492px，360px 截图需用 CDP `Emulation.setDeviceMetricsOverride` |

Git Bash 中设置 Node 22 PATH：

```bash
export PATH="/c/Users/Administrator/.workbuddy-ai/binaries/node/versions/22.23.4-6:$PATH"
node -v   # v22.23.4
```

## 2. 环境变量

| 变量 | 位置 | 默认 | 说明 |
|---|---|---|---|
| `API_MODE` | Next.js 服务端 | `mock` | `mock` = 前端内置 Mock；`real` = Next.js 服务端请求 `API_BASE_URL` 指向的 Yii2 `/api/v1`（**不是**浏览器直连，也不代表连接 Ds Bit） |
| `API_BASE_URL` | Next.js 服务端 | `http://127.0.0.1:8080/api/v1` | 仅服务端读取；不得改为 `NEXT_PUBLIC_*`；不开放 CORS |
| `API_TIMEOUT_MS` | Next.js 服务端 | `8000` | 服务端请求超时；超时归类 `timeout`，不伪装 404/空结果 |
| `PRODUCT_DATA_PROVIDER` | Yii2 服务端 | `mock` | `mock` = 合成数据；`dsbit` = fail-closed 503（本轮不可启用） |
| `MOCK_SCENARIO` | Yii2 服务端（仅 provider=mock） | `normal` | `normal \| empty \| timeout \| auth \| forbidden \| malformed`；未知值启动即配置错误 |
| `DSBIT_PRODUCT_READ_ENABLED` | Yii2 服务端 | `false` | 设为 `true`（配合任意 provider）即 fail-closed 503，绝不回退 Mock |
| `MORRISHK_API_DEBUG` | Yii2 API 入口 | 未设置 | 仅 `=== '1'` 时开启 `YII_DEBUG`；生产/验收保持不设置 |

`MORRISHK_DSBIT_*`、真实凭证、真实数据库配置本轮不读取、不配置、不使用。

## 3. 方式一：前端独立 Mock（无需 Yii2 / DB / Ds Bit）

```bash
cd E:/workspace/独立站/morrishk-site-foundation-wt/frontend
export PATH="/c/Users/Administrator/.workbuddy-ai/binaries/node/versions/22.23.4-6:$PATH"
API_MODE=mock node node_modules/next/dist/bin/next start -p 3000
# 访问 http://127.0.0.1:3000/ （首页）、/products、/products/SYNTH-LM358-001（内置 Mock 型号）、/search?q=STM32、/rfq
```

- 此模式不发起任何业务 API 外呼；页面显示 `SYNTHETIC DATA / NOT LIVE DSBIT` 提示。
- 无 Yii2 进程监听 8080 亦可正常工作（验收时已确认 `YII2_PORT_LISTENING=0`）。

## 4. 方式二：`API_MODE=real` + `PRODUCT_DATA_PROVIDER=mock` 完整闭环

拓扑固定为：`Browser → Next.js（RSC / Server Actions）→ Yii2 /api/v1`。

### 4.1 启动 Yii2 API（端口 8080）

```bash
cd E:/workspace/独立站/morrishk-site-foundation-wt
"D:/phpstudy_pro/Extensions/php/php7.4.3nts/php.exe" -S 127.0.0.1:8080 -t web/api web/api/router.php
# 健康检查：curl http://127.0.0.1:8080/api/v1/health
```

`web/api/router.php` 仅将 `/api/v1` 前缀交给 `web/api/index.php`，其余返回 JSON 404；不加载 `config/web.php`、旧站 UrlRules、后台登录、db/mailer 组件。`runtimePath` 为 `runtime/api`。

### 4.2 构建并启动 Next.js（端口 3000）

```bash
cd E:/workspace/独立站/morrishk-site-foundation-wt/frontend
export PATH="/c/Users/Administrator/.workbuddy-ai/binaries/node/versions/22.23.4-6:$PATH"
# 首次或代码变更后构建（本机沙箱拦截 Turbopack 的 wmic.exe，使用 webpack 模式；不改 package.json）
node node_modules/next/dist/bin/next build --webpack
# 启动
API_MODE=real API_BASE_URL=http://127.0.0.1:8080/api/v1 API_TIMEOUT_MS=8000 \
  node node_modules/next/dist/bin/next start -p 3000
```

### 4.3 切换异常场景

```bash
# 例：超时场景（重启 Yii2，需同时清理 runtime/api/cache/api-product 与 frontend/.next/cache/fetch-cache 避免旧缓存命中）
MOCK_SCENARIO=timeout "D:/phpstudy_pro/Extensions/php/php7.4.3nts/php.exe" -S 127.0.0.1:8080 -t web/api web/api/router.php
# dsbit 禁用保护
PRODUCT_DATA_PROVIDER=dsbit "D:/phpstudy_pro/Extensions/php/php7.4.3nts/php.exe" -S 127.0.0.1:8080 -t web/api web/api/router.php
# 额外开关保护（provider=mock 但显式开启真实读取）
PRODUCT_DATA_PROVIDER=mock DSBIT_PRODUCT_READ_ENABLED=true "D:/phpstudy_pro/Extensions/php/php7.4.3nts/php.exe" -S 127.0.0.1:8080 -t web/api web/api/router.php
```

## 5. 自动化测试

### 5.1 PHP 7.4 语法检查与 Codeception（Mock-only）

```bash
cd E:/workspace/独立站/morrishk-site-foundation-wt
PHP="D:/phpstudy_pro/Extensions/php/php7.4.3nts/php.exe"
# 逐个 lint 新增/修改 PHP 文件（Git Bash 下避免 xargs）
for f in $(find components config controllers service tests/fake tests/mockapi tools web/api -name '*.php'); do "$PHP" -l "$f" || break; done
"$PHP" vendor/bin/codecept run mockapi --no-interaction
```

`tests/mockapi` 套件不加载 `config/test.php`、不注册 db，仅使用 `Asserts` + `Helper\Unit` 与 `config/api-test.php`（ArrayCache + 内存日志）。当前基线：**57 tests / 1323 assertions**（82 个相关 PHP 文件 `php -l` 通过），含 F-01（身份/展示 MPN 一致性，已关闭）、F-02（持有式 `flock` 执行生命周期单飞锁：覆盖越过参考租约边界的执行不并发接管、租约边界后等待超时 fail-closed、超预算顺序释放接管、kill 进程 OS 自动放锁）、F-03（询盘 24h 重放 / 10min 指纹冲突及并发幂等）定向测试；跨进程用例通过 `proc_open` 启动 `tests/mockapi/support/singleflight_leader.php`（可控阻塞 leader，支持参考租约/预算/并发统计参数）、`lock_release_pause.php`（释放窗口暂停）、`lock_crash_holder.php`（挂起持锁供 kill 验证）与 `inquiry_worker.php`（并发询盘 worker），需本机 PHP CLI 可执行。Windows 下并发测试依赖 `flock` 跨进程互斥与 `clearstatcache()`，避免单进程模拟并发的假阳性。

### 5.2 前端类型检查、单测、构建

```bash
cd E:/workspace/独立站/morrishk-site-foundation-wt/frontend
export PATH="/c/Users/Administrator/.workbuddy-ai/binaries/node/versions/22.23.4-6:$PATH"
node node_modules/typescript/bin/tsc --noEmit
node node_modules/vitest/vitest.mjs run
node node_modules/next/dist/bin/next build --webpack
```

> 说明：`pnpm build`（Next 16 默认 Turbopack）在本机沙箱因 `wmic.exe` 被拦截而失败（基线同样失败），故验收使用 `next build --webpack`，`package.json` 的 `build` 脚本保持 `next build` 未改。

### 5.3 端到端验收脚本（仅本地回环）

`tools/e2e-verify.php` 硬校验目标主机只能是 `127.0.0.1` / `localhost`：

```bash
cd E:/workspace/独立站/morrishk-site-foundation-wt
PHP="D:/phpstudy_pro/Extensions/php/php7.4.3nts/php.exe"
# real：Yii2 mock 正常场景 + Next real
"$PHP" tools/e2e-verify.php --mode=real --base=http://127.0.0.1:3000 --api=http://127.0.0.1:8080/api/v1
# timeout：Yii2 MOCK_SCENARIO=timeout + Next real
"$PHP" tools/e2e-verify.php --mode=timeout --base=http://127.0.0.1:3000 --api=http://127.0.0.1:8080/api/v1
# dsbit：Yii2 PRODUCT_DATA_PROVIDER=dsbit + Next real
"$PHP" tools/e2e-verify.php --mode=dsbit --base=http://127.0.0.1:3000 --api=http://127.0.0.1:8080/api/v1
# mock：停止 Yii2，Next API_MODE=mock
"$PHP" tools/e2e-verify.php --mode=mock --base=http://127.0.0.1:3000
```

切换场景前后请重启 Next 并移走/清理 `frontend/.next/cache/fetch-cache` 与 `runtime/api/cache/api-product`，确保不命中旧缓存。

## 6. 接口冒烟示例（PowerShell / curl）

```bash
# 健康
curl -s http://127.0.0.1:8080/api/v1/health
# 首页 / 搜索 / 详情（特殊 MPN 需编码 + 与 /）
curl -s "http://127.0.0.1:8080/api/v1/home?locale=en"
curl -s "http://127.0.0.1:8080/api/v1/search?q=SYNTH"
curl -s "http://127.0.0.1:8080/api/v1/models/SYNTH-SPECIAL%2B1%2F2"
# synthetic 询价（幂等）：首次 201；同 key 重放 200 + 相同 lead_no；不同 key 同指纹 409 40901 + 已有 lead_no
BODY='{"email":"buyer@example.test","company":"Synthetic Buyer Ltd","consent":true,"lang":"en","items":[{"mpn":"SYNTH-LM358-001","qty":100}]}'
curl -s -i -X POST http://127.0.0.1:8080/api/v1/inquiries \
  -H "Content-Type: application/json" -H "Idempotency-Key: SYNTH-E2E-KEY-0001" --data "$BODY"
# 同一 Idempotency-Key 再次提交 → HTTP 200（返回首次结果）
curl -s -i -X POST http://127.0.0.1:8080/api/v1/inquiries \
  -H "Content-Type: application/json" -H "Idempotency-Key: SYNTH-E2E-KEY-0001" --data "$BODY"
# 不同 Idempotency-Key + 相同业务指纹（邮箱/型号集合归一化后相同）→ HTTP 409 code 40901
curl -s -i -X POST http://127.0.0.1:8080/api/v1/inquiries \
  -H "Content-Type: application/json" -H "Idempotency-Key: SYNTH-E2E-KEY-0002" \
  --data '{"email":" BUYER@example.test ","company":"Other Co","consent":true,"lang":"en","items":[{"mpn":" synth-lm358-001 ","qty":5}]}'
```

## 7. 日志与排障

- 审计日志：`runtime/api/logs/api-audit.jsonl`（已 gitignore），只含白名单字段。
- 响应头：`X-Request-Id: req_<16hex>`、`Cache-Control: no-store`、`X-Content-Type-Options: nosniff`。
- 常见问题：
  - `503 50301`：检查 `PRODUCT_DATA_PROVIDER` 是否为 `dsbit`、`DSBIT_PRODUCT_READ_ENABLED` 是否为 `true`、`MOCK_SCENARIO` 是否为故障场景；这是预期 fail-closed，不会回退 Mock。
  - 特殊 MPN 详情 404：确认 URL 中 `+` 编码为 `%2B`、`/` 编码为 `%2F`；页面路由参数会统一解码一次后再 `encodeURIComponent` 请求 Yii2。
  - Next 构建报 `wmic.exe`：使用 `next build --webpack`，不要修改 `package.json`。
  - 测试缓存串场景：清理 `frontend/.next/cache/fetch-cache` 与 `runtime/api/cache/api-product` 后重启。
  - 询盘重复冒烟返回 200/409 而非 201：属预期契约行为。幂等键（24h）与业务指纹（10min）记录保存在 `runtime/api/cache/api-product` 的 `inq_*` 缓存项（仅本地缓存、非持久化），清理该目录即可重置窗口；互斥锁文件位于 `runtime/api/inquiry-locks/inquiry-idem-mutex.lock`（仅存内核 `flock`，不写记录内容、不随释放删除），一般无需清理；E2E 脚本每次运行使用唯一 key/email 避免跨次冲突。
  - 并发刷新等待超时 `503 50301`：single-flight leader 未在 5000ms 内写回缓存时的 fail-closed 行为，不并发重复调用仓储；刷新锁文件位于 `runtime/api/product-locks/<sha1>.lock`（锁文件保留不 unlink，文件内 `token`/`lease_expires_at` 仅为诊断元数据，互斥由持有进程的 OS `flock` 句柄决定，**不会因参考租约时间到期自动转让**）；若持锁进程崩溃或被 kill，OS 自动释放锁，新请求可立即获取；若持锁进程仍存活但长期挂起，等待者只会超时返回 503 而不并发刷新。不要直接在锁持有期间强删/移动锁文件；如需清理请先停止全部本地 API 进程。

## 8. 禁止事项（本阶段）

- 不设置 `PRODUCT_DATA_PROVIDER=dsbit` 期望真实读取；不配置任何真实凭证/Token/Keycloak/Ds Bit URL。
- 不连接真实数据库，不运行需要 DB 的测试（DatabaseTest/MigrationTest/Docker 集成）。
- 不将 `API_BASE_URL` 暴露为 `NEXT_PUBLIC_*`，不开放 CORS，不让浏览器直连 Yii2。
- 不部署生产、不合并 `main`、不 push 远端。
