# N6-C 最小执行方案（仅方案准备，N6-C 仍 NOT_GRANTED）

| 项目 | 内容 |
|---|---|
| 所属工作令 | WO-DSBIT-ADMIN-OAUTH-N6-LOCAL-INTEGRATION-01 |
| 计划文件名 | N6_C_MINIMAL_EXECUTION_PLAN.md |
| 编制依据指令 | Owner N6-C 最小执行方案准备指令（只读 / NOT_GRANTED） |
| 上游状态 | N6-A 为 CLOSED_WITH_DISCLOSURE；N6-B 为 OWNER_ACCEPTED_WITH_DISCLOSURE（两处已验收修改继续保持未提交原状）；N6-C 为 NOT_GRANTED |
| 编制时间 | 2027-01-01 17:31–17:40（Asia/Shanghai） |
| 本轮声明 | 本文件仅为方案准备。**本轮未执行任何真实集成测试、真实 OIDC 登录/Callback/MFA/Logout，未启停任何服务，未做数据库写入，未改代码或 Git** |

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
| C-03 | ID Token 签名、Issuer、Audience、有效期验证 | BLOCKED（同上） | BFF 换 token 不写 PG 用户；测试直连换 token 仅在内存验签 |
| C-04 | dsbit_admin_user_id 映射现有 Admin user_id | BLOCKED（同上；只读前提已证相等） | 只读 get_user；成功登录写审计行 |
| C-05 | 禁用用户、映射不存在、权限不足拒绝 | 部分可零改数据测（权限不足）；禁用/映射不存在默认 BLOCKED（需单独授权临时变更） | 权限不足零改数据；后两项需单独授权临时改属性/active 并立即恢复 |
| C-06 | Admin Session 创建、访问及有效性 | BLOCKED（依赖 C-01 成功登录） | 会话在进程内存（不写 PG 会话表）；每次请求只读查 users |
| C-07 | Session 过期、撤销及并发限制 | 撤销与并发限制可测（依赖登录）；真实 TTL 等待过期默认 NOT_TESTED | 超并发/登出产生新审计行；不改库 Schema |
| C-08 | Logout 与审计行为 | BLOCKED（依赖登录；登出确认页需额外确认） | 写 LOGOUT 审计行；本地会话立即撤销 |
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

### C-03：ID Token 签名、Issuer、Audience、有效期验证

| 字段 | 内容 |
|---|---|
| 前置条件 | C-01 环境就绪；本地 JWKS 端点可从 127.0.0.1:8081 公开访问（无需凭据）。理解架构事实：按 G4 BFF 设计，Admin 不把 IdP Token 返回浏览器，因此纯 BFF 流程测试客户端拿不到 ID Token 原文；C-03 采用 BFF 端到端验证 + 经授权的独立直连取样双通道。 |
| 操作步骤 | A. BFF 通道（主证据）：完成 C-01 完整回调，证明 BFF 内部 KeycloakIdTokenVerifier 对真实签发 ID Token 验签、iss、aud、azp、exp-iat<=300、acr in (2,) 与 nonce 校验全部通过（任何一项失败 BFF 即拒绝回调）。B. 负向探针（只做 1 次，无副作用）：伪造一个签名错误但其他结构合法的 code 不可行（code 由 Keycloak 签发不可伪造 claims），改为利用 state/nonce 重放或篡改：将 C-01 已用过的 state 再次请求 callback（已覆盖），或用另一笔 start 生成的 state 搭配其他回调不匹配的 state/code 组合请求 callback（code 与 PKCE verifier 不匹配）。C. 独立直连取样（可选，需单独授权）：测试脚本自身生成一套独立 PKCE S256 verifier/challenge 与 state/nonce 向 Keycloak authorize（复用同一 Client、redirect_uri 与 TOTP 登录）取得独立 code 后，POST token 端点换取 tokens；在测试进程**内存中**用公开 JWKS 验签 RS256 并解析 claims，只提取非敏感断言字段（iss、aud、azp、acr、dsbit_admin_user_id、exp-iat）写入证据，token 原文立即丢弃绝不落盘。 |
| 预期 HTTP 状态和业务结果 | A：BFF 回调 HTTP 302 成功（证明 BFF 严格校验真实签名与声明通过）。B：state 重放或 code/state 不匹配回调返回 HTTP 401（无 ticket、无会话）。C（独立直连通道，若授权执行）：RS256 本地 JWKS 验签通过；iss == http://127.0.0.1:8081/realms/dsbit-business-api-local；azp == dsbit-admin-login；aud 包含 dsbit-admin-login；exp - iat <= 300；acr == 2；dsbit_admin_user_id == SEED-PROD_MGR。 |
| 需要读取或写入的数据 | 读取：公开 JWKS（无凭据）；独立直连时 BFF 测试脚本在内存中读取 client_secret_file 用于向 token 端点认证（严禁脚本打印或落盘 secret 与返回的 access_token/refresh_token/id_token）。写入：独立直连本身不写 PG（Admin 完全不参与）；BFF 通道按正常流程写审计。 |
| 需要的服务及配置 | 本地 Keycloak 8081（/protocol/openid-connect/certs、/auth、/token）；Admin BFF 8090（BFF 通道）。 |
| 测试证据 | BFF 回调 302/401 状态记录；独立直连的脱敏断言结果 JSON（仅含上述非敏感 claim 字段值、签名验签布尔结果、key 数量、exp-iat 数值；不含 header 中无关扩展，绝不包含 raw token 字符串），写盘前跑正则与 token 子串断言确认无任何 JWT 格式字符串（形如 xxx.yyy.zzz 的超长三段串）存在。 |
| 失败判据 | BFF 对真实合法流程未能验签通过（FAIL）；state 重放返回非 401（FAIL）；独立直连验签失败或 iss/aud/azp/acr/exp-iat 任一不符即 FAIL；证据文件中发现原始 token/JWT 字符串立即停止并清除该证据（记 FAIL 或安全阻断）。 |
| 是否需要额外 Owner 授权 | 需要：BFF 通道同 C-01；独立直连取样通道属额外授权项（需 Owner 明确允许测试脚本直接用 Client Secret 路径做 token 端点交换并在内存验签）。若 Owner 不授权 C-03 独立直连取样，则仅报告 BFF 端到端验证结论（签名/声明失败拦截的细项标为部分 NOT_TESTED）。 |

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

### C-07：Session 过期、撤销及并发限制

| 字段 | 内容 |
|---|---|
| 前置条件 | C-01/C-06 环境正常；当前 prod_mgr 活跃会话基线可通过每次新登录观察（max_concurrent_sessions 默认值=2，执行前只读确认 settings.max_concurrent_sessions 实际值并写入证据）。 |
| 操作步骤 | A. 撤销子项：用 C-01 取得的有效 token 调 POST /api/auth/logout（本地模式在真实模式也会本地撤销；为避免重复触发 C-08 Keycloak 跳转，本子项只验证本地撤销语义后再调 C-08）——直接断言登出响应后原 token 再访问 /api/auth/me 变 401。B. 并发限制子项：在持有现有会话基础上，再连续发起多次完整 C-01 登录（每次因 loa-max-age=0 都需重新输入密码与 TOTP；TOTP 若落在同一 30 秒时间步导致验证码未变化则等到下一秒再生成，避免连续重发相同动态码），例如总计凑满 max_concurrent_sessions+1 次（默认 3 次）有效会话；随后用第 1 次登录所得 token 访问 /api/auth/me（预期被淘汰 401），用最后两次 token 访问 /api/auth/me（预期 200）。C. 真实 TTL 过期子项：900 秒空闲 TTL 与 3600 秒绝对 TTL 的真实等待默认**不执行**（不改任何配置 TTL、不改代码、不虚报），标 **NOT_TESTED**，仅引用既有单测（N5/w2 与 N6-B）作旁证。 |
| 预期 HTTP 状态和业务结果 | A/B：超出并发上限后最早的会话被撤销（revoke_reason=superseded_by_new_session），其 token 访问 /api/auth/me 返回 **HTTP 401**；保留窗口内的最新 max_concurrent_sessions 个 token 访问 /api/auth/me 返回 **200**；GET /api/auth/sessions（携有效 token）返回列表中 active=true 的数量不超过上限（默认 2）。C：真实时间等待过期为 **NOT_TESTED**，不写 PASS。 |
| 需要读取或写入的数据 | 读取：多次登录的会话 token（仅内存）、/api/auth/me 与 /api/auth/sessions 响应。写入：每次完整登录在 PG audit_events 产生 LOGIN SUCCESS 审计行（每次登录各 1 行）；会话仍只在进程内存，不写 PG 会话表。 |
| 需要的服务及配置 | 本地 Keycloak 8081（密码+TOTP 登录，loa-max-age=0 强制重认证）；本地 Admin 8090（SessionManager 并发上限与撤销）；PG audit_events 审计写入。 |
| 测试证据 | 并发测试登录次数、各 token 请求 /me 的状态码序列（例如 [401, 200, 200]）、/api/auth/sessions 中 active=true 计数、TTL 真实等待标记 NOT_TESTED。token 值一律不写入证据。 |
| 失败判据 | 超出并发上限后第 1 个旧 token 仍能访问 200 → FAIL；最新会话被误撤 → FAIL；为通过测试擅自修改 TTL 配置或用 sleep 缩短假时钟冒充真实过期 → 违规判 FAIL/不予采信。 |
| 是否需要额外 Owner 授权 | 并发与撤销子项需要：同 C-01 基础授权（多次密码+TOTP 登录）与 audit_events 审计写入授权；无需修改配置授权。C 项真实 TTL 如需实测必须另获 Owner 对长时间等待或测试配置的明确指示（本方案默认不建议，直接标 NOT_TESTED 交付披露）。 |

### C-08：Logout 与审计行为

| 字段 | 内容 |
|---|---|
| 前置条件 | 已用 C-01 建立有效会话并持有 Admin Bearer token 与同一 loopback 会话中的 Keycloak SSO Cookie；已知 G8 设计不存 id_token_hint。 |
| 操作步骤 | 1) 记录执行前 PG audit_events 行数基线（只读 count）及最近记录非敏感 outcome 字段；2) 携 Admin token POST http://127.0.0.1:8090/api/auth/logout；3) 检查响应 JSON 的 logged_out 与 logout_url 结构（确认 host 为 127.0.0.1:8081、path 为 logout 端点、query 含 client_id 与 post_logout_redirect_uri 且**无 id_token_hint**，不记录完整 URL query 中无关敏感串）；4) 携同一 token 再调 GET /api/auth/me；5) 只读查 audit_events 行数增量与本次 LOGOUT 记录存在性；6) 用带 Keycloak SSO Cookie 的 loopback 客户端 GET logout_url（手动跟随限 loopback 的 302），记录 Keycloak 返回状态与页面类型；若返回确认登出页（N4-D 历史实测为 HTTP 200 确认页），仅在 Owner 明确授权执行登出确认 POST 时才提交确认表单并跟随重定向至 post_logout_redirect_uri，否则停在确认页并如实标注 SSO 全局登出未完成。 |
| 预期 HTTP 状态和业务结果 | POST /api/auth/logout 返回 **HTTP 200**，body logged_out=true，logout_url 非空且无 id_token_hint；原 Admin token 再访问 /api/auth/me 返回 **401**（本地会话立即失效）；audit_events 行数净增（含 1 条 outcome=LOGOUT 记录）。Keycloak logout_url：按 N4-D 预期返回 HTTP 200 确认登出页（确认页本身非错误）；若授权提交确认则最终 302 回 http://127.0.0.1:8090/ 且 Keycloak SSO Cookie 被清除（仅记 Cookie 名存在性布尔值）。若 Keycloak 因缺 id_token_hint 拒绝登出（4xx）→ 按 G8 记录实际状态并报告为失败披露，不擅自改代码存 id_token_hint。 |
| 需要读取或写入的数据 | 读取：logout 响应 JSON、/me 响应、audit_events 的 count 与最新行非敏感 outcome/reason 列（通过只读 SELECT outcome, reason FROM dsbit_admin.audit_events ORDER BY ... 限定最新几行非敏感列或 count 过滤 object_id=session_id，不导出其他用户审计详情）。写入：1 条 LOGOUT 审计行（PostgresAuditSink 插入）；Keycloak 端清其自身 SSO 会话与 Cookie（不写 PG）。 |
| 需要的服务及配置 | 本地 Admin 8090；本地 PostgreSQL 5432（audit_events INSERT 与只读核对 SELECT）；本地 Keycloak 8081（end_session 端点）。 |
| 测试证据 | logout 状态码 200、logged_out 布尔值、logout_url 参数键名列表（仅键名不含值）、二次 /me 401 状态、audit 行数增量及 outcome=LOGOUT 计数匹配布尔值、Keycloak logout 响应 HTTP 状态码与落地 path、SSO Cookie 清除布尔值。 |
| 失败判据 | logout 后旧 Admin token 仍能访问 /api/auth/me 200 → FAIL（严重安全失败）；未写 LOGOUT 审计且审计在正常工作 → FAIL；logout 响应包含 id_token_hint 或 IdP Token → FAIL。Keycloak 拒绝无 hint 登出属预期外阻断，判 FAIL（或 PASS_WITH_DISCLOSURE 部分项，按 G8 规则如实上报不粉饰）。 |
| 是否需要额外 Owner 授权 | 需要：基础联调与 audit_events 审计写入授权、只读审计计数查询授权；**执行 Keycloak 确认登出页 POST 表单提交需 Owner 在 N6-C 授权中明确包含**（若不允许，Keycloak 确认提交部分标 NOT_TESTED，仅交付本地登出 PASS）。 |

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
| P0 环境阻塞解除与只读复核 | 确认 Keycloak 8081 已由获授权方式恢复运行（当前 17:31 未运行）；确认公开 Discovery 200；用只读 Admin REST GET 复核 Client、Redirect URI、Scope/Mapper、Flow、prod_mgr 属性；确认 PG 5432 正常；只读 SELECT 核对 prod_mgr 映射属性与 PG user_id 一致；记录 audit_events 行数基线与 users 行数基线；核对 N6-B 两文件 SHA-256 与验收值一致 | Discovery 200、只读配置与映射核对全部 PASS。若映射不一致触发停止条件立即停止 |
| P1 启动本地 Admin 8090 并做无登录预检 | 用外层包装脚本（PYTHONPATH 指向含 N6-B 的 worktree、access_log=False、上节 2.3 环境变量）在 127.0.0.1:8090 启动 build_pilot_admin_app；无凭据 GET /api/health 200、GET /api/auth/local/test-users 403、GET /api/auth/oidc/login-url 403 | 真实模式启动成功（pilot_auth_mode=REAL_OIDC_PKCE_MFA）且模拟路由全 403，否则 FAIL/BLOCKED |
| P2 主正向链路 | 依次执行 C-01 → C-04（共用一次成功登录证据核对映射）→ C-06（有效/无效 token 访问）→ C-03 A 通道（BFF 验签端到端证据，独立直连取样若获授权也在此做） | 正向链路全部 PASS；若失败先按第 7 节归因并停止，不带病跑后续负向测试 |
| P3 不依赖故障停服的 MFA、会话与权限 | C-02（含错密码/错 TOTP 各 1 次）→ C-07 A/B（撤销与并发）→ C-05 子项 1（R2 访问 /api/users 403）→ C-08（Logout 本地与 Keycloak 行为） | 核心安全与权限断言 PASS；C-05 子项 2/3 需单独授权的临时变更放在最后并在授权下做完即恢复、复测 C-01 |
| P4 授权依赖型负向与故障恢复 | C-05 子项 2（Keycloak 属性临时改/恢复，若授权）→ C-05 子项 3（PG active 临时改/恢复，若授权）→ C-09 A（Keycloak 停启，若授权）→ C-09 B（PG 停启，仅若单独明确授权，默认不做）→ 收尾健康核对 | 每步恢复后必须复测 C-01 正常登录通过；未授权的项直接记 NOT_TESTED / BLOCKED 跳过 |
| P5 收尾与证据封存 | 停止临时 8090 Admin 进程（在获授权的停止范围内），Keycloak 8081 默认保持运行（如 Owner 指定关停需明确指示）；核对 users 行数、prod_mgr active 与 Keycloak 属性均已恢复基线值、audit_events 仅增加测试期间预期审计行、N6-B 工作区两文件 SHA 未变且未 commit | 全部收尾核对通过后输出脱敏证据与汇总报告，交 Owner 复核 |

依赖说明：C-01 是 C-04/C-06/C-07/C-08 的前置；C-02 错密码/错 TOTP 子项只验证 Keycloak 端拒绝（不依赖 C-01 票据），但放在 C-01 之后做可避免一开始因环境问题误判。C-05 子项 2 若临时改了 Keycloak 属性，必须先恢复属性再测子项 3，防止两类错误叠加无法区分身份映射与禁用原因。

## 5. 需要 Owner 单独授权的操作清单

以下操作均**不在本方案准备指令授权内**，必须在 Owner 后续 N6-C 授权中逐项明确勾选/批准；未获批准的项目一律不执行并按对应状态标注 BLOCKED 或 NOT_TESTED：

| 授权编号 | 待授权操作 | 涉及对象与范围限定 | 未获授权时的处理 |
|---|---|---|---|
| A-1 | 恢复运行本地 Keycloak 服务 | 当前 Keycloak 8081 未运行（BLOCKED）。授权 Owner 手动启动或授权 TRAE 按既有命令 kc.bat start-dev --http-host=127.0.0.1 --http-port=8081 --db=dev-file 启动一次（失败不自行换方式重试）。不改 Keycloak 配置 | 维持 BLOCKED，不启动任何 Keycloak 进程 |
| A-2 | 启动与收尾停止本地 Admin 8090 服务 | 仅允许在 127.0.0.1:8090 用 N6-B 所在 worktree 源码运行 build_pilot_admin_app（local_test_auth_enabled=false），并允许在测试收尾时停止该测试进程 | 维持 BLOCKED，不启动 Admin 8090 |
| A-3 | 凭据与 Secret 材料受限读取使用（禁输出） | 允许 BFF 进程内部读取 dsbit-admin-login.secret（仅传路径）；允许测试进程在内存读取 n4-test-user.txt 中的测试密码与 totp_secret 用于表单密码与 TOTP 计算；全程禁止打印、落盘、复制到报告或提交 Git | 无法做真实密码/TOTP 登录 → C-01/C-02 等真实登录项全部 BLOCKED |
| A-4 | PG audit_events 正常业务审计写入 + 只读计数核对 | 允许应用在登录成功/失败/登出时向既有表 dsbit_admin.audit_events 正常 INSERT 审计行（应用固有行为），并允许测试脚本只读 SELECT count 与非敏感 outcome/reason 核对增量；**不含**修改 users 数据、不含 DDL、不含删除审计行 | 若完全禁止 audit_events 新增行，正常登录审计写失败会导致回调 401 且触发 T-3 路径，真实登录正向链路将无法通过 → 判环境/授权冲突 BLOCKED，不可强行要求正向 PASS |
| A-5 | 独立直连 token 交换与内存验签（C-03 可选项） | 允许测试脚本以独立 PKCE verifier 直接调 Keycloak token 端点换 tokens 并在内存验签（内存中使用 client_secret_file 或仅在 BFF 通道验证）；token 原文绝不落盘 | 未授权则只交付 BFF 端到端验签证据，ID Token 细项独立解码断言标部分 NOT_TESTED |
| A-6 | C-05 子项 2：临时修改并恢复 Keycloak prod_mgr 的 dsbit_admin_user_id 属性 | 仅临时改为 NONEXISTENT_UID_N6C_01 测一次未映射 401，立即恢复原值并读回 + 复测登录；不做其他用户/Client/Flow/MFA 变更 | 未授权则不执行，该子项标 NOT_TESTED |
| A-7 | C-05 子项 3：临时 UPDATE 并恢复 PG prod_mgr.active | 允许指定有权限的既有本地角色（不得临时 GRANT）执行恰好 2 次单行 UPDATE（active=false 后 active=true）并读回确认；不修改 failed_login_count 或密码 | 未授权（或无权限角色）则不执行，标 BLOCKED/NOT_TESTED，禁止擅自借超级用户改库 |
| A-8 | C-08 的 Keycloak 确认登出页表单提交 | 允许携带 SSO Cookie 向 Keycloak logout 确认页提交确认表单 POST（完成清 SSO Cookie 并 302） | 未授权则只测到 logout_url 返回的页面状态与本地登出，Keycloak 全局 SSO Cookie 清除部分标 NOT_TESTED |
| A-9 | C-09 A：停止并重新启动一次本地 Keycloak | 为测试回调 503 与恢复能力，授权停止当前 Keycloak 一次并在测试后立即启动一次等待就绪 | 未授权则 C-09 子项 A 标 BLOCKED（仅保留离线 503 证据旁证） |
| A-10 | C-09 B：停止并恢复本地 PostgreSQL 服务（默认不建议） | 需 Owner 单独明确授权停/起共享 postgres 服务并指定方式；本方案默认不推荐 | 未授权则子项 B 标 BLOCKED，不触碰 PG 进程 |

明确不包含在任何 N6-C 默认授权中的事项：修改任何 Admin 业务代码/测试/配置源码、Schema/Migration 变更、git add/commit/push/PR、删除审计日志或清理既有用户、创建新 Realm/Client/Scope/Mapper/用户、修改 MFA Flow 或密码策略、连接生产或公网。

## 6. Secret、MFA、用户和测试数据安全措施

1. Secret 安全验证方法与零落盘规则：
   - 本轮准备阶段**未读取任何 Secret 文件内容**（dsbit-admin-login.secret 仅查了文件大小 86 字节与修改时间）。后续 N6-C 执行阶段也只允许 BFF 进程（以及若获 A-5 授权的独立直连测试进程）在内存中读取 Client Secret 用于 token 端点 Basic Auth，测试脚本严禁把 Secret 值读出打印、复制、写日志或写入证据 JSON。
   - **Client Secret 一致性的安全验证**：不做 Secret 明文字符串比对，而是通过 BFF 正常回调能否在 token 端点拿到 HTTP 200 与可验签 ID Token 来验证——若 Secret 不一致，Keycloak token 端点返回 401/invalid_client，OidcTokenClient 抛 UnauthenticatedError（401），BFF 回调返回 HTTP 401 且不建会话，直接归类为「凭据/配置错误」。
   - 证据落盘前执行强制脱敏断言：检查 JSON 文本中不包含任何形如三段式 JWT 的长字符串、不包含 access_token / id_token / refresh_token 原始值、不包含 login_ticket 原值、不包含 session_id 完整原值、不包含 TOTP 动态码和 Cookie 值。违规即中断写盘。
2. MFA 与密码材料安全：测试密码和 totp_secret 仅在测试脚本进程内存中读取；TOTP 计算使用标准 HMAC-SHA1（counter=int(time.time())//30、6 位），计算出的 6 位 TOTP 值**不写入任何日志或证据文件**（证据只记「OTP 提交已执行」布尔值与 HTTP 结果）。错误 TOTP 使用 (真实码+1) mod 10^6 保证不等于当前真实码。错密码与错 TOTP 每类最多尝试 1 次，避免触发 Keycloak 账号暴力破解锁定；一旦出现锁定迹象立即停止该分支并报告。
3. Cookie 与 Token 传输：按 origin 分开维护 Cookie 字典，仅向 127.0.0.1:8081 发送 Keycloak Cookie；Admin Bearer token 仅放 HTTP Authorization 头，不写 Cookie；手工跟随 302 时校验目标 origin 严格属于 http://127.0.0.1:8081 或 http://127.0.0.1:8090（或本机 fragment 回调），不跟随到任何外网或非 127.0.0.1 地址。
4. 日志脱敏：推荐外层包装脚本启动 uvicorn 并设置 access_log=False，杜绝 /api/auth/oidc/callback?code=...&state=... 出现在访问日志中；若改用原 run_pilot_admin.py，必须将标准输出重定向到 scratch 临时文件并在归档前用正则清洗 code= 与 state= 查询参数，清洗后的日志才进入证据目录。
5. 测试数据的创建、保留和清理（三方案分开，禁止默认清理）：
   - 创建：默认**零新建** PG 用户、零新建 Keycloak 用户、零 DDL。PG 侧仅由应用正常逻辑向 audit_events 插入审计行（属既有业务日志表），users 表行数预期全程保持 5 不变（除 C-05 获授权临时 UPDATE 外 users 数据不变）。
   - 保留：**默认永久保留测试期间产生的 audit_events 审计行，不做删除**（审计日志按 append-only 纪律保留；如需清除测试审计行必须另获 Owner 单独的 DELETE 授权，本方案不默认包含也不建议删除）。会话记录只存在 Admin 进程内存中，进程停止即自然消亡，无需清理 PG 会话数据。
   - 清理/恢复：仅指对**经单独授权做过的临时变更**恢复原值（Keycloak dsbit_admin_user_id 恢复为 [SEED-PROD_MGR]；PG active 恢复为原值 true），恢复后必须做只读读回断言，并复测一次正常 C-01 登录确认恢复；这不是删除数据，而是把临时状态还原。清理核对绝不触碰 failed_login_count、roles 或密码列。
## 7. 失败处理和回滚策略

### 7.1 失败归因判别矩阵（确保能区分四类原因）

| 失败类别 | 典型现象与判据 | 归因定位步骤 | 处理策略 |
|---|---|---|---|
| 环境/网络故障 | Keycloak 8081 无监听（Discovery 连接失败）、Admin callback 返回 503（UPSTREAM_UNAVAILABLE）或 token 端点连接超时；PG 5432 断连时 callback 401 /me 500 | 先查 8081/5432 netstat 监听与公开 Discovery HTTP 状态，区分是 Keycloak 网络/进程故障还是 Admin 本地端口故障 | 判对应场景 BLOCKED（环境前置未满足）或按授权恢复服务后重试；不改代码绕过 |
| 配置错误（含 Secret 不一致、Redirect URI 不匹配、Mapper/Scope 缺失） | token 端点返回 401（OidcTokenClient → Admin callback 401 UNAUTHENTICATED）、redirect_uri mismatch 错误页、ID Token 缺 dsbit_admin_user_id 或 acr 非 2 导致回调 401 | 对照 A2 只读 GET 配置快照核对：token 端点 401 且确认 Client Secret 路径有效 → 怀疑 Secret；Keycloak 授权页报 Invalid parameter: redirect_uri → 回调 URI 不一致；BFF 验签报 acr/claim 缺失 → 查 mapper 是否在默认 scope | 判 FAIL（或授权缺失时 BLOCKED），列出精确配置差异交 Owner，**禁止自行改 Keycloak 配置或换代码兜底** |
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
- ID Token 细项（签名、iss、aud、azp、exp-iat、acr）在真实 BFF 回调链路中的证据已设计，但独立 token 原文解码验签是否执行取决于 A-5 授权：**NOT_TESTED**。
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
   - 决定 3：对可选/敏感子项逐项勾选：A-5（C-03 独立直连 token 验签）、A-6（C-05 临时改/恢复 Keycloak dsbit_admin_user_id）、A-7（C-05 临时改/恢复 PG active 及指定有权限角色）、A-8（C-08 Keycloak 确认登出 POST）、A-9（C-09 停启一次 Keycloak 测 503）、A-10（C-09 停启本地 PG，默认不建议）。未勾选项将在 N6-C 报告中按 NOT_TESTED / BLOCKED 如实交付，不视为未通过失败。
   - 决定 4：是否要求补充 GUI 浏览器验收（默认不含）或 Session 真实 TTL 等待测试（默认标 NOT_TESTED 含披露）。

---

本方案完成，停在方案准备阶段等待 Owner 复核。不自行进入 N6-C 实施。
