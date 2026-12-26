# WO-DSB-MORRISHK-LOCAL-STARTUP-GUIDE-01 审核资料包（本地启动手册交付）

- 包目录：`reviewer_packets/20261226_WO_DSB_MORRISHK_LOCAL_STARTUP_GUIDE_01/`
- 审核仓库：`esanwu-bot/morrishk-site-upgrade-review`，审核分支：`review/20261226-dsb-morrishk-local-startup-guide-01`（本包唯一提交；分支 HEAD 即本包材料）
- 编制日期：2026-12-26
- 推送依据：Owner 本轮明确指令「推送审核仓库 E:\workspace\独立站\morrishk-site-upgrade-review」。本次仅向审核资料仓库推送本材料包；**源码仓库（`E:\workspace\独立站\morrishk-site`）与 Ds Bit Admin 仓库（`E:\workspace\icpdf-extractor` worktree）未 push、未合并、未部署。**
- 包内字节冻结：`reviewer_packets/20261226_WO_DSB_MORRISHK_LOCAL_STARTUP_GUIDE_01/.gitattributes` 为 `* -text`，包内文件按原字节提交（不做行尾转换），`SHA256SUMS.txt` 哈希对提交树内 blob 同样成立。
- 来源目录：`E:\workspace\.scratch\wo-dsb-morrishk-local-startup-guide-01-delivery`（`DELIVERY/` 为其逐字节副本）。

## 0. 当前状态声明（严格区分角色与结论）

| 事项 | 状态 | 说明 |
| --- | --- | --- |
| 工单交付（五份文档 + 证据 01～05） | 已完成（本包 `DELIVERY/`） | 纯文档 + 只读盘点 + 有限本地启动可行性验证；验证标签 `VERIFIED` / `STATICALLY_CONFIRMED` / `NOT_VERIFIED` 逐项区分（见 `DELIVERY/VALIDATION_EVIDENCE.md`） |
| 独立 Reviewer 复核 | **尚未进行** | 本包提交后可交独立 Reviewer 复核；执行方不自判通过 |
| Owner 验收（`OWNER_ACCEPTED`） | **尚未作出** | 本包与推送不自行宣称 Owner 验收；是否接受由 Owner 明确决定 |
| 人工测试清单执行 | **待 Owner 亲自操作** | `LOCAL_MANUAL_TEST_CHECKLIST.md` 为供 Owner 打勾的模板，本交付不代表人工测试已通过 |
| 业务代码 / 分支 / 远程状态 | 未改动 | 零业务代码修改、零提交、零合并、零分支切换、零推送到源码仓库；三个盘点 worktree HEAD 与开工前一致 |
| 真实上游 / 数据库 / Keycloak / 凭证 | 未连接、未使用 | 全程只绑 `127.0.0.1` 回环；Mock 模式；`PRODUCT_DATA_PROVIDER=dsbit` 与 `DSBIT_PRODUCT_READ_ENABLED=true` 未实际启动（按工单 §8 禁止） |
| 基线已知问题（307 无前缀自跳转、`/de/de/search` 链接拼接） | 已如实披露，未修复 | 按工单 §8 不改代码；是否另派修复工单由 Owner 决策 |
| 价格/库存合规边界（B1） | 已如实披露 | `foundation-wt` 为 Phase-1 旧基线，合成夹具带虚构美元阶梯价与库存并渲染（有 `SYNTHETIC DATA / NOT LIVE DSBIT` 徽标）；严格 B1 页面在另一 worktree 的 `/de/product-finder`（未合并） |

## 1. 固定盘点对象（2026-12-26 只读盘点，启动验证前后一致）

| 对象 | 路径 | 分支 | HEAD | 工作区 |
| --- | --- | --- | --- | --- |
| Ds Bit Admin worktree | `E:\workspace\.scratch\dsbit-admin-03-dev` | `feat/dsbit-admin-local-dev-wo03` | `2b4ae719bfc96aedb02633b51cf39a9570971331` | clean（porcelain 0 行） |
| Morrishk 主测试 worktree | `E:\workspace\独立站\morrishk-site-foundation-wt` | `feat/20261225-morrishk-site-foundation-01` | `fd25ab5811f9111c24cfd9f7309bcb171f68dbf9` | clean（porcelain 0 行） |
| Morrishk 对照 worktree（`/product-finder`，未合并、未启动） | `E:\workspace\.scratch\morrishk-site-wo-product-query` | `feat/wo-web-product-query-local-01` | `3283f66fb3658906805e063758fecf248f0cf98b` | clean（porcelain 0 行） |
| 审核仓库基线 | `E:\workspace\独立站\morrishk-site-upgrade-review` | `main`（origin） | `acab0473d64dd5a4e9eac621625e04de16924584` | 本包分支基于该 commit 新建 |

## 2. 包内结构

```
reviewer_packets/20261226_WO_DSB_MORRISHK_LOCAL_STARTUP_GUIDE_01/
├── .gitattributes                  # `* -text` 字节冻结
├── REVIEW_HANDOFF.md               # 本文件
├── SHA256SUMS.txt                  # 本包全部文件（不含自身）SHA-256，GNU 格式 `<hash> *<相对路径>`（相对包根）
└── DELIVERY/                       # 交付目录逐字节副本（14 个文件）
    ├── DELIVERY.md                 # 交付说明（结论摘要、边界、下一步）
    ├── LOCAL_STARTUP_GUIDE.md      # 1. 本地启动操作手册
    ├── LOCAL_MANUAL_TEST_CHECKLIST.md  # 2. Owner 人工测试清单
    ├── LOCAL_TROUBLESHOOTING.md    # 3. 常见问题与异常处理
    ├── LOCAL_ENVIRONMENT_INVENTORY.md  # 4. 本地环境盘点清单
    ├── VALIDATION_EVIDENCE.md      # 5. 验证情况与证据（含 AC-01～AC-11 对照）
    ├── SHA256SUMS.txt              # DELIVERY/ 自身文件的 SHA-256（相对 DELIVERY/）
    └── evidence/
        ├── 01_git_and_ports_and_runtime.txt
        ├── 02_dsbit_admin_http_and_inprocess.txt
        ├── 03_morrishk_yii2_and_frontend.txt
        ├── 04_shutdown_and_cleanliness.txt
        ├── 05_powershell_exact_command_checks.txt
        ├── admin_inprocess_checks.py
        └── ps_env_check.php
```

## 3. 核验方式（建议 Reviewer 执行）

```bash
PKT=reviewer_packets/20261226_WO_DSB_MORRISHK_LOCAL_STARTUP_GUIDE_01

# 1) 包整包哈希（提交树内 blob 与包内文件一致，* -text 保证无行尾转换）
cd "$PKT" && sha256sum -c SHA256SUMS.txt

# 2) DELIVERY/ 自身哈希（14 项）
(cd "$PKT/DELIVERY" && sha256sum -c SHA256SUMS.txt)

# 3) 确认本包只新增文件、未改其他目录
git diff --stat origin/main...HEAD
```

PowerShell 等价校验（包根目录执行）：

```powershell
Set-Location -LiteralPath '<审核仓库 worktree>\reviewer_packets\20261226_WO_DSB_MORRISHK_LOCAL_STARTUP_GUIDE_01'
Get-Content .\SHA256SUMS.txt | ForEach-Object { $h,$p = $_ -split '\s+\*?',2; $p=$p.TrimStart('*'); $a=(Get-FileHash -Algorithm SHA256 -LiteralPath $p).Hash.ToLower(); if ($a -eq $h) { "OK   $p" } else { "FAIL $p" } }
```

## 4. 交付核心结论摘要（详见 `DELIVERY/DELIVERY.md` 与 `DELIVERY/VALIDATION_EVIDENCE.md`）

1. **Ds Bit Admin**：目录 `E:\workspace\.scratch\dsbit-admin-03-dev`，入口 `admin\run_local.py`，`.venv` Python 3.13.14，默认只绑 `127.0.0.1:8090`（`DS_ADMIN_PORT` 可覆盖）。纯内存：仅播种 5 个测试用户（`admin_sys` R1、`prod_mgr` R2、`prod_rev` R3、`pub_mgr` R4、`viewer` R5），**产品列表初始为空**，重启即清空；登录口令留空通过、填 `fail` 模拟 401（连续 5 次锁 300 秒）。
2. **Morrishk 主测试 worktree 与 `/product-finder` 不在同一分支**：`foundation-wt`=`fd25ab5`（`feat/20261225-morrishk-site-foundation-01`），`/product-finder` 在 `morrishk-site-wo-product-query`=`3283f66`（`feat/wo-web-product-query-local-01`）。按工单 §8 未合并、未修改；手册按 `foundation-wt` 实测编写，§5.2 给出 `/product-finder` 的 `STATICALLY_CONFIRMED` 可选启动块。
3. **基线 307 自跳转**：`foundation-wt` 完整中间件下，默认英文无前缀地址（`/`、`/en`、`/products`、`/search`、`/rfq`、`/products/<mpn>`）全部返回 307 自跳转（`localhost` Host 与 `NEXT_LOCALE=en` Cookie 均无效）；非默认语言前缀 `/de`、`/ja`、`/es`、`/id` 全部 HTTP 200。手册页面地址统一写成 `/de/...`。仓库自带 `tools/e2e-verify.php --mode=real` 因此输出 `22 passed, 28 failed`（28 个失败均为无前缀 URL 收到 307；22 个通过覆盖 `/health`、`/de/...` 详情、sitemap、全部 6 项询价契约与 8 项 HTML 泄漏排除）。
4. **安全 Mock 闭环**：前端 `API_MODE=real` + `API_BASE_URL=http://127.0.0.1:8080/api/v1` + `API_TIMEOUT_MS=8000`；Yii2 `PRODUCT_DATA_PROVIDER=mock` + `MOCK_SCENARIO=normal` + `DSBIT_PRODUCT_READ_ENABLED=false`。PHP 必须显式用 `D:\phpstudy_pro\Extensions\php\php7.4.3nts\php.exe`（系统默认 php 为 8.0.2）；Next 用 Node `22.23.4` 的 `node.exe` 直调 `node_modules\next\dist\bin\next start -p 3000 -H 127.0.0.1`（全局 node 为 24.21.0，pnpm 包装会报引擎错误）。已实测：`/api/v1/health` 返回 `code:0`、`provider:"mock"`、`db_configured:false`、`db:"down"`；`MOCK_SCENARIO=timeout` 与未知场景值均返回 `503 code 50301`（不伪装空结果/404）；URL 参数 `scenario`/`MOCK_SCENARIO` 伪造无效。
5. **价格/库存合规披露**：`foundation-wt` 为 Phase-1 旧基线，`SYNTH-LM358-001`（USD 0.60/0.52/0.48、库存 8000）与 `SYNTH-OPTO-005`（USD 0.25 from 0.21、库存 1200）为合成夹具自带虚构数值并渲染到页面（有 `SYNTHETIC DATA / NOT LIVE DSBIT` 徽标）；`SYNTH-SPECIAL+1/2` 为 `inquiry_only`（无价格、JSON-LD 无 offers）。页面分页按钮因 `SEARCH_PAGE_SIZE=20` 且公开项仅 3 条而禁用，`/de/search` 翻页 href 存在 `/de/de/search` 基线拼接瑕疵（API 层游标分页已实测可用：`limit=2` → `next="synth:2"` → 第 2 页 1 条）。
6. **两个项目无运行依赖**：Ds Bit Admin（8090，纯内存）与 Morrishk（3000 → Next 服务端 → 8080，Yii2 进程内 Mock 夹具）互不调用；清单 J-01～J-04 供 Owner 亲测确认。
7. **边界与干净性**：三个 worktree 启动前后 HEAD 与 `git status --porcelain` 一致（0 行）；端口 3000/8080/8090/8091/8092/8099/18086 均 FREE；无残留 `php.exe`/`run_local.py`/`uvicorn`/`next` 进程；未删除任何既有文件或缓存目录；未联网安装依赖。

## 5. 诚实披露与未验证项（摘要）

- **验证构成披露**：文档中的常驻服务 PowerShell 启动块，验证方式是「同路径可执行文件 + 同入口脚本 + 同参数与环境变量在后台真实启动并通过回环 HTTP 实测」加「PowerShell `$env:` + `&` 传参语法单独实测」两部分拼合，不是一次原样粘贴进 PowerShell 跑完再 `Ctrl+C` 的整体录像（详见 `DELIVERY/VALIDATION_EVIDENCE.md` §1）。
- **`STATICALLY_CONFIRMED`**（未作为进程实际执行）：`PRODUCT_DATA_PROVIDER=dsbit` / `DSBIT_PRODUCT_READ_ENABLED=true` 启动（按 §8 禁止）、`local_test_auth_enabled=False` 的 8099 常驻监听（已实测 app 创建成功 + 进程内 TestClient 三入口 403、health 200）、`next build --webpack` 重建、`morrishk-site-wo-product-query` 的 `/de/product-finder` 启动块、`Stop-Process -Id` 定向停止、`composer install` 示例。
- **`NOT_VERIFIED`**：真实浏览器点击式 UI 验收（含 `/de/rfq` 表单通过浏览器点击提交产生 `lead_no`；后端 `POST /api/v1/inquiries` 契约已由 `e2e-verify.php` 6/6 实测通过）；307 中间件根因修复效果（未改 `middleware.ts`）；联网安装缺失依赖；数小时级长时间稳定性。
- **接手说明**：上一轮执行在最终收尾前被中断；接手后只做只读复检（端口/进程/Git 与基线一致）与文档收尾：修正 `LOCAL_STARTUP_GUIDE.md` §7.5 一处失效交叉引用、在 `VALIDATION_EVIDENCE.md` 追加 §2.6 与 `evidence/04` 末尾「Final handover re-check」、新增 `DELIVERY.md` 与 `SHA256SUMS.txt`。接手过程未启动任何服务、未改业务代码（记录见 `DELIVERY/VALIDATION_EVIDENCE.md` §2.6）。
- **验收标准对照**：AC-01～AC-11 逐条位置与满足说明见 `DELIVERY/VALIDATION_EVIDENCE.md` §5。

## 6. 推送范围与未授权事项

- 本次仅推送：审核仓库分支 `review/20261226-dsb-morrishk-local-startup-guide-01`（本包）。
- 未推送/未授权：源码仓库 `morrishk-site` 的任何远程 push / merge / deploy；Ds Bit Admin 仓库任何变更；WP-A 相关任何准入状态变更（仍 `BLOCKED / NOT_GRANTED`）；WP-03（仍 `NOT_GRANTED`）。
- 本包为纯文档与盘点证据，不包含任何代码补丁、不改变任何业务仓库状态。