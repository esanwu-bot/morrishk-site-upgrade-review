# N6-C 方案 REV2 修订说明（PENDING_REVIEW / N6-C 仍 NOT_GRANTED）

- 修订依据：Owner《WO-DSBIT-ADMIN-OAUTH-N6-C 最小执行方案 REV2 修订》执行指令。
- 分支与基线：review/20270101-wo-dsbit-admin-oauth-n6-c-minimal-plan；本次在 REV1 提交 6b54ed0fe1ee7ef64652371745ccf95bcb17fa40 之上追加普通非强制新提交（父提交为 6b54ed0...，保留 8df269f... 与 6b54ed0... 历史，不 rebase、不强推、不建 PR、不 Merge）。

## 1. 三组问题修改位置与前后行为差异

### 修订一：C-07 / C-08 会话收尾与审计增量口径
- 修改位置：主方案 3.1 矩阵 C-07 行；C-07 全部 8 字段（尤其前置条件、操作步骤、预期结果、测试证据、失败判据）；C-08 前置条件/操作步骤/预期/测试证据/失败判据；第 4 节 P3 与依赖说明；第 7 节新增「会话收尾清理失败 vs 并发功能失败」归因行。
- 修改前（REV1）：C-08 只有 L1、L2，preparation_login_delta 虽提及但缺少准备登录前的 L0 时点与显式公式；C-07 B 并发测试后最新 limit 个会话仍留在内存未在本场景内主动收尾，未单独定义收尾审计增量。
- 修改后（REV2）：
  - C-08 明确五拍严格时序：1) 读取 L0 → 2) 执行 C-08 专用完整密码+TOTP 登录得 T_logout → 3) 读取 L1 → 4) 执行本地 logout → 5) 读取 L2；公式固定为 `preparation_login_delta = L1 - L0` 与 `logout_action_delta = L2 - L1`，两字段分开记录不合并，禁用 C-01/C-06/C-07 基线。
  - C-07 B 在并发本体后新增独立的 C-07 B 独立收尾：记录仍有效的本场景 Session 标签（不记 token 与完整 session_id）→ 逐个调 logout 撤销 → 每个 token 再访问 /me 全 401 → 记录收尾前后有效会话数（归零）→ 单独计算 cleanup_action_delta，与并发本体的 concurrency_test_delta 分开；concurrency_pass 与 cleanup_pass 独立评判，不重启进程代替逐个撤销，不触碰其他会话。

### 修订二：A-11 Keycloak 管理凭据实际权限与操作白名单
- 修改位置：A-11 授权行（编号不变）、A-6 前置条件行、第 4 节 P0 与 P4、第 6 节 Secret 分级读取矩阵、第 7 节新增管理身份权限归因行、第 9 节未验证项（新增 password grant 与受限身份可用性 NOT_VERIFIED）、第 11 节决定 3。
- 修改前（REV1）：仅说明 A-11 允许 GET/PUT 白名单，未充分区分 access token 本身的技术权限与执行层白名单，未明确受限身份优先与 master admin 高权限标记，未把 admin-cli password grant 可用性标为未验证。
- 修改后（REV2）：
  - 明确 master admin 的 Token 实际权限可能远超任务范围，GET/PUT 限制属执行者/脚本执行约束，不能声称 token 技术上只有目标 Realm GET 权限；高权限 Token 绝不写日志/证据/文件。
  - 优先选用**已有受限管理身份**（只看本 Realm 指定配置、不看其他 Realm、无写权限）；无满足条件身份时不得自行创建用户/角色或改权限。若只能用 master admin，强制标记 `HIGH_PRIVILEGE_CREDENTIAL_USE`，执行 5 项请求前校验（方法/Host/Realm/路径/目标）、默认仅 GET、PUT 仅在 A-6 与 A-11 同时获批时开放、除 admin-cli 换票 POST 外禁一切非白名单 POST/PUT/PATCH/DELETE、禁止白名单外自动重试。
  - `admin-cli` password grant 当前可用性标 **NOT_VERIFIED**（实施阶段获批实测才可记已验证）；未获 A-11 或权限不足标 P0 Admin REST **NOT_VERIFIED**、A-6 **BLOCKED**，禁止临时提权或用未授权超级用户替代；A-6 仍需 A-6 与 A-11 双授权。

### 修订三：A-5 / A-3 独立测试进程读取 Client Secret 授权边界
- 修改位置：A-3 授权行、A-5 授权行、C-03 块内 C-03b 前置/步骤/预期/数据读写/证据/判据/授权各字段、第 4 节 P2、第 6 节 Secret 分级读取矩阵、第 9 节与第 11 节决定 3。
- 修改前（REV1）：A-5 提到独立换 token 但未明确写出「独立测试进程读取 Client Secret」授权动作，易与只允许 BFF 读 Secret 的 A-3 产生歧义；C-03b 字段核对未单列 exp、iat。
- 修改后（REV2）：
  - A-3 严格只限 BFF 进程读 Client Secret 与测试进程读业务密码/TOTP 材料，明文写出 **A-3 不自动授权独立测试进程读取 Client Secret**。
  - A-5 明确包含两个动作：动作 A（独立测试进程在内存读取 Client Secret，仅用于本次 C-03b 一次 PKCE Token Exchange，限定 Client dsbit-admin-login 与原回调 URI，脚本从 Location 内存取 code 不发往 8090 回调；Token 与 Secret 原文不落盘）与动作 B（内存验签并核对 iss/aud/azp/exp/iat/acr/dsbit_admin_user_id，不存 JWT/签名/Secret）。
  - 仅获 A-3 未获 A-5：严禁测试进程读 Secret，C-03b 标 **NOT_TESTED**；禁止命令行参数/环境变量转储/临时文件等绕过；C-03a 只用 BFF 链路不冒充独立验签。

## 2. 仍需 Owner 单独授权的事项（REV2 均未授予）
- A-1（Keycloak 当前未运行，需 Owner 自行启动或授权启动一次）与 A-2（本地 Admin 8090 启停）。
- A-3（BFF Secret 与测试密码/TOTP 材料）、A-4（audit_events 审计写入与只读 count）。
- A-11（受限管理身份优先 / master admin HIGH_PRIVILEGE_CREDENTIAL_USE 受限使用，及 A-6 双授权前提）；A-6、A-7（PG active 临时 UPDATE 及指定角色）、A-5（独立进程读 Secret 与换 token+内存验签）、A-8（Keycloak 确认登出 POST）、A-9（Keycloak 停启测 503）、A-10（PG 停启，默认不建议）。
- C-03d 七项 Token 负向（默认 NOT_TESTED，如需实测须另发专门授权）、GUI 浏览器验收与真实 TTL 等待（默认不含/NOT_TESTED）。

## 3. 本轮执行边界声明
- 本轮仅修改方案文档与审核包文件并在原审核分支追加非强制提交推送。**本轮没有任何 N6-C 实施动作**：未启动/停止任何服务或进程，未做真实登录/TOTP/Token 交换/登出，未读取任何 Secret/密码/TOTP 文件内容，未执行任何 SQL 或数据库访问，未改 Keycloak 或业务代码/测试，未触碰 N6-B 工作区（HEAD 与未提交两文件保持原样），未在业务仓 commit/push，未建 PR/Merge/部署。
- 当前状态保持不变：**N6-C：`NOT_GRANTED`；N6-C 方案：`PENDING_REVIEW`；N6-B：`OWNER_ACCEPTED_WITH_DISCLOSURE`（未提交修改原样保留）**。本次 REV2 文档修订不构成 N6-C 实施授权。
