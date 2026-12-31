# LOCAL_PILOT_ADMIN_VALIDATION

- 工单：WO-DSBIT-PRODUCTION-LOCAL-DEPLOYMENT-PILOT-01 v1.0
- 阶段：L3 Ds Bit Admin 接入试点数据库验证
- 证据：`pilot_e2e_summary.json`、`pilot_ui_smoke.json`、`ui_screenshots/*.png`、`pytest_full.log`、`live_logs_restart/*.log`
- 结论：通过（Admin 真实连接试点 PostgreSQL 后产品、文档、版本历史、Parser Run、Artifact、权限/错误、刷新/过滤/分页、浏览器 UI 自动化均验证通过；前端形态差异如实披露）

## 1. Admin 实际形态与接入方式

- 已接受基线实际为 **FastAPI 同源原生 SPA**（`admin/src/dsbit_admin/static/index.html`、`styles.css`、`app.js`），不是 Morrishk Next.js，也不是工单文字所写的「React + Vite SPA」。仓库内无 `package.json`、`vite.config.*` 或 React 源码。
- 本阶段按「先检查现有真实状态，再决定复用」原复用了已接受 SPA，未新建 React/Vite 工程；未修改任何业务功能范围或管理权限。
- 新增 `build_pilot_admin_app` / `run_pilot_admin.py`：
  - 只接受本地回环 `dsbit_production_pilot_local` + `dsbit_admin_app`；
  - 设置 `environment_label = 本地生产试点环境 · 本地合成测试数据（非生产）`；
  - 本地测试身份模拟（`LOCAL_TEST_IDENTITY_SIMULATION_ONLY`），非真实 OIDC/Keycloak；
  - 本地文件存储根限定在批准目录下试点子目录；
  - Parser CLI 根固定为已接受 Stage B-1 worktree 与期望提交。
- 对已接受 SPA 仅做最小透明性适配（不改变业务功能/权限）：
  - `index.html` 徽标增加 id，保持旧静态文字兼容已接受测试；静态说明将「不连接真实业务数据库」改为准确表述「不连接真实生产业务数据库；本地生产试点仅使用隔离的本地试点库」；
  - `app.js` 在运行期若 `/api/meta.environment_label` 含 `本地生产试点环境`，把登录页/顶部徽标替换为试点环境标签；
  - 已接受 UI 静态测试仍通过（`index.html` 仍含 `本地隔离环境`）。
- 服务仅监听 `127.0.0.1:8092`；实际启动日志显示 Uvicorn 回环监听；健康检查 `/api/health` 200。

## 2. HTTP/API 功能验证（真实 PostgreSQL）

使用已接受 Admin 流程在试点库完成真实数据操作（全部标记 `LOCAL_PILOT_TEST_DATA_NOT_PRODUCTION`）：

| 验证项 | 结果 |
|---|---|
| 种子测试身份登录 | 5 个种子用户（admin_sys/prod_mgr/prod_rev/pub_mgr/viewer）均登录成功 |
| 新建产品草稿 L1 | 通过（主产品 + 隐藏测试产品） |
| 身份提交/人工确认 | 通过；主产品 PBK `prd_2C0JC0WRWAYVQCDT1N00F9NKCS`，隐藏产品 PBK 存在但未发布 |
| 注册文档 + 上传 SOURCE_PDF | 通过；SHA-256 与文件大小一致；SOURCE_PDF artifact `ART-EE16E0441AF7` REGISTERED |
| 产品关联文档 | 通过；PRIMARY 关联，`unlinked_at IS NULL` |
| 提交审核→审核通过→发布 | 通过；生命周期 L6，`last_publication_sync=SYNCED`，`data_version` 6→7（事务内原子递增） |
| 产品列表/精确过滤/分页 | 通过：`page=1&page_size=1&mpn=...` 过滤正确；非法 `page=0` 返回 422 `VALIDATION_ERROR`；非法 `category=foo` 返回 422 |
| 产品详情 | 通过：产品 L6，`public_visibility.publicly_readable=true`，关联文档可见 |
| Document 列表与版本 | 通过：v1、v2 均可见；v1 在新增 v2 后状态 SUPERSEDED；当前版本指针 v2 |
| 版本产物元数据 | 通过：`/api/documents/{id}/versions/{vid}/artifacts` 返回 22 条，包含六类 Artifact；每个 REGISTERED 产物 Admin 校验接口 `verified=true` |
| Parser Run 历史 | 通过：`/api/parser-runs?document_id=...&status=COMPLETED` 返回规范 Run；详情含 stage_statuses、QC `PASS_WITH_WARNINGS`、0 正式参数披露 |
| 权限拒绝 | 通过：viewer（R5）POST `/api/products` 返回 403；R1-R5 权限仍由服务端角色映射控制 |
| 刷新/重新构建 app 实例持久化 | 通过：重新创建 `build_pilot_admin_app` + TestClient 后产品、版本、Run、产物均可读 |
| 服务重启持久化 | 通过：真实 uvicorn 重启后 UI 重新加载产品、文档、产物与 Run 数据 |

## 3. 浏览器级 Admin UI 自动化（Playwright Chromium）

脚本：`admin/pilot/ui_pilot_smoke.py`，对真实运行的 `http://127.0.0.1:8092` 执行；结果文件 `pilot_ui_smoke.json`，全部 checks=true：

| UI 检查 | 结果 |
|---|---|
| 登录页加载 + 试点环境标签 | 通过（登录页徽标运行期显示 `本地生产试点环境 · 本地合成测试数据（非生产）`） |
| 产品主档页面加载/表格 | 通过 |
| MPN 精确过滤 | 通过（过滤后目标产品 `PRD-01529F4F8988` 可见） |
| 产品详情/公开发布摘要 | 通过（L6、SYNCED、公开查询实际可读 `true` 可见） |
| 文档与版本页面 | 通过（目标文档 `DOC-LOCAL-PILOT-4a4ffb3b8b`、v1/v2 可见） |
| PDF 产物追溯页面 | 通过（选择规范 v1 后显示全部六类 Artifact、QC `PASS_WITH_WARNINGS`、Parser Run ID；点击校验按钮成功） |
| 解析任务与人工审核页面 | 通过（选择规范 v1 后显示 Run `ar-20261231T095042-fb9cf4ce`、COMPLETED、PASS_WITH_WARNINGS） |
| 页面刷新 | 通过（保持登录会话，产品数据重新加载仍可见） |
| viewer 只读角色 | 通过（无「新建产品草稿」按钮；文档列表仍可读） |
| 截图证据 | `ui_screenshots/admin_ui_products.png`、`admin_ui_artifacts.png`、`admin_ui_parser_runs.png` |

## 4. 异常状态与性能观察

- Admin 统一错误结构验证：非法分页/未知过滤参数返回 422 `VALIDATION_ERROR`，未泄露堆栈；未授权写请求 403。
- 未发现 Admin 空白页或未捕获 JS 错误（Playwright 页面无 error）。
- 性能观察（本地工作站，单用户）：
  - `GET /api/parser-runs/{run_id}/results` 对 426 条 Evidence/候选参数返回 259,321 bytes，耗时约 **12.5 秒**；页面加载解析任务详情依赖该接口，本次 Playwright 等待因此延长至 60 秒阈值后通过。该延迟属于已接受服务层读取/组装与 Evidence 展开，不是数据库连接失败；生产前需针对该接口做性能剖析/分页或缓存优化（不改变合同）。
  - Admin 列表/详情其他请求本地响应正常，未见明显 N+1 数据库查询异常（除已接受的 Evidence 展开模式）。
- Windows 本地启动 Business API 时 `icacls` 中文输出被 Python `subprocess` UTF-8 读取导致 reader thread 打印 `UnicodeDecodeError`（日志见 `live_logs_restart/business.err.log`），服务仍正常启动并完成全部冒烟；属已接受 `business_read/audit.py` 的 Windows 本地化输出解码问题，列为生产前需修正项。

## 5. L3 未覆盖/披露

1. **前端技术形态差异**：工单文字要求 React + Vite SPA，实际复用已接受 FastAPI 原生 SPA；若 Owner 后续强制 React/Vite，需要另行建工程与授权，不属于本试点已验证范围。
2. UI 分页按钮（上一页/下一页）未在 Playwright 中逐一点击；分页与非法参数已在 HTTP/API 自动化中验证；UI 过滤、刷新、只读角色与详情/产物/解析页已在浏览器实测。
3. Admin 本地测试身份为模拟会话（非真实 OIDC/Keycloak）；生产前须替换为真实身份服务与 BFF。
4. 旧历史库 `dsbit_admin_local` 未接入本试点；Admin 试点仅连接 `dsbit_production_pilot_local`。

## 6. L3 结论

`LOCAL_PILOT_ADMIN_VALIDATION` 通过（附前端形态差异、模拟身份、UI 分页未逐点、results 接口延迟等披露）。
