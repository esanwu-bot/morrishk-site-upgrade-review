# P1-2 调用者认证方案设计（product.read）

| 字段 | 内容 |
|---|---|
| 文件编号 | P1-2-AUTH-DESIGN-v1.2 |
| 日期 | 2026-12-12 |
| 修订说明 | v1.1 只按 Reviewer 定点复核意见 R1–R12 修订（2026-12-12 10:38）。修订位置用"〔v1.1 R#〕"标出，其余内容与 v1 一致。v1.2 只按 R13、R14 修订（2026-12-12 10:43），修订位置用"〔v1.2 R#〕"标出 |
| 整理方 | Local Handler（AWS Quick） |
| 性质 | **只读核对与方案设计材料**。不构成 Owner 裁定，不授权实施，不修改冻结契约 v3，也不修改任何治理文件 |
| 待办 | 交独立 Reviewer 定点复核，之后由 Owner 决定方向 |

状态标签含义：

| 标签 | 含义 |
|---|---|
| OWNER_DECIDED | 有正式 Owner 裁定文件 |
| OWNER_ACCEPTED | Owner 在对话中答复或接受，但没有形成正式裁定 |
| PROPOSED | 历史方案中的建议 |
| POC_ONLY | 只属于 PoC 阶段的设计 |
| OPEN | 目前没有裁定 |

---

## 一、当前已确定的业务和治理依据

| # | 内容 | 状态 | 出处 |
|---|---|---|---|
| G1 | 调用方是 Morrishk 后端服务，直接调用，不经过网关 | OWNER_ACCEPTED | Scope v2 §1（review 仓库 `reviewer_packets/20261201_MORRISHK_DSBIT_MIN_INTEGRATION_SCOPE_v2/…_v2_20261201.md`，commit `e399950`） |
| G2 | 只有一个调用方，一套凭证 | OWNER_ACCEPTED | 同上 §1 |
| G3 | 凭证由 Ds Bit 生成、交给 Morrishk 保管；**凭证长期有效**，怀疑泄露时手动轮换 | OWNER_ACCEPTED | 同上 §1 |
| G4 | 采用 OAuth 2.0 Client Credentials | OWNER_ACCEPTED（原文写的是"在 scope 细分答复中一并确认，未单独否定"） | 同上 §3 |
| G5 | `product.read` 与 `evidence.read` 是两个独立的只读 scope；即使同时授予，也要保留分别授予和撤销的能力 | OWNER_ACCEPTED | 同上 §3 |
| G6 | 只服务 Morrishk，不预留多租户 | OWNER_DECIDED | D-29（`aac5883`）；Scope v2 §6 |
| G7 | 无权限、资源不存在、越权访问这三种情形一律返回 403，不区分 404 和 403；属于阶段性简化，有意不依赖 D-24 和 D-34 | OWNER_DECIDED | D-28（`6b531e5`，`OWNER_DECISION_D28_20261201.md` §一、§二） |
| G8 | 审计记录必须包含调用方（Client ID） | OWNER_DECIDED | D-15（`d5eca45`）§二.2；Scope v2 §4 |
| G9 | 契约 v3 只定义了 200 和 403 两种响应，已冻结 | OWNER_DECIDED | `f1626dc` |
| G10 | 只授权编写 product.read 的代码；不包括部署、凭证发放、Morrishk 实际调用 | OWNER_DECIDED | `8539f81` |
| G11 | `STORAGE_AUTHORIZATION = AUTHORIZED（仅阶段 A：存储设计及 DDL 草案编写）`；DDL 执行、数据库连接、迁移、阶段 B 均未授权 | OWNER_DECIDED | `1b1a7aa` |

说明：
- Scope v2 文件本身写明"不是裁定记录"，所以 G1–G5 只能算 OWNER_ACCEPTED。**"确认采用 OAuth 机制"不等于"认证方案已获批准"。**
- Scope v2、D-28、D-15 原文中写的 `STORAGE_AUTHORIZATION NOT_GRANTED` 是成文当时的状态。现行状态以 G11 为准。

## 二、历史材料核对结果

### 2.1 `26_sessionb_phase2_isolated_api_plan/OAUTH2_INTEGRATION_PLAN.md`
文件本身：编号 MRH-DSBIT-SESSIONB-PHASE2-OA-001，版本 **v0.1-draft**，属于设计稿，不注册生产 OAuth 应用，也不签发凭证（第 5–6 行）。第 76 行写明"不构成生产 OAuth 就绪、不构成 AS/RS 部署授权……一切数值保持候选 PROPOSED"。**所以下面所有条目最高只能算 PROPOSED。**

| 核对项 | 原文要点 | 行号 | 状态 |
|---|---|---|---|
| Token 校验顺序 | RS 侧依次判断：① Token 是否存在，否则返回 40101 INVALID_TOKEN；② 是否过期，是则返回 40102 TOKEN_EXPIRED；③ `aud == dsbit-business-api`，否则返回 40101；④ client 是否仍有效（未被管理端禁用），否则返回 40101；⑤ 路由所需 scope ⊆ token.scope，否则返回 40301 INSUFFICIENT_SCOPE；⑥ 放行，并记录 client_id 与 request_id | 37–46 | PROPOSED |
| Audience | T1 的 audience 是 `dsbit-business-api`（原文标注"RS 标识，方案值"）；同时校验 audience 和 issuer，禁止混用 T2/T3 的 Token | 23、33 | PROPOSED |
| Issuer | Ds Bit AS，域名待 IQ-10 确定（原文写 Phase 4） | 22 | PROPOSED；IQ-10 当前状态**未核实** |
| Client ID 与调用方的绑定 | 原文只写到"记录 client_id + request_id"和"client 是否仍有效"，**没有给出 client_id 对应到哪个调用方主体的绑定规则** | 31、43、45 | 原文没有设计 → OPEN |
| Client Credentials 流程 | grant 为 `client_credentials`，客户端认证方式为 `client_secret_basic`；T1 调用方写作"社媒工作台 / 同步程序" | 15、24 | PROPOSED |
| Token 形态 | opaque Bearer（256bit base64url，候选 R-OA-01） | 15、25 | PROPOSED |
| TTL / 续期 | TTL 候选 900s，提前 ≤120s 刷新（IQ-12）；不签发 refresh token（候选）；Morrishk 侧客户端负责获取、缓存和单飞刷新 | 27、28、53 | PROPOSED（第 7 行：IQ-12 PROPOSED） |
| 失效 / 撤销 | 由管理端禁用，或采用 RFC 7009（"P1-7 未选"）；撤销传播 ≤60s（R-OA-03）；时钟偏差 60s | 29、48、49 | PROPOSED；撤销方式 OPEN |
| 密钥管理 | 使用 secret vault；轮换责任人待 IQ-11（OPEN）；采用双 secret 过渡窗口方案（登记） | 30、55 | PROPOSED；IQ-11 OPEN |
| 前置依赖 | IQ-21（非生产凭证许可）OPEN；IQ-11 OPEN；IQ-12 PROPOSED | 7 | 以上是文件写成时的状态，**当前状态未核实** |
| 错误处理 | 认证失败返回 401（40101/40102），scope 不足返回 403（40301） | 40–44 | PROPOSED；**与 D-28 和契约 v3 有冲突，见第五节** |
| 本地验证 | V-1 到 V-4 使用本地 AS 桩；"裁定前不签发任何可用凭证" | 63–72 | PROPOSED |

**与当前场景不一致的地方：**

| # | 历史方案 | 当前依据 | 处理 |
|---|---|---|---|
| X1 | "5 个业务 scope"（第 26 行） | Scope v2 §3 规定首期只有 2 个只读 scope | 以 Scope v2 为准，不沿用 5 个 scope |
| X2 | T1 调用方写作"社媒工作台 / 同步程序"（第 15 行） | Scope v2 §1 写的是"Morrishk 后端服务直接调用" | 〔v1.1 R2〕**当前调用方已确定为 Morrishk 后端服务**，历史名称不会重新打开这一点。待核实的只是历史 T1 与当前调用方有没有继承关系；如果没有，就视为历史场景残留，不带入当前的 Client ID 设计（Q6） |
| X3 | 认证失败返回 401 | D-28 规定一律 403；契约 v3 只定义了 403 | 列为 Owner 决策项 Q1 |
| X4 | 40101 / 40102 / 40301 数字码 | 契约 v3 的错误码固定为 `FORBIDDEN` | 不沿用这套数字码，除非经过正式的契约变更 |
| X5 | T2 / T3 信任链（用户 OIDC、社媒平台 OAuth） | 与 product.read 无关 | 不纳入本方案 |

〔v1.1 R12〕X1–X5 只覆盖 Handler 摘录中能看到的差异，**不保证是完整的差异清单**。Reviewer 没有收到这两份历史材料的全文，对第二节的认可是有条件的，不等于独立复核通过。

旁证：`SECURITY_AND_SCOPE_TEST_PLAN.md` 第 21–33 行的 SEC-01 到 SEC-05 与上表一致：无 Token、Token 无效、错误的 audience 返回 401 INVALID_TOKEN，Token 过期返回 401 TOKEN_EXPIRED，错误的 client 在 Token 端点返回 401 invalid_client。这些用例的状态都是 PROPOSED。

### 2.2 `research/api-integration-poc/docs/AUTH_AND_PERMISSION.md`
文件本身：V1.3，日期 2026-11-17，适用范围是"社媒发布、视频上传、GA4 读取（预研）"（第 5–7 行）。

**核对结论〔v1.1 R1〕：这份文件里没有可以直接复用于 product.read 的认证方案。** 文件讨论的是 Meta、LinkedIn、X、TikTok、YouTube、GA4 等外部平台作为调用方时的授权码流程、scope 清单、凭证存放和 Token 刷新方式（§1–§6），不是 Ds Bit 作为 Resource Server 的 Client Credentials 设计。全文检索 `Ds Bit|dsbit|Business API|product.read|client_credentials`，命中数为 0。但 0 命中只说明这些关键词没有出现，**不能单凭这一点断定两者在语义上完全无关**。文件中日志脱敏、凭证不入 Git 等通用安全原则仍可作为参考（见下表最后一行）。

| 核对项 | 结论 | 行号 | 状态 |
|---|---|---|---|
| Token 校验顺序、Audience、Client ID 绑定、Client Credentials 流程、JWT/opaque | **没有涉及**，文件讨论的是外部平台的授权码流程 | 16–113 | 不适用 |
| Token 有效期 / 续期 | 只有外部平台的 TTL 和刷新策略，例如"提前 10% 有效期刷新" | 20–26、145–153 | POC_ONLY，**不能当作 Ds Bit TTL 的依据** |
| 错误处理 | "API 返回 401/403 时标记 `PERMISSION_REVOKED`，不自动重试"，这是调用外部平台时客户端一侧的处理 | 153 | POC_ONLY |
| 可借鉴的通用原则 | 真实 Token 不进入 Git；日志对 `access_token`、`client_secret`、`Authorization` 头做脱敏 | 128–130 | POC_ONLY；与 D-15（不记录 secret 和 Token）方向一致，**只能作为参考，不能作为依据** |

## 三、当前架构和依赖关系

```text
Morrishk 后端 ──(client_id + client_secret, Client Credentials)──► Ds Bit Authorization Server   [不存在, Q3]
Morrishk 后端 ──(Authorization: Bearer <access_token>)──► product.read Resource Server (icpdf-extractor, 未接认证)
                                                             ├─ 认证: Token 有效性 / issuer / audience / client 状态   [未实现]
                                                             ├─ 授权: scope 含 product.read                           [未实现]
                                                             ├─ 资源: repository 查询 → 不存在 → 403 (D-28)            [已实现]
                                                             └─ 审计: D-15 字段含"已验证的" client_id                  [未实现, P1-3]
```

| 依赖 | 当前状态 | 对 P1-2 的影响 |
|---|---|---|
| D-24 全局产品跨租户共享 | OPEN（延期 / 暂时简化） | D-28 有意不依赖它。本方案同样不依赖，**也不把它当作已解决** |
| D-34 Resource Access Policy | OPEN（延期） | 同上。在两个只读 scope 之外，不设计细粒度策略 |
| D-30 OAuth Scope 与 Tenant ACL 组合 | OPEN（Owner 已于 2026-12-01 明确维持延期） | 不设计组合 ACL |
| D-31 / D-32 Tenant / Site / Client 边界与绑定 | OPEN（延期） | 只按单调用方处理，不设计多 client 绑定 |
| D-45 Token 可信上下文与 Client 状态变化 | OPEN（延期） | 只保留"client 被禁用后 Token 失效"这一最小需求（Q2） |
| IQ-10 / IQ-11 / IQ-12 / IQ-21 | 文件写成时为 OPEN / PROPOSED，**当前状态未核实** | 影响 issuer、轮换责任人、TTL、本地凭证形态 |
| 存储 | 仅阶段 A | 采用 opaque Token 或客户端注册表就需要持久化存储，见第七节 |
| P1-3 审计 | 未实现 | 认证结果（成功、各类失败）是审计的"结果摘要"字段 |

## 四、认证与授权的边界

| 层 | 判断内容 | 失败示例 | 现状 |
|---|---|---|---|
| L1 认证（authN） | 请求有没有带凭证，凭证是否由受信 issuer 签发、是否在有效期内、是否面向本 RS（audience）、对应的 client 是否仍处于启用状态 | 没带 Token、Token 畸形、未知 Token、已过期、audience 不对、client 被禁用 | 未实现 |
| L2 授权（authZ） | 已认证的 client 是否持有 `product.read` scope | Token 只有 `evidence.read` | 未实现 |
| L3 资源 | 目标 document_id 是否存在、是否允许该调用方读取 | 资源不存在；单租户下目前没有"存在但无权限"的规则 | 已实现：NotFound 返回 403（D-28） |

〔v1.1 R10〕**L1 中的"client 是否仍处于启用状态"需要实现机制支撑，不能只当作一个抽象的校验项。** 采用 JWT 时，RS 本地验签无法得知 client 刚刚被禁用，必须另外依赖短 TTL、状态查询、撤销名单或其他机制。采用 opaque 时，要依赖 introspection 或共享状态存储的实时性。具体用哪种机制见第六节的跨项约束 K1。

**无论最后选哪个 401/403 方向，都需要满足的设计不变量（建议）：**
1. **L1、L2 必须在 L3 之前执行（强制不变量）。** 没有通过认证和授权的请求不能触达 repository，否则会通过响应差异或响应时间等侧信道泄露资源是否存在。认证和 scope 校验也不能依赖 repository 的查询结果。
2. L2 失败（scope 不足）属于 D-28 所说的"无权限 / 越权"，**在所有选项下都返回 403**，这一点与 D-28 一致。
3. 〔v1.1 R3〕认证失败的细节（过期、audience 不对等）**一律不写入对外响应体**。**等 D-15 审计能力实现并获得授权之后**，这些失败原因只写入受控的内部审计。P1-3 目前还没有实现，现在不存在审计链路。
4. 响应体不得回显 Token、client_secret 或 client_id。
5. Token 端点（AS）自身的错误，例如 RFC 6749 规定的 `invalid_client`，不属于 product.read 契约 v3 的范围。〔v1.1〕**AS 的 Token 端点和 RS（product.read）是两份相互独立的接口契约**，不能因为 product.read 冻结为 403，就推定 AS 端点也必须返回相同的状态码或结构。AS 端点的格式需要单独决定（Q3）。
6. 〔v1.1 R4〕**可信调用方身份。** 只有认证成功后，才能把**已验证 Token 所对应的 Client ID** 当作可信调用方。没有 Token、Token 未知、签名错误、已过期等失败请求，通常拿不到可信的 Client ID。D-15 审计模型应区分两类记录："已验证的 Client ID"和"无法确认调用方（unauthenticated）"。请求中调用方自报的 client 标识**不得**记作可信调用方。

## 五、401 / 403 处理方向比较

D-28 原文列举的是"无权限、资源不存在、越权访问"三种情形（`OWNER_DECISION_D28_20261201.md` §一），**没有明确提到"没带凭证、凭证无效或过期"**。因此"认证失败是否属于 D-28 的一律 403"是一个解释问题，必须由 Owner 裁定，执行方不做推定。

### 方向 A：认证失败和授权失败统一返回 403

| 维度 | 分析 |
|---|---|
| 安全影响 | 对外暴露的信息最少：调用方分不清"Token 有问题"和"资源不存在或无权限"，可以防枚举。〔v1.1〕但这**不是 RFC 6750 的标准 Bearer 错误处理**。RFC 6750 §3 / §3.1 规定：缺少认证凭证或访问令牌无效（`invalid_token`，包括过期、撤销、畸形）时 SHOULD 返回 401 并附 `WWW-Authenticate` Bearer 挑战头；只有 `insufficient_scope` 才 SHOULD 返回 403。因此方向 A 属于本项目的定制规则，通用 OAuth 客户端库可能不会因为收到 403 而去刷新 Token |
| 对契约 v3 的影响 | 状态码集合不变（仍是 200 / 403），403 响应体结构不变，code 仍为 `FORBIDDEN` |
| 对 Morrishk 排错的影响 | **最差。** Token 过期和资源不存在返回完全相同的响应，Morrishk 无法据此判断是否需要重新取 Token。缓解办法：① Morrishk 在 Token 到期前主动刷新；② 收到 403 时先刷新一次 Token 再重试一次；③ 双方依靠 correlation_id 和 Ds Bit 侧的审计进行人工排查 |
| 对 D-28 的影响 | 是对 D-28 的**扩展解释**，把认证失败也纳入"一律 403"。需要 Owner 书面确认这个解释。〔v1.1〕反过来，也不能因为 D-28 没有列举认证失败，就断定它已经明确排除了认证失败 |
| 是否需要正式契约变更 | 〔v1.1 R7〕要分两层看：① **响应结构层**：不新增状态码，不新增结构，不需要改结构；② **契约语义层**：把认证失败正式纳入冻结契约中 403 的语义范围，等于扩大了 403 的含义。**需要 Owner 对契约解释作出书面确认**，是否按正式变更流程处理也由 Owner 决定。"结构不变"不等于"语义不用处理" |
| 〔v1.2 R13〕`WWW-Authenticate` 响应头 | RFC 6750 §3 规定：请求没有认证凭证，或没有提供能访问受保护资源的 Access Token 时，Resource Server **MUST** 返回 `WWW-Authenticate` 响应头；请求带了 Token 但认证失败时，还应考虑在该响应头中提供错误信息。§3.1 中 `invalid_token` 对应 401 只是 **SHOULD**。所以**即使选择统一返回 403，也要单独处理挑战头**：① 不返回该头，可能不符合 §3 的 MUST 要求；② 返回不含具体错误信息的通用 `Bearer` 挑战头，需要说明这是为了让认证失败信息最少而采取的定制处理。该响应头是否纳入冻结契约，以及具体格式，都由 Owner 决定。本条只是补全方向 A 的协议影响分析，不代表推荐 A 或 B |

### 方向 B：认证失败返回 401，授权或资源问题返回 403

| 维度 | 分析 |
|---|---|
| 安全影响 | 符合 RFC 6750 惯例。401 只说明"凭证有问题"，**不泄露资源是否存在**，前提是遵守第四节不变量 1，即先认证再查资源。会让调用方知道某个 Token 无效，在单调用方场景下风险很低 |
| 对契约 v3 的影响 | 新增 401 响应，需要决定：响应体结构（复用 403 的最小结构还是另定）、code 值（例如新增 `UNAUTHENTICATED`）、是否返回 `WWW-Authenticate` 头，以及头里是否带 `error="invalid_token"` |
| 对 Morrishk 排错的影响 | **最好。** 收到 401 就重新取 Token；收到 403 就说明是 scope 或资源问题，不用重试 |
| 对 D-28 的影响 | 需要 Owner 确认 D-28 的范围**只限授权和资源层**，认证失败不在其列。这属于 D-28 的范围澄清或补充裁定，不推翻"一律 403 防枚举"的核心 |
| 是否需要正式契约变更 | **需要。** 契约 v3 已冻结，新增 401 必须走正式变更流程（冻结裁定 `f1626dc` §四）。认证代码要等变更完成后才能按 401 实现 |

### 方向 C：其他可行方案（供 Owner 参考，不作推荐）

| 方案 | 做法 | 安全影响 | 契约影响 | 排错影响 | D-28 影响 | 是否需要变更 |
|---|---|---|---|---|---|---|
| C1：403 + 响应头提示 | 状态码和响应体都按方向 A，另外在认证失败时加 `WWW-Authenticate: Bearer error="invalid_token"` 头 | 与 A 相近；但响应头会泄露"这是认证问题"。〔v1.1 R5〕**这是非标准的 Bearer 错误处理**：RFC 6750 中 `invalid_token` 通常对应 401，这里却配了 403 状态码，状态码和响应头的语义互相矛盾。通用客户端或库可能只看状态码而不看响应头，也可能把它当作 scope 不足来处理，兼容性不可预期 | 状态码和响应体不变，**新增一个响应头**，契约没有定义这个头 | 中等：只有专门编写的客户端会去读这个头，通用库未必读 | 状态码层面仍是"一律 403"，但信息上实际做了区分，需要 Owner 判断是否违背 D-28 的本意 | 〔v1.2 R14〕**需要正式确认并处理契约变更**（新增响应头本身就是对外行为变化） |
| C2：只有"过期"返回 401 | Token 过期返回 401，其余认证失败和授权、资源问题都返回 403 | 只暴露"曾经有效、现已过期"这一种信号 | 新增 401（范围更窄） | 解决最常见的刷新问题；其他认证问题仍然混在 403 里。〔v1.1 R6〕**认证错误的分类不一致**：RFC 6750 把过期、撤销、畸形、未知 Token 都归为 `invalid_token`，C2 只把"过期"单独拿出来返回 401，调用方没法用一条统一规则处理其他无效 Token（例如已撤销的 Token 仍返回 403）。**这是本项目的定制规则，不是 RFC 6750 的常规分类** | 部分扩展、部分澄清，规则较复杂 | 需要 |

**〔v1.1 R8〕关于原 C3：** C3 不是一种独立的错误响应方案，它说的是实施时间安排，所以从 A / B / C1 / C2 这一组同级选项中移出。改写如下：

> **阶段安排说明（非错误处理选项）：** 本阶段只把 A 作为一个**待 Owner 决定的候选方向**保留，**不据此启动任何认证代码实现**。认证实现授权（Q8）、契约语义处理（方向 A 的 R7）、部署前复议这三件事，各自按正式决策推进。

## 六、Token 有效期及失效策略：待决问题
- **要区分两个概念**：G3 的"凭证长期有效"指的是 client_secret。**Access Token 的 TTL 是另一回事。**历史方案中 900s 的 TTL 只是 PROPOSED（IQ-12）。
- 待决：TTL 取值；是否签发 refresh token（历史方案的候选是不签发，用 client_credentials 重新获取即可）；时钟偏差容忍度。
- 待决：撤销方式。可选项有管理端禁用 client、RFC 7009 撤销端点、短 TTL 自然失效。撤销传播 ≤60s 只是 PROPOSED。
- 待决：手动轮换 client_secret 时，新旧 secret 是否要并存一段过渡时间、过渡多久；轮换责任人（IQ-11）。
- 依赖：D-45 已延期。本方案只提出最小需求：client 被禁用后，已签发的 Token 应该在 TTL 内或撤销传播时间内失效。

**〔v1.1 R10〕跨项架构约束 K1：client 禁用或 Token 撤销后多久失效。** 这一条不是单纯的 TTL 参数，它同时受以下几项影响：

| 影响因素 | 关联问题 |
|---|---|
| Token 形态（JWT 本地验签，还是 opaque 查询） | Q4 |
| RS 是否每次请求都查询 AS 或状态存储 | Q3、Q4 |
| Access Token TTL | Q2 |
| 撤销传播机制（撤销名单、introspection、广播） | Q2、Q3 |
| AS 和 RS 的可用性，以及 AS 不可用时的故障策略（fail-closed / fail-open） | Q3、Q11 |

Q2、Q3、Q4 必须一起考虑，**才能**定下 K1。不能先选 Token 形态，事后再去补"立即失效"的能力。

## 七、Authorization Server 的实现和部署责任：待决问题
- **现状**：Ds Bit 侧没有任何 AS。icpdf-extractor 里也没有 Token 签发或校验的代码。
- 待决：AS 由谁实现或采购，可选项有自建、使用现成的 OAuth 服务或开源组件、使用云服务商的 IdP；部署在哪里；issuer 域名（IQ-10）；client 由谁注册和轮换（IQ-11）。
- 待决：Token 端点自身的错误格式。RFC 6749 规定 `invalid_client` 通常返回 401。这不属于契约 v3 的范围，需要单独约定。
- **授权边界**：AS 的实现、部署和凭证签发，都超出 `8539f81`（只授权编写 product.read 代码）的范围，**需要另外授权**。
- 〔v1.1 R9〕**存储依赖要分开说清楚，JWT 和 opaque 都绕不开：**
  1. **AS 侧的 Client 注册信息和凭证（client_secret 的哈希或其等价物）存储**：**两种形态都需要**；
  2. **AS 侧的签名密钥和 JWKS 管理、分发、轮换**：采用 JWT 时需要，而且要安全保管；
  3. **AS 侧的 Token 状态或撤销记录**：opaque 必须有；JWT 要立即撤销时也需要（K1）；
  4. **RS 侧的 Token 状态存储或 introspection 通道**：opaque 需要；JWT 通常不需要。

  第 1 到 3 项都属于持久化的安全存储，**超出当前存储授权（仅阶段 A）**。
- 本地验证：历史方案中的本地 AS 桩（V-1）可以作为"本机 pytest + 测试替身"的延伸。但"裁定前不签发任何可用凭证"（第 72 行）以及 IQ-21 需要先确认。

## 八、JWT 与 opaque Token 的选型（只做对比，不做选择）

| 维度 | opaque Token | JWT（自包含，签名） |
|---|---|---|
| RS 如何校验 | 调用 AS 的 introspection 接口，或查共享的 Token 存储 | 本地验签，校验 `iss`、`aud`、`exp`、`scope` |
| AS 与 RS 的耦合 | 需要运行时连通或共享存储 | 只需要分发公钥（JWKS） |
| 撤销 | 立即生效：删除记录或标记为失效即可 | 难以立即撤销，通常依赖短 TTL 或黑名单 |
| 存储依赖 | 〔v1.1 R9〕需要 Token 状态存储或 introspection，**另外 AS 侧仍然需要 Client 注册和凭证存储** | RS 侧不需要 Token 存储；**AS 侧仍然需要 Client 注册和凭证存储，以及签名密钥和 JWKS 管理**；要立即撤销时还需要撤销名单 |
| 泄露风险 | Token 本身不含信息 | 载荷可以被解码，不能放敏感字段 |
| 单调用方场景下的复杂度 | 低：一个表或一个接口 | 中：密钥轮换和算法配置 |
| 历史依据 | OAUTH2 plan 第 25 行的候选是 opaque（PROPOSED） | 没有历史依据 |
| 与 D-15 审计的关系 | 认证成功后，两种方式都能拿到**已验证的** client_id；认证失败时都没有可信的 client_id（第四节不变量 6） | 同左 |

## 九、需要 Owner 裁定的问题清单

| # | 问题 | 选项 / 说明 | 是否阻断认证编码 |
|---|---|---|---|
| **Q1** | 401 / 403 方向 | **已裁定：B（Owner 2026-12-12 10:51，见 `OWNER_DECISION_P1-2_Q1_401_403_20261212.md`）**。认证失败返回 401，授权和资源层按 D-28 返回 403。需要走正式契约变更，契约 v3 不视为已自动更新 | 是：契约变更完成之前不能按 401 编码 |
| Q2 | Token TTL、是否签发 refresh token、撤销方式、撤销传播时间 | 第六节；与 Q3、Q4 一起受 K1 约束 | 部分阻断：校验框架可以先设计，但 TTL、撤销和 client 禁用策略不定，就做不出可用的认证行为 |
| Q3 | AS 由谁实现、部署在哪里；Token 端点的错误格式 | 第七节。〔v1.1〕**AS 选型和 RS 的校验接口要分开**：AS 未定时，RS 可以先设计抽象的校验接口，但不能据此认为完整接入方案已确定 | 是：影响 issuer 和校验方式 |
| Q4 | 采用 JWT 还是 opaque Token | 第八节；受 K1 约束 | 是：影响 RS 校验实现、撤销能力、存储和运行依赖 |
| Q5 | 〔v1.1 R9〕**无论选 JWT 还是 opaque**，AS 的 Client 注册和凭证管理都必须有经过授权的安全存储方案；opaque 还要另外明确 Token 状态存储或 introspection 机制；JWT 还要另外明确签名密钥和 JWKS 的管理。存储授权走哪条路径：纳入阶段 B 申请，还是另起申请 | 当前只有阶段 A 授权 | **是**：不能把设计讨论变成存储实现 |
| Q6 | 〔v1.1 R2〕历史 T1（"社媒工作台 / 同步程序"）与当前调用方（Morrishk 后端服务，已确定）有没有继承关系 | 只核实历史关系，不重新打开调用方范围 | 否：不是核心认证架构的阻断项 |
| Q7 | IQ-10 / IQ-11 / IQ-12 / IQ-21 的当前状态 | 需要先核对 29_ 登记表 | 这是决策依据是否完整的问题，不直接阻断设计逻辑；但 **Owner 对 Q2、Q3、Q5 作出裁定之前必须先核对** |
| Q8 | 认证功能的编码授权 | 〔v1.1〕**Owner 单独确认之前，不得把 `8539f81` 解释为已经授权了认证接入代码。**现有的 API 编写授权不会自动扩大到 OAuth 认证实现 | **是** |
| Q9 | 〔v1.1 R11〕client_secret 的安全存放（Ds Bit 侧和 Morrishk 侧）、首次怎么交给 Morrishk、手动轮换的操作流程 | Scope v2 只确认了"Ds Bit 生成、Morrishk 保管"，具体机制没有定 | 阻断安全接入 |
| Q10 | 〔v1.1 R11〕issuer 正式值、audience 正式值、签名算法（JWT）或 introspection 认证方式（opaque），以及信任材料的配置 | audience `dsbit-business-api` 只是历史候选值（PROPOSED） | 阻断 Token 校验实现 |
| Q11 | 〔v1.1 R11〕Morrishk 侧 Token 的获取、缓存、并发刷新（单飞）；AS 不可用时怎么处理 | 历史方案第 53 行只是 PROPOSED | 阻断完整的客户端联调 |
| Q12 | 〔v1.1 R11〕认证失败的类别和重试边界：要避免把无效 Token、scope 不足、AS 故障一律当作可重试错误 | 与 Q1 选哪个方向相关 | 阻断稳定联调 |

说明：Q9–Q12 可以由 Handler 先整理成技术子问题，之后再判断哪些需要上升为 Owner 裁定。

〔v1.1 R12〕**Q1–Q12 不能宣称是完整的认证决策清单。**原因有两个：IQ-10/11/12/21 的现行状态没有核对；其他分支或 worktree 中可能存在的认证相关裁定也没有检索。要形成最终的 Owner 决策清单，需要先做一次限定范围的裁定记录检索。

## 十、对现有 product.read 契约和授权边界的影响
- **契约 v3**：〔v1.2 R14〕选方向 A：状态码和响应体保持不变，但仍需处理方向 A 的契约语义确认（R7）和 `WWW-Authenticate` 响应头问题（R13）。方向 B、C1、C2 涉及新增状态码或响应头，都需要走正式契约变更流程，变更完成前不能按新行为编码。第五节的"阶段安排说明"不是错误响应选项，不参与这里的比较。
- **D-28**：选 A，属于扩展解释，需要确认。选 B，需要澄清 D-28 的范围。**任何选项都不推翻 D-28 对资源层"一律 403、防枚举"的规定。**
- **现有代码（`2a18577`）**：本方案**不修改**任何代码。认证接入点建议放在路由函数中、调用 repository 之前（第四节不变量 1），以 FastAPI dependency 或函数开头校验的形式实现，并且同样要纳入 B 和 D 建立的空体 500 异常边界。〔v1.1〕**这一条只作为后续设计参考，不构成实施指令**，执行 Agent 不得把它当作已经确定的实现任务。具体实现要等 Q1、Q3、Q4、Q8 裁定后，并另行获得授权。
- **授权边界**：本方案**不构成**以下任何授权：认证代码实现、AS 部署、凭证签发、客户端注册、Token 存储、DDL、数据库连接、迁移、部署、对外暴露、Morrishk 实际调用。存储授权仍然只到阶段 A。
- **与 P1-3 的衔接**：认证结果（client_id、认证或授权失败的类别）是 D-15 审计"调用方"和"结果摘要"字段的数据来源。P1-3 方案会引用本方案第四节的分层。

## 十一、本文件的证据边界
- 已逐行核对两份历史材料，行号见第二节。另外引用了 `SECURITY_AND_SCOPE_TEST_PLAN.md` 第 21–33 行作为旁证。
- **没有核对** 29_ 登记表中 IQ-10、IQ-11、IQ-12、IQ-21 的当前状态，第二节写的是历史材料成文时的状态。
- 没有检索其他分支或 worktree 中可能存在的认证相关裁定。
- 〔v1.1 R12〕Reviewer 的 v1 复核没有拿到两份历史材料的全文，所以对第二节的认可是**有条件的**，不是对原文的独立复核通过。如果需要独立复核原文，可以把两份原文另外提供给 Reviewer。
- 〔v1.1〕第五节有关 RFC 6750 的表述（`invalid_token` 对应 401、`insufficient_scope` 对应 403、`WWW-Authenticate` 挑战头）来自 Reviewer 复核意见中引用的 RFC 6750 §3 / §3.1。Handler 本轮没有另外抓取 RFC 原文核对。
