# Owner 人工进度测试清单（LOCAL_MANUAL_TEST_CHECKLIST）

- 适用工单：`WO-DSB-MORRISHK-LOCAL-STARTUP-GUIDE-01`
- 使用前提：已按 `LOCAL_STARTUP_GUIDE.md` 启动并确认健康检查通过。
- 本清单是**供 Owner 亲自操作打勾**的模板；本工单交付不代表人工验收已通过。

## 标记与边界约定

- 所有带 `SYNTH-` 或 `SYNQ-` 前缀的料号、`SYNBRAND-*` 品牌、`MR-...` 前缀的询盘编号、`lead_no`、`pbk1-synth-*` 占位值，**全部是本地合成数据（MOCK / SYNTHETIC）**。
- 两个项目的页面/接口都会显示合成数据标识：
  - Ds Bit Admin：顶部/环境标签 `本地隔离环境 · 合成数据（非生产）`。
  - Morrishk：页面常驻徽标 `SYNTHETIC DATA / NOT LIVE DSBIT`（或对应语种文案），API 响应外层含 `data_source.synthetic: true`。
- 打勾格式建议：在「结果」列填写 `PASS` / `FAIL` / `SKIP` + 现象描述或截图编号。

---

## 一、Ds Bit Admin 人工测试清单（`http://127.0.0.1:8090/`）

### 1.1 登录、导航与基础会话

| 序号 | 操作步骤 | 预期结果 | 结果 |
|---|---|---|---|
| A-01 | 浏览器打开 `http://127.0.0.1:8090/` | HTTP 200；显示登录视图（`login-view`），列出 5 个测试身份卡片（`admin_sys`、`prod_mgr`、`prod_rev`、`pub_mgr`、`viewer`），带「本地隔离环境 · 合成数据」提示 | |
| A-02 | 点击「工作台」以外的菜单前先确认未登录状态；用 `prod_mgr` 卡片、**口令留空**点「登录」 | 登录成功进入后台框架，显示当前用户为 `产品管理员（测试）`、角色 `R2` | |
| A-03 | 查看左侧导航菜单项 | R2 可见：工作台、产品主档、身份复核队列、文档与版本、发布对账、审计查询、Business API 边界；**不可见**「用户与角色」（该菜单只有 R1 有权限显示） | |
| A-04 | 依次点击上述可见导航菜单 | 每个页面能打开加载本地数据；空数据时显示明确空态而非白屏或报错 | |
| A-05 | 浏览器按 F5 刷新当前页 | 仍保持登录态（token 存于 `sessionStorage` 键 `dsbit_admin_local_token`）；**注意**：当前激活页是内存变量 `state.page = "dashboard"`，刷新后回到「工作台」页属于现有 SPA 设计，不是退出登录 | |
| A-06 | 点击页面登出按钮（`btn-logout`） | 调用 `POST /api/auth/logout` 返回 200，前端清除 token 回到登录页；再按浏览器「后退」不应看到已认证数据 | |

### 1.2 角色差异、权限与错误提示（体现已实现的真实权限规则，不是漏洞）

| 序号 | 操作步骤 | 预期结果 | 结果 |
|---|---|---|---|
| A-07 | 登出后用 `admin_sys`（口令留空）登录，点「产品主档」，找新建/编辑按钮 | 页面可打开，但 **R1 没有 `product.write` 权限**（新建/编辑按钮隐藏或不可用）。「用户与角色」菜单此时可见 | |
| A-08 | 在「用户与角色」对某个测试用户改角色并提交（填原因，如「测试改角色」） | 成功提示；审计中记录变更。若尝试把同一账号同时设为 R3+R4，返回 `R3_R4_SEPARATION_CONFLICT`（R3 与 R4 不合并） | |
| A-09 | 在「用户与角色」对测试用户点「启停/停用」（注意：**不要停用正在登录或准备接着用的账号**；对停用账号再登录） | 启停成功有 toast 提示；被停用账号登录失败；停用/改角色立即撤销该用户现有会话 | |
| A-10 | 换用 `prod_mgr` 登录，在产品详情/新建时故意输入空 `mpn_raw` 或含控制字符 MPN 提交 | 前端/后端返回 422 校验错误，错误详情**不回显**原始敏感输入值 | |
| A-11 | 登出后在某个卡片口令框输入 `fail` 点登录 **1 次** | 提示认证失败（`401 UNAUTHENTICATED`），随后输入留空可正常登录（**切勿连续输入 5 次 `fail`，否则会锁定该账号 300 秒**） | |

### 1.3 本地产品数据读取、新增、修改与生命周期（用 `prod_mgr` / `pub_mgr` / `prod_rev` 分工验证）

> 再次提醒：**初始产品库为空**；所有数据只存在当前进程内存中，重启 `run_local.py` 后清空。不同角色的动作权限在代码 `permissions.py` 中严格隔离。

| 序号 | 操作步骤（及对应角色） | 预期结果 | 结果 |
|---|---|---|---|
| A-12 | `prod_mgr` →「产品主档」→ 查看初始列表 | 首次全新启动显示 0 条或仅本次会话已建记录；可看到 MPN 精确查询、Brand 单值输入、阶段筛选；**没有**分类树筛选、价格筛选、库存筛选、Package 筛选 | |
| A-13 | `prod_mgr` → 新建产品：MPN `SYN-DEMO-001`（注意首尾或大小写原样）、Brand `SYN-BRAND`、标签 `测试产品 A` → 保存 | 返回 201 并出现在列表中；MPN 原样保留（`mpn_raw` 不被改写），阶段为 `L1`；规范化版本显示本地替身 `LOCAL-STUB-NORM-v1` | |
| A-14 | `prod_mgr` → 再新建一个与上条相似/相同 MPN 的记录（不勾选「允许相似重复」） | 返回 409 `SIMILAR_PRODUCT_EXISTS` 并提示相似记录（或可在显式勾选 `allow_similar_duplicate` 后覆盖创建） | |
| A-15 | `prod_mgr` → 打开刚建产品编辑标签（如改为 `测试产品 A-已修改`）保存；再用旧页面（未刷新）再改一次同一条记录 | 第一次修改成功；旧版本提交返回 `409 STALE_VERSION`（乐观锁冲突提示，不覆盖新数据） | |
| A-16 | `prod_mgr` → 提交身份 → 登出换 `prod_rev` 登录 →「身份复核队列」确认该身份（需填原因并二次确认 `confirm=true`） | 身份状态变为 `CONFIRMED`；**注意**：`product_business_key`（pbk1）**仍为 None / 显示「未冻结」**，这是明确保留的未实现项，不会生成伪编码 | |
| A-17 | 继续流程：若产品需要满足「已确认身份 + 至少 1 个 VALID 当前版本文档」才能送审/发布，用 `prod_mgr` 在「文档与版本」登记一个合成文档并生成当前版本（界面可自动计算 SHA-256 指纹，文件内容仅在浏览器本地计算哈希、不上传内容本身） | 文档版本登记成功（默认状态/转 VALID 按界面选项）；同 SHA-256 重复登记给出相似指纹提示 | |
| A-18 | `prod_rev` 对该产品执行审核通过（L4→L5 或相应送审/审核动作）；若条件不满足，观察报错 | 条件满足时可审核通过；条件不满足（如缺 VALID 文档或身份未确认）返回明确 4xx 业务错误码与原因 | |
| A-19 | 登出换 `pub_mgr`（R4）登录 →「产品主档」查看产品列表字段 → 执行发布动作 | **R4 看不到身份相关字段**（`identity` 对象、`mpn_*`/`brand_*` 列被服务端隐藏；R4 用 `mpn` 参数查询也返回统一 403，属安全隔离设计）。满足发布门控时发布成功，生命周期变为 `L6`、`last_publication_sync` 为 `SYNCED`；不满足门控时公开不生效且不会假报成功 | |
| A-20 | `pub_mgr` 对已发布产品执行暂停/撤回（撤回需 `confirm_impact=true`）并在「Business API 边界」或公开预览中查看 | 暂停/撤回后公开预览不再返回该产品（公开读取实时校验 L6 + SYNCED + 三重门控） | |
| A-21 | 任意角色打开「Business API 边界」页测试未注入上游的 `product.read` 读取，或尝试带价格/库存/分类筛选参数调用 | 默认未配置上游 transport 时返回 `503 UPSTREAM_UNAVAILABLE`（fail-closed，不回退 Mock 假数据）；带分类/包装/库存/价格排序等禁用筛选参数返回 400（不伪造结果） | |

**明确未实现 / 不得当作缺陷误判的能力**（已在代码与 README 核实）：
- 无真实数据库、重启进程内存数据即清空；无 `/evidence` 证据内容接口或字段。
- 无真实 Keycloak 连接（OIDC 为本地 `.invalid` 模拟器）；审计保留期固定 `None`、不记录来源 IP。
- `product_business_key` 恒为 `None`；正式 MPN 规范化规则未冻结，当前使用显式标注的 `LOCAL-STUB-NORM-v1` 替身。
- 不提供分类维度筛选（OD-WPA-04 首期下线分类）与价格/库存筛选；不展示真实价格库存。

---

## 二、Morrishk 人工测试清单（`foundation-wt`，请全部使用 `/de` 前缀 URL）

> 基线已知问题提醒：无前缀英文地址（如 `http://127.0.0.1:3000/products`）当前返回 307 自跳转，**测试请统一用下面给好的 `/de/...` 地址**（其他非默认语种 `/ja`、`/es`、`/id` 同理）。

### 2.1 页面与前后端联通

| 序号 | 操作步骤 | 预期结果（全部为合成 MOCK 数据） | 结果 |
|---|---|---|---|
| M-01 | 打开 `http://127.0.0.1:3000/de`（首页） | HTTP 200；显示 `SYNTHETIC DATA / NOT LIVE DSBIT` 合成徽标；推荐区出现 `SYNTH-LM358-001` 等合成型号；窗口 B（PHP 7.4）控制台出现对应 `/api/v1/home` 请求行 | |
| M-02 | 打开 `http://127.0.0.1:3000/de/products`（产品列表） | HTTP 200；列表含 `SYNTH-LM358-001`；**不含**未批准型号（如 `SYNTH-PEND-BOTH-002`、`SYNTH-MULTIDOC-012`）；带合成数据徽标 | |
| M-03 | 打开 `http://127.0.0.1:3000/de/search?q=SYNTH`（查询条件输入与结果） | HTTP 200；返回 3 条公开合成结果：`SYNTH-LM358-001`、`SYNTH-OPTO-005`、`SYNTH-SPECIAL+1/2`；页面 `<meta name="robots" content="noindex...">`（可在源码中确认）；**不含** PENDING 或歧义型号 | |
| M-04 | 在搜索页左侧输入框/地址栏改为 `http://127.0.0.1:3000/de/search?q=SYNTH-PEND`（查询未公开料号） | HTTP 200；显示 0 条空结果态（空态文案而非错误页），引导去 `/rfq` 询价 | |
| M-05 | 打开 `http://127.0.0.1:3000/de/products/SYNTH-LM358-001`（普通详情） | HTTP 200；H1 为 `SYNTH-LM358-001`；文档版本显示 `rev-synth-1.0`；带合成数据标识 | |
| M-06 | 打开 `http://127.0.0.1:3000/de/products/SYNTH-OPTO-005`（版本缺失详情） | HTTP 200；版本位置显示不可用占位（`Version not provided`），不是伪造版本号 | |
| M-07 | 打开 `http://127.0.0.1:3000/de/products/SYNTH-SPECIAL%2B1%2F2`（特殊字符 MPN `SYNTH-SPECIAL+1/2`，注意 URL 中 `+` 编码为 `%2B`、`/` 为 `%2F`） | HTTP 200；页面正确显示 `SYNTH-SPECIAL+1/2`；显示 `inquiry_only` 纯询价徽标；JSON-LD 中不含 `offers` 报价 | |
| M-08 | 分别打开以下 5 个未公开/撤回/歧义详情 URL（E1 统一 404）：<br>`/de/products/SYNTH-PEND-BOTH-002`<br>`/de/products/SYNTH-PEND-BRAND-003`<br>`/de/products/SYNTH-PEND-MPN-004`<br>`/de/products/SYNTH-ILLEGAL-011`<br>`/de/products/SYNTH-MULTIDOC-012` | 全部返回 **HTTP 404**（未找到页面），**不显示**该型号的大标题 `<h1>` 详情内容，也不暴露是“未发布”还是“撤回”还是“不存在”（对外统一 404） | |

### 2.2 分页检查（如实区分 foundation-wt 基线与 /product-finder）

| 序号 | 操作步骤 | 预期结果 | 结果 |
|---|---|---|---|
| M-09 | 在 `http://127.0.0.1:3000/de/search?q=SYNTH` 页面查看底部「Zurück（上一页）/ Weiter（下一页）」按钮 | **两个按钮均为禁用态**（`aria-disabled="true"` 半透明不可点）。原因：`foundation-wt` 页大小固定写死为 `SEARCH_PAGE_SIZE = 20`，而公开合成型号总共只有 3 条，`has_more=false`（URL 传 `limit=1` 也会被前端参数解析忽略） | |
| M-10 | 检查 `/de/search` 翻页链接 href（开发者工具查看元素） | 基线 `fd25ab5` 已知界面瑕疵：`getPathname` 与 `Link` 重复叠加 locale，href 显示为 `/de/de/search`（当前因按钮禁用不可点，不影响使用） | |
| M-11 | 在 PowerShell 验证后端游标分页本身正常（命令见下方代码块） | 第 1 页返回 2 条且 `has_more=true`、`next="synth:2"`；带游标请求第 2 页返回 `SYNTH-SPECIAL+1/2` 且 `has_more=false`、`next=null`（游标不透明，原样传递） | |

分页验证命令（PowerShell，状态：**VERIFIED**）：

```powershell
curl.exe -s "http://127.0.0.1:8080/api/v1/search?limit=2"
# 从返回的 meta.cursor.next 复制实际值（例如 synth:2），下一行用 [uri]::EscapeDataString 编码游标：
$cur = [uri]::EscapeDataString('synth:2')
curl.exe -s "http://127.0.0.1:8080/api/v1/search?limit=2&cursor=$cur"
```

> 若 Owner 要在浏览器里点「下一页 / 上一页」真正翻页并测 B1 无价格产品查询，请按 `LOCAL_STARTUP_GUIDE.md` §5.2 改用 `morrishk-site-wo-product-query` worktree 的 `/de/product-finder`（页大小可选 1/2/3/20，`SYNQ-PAGE` 系列支持 5 条分页）。本清单不把它算作 `foundation-wt` 已通过。

### 2.3 异常提示（超时 / 权限不足 / 配置阻断 fail-closed，不伪造空结果）

以下操作需要临时切换 Yii2 服务端的 `MOCK_SCENARIO` 并重启窗口 B。**注意缓存**：Next 对 `/home` 有 300s、`/search` 有 60s、`/models` 有 600s 的服务端 fetch 缓存，为避免命中上一次场景的旧缓存，验证异常时用**本次从未访问过的新查询词**（如 `q=SYNTH-TIMEOUT-CHECK-01`）访问。

| 序号 | 操作步骤 | 预期结果 | 结果 |
|---|---|---|---|
| E-01 | 停止窗口 B（`Ctrl+C`），在同一窗口 B 以超时场景重启（命令见下方），然后在浏览器访问未缓存过的地址 `http://127.0.0.1:3000/de/search?q=SYNTH-TO-9001` 和 `http://127.0.0.1:3000/de` | Yii2 API 返回 HTTP 503 code `50301`；前端 `/search` 显示「搜索暂时不可用 / Search is temporarily unavailable」错误卡片，**不显示**「无匹配料号」空态；首页显示 `Data source is temporarily unavailable.` 且**不回退**到内置 mock 的 `LM358DR` | |
| E-02 | 直接请求超时实例的详情接口：`curl.exe -s -i "http://127.0.0.1:8080/api/v1/models/SYNTH-LM358-001"` | HTTP 503 `50301`（`data:null`），**绝不**伪装成 404 未找到 | |
| E-03 | 测完后在窗口 B 按 `Ctrl+C`，恢复 `LOCAL_STARTUP_GUIDE.md` 第二步的正常 `MOCK_SCENARIO=normal` 启动；访问全新查询词 `http://127.0.0.1:3000/de/search?q=SYNTH` 或等待 60 秒后刷新 | 正常合成结果恢复，无需重装依赖或删除目录 | |

超时场景临时重启窗口 B 的命令（PowerShell，状态：**VERIFIED**）：

```powershell
Set-Location -LiteralPath 'E:\workspace\独立站\morrishk-site-foundation-wt'
$env:PRODUCT_DATA_PROVIDER = 'mock'
$env:MOCK_SCENARIO = 'timeout'
$env:DSBIT_PRODUCT_READ_ENABLED = 'false'
& 'D:\phpstudy_pro\Extensions\php\php7.4.3nts\php.exe' -S 127.0.0.1:8080 -t web/api web/api/router.php
```

- `MOCK_SCENARIO` 还支持 `auth`、`forbidden`、`malformed`、`empty`，切换方法完全相同（仅服务端环境变量生效）；未知场景名也统一 fail-closed 到 `503/50301`（已实测）。
- `PRODUCT_DATA_PROVIDER=dsbit` 与 `DSBIT_PRODUCT_READ_ENABLED=true` 属于本轮禁止在人工测试中启用的配置；它们的静态安全行为是 fail-closed 503（`50301`），本清单不要求 Owner 开启测试。

### 2.4 询价交互与纯询价边界（`foundation-wt`）

| 序号 | 操作步骤 | 预期结果 | 结果 |
|---|---|---|---|
| Q-01 | 打开 `http://127.0.0.1:3000/de/rfq`（询价页） | HTTP 200；页面显示表单（公司 `company`、联系人 `contact_name`、邮箱 `email`、电话 `phone`、留言 `message`、型号明细 `mpn_0`/`qty_0`、同意条款复选框 `consent`），带合成数据提示 | |
| Q-02 | 不勾选 `consent` 或填无效邮箱提交表单（空表单/格式错误测试） | 服务端校验拦截，返回字段级错误提示（`status="error"` + `fieldErrors`），**不发出**成功询盘、不生成 `lead_no` | |
| Q-03 | 正常填写测试值：公司 `Synthetic Manual Buyer`，邮箱使用每次不同的 `.test` 地址（例如 `owner-test-01@example.test`，避免撞上 10 分钟指纹去重），型号行填 `SYNTH-LM358-001`、数量 `10`，勾选 `consent` 后提交 | 提交成功（HTTP 201 对应后端），页面显示成功状态与合成询盘编号 `lead_no`（格式形如 `MR-YYMMDD-XXXXXX`），并标注为模拟提交；**不发送真实邮件、不写入数据库、不产生真实销售线索** | |
| Q-04 | 在 10 分钟内用**不同邮箱但相同公司/相同型号集合归一化**或同邮箱不同措辞（后端按邮箱/型号集合归一化指纹）再次提交相同业务指纹 | 后端返回 `409` / `code 40901` 冲突提示，并给出已有 `lead_no`（防重复提交设计，见 `RUNBOOK.md` §6）。普通重复点击同一表单带同一 `idempotency_key` 时返回 `200` 与同一 `lead_no` | |
| Q-05 | 检查价格、库存与报价展示边界 | **如实披露（基线现状，不是本次绕过）**：`foundation-wt` 的 `/de/products`、`/de/search` 和详情页对 `SYNTH-LM358-001`、`SYNTH-OPTO-005` **会显示夹具自带的合成美元价格与合成库存数**，搜索侧栏也有价格/库存排序下拉（`price_asc`/`stock_desc` 是 Phase-1 参数枚举）以及分类/包装/库存筛选控件。这些数字全部是固定 `SYNTHETIC` 假数据，绝非真实报价；`SYNTH-SPECIAL+1/2` 为纯询价不显示价格。若 Owner 验收标准要求**页面上完全不出现价格与库存数字（B1）**，请在 `morrishk-site-wo-product-query` 的 `/de/product-finder` 上验收（见 `LOCAL_STARTUP_GUIDE.md` §5.2） | |

### 2.5 页面刷新与路由跳转

| 序号 | 操作步骤 | 预期结果 | 结果 |
|---|---|---|---|
| R-01 | 在 `http://127.0.0.1:3000/de/products/SYNTH-LM358-001` 按 F5 刷新 | 仍返回 HTTP 200 正常详情页（非白屏、非 404） | |
| R-02 | 点击详情页或导航上的产品/首页/RFQ 链接跳转，再用浏览器「前进/后退」 | 站内 `<Link>` 路由正常跳转；若点击语言切换器切到默认 `en`（生成无前缀链接）会触发现有 307 循环，切到 `de`/`ja`/`es`/`id` 则正常 200——属基线已知问题 | |
| R-03 | 直接访问 `http://127.0.0.1:3000/api/v1/health`（故意把 API 路径写到前端域名上） | Next 返回 404（因为 API 只在 8080 端口，前端不代理后端，属设计如此） | |

---

## 三、联合人工检查（两个项目是否存在运行依赖）

**结论（已从代码核实且经交叉验证）**：**Ds Bit Admin 与 Morrishk 当前不存在任何直接 HTTP 调用或运行依赖，二者不直接连接。**

- Ds Bit Admin（8090）：FastAPI 进程内部用纯内存 `InMemoryAdminStore` 提供自己的后台页面与 `/api/*`；它的 `product.read` 适配器默认未注入 transport（独立 fail-closed 演示）。
- Morrishk（3000 + 8080）：Next.js 服务端调用本机 Yii2 `/api/v1`（8080）；Yii2 的 `productViewService` 直接用 PHP 进程内的 `MockProductViewRepository`（读 `MockFixtures.php` 固定数组），**不会**向 `127.0.0.1:8090` 或任何 Ds Bit 服务发请求。

| 序号 | 联合检查步骤 | 预期结果 | 结果 |
|---|---|---|---|
| J-01 | 三个服务全部启动时，确认 3 个地址各自可用（`8090/`、`3000/de`、`8080/api/v1/health`） | 三个服务各自独立返回正确响应 | |
| J-02 | 在 Ds Bit Admin 用 `prod_mgr` 新建一个产品（如 MPN `DS-ONLY-001`），然后到 Morrishk 的 `http://127.0.0.1:3000/de/search?q=DS-ONLY-001` 搜索 | Morrishk 搜不到 `DS-ONLY-001`（显示空结果）——证明两者用的是各自独立的本地内存/夹具数据源，**这是设计预期，不是同步故障** | |
| J-03 | 停止 Ds Bit Admin（窗口 A 按 `Ctrl+C`），刷新 `http://127.0.0.1:3000/de` 与 `/de/search?q=SYNTH` | Morrishk 完全不受影响，仍 HTTP 200 正常显示合成产品；随后可重新启动窗口 A（Ds Bit 数据回到初始空库） | |
| J-04 | 停止 Yii2 BFF（窗口 B 按 `Ctrl+C`），操作 Ds Bit Admin（8090）页面与登录 | Ds Bit Admin 完全不受影响正常使用；恢复窗口 B 后 Morrishk 搜索页在缓存过期/新查询词下恢复 | |

### 已实现的、允许本地验证的接口调用路径与检查方法

1. **浏览器 → Next.js（3000）→ Yii2 BFF（8080）**（唯一跨项目进程调用链）：
   - 检查方法：在 Next 访问页面时观察 Yii2 PowerShell 窗口访问日志，或检查响应 HTML 中来自 Yii2 的数据与 `X-Request-Id`。
   - 命令级检查（PowerShell，**VERIFIED**）：

   ```powershell
   curl.exe -s -D - "http://127.0.0.1:8080/api/v1/search?q=SYNTH" -o $env:TEMP\morrishk_search_sample.json
   Get-Content "$env:TEMP\morrishk_search_sample.json" | Select-Object -First 1
   ```

   响应头含 `X-Request-Id: req_...`、`Cache-Control: no-store`、`X-Content-Type-Options: nosniff`；JSON 外层有 `data_source.synthetic: true`。
2. **Ds Bit Admin 浏览器同源调用自身 API（8090 → 8090）**：SPA 页面与 `/api/*` 同属一个 FastAPI 进程，访问 `http://127.0.0.1:8090/api/docs` 可查看全部本地接口定义（无对外调用）。
