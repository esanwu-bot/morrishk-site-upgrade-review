# WO-DSB-MORRISHK-LOCAL-STARTUP-GUIDE-01 交付说明（DELIVERY）

- 工单：`WO-DSB-MORRISHK-LOCAL-STARTUP-GUIDE-01`（纯文档 + 只读盘点 + 有限本地启动可行性验证）
- 交付日期：2026-12-26
- 交付方式：仅本地交付（本目录）。**未修改业务代码、未创建提交、未合并分支、未推送任何远程、未部署、未连接真实上游/真实凭证/数据库/Keycloak。**
- 说明：上一轮执行在最终收尾阶段被中断；接手方只读复检端口、进程与 Git 状态后完成文档收尾与交付打包（复检记录见 `VALIDATION_EVIDENCE.md` §2.6 与 `evidence/04_shutdown_and_cleanliness.txt` 末尾），未重新启动任何服务。

## 1. 交付物清单

| 文件 | 用途 |
|---|---|
| `LOCAL_STARTUP_GUIDE.md` | 两个项目（Ds Bit Admin、Morrishk Yii2 BFF + Next.js）的本地启动操作手册：路径、入口、依赖、端口/地址、四步启动命令、健康检查、登录与测试数据准备、停止/恢复、可选双实例与构建说明 |
| `LOCAL_MANUAL_TEST_CHECKLIST.md` | Owner 人工测试清单：Ds Bit Admin A-01～A-21、Morrishk M-01～M-11 / E-01～E-03 / Q-01～Q-05 / R-01～R-03、联合检查 J-01～J-04（供 Owner 亲自操作打勾，不代表验收已通过） |
| `LOCAL_TROUBLESHOOTING.md` | 常见启动问题处理：工单要求 11 类 + 本项目特有现象 §12（307 自跳转、缓存 TTL、价格/库存夹具披露等），均给原因 / 检查命令 / 不删数据的安全处理 / Owner 决策点 |
| `LOCAL_ENVIRONMENT_INVENTORY.md` | 只读环境盘点：三个 worktree 的分支/HEAD/路径、运行时版本与绝对路径、依赖与符号链接状态、端口、敏感配置存在性（只查存在不读值） |
| `VALIDATION_EVIDENCE.md` | 验证情况与证据总表：`VERIFIED` / `STATICALLY_CONFIRMED` / `NOT_VERIFIED` 逐项区分、验证方式诚实披露、AC-01～AC-11 对照 |
| `evidence/01_git_and_ports_and_runtime.txt` | Git 状态、端口、运行时版本、PowerShell 环境变量传参原始记录 |
| `evidence/02_dsbit_admin_http_and_inprocess.txt` | Ds Bit Admin 启动与 HTTP 实测（健康、登录、增改查、409 乐观锁、双实例隔离、进程内安全校验） |
| `evidence/03_morrishk_yii2_and_frontend.txt` | Yii2 BFF 与 Next.js 实测（健康、搜索/详情/空结果、游标分页、fail-closed 503、前端各路由状态码、价格/库存合成字段） |
| `evidence/04_shutdown_and_cleanliness.txt` | 停止顺序、端口释放、Git 干净性、接手最终复检 |
| `evidence/05_powershell_exact_command_checks.txt` | 交付前对文档中 PowerShell 5.1 具体命令的逐条实测与两处勘误记录 |
| `evidence/admin_inprocess_checks.py`、`evidence/ps_env_check.php` | 本次验证用到的两个只读/进程内检查小脚本（归档备查，非业务代码） |
| `SHA256SUMS.txt` | 本目录全部交付文件的 SHA-256 清单 |

完整性校验（PowerShell，任意目录执行）：

```powershell
Set-Location -LiteralPath 'E:\workspace\.scratch\wo-dsb-morrishk-local-startup-guide-01-delivery'
Get-Content .\SHA256SUMS.txt | ForEach-Object { $h,$p = $_ -split '\s+',2; $a=(Get-FileHash -Algorithm SHA256 -LiteralPath $p).Hash.ToLower(); if ($a -eq $h) { "OK   $p" } else { "FAIL $p" } }
```

## 2. Owner 最需要先知道的实测结论

1. **Ds Bit Admin**：目录 `E:\workspace\.scratch\dsbit-admin-03-dev`，入口 `admin\run_local.py`，`.venv` Python 3.13.14，默认只绑 `127.0.0.1:8090`（`DS_ADMIN_PORT` 可覆盖）。纯内存：只播种 5 个测试用户，**产品列表初始为空**，重启即清空。
2. **Morrishk 测试目标 worktree 与 `/product-finder` 不在同一分支**：`E:\workspace\独立站\morrishk-site-foundation-wt` 为 `feat/20261225-morrishk-site-foundation-01` / `fd25ab5`；新做的 `/product-finder` 在另一 worktree `E:\workspace\.scratch\morrishk-site-wo-product-query`（`3283f66`）。工单 §8 禁止合并分支，本次未合并，手册按 `foundation-wt` 编写并如实对照。
3. **基线 307 自跳转**：`foundation-wt` 完整中间件下，默认英文无前缀地址（`/`、`/products`、`/search`、`/rfq`）全部 307 自跳转；改用 `/de`（或 `/ja`、`/es`、`/id`）前缀全部 HTTP 200。手册全部写成可用的 `/de` 地址；修复 `middleware.ts` 需 Owner 另派工单，本次未改代码。
4. **安全 Mock 模式**：前端 `API_MODE=real` + `API_BASE_URL=http://127.0.0.1:8080/api/v1`，Yii2 `PRODUCT_DATA_PROVIDER=mock` + `MOCK_SCENARIO=normal` + `DSBIT_PRODUCT_READ_ENABLED=false`，PHP 必须显式用 `D:\phpstudy_pro\Extensions\php\php7.4.3nts\php.exe`（默认 php 是 8.0.2），Next 用 Node 22.23.4 的 `node.exe` 直调 `next start -p 3000 -H 127.0.0.1`（默认全局 node 是 24）。`dsbit` provider / `DSBIT_PRODUCT_READ_ENABLED=true` 为 fail-closed 503/50301（静态确认，未按 §8 实际切换启动）。
5. **价格/库存合规披露**：`foundation-wt` 是 Phase-1 旧基线，公开合成型号 `SYNTH-LM358-001`、`SYNTH-OPTO-005` 夹具自带合成美元阶梯价与库存数并渲染到页面（有 `SYNTHETIC DATA / NOT LIVE DSBIT` 徽标，纯假数据）；只有 `SYNTH-SPECIAL+1/2` 是 `inquiry_only` 纯询价。严格遵守 B1「页面完全不出现价格/库存」的是另一 worktree 的 `/de/product-finder`（手册 §5.2 给出可选启动块，状态 `STATICALLY_CONFIRMED`）。
6. **两个项目无运行依赖**：Ds Bit Admin（8090，纯内存）与 Morrishk（3000 → 服务端 → 8080，Yii2 进程内 Mock 夹具）互不调用；联合检查 J-01～J-04 用于 Owner 亲测确认。

## 3. 验收标准对照

逐条对应见 `VALIDATION_EVIDENCE.md` §5（AC-01 ～ AC-11 全部给出交付位置与满足说明）。

## 4. 执行边界与干净性

- 三个 worktree 启动前后 `HEAD` 与 `git status --porcelain` 完全一致（`dsbit-admin-03-dev`=`2b4ae71…`、`morrishk-site-foundation-wt`=`fd25ab5…`、`morrishk-site-wo-product-query`=`3283f66…`，porcelain 均为空）。
- 3000 / 8080 / 8090 / 8091 / 8092 / 8099 / 18086 端口均 FREE，无残留服务进程。
- 零业务代码修改、零提交、零合并、零分支切换、零 push；未联网安装依赖；未在 `foundation-wt` 重新构建（沿用已有 `.next`，`BUILD_ID=IvKI0rvAVLC5jPHIFph68`）。
- 未删除任何既有文件或缓存目录；运行产生的 gitignore 运行期缓存（Yii2 `runtime/api/cache`、Next `.next/cache`、`__pycache__`）保留未清理。

## 5. 诚实披露与未验证项（摘要，详见 `VALIDATION_EVIDENCE.md` §1/§3/§4）

- 文档中的常驻服务 PowerShell 启动块，验证方式是「同路径可执行文件 + 同入口脚本 + 同参数与环境变量在后台真实启动并通过回环 HTTP 实测」加上「PowerShell `$env:` + `&` 传参语法单独实测」两部分拼合，不是一次原样粘贴跑完的整段录像。
- `VERIFIED` 之外的标记：`next build --webpack` 重建、`DS_ADMIN_PORT=8099` 的 `local_test_auth_enabled=False` 常驻监听、`dsbit`/`DSBIT_PRODUCT_READ_ENABLED=true` 启动、`Stop-Process -Id` 定向停止等为 `STATICALLY_CONFIRMED`。
- 未做真实浏览器自动点击验收（清单由 Owner 亲自操作打勾）；未验证联网安装与数小时级长时间稳定性。

## 6. 建议的 Owner 下一步

1. 按 `LOCAL_STARTUP_GUIDE.md` §4 在 3 个 PowerShell 窗口依次启动，先用健康检查确认 `provider="mock"` 与 `/api/health` 正常。
2. 按 `LOCAL_MANUAL_TEST_CHECKLIST.md` 逐项人工测试并记录结果（重点 Q-05 价格/库存边界与 M-09/M-10 分页基线瑕疵）。
3. 需要决策的两处（不阻塞本工单交付）：
   - 是否另派工单修复 `foundation-wt` 的 `middleware.ts` 默认英文无前缀 307 自跳转；
   - 若验收标准要求页面完全不出现价格/库存（B1），是否改用 `morrishk-site-wo-product-query` 的 `/de/product-finder`（见启动手册 §5.2）。