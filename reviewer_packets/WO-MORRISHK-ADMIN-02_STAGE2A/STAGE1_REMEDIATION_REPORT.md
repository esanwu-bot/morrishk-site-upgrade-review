# Stage 1 Reviewer Findings 定向修正说明（F-01～F-04）

- 工单关联：WO-MORRISHK-ADMIN-02 授权说明要求将 Stage 1 审查发现的 Cookie Secure、PID 停止校验、测试库初始化连接限制和管理员 Status 严格校验纳入修正任务。
- 日期：2026-12-29
- 修订范围：仅本地工作区修复与测试；**未修改、未重写、未推送 Stage 1 已固定审核包**（`887e4cb894a8477a17afba937d92c58027dc5cbf` / 源码固定提交 `5631c958bcb8467c4ccdeb7e4db99d76f7f446f5` 均保持不变），本修正尚未形成新提交或新审核包。

## 1. 逐项修正

### F-01（MEDIUM）生产环境 Cookie Secure 未强制开启

- 位置：`config/admin-api.php`、`tools/admin-api/admin-api.env.example`、`tools/admin-api/.env.local`（本地忽略文件，不在 Git 中）。
- 修正：
  - 新增环境判定 `MORRISHK_ADMIN_ENV`：支持 `local` / `production`，默认 `production`（默认即拒绝，避免忘记设置时降级）。
  - `MORRISHK_ADMIN_COOKIE_SECURE` 仅当 `MORRISHK_ADMIN_ENV=local` 时允许为 `false`；非 `local` 环境若未开启 `MORRISHK_ADMIN_COOKIE_SECURE=1`，配置加载时抛出 `RuntimeException`，管理 API 拒绝启动。
  - 本地 `.env.local` 显式追加 `MORRISHK_ADMIN_ENV=local`，保留本地 HTTP 调试能力；示例环境变量文件同步说明生产必须 `MORRISHK_ADMIN_ENV=production` 且 `MORRISHK_ADMIN_COOKIE_SECURE=1`。
- 回归验证：`tests/admin-api/stage1_hardening.php` 覆盖 local 允许非 Secure、production 默认/显式未开启 Secure 拒绝、production 开启 Secure 通过等配置组合（5 个 F-01 用例）。

### F-02（MEDIUM）PID 身份无法验证时仍可能终止进程

- 位置：`start_all.ps1` 的 `Stop-StartedService`。
- 修正：
  - 当 `Get-ProcessCommandLine` 返回空/空白（无法确认进程身份）时：输出警告并跳过终止（fail-closed），不再继续 `Stop-Process`。
  - 仅当命令行非空且匹配预期的启动模式时，才执行 `Stop-Process -Id ... -Force`。
  - 进程不存在时清理 PID 文件；命令行不匹配时保持跳过并警告。
  - 文件继续以 UTF-8 with BOM 写回，兼容 Windows PowerShell 5.1 中文显示。
- 验证：
  - 静态检查断言 `[string]::IsNullOrWhiteSpace($cmd)` 分支先警告/返回，`Stop-Process` 仅出现在身份确认后的路径（`stage1_hardening.php` 已覆盖）。
  - 已使用修正后的 `start_all.ps1 -Stop` 停止旧服务并用新启动器重启：8080/3000/8081/5174 均返回 200。
- 说明：`start_all.ps1` 为本地未跟踪脚本，本修正存在本地文件，尚未进入源码提交；不宣称已纳入 Stage 1 固定提交。

### F-03（LOW）测试数据库初始化脚本未强制限制本机连接

- 位置：`tools/admin-api/setup-test-db.php`。
- 修正：
  - Host 仅允许 `127.0.0.1`、`localhost`、`::1`；其他 Host 直接拒绝退出。
  - Port 必须为 1..65535 的整数；非法值拒绝。
  - 执行 DDL 前打印目标数据库名/Host/Port 保护摘要。
  - 连接后执行 `SELECT DATABASE()` 断言等于固定测试库 `morrishk_admin_test`，不一致拒绝继续。
- 回归验证：`stage1_hardening.php` 覆盖远程 Host 拒绝（如 `10.0.0.5`、`mysql.example.com`）与非法端口拒绝。

### F-04（LOW）管理员 Status 检查非严格默认拒绝

- 位置：`components/admin/AdminAccess.php`。
- 修正：
  - 由 `if (isset($identity->Status) && (int) $identity->Status !== 1) return false;`
  - 改为要求 `Status` 属性必须存在且 `(int) $identity->Status === 1`，否则直接拒绝。
- 回归验证：`stage1_hardening.php` 覆盖缺失 `Status` 属性拒绝、`Status=0` 拒绝；原 Stage 1 集成测试 48 项继续全部通过。

## 2. 测试结果

| 测试 | 结果 | 日志 |
| --- | --- | --- |
| `tests/admin-api/stage1_hardening.php` | 10 passed / 0 failed | `STAGE1_HARDENING_TEST.log` |
| `tests/admin-api/stage1_integration.php` | 48 passed / 0 failed | `STAGE1_INTEGRATION_TEST.log` |
| 前端单元测试（Vitest，Stage 1 回归） | 见日志 | `STAGE1_FRONTEND_TEST.log` |
| 前端生产构建（Vite build） | 见日志 | `STAGE1_FRONTEND_BUILD.log` |

> 注：前端开发环境测试账号展示面板（`LoginPage.tsx`/`styles.css`）为前序用户要求的未提交本地改动，与本次 Stage 1 安全修正一起保留在工作区；生产构建通过 Vite 环境判断不打包测试凭据（沿用前序验证结论，构建日志另行记录）。

## 3. 尚未处理/未伪造的 Reviewer 事项

### F-05（GOVERNANCE）D-ADM-09 授权依据

- Reviewer 要求 Owner 明确确认此前“按建议开始实施”是否即 Stage 1 授权及其范围；本修正不替 Owner 补写决策，不把代码提交反推为授权。
- 事实记录：Owner 于 2026-12-29 给出 WO-MORRISHK-ADMIN-02 工单并在 TASK_FOCUS 明确要求先完成 Stage 2-A、纳入 Stage 1 F-01～F-04 修正；该事实已存在，但 D-ADM-09 的历史记录补签仍需 Owner 明确确认，建议后续由 Owner 在决策台账中补记。

### F-06（DISCLOSURE）SHA-256 与运行态证据

- Stage 1 审核包原固定提交未改动；本目录 `SHA256SUMS.txt` 仅是本 Stage 2-A 交付目录文件的自校验清单（实施方计算），不等同于 Reviewer 独立复算或 Stage 1 验收。
- 本报告披露：Stage 1 修复代码与测试日志为本地工作区证据；未连接用户本地数据库重新执行 Reviewer 侧复现；未对原 Stage 1 审核包进行重写。

## 4. 变更文件清单（工作区）

已跟踪文件修改（相对 Stage 1 固定提交 `5631c95`）：

- `config/admin-api.php`（F-01）
- `components/admin/AdminAccess.php`（F-04）
- `tools/admin-api/setup-test-db.php`（F-03）
- `tools/admin-api/admin-api.env.example`（F-01 说明）
- `admin/src/pages/LoginPage.tsx`、`admin/src/styles.css`（前序用户要求，本地开发测试账号展示）

新增/本地文件：

- `tests/admin-api/stage1_hardening.php`（新增，未提交）
- `start_all.ps1`（本地未跟踪，含 F-02 修正，未提交）
- `tools/admin-api/.env.local`（被忽略，含 `MORRISHK_ADMIN_ENV=local`）

以上均未提交、未推送；Stage 2 最终审核包是否包含这些修正及如何分组，需按后续 Owner 确认和工单交付流程执行。