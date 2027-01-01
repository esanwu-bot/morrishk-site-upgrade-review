# N6-A 只读预检统一汇总报告

| 项目 | 内容 |
|---|---|
| 报告文件名 | N6_READONLY_PREFLIGHT_REPORT.md |
| 所属工作令 | WO-DSBIT-ADMIN-OAUTH-N6-LOCAL-INTEGRATION-01（v1.1 修订版）N6-A 汇总 |
| 编制指令 | WO-DSBIT-ADMIN-OAUTH-N6-READONLY-PREFLIGHT-REPORT-01 |
| 授权级别 | GRANTED — REPORT-ONLY |
| 编制日期 | 2027-01-01（Asia/Shanghai） |
| 编制方式 | 仅读取 A1、A2、A3 三份既有报告进行文本整理与交叉核对；未做任何在线探测、SQL、HTTP、测试或系统变更 |
| 性质声明 | 本报告是汇总与关闭建议材料，不是 Owner 的关闭决定，也不授予 N6-B 或 N6-C 实施权限 |
| 业务基线分支 | feat/wo-dsbit-readiness-01-n5-runtime-config |
| 业务基线 Commit SHA | 54ed51f3dfa3d46fb11e2c0a162bd6efdf0ed97b（引自 A1 报告原文，本任务未执行 Git 命令） |

---

## 1. 执行摘要

| 阶段 | 已执行范围 | 技术检查结论 | A3/A2 原始证据时间 | Owner 接受状态 |
|---|---|---|---|---|
| N6-A1 | 代码、OIDC 实现、Session 语义、测试与回归禁改边界静态只读检查 | PASS_WITH_DISCLOSURE | 2027-01-01 日间（基线 HEAD 为 54ed51f3dfa3d46fb11e2c0a162bd6efdf0ed97b；未重跑 pytest） | Owner 在后续指令记录表中标记为已完成并注明 PASS_WITH_DISCLOSURE；未单独以 OWNER_ACCEPTED_WITH_DISCLOSURE 字样签发逐字验收句 |
| N6-A2 | 本地 Keycloak 在线只读核验（Admin REST 仅 GET；临时 Token 仅内存） | 最新在线补核结论 PASS_WITH_DISCLOSURE；历史初检结论为 BLOCKED | 初检约 13:50–13:55 服务未运行；Owner 14:19:00 手动启动；在线补核 14:22–14:25 完成 | 最新在线修订定稿已被 Owner 正式接受为 OWNER_ACCEPTED_WITH_DISCLOSURE |
| N6-A3 | 本地 PostgreSQL 用户映射只读事务查询（BEGIN READ ONLY，最后 ROLLBACK） | PASS_WITH_DISCLOSURE | 2027-01-01T14:07:03+08:00（当时 Keycloak 未在线） | 已被 Owner 正式接受为 OWNER_ACCEPTED_WITH_DISCLOSURE |
| N6-A 整体 | A1 + A2 + A3 只读预检 | 只读证据已形成，仍有披露和未验证事项（见第 5、6 节） | 跨阶段证据（见第 4 节时间边界分析） | 尚未由 Owner 宣布关闭，本报告仅提出关闭建议 |

## 2. 逐项证据摘要

### 2.1 N6-A1（代码与 Session 只读检查）

- 原报告文件：N6_A1_CODE_SESSION_REVIEW.md（本汇总未改写该文件）。
- 检查范围：N4/N5 OIDC 实现与调用链、Pilot 入口与 PostgresAdminStore 适配、Callback / Ticket 兑换 / 身份映射 / Token 验证、Logout、SessionManager 创建与 TTL/续期/失效、自动化测试与回归禁改边界、缺口与最小建议。
- 主要结果：OIDC 主链路（N4）与运行时开关（N5）已完整实现，无需重写；Pilot 入口对 users 表仅做 get_user 读取、不写 save_user、不改角色，seed_test_users=False 在真实模式下关闭启动种子；Token 验证（RS256、kid、iss、aud、azp、nonce、时间 TTL<=300s、acr 仅接受 2）及 G9 双向门控、state/ticket 一次性消费均有代码实现与既有测试覆盖。
- Session 语义：Session 存于进程内存字典而非 PG；绝对 TTL 3600 秒，空闲 TTL 900 秒且每次有效请求滑动续期 last_seen_at，绝对上限不延长，无独立续期接口；并发上限 2（超出挤掉最旧）；停用账号下次请求触发全量会话撤销；临时 locked_until 只挡新登录、不撤销已有会话。
- 测试证据来源边界：A1 未运行 pytest（避免生成缓存写入），所引 317 passed / 13 skipped / 0 failed 来自 N5 提交后日志 pytest_admin_n5_r2_committed.log，属历史执行证据。
- 禁改回归限制：test_wo03_s1_regression_boundary.py 比较基准 a97fda181a38a502976a3ec544e56c78bbaff1d2（连同未跟踪文件）并禁止修改 auth.py、oidc.py、src/icpdf/api/**、任何路径含 morrishk 的文件、0002/0003 迁移 SQL。admin_oidc.py、app.py、pilot_runtime.py、tests/ 不在禁改清单内。
- 披露与未决项：会话模型在内存（P-1，需 Owner 确认接受）；PG 异常时返回码为回调 401、请求态 500 而非 503（P-3，均 fail-closed）；T-1 至 T-8 共 8 项测试空白；T-3 孤儿会话占槽风险（见第 6 节详评）；登出存在先撤销本地会话再写审计、PG 审计失败时不返回 logout_url 的行为。

### 2.2 N6-A2（Keycloak 只读核验，按时间顺序保留各时点原始结论）

- 采用版本：已含 Owner 要求的四项证据精度修正的在线补核定稿（N6_A2_KEYCLOAK_REVIEW.md）。
- 时间顺序与证据链（各时点结论互不混同）：

| 顺序 | 时间（2027-01-01） | 事实与来源 | 该时点原始结论 |
|---|---|---|---|
| 初检（此前 BLOCKED 时点） | 约 13:50–13:55 | 8081 无监听、无 Keycloak Java 进程；当时授权禁止启动服务，未拉起 Keycloak | BLOCKED（在线项 NOT_VERIFIED） |
| 单次启动尝试 | 初检后、14:19 前 | Owner 授予单次启动一次授权后，TRAE 以 Python Popen 加 DETACHED_PROCESS 执行原命令，120 秒无 HTTP 200、日志 0 字节、无残留进程，H2 主文件 mtime 未变；TRAE 按规则未重试。具体内部失败根因未被二次试验证实，报告中已明确标为未证假设 | 单次启动失败（仅属该时点） |
| Owner 手动启动 | 14:19:00 | Owner 在本机手动启动 Keycloak，Java PID 12032，8081 LISTENING，版本 26.8.4 | 进入在线运行 |
| 只读复核与在线补核 | 14:22:17 及 14:22–14:25 | Discovery 200，issuer 为 http://127.0.0.1:8081/realms/dsbit-business-api-local；Admin REST 仅 GET（另有一次内存 token 获取）；脱敏证据文件 E:/workspace/.scratch/n6-a2-live-get-evidence.json | 最新在线结论 PASS_WITH_DISCLOSURE |

- 在线配置读回要点：
  - Realm：实际仅存在 master 与 dsbit-business-api-local。不带 -local 的 dsbit-business-api 经在线确认不存在（差异仅为指令简写，未创建或改名）。dsbit-business-api-local 的 enabled=true、sslRequired=none（本地 dev 配置披露）、accessTokenLifespan=300 秒、browserFlow=browser、acr.loa.map 为 JSON 串对应 2 映射到 2。
  - Client：dsbit-admin-login（ID 47871549-3b6b-4b4c-b00f-2544bda7ac5e）唯一匹配且 enabled=true，publicClient=false（Confidential），clientAuthenticatorType=client-secret，standardFlowEnabled=true，directAccessGrantsEnabled=false，serviceAccountsEnabled=false；redirectUris 仅含 http://127.0.0.1:8090/api/auth/oidc/callback，webOrigins 为 http://127.0.0.1:8090。
  - Flow Override：authenticationFlowBindingOverrides 的 browser 值为 ebcc94bc-3c3d-44c3-94ca-1f65a05217ee，精确等于专用 Flow dsbit-admin-totp-browser 的 Flow ID。全局 browserFlow 仍为 browser 未改。
  - Scope 与 Mapper：Client 直接挂载的 mapper 为空列表，映射通过默认 Scope 下发。defaultClientScopes 包含 acr、profile、dsbit-admin-login-identity。dsbit_admin_user_id mapper 位于默认 Scope dsbit-admin-login-identity 下（user.attribute 与 claim.name 均为 dsbit_admin_user_id，id.token.claim=true）；acr loa level mapper 位于默认 Scope acr 下（oidc-acr-mapper，id.token.claim=true）。
  - 专用 Flow 三级口径（保留修订后精度表述）：当前在线配置项读回为 PASS；父子层级与完整执行顺序为 PASS_WITH_DISCLOSURE（依据当前在线元素集合加 N4-A 历史树断言与 N4-D 历史实测，扁平 index 不能单独无歧义还原全部父子归属，历史登录实测不代表当前实例实时登录）；当前真实登录执行顺序为 NOT_TESTED。读回配置包含 Cookie 与认证子流程 ALTERNATIVE、loa1 与 loa2 为 CONDITIONAL、LoA 条件级别 1 和 2 均 REQUIRED 且 loa-max-age=0、密码与 OTP 表单均 REQUIRED。
  - 用户 prod_mgr：Keycloak UUID 为 edd8fadc-73fc-49cf-b008-99dc5f4a5a17（与表格下方记录同一完整值），enabled=true、totp=true、requiredActions 为空；dsbit_admin_user_id 属性值为 [SEED-PROD_MGR]（数组含单元素 SEED-PROD_MGR）；凭据类型元数据包含 password 与 otp（仅读类型，未读秘密）。
- 四项精度修正均已在定稿中保留：UUID 统一完整展示；Flow 按三级口径拆分；H2 目录仅确认预期文件位置存在而在线进程实际使用路径标 NOT_VERIFIED；密码/Token 字符串断言仅限序列化 JSON 文本检查而非全面安全取证。

### 2.3 N6-A3（PostgreSQL 身份映射只读核对）

- 原报告文件：N6_A3_IDENTITY_MAPPING_REVIEW.md（本汇总未改写该文件，其内部当时时点措辞完整保留）。
- 连接与只读证明：连接 127.0.0.1:5432 的 dsbit_production_pilot_local，使用应用角色 dsbit_admin_app；本地回环既有 pg_hba trust 免密规则（未读取任何密码文件、未修改该规则）。执行 BEGIN READ ONLY 后 SHOW transaction_read_only 实测为 on，设置 5 秒 statement_timeout，最后 ROLLBACK 并关闭连接。
- 查询范围：仅对 dsbit_admin.users 执行显式非敏感列 SELECT（user_id、username、roles、active、failed_login_count、locked_until），未用 SELECT *，未读密码或 Token 字段，未查 audit_events 内容。表共 8 列且无敏感命名列，用户总数 5（未拉取其他 4 个用户的具体行）。
- 实测结果：prod_mgr 恰好 1 行，user_id=SEED-PROD_MGR，roles=[R2]，active=true，locked_until=null（未锁定），failed_login_count=0；按 user_id=SEED-PROD_MGR 精确反查命中同一条 prod_mgr。权限充足（应用角色正常读取所有目标列），未触发停止条件、未做任何数据修复。
- 披露：PG 侧 user_id 带 SEED 历史种子前缀是既有库中已存在的数据，非本次新建；结论在当时仅与 N4 历史记录 Claim 值一致，Keycloak 实时属性当时因 A2 BLOCKED 尚未核实（live_keycloak_claim_verified=false）。该实时核实缺口后来由 A2 在线补核补齐（见第 4 节交叉核对）。

## 3. Owner 接受记录（区分交付接受、完成记录与技术结论）

### 3.1 已正式签发 OWNER_ACCEPTED_WITH_DISCLOSURE 的交付

| 对象 | Owner 明确接受状态 | 接受范围与边界 |
|---|---|---|
| A3 PostgreSQL 只读核验交付（A3 首次报告） | OWNER_ACCEPTED_WITH_DISCLOSURE | 接受 A3 记录、只读事务与历史 Claim 比对证据；当时明确保留原结论 PASS_WITH_DISCLOSURE、不把历史一致升级为实时一致，并明确不授权启动 Keycloak、不授权 N6-B/C |
| A2 初检 BLOCKED 交付（历史一次） | OWNER_ACCEPTED_WITH_DISCLOSURE | 接受当时 A2 未能在线核验的事实与阻塞披露；原核验结论仍为 BLOCKED，不等于 A2 在线配置已验证 |
| A2 在线补核修订定稿交付（最新一次） | OWNER_ACCEPTED_WITH_DISCLOSURE | 正式接受修订后的在线报告（含 UUID、Flow 三级口径、H2 目录、断言边界 4 处修正），接受其 PASS_WITH_DISCLOSURE 结论及全部披露；Owner 明确此接受仅限 N6-A2 交付，不代表 N6-A 整体关闭，不授权 N6-B/C 及任何代码/配置/DB/Keycloak 修改 |

### 3.2 记录为已完成但未单独签发逐字验收字样的交付

- N6-A1：Owner 在后续确认与授权 A2/A3 的指令表中列出 N6-A1 状态为“已完成”（Source / Session 静态只读检查），并在后续复核消息中标注其技术结论为 PASS_WITH_DISCLOSURE。
- 严格区分：Owner 未单独对 A1 签发字面上的 OWNER_ACCEPTED_WITH_DISCLOSURE 验收语句。若 N6-A 关闭标准要求三项交付均具备显式验收语句，需 Owner 在关闭决定中一并确认 A1 状态（见第 7 节）。

### 3.3 技术结论与验收标签纪律

- PASS / PASS_WITH_DISCLOSURE / BLOCKED / NOT_VERIFIED / NOT_TESTED 是技术核验结论或证据状态；OWNER_ACCEPTED_WITH_DISCLOSURE 是 Owner 对交付物的验收标签，二者不能互相替代。
- 例如 A2 初检曾出现“技术结论 BLOCKED 但交付被 OWNER_ACCEPTED_WITH_DISCLOSURE 接受”的组合，这正是区分两者的实例。
- 所有上述 Owner 接受均明确不授权 N6-B、N6-C，不授权修改代码、配置、数据库或 Keycloak。

## 4. 交叉核对（A2 ↔ A3 映射闭环、A3 待核项衔接与 A1 代码三方一致性）

### 4.1 A2 Keycloak Claim 与 A3 PostgreSQL user_id 的比对

| 维度 | Keycloak 侧（A2 在线补核） | PostgreSQL 侧（A3 只读事务） | 交叉核对结果 |
|---|---|---|---|
| 用户标识 | username=prod_mgr，Keycloak UUID=edd8fadc-73fc-49cf-b008-99dc5f4a5a17，enabled=true | username=prod_mgr（唯一 1 行） | 两侧定位到同一业务用户 prod_mgr |
| G1 映射键值 | attributes.dsbit_admin_user_id = [SEED-PROD_MGR]（单元素数组） | user_id = SEED-PROD_MGR | 字符串值精确相等（SEED-PROD_MGR == SEED-PROD_MGR） |
| 启用与锁定 | Keycloak enabled=true、requiredActions 为空 | PG active=true、locked_until=null、failed_login_count=0 | 两侧均无禁用/锁定/前置动作阻塞标志 |
| MFA 与凭据元数据 | totp=true，凭据列表含 type=password 与 type=otp | 不适用（Admin 不存 MFA 列） | TOTP 凭据元数据存在（秘密本体未验证） |
| 角色 | G1 设计不从 Keycloak 角色授权，角色取自 Admin store | roles = [R2] | 符合 G1“角色取自 store”约束；登录后实际权限运行未测 |

**证据时间与来源边界（关键披露，必须保留）**：
- 上述一致性来自两份不同时间的独立在线快照：PG 快照采于 14:07:03，而 A2 Keycloak 在线属性采于约 14:23–14:25（在 Owner 于 14:19:00 重新启动 Keycloak 之后）。
- 两者时间相隔约 16–18 分钟，**不是同一事务或同一时刻的原子快照**；但它们各自均为对应系统的真实在线读取（非历史记录抄录），且 A2 读取的是 14:19 重启后 Keycloak 从 H2 持久化加载的在线属性。
- A3 原报告中的“Keycloak 实时 Claim 未核实（live_keycloak_claim_verified=false）”是当时 14:07 时 A2 尚 BLOCKED 的真实记录。按证据纪律本报告不修改 A3 原报告文件；在本汇总中通过 A2 后续在线证据将该映射一致性更新为“截至两份在线快照时点双向精确一致（PASS，附时间窗口披露）”。
- 本汇总任务为 REPORT-ONLY，**没有重新查询 Keycloak 或 PG** 来复核当前这一分钟是否仍相等；若 N6-C 执行时间隔较长或中间有人改过属性/数据，应在 N6-C 中按当时真实状态验证。

### 4.2 A3 原报告遗留待核项与 A2 后续覆盖关系

| A3 原报告未检查项 | A3 当时状态 | A2 后续在线补核覆盖情况 | 当前汇总状态 |
|---|---|---|---|
| Keycloak 当前实时 dsbit_admin_user_id 属性 | NOT_VERIFIED | A2 在线 GET 已读到 [SEED-PROD_MGR] | PASS（只读快照层面闭环） |
| Keycloak 用户 TOTP MFA 是否已配置 | NOT_VERIFIED（A3 未查） | A2 在线确认 totp=true 且凭据列表存在 type=otp | 凭据存在性 PASS；密钥正确性仍 NOT_TESTED |
| 其他 4 个 PG 用户具体 user_id 与角色 | 按最小必要未查（只取 count=5） | 不属于 A2 范围 | 未查（保持最小范围，非阻塞项） |
| 真实 OIDC 登录与 PostgresAdminStore.get_user 联调 | NOT_TESTED（属 N6-C） | A2 不涉及登录测试 | 仍 NOT_TESTED（需 N6-C 授权） |

### 4.3 A1 代码逻辑 ↔ A2 Keycloak 配置 ↔ A3 PG 数据的三方契合核对

| 对接点 | A1 代码逻辑要求 | A2 / A3 在线证据 | 契合结论与边界 |
|---|---|---|---|
| Issuer 与 G7 HTTP 例外 | OidcClientConfig 校验 issuer 仅允许 https 或精确 http://127.0.0.1:8081，且代码完整校验 iss 字符串 | Discovery issuer 为 http://127.0.0.1:8081/realms/dsbit-business-api-local | 格式兼容（PASS）；N6-C 需通过环境变量 DS_PILOT_OIDC_ISSUER 显式注入该值，不能使用 OidcClientConfig 默认无效示例 .invalid（N5 fail-fast 会拦截未提供 Issuer 的情况） |
| Redirect URI 与 8090 端口 | N5 强制真实模式端口 8090；代码默认回调为 /api/auth/oidc/callback | Keycloak 唯一注册 Redirect URI 为 http://127.0.0.1:8090/api/auth/oidc/callback | 精确一致（PASS）；N6-C 若显式设置 DS_PILOT_OIDC_REDIRECT_URI 也必须保持完全一致 |
| Client 认证与 Secret | OidcTokenClient 用 client_secret_basic 发送 code + verifier 换 token，Secret 从 client_secret_file 延迟读取 | Client 为 client-secret 机密认证，启用 standard flow；Secret 值未读取未比对 | 认证类型兼容（PASS）；Client Secret 值是否一致为 NOT_VERIFIED，是 N6-C 换 token 潜在阻塞点 |
| G1 Claim 签发链路 | complete_callback 要求 claims 中存在非空 dsbit_admin_user_id，并用其精确 store.get_user 查 user_id | Mapper 在默认 Scope dsbit-admin-login-identity 中，claim.name 与 user.attribute 对应正确且 id.token.claim=true；属性值为 SEED-PROD_MGR；PG user_id 存在 | 静态链路与数据完全对口（契合）；但真实 ID Token 是否实际包含该 Claim 属 NOT_TESTED（需 N6-C 真实 token 验证） |
| G2 MFA 与 ACR | Essential ACR values=[2]，服务端要求 token.acr ∈ mfa_acr_values（默认仅 2） | 默认 Scope acr 含 acr loa level mapper，Realm acr.loa.map 为 2 对应 LoA 2，Flow LoA 2 条件与密码/OTP 均 REQUIRED | 配置链条一致（PASS）；Flow 父子完整顺序 PASS_WITH_DISCLOSURE，实时登录执行 NOT_TESTED |
| Token TTL | 代码要求 exp - iat <= 300 秒、exp > now（0 leeway） | Realm accessTokenLifespan = 300 秒 | 数值上限吻合（PASS） |
| PG 用户读取与角色 | AdminUser 模型映射 roles: list[RoleId]、active、locked_until；complete_callback 只读 get_user；principal_from_token 每次请求查 store.get_user | A3 实测 dsbit_admin_app 角色可正常 SELECT 目标非敏感列，prod_mgr 的 roles=[R2]、active=true | 适配成立（PASS）；代码中 PostgresAdminStore.get_user 实际执行 SELECT *（仅对 user_id 查单行）已由 A1 源码确认，PG 该表无密码列，不会带出密码哈希 |

## 5. 未验证事项（不推断为 PASS）

| 编号 | 未验证或未测试事项 | 状态标签 | 来源与原因 | 计划在哪一阶段验证 |
|---|---|---|---|---|
| U-1 | Client Secret 值是否与本地 secrets 文件一致、BFF 后端能否成功换取 Token | NOT_VERIFIED | A2 按边界未读取 Secret 值、未调用 /client-secret、未做 token 交换 | N6-C（需单独授权读取 client_secret_file 与换 token） |
| U-2 | prod_mgr 的真实密码是否正确、TOTP 动态码是否有效、真实 MFA 挑战是否通过 | NOT_TESTED | A2/A3 只读且不执行登录、不读 TOTP Secret | N6-C（真实 Keycloak 登录） |
| U-3 | 当前运行实例的真实 OIDC 授权码、PKCE、state/nonce、Token 签名与 Claim 签发（含实际 ID Token 中的 dsbit_admin_user_id 和 acr） | NOT_TESTED | N4-D 为历史时点实测，A1/A2 明确说明当前实例未重做登录 | N6-C |
| U-4 | 当前实例 Flow 的实际登录执行顺序与重复授权行为 | NOT_TESTED（当前实例） | A2 按三级口径限定，历史 N4-D 结果不充当当前实例实时登录证据 | N6-C |
| U-5 | Pilot 入口（PostgresAdminStore 路径）真实登录建会话、审计落 PG、/api/auth/me 返回及 R2 权限矩阵、越权 403 | NOT_TESTED | A1 静态核对接口兼容，但 N4/N5 进程内测试用的是内存 store | N6-B（fake store 单测越权分支）与 N6-C（真实 PG store） |
| U-6 | A1 列出的 T-1～T-8 失败与异常路径（locked_until 分支、DB 不可用、审计写失败、logout 审计失败、OIDC 会话 TTL、?error=、回调层 JWKS 不可用） | 部分为缺少单元测试（见 A1 表） | A1 静态检查确认源码逻辑存在，但指定分支缺测试覆盖；本任务未重跑任何测试 | N6-B（离线 fake/in-memory 单测） |
| U-7 | Logout 当前实例端到端链路及无 id_token_hint 下 Keycloak 确认页行为 | NOT_TESTED（当前 N6 实例） | A1 源码核对已实现；N4-D 历史测过确认页，本次未重测 | N6-C |
| U-8 | 真实 GUI 浏览器点击登录/TOTP/登出验收 | NOT_TESTED | 历史 N4-D 也未做 GUI 验收；N6 各阶段均未做 | 需 Owner 单独决定是否授权 GUI 验收 |
| U-9 | Keycloak 管理健康端点 /health/ready 与在线进程实际 dataDir | NOT_VERIFIED | 管理端口 9000 未监听；/admin/serverinfo 未返回 dataDir 键 | 仅作披露保留（不影响业务 OIDC 端点 200） |
| U-10 | Keycloak 暴力破解/失败登录防护策略配置（Brute Force Detection） | NOT_VERIFIED | A2 本次未查询 bruteForceProtected 等策略字段；A1 同时指出真实回调失败不写 PG failed_login_count | 可在 N6-C 前通过只读 GET 补充核对（需单独确认是否允许）或在 N6-C 披露保留 |
| U-11 | PG 连接在真实业务事务中的写入权限（audit_events INSERT） | NOT_TESTED | A3 为只读事务且显式回滚，未做任何写入测试；迁移脚本显示角色有 INSERT 权限 | N6-C（依赖第 6、8 节的审计写边界决策） |

## 6. 遗留风险评估（重点 T-3 及其他未直接测试风险）

### 6.1 重点风险 T-3：PG 审计写入失败下的内存孤儿会话残留（占并发槽风险）

| 评估维度 | 评估内容（来源：A1 对 admin_oidc.py 第 571–603 行的静态核查） |
|---|---|
| 触发条件 | 真实 OIDC 回调中用户身份已通过校验后，代码第 579 行先调用 sessions.create_session 创建内存会话，随后在 store.transaction() 之外调用 audit_sink.append 写 PG 审计（第 580 行附近）。若 PG 审计写入失败（例如 PG 连接中断，或外部策略禁止 INSERT 审计行），进入异常处理分支 |
| 异常处理现状 | 异常被 except Exception 捕获后返回 401 并尝试 _audit_failure（失败审计本身也用 try/except 吞掉异常，第 553–554 行），但**没有撤销第 579 行刚创建的内存会话** |
| 安全影响（保密性/绕过面） | **不构成外部直接盗取会话的漏洞**：原始会话 access_token 只存在局部变量 rec/raw_token 中，不会通过 fragment ticket 或任何响应体发给浏览器；请求方向仍为 fail-closed（401，不发 ticket） |
| 可用性与资源影响 | 每个失败尝试会在 SessionManager 内存字典中留下一个未撤销的有效会话记录，占用该用户 max_concurrent_sessions=2 的并发名额。若 PG 审计持续不可用并被反复触发，孤儿会话可挤掉用户已有的正常有效会话（触发 superseded_by_new_session 淘汰）并妨碍正常登录；过期记录也不会从字典中清理。进程重启可清空 |
| 风险等级评估 | 中（条件性风险）：仅在 PG 审计不可用或审计 INSERT 受阻时触发。正常本地联调且审计 INSERT 正常工作时不会触发；但与 N6-C 的数据边界（若禁止任何新增 DB 行写入导致审计失败）存在直接耦合，因此必须在 N6-C 前明确审计写策略 |
| 最小修复建议 S-1 | 在 admin_oidc.py 的 complete_callback 中对 create_session 之后的异常增加补偿撤销 self.sessions.revoke_session(rec.session_id, ...)（预计净增 5–8 行；admin_oidc.py 不在 test_wo03 禁改清单内，不改 auth.py、不改 Schema、不改成功路径） |
| 替代方案（不改代码） | 不修改生产代码，仅补 fake 审计失败的测试，固定“失败不返回 ticket、外部拿不到 token”的安全行为，并在交付报告中披露内部孤儿会话占槽现象 |
| 决策状态 | 待 Owner 在 N6-B 授权前拍板（对应 A1 决策项 D-2）。本报告不建议在 N6-A 阶段改代码 |

### 6.2 其他遗留风险登记表

| 编号 | 风险/限制 | 影响与边界 | 对应决策或处置 |
|---|---|---|---|
| R-1 | 会话存进程内存（P-1），重启即全部失效；过期记录不主动清理，resolve 每次线性遍历字典 | 本地单进程 8090 下功能可用；多实例/重启会话不共享，长期运行内存字典有缓慢增长趋势。若要求会话落 PG 则违反不加 Schema 约束 | Owner 决策 D-1：建议明确接受现有内存会话模型，不改 Schema、不改 auth.py |
| R-2 | PG 连接异常返回码非 503（P-3）：回调阶段包成 401，已登录请求鉴权阶段映射为 HTTP 500 | 安全上 fail-closed（不发 token、不泄露身份）；仅 HTTP 状态码语义非标准上游不可用 503 | Owner 决策 D-3：建议维持现状不改，加测试固定行为并如实披露 |
| R-3 | 失败审计在 PG 故障时被静默吞掉（_audit_failure 中 try/except pass） | 在 PG 不可用期间登录失败可能不留审计记录，造成安全审计可追溯性缺口；认证本身仍拒绝（fail-closed） | 列为本地 dev 披露项；如需强审计可后续单独评估，不建议 N6 加架构改造 |
| R-4 | 真实 OIDC 回调失败不更新 PG failed_login_count（P-4） | 避免对用户表写操作（对只读身份映射有利）；防暴力破解主要依赖 Keycloak 侧策略，而 Keycloak 暴力破解策略当前为 NOT_VERIFIED | 建议将 Keycloak bruteForceProtected 状态列为可选只读核对项或在 N6-C 披露保留 |
| R-5 | 临时 locked_until 不撤销已有会话（P-5）；管理员在后台停用时才撤销全部会话 | 临时锁期间旧会话继续有效直至超时；属既有 SessionManager 设计且 auth.py 受禁改保护 | 保持现状，不改 auth.py |
| R-6 | G8 登出在 Keycloak 无 id_token_hint 时显示确认页（N4-D 历史实测披露） | 本地会话登出即失效（安全），但 Keycloak SSO Cookie 需用户在 Keycloak 确认页点击确认才完全清除；当前 N6 实例未重测登出 | 状态已在 N6-A 披露（NOT_TESTED），保留到 N6-C 验证 |
| R-7 | Client Secret 值未比对 + BFF 配置来自外部环境变量（N6 不支持 .env 自动加载） | 若 N6-C 注入的 Issuer、Client ID、Redirect URI 或 client_secret_file 配置不匹配，登录回调会失败 | 属 N6-C 执行前配置准备项，需在 N6-C 授权时明确 |
| R-8 | Keycloak 为 Owner 在交互式会话中手动启动的进程（PID 12032） | 若该窗口关闭或机器重启，Key 8081 服务会再次停止；届时 N6 测试会重新变为 BLOCKED，而 TRAE 无默认授权自行启动服务 | 任何后续联调前若发现 8081 未监听，应按工作令报告 BLOCKED 并请求单独启动授权，不擅自拉起 |
| R-9 | 本地开发安全配置外溢风险 | Realm sslRequired=none、PG 回环 pg_hba 为 trust、Issuer 使用 HTTP loopback 例外，均为本地 dev 限定，绝非生产基线 | 仅允许本地回环使用；本报告与工作令均禁止生产接入 |
| R-10 | 测试基线覆盖缺口与历史跳过 | 13 项 PG E2E 测试在既有全量回归中跳过（历史日志）；真实 OIDC 入口的 Session TTL 与权限越权单测尚未单独写（T-5/T-6） | 在 N6-B 授权中明确补测与全量回归要求 |

## 7. N6-A 关闭评估（建议，非 Owner 关闭决定）

- 建议标签：**READY_WITH_DISCLOSURE**
- 未建议标签：不选 READY_TO_CLOSE，也不选 NOT_READY_TO_CLOSE。该建议仅供 Owner 作关闭决定参考，TRAE 不自行关闭 N6-A。

### 7.1 为什么建议关闭基础已具备（不选 NOT_READY_TO_CLOSE）
1. A1、A2、A3 三项已授权的只读检查均已在各自范围内完成执行并形成完整报告，三项报告的最新技术结论均为 PASS_WITH_DISCLOSURE。A2 初检的 BLOCKED 已通过 Owner 手动启动后的 A2 在线补核解除，且该在线交付已获 Owner 正式验收（旧 BLOCKED 仅作历史时点记录保留）。
2. 工作令 v1.1 将 N6-A 的首要疑点设定为“Keycloak dsbit_admin_user_id 与 PG prod_mgr.user_id 是否一致”。目前该疑点已通过 A2 在线属性与 A3 在线事务两侧读回值精确相等（均为 SEED-PROD_MGR）获得只读证据支撑，未触发工作令第 8 节停止条件 1。
3. Owner 已先后明确接受 A2 初检交付、A3 交付、A2 在线修订定稿交付（均为 OWNER_ACCEPTED_WITH_DISCLOSURE）；A1 已被 Owner 在多次正式指令中列为已完成并注明 PASS_WITH_DISCLOSURE。
4. 尚未验证的事项（真实密码/TOTP、Token 换发与 Claim 签发、真实 PG store 会话与权限、真实 Logout、GUI 登录）本质上属于真实联调验证范畴，不在 N6-A“只读前置检查”的任务定义内。若把 N6-C 才能测试的事项设为 N6-A 关闭的硬前置条件，将形成“必须先联调才能关闭只读预检、而联调又被 N6-A 未关闭阻挡”的逻辑循环。

### 7.2 为什么不建议无披露直接 READY_TO_CLOSE（关闭时必须保留的条件）
建议在 Owner 决定以 READY_WITH_DISCLOSURE 关闭 N6-A 时，于关闭决定中明确写入以下 4 项保留声明：
1. A1 验收形式确认：确认 A1 此前“已完成（PASS_WITH_DISCLOSURE）”的记录即为 Owner 对 A1 交付的接受（或由 Owner 补一句对 A1 的 OWNER_ACCEPTED_WITH_DISCLOSURE），消除三项交付验收标签字面不齐的小差异。
2. 未验证项原样带入后续：Client Secret 值一致性（NOT_VERIFIED）、真实密码与 TOTP 验证及真实 OIDC/PG 联调（NOT_TESTED）、当前实例 Flow 执行顺序（NOT_TESTED）、管理健康端点与在线 dataDir（NOT_VERIFIED）等一律不得因 N6-A 关闭而视为已通过。
3. 会话与异常语义披露保留：接受只读检查揭示的架构事实——会话在进程内存（不落 PG）、PG 异常返回码 401/500、失败审计在 PG 故障时静默丢失、T-3 孤儿会话占槽风险（未修复前持续存在）。这些属于 N6-A 保留披露，需随 N6-A 一并归档。
4. 时间与来源边界归档：A2/A3 的跨时间快照属性（14:07 与 14:23 相隔约 16 分钟非原子快照）、Flow 父子部分的 PASS_WITH_DISCLOSURE 依赖 N4 历史证据、N5 测试通过数为历史日志证据，均按原样保留。
- 补充说明：若 Owner 认为 A1 决策项 D-1（内存会话模型确认）、D-2（T-3 S-1 是否修复）、D-3（PG 返回码维持现状）必须在 N6-A 关闭前拍板，而不同意把这三项留作 N6-B 授权前的前置决策，则关闭建议应相应调整为 NOT_READY_TO_CLOSE，直至这三项先获 Owner 决定。当前报告默认将其归入 N6-B 前置决策，因此给出 READY_WITH_DISCLOSURE。

## 8. 后续阶段边界与前置条件（N6-B、N6-C 均为 NOT_GRANTED）

| 阶段 | 当前状态 | 边界声明 |
|---|---|---|
| N6-B（最小代码适配） | NOT_GRANTED | 本报告及其中的任何建议均不构成 N6-B 授权；未经 Owner 单独明确授权不得修改代码或测试 |
| N6-C（真实本地联调） | NOT_GRANTED | 本报告不构成 N6-C 授权；不授权启动本地 Admin 服务、不授权真实登录、不授权写 PG 审计或读取 Client Secret |

### 8.1 若未来考虑授权 N6-B，建议的前置条件
1. Owner 下达明确的 N6-B 实施授权，限定最小范围（非架构重写）。
2. 明确 A1 三项决策结果：
   - D-1：确认接受进程内存会话模型（建议接受，避免改 Schema 和 auth.py）；
   - D-2：决定是否采纳 S-1（建议采纳：仅改 admin_oidc.py 约 5–8 行补偿撤销孤儿会话）以及是否同步给失败审计或异常路径做最小保护（保持最小必要，不加额外重构）；
   - D-3：确认 PG 异常 HTTP 状态码维持现状（建议不改，仅加测试证明 fail-closed）。
3. 明确允许与禁止修改的文件清单：允许修改 admin_oidc.py、新增或修改 admin/tests/ 下测试文件；禁止修改 auth.py、oidc.py 与 0002/0003 迁移文件；新增/修改任何文件路径均不得包含 morrishk（大小写不敏感）且不得位于 src/icpdf/api/ 下，确保 test_wo03 边界测试继续通过。测试文件名也不得含上述禁用词。
4. 补测范围（全部使用内存 store、fake get_user 抛错、fake 审计抛错及 MockTransport，不连真实 PG、不碰 Keycloak）：覆盖 T-1 至 T-8（含 locked_until 401、DB 不可用 fail-closed、审计失败处理、logout 审计失败、真实 OIDC 会话 TTL 过期与滑动续期、R2 越权 403、?error= 分支、回调层 JWKS 不可用）。补测完成后运行 Admin 全量回归，确认 N5 既有 42 项用例及全部现有测试通过并记录新日志（如实区分历史日志与新跑日志）。
5. 代码变更须有本地独立可审查 Diff 和独立本地 commit；未经授权仍不得 Push、PR、Merge。完成后停下等待 Owner 独立复核验收。

### 8.2 若未来考虑授权 N6-C，建议的前置条件（含本汇总交叉发现的两个关键边界确认）
1. Owner 单独下达 N6-C 真实本地联调授权；明确是否需要先完成 N6-B（若 N6-B 未做，需 Owner 明确评估 T-3 风险并接受在未修复代码上联调）。
2. **关键边界确认一——PG 审计 INSERT 权限边界**：真实登录成功时代码会向既有表 dsbit_admin.audit_events 正常 INSERT 审计记录（独立短连接提交）。工作令第 4/6 节禁止“修改数据库数据/只使用既有数据”的表述若被理解为“禁止任何新增行”，会导致审计写入报错并直接触发 T-3（登录 401）。因此请 Owner 在 N6-C 授权中明确写明：**允许应用在联调过程中向既有 audit_events 表正常写入业务审计日志（不改 Schema、不更新/删除既有用户数据、不 Seed 用户）**，还是要求连审计行也不落 PG。
3. **关键边界确认二——Client Secret 读取与账号凭据输入授权**：真实换 token 必须由 BFF 进程读取 dsbit-admin-login 的 Secret 文件（DS_PILOT_OIDC_CLIENT_SECRET_FILE 指向既有路径）；真实密码与 TOTP 输入需来源于既有测试凭据材料。请 Owner 明确允许本地服务进程读取该 Client Secret 文件及测试凭据（只允许在进程内使用，严禁打印、写入日志、报告或测试输出）。
4. 本地服务启动与端口授权：明确允许在 127.0.0.1:8090 启动一次本地 Admin（使用 N5 build_pilot_admin_app 真实模式入口、local_test_auth_enabled=False、注入 DS_PILOT_OIDC_ISSUER 等精确环境变量），并明确联调结束后允许停止该临时 8090 测试进程（Keycloak 8081 保持不动）。若届时 Keycloak 8081 未在运行，应报告 BLOCKED 并请 Owner 先启动或单独授权启动。
5. PG 联调库限定：继续使用 127.0.0.1:5432 的 dsbit_production_pilot_local 既有本地测试库与既有 prod_mgr 用户（user_id=SEED-PROD_MGR），禁止迁移、改表结构或修改用户映射属性。如联调中发现任何映射不一致或数据异常，立即停止并按工作令报告。
6. 联调结果记录：严格区分 PASS、PASS_WITH_DISCLOSURE、FAIL、BLOCKED、NOT_TESTED；明确区分真实协议层测试与 GUI 浏览器点击测试，不把 Mock 或配置存在性当真实联调通过。N6 代码修改如需发生在 N6-C 中发现的缺口，仍须另报最小方案并获授权（不因授权 N6-C 而默认获得代码修改权）。

## 9. 本报告编制合规与文件变更自证

### 9.1 实际读取的资料（只读）
- d:/Documents/Trae-CN/temp_20261229_01/N6_A1_CODE_SESSION_REVIEW.md
- d:/Documents/Trae-CN/temp_20261229_01/N6_A2_KEYCLOAK_REVIEW.md（已含四项精度修正的修订定稿版）
- d:/Documents/Trae-CN/temp_20261229_01/N6_A3_IDENTITY_MAPPING_REVIEW.md

### 9.2 实际创建/修改的交付文件清单
- d:/Documents/Trae-CN/temp_20261229_01/N6_READONLY_PREFLIGHT_REPORT.md（本文件；本任务唯一保留的新建交付文件）
- 编制过程中使用过一个系统临时目录下的 Python 组装脚本用于把常量与上述文本写入本报告；该脚本在写入本报告后已自行删除，未留下任何其他持久文件。N6-B / N6-C 实施文件未创建任何内容。

### 9.3 未发生变更的确认
- 本汇总任务未执行任何 HTTP 请求，未连接 Keycloak、PostgreSQL 或其他任何服务，未执行任何 SQL 查询。
- 未重跑 pytest 或任何测试，未读取、输出或复制密码、Token、Client Secret 明文。
- 未启动、停止或重启任何服务、进程或容器；未修改业务代码、配置、数据库、Schema、Realm、Client、用户、角色或 MFA。
- 未执行任何 Git 写操作（无 commit、branch、tag、checkout、push 或文件暂存），业务 Git 仓库与已验收基线未被本任务改动。
- 未改写三份原始报告文件（N6_A1_CODE...、N6_A2...、N6_A3... 均保持原样），原报告内的历史时点措辞与原始结论全部保留。
- 本报告完成后停止，等待 Owner 审阅与下一步独立决策；不自行关闭 N6-A，不开始 N6-B 或 N6-C。
