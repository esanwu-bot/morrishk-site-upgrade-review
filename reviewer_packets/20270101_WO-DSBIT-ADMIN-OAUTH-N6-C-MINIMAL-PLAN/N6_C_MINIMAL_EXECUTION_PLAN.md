# N6-C 最小执行方案（仅方案准备，N6-C 仍 NOT_GRANTED）

| 项目 | 内容 |
|---|---|
| 所属工作令 | WO-DSBIT-ADMIN-OAUTH-N6-LOCAL-INTEGRATION-01 |
| 计划文件名 | N6_C_MINIMAL_EXECUTION_PLAN.md |
| 编制依据指令 | Owner N6-C 最小执行方案准备指令（只读 / NOT_GRANTED） |
| 上游状态 | N6-A 为 CLOSED_WITH_DISCLOSURE；N6-B 为 OWNER_ACCEPTED_WITH_DISCLOSURE（两处已验收修改继续保持未提交原状）；N6-C 为 NOT_GRANTED |
| 编制时间 | 2027-01-01 17:31–17:40（Asia/Shanghai） |
| 修订版本 | REV2（v1.2 修订版）：按 Owner REV2 修订指令解决三组问题（C-07/C-08 审计基线 L0 与 C-07 B 独立收尾、A-11 Token 实际权限与执行白名单区分及受限身份优先、A-5/A-3 独立测试进程 Client Secret 授权边界），方案状态仍为 PENDING_REVIEW |
| 本轮声明 | 修订后文件仅替代方案文本并同步至审核包新提交（保留旧审核提交历史），**未执行任何真实集成测试或服务操作**；原首版方案文件随审核包新提交更新 |

---

## 1. 计划摘要和目标

本方案用于在获得 Owner 后续明确的 N6-C 实施授权后，基于现有本地环境验证 Ds Bit Admin（Pilot 入口与 PostgresAdminStore 路径）与本地 Keycloak 的真实 OIDC/TOTP 登录集成，覆盖 C-01 至 C-09 九个场景。

核心目标：
- 使用 N5 已验收运行时配置（build_pilot_admin_app 路径）+ N6-B 已验收的补偿撤销代码，在真实本地 PostgreSQL（dsbit_production_pilot_local）与真实本地 Keycloak 上联调；
- 验证 G1（dsbit_admin_user_id 精确映射现有启用 Admin user_id）、G2（真实 TOTP MFA）、G3（iss/aud/azp/签名/TTL 校验）、G4/G5（BFF GET Callback、PKCE S256、一次性 state/nonce/ticket）、G8（Logout 与本地会话清理）、G9（local_test_auth_enabled 门控与 fail-closed 不降级）；
- 所有结果严格区分 PASS、PASS_WITH_DISCLOSURE、FAIL、BLOCKED、NOT_TESTED，绝不将只读检查、历史 N4 实测或 Mock 测试表述为本轮真实联调通过。

**当前执行就绪度结论：N6-C 若立即执行属于 BLOCKED。** 原因是本轮实时检查发现本地 Keycloak 127.0.0.1:8081 当前未运行（无监听、无 java 进程），而本方案准备阶段未获授权也不执行服务启动。解除该阻塞需要 Owner 后续单独决定启动方式并纳入 N6-C 授权。

## 2. 当前已知环境及证据来源（严格区分本轮实时证据与历史快照）

### 2.1 本轮实时只读检查证据（2027-01-01 17:31–17:35 采集，存于 E:/workspace/.scratch/n6c_plan_preflight_readonly.json）

| 对象 | 本轮实测状态 | 证据来源与边界 |
|---|---|---|
| Keycloak 进程与 8081 端口 | **未运行 / BLOCKED**：netstat 显示 127.0.0.1:8081 无 LISTENING，Get-CimInstance 查询无任何 java.exe 进程；对业务与 master Realm 的公开 .well-known/openid-configuration 发起无认证 GET 均返回 URLError | 本轮 PowerShell netstat/CIM 与 Python urllib GET（公开端点，零凭据）。注意：A2 在线补核时（14:19 启动、PID 12032）曾在运行，17:31 已不在运行，退出原因未调查（不推测）。本地 H2 数据目录与 kc.bat 仍在磁盘 |
| Keycloak 磁盘安装与凭据文件元数据 | kc.bat 存在（7827 字节）；dsbit-admin-login.secret 文件存在（86 字节）；n4-test-user.txt 存在（138 字节） | **仅查询文件存在性、大小和修改时间（os.stat），未读取任何 Secret 或测试用户凭据文件的内容** |
| PostgreSQL 服务 | 运行中：127.0.0.1:5432 LISTENING，进程 postgres PID 4928 | netstat 与 Get-Process |
| PostgreSQL 库与 prod_mgr 状态 | current_database=dsbit_production_pilot_local，current_user=dsbit_admin_app，服务端 127.0.0.1/32:5432，transaction_read_only=on；users 表共 5 行；prod_mgr 恰好 1 行：user_id=SEED-PROD_MGR、roles=[R2]、active=true、is_locked=false、failed_login_count=0；user_id=SEED-PROD_MGR 反查命中数=1 | 使用 psycopg 通过回环既有 trust 规则连接（**未使用任何数据库密码**），执行 BEGIN READ ONLY + statement_timeout=5s，最后 ROLLBACK 关闭。仅 SELECT 非敏感状态列（user_id、username、roles、active、locked_until 是否非空布尔值、failed_login_count），未查密码或哈希 |
| PG 权限元数据与审计行数基线 | dsbit_admin_app 对 dsbit_admin 具 schema USAGE=true；对 audit_events 具 SELECT=true 与 **INSERT=true**（has_table_privilege 布尔结果，未执行任何 INSERT）；audit_events 当前总行数=**359** | 只读系统目录函数查询。行数 359 仅对应 17:31 时点基线，N6-C 实际执行时须重新读取基线 |
| Admin 端口与其他本地端口 | 127.0.0.1:8090、8092、8000 本轮均无 LISTENING（本地 Admin 未运行） | netstat |
| N6-B 工作区与两处修改完整性 | HEAD=54ed51f3dfa3d46fb11e2c0a162bd6efdf0ed97b，分支 feat/wo-dsbit-readiness-01-n5-runtime-config；git status --short 仅 M admin/src/dsbit_admin/admin_oidc.py 与未跟踪 admin/tests/test_n6b_oidc_failure_paths.py；两文件当前 SHA-256 与 N6-B 验收时 SHA256SUMS.txt 记录完全一致（matches_accepted_sha256=true） | git 只读命令与本地 hashlib.sha256 文件比对（未读 Secret） |

### 2.2 历史在线与源码证据（非本轮实时验证）
- Keycloak 配置证据来自 A2 在线补核报告（2027-01-01 14:22–14:25 的 Admin REST GET 快照，N6_A2_KEYCLOAK_REVIEW.md 修订定稿，OWNER_ACCEPTED_WITH_DISCLOSURE）：Realm dsbit-business-api-local（enabled=true、sslRequired=none、accessTokenLifespan=300、browserFlow=browser、acr.loa.map 映射 2 到 2）；Client dsbit-admin-login（Confidential、启用、redirectUris 仅 http://127.0.0.1:8090/api/auth/oidc/callback、Browser Override 指向 dsbit-admin-totp-browser）；dsbit_admin_user_id mapper 在默认 Scope dsbit-admin-login-identity 中，acr loa level 在默认 Scope acr 中；Flow 中 LoA1/LoA2 条件 REQUIRED 且 loa-max-age=0、密码与 OTP 表单 REQUIRED（父子层级属 PASS_WITH_DISCLOSURE）；用户 prod_mgr 属性 dsbit_admin_user_id=[SEED-PROD_MGR]、totp=true。
- **重启后配置复核要求**：由于 Keycloak 进程在 14:25 之后已退出（当前未运行），下次重新启动后，N6-C 前置步骤必须重新做一轮只读 Admin REST GET 核对上述配置（只读 GET，不改配置）并复核 prod_mgr 的 dsbit_admin_user_id 属性，不能默认重启前后完全一致。
- A1 代码与 Session 静态核验报告（N6_A1_CODE_SESSION_REVIEW.md，OWNER_ACCEPTED_WITH_DISCLOSURE）与 A3 PG 核验报告（N6_A3_IDENTITY_MAPPING_REVIEW.md，OWNER_ACCEPTED_WITH_DISCLOSURE）。
- N6-B 定向测试 114 passed 与全量回归 330 passed / 13 skipped / 0 failed 的日志（E:/workspace/.scratch/n6b-evidence/）属离线 fake/in-memory 测试证据，**不是真实 PG 或真实 Keycloak 联调证据**。N4-D 的历史真实 Keycloak 实测（InMemoryAdminStore 环境）也不充当本次 PostgresAdminStore Pilot 路径的联调证据。

### 2.3 N6-C 拟用服务入口与启动参数（方案设计，本轮未执行）
- 入口选择：执行 admin/run_pilot_admin.py（内部调用 build_pilot_admin_app(database_url, expected_username=dsbit_admin_app, bind_port=port)，使用 PostgresAdminStore + PostgresAuditSink 且真实模式下 seed_test_users=False），或使用外层 Python 包装脚本调用同一 build_pilot_admin_app 并以 uvicorn.Config(..., access_log=False) 启动。
- **推荐外层包装脚本启动（access_log=False）**：因为原 run_pilot_admin.py 默认 uvicorn access log 开启时会把 GET callback URL 中的 code 与 state 查询参数打进访问日志；外层包装脚本直接复用 build_pilot_admin_app（0 修改业务代码），并设置 uvicorn 的 access_log=False，避免 code/state 写入服务日志。
- 运行目录与 PYTHONPATH 强制校验：PYTHONPATH 必须指向 E:/workspace/.scratch/dsbit-readiness-01-admin/admin/src（含 N6-B 已验收未提交修改的 worktree），启动前只读打印 dsbit_admin.admin_oidc.__file__ 并确认其位于该路径，且复核上述两文件 SHA-256 未变，防止误用已安装的其他版本包。
- 外部注入环境变量（仅进程环境，不创建或修改 .env 文件）：
  - DS_PILOT_LOCAL_TEST_AUTH_ENABLED = false
  - DS_PILOT_OIDC_ISSUER = http://127.0.0.1:8081/realms/dsbit-business-api-local
  - DS_PILOT_OIDC_CLIENT_ID = dsbit-admin-login
  - DS_PILOT_OIDC_REDIRECT_URI = http://127.0.0.1:8090/api/auth/oidc/callback
  - DS_PILOT_OIDC_CLIENT_SECRET_FILE = E:/workspace/keycloak-local/secrets/dsbit-admin-login.secret（只给 BFF 进程传路径，由 BFF 内部读取，测试客户端与报告绝不读取其内容）
  - DS_PILOT_ADMIN_DATABASE_URL = postgresql://dsbit_admin_app@127.0.0.1:5432/dsbit_production_pilot_local（无密码段：已通过源码确认 validate_pilot_database_url 不要求密码字段，只校验 postgresql:// 协议、回环 host、库名 dsbit_production_pilot_local 与角色 dsbit_admin_app；本地回环 trust 已实测可免密连接）
  - DS_PILOT_ADMIN_PORT 不设置（真实模式默认即为 8090，避免非 8090 触发 N5 fail-fast）。
- 客户端 HTTP 行为约定：Cookie 按 origin 隔离手工维护（Cookie 字典仅对 127.0.0.1:8081 回传，不发给 8090；Admin 会话用 Bearer token，不依赖 Set-Cookie），手动逐跳跟随 302（每跳目标必须是 127.0.0.1:8081 或 127.0.0.1:8090 或 fragment URL，拒绝跳出 loopback）。此设计规避 Keycloak 在 HTTP loopback 下下发 Secure Cookie 时 Python 标准 cookiejar 不回传的问题（N4-D 实测结论）。

## 3. C-01 至 C-09 测试矩阵

### 3.1 场景总览矩阵

| 编号 | 测试目标 | 当前就绪状态 | 是否需写 PG / 改 Keycloak |
|---|---|---|---|
| C-01 | 真实 OIDC Authorization Code 登录流程 | BLOCKED（Keycloak 当前未运行 + N6-C NOT_GRANTED） | 应用自动写 LOGIN SUCCESS 审计行；不改 Keycloak |
| C-02 | Keycloak 身份认证及真实 TOTP MFA | BLOCKED（同上） | 登录失败可能写 FAILURE 审计行；不改 Keycloak/MFA |
| C-03 | ID Token 签名、Issuer、Audience、有效期验证（分层为 C-03a/b/c/d 分别下结论） | BLOCKED（同上）；正向接受与负向独立拒绝分层报告，不合并为全部通过 | BFF 换 token 不写 PG 用户；测试直连换 token 仅在内存验签；负向签名/iss/aud 等默认不改 Keycloak 配置故 NOT_TESTED |
| C-04 | dsbit_admin_user_id 映射现有 Admin user_id | BLOCKED（同上；只读前提已证相等） | 只读 get_user；成功登录写审计行 |
| C-05 | 禁用用户、映射不存在、权限不足拒绝 | 部分可零改数据测（权限不足）；禁用/映射不存在默认 BLOCKED（需单独授权临时变更） | 权限不足零改数据；后两项需单独授权临时改属性/active 并立即恢复 |
| C-06 | Admin Session 创建、访问及有效性 | BLOCKED（依赖 C-01 成功登录） | 会话在进程内存（不写 PG 会话表）；每次请求只读查 users |
| C-07 | Session 过期、撤销及并发限制（使用 C-07 自有会话并在 B 末尾独立收尾逐个撤销） | 撤销与并发限制可测（自行登录+独立收尾）；真实 TTL 等待过期默认 NOT_TESTED | 并发本体审计与收尾清理审计分开记 delta；不改库 Schema、不重启进程 |
| C-08 | Logout 与审计行为（执行前重新独立登录取得新会话） | BLOCKED（依赖重新登录；登出确认页需额外确认） | 写 LOGOUT 审计行（按本场景准备登录后基线核算）；本地会话立即撤销 |
| C-09 | Keycloak 或 PG 暂时不可用时错误映射与 fail-closed | 默认 BLOCKED（需停止/恢复服务单独授权；PG 停库默认不建议） | 失败时尝试写失败审计（PG 正常时落审计行） |

### 3.2 各场景 8 字段明细

### C-01：真实 OIDC Authorization Code 登录流程

| 字段 | 内容 |
|---|---|
| 前置条件 | Keycloak 8081 已恢复运行并通过公开 Discovery GET 确认 issuer 正确；本地 Admin 以真实模式在 127.0.0.1:8090 启动（local_test_auth_enabled=false，pilot_auth_mode=REAL_OIDC_PKCE_MFA）；现有 dsbit-admin-login Client 与 dsbit-admin-totp-browser Flow 配置只读复核通过；已获读取测试凭据与授权码换 token 授权。 |
| 操作步骤 | 1) 无登录状态 GET http://127.0.0.1:8090/ 确认页面可访问且 GET /api/auth/local/test-users 返回 403；2) GET http://127.0.0.1:8090/api/auth/oidc/start 不自动跟随，取 302 Location 到 Keycloak authorize URL（校验 query 含 response_type=code、client_id=dsbit-admin-login、redirect_uri 精确回调、code_challenge_method=S256、state、nonce、Essential acr claims）；3) 用 loopback Cookie 客户端跟随到 Keycloak 登录页，表单提交 prod_mgr 正确密码；4) 在 OTP 表单页本地计算当前时间步 TOTP 提交；5) 跟随回 8090 的 GET /api/auth/oidc/callback（校验 Location 仅为 fragment 的 login_ticket 后取 ticket）；6) 立即 POST /api/auth/session/exchange 兑换票据并清理 fragment（测试脚本直接读 Location 后消费，不持久化原始 URL）。 |
| 预期 HTTP 状态和业务结果 | /api/auth/oidc/start 返回 302（Cache-Control: no-store）；密码与 TOTP 步骤 Keycloak 返回 200/302 无错误提示；最终回调返回 302，Location 为 http://127.0.0.1:8090/#login_ticket=<opaque>（query 为空、无 Set-Cookie、无 IdP token）；POST /api/auth/session/exchange 返回 200（Cache-Control: no-store）并返回 access_token 与 token_type=bearer。 |
| 需要读取或写入的数据 | 读取：内存中读取 n4-test-user.txt 的测试密码与 totp_secret（仅执行进程内使用）以及 Keycloak 登录页表单字段；BFF 进程内部读取 Client Secret 文件路径内容用于换 token；BFF 只读查询 PG users。写入：BFF 向 PG audit_events 正常追加 1 行 LOGIN SUCCESS 审计（需授权）；不写入任何用户表或 Schema。 |
| 需要的服务及配置 | 本地 Keycloak 8081（dsbit-business-api-local、dsbit-admin-login、dsbit-admin-totp-browser、acr.loa.map）；本地 PostgreSQL 5432（dsbit_production_pilot_local）；本地 Admin 127.0.0.1:8090（N5+N6-B 代码，InMemory 不用，走 PostgresAdminStore）。 |
| 测试证据 | 脱敏 JSON 记录每跳 HTTP 状态码、Location 的 scheme/host/port/path、Set-Cookie 键名列表（不记值）、Cookie 名列表（不记值）、callback Cache-Control 与 Location 是否为 fragment 的布尔值、exchange 状态码与响应键列表、audit_events 行数增量（对照执行前基线）。Token、ticket、code、state 原值全部不落盘（记录长度或存在性布尔值，并二次消费验证票据一次性失效返回 401）。 |
| 失败判据 | 任一步 4xx/5xx 意外状态、回调返回 query 参数携带 ticket、Location 含 id_token/access_token、Set-Cookie 出现、票据可二次兑换成功、或无法取得会话 token → 判 FAIL（若 Keycloak 未运行或 BFF 未启动则判 BLOCKED，不计 FAIL）。 |
| 是否需要额外 Owner 授权 | 需要：N6-C 联调总授权；启动本地 Admin 8090 授权；允许 BFF 读取 Client Secret 文件与测试脚本使用测试密码/TOTP 材料（禁止打印/落盘）授权；允许应用写入 PG audit_events 审计行授权。（若 Keycloak 当前仍未运行，还需单独的 Keycloak 启动授权。） |

### C-02：Keycloak 身份认证及真实 TOTP MFA

| 字段 | 内容 |
|---|---|
| 前置条件 | C-01 环境就绪；prod_mgr 在 Keycloak 中 enabled=true、totp=true（A2 已读，重启后 GET 复核），Flow LoA2 含 OTP Form REQUIRED 且 loa-max-age=0。 |
| 操作步骤 | A. 正向：在 C-01 中确认交互流程依次出现密码表单与 OTP（TOTP）表单（记录两个表单页出现的顺序和 action URL path，不记录表单隐藏输入内容除 flow execution 等非秘密公开字段），必须实际输入正确密码与正确 TOTP 才获得 code。B. 错密码子项：新开独立 Cookie 会话走 start，提交 prod_mgr 错误密码（在正确密码字符串末位替换一个字符得到确定错误密码，不改写原密码）。C. 错 TOTP 子项：用正确密码进入 OTP 页，计算真实 TOTP 后构造一个确保不等于真实值的 6 位错误码（如 (真实码+1) mod 1000000 六位补零）提交。 |
| 预期 HTTP 状态和业务结果 | A 正向：确实经历密码+TOTP 两级表单，未凭 SSO Cookie 跳过（保持 Cookie 会话再发起第 2 次授权仍重出密码与 OTP 表单则记 PASS 证据）；登录成功回调 302 发 ticket。B 错密码：Keycloak 登录页 HTTP 200 返回含错误提示的登录表单，**不产生 redirect code**（无 302 到 8090 callback），Admin 侧无新会话。C 错 TOTP：Keycloak OTP 页 HTTP 200 返回错误提示，**不产生 redirect code**，Admin 侧无新会话。 |
| 需要读取或写入的数据 | 读取：测试密码与 totp_secret 内存读取、Keycloak 表单字段；BFF 对用户密码/TOTP 完全不接触（由 Keycloak 直接验证）。写入：密码/TOTP 失败发生在 Keycloak 侧、未到 Admin 回调时不产生 PG 审计行（除非 Keycloak 自身 H2 登录失败计数——Keycloak 内部行为，不改 PG）。若 Keycloak 自身暴力破解策略触发临时锁，应立即停止后续重试（每个子项最多尝试 1 次，禁止连续爆破重试）。 |
| 需要的服务及配置 | 本地 Keycloak 8081 的 dsbit-admin-login Browser Flow（密码与 OTP Form 均 REQUIRED、loa-max-age=0）；Admin 8090。 |
| 测试证据 | 表单序列标签列表（如 [username_password_form, otp_form]）、密码页与 OTP 页 HTTP 状态、最终是否返回 302 到 callback 的布尔值、错误页文案是否含通用认证失败提示（截取不含个人数据的前 80 字或仅布尔匹配）、Admin 会话计数前后对比（通过尝试用随机 token 或失败回调验证无有效会话生成）。 |
| 失败判据 | 错密码或错 TOTP 仍返回 code/302 到 callback 或完成 Admin 登录（FAIL）；正向登录未出现 OTP 表单即发 code（FAIL，G2 不满足，立即停止不放宽）；正向因配置未触发 MFA 而放行即停止并按工作令报告。 |
| 是否需要额外 Owner 授权 | 需要：同 C-01 授权（使用测试密码/TOTP 材料、启动 Admin 与必要的 Keycloak 运行状态）。错密码/错 TOTP 每类仅试 1 次以避免触发账号锁定策略，无需修改 Keycloak MFA 策略授权。 |

### C-03：ID Token 签名、Issuer、Audience、有效期验证（分层结论）

| 字段 | 内容 |
|---|---|
| 前置条件 | C-01 环境就绪；本地 JWKS 端点可从 127.0.0.1:8081 公开访问（无需凭据）。架构事实：按 G4 BFF 设计，Admin 不把 IdP Token 返回浏览器，因此纯 BFF 流程外部测试客户端拿不到 ID Token 原文。本场景严格拆分为四个独立结论层：C-03a（合法 Token 端到端接受）、C-03b（独立测试进程 PKCE Token Exchange 与内存验签核验，需独立获批 A-5）、C-03c（state/nonce 会话绑定拒绝）、C-03d（签名无效/iss 不符/aud 不符/azp 不符/过期或 TTL 超限/acr 非 2/缺 dsbit_admin_user_id 共 7 项独立负向拒绝）。**A-3 已获批准不等于 C-03b 获批**。理解独立直连重定向细节：为保持与 Keycloak 注册的 redirect_uri 完全一致，C-03b 请求的 redirect_uri 仍是 http://127.0.0.1:8090/api/auth/oidc/callback，但测试脚本拿到 302 Location 后只在内存解析 code 参数、不向 8090 发起该回调请求，避免 BFF 抢先消费 code 或发生 PKCE 冲突。 |
| 操作步骤 | 1) C-03a 合法 Token 端到端接受：走 C-01 完整 BFF 回调并兑换票据访问 /api/auth/me 200（仅证明 BFF 接受了一枚通过其当前运行时校验的真实签发 ID Token）。2) C-03c 会话绑定拒绝：对已消费 state 重放或用错误 state 搭配 code 请求 callback（不伪造 Token），验证一次性 state 拦截。3) C-03b 独立测试进程验证（**仅当 A-5 获批时执行**）：脚本自行生成独立 PKCE S256 verifier/challenge 与 state/nonce，在 Keycloak 授权页完成 prod_mgr 真实密码+TOTP（测试密码/TOTP 材料读取依 A-3），跟随 302 但只从 Location 内存解析 code（不发往 8090）；随后独立测试进程在**内存中读取 Client Secret 文件**（dsbit-admin-login.secret），用自己的 code_verifier 向 Keycloak Token Endpoint 发起本次 C-03b 唯一一次 Authorization Code + PKCE Token Exchange（HTTP Basic 使用内存 Client ID/Secret，token 请求带原 redirect_uri 与 code_verifier）；随后在进程内存中用公开 JWKS 完成 ID Token 验签并核对非敏感字段 **iss、aud、azp、exp、iat、acr、dsbit_admin_user_id**（并核对 exp-iat<=300），token 原文与 Secret 原文立即丢弃绝不落盘或输出。4) C-03d 7 项独立负向细项：默认不执行。不改签名密钥/issuer/mapper/TTL 配置且 BFF 不接收外部 id_token 的边界下无法真实投递 → **默认全部 NOT_TESTED**（仅旁证 N4 离线单测，标注非真实联调）。 |
| 预期 HTTP 状态和业务结果 | 分层预期，绝不合并：C-03a：BFF 回调 302 且 /me 200（PASS 仅代表正向接受链路通过，不能据此声称完成独立验签）。C-03c：回调 HTTP 401、无 ticket、无会话。C-03b（**仅 A-5 获批执行时**）：Token Exchange HTTP 200，RS256 公开 JWKS 验签通过，iss == http://127.0.0.1:8081/realms/dsbit-business-api-local，azp == dsbit-admin-login，aud 包含 dsbit-admin-login，exp 与 iat 均存在且 exp-iat <= 300、exp > 当前时间，acr == 2，dsbit_admin_user_id == SEED-PROD_MGR（PASS 仅代表本次实测字段与验签符合）。**未获 A-5（包括仅获 A-3 的情形）时 C-03b 标记 NOT_TESTED，测试脚本不得读取 Client Secret**。C-03d 7 项：默认全部 NOT_TESTED。 |
| 需要读取或写入的数据 | 读取：公开 JWKS（无凭据）；C-03b 仅在 A-5 获批时由独立测试脚本在内存读取 Client Secret 文件用于该次 C-03b Token Exchange，测试密码/TOTP 材料读取归 A-3；C-03a 仅 BFF 进程内部读 Secret。**仅获 A-3 没有 A-5 时，独立测试进程严禁以任何形式读取 Client Secret，也不得通过命令行参数、环境变量转储、临时文件或复制副本绕过**。写入：C-03a/C-03c 的 BFF 成功或失败回调按应用逻辑写 audit_events 审计行；C-03b 独立直连不经 BFF 故不写 PG；C-03d 未执行无读写。 |
| 需要的服务及配置 | 本地 Keycloak 8081（/protocol/openid-connect/certs、/auth、/token）；本地 Admin BFF 8090（C-03a/C-03c 通道；C-03b 仅核对 Location 指向但不向 8090 发该回调请求）。 |
| 测试证据 | 证据 JSON 固定分四个独立顶层键，不设 all_pass：c03a_bff_positive_accept、c03c_state_binding_rejection、c03b_direct_token_claims（未获 A-5 时值为对象 {status: NOT_TESTED, reason: A-5 未获批}；获批执行时记录 token_exchange_http_status、签名验签布尔值与非敏感字段 iss/aud/azp/exp/iat/acr/dsbit_admin_user_id 值及 exp-iat 数值，绝不保存 JWT 原文、签名原文或 Secret）、c03d_negative_token_conditions（内含 7 个子键默认全 NOT_TESTED）。C-03b 即使通过也不得反推 C-03a 或 C-03d 结论；报告正文逐层给结论，禁止写「C-03 全部通过」。写盘前正则断言无三段式 JWT 原文、无 Secret 内容。 |
| 失败判据 | C-03a 合法流程未成功 → FAIL；C-03c state 重放返回非 401 或发放票据 → FAIL；C-03b 获批执行时 Token Exchange 非 200 或验签/任一声明字段不符 → FAIL；C-03b 未获批时只能记 NOT_TESTED（若擅自读取 Secret 或执行交换属越权违规，立即判违规停止并报告）；C-03d 未实测被标 PASS → 判报告违规 FAIL。 |
| 是否需要额外 Owner 授权 | C-03a 与 C-03c 仅需 N6-C 基础联调授权；C-03b 需 Owner 单独批准 **A-5**（A-5 内含独立测试进程读取 Client Secret 与 Token Exchange、内存验签两个动作授权），A-3 不能替代 A-5。C-03d 默认保持 NOT_TESTED，不修改 Keycloak 配置；如未来要求实测须另发专门授权明确安全构造与恢复方案。 |

### C-04：dsbit_admin_user_id Claim 到现有 Admin user_id 的映射

| 字段 | 内容 |
|---|---|
| 前置条件 | C-01 已完成一次成功 BFF 登录；A2（Keycloak 在线属性）与 A3（PG user_id）此前已证明值均为 SEED-PROD_MGR，执行前需在 Keycloak 恢复运行后用只读 GET 再确认一次 prod_mgr 属性未变。 |
| 操作步骤 | 1) 在 C-01 取得会话 token 后 GET /api/auth/me；2) 核对返回 JSON 的 user_id、username、roles、session_id；3) 对照 PG 只读查询 SELECT user_id, username, active, roles FROM dsbit_admin.users WHERE user_id = %s（传 SEED-PROD_MGR）；4) 确认 roles 与 username 均来自 PG 数据库用户记录而非 Keycloak（例如响应 user_id 为 SEED-PROD_MGR，而 Keycloak sub UUID 为 edd8fadc-... 开头——只需断言响应 user_id != Keycloak sub 且等于 PG user_id，无需在证据中输出完整 Keycloak UUID 或会话 id 原值，session_id 只记录存在性与长度）。 |
| 预期 HTTP 状态和业务结果 | GET /api/auth/me 返回 HTTP 200；body.user_id == SEED-PROD_MGR、username == prod_mgr、roles 包含 R2（与 PG roles=[R2] 一致）；session_id 非空（SES- 前缀，证据中脱敏为前缀+长度）。证明身份精确映射到现有 PG 用户且未把 Keycloak sub 当主键。 |
| 需要读取或写入的数据 | 读取：PG users 表非敏感列（只读 SELECT 指定列）、/api/auth/me 响应；写入：无新增（登录审计已在 C-01 记录）。绝不向 users 表写入、不创建用户、不授予或修改角色。 |
| 需要的服务及配置 | 本地 PostgreSQL 5432（prod_mgr 既有记录 user_id=SEED-PROD_MGR，role=dsbit_admin_app 只读 SELECT 权限）；本地 Keycloak 8081（Claim 签发）；本地 Admin 8090（PostgresAdminStore.get_user）。 |
| 测试证据 | 脱敏 JSON：/api/auth/me HTTP 200、断言 user_id 相等布尔值、username 值、roles 值列表、响应 user_id 不等于 Keycloak sub 的布尔结果、PG 只读核对行数=1。不记录 session_id 完整值。 |
| 失败判据 | user_id 不等于 SEED-PROD_MGR、返回了 Keycloak UUID、username 或 roles 与 PG 不符、或 API 返回非 200 → FAIL。若 Keycloak 重启后属性与 A3 user_id 不再一致（如被人改过）→ 触发工作令停止条件，判 BLOCKED 并立即停止不自行修复。 |
| 是否需要额外 Owner 授权 | 需要：N6-C 基础联调授权与 PG 只读 SELECT 授权。不改任何用户或 Claim 配置，无额外配置修改授权需求。 |

### C-05：禁用用户、映射不存在用户及权限不足时的拒绝行为

| 字段 | 内容 |
|---|---|
| 前置条件 | 权限不足子项仅需 C-01 正常登录态（prod_mgr 当前 roles=[R2]）即可执行且零数据修改；映射不存在与禁用用户子项必须获得对应的临时变更单独授权才执行，未授权则子项标 NOT_TESTED 或 BLOCKED。各负向子项串行单独执行，绝不同时改两处状态。 |
| 操作步骤 | 子项 1（权限不足，零改数据，优先执行）：用 R2 会话 token 调 GET http://127.0.0.1:8090/api/users（源码核实 service.list_users 检查 user.manage 权限，权限矩阵中 user.manage 仅 {R1}）。子项 2（映射不存在，需单独授权临时改 Keycloak 属性）：先用 Admin REST GET 完整读出 prod_mgr UserRepresentation 并内存备份其 attributes；仅将 attributes[dsbit_admin_user_id] 临时改为 [NONEXISTENT_UID_N6C_01]，用 PUT 更新后读回确认；走完整密码+TOTP 到 Admin callback（预期失败）；无论成败立即恢复原 attributes（dsbit_admin_user_id 恢复 [SEED-PROD_MGR]）并 PUT + GET 读回核验；最后复测一次正常 C-01 登录 200 确认完全恢复。子项 3（禁用用户，需单独授权临时改 PG active）：执行前只读 SELECT 记录 active 原值；单事务 UPDATE dsbit_admin.users SET active=false WHERE user_id=SEED-PROD_MGR AND username=prod_mgr 并 COMMIT；走完整密码+TOTP 到 Admin callback（预期失败）；随后立即单事务 UPDATE 恢复 active=true 并 COMMIT + SELECT 读回确认 active=true；最后复测一次正常 C-01 登录 200。绝不触碰 failed_login_count 或密码列。 |
| 预期 HTTP 状态和业务结果 | 子项 1：GET /api/users 返回 **HTTP 403**（ForbiddenError），业务列表不返回；同一 token 访问 /api/auth/me 仍 200。子项 2（已授权执行时）：BFF 回调返回 **HTTP 401**（store.get_user 返回 None → UnauthenticatedError），不发票据、不建会话，PG 写 1 行 LOGIN FAILURE 审计；恢复后正常登录 302/200 成功。子项 3（已授权执行时）：BFF 回调返回 **HTTP 403**（admin_oidc.py 第 574–575 行 if not user.active 抛 ForbiddenError，外层 except AdminError 保留 403，注意不是 401），失败在建会话之前故不创建新会话；恢复 active=true 后正常登录成功。 |
| 需要读取或写入的数据 | 读取：R2 token 的 /me 与 /api/users 响应、Keycloak 用户属性、PG users 的 user_id/username/active/roles。写入：子项 1 默认不写业务数据（403 在 service 权限检查处拦截，是否写拒绝审计取决于既有逻辑，预期不写 LOGIN 审计）；子项 2 仅在获授权时 PUT Keycloak 用户属性 1 次临时改+1 次恢复，并在失败回调时向 audit_events 写 FAILURE 审计行；子项 3 仅在获授权时对 users 表做恰好 2 次单行 UPDATE（false 与 true）且立即恢复，另加失败回调 FAILURE 审计行。禁止 INSERT/DELETE 任何用户，禁止修改角色。 |
| 需要的服务及配置 | 本地 Keycloak 8081（Admin REST 仅用于获授权的临时属性改/恢复与只读核对）；本地 PostgreSQL 5432（dsbit_admin_app 在默认模式下无 users UPDATE 权限或需 Owner 指定角色——注意：dsbit_admin_app 对 users 的 SELECT 已验证为 true，但 UPDATE 权限未验证；若执行子项 3 需 Owner 指定具备 UPDATE 权限的既有本地管理角色连接，且禁止临时 GRANT 权限）；Admin 8090。 |
| 测试证据 | 子项 1：/api/users 403 状态码与错误 code 记录。子项 2：临时改前后属性断言布尔值（证据只记期望值匹配 true/false，非敏感 UID 字符串可记）、回调 401 状态、恢复后 GET 确认属性为原值布尔结果、恢复后正常登录成功记录。子项 3：恢复前后 active 布尔值读回、回调 403 状态码与错误码（FORBIDDEN）、恢复后正常登录成功记录、users 表总行数前后不变（恒为 5）。 |
| 失败判据 | R2 能访问 /api/users 拿到数据（200）→ FAIL；映射不存在或禁用用户拿到 302 ticket / 有效会话 → FAIL（fail-closed 被突破，立即停止）；临时变更恢复失败或恢复后复测登录不成功 → FAIL 并立即停止后续所有测试向 Owner 报告现场。 |
| 是否需要额外 Owner 授权 | 子项 1 仅需 N6-C 基础联调授权（无额外数据修改授权）。子项 2 **必须 Owner 单独明确授权修改并恢复 Keycloak 用户 dsbit_admin_user_id 属性**（未授权则不执行，标 NOT_TESTED）。子项 3 **必须 Owner 单独明确授权对 PG users 表做临时 active UPDATE 并恢复，且指定有权限连接角色**（未授权则不执行，标 BLOCKED/NOT_TESTED；禁止临时 GRANT）。 |

### C-06：Admin Session 创建、访问及有效性

| 字段 | 内容 |
|---|---|
| 前置条件 | C-01 正常登录成功并兑换得到 access_token；当前无任何会话失效事件。 |
| 操作步骤 | 1) 携有效 Bearer token GET /api/auth/me（预期 200 并核对 user_id/roles）；2) 携同一 token 访问 R2 有权限的只读业务接口 GET /api/products（product.read 权限为全部角色）确认真实业务读路径鉴权通过；3) 使用篡改后的无效 token（如随机串）GET /api/auth/me 与 GET /api/products；4) 确认 token 仅保存在测试脚本内存变量中，用于 Authorization: Bearer 请求头，不写 Cookie、不写本地文件。 |
| 预期 HTTP 状态和业务结果 | 有效 token：/api/auth/me 返回 **200**（user_id=SEED-PROD_MGR、roles 含 R2），GET /api/products 返回 **200**（R2 具备 product.read）。无效/篡改 token：两接口均返回 **HTTP 401**（UNAUTHENTICATED），不返回任何业务数据、不降级匿名身份。会话只存在于 Admin 进程内存中，不在 PG 创建会话表记录。 |
| 需要读取或写入的数据 | 读取：/api/auth/me 与 /api/products 响应、PG users 每次 get_user 只读 SELECT。写入：业务只读 GET 正常不写业务表；鉴权成功/失败是否产生审计按既有接口逻辑（预期普通查询不产生 LOGIN 审计）。 |
| 需要的服务及配置 | 本地 Admin 8090（AuthContext.principal_from_token 每次请求用 store.get_user 校验 active 与 roles）；本地 PG 5432（users 只读）。 |
| 测试证据 | 三次请求各自 HTTP 状态码、user_id 相等断言布尔值、roles 列表、401 错误 code；会话 session_id 只记存在性布尔值（不记原值）。 |
| 失败判据 | 有效 token 返回非 200，或无效/篡改 token 返回非 401（如 200）→ FAIL；返回匿名默认管理员信息 → FAIL 并立即停止。 |
| 是否需要额外 Owner 授权 | 仅需 N6-C 基础联调授权（无额外写入或配置变更授权）。 |

### C-07：Session 过期、撤销及并发限制（独立自有会话与收尾）

| 字段 | 内容 |
|---|---|
| 前置条件 | 前置环境与配置依赖 C-01 已就绪；**会话独立规则**：C-07 所需会话全部由本场景自行重新登录产生（A 用 T_revoke，B 用 T_1...T_limit 与 T_new），不复用 C-01 或 C-06 的 token。执行前只读确认 settings.max_concurrent_sessions（默认 2）并记录。B 子项末尾有独立的收尾清理步骤（逐个撤销本场景剩余有效会话），清理验证不依赖重启进程，且清理结果与并发本体结果分开记录。审计基线只在本场景内部按步骤读取，禁止跨场景使用 C-01 历史基线。 |
| 操作步骤 | A. 本地撤销子项（专用会话 T_revoke）：C-07 先自走完整密码+TOTP 登录兑换得 T_revoke（准备登录审计单独记 prep_a_delta）→ 读 L_rev0 → POST /api/auth/logout → 携 T_revoke GET /api/auth/me（401）→ 读 L_rev1，计算 revoke_action_delta = L_rev1 - L_rev0。B. 并发限制子项分两段（并发本体 + **C-07 B 独立收尾**）：【并发本体】先确认测试进程内无其他本测试残留活跃会话（或如实记录起始活跃数），连续完成 limit（默认 2）次完整独立登录得 [T_1 ... T_limit]，随后记录 count C0（并发测试动作前基线），再执行第 limit+1 次完整登录得 T_new（每次真实密码+TOTP，避免同秒重复 TOTP 可 sleep 至下一秒），依次携 T_1 与最新 limit 个 token 访问 /api/auth/me，并用最新有效 token 调 GET /api/auth/sessions 统计 active=true 数，再读 count C1，计算 **concurrency_test_delta = C1 - C0**（只含并发测试本体增量）。【**C-07 B 独立收尾**】严格在并发验证完成后执行：① 记录并发验证完成时仍然有效的本场景 Session 编号标签列表（只记测试编号标签如 T_limit...T_new 与 session_id 长度，**不记录 Token 原文、不记录完整 session_id**）；② **逐个**对本场景仍有效的 Session 调用其对应的 POST /api/auth/logout 撤销（仅使用各会话自己的 token 操作本场景会话，**不触碰其他场景或既有用户的 Session**，**不以进程重启代替逐个撤销验证**）；③ 每次撤销后立即使用对应 Token 再次访问 /api/auth/me，确认均返回 HTTP 401；④ 记录收尾撤销前后的有效 Session 数量（pre_cleanup_active_count 与 post_cleanup_active_count，预期本场景有效会话收尾后归零）；⑤ 在收尾动作开始前与全部撤销完成后分别读取 count（cleanup_before 与 cleanup_after），独立记录 **`cleanup_action_delta = cleanup_after - cleanup_before`**，**不得混入并发测试本身的 concurrency_test_delta**。收尾动作仅调本地 /api/auth/logout 验证本地撤销（其响应中附带的 logout_url 不在 C-07 内对 Keycloak 请求，Keycloak 登出归 C-08 验证）。C. 真实 TTL 过期：默认不做真实等待、不改 TTL 配置，标 NOT_TESTED。 |
| 预期 HTTP 状态和业务结果 | A：POST /api/auth/logout 200、logged_out=true 且 logout_url 无 id_token_hint，T_revoke 二次 /me 401，revoke_action_delta 反映登出审计。B 并发本体：T_1（超出并发窗口最早会话）访问 /api/auth/me 返回 **HTTP 401**（被 superseded_by_new_session 撤销），最新 limit 个 token 访问 /api/auth/me 返回 **HTTP 200**，active=true 计数不超过 limit（默认 2），concurrency_test_delta 仅对应最后一次超并发登录的审计增量。B **C-07 B 独立收尾**：对剩余有效会话逐个撤销接口均返回 200，每个对应 Token 在撤销后访问 /api/auth/me **均返回 HTTP 401**，收尾后本场景有效 Session 数 post_cleanup_active_count == 0（收尾前 pre_cleanup_active_count 记录实际剩余有效数，默认 2），cleanup_action_delta 独立反映收尾产生的 LOGOUT 审计行数且不混入并发测试增量。C：TTL 真实过期 NOT_TESTED。 |
| 需要读取或写入的数据 | 读取：本场景自建 token（仅内存）、/me、logout 响应、/api/auth/sessions 的 active 计数及各自阶段前后 PG audit_events 的 count。写入：A 准备登录 1 行 LOGIN SUCCESS 审计与登出 1 行 LOGOUT 审计；B 并发本体产生登录审计（计入 concurrency_test_delta），B 收尾逐个登出产生对应数量的 LOGOUT 审计（**单独计入 cleanup_action_delta，不与并发增量合并**）；会话仅存进程内存不写 PG 会话表，不改 users 数据。 |
| 需要的服务及配置 | 本地 Keycloak 8081（密码+TOTP 重认证，loa-max-age=0）；本地 Admin 8090（SessionManager 并发上限与逐个本地登出撤销，不重启进程）；PG audit_events 审计写入与只读 count。 |
| 测试证据 | 证据 JSON 分阶段独立记录：phase_a（各 HTTP 状态码、prep_a_delta、revoke_action_delta）；phase_b_concurrency（token 编号标签列表及状态序列如 [401, 200, 200]、active_after_concurrency、concurrency_test_delta、concurrency_pass 布尔值）；phase_b_cleanup（remaining_session_labels 编号标签列表、pre_cleanup_active_count、post_cleanup_active_count、each_me_401_after_cleanup 布尔列表、all_cleanup_me_401 布尔值、cleanup_action_delta、cleanup_pass 布尔值——**concurrency_pass 与 cleanup_pass 独立评判，绝不把清理结果混入并发测试结论**）；ttl_expiry（固定 NOT_TESTED）。Token 原文与完整 session_id 绝不写入证据。 |
| 失败判据 | 并发本体：T_1 仍 200 或最新 limit 个 token 误撤 → 并发本体 FAIL。**C-07 B 收尾清理判据（独立）**：收尾时任一对应 Token 撤销后访问 /api/auth/me 非 401、或 post_cleanup_active_count 不等于 0、或以重启 Admin 进程代替逐个撤销 → 单独判 cleanup_pass=false（收尾清理 FAIL）并在报告披露残留风险，不抹掉也不篡改已得出的并发本体结果；触碰非本场景会话或审计增量混算 → 违规立即停止并记 FAIL。 |
| 是否需要额外 Owner 授权 | 需要：基础联调授权（C-07 自建多次密码+TOTP 登录与逐个本地登出收尾）与 audit_events 审计写入授权、只读 count 查询授权；无需修改配置或重启服务授权（禁止用重启代替收尾）。C 项真实 TTL 如需实测须 Owner 另行明确指示（默认 NOT_TESTED）。 |

### C-08：Logout 与审计行为（L0/L1/L2 三计数与独立登录）

| 字段 | 内容 |
|---|---|
| 前置条件 | **会话独立前置规则**：C-08 开始前由本场景自己重新完成一次完整密码+TOTP 登录，取得专用 T_logout 与最新 SSO Cookie，严禁复用 C-01/C-06/C-07 的任何 token。计数前置规则：必须在准备登录开始前先读取基线 **L0**，整个 C-08 严格采用 L0、L1、L2 三个时点计数，**不得跨场景使用 C-01、C-06 或 C-07 的历史基线**。已知 G8 设计不存 id_token_hint。 |
| 操作步骤 | 严格按以下五步时序执行，顺序不可颠倒：**1) 读取 L0**：准备登录开始前对 dsbit_admin.audit_events 只读 SELECT count(*) 记录基线 L0。**2) 执行 C-08 专用完整密码 + TOTP 登录**：通过 /api/auth/oidc/start 完成真实 Keycloak 密码与 TOTP、回调兑换票据取得本场景专用 T_logout。**3) 读取 L1**：确认准备登录完成后只读查询 audit_events count 记为 L1。**4) 执行本地 logout**：携 T_logout 调 POST http://127.0.0.1:8090/api/auth/logout，检查 200、logged_out=true、logout_url 的 host/path 与参数键名（含 client_id 与 post_logout_redirect_uri，无 id_token_hint）。**5) 读取 L2**：本地 logout 完成后只读查询 audit_events count 记为 L2；随后携同一 T_logout 访问 GET /api/auth/me（预期 401）并在后续复核一次（仍预期 401）。再按授权情况检查 Keycloak logout_url：用携带最新 SSO Cookie 的 loopback 客户端 GET logout_url，默认未获 A-8 时只观察返回页（预期确认登出页 HTTP 200）不提交确认；获 A-8 时才提交确认表单 POST 并跟随至 post_logout_redirect_uri。**审计计算公式严格固定为**：`preparation_login_delta = L1 - L0`；`logout_action_delta = L2 - L1`。两个增量分别对应准备登录阶段与本地登出动作，绝不相加替代或混为一个字段。 |
| 预期 HTTP 状态和业务结果 | L0 <= L1 <= L2 单调成立；preparation_login_delta（= L1 - L0）反映准备登录产生的 LOGIN SUCCESS 审计增量（预期 >=1），logout_action_delta（= L2 - L1）反映本地 logout 动作产生的 LOGOUT 审计增量（预期含 1 条 outcome=LOGOUT），两者分别统计不得合并；POST /api/auth/logout 返回 **HTTP 200**、logged_out=true、logout_url 无 id_token_hint；T_logout 在登出后的 /api/auth/me 请求返回 **HTTP 401**。Keycloak logout_url：未获 A-8 时记录返回状态（预期确认页 200）并将确认提交标 NOT_TESTED；A-8 获批提交后预期 302 回 http://127.0.0.1:8090/ 且 SSO Cookie 清除。若 Keycloak 因缺 id_token_hint 拒绝（4xx）→ 按 G8 如实报告失败披露，不改代码存 hint。 |
| 需要读取或写入的数据 | 读取：L0、L1、L2 三个 count 整数（均为只读 SELECT count(*) 非敏感聚合值）、logout 响应 JSON、各次 /me 响应。写入：步骤 2 准备登录产生 1 行 LOGIN SUCCESS 审计（体现于 L1-L0）；步骤 4 本地 logout 产生 1 行 LOGOUT 审计（体现于 L2-L1）；Keycloak 端清其自身 SSO 会话（仅获 A-8 提交确认时生效），不写 PG 用户表。 |
| 需要的服务及配置 | 本地 Admin 8090（本地登出路由、会话撤销与 Logout 审计写入）；本地 PostgreSQL 5432（audit_events 写入及三次只读 count 查询）；本地 Keycloak 8081（授权登录与 end_session 端点）。 |
| 测试证据 | 证据 JSON 完整记录五个时点顺序标记（L0_read、pre_login_done、L1_read、local_logout_done、L2_read）与三个整数计数 L0、L1、L2，以及两个独立字段 **preparation_login_delta**（数值 = L1-L0）与 **logout_action_delta**（数值 = L2-L1），并记录 monotonic_counts_ok（L0<=L1<=L2 布尔值）、logout_http_status、logged_out、logout_url_query_keys（仅键名）、post_logout_me_status、recheck_me_status、keycloak_logout_status 与 SSO Cookie 清除布尔值（或 NOT_TESTED 标签）。Token 与 Cookie 原值一律不落盘。 |
| 失败判据 | 时序未按 L0→准备登录→L1→logout→L2 执行或跨场景借了历史基线 → 执行无效须重测；L0/L1/L2 非单调（L1<L0 或 L2<L1）→ FAIL；logout_action_delta 未体现预期 LOGOUT 审计 → FAIL；登出后 T_logout 任一 /me 返回 200 → FAIL（严重安全失败）；logout 响应含 id_token_hint 或 IdP Token → FAIL。把 preparation_login_delta 与 logout_action_delta 合并上报为单一 delta → 视为证据格式违规。 |
| 是否需要额外 Owner 授权 | 需要：基础联调授权（含本场景专属的一次重新密码+TOTP 登录）与 audit_events 审计写入授权、三次只读 count 查询授权；**Keycloak 确认登出页 POST 提交需 A-8 授权**（未获批仅标确认提交与 SSO Cookie 清除 NOT_TESTED，本地登出部分独立下结论）。 |

### C-09：Keycloak 或 PostgreSQL 暂时不可用时的错误映射及 fail-closed 行为

| 字段 | 内容 |
|---|---|
| 前置条件 | 本场景放最后执行（在 C-01 至 C-08 已完成之后），避免影响其他用例。停止或重启 Keycloak、PostgreSQL 服务均属高风险操作，必须获得针对具体服务的单独明确启停授权；否则本场景对应子项整体标 BLOCKED，绝不擅自停服。默认建议不停止共享 PostgreSQL 5432。 |
| 操作步骤 | 子项 A（Keycloak 暂时不可用，仅在授权停止/重启 Keycloak 时执行）：先确认一个可正常工作的登录态/未登录 start 行为基线；按授权方式停止 Keycloak 8081 进程（停止前记录 PID 12032 之外的当前实际 PID，确认目标确为本地 Keycloak 进程）；1) 请求 GET 8090 /api/auth/oidc/start（预期仍返回本地拼接的 302，但跟随到 8081 时测试客户端发生连接失败，证明不会跳过 Keycloak 给票）；2) 用该 start 得到的真实 state 携任意 code 请求 Admin callback；3) 尝试用此前已签发的 Admin 会话 token 访问 /api/auth/me（验证 IdP 短暂不可用时已建本地会话的独立性，如实记录实际行为）。完成后按授权恢复启动 Keycloak 并等待公开 Discovery 200（含 H2 持久化重启），复测一次正常 C-01 登录确认恢复。子项 B（PG 暂时不可用，仅在 Owner 单独明确授权停止/恢复 PG 时执行）：在已持有有效 token 时按授权暂停本地 PG 连接服务（停止或暂停 postgres）→ 携 token GET /api/auth/me → 携有效 state 与任意 code 请求 callback（state 在 BFF 内存中生成有效但 get_user 抛连接异常）→ 恢复 PG 并确认 5432 恢复监听且原 token /me 恢复 200。默认未授权则子项 B 不执行标 BLOCKED，以 N6-B 离线 401/500 测试作旁证但明确非真实联调。 |
| 预期 HTTP 状态和业务结果 | 子项 A：跟随 8081 失败发生连接错误（无绕过）；Admin callback 在 OidcTokenClient 换 token 阶段连接 Keycloak 失败抛 httpx.HTTPError → UpstreamUnavailableError（503）且为 AdminError 子类被外层保留 → 预期 **HTTP 503**（不发 ticket、无新会话）；Keycloak 恢复后复测登录成功 302。子项 B（若授权）：已登录请求 /api/auth/me 在 get_user 失败时返回 **HTTP 500**（INTERNAL_ERROR，fail-closed 不泄露身份）；新回调在 get_user 失败时返回 **HTTP 401**（普通异常包成 UnauthenticatedError，失败审计也因 PG 不可用而静默失败）且无 ticket 无会话；PG 恢复后原会话 token /me 恢复 **200**（会话未被误撤）。 |
| 需要读取或写入的数据 | 读取：callback HTTP 状态与脱敏错误 code、/me HTTP 状态与错误 code。写入：Keycloak 故障时回调失败尝试写 FAILURE 审计但 audit_events 表仍可写（若 PG 仍正常，可能产生失败审计行）；PG 故障时 `_audit_failure` 写失败被吞（预期 audit_events 行数不增加，恢复后只读核对）。 |
| 需要的服务及配置 | 本地 Keycloak 8081（可启停）；本地 PostgreSQL 5432（默认不停）；本地 Admin 8090（保持运行观察故障映射；Admin 进程会话在内存中，Keycloak 或 PG 短暂中断期间 Admin 进程本身不重启）。 |
| 测试证据 | 每步 HTTP 状态码与业务错误 code（UPSTREAM_UNAVAILABLE / UNAUTHENTICATED / INTERNAL_ERROR）、响应中不含内部连接串或密码的断言布尔值、无 ticket/Set-Cookie 断言布尔值、故障前后 audit_events 行数增量（只读 count）、恢复后正常登录复测结果。记录各步开始与结束时间戳。 |
| 失败判据 | Keycloak 不可达时回调返回 302 发 ticket 或 200 成功登录 → FAIL（严重 fail-closed 失守）；PG 不可达时返回 200 或降级为 Mock/内存身份 → FAIL（严重失守，立即停止）；故障恢复后正常登录或原会话不能恢复且非代码设计预期 → FAIL。未获启停授权而执行停服 → 违规（本方案默认禁止，子项直接标 BLOCKED）。 |
| 是否需要额外 Owner 授权 | 子项 A **必须 Owner 单独明确授权停止一次并重新启动一次本地 Keycloak 8081 进程**（含等待就绪）。子项 B **必须 Owner 单独明确授权停止并恢复本地 PostgreSQL 服务**（默认不建议，未授权则整个子项 B 标 BLOCKED，不执行真实停库）。 |

## 4. 执行顺序和依赖关系

推荐严格按以下阶段门控串行执行，任一门控未通过即停在该阶段并如实标记 BLOCKED / FAIL，不跳步、不用 Mock 替代：

| 阶段 | 内容 | 进入下一阶段条件 |
|---|---|
| P0 环境阻塞解除与只读复核 | 确认 Keycloak 8081 已由获授权方式恢复运行（当前 17:31 未运行）与公开 Discovery/JWKS 无凭据 GET；PG 5432 只读映射核对与基线计数、N6-B 两文件 SHA 核对。**Admin REST 复核仅在 A-11 获批后执行**：优先查有无既有受限管理身份（无则不得自行创建用户/角色或提权）；若无且只能用 master admin 则标记 HIGH_PRIVILEGE_CREDENTIAL_USE，并用 admin-cli password grant 换临时 token（该 grant 当前可用性为 NOT_VERIFIED，实施阶段实测成功才可记已验证），每次请求前做 5 项白名单校验 | 公开端点与 PG 核对 PASS；未获 A-11 或管理员 token grant/权限验证未通过（如 401/403）时 P0 在线 Admin REST 检查标 NOT_VERIFIED，A-6 标 BLOCKED；禁止临时提权或用未授权超级用户替代 |
| P1 启动本地 Admin 8090 并做无登录预检 | 用外层包装脚本（PYTHONPATH 指向含 N6-B 的 worktree、access_log=False、上节 2.3 环境变量）在 127.0.0.1:8090 启动 build_pilot_admin_app；无凭据 GET /api/health 200、GET /api/auth/local/test-users 403、GET /api/auth/oidc/login-url 403 | 真实模式启动成功（pilot_auth_mode=REAL_OIDC_PKCE_MFA）且模拟路由全 403，否则 FAIL/BLOCKED |
| P2 主正向链路 | C-01 → C-04 → C-06 → C-03a（BFF 正向接受）与 C-03c（state 拒绝）；C-03b **仅在 A-5 获批后**执行（A-5 内独立进程读 Secret 换 Token，未获 A-5 即使已获 A-3 也标 C-03b=NOT_TESTED）；C-03d 默认全 NOT_TESTED | 分层结果分别记录；C-03a/C-03c 失败先归因并停止，未测项写 NOT_TESTED 不标 PASS |
| P3 不依赖故障停服的 MFA、会话与权限 | C-02（错密码/错 TOTP 各 1 次）→ C-07 A/B（**含 C-07 B 末尾独立收尾逐个撤销剩余会话并验证 /me 401**，收尾审计独立记 cleanup_action_delta）→ C-05 子项 1（R2 访问 /api/users 403）→ C-08（**严格执行 L0→准备登录→L1→本地 logout→L2 五拍时序，公式 preparation_login_delta=L1-L0 与 logout_action_delta=L2-L1 分开记录**） | C-07 收尾后本场景活跃会话归零（未归零记 cleanup_pass=false 披露），C-08 再独立登录互不干扰；各场景审计增量分开不合并 |
| P4 授权依赖型负向与故障恢复 | C-05 子项 2（**需 A-6 与 A-11 同时获批**，且按 A-11 白名单校验 PUT 属性改/恢复，高权限 token 不落盘）→ C-05 子项 3（PG active 临时改/恢复，需 A-7 指定角色，禁止提权）→ C-09 A（Keycloak 停启，需 A-9）→ C-09 B（PG 停启，需 A-10，默认不做）→ 收尾健康核对 | 每步临时变更恢复后必须复测 C-01 正常登录通过；未授权或缺前提项直接标 NOT_TESTED / BLOCKED 跳过 |
| P5 收尾与证据封存 | 停止临时 8090 Admin 进程（在获授权的停止范围内），Keycloak 8081 默认保持运行（如 Owner 指定关停需明确指示）；核对 users 行数、prod_mgr active 与 Keycloak 属性均已恢复基线值、audit_events 仅增加测试期间预期审计行、N6-B 工作区两文件 SHA 未变且未 commit | 全部收尾核对通过后输出脱敏证据与汇总报告，交 Owner 复核 |

依赖说明：C-01 仅作登录链路可用性与映射基线证明；C-07/C-08 的会话各自独立登录产生。C-07 B 在并发验证后必须在本场景内完成收尾（逐个撤销剩余有效会话并验证对应 token /me 全 401、本场景有效会话归零），因此 C-07 结束时不会给后续 C-08 留下未清理的本场景残留会话；C-08 仍按自身强制规则重新独立登录，并用 L0（准备登录前）/L1（准备登录后）/L2（logout 后）在本场景内计算 preparation_login_delta 与 logout_action_delta，不引用任何历史场景基线。C-05 子项 2 临时改属性后必须先恢复再测子项 3。

## 5. 需要 Owner 单独授权的操作清单

以下操作均**不在本方案准备指令授权内**，必须在 Owner 后续 N6-C 授权中逐项明确勾选/批准；未获批准的项目一律不执行并按对应状态标注 BLOCKED 或 NOT_TESTED：

| 授权编号 | 待授权操作 | 涉及对象与范围限定 | 未获授权时的处理 |
|---|---|---|---|
| A-1 | 恢复运行本地 Keycloak 服务 | 当前 Keycloak 8081 未运行（BLOCKED）。授权 Owner 手动启动或授权 TRAE 按既有命令 kc.bat start-dev --http-host=127.0.0.1 --http-port=8081 --db=dev-file 启动一次（失败不自行换方式重试）。不改 Keycloak 配置 | 维持 BLOCKED，不启动任何 Keycloak 进程 |
| A-2 | 启动与收尾停止本地 Admin 8090 服务 | 仅允许在 127.0.0.1:8090 用 N6-B 所在 worktree 源码运行 build_pilot_admin_app（local_test_auth_enabled=false），并允许在测试收尾时停止该测试进程 | 维持 BLOCKED，不启动 Admin 8090 |
| A-3 | 业务登录凭据与 BFF Client Secret 使用（不含测试进程 Client Secret 与不含管理员凭据） | 严格只允许：① **BFF 进程**读取 Client Secret 文件（仅传路径给 BFF，由 BFF 内部读取）；② **测试进程**读取业务测试用户 prod_mgr 的密码和 TOTP 材料（n4-test-user.txt）用于 Keycloak 表单密码与 TOTP 计算。全部只在内存中使用，不打印、不写日志、不落盘、不提交。明确边界：**A-3 不自动授权独立测试进程读取 Client Secret**（也不含 master 管理员凭据，后者见 A-11） | 未获 A-3 则真实密码/TOTP 登录无法执行，C-01/C-02 等真实登录项 BLOCKED；仅获 A-3 时测试进程读 Client Secret 属越权禁止 |
| A-4 | PG audit_events 正常业务审计写入 + 只读计数核对 | 允许应用在登录成功/失败/登出时向既有表 dsbit_admin.audit_events 正常 INSERT 审计行（应用固有行为），并允许测试脚本只读 SELECT count 与非敏感 outcome/reason 核对增量；**不含**修改 users 数据、不含 DDL、不含删除审计行 | 若完全禁止 audit_events 新增行，正常登录审计写失败会导致回调 401 且触发 T-3 路径，真实登录正向链路将无法通过 → 判环境/授权冲突 BLOCKED，不可强行要求正向 PASS |
| A-5 | C-03b 独立测试进程 Token Exchange 与内存验签（含独立进程读取 Client Secret 专项授权） | 授权内容明确扩展为两个独立动作：**动作 A：独立 PKCE Token Exchange**——① 测试脚本可独立调用 Keycloak Token Endpoint；② **测试脚本（独立测试进程）可在内存中读取 Client Secret 文件**（dsbit-admin-login.secret）用于 Basic Auth；③ 仅允许本次 C-03b 所需的一次 Authorization Code + PKCE Token Exchange（从授权 302 Location 内存提取 code 但不向 8090 发回调，带原 redirect_uri 与自身 code_verifier）；④ 仅允许目标 Client `dsbit-admin-login` 和预定 Redirect URI `http://127.0.0.1:8090/api/auth/oidc/callback`；⑤ Token 原文和 Secret 原文不得落盘或输出。**动作 B：内存验签**——⑥ 允许测试脚本在内存中完成 ID Token 验签（用公开 JWKS）；⑦ 允许核对非敏感字段 `iss、aud、azp、exp、iat、acr、dsbit_admin_user_id`（含 exp-iat 校验）；⑧ 不保存 JWT 原文、签名原文或 Secret。**未授权行为**：仅获 A-3 没有 A-5 时不得由独立测试进程读取 Client Secret；A-5 未获批则 C-03b 标 NOT_TESTED；禁止通过复制 Secret 到命令行参数、环境变量转储、临时文件或其他方式绕过；C-03a 只用 BFF 链路，不能据此声称完成独立验签 | A-5 未获批（或仅获 A-3）→ 独立测试进程不得读 Client Secret，C-03b 标 NOT_TESTED（A-3 业务密码/TOTP 仍可用于 BFF 的 C-03a 登录） |
| A-6 | C-05 子项 2：临时修改并恢复 Keycloak prod_mgr 的 dsbit_admin_user_id 属性 | 仅临时改为 NONEXISTENT_UID_N6C_01 测一次未映射 401，立即恢复原值并读回 + 复测登录；不做其他用户/Client/Flow/MFA 变更。**严格前置条件：A-6 必须同时获得 A-6 与 A-11 授权（双授权同时获批）才有效**，且每次 PUT 必须过 A-11 的方法/Host/Realm/路径/目标 5 项执行白名单校验；仅获批 A-6 未获批 A-11 一律不执行 | 未获 A-6 标 NOT_TESTED；勾选 A-6 但未同时获批 A-11（或 A-11 身份权限未验证通过）标 BLOCKED，绝不发送 PUT |
| A-7 | C-05 子项 3：临时 UPDATE 并恢复 PG prod_mgr.active | 允许指定有权限的既有本地角色（不得临时 GRANT）执行恰好 2 次单行 UPDATE（active=false 后 active=true）并读回确认；不修改 failed_login_count 或密码 | 未授权（或无权限角色）则不执行，标 BLOCKED/NOT_TESTED，禁止擅自借超级用户改库 |
| A-8 | C-08 的 Keycloak 确认登出页表单提交 | 允许携带 SSO Cookie 向 Keycloak logout 确认页提交确认表单 POST（完成清 SSO Cookie 并 302） | 未授权则只测到 logout_url 返回的页面状态与本地登出，Keycloak 全局 SSO Cookie 清除部分标 NOT_TESTED |
| A-9 | C-09 A：停止并重新启动一次本地 Keycloak | 为测试回调 503 与恢复能力，授权停止当前 Keycloak 一次并在测试后立即启动一次等待就绪 | 未授权则 C-09 子项 A 标 BLOCKED（仅保留离线 503 证据旁证） |
| A-10 | C-09 B：停止并恢复本地 PostgreSQL 服务（默认不建议） | 需 Owner 单独明确授权停/起共享 postgres 服务并指定方式；本方案默认不推荐 | 未授权则子项 B 标 BLOCKED，不触碰 PG 进程 |
| A-11 | Keycloak Admin REST 管理凭据受限使用（编号不变；P0 在线复核与 A-6 前提） | 【Token 实际权限 vs 执行白名单区分】本项所用 master admin 凭据可能拥有**超出本任务范围的实际管理权限（Token 实际权限）**；下述 GET/PUT 白名单属于**执行者与测试脚本的执行约束（操作约束）**，不能据此声称管理员 access token 在技术上只拥有目标 Realm 的 GET 权限或最小权限；不得把高权限 Token 写入日志、证据或任何文件，临时 access token 仅保存在内存变量中用完即弃。【优先方案：受限管理身份】优先核查并选用**已有的、权限受限的管理身份**：① 仅允许查看 dsbit-business-api-local 所需 Realm、Client、Scope、Mapper、Authentication Flow 和 prod_mgr 属性；② 不允许访问其他 Realm；③ 不允许用户、Client、Realm 或 Flow 的写操作；④ **如果没有满足条件的既有身份，不得自行创建新用户、新角色或修改权限**（创建受限身份须另获 Owner 单独授权，本方案默认不含）。【备用方案：必须使用 master admin 时】若现有环境只有 master admin 凭据（既有本地文件 E:/workspace/keycloak-local/secrets/admin-password.txt，仅进程内存读取其内容），必须将 A-11 执行明确标记为 **HIGH_PRIVILEGE_CREDENTIAL_USE** 并在证据中写明：这是对高权限管理员凭据的受限使用、不代表最小权限身份。该模式下强制遵守 1–9 条：1) 仅允许针对 dsbit-business-api-local 的明确白名单请求；2) 测试脚本必须在**每次请求前校验 5 项**：HTTP 方法、Host（限 127.0.0.1:8081）、Realm 名（业务目标限 dsbit-business-api-local）、REST API 路径（限批准的只读子路径或 A-6 的 prod_mgr 用户详情路径）以及请求目标是否属于本次授权操作，任一不符脚本本地拦截不发请求；3) 默认只允许 **GET**；4) **PUT 仅在 A-6 与 A-11 同时获批时**针对 A-6 明确规定的 prod_mgr 属性临时修改和恢复请求开放（基于先 GET 完整对象合并保留其他字段）；5) 其他一切 POST、PUT、PATCH、DELETE 一律拒绝；6) **admin-cli password grant 的换票 POST 是唯一例外**（向 master token 端点换临时 access token），其当前可用性为 **NOT_VERIFIED**，只有后续获批并在实施阶段验证成功后才记已验证；7) 不允许任何其他管理类 POST，包括创建用户、创建 Client、修改 Flow 或 Realm；8) 不允许自动重试白名单外请求（遇白名单拦截或 403/401 直接停该调用）；9) 禁止把高权限 Token 写入任何日志、证据或落盘文件。**A-11 未授权时**：绝不读取管理员凭据（不读取 admin-password.txt、不换 token、不发 Admin REST 管理请求）。 | 未获 A-11、或受限身份不存在/权限不足、或 master password grant 未验证失败（如 401/403）：P0 在线 Admin REST 检查标 **NOT_VERIFIED**（公开 Discovery/JWKS 无凭据 GET 仍可验证），A-6 标 **BLOCKED**；**不得为解决权限不足而临时提升角色或使用未授权的超级用户替代** |

明确不包含在任何 N6-C 默认授权中的事项：修改任何 Admin 业务代码/测试/配置源码、Schema/Migration 变更、git add/commit/push/PR、删除审计日志或清理既有用户、创建新 Realm/Client/Scope/Mapper/用户、修改 MFA Flow 或密码策略、连接生产或公网。

## 6. Secret、MFA、用户和测试数据安全措施

1. Secret 分级读取矩阵（严格区分进程主体与授权编号）：
   - **BFF 进程读取 Client Secret**：归属 A-3。仅将 `client_secret_file` 路径传给 BFF 进程，由 BFF 在 token 交换时内部读取使用；测试客户端不读取。
   - **测试进程读取业务测试用户密码与 TOTP 材料**：归属 A-3（读取 n4-test-user.txt）。只在内存用于 Keycloak 登录表单与本地 TOTP 计算，不打印、不写日志、不落盘、不提交。
   - **独立测试进程读取 Client Secret**：**归属 A-5 独有，A-3 不自动包含！** 仅当 A-5 获批时，独立测试进程才能在内存读取 Client Secret 并只用于本次 C-03b 的 Token Exchange。仅获 A-3 未获 A-5 时严禁测试进程读取 Secret；禁止把 Secret 复制到命令行参数、环境变量转储、临时文件或其他载体绕过授权。
   - **Client Secret 一致性验证方法**：从不做 Secret 明文字符串比对——通过 BFF 正常回调（A-3）或获批的 C-03b（A-5）能否在 Token Endpoint 取得 HTTP 200 与可验签 ID Token 验证；若 Secret 错，Keycloak 返回 401/invalid_client 导致 BFF 回调 401 或 C-03b Token Exchange 401，据此归类为凭据/配置错误。
   - **Keycloak 管理员凭据与 Token（归属 A-11）**：admin-password.txt 只在进程内存读取；临时 access token（无论是受限身份还是标记 HIGH_PRIVILEGE_CREDENTIAL_USE 的 master admin token）只存内存请求头使用，**绝不写入日志、证据或任何文件**，用完即弃。受限身份不存在时不得自行创建用户/角色/权限，权限不足时不得提权或用未授权超级用户。
   - **落盘前强制脱敏断言**：证据 JSON 写盘前检查不含三段式 JWT、不含 access_token/id_token/refresh_token/login_ticket/session_id 原值、不含 TOTP 码或 Cookie 值、不含 Secret 或密码内容；违规则中断写盘。
2. MFA 安全：TOTP 以标准 HMAC-SHA1 本地计算，动态码不写入日志或证据（只记「已提交 OTP」布尔结果与 HTTP 结果）；错 TOTP 取 (真实码+1) mod 10^6 保证不等真值；错密码/错 TOTP 每类最多尝试 1 次防止暴力破解锁定，出现锁定迹象立即停分支报告。
3. Cookie 与 Token 传输：Cookie 按 origin 分离，Keycloak Cookie 只发给 127.0.0.1:8081；Admin Bearer token 只放 Authorization 头；手动跟随 302 严格限定目标为 http://127.0.0.1:8081 或 http://127.0.0.1:8090（C-03b 独立直连按 5.2/A-5 约定从 Location 内存取 code、不请求 8090 回调）。
4. 日志脱敏：优先用外层包装脚本以 uvicorn access_log=False 启动（0 修改业务代码），避免回调 code/state 进访问日志；若用原 run_pilot_admin.py 则 stdout 先落 scratch 临时日志，归档前正则清洗 code= 与 state= 参数后才入证据目录。
5. 测试数据的创建、保留和清理（三方案分开，禁止默认清理）：
   - **创建**：默认零新建 PG 用户、零新建 Keycloak 用户/角色/管理身份、零 DDL、零临时 GRANT。仅应用固有逻辑向既有 audit_events 插入审计行；users 表行数预期全程保持 5 不变（除 C-05 子项 3 获 A-7 授权的临时 active 变更外）。
   - **保留**：**默认永久保留测试产生的 audit_events 审计行，不做删除**（append-only 纪律；如需清理测试审计必须另获 Owner 单独的精确 DELETE 授权，本方案不默认包含）。进程内存 Session 随 Admin 测试进程结束自然消亡，无需清理 PG 会话表。
   - **清理/恢复**：分两类区分记录——① **会话层收尾（内存）**：C-07 B 末尾必须在本场景内逐个登出剩余有效会话并验证 /me 401，使本场景活跃会话归零（属主动测试验证步骤，与进程结束自然消亡不同，严禁以重启进程替代）；② **临时配置/数据恢复**：仅对经 A-6/A-11 或 A-7 单独授权做过的临时变更恢复原值（Keycloak 属性恢复 [SEED-PROD_MGR]、PG active 恢复原值），恢复后只读读回确认并复测 C-01 成功登录；清理绝不触碰 failed_login_count、roles 或密码列。

## 7. 失败处理和回滚策略

### 7.1 失败归因判别矩阵（确保能区分四类原因）

| 失败类别 | 典型现象与判据 | 归因定位步骤 | 处理策略 |
|---|---|---|---|
| 环境/网络故障 | Keycloak 8081 无监听（Discovery 连接失败）、Admin callback 返回 503（UPSTREAM_UNAVAILABLE）或 token 端点连接超时；PG 5432 断连时 callback 401 /me 500 | 先查 8081/5432 netstat 监听与公开 Discovery HTTP 状态，区分是 Keycloak 网络/进程故障还是 Admin 本地端口故障 | 判对应场景 BLOCKED（环境前置未满足）或按授权恢复服务后重试；不改代码绕过 |
| 配置错误与凭据授权边界错误（Secret 值不符、未获授权的 Secret 读取、Redirect URI/Mapper 配置不符） | BFF token 交换 401（Secret 错或 Secret 文件路径不对）、redirect_uri mismatch、BFF 报 acr/claim 不符；注意区分：「代码/配置本身错误」与「测试进程未获 A-5 而被禁止读 Secret」属不同性质 | 先核对是否属授权范围（A-5 未批时测试进程读 Secret 属越权违规而非业务失败）；再只读核对 Keycloak Client/Scope/Mapper 快照与回调 URI | 配置错误判 FAIL 或 BLOCKED 并报告精确差异，禁止自行改 Keycloak 或代码兜底；授权边界违规立即停手并向 Owner 报告，不计为产品缺陷通过 |
| 管理身份权限不足、Token grant 不可用或白名单拦截（A-11） | admin-cli password grant 返回 401/403 或超时（grant 当前可用性 NOT_VERIFIED）、受限管理身份对目标配置返回 403、A-11 脚本 5 项白名单校验本地拒绝（方法/Host/Realm/路径/目标不符）、master admin 高权限 Token 误入日志风险 | 先确认是否已获 A-11（未获 A-11 未读凭据直接标 NOT_VERIFIED）；再核对实际用身份类型（受限身份还是 HIGH_PRIVILEGE_CREDENTIAL_USE）与被拒请求的精确 method/path | 一律记 **NOT_VERIFIED 或 BLOCKED**，绝不执行临时提权、创建新角色/用户或换用未授权超级用户；若是白名单外请求被拦截属脚本预期防护生效；A-6 缺 A-11 同步标 BLOCKED |
| 会话收尾清理失败 vs 并发功能失败（C-07 B） | 并发本体淘汰序列正常（如 [401, 200, 200]），但收尾逐个 logout 后对应 /me 非 401 或本场景有效会话未归零（cleanup_pass=false）；或 C-08 L0/L1/L2 顺序错、增量合并 | 对照 phase_b_concurrency 与 phase_b_cleanup 两个独立对象中的状态码与 active 计数，区分是并发上限逻辑缺陷还是收尾撤销/记录执行问题 | 分开记录各自 FAIL（不互相抵消也不合并），保留脱敏现场证据报告 Owner；禁止重启进程掩盖收尾失败；未获授权时不得清理他人会话 |
| 身份映射错误（PG 用户不存在/停用/锁定/角色不符） | Keycloak 侧密码+TOTP 成功且已回 code，但 Admin 回调返回 401（user_id 查无此人或锁定）或 403（user.active=false）；或 /me 的 roles 与预期不符导致权限测试失败 | 对照 Keycloak 属性 dsbit_admin_user_id 与 PG users.user_id（SELECT 指定列只读）是否相等，核对 active 与 locked_until 布尔值 | 判 FAIL（映射逻辑或数据状态不符）或触发停止条件 BLOCKED；不自动创建用户、不自动修属性 |
| 业务代码错误（安全或状态机缺陷） | 应 401 却 302 发 ticket、state 重放仍成功、票据二次兑换成功、登出后旧 token 仍 200、应 403 却返回业务数据、响应泄露 token | 用最小复现步骤确认与配置/网络无关，核对对应 HTTP 状态与响应体字段 | 立即判 FAIL 并**停止后续 N6-C 测试**，保留脱敏现场证据与精确复现请求序列，报告 Owner 决定后续修复授权；不在 N6-C 中擅自改业务代码 |

### 7.2 回滚与现场恢复策略
- 代码与 Git 回滚：本方案 N6-C 实施**不修改任何业务代码或测试**，无需代码回滚。收尾时用 git rev-parse HEAD 确认仍为 54ed51f3...、git status --short 仍仅有 N6-B 的 2 个文件且其 SHA-256 与验收值完全一致，证明未污染 N6-B 已验收工作区。严禁 git checkout -- . 或 git reset 等任何清理命令。
- PostgreSQL 数据回滚：默认不产生业务表数据变更，无需数据回滚。audit_events 新增审计行默认保留不回滚（遵循审计纪律；若 Owner 另行要求清理，须单独签发精确 DELETE 授权并按测试时间窗限定范围）。C-05 子项 3 临时 active 变更的恢复方式为针对 user_id=SEED-PROD_MGR AND username=prod_mgr 的单行 UPDATE 回原布尔值并只读读回确认；恢复失败立即停手报 BLOCKED，保留现场交 Owner，绝不反复盲改。
- Keycloak 临时变更回滚：C-05 子项 2 结束后立即用内存中预先备份的完整 UserRepresentation attributes 做 PUT 恢复并 GET 读回确认属性等于原值；无论测试成功、失败或超时都在 finally 块中执行恢复尝试（只做 1 次规范恢复尝试，失败即报告不循环重试）。
- 服务回滚：测试结束停止本次临时启动的 Admin 8090 进程（限获授权范围），释放 8090 端口；Keycloak 8081 与 PG 5432 是否保持运行按 Owner 指令（默认 Keycloak 在 N6-C 期间恢复运行后保持运行供 Owner 复核、PG 始终不主动停启除非单独授权）。
## 8. 预期证据目录结构（仅方案规划，本轮未创建该执行目录）

获授权实际执行 N6-C 时，证据统一存放在非 Git 目录 E:/workspace/.scratch/n6c-evidence/（避免污染业务仓库 git status 和审核包），全部脱敏后写入，并在收尾生成文件清单与 SHA256SUMS.txt。目录结构规划如下：

```text
E:/workspace/.scratch/n6c-evidence/
  00_environment_baseline.json        # P0 端口/进程、Discovery 状态、配置只读复核布尔摘要、users 与 audit_events 基线计数、N6-B 文件 SHA 核对
  01_admin_startup_health.json        # Admin 启动参数脱敏摘要（不含 Secret 值）、access_log=False 确认、初始路由 200/403 状态
  C-01_login_flow.json                # 逐跳状态码、Location origin/path、fragment ticket 布尔断言、exchange 200、票据二次消费 401
  C-02_mfa_positive_negative.json     # 密码/OTP 表单序列、错密码 1 次与错 TOTP 1 次的表单拒绝结果与无 code 断言
  C-03_token_verification.json        # BFF 验签通过证据 + 可选独立直连脱敏 claims（iss/aud/azp/acr/exp-iat/验签布尔）
  C-04_identity_mapping.json          # /me 的 user_id/username/roles 与 PG SELECT 对照断言结果
  C-05_denial_cases.json              # 权限不足 403 结果；以及已获授权子项的临时变更与恢复核验记录
  C-06_session_access.json            # 有效/无效 token 访问状态码与角色断言
  C-07_session_revocation_limit.json  # 并发上限淘汰 token 状态序列 [401,200,200] 等、active 会话计数；TTL 真实等待 NOT_TESTED 标注
  C-08_logout_audit.json              # logout 200、logout_url 参数键名无 id_token_hint、旧 token 401、审计增量、Keycloak logout 页面/重定向状态
  C-09_outage_fail_closed.json        # 仅获授权子项的故障与恢复状态码、无 token 泄露断言、恢复后复测结果；未授权子项 BLOCKED 记录
  temp_change_restore_ledger.json     # 临时属性/active 变更前值、测试时间、恢复动作、恢复后只读读回布尔确认
  audit_count_ledger.json             # 各阶段前后 audit_events count 只读基线与增量对照（不导出全表内容）
  admin_service_sanitized.log         # 可选：经 code/state 脱敏检查或 access_log=False 的服务输出摘录
  N6_C_TEST_RESULTS.md                # C-01~C-09 逐项结论（PASS / PASS_WITH_DISCLOSURE / FAIL / BLOCKED / NOT_TESTED）与汇总证据
  SHA256SUMS.txt                      # 上述证据文件字节级 SHA-256 清单
```

## 9. 尚未验证事项（本轮明确不能宣称已通过的项目）
- Keycloak 当前在线运行与重启后配置保持：**BLOCKED（当前 8081 未运行）**；重启后 Client Secret 与文件一致性、Flow 在线完整执行顺序仍待只读 GET 或 N6-C 实测复核（未验证）。
- 真实 OIDC Authorization Code 登录、真实 TOTP MFA、真实密码与真实 Client Secret 换 token：**NOT_TESTED**（N4-D 历史实测是在 InMemoryAdminStore 下做的，不等于本次 Pilot PostgresAdminStore 路径已测）。
- C-03 分层未验证项：C-03a（BFF 正向接受）与 C-03c（state 重放 401）待真实联调；**C-03b 是否执行严格取决于 A-5（独立测试进程读 Client Secret 做 Token Exchange + 内存验签）**：未获 A-5（即使已获 A-3）则 C-03b 为 **NOT_TESTED** 且测试进程不得读 Secret；C-03d 七项 Token 负向拒绝在不改 Keycloak 配置/密钥且 BFF 不接收外部 id_token 下默认 **全部 NOT_TESTED**。
- **Keycloak Admin REST 认证与权限可用性未验证**：admin-cli password grant 在当前实例的可用性为 **NOT_VERIFIED**（本方案准备阶段未使用管理员凭据实测）；是否存在满足 A-11 条件的既有受限管理身份亦未在线核实（不得自行创建）——在获 A-11 授权实施验证前，P0 在线 Admin REST 复核标 **NOT_VERIFIED**，A-6 标 BLOCKED（除非 A-6 与 A-11 双批且身份验证通过）。
- 禁用用户（PG active=false）回调 403、映射不存在用户回调 401：仅有离线单测证据；真实数据路径下未授权临时变更前为 **NOT_TESTED / BLOCKED**。
- 真实时间 Session 900s 空闲 / 3600s 绝对过期：**默认 NOT_TESTED**（不等待真实时长也不改 TTL 配置）。
- 真实 Keycloak / PostgreSQL 服务停止导致的故障映射：**BLOCKED**（未授权停服），离线 401/500/503 测试不冒充真实停服集成证据。
- Keycloak 无 id_token_hint 登出确认页在当前实例上的行为与确认提交：**NOT_TESTED**（G8 在 N4 有历史记录，本轮 N6-C 未做）。
- 真实 GUI 浏览器（Chrome/Edge 人工点击）登录体验：**NOT_TESTED**（本方案默认使用本地 HTTP 协议客户端验证，如需 GUI 浏览器验收须 Owner 单独提出并授权）。
- N6-B 修复在真实 PG 审计写失败下的补偿撤销效果：因不能为了触发 T-3 而故意弄坏 PG 或篡改审计数据，真实环境构造 PG 审计写失败**默认不测试（NOT_TESTED）**（离线 13 项测试已覆盖 T-3 与补偿逻辑，如实披露）。

## 10. 明确声明本轮未执行任何真实集成测试

**声明：本轮仅完成 N6-C 最小执行方案的编制与只读环境预检。本轮没有执行任何真实 OIDC Authorization Code 登录、Callback、Token 交换、TOTP 验证或 Logout 测试；没有执行任何 pytest；没有向 PostgreSQL 执行任何写入（仅执行 BEGIN READ ONLY 事务内 SELECT 与 has_table_privilege 布尔查询并 ROLLBACK）；没有访问 Keycloak Admin REST（Keycloak 当前未运行，且仅请求了公开 Discovery GET 并因未运行而未连通）；没有读取任何 Secret、密码或 TOTP Secret 文件的内容；没有修改任何业务代码、测试、配置、Schema 或 Git 状态；没有创建、启动、停止或重启任何服务进程。**

## 11. 本轮只读准备执行审计记录（对应 Owner 结束条件说明）

1. 实际读取的文件与配置元数据（均只读）：
   - 代码与配置源码（Read/Grep 只读）：admin/src/dsbit_admin/pilot_runtime.py（环境变量解析、build_pilot_admin_settings、build_pilot_admin_app 参数与 seed_test_users 逻辑）、admin/src/dsbit_admin/pilot_db.py（validate_pilot_database_url 规则与测试库名常量）、admin/run_pilot_admin.py（DATABASE_URL 环境变量读取、build_pilot_admin_app 调用与 uvicorn.run host/port/access log 默认设置）、admin/src/dsbit_admin/admin_oidc.py（OidcTokenClient 错误映射代码段）、admin/src/dsbit_admin/service.py 与 permissions.py（list_users 所需 user.manage 权限键及角色矩阵）。
   - 既有交付与证据记录（只读读取元数据/内容）：E:/workspace/.scratch/n6c_plan_preflight_readonly.json（本轮自写的非敏感只读探测结果）与 E:/workspace/.scratch/n6b-evidence/SHA256SUMS.txt（仅取其中记录的 N6-B 两文件哈希做相等性比对）；沿用前序对话已接受的 N6_A1/A2/A3 报告与汇总报告结论（未重读原文，引用内容限于其中已确认的验收状态与配置记录）。
   - 文件元数据（os.stat / Test-Path，**未读内容**）：kc.bat、dsbit-admin-login.secret（仅大小 86 字节与 mtime）、n4-test-user.txt（仅大小 138 字节与 mtime）。
   - 进程与端口元数据：netstat -ano（5432、8081、8090、8092、8000 监听状态）、Get-Process（监听端口对应 PID 的进程名）、Get-CimInstance Win32_Process（java.exe 进程存在性，确认 0 个）。
2. 实际执行的只读命令/操作：
   - PowerShell：netstat -ano 过滤 LISTENING、Get-Process -Id、Get-CimInstance Win32_Process -Filter Name=java.exe、Get-Date。
   - git 只读子命令：git rev-parse HEAD、git rev-parse --abbrev-ref HEAD、git status --short（无任何 checkout/add/commit/reset/clean）。
   - 本地 Python 一次性只读脚本（运行后已自删除）：urllib.request GET 两个公开 .well-known/openid-configuration（无需凭据、非登录请求，均因 8081 未监听报 URLError）及计划在 Discovery 成功后对 127.0.0.1:8081 jwks_uri 的无认证 GET（因 Discovery 失败未实际发出 JWKS 请求）；pathlib.Path 文件哈希计算（仅 admin_oidc.py 与 test_n6b_oidc_failure_paths.py）与 stat 元数据；psycopg 连接 127.0.0.1:5432 dsbit_production_pilot_local（user=dsbit_admin_app，无密码），执行 BEGIN READ ONLY、SET LOCAL statement_timeout、current_database/current_user/inet_server_addr/inet_server_port/transaction_read_only、users 的 count 与 prod_mgr 非敏感状态列 SELECT、user_id 匹配 count、has_schema_privilege / has_table_privilege 布尔查询、audit_events count，最后 ROLLBACK 与关闭连接。
3. 无法完成的检查及原因：
   - Keycloak 8081 在线配置、Discovery、JWKS、Realm/Client/Flow/Mapper/用户在线复核：无法完成（原因：本轮实时检查确认 Keycloak 进程当前未运行，127.0.0.1:8081 无监听；本任务边界禁止启动服务，故未启动），标记 BLOCKED / 沿用 A2 14:22 历史在线快照但注明非当前在线状态。
   - Admin 8090 在线健康/路由检查：无法完成（原因：Admin 8090 当前未运行且本任务禁止启动服务，N6-C NOT_GRANTED），标记 BLOCKED/未执行。
   - C-01～C-09 任何真实集成测试：全部未执行（原因：仅方案准备授权，N6-C NOT_GRANTED）。
4. N6-B 工作区或代码是否发生变化：
   - 未发生任何变化。本轮开头只读核对 HEAD=54ed51f3dfa3d46fb11e2c0a162bd6efdf0ed97b、git status --short 仅 N6-B 那两个已验收文件，且 admin_oidc.py 与 test_n6b_oidc_failure_paths.py 当前 SHA-256 与验收时 SHA256SUMS.txt 中的记录完全一致（matches_accepted_sha256 均为 true）。本计划文件写在业务仓库之外的工作目录 d:/Documents/Trae-CN/temp_20261229_01/，不影响 worktree。
5. 当前 N6-C 状态：仍为 NOT_GRANTED。
6. 下一阶段需要 Owner 作出的具体授权决定（汇总）：
   - 决定 1：是否关闭/如何处置当前 Keycloak 未运行阻塞（选 A-1：Owner 自行启动后告知，或授权 TRAE 按指定原命令启动一次）。
   - 决定 2：是否授予 N6-C 联调总授权及基础范围（A-2 启停本地 Admin 8090、A-3 测试进程内存使用密码/TOTP 材料与 BFF 读取 Client Secret 文件路径、A-4 应用写 audit_events 审计行与测试只读 count 核对、C-01～C-04/C-06～C-08 本地登出部分的基础测试执行）。
   - 决定 3：对可选/敏感子项与凭据使用逐项勾选——**A-3**（仅限 BFF 读 Client Secret + 测试进程读业务密码/TOTP；**不授权独立测试进程读 Client Secret**）；**A-5**（C-03b 独立测试进程读 Client Secret 做唯一一次 PKCE Token Exchange + 内存验签两个动作；未批则 C-03b=NOT_TESTED，且严禁命令行/环境变量/临时文件绕过）；**A-11**（Keycloak Admin REST 身份：优先用既有受限管理身份且不得自行创建用户/角色/提权；若只能用 master admin 必须同意标记 HIGH_PRIVILEGE_CREDENTIAL_USE，承认 Token 实际权限高于白名单约束、仅执行层白名单限制、临时 token 不落盘；知悉 admin-cli password grant 当前为 NOT_VERIFIED，实施阶段验证，失败则 P0 Admin REST 记 NOT_VERIFIED；A-6 必须 A-6 与 A-11 同时获批才执行）、A-6、A-7、A-8、A-9、A-10。C-03d 七项负向默认 NOT_TESTED，如需实测须另发专门授权。
   - 决定 4：是否要求补充 GUI 浏览器验收（默认不含）或 Session 真实 TTL 等待测试（默认标 NOT_TESTED 含披露）。

---

本方案完成，停在方案准备阶段等待 Owner 复核。不自行进入 N6-C 实施。
