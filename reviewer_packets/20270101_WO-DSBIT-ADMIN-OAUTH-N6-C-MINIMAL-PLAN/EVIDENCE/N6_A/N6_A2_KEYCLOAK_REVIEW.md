# N6-A2 Keycloak 只读核验报告（在线补核定稿）

| 项目 | 内容 |
|---|---|
| 所属工作令 | `WO-DSBIT-ADMIN-OAUTH-N6-LOCAL-INTEGRATION-01`（v1.1）阶段 **N6-A2** |
| 本轮授权 | N6-A2 恢复只读核验（仅 Admin REST `GET`；临时 token 仅进程内存）；N6-B / N6-C 仍 `NOT_GRANTED` |
| Keycloak 在线地址 | `http://127.0.0.1:8081`（Keycloak **26.8.4**，本地 `start-dev`） |
| 当前运行中业务 Realm（精确名） | **`dsbit-business-api-local`**（Owner 指令中写的 `dsbit-business-api` 不带 `-local` 后缀，经在线查询确认该不带后缀的 Realm **不存在**；本次按实际存在的 `dsbit-business-api-local` 完成全部核查，未创建或改名任何 Realm） |
| **A2 在线只读核验总结论** | **`PASS_WITH_DISCLOSURE`**（Realm/Client/Redirect/Scope/Mapper/Flow/用户属性/OTP 元数据均在线核对通过；Client Secret 值与真实登录未按本阶段约束执行，标 `NOT_VERIFIED` / `NOT_TESTED`） |
| 在线补核完成时间 | 2027-01-01 14:22–14:25（Asia/Shanghai） |

---

## 1. 时间顺序与旧报告矛盾描述修正（完整事件链）

本报告全量重写取代此前各版 `N6_A2_KEYCLOAK_REVIEW.md`，按真实时间顺序合并所有阶段证据，消除“当前服务未运行”等旧描述与后续状态并存的矛盾：

| 顺序 | 时间段（2027-01-01，Asia/Shanghai） | 事实与证据 | 当时结论 |
|---|---|---|---|
| ① | N6-A2 首次执行时（约 13:50–13:55） | `netstat` 显示 `8081` 无监听，系统中无 Keycloak Java 进程（PostgreSQL 5432 正常）。当时 Owner 授权禁止启动服务，故未启动 Keycloak。 | A2 初检 `BLOCKED`（Owner 后续已接受该交付为 `OWNER_ACCEPTED_WITH_DISCLOSURE`，同时接受原结论 `BLOCKED`） |
| ② | Owner 批准“单次启动一次”授权后 | TRAE 用 Python `subprocess.Popen`（带 `DETACHED_PROCESS \| CREATE_NEW_PROCESS_GROUP`）执行 `cmd.exe /c kc.bat start-dev --http-host=127.0.0.1 --http-port=8081 --db=dev-file`（PID 17212）。轮询 120 秒无 200，日志 `keycloak_start_once.log` 为 **0 字节**，结束后 `8081` 仍无监听、无 `java.exe` 进程；H2 主文件修改时间未变（未损坏）。TRAE 按规则未重试。 | 单次启动尝试 **失败**（仅在②的时刻成立，不能代表当前状态） |
| ③ | **14:19:00** | **Owner 在本机手动启动了现有 Keycloak**。只读进程信息显示：Java 进程 PID **`12032`**，进程创建时间 `2027-01-01 14:19:00`（`CommandLine` 含 keycloak，未输出命令行原文），`127.0.0.1:8081` 处于 `LISTENING` 状态（占用 PID 12032）。 | Keycloak 进入在线运行状态（由 Owner 手动启动，非 TRAE 启动） |
| ④ | **14:22:17**（本机时间） | TRAE 只读复核：Master/业务 Realm Discovery `GET` 均成功；`http://127.0.0.1:8081/realms/dsbit-business-api-local/.well-known/openid-configuration` 返回 HTTP 200，JSON `issuer` 精确等于 `http://127.0.0.1:8081/realms/dsbit-business-api-local`。 | 确认 Owner 启动的实例正是 N4/N5 本地目标实例 |
| ⑤ | 约 14:23–14:25 | TRAE 在原 A2 只读 `GET` 授权下执行在线 Admin REST 补核。执行脚本与完整脱敏结果 JSON 路径见本节下方。 | 本轮在线只读补核结论为 `PASS_WITH_DISCLOSURE`。 |

准确脚本与脱敏证据文件路径（纯字符串）：
- 执行脚本：`E:\workspace\.scratch\run_a2_live_get_only.py`（`py_compile` 通过后运行）
- 脱敏 JSON 证据：`E:\workspace\.scratch\n6-a2-live-get-evidence.json`

> 对旧第 7 节失败根因措辞的收紧：旧版曾写“怀疑与无控制台 `DETACHED_PROCESS` 兼容性或 Job 对象回收有关”，该说法未经第二次启动试验验证，现正式定位为**未证实的假设，不作为已确认根因**。确定的事实仅为②中观察到的“0 字节日志、120 秒无 HTTP 200、无残留进程、H2 文件未修改”。

---

## 2. 边界执行审计与 Secret/Token 保护

- **请求方法纪律**：
  - 除了一次向 `http://127.0.0.1:8081/realms/master/protocol/openid-connect/token` 发起以 `admin` + `admin-cli` 获取临时管理员 access token 的表单 POST（Owner 授权明确允许“获取临时访问令牌，并仅使用 Keycloak Admin REST API 的 `GET` 请求”）之外，**所有 Admin REST 请求均为 `GET`**（脚本 `api_get` 函数只调用 `client.get` 并校验路径以 `/admin/` 开头）。
  - 未发送任何 Admin REST `POST`/`PUT`/`PATCH`/`DELETE`；未修改任何 Realm、Client、Redirect URI、Scope、Mapper、Flow、角色、MFA 或用户数据。
- **Secret / Token 处理与断言边界（仅限脚本证据文本检查，非全面安全取证）**：
  - 本地 `admin-password.txt` 只在脚本进程内读入内存，未在脚本标准输出或证据 JSON 中写出；临时 `access_token` 仅保存在脚本变量中并作为 `Authorization` 请求头发送。
  - **断言的准确证明边界**：脚本在写出证据 JSON 前对序列化文本执行了 `password not in dump` 与 `access_token not in dump` 断言（均通过）。该证据**仅说明密码字符串与本次临时 token 字符串未出现在 JSON 序列化文本中**，不等于对终端/系统日志、外部临时文件、分页文件或进程内存做了全面取证，本报告不作绝对零泄露保证。
  - **从未请求 `/client-secret` 接口**，主动避开读取 Client Secret；脚本清洗函数同时剔除了所有含 `secret`、`password`、`token` 的敏感字典键。
  - 查询用户凭据接口 `/users/{id}/credentials` 后，报告与证据文件**只保留凭据的 `type` 和 `userLabel`**，不保留任何其他凭据字段；未查询、未读取 TOTP Secret 或密码。
- **其他共同约束遵守**：本轮 TRAE 未启动、停止或重启任何服务或容器（Keycloak 保持 Owner 启动的进程运行）；未修改源代码、配置、数据库或 Git；未执行真实用户登录、OIDC code 换 token 或业务集成测试。

---

## 3. Keycloak 运行与健康状态核对

| 检查项 | 实测结果 | 状态 |
|---|---|---|
| `127.0.0.1:8081` TCP 监听 | `LISTENING`，PID `12032` | `PASS` |
| Keycloak 进程与启动时间 | Java `pid=12032`，创建时间 `2027-01-01 14:19:00`（Owner 手动启动） | `PASS` |
| Keycloak 版本 | Admin REST `GET /admin/serverinfo` 返回 HTTP 200，`systemInfo.version = "26.8.4"` | `PASS` |
| 公开 OIDC Discovery | `dsbit-business-api-local` 与 `master` Discovery 返回 200；业务 Realm `issuer` 为 `http://127.0.0.1:8081/realms/dsbit-business-api-local`（与 N5 外部注入 Issuer 格式一致，本地 G7 允许精确 `127.0.0.1:8081` HTTP 例外） | `PASS` |
| 专用健康端点 `/health/ready` | 管理端口 `127.0.0.1:9000/health/ready` 连接失败（未监听）；应用端口 `127.0.0.1:8081/health/ready` 返回 HTTP 404。Keycloak 26 `start-dev` 管理健康端点与应用 HTTP 端口分离，故 `/health/ready` 在应用端口返回 404 属正常路由现象；但管理端口 9000 当前未启用或未监听。服务可用性由 Discovery 200 与 Admin REST 200 证实 | 管理健康端点 **`NOT_VERIFIED`**（未监听 9000）；服务功能性在线就绪 `PASS` |
| 数据目录 | 预期数据文件位置为 **`E:\workspace\keycloak-local\keycloak-26.8.4\data\h2`**（其中 `keycloakdb.mv.db` 存在，`Test-Path` 返回 `True`）；在线 `GET /admin/serverinfo` 的 `systemInfo` 未返回 `dataDir` 键。结论限定为：**预期数据文件路径已确认存在，在线运行进程实际使用的数据路径未验证** | 预期位置文件存在 `PASS`（`Test-Path`）；在线进程实际使用路径 `NOT_VERIFIED` |

---

## 4. Realm 核对结果

在线 `GET /admin/realms` 返回的全部 Realm 名称列表只有：
`["dsbit-business-api-local", "master"]`

| Realm | 是否存在 | 详细配置读回（仅对存在的 Realm） | 结论 |
|---|---|---|---|
| `dsbit-business-api`（Owner 指令中的写法，无 `-local`） | **不存在（`exists=false`）** | 未创建、未修改。本地 N2b–N5 一直使用的是带 `-local` 的 Realm | **差异说明（需知悉）**：非配置缺失，而是名称简写差异 |
| `dsbit-business-api-local` | **存在** | `enabled=true`、`sslRequired="none"`（本地 dev HTTP 设置，非生产配置）、`accessTokenLifespan=300` 秒、`browserFlow="browser"`（全局 Browser Flow 未被改为自定义 Flow）、`attributes["acr.loa.map"]` = **`"{\"2\":2}"`**（ACR `"2"` ↔ LoA `2`） | **`PASS`** |
| `master` | 存在 | 仅用于管理员登录拿临时 token（未改） | `PASS`（存在性） |

---

## 5. Confidential Client `dsbit-admin-login` 与 Mapper 核对结果

全部位于 Realm `dsbit-business-api-local`。Client `id = 47871549-3b6b-4b4c-b00f-2544bda7ac5e`，精确匹配数量 `search_match_count = 1`（无重复同名 Client）。

| 核对项 | 在线 GET 读回值 | 预期（N4/G3/G6/N5） | 结论 |
|---|---|---|---|
| Client ID / 启用状态 | `clientId="dsbit-admin-login"`，`enabled=true` | 存在且启用 | `PASS` |
| 机密客户端 | `publicClient=false`，`bearerOnly=false`，`clientAuthenticatorType="client-secret"` | Confidential Client，`client_secret` 认证（BFF 后端使用 `client_secret_basic`，Keycloak `client-secret` 认证器同时支持 basic 与 post） | `PASS` |
| 授权类型开关 | `standardFlowEnabled=true`，`directAccessGrantsEnabled=false`，`serviceAccountsEnabled=false` | 支持 Authorization Code Flow；不开放密码直连与机器 Service Account | `PASS` |
| Redirect URI | 仅 **`["http://127.0.0.1:8090/api/auth/oidc/callback"]`** | 与 N5 强制端口 `8090` 回调路径精确一致 | `PASS` |
| Web Origins | `["http://127.0.0.1:8090"]` | 本地 loopback 8090 | `PASS` |
| Browser Flow Override | `authenticationFlowBindingOverrides = {"browser": "ebcc94bc-3c3d-44c3-94ca-1f65a05217ee"}` | 值 `ebcc94bc-3c3d-44c3-94ca-1f65a05217ee` 与专用 Flow `dsbit-admin-totp-browser` 的 flow `id` 精确相等（`custom_flow_entry.id` 一致） | `PASS` |
| 默认/可选 Scope | `defaultClientScopes` = `["acr", "profile", "dsbit-admin-login-identity"]`；`optionalClientScopes` = `["address", "phone", "offline_access", "organization", "microprofile-jwt"]` | `acr` 与身份 Mapper Scope 均在默认 Scope 中 | `PASS` |
| `dsbit_admin_user_id` Mapper | Client 本身 `protocol-mappers` 列表为空 `[]`；Mapper 位于 **`dsbit-admin-login-identity` Scope**（该 Scope 已在上面 `defaultClientScopes` 中启用）下：`name="dsbit_admin_user_id"`、`protocolMapper="oidc-usermodel-attribute-mapper"`、`user.attribute="dsbit_admin_user_id"`、`claim.name="dsbit_admin_user_id"`、`id.token.claim="true"` | 属性精确映射到 ID Token Claim `dsbit_admin_user_id`，默认 scope 生效 | `PASS` |
| `acr` LoA Mapper | 位于 **`acr` Scope**（已在默认 Scope 中启用）下：`name="acr loa level"`、`protocolMapper="oidc-acr-mapper"`、`id.token.claim="true"`（`values` 字段为 `null`，由 LoA 达成等级与 Realm `acr.loa.map` 动态映射，N4-D 已实测 ID Token `acr="2"`） | 输出 ID Token `acr` Claim | `PASS` |
| **Client Secret 值** | **未读取**（按 A2 安全约束未调用 `/client-secret`，也未做换 token 验证） | Secret 存在本地 secrets 文件但本轮未比对 | **`NOT_VERIFIED`**（不得推断 Secret 值一定与 BFF 配置匹配；真实换 token 在 N6-C 才测） |

精确默认 Scope 名列表（原文）：
- `defaultClientScopes` = `["acr", "profile", "dsbit-admin-login-identity"]`
- `optionalClientScopes` = `["address", "phone", "offline_access", "organization", "microprofile-jwt"]`

---

## 6. Authentication Flow 与 MFA / LoA 核对结果

### 6.1 全局 `browser` Flow 未被修改
- Realm `browserFlow` 仍为 `"browser"`。
- 在线 `GET .../authentication/flows/browser/executions` 的顶层项（`level=0`）为默认浏览器结构：`Cookie`（`auth-cookie`，`ALTERNATIVE`，index 0）、`Kerberos`（`DISABLED`）、`Identity Provider Redirector`（`ALTERNATIVE`）、`Organization`（`ALTERNATIVE`）、`forms`（`ALTERNATIVE`）。自定义 TOTP Step-up Flow 未顶替全局 `browser` Flow。

### 6.2 专用 Flow `dsbit-admin-totp-browser`
- Flow 基本信息：`id="ebcc94bc-3c3d-44c3-94ca-1f65a05217ee"`、`alias="dsbit-admin-totp-browser"`、`topLevel=true`、`builtIn=false`、`description="N4 dedicated browser flow for dsbit-admin-login"`。
- 顶层绑定到 `dsbit-admin-login` 的 `browser` override（见第 5 节），通过 ID 精确匹配（Keycloak 在 `authenticationFlowBindingOverrides` 中以 flow UUID 存值）。
- 在线读回扁平执行项（`level` 为相对深度，`index` 为**各自父流程内**的同级序号）包含的全部元素如下：

| 元素 | level / 同级 index | providerId / 标识 | requirement | 读回配置（非敏感） |
|---|---|---|---|---|
| Cookie 执行器 | 0 / 0 | `auth-cookie`（Cookie） | `ALTERNATIVE` | 无 |
| 认证子流程（内含两级 LoA） | 0 / 1 | 子流程 `dsbit-admin-auth-flow` | `ALTERNATIVE` | 无 |
| 子流程 LoA 1（在认证子流程内） | 1 / 0 | `dsbit-admin-loa1` | `CONDITIONAL` | 无 |
| 子流程 LoA 2（在认证子流程内） | 1 / 1 | `dsbit-admin-loa2` | `CONDITIONAL` | 无 |
| LoA 1 条件 | 2 / 0（所属 LoA1 子流程内） | `conditional-level-of-authentication`（Condition - Level of Authentication） | `REQUIRED` | `{"loa-condition-level": "1", "loa-max-age": "0"}` |
| LoA 2 条件 | 2 / 0（所属 LoA2 子流程内） | `conditional-level-of-authentication`（Condition - Level of Authentication） | `REQUIRED` | `{"loa-condition-level": "2", "loa-max-age": "0"}` |
| 密码表单 | 2 / 1（与条件同深度相对序号） | `auth-username-password-form`（Username Password Form） | `REQUIRED` | 无 |
| OTP（TOTP）表单 | 2 / 1（与条件同深度相对序号） | `auth-otp-form`（OTP Form） | `REQUIRED` | 无 |

**说明与结论（按证据层级分三级口径）**：
- **当前在线配置项读回：`PASS`** —— Realm `browserFlow="browser"` 未改、全局 `browser` Flow 顶层仍为默认结构、Client Browser Override 值 `ebcc94bc-3c3d-44c3-94ca-1f65a05217ee` 精确等于 `dsbit-admin-totp-browser` 的 Flow ID，以及上表读回的 LoA 条件（`REQUIRED`、level 1/2、`loa-max-age="0"`）与密码/OTP 表单 `REQUIRED` 等配置项均已通过本轮在线 `GET` 读回确认。
- **父子层级与完整执行顺序：`PASS_WITH_DISCLOSURE`** —— 父子层级组织与 LoA1→LoA2 执行顺序依据为**当前在线读回的元素结构 + N4-A 历史 Flow 树断言与 N4-D 历史实测记录**。保留披露：`/executions` 扁平返回的同级 `index` 不能单独无歧义还原全部父子归属，因此该部分结合了 N4 历史证据；N4 历史登录实测属于历史时点证据，**不作为当前运行实例的实时登录验证**。
- **当前真实登录执行顺序：`NOT_TESTED`** —— 本次 A2 未执行任何登录或 Token 交换请求（属 N6-C，当前 `NOT_GRANTED`），不能从静态 Flow 配置推断当前实例登录流程已实测通过。

---

## 7. 用户配置与 G1 身份映射双向实时核对

在 Realm `dsbit-business-api-local` 中执行以下只读 GET 接口查询：

`GET /admin/realms/dsbit-business-api-local/users?username=prod_mgr&exact=true`

读回结果（恰好 1 个用户匹配）：

| 字段 | 读回值 | 结论 |
|---|---|---|
| Keycloak 用户 UUID (`id`) | `edd8fadc-73fc-49cf-b008-99dc5f4a5a17` | 与 N4-B 披露重建后的 UUID 一致 |
| `username` | `prod_mgr` | `PASS` |
| `enabled` | `true` | `PASS` |
| `totp`（User 布尔标记） | `true` | `PASS` |
| `requiredActions` | `[]`（无待办 required action 阻塞登录） | `PASS` |
| `attributes["dsbit_admin_user_id"]` | **`["SEED-PROD_MGR"]`** | `PASS` |
| 其他用户属性键 | `[]`（除 `dsbit_admin_user_id` 外无其他自定义属性；标准 email/firstName 等在 `attributes` 未返回或单独字段中，本轮只取非敏感映射属性） | 已核查 |
| 凭据类型元数据（`GET /users/{id}/credentials` 只取 `type`/`userLabel`） | 两条：`type="password"` 和 `type="otp"` | `PASS`（密码与 TOTP 凭据均存在；未读取秘密本体） |

精确值如下：
- Keycloak 用户 ID：`edd8fadc-73fc-49cf-b008-99dc5f4a5a17`
- Keycloak `dsbit_admin_user_id` 数组值：`["SEED-PROD_MGR"]`

### 与 N6-A3 的实时双向一致性核对
| 一侧 | 证据来源 | 值 |
|---|---|---|
| **Keycloak 侧（本轮 A2 在线 GET 读回）** | `GET /admin/realms/dsbit-business-api-local/users?username=prod_mgr&exact=true` | `attributes.dsbit_admin_user_id = ["SEED-PROD_MGR"]` |
| **PostgreSQL 侧（N6-A3 在线只读事务读回）** | 对 `dsbit_production_pilot_local.dsbit_admin.users` 的只读 SELECT（见 `N6_A3_IDENTITY_MAPPING_REVIEW.md`） | `prod_mgr` 的 `user_id = "SEED-PROD_MGR"`，`active=true`，`roles=["R2"]`，`locked_until=null` |

- **一致性结论**：两侧值**实时精确一致**（`"SEED-PROD_MGR" == "SEED-PROD_MGR"`），且 PG 侧用户启用、未锁定、角色为 `R2`。G1“通过自定义 Claim `dsbit_admin_user_id` 精确映射到现有且启用的 Admin `user_id`”的**数据前提已在只读层面双向闭环 `PASS`**。
- **注意**：这只完成了数据与配置前提核对，**不等于已经验证了真实 OIDC 登录流程本身**（真实登录与联调属 N6-C，当前 `NOT_GRANTED`）。

---

## 8. 未验证 / 未测试事项汇总（明确不推断为 PASS）

| 事项 | 状态 | 原因 |
|---|---|---|
| Client `dsbit-admin-login` 当前 Secret 值是否与本地 secrets 文件/BFF 配置一致 | `NOT_VERIFIED` | A2 禁止读取 Secret 值，未调用 `/client-secret`，也未尝试 token 交换 |
| 用户密码明文是否正确、TOTP 密钥与当前动态验证码 | `NOT_VERIFIED` / `NOT_TESTED` | 严格禁止读取密码、TOTP Secret；A2 不执行登录 |
| 管理端口健康端点 `/health/ready` 状态 | `NOT_VERIFIED` | 管理端口 9000 未监听；功能性在线已由 Discovery 200 与 Admin REST 200 证明 |
| 在线进程实际使用的数据路径 | `NOT_VERIFIED` | `/admin/serverinfo` 的 `systemInfo` 未返回 `dataDir` 键；磁盘预期位置 `keycloakdb.mv.db` 已确认存在（`Test-Path=True`），但文件存在本身不证明当前运行进程正在使用该文件 |
| 不带 `-local` 的 Realm `dsbit-business-api` | 确认不存在 | 本地集成 Realm 精确名为 `dsbit-business-api-local`（已核实存在并通过配置核对）；如 Owner 坚持需要无 `-local` 的 Realm，属于新配置工作，需单独授权（当前未创建） |
| 真实 OIDC 登录、回调、MFA、Admin 权限与 Keycloak 登出联调 | `NOT_TESTED` | 属于 N6-C，当前 `NOT_GRANTED`；本次未执行任何登录或业务请求 |

---

## 9. A2 综合结论与后续衔接

- **N6-A2 在线只读核验结论：`PASS_WITH_DISCLOSURE`**（本报告结论取代旧版 `BLOCKED` 作为当前最新结论；旧版 `BLOCKED` 仅对应事件链①与②的历史时点，Owner 对旧版 `OWNER_ACCEPTED_WITH_DISCLOSURE` 的验收记录继续保留）。
- 保留披露：本地 Realm 名带 `-local` 后缀（Owner 本次指令写法少后缀，已按实际存在的 `dsbit-business-api-local` 核查）；`sslRequired="none"` 为本地 dev 配置；Client Secret 值未读取未比对；管理健康端点 9000 未开放；真实登录联调未测试。
- 现在停在 A2 补核交付处，**不自动生成或进入 N6-B、N6-C**，不修改 Keycloak、PG、代码或 Git。N6-B、N6-C 均保持 `NOT_GRANTED`，等待 Owner 下一步明确决策（例如是否需要补出 A1/A2/A3 的 `N6_READONLY_PREFLIGHT_REPORT.md` 汇总报告，或直接决策后续阶段）。
