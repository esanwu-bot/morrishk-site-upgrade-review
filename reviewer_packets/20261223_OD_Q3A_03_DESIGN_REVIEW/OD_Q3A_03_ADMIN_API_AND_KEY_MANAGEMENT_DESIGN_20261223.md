# OD-Q3A-03 Admin API 安全边界与 JWT 签名密钥管理设计

- **关联工单：** `WO_OD_Q3A_03_ADMIN_API_AND_KEY_MANAGEMENT_DESIGN_20261223`
- **关联决策：** `OD-Q3A-02`（`OWNER_DECISION_OD_Q3A_02_20261223.md`，已签署）
- **文档状态：** `DESIGN_COMPLETED`（内容待 Reviewer 复核）
- **Reviewer 内容复核：** `PENDING`
- **实施状态：** `NOT_STARTED_NOT_AUTHORIZED`
- **技术基线：** Ory Hydra v2.3.0（只读源码核查；未安装、未启动、未部署）
- **日期：** 2026-12-23

> 本文件是设计、技术核查与证据整理文档，不是实施记录。除已由 Owner 在 `OD-Q3A-02` 中决定的事项外，本文所有架构、控制、流程、测试和工单建议均为 `PROPOSED_NOT_IMPLEMENTED`；涉及现网/目标环境能力的事项均为 `UNVERIFIED`。本文不授予任何实施权限，不改变 `OD-Q3A-02: OPEN`。

## 0. 结论摘要与三个核心问题的直接回答

### 0.1 三个核心问题

#### Q1：Admin API 能否真正做到不可绕过的强认证和最小权限？

**结论：不能依赖 Hydra v2.3.0 自身做到；在受控部署架构下，可以针对“网络与 API 调用者”做到不可绕过，但必须通过负向测试证明，且不能覆盖宿主 root、代理或 Hydra 进程被完全控制的场景。**

依据与设计结论：

1. `cmd/server/handler.go` 的 `setup` 中，Admin 中间件链只有 `semconv`、访问日志、Prometheus 和 metrics，没有认证或授权中间件；`driver/registry_sql.go` 注册的 `/admin/*` 路由直接挂在 Admin 路由器上。因此，未加前置控制的 Admin 监听在功能上等同于未认证管理接口。
2. 可行的不可绕过设计是：Admin 仅监听受保护的 Unix socket（或受控管理网络），不监听/不发布 TCP 管理端口；公开服务与 Admin 服务分离；唯一管理入口是强制 mTLS 的认证代理，代理执行默认拒绝的角色授权、路径规范化、审计和响应保护。公开入口不得有任何到 `/admin/*` 的路由。
3. “不可绕过”必须由负向测试证明：公网/业务网无法访问 Admin；无有效客户端证书被拒绝；未授权角色被拒绝；路径编码、双斜杠、`..`、改写头等不能绕过；未授权进程不能连接 Admin socket；公开进程不挂载 Admin socket。
4. Hydra v2.3.0 软件密钥模式下，`GET /admin/keys/{set}`、`GET /admin/keys/{set}/{kid}`、`POST /admin/keys/{set}` 和 `PUT` 类端点会向调用者返回包含私钥字段的 JWK（`ExcludeOpaquePrivateKeys` 只把 opaque 私钥转为公钥，软件私钥原样返回）。因此，仅做身份认证仍不等于防止私钥导出；必须由代理默认阻断这些读取/导出面，或在受控场景下做响应清洗，或采用经证明的非导出签名方案。

**边界：** “不可绕过”限定于网络与 API 调用面。拥有 Admin 宿主机 root、容器运行时控制权、代理控制权或 Hydra 进程控制权的攻击者可以绕过代理；这些属于主机/供应链/运行时入侵风险，需由分层防护和入侵检测处理，不能宣称已由 Admin API 设计消除。

#### Q2：Hydra v2.3 是否支持真正不可导出的外部签名密钥？

**结论：v2.3.0 存在原生的 PKCS#11 HSM 支持，可作为真正的不可导出签名路径，但受构建方式限制，且与当前 90 天常规轮换、旧公钥重叠保留要求不兼容；原生云 KMS/外部签名服务集成在 v2.3.0 中不存在。**

依据与设计结论：

1. **原生 HSM 路径确实存在：** `hsm/manager_hsm.go` 以 `//go:build hsm` 构建；使用 `crypto11` 连接 PKCS#11，生成 RSA 4096（RS256）、ECDSA P-256（ES256）、ECDSA P-521（ES512）密钥对；`GetKey` / `GetKeySet` 以 `cryptosigner.Opaque` 包装 HSM signer。Admin API 对 opaque 私钥调用 `ExcludeOpaquePrivateKeys`，只返回公钥。
2. **默认构建不含 HSM：** `hsm/manager_nohsm.go` 以 `//go:build !hsm` 构建；未启用 `hsm` 标签时，`NewContext` 直接 fatal，提示平台不支持。仓库中的 HSM 测试镜像使用 `go build -tags sqlite,hsm`；实际发行二进制是否带 `hsm` 标签必须在目标环境核验，不能假定默认镜像支持。
3. **与轮换要求冲突：** `hsm/manager_hsm.go` 的 `GenerateAndPersistKeySet` 在生成前调用 `deleteExistingKeySet(set)` 删除同一 key set 的全部现有密钥，随后只生成一把新密钥；`AddKey`、`AddKeySet`、`UpdateKey`、`UpdateKeySet` 均返回 `ErrPreGeneratedKeys`。因此，通过 v2.3.0 原生 HSM 路径无法实现“旧公钥继续留在 JWKS、新旧密钥重叠”的常规轮换；创建新密钥即替换旧密钥，旧密钥签发的未过期 Token 会立即失败。
4. **软件回退风险：** `jwk/manager_strategy.go` 中，`GetKey` / `GetKeySet` 在 HSM 返回 `NotFound` 时会回退到数据库软件密钥管理器；若启用 HSM 后数据库仍留有旧软件密钥，可能静默回退到软件密钥，破坏“仅 HSM 持有私钥”的保证。迁移到 HSM 必须清除或禁止数据库旧密钥，并验证回退行为；这是设计前置条件，不是已实现控制。
5. **当前没有原生云 KMS/外部签名集成：** v2.3.0 源码中未发现 AWS KMS、GCP KMS、Azure Key Vault、HashiCorp Vault Transit 等原生 KeyManager。接入这些服务需要自定义 KeyManager、代码改造或版本升级，属于“非原生/需改造”，不能作为 v2.3.0 现成能力。
6. **数据库加密不是 HSM：** `secrets.system` 的数据库静态加密只保护磁盘上的密钥记录；软件模式下签名进程仍需解密私钥，Admin API 仍可返回私钥。不得把数据库加密包装为 HSM 或“不可导出”方案。

**结论边界：** 若将“私钥不可导出”设为硬要求，则候选只剩“v2.3.0 原生 PKCS#11 HSM（需接受或改造单密钥轮换限制）”或“自定义外部签名/升级版本（未验证、超出原生范围）”。若同时坚持 `D-04` 的平滑轮换和旧 Token 可用性，原生 HSM 路径当前不满足，需要 Owner 在后续决策中选择优先级或授权改造评估。

#### Q3：旧公钥删除闸门如何获得可信证据？

**结论：以“全量 RS 清单 + 实际生效缓存上限 + 可验证刷新证据 + 有效 Token 窗口 + 审批记录”为准；仅等待时间或仅发送通知不能作为删除依据。**

最低保留时间沿用 `D-04`：

\[
T_{\text{keep,min}} = 300\text{s（Token 最大有效接受窗口）} + C_{\text{RS,max}}\text{（全部 RS 实际生效的 JWKS 缓存上限）} + 300\text{s（建议操作余量）}
\]

- `300s` Token 窗口对应已决参数 `TTL=270s + skew=30s`；额外 `300s` 是 `D-04` 采纳的保守运维管理余量，不属于 `Q10d` 协议参数，也不是 PoC 证明的协议要求。
- `C_RS,max` 取全部 RS 实例实际生效缓存上限的最大值；存在 `600s` 配置就按 `600s`；配置不一致或未知时按实际最大上限/硬上限计算，不得按最小值估算。
- 保留时间从切签时刻 `t0`（旧密钥停止签发新 Token 的时刻）起算，不是旧密钥创建时刻。
- 删除前必须取得：全量 RS 清单与配置快照、逐实例刷新证据或超过最大缓存 TTL 的证明、旧公钥在 JWKS 中的在期检查、Token 最大有效窗口核对、无仍需旧公钥验证的未过期 Token 的确认、安全负责人复核、常规轮换的 Owner 批准，以及删除前后 JWKS 快照。
- “从 JWKS 下架旧公钥”不等于即时撤销。RS 已缓存的旧公钥在缓存有效期内仍可能接受旧 `kid` 伪造 Token；发送刷新通知不等于所有 RS 已刷新。无法取得刷新证据时，不得将闸门标记为通过，只能按最大实际缓存上限计算残余窗口，并由 Owner 决定是否接受或延迟删除。
- 紧急泄露场景按 `D-06` 事件流程另行决策和留证，不得以常规保留窗口为由延迟止损；也不得把本流程与 `K1` 的 `client_secret` 撤销/过期问题混淆。

### 0.2 设计基线摘要（均待后续授权与验证）

| 主题 | 建议基线 | 状态 |
|---|---|---|
| Admin 部署 | 拆分 `serve public` 与 `serve admin`；Admin 仅 Unix socket，无 TCP 管理端口，不发布容器端口 | `PROPOSED_NOT_IMPLEMENTED` |
| Admin 入口 | 管理区 mTLS 认证代理 + 默认拒绝的角色授权 + 路径规范化 + 全量元数据审计 + 敏感响应保护 | `PROPOSED_NOT_IMPLEMENTED` |
| 私钥导出面 | 软件模式默认阻断 `GET /admin/keys*`；生成/导入响应必须清洗或仅 break-glass；不把认证当作防导出 | `PROPOSED_NOT_IMPLEMENTED` |
| 轮换 | `90 天` 管理周期；创建新密钥即切签（`t0`）；旧公钥按 `D-04` 公式保留并通过删除闸门后删除 | 管理规则 `OWNER_DECIDED_NOT_EFFECTIVE`；操作 `PROPOSED_NOT_IMPLEMENTED` |
| HSM/KMS | 不采购、不部署；原生 PKCS#11 HSM 仅建议在隔离实验室验证；原生 HSM 与平滑轮换冲突，需 Owner 决策 | 评估完成；实施 `NOT_GRANTED` |

## 1. 范围、方法与只读证据

### 1.1 范围与假设

- 对象为 Ory Hydra v2.3.0 的 Admin API、JWT/ID Token 签名密钥和 RS 侧 JWKS 缓存，不覆盖 `Q5` 认证存储、`Q8c` RS 验签实现或 AS 最终选型。
- 涉及两类密钥集：`hydra.openid.id-token`（OIDC ID Token 签名）和 `hydra.jwt.access-token`（OAuth2 JWT Access Token 签名；仅在启用 JWT access token 时使用）。两者均可能通过公开 `/.well-known/jwks.json` 广播。
- 算法沿用 `Q10d` 已决基线 `RS256`；本文不修改 `TTL=270s + skew=30s`、JWKS 缓存 `300s`/上限 `600s`、未知 `kid` 单次刷新冷却 `30s`、`fail-closed` 等已决参数。
- 所有目标环境部署细节（进程拆分、代理产品、日志设施、RS 清单）均为设计建议，未实施、未验证。

### 1.2 只读技术核查记录（Hydra v2.3.0 源码与官方文档）

核查方式：本地临时下载的 Hydra v2.3.0 源码只读检索与阅读；未构建、未启动、未安装；同时参考 Ory 官方文档作为背景，不作为 v2.3.0 行为唯一依据。源码路径为核查时临时目录，不是交付物。

| 编号 | 源码/配置位置 | 核查事实 | 设计影响 |
|---|---|---|---|
| `EV-S01` | `cmd/server/handler.go` `setup`（约 191–305 行）、`RunServeAdmin`（约 80–111 行）、`RunServePublic`（约 113–144 行）、`RunServeAll`（约 146–189 行） | Admin 中间件仅有 semconv、访问日志、Prometheus、metrics；无认证/授权。`serve public` 仅启动 public 监听，`serve admin` 仅启动 admin 监听，`serve all` 同时启动两者 | 必须由部署架构和认证代理提供认证/授权；支持拆分 public/admin 进程作为推荐基线 |
| `EV-S02` | `internal/config/config.yaml` §serve.admin（约 145–157 行）；`.schema/config.schema.json` `serve.admin`（约 399–407 行） | `serve.admin.host` 默认 `localhost`，端口默认 `4445`；支持 `unix:/path/to/socket`，并可配置 socket owner/group/mode | Admin 可以只用 Unix socket；不能把 loopback 或端口分离本身当作认证 |
| `EV-S03` | `driver/registry_sql.go` `RegisterRoutes`（约 325–338 行）；`jwk/handler.go` `SetRoutes`（约 59–72 行） | Admin 与 public 路由分别注册；JWKS 管理路由为 `GET/POST/PUT/DELETE /admin/keys/{set}` 及 `/{kid}`；公开 JWKS 为 `GET /.well-known/jwks.json` | 公开入口只需公开 JWKS；Admin keys 路由必须与公开入口完全隔离 |
| `EV-S04` | `jwk/handler.go` `getJsonWebKey`（约 167–179 行）、`getJsonWebKeySet`（约 213–224 行）、`createJsonWebKeySet`（约 290–305 行）、`setJsonWebKeySet`（约 342–357 行）、`adminUpdateJsonWebKey`（约 400–415 行）；`jwk/helper.go` `ExcludeOpaquePrivateKeys`（约 124–134 行） | Admin 读取、创建、更新端点统一使用 `ExcludeOpaquePrivateKeys`：opaque（HSM）私钥被转为公钥，普通软件私钥原样返回。软件模式下这些端点可向调用者返回含 `d`、`p` 等字段的私钥 JWK。`POST` 创建后返回 key set；`PUT` 回显输入 key/key set | 软件模式 Admin keys 端点具有“私钥导出/注入”性质；必须默认阻断并在代理层保护响应，或仅 break-glass；不能宣称 v2.3.0 原生已隐藏私钥 |
| `EV-S05` | `.schema/config.schema.json` 关键词检索；`driver/config/provider.go`（HSM 常量约 38–43、616–642 行） | schema 中未检索到 `expose_private` 或 `admin_api` 配置；存在 `hsm.enabled/library/slot/token_label/pin/key_set_prefix` | v2.3.0 没有可依赖的“隐藏 Admin 私钥响应”开关；当前 Ory 文档中较新版本的 `jwks.admin_api.expose_private_keys` 需在版本升级评估中另行验证 |
| `EV-S06` | `jwk/jwt_strategy.go` `getKeys` / `getPrivateKey`（约 42–82 行）；`jwk/helper.go` `FindPrivateKey`（约 96–103 行）；`persistence/sql/persister_jwk.go` `GetKeySet`（约 167–180 行） | 数据库实现按 `created_at DESC` 返回密钥；`FindPrivateKey` 取第一个非公钥密钥。新增密钥后最新的私钥成为签名密钥 | 软件模式下没有“先发布公钥、后切签”的原生两阶段状态；创建/导入新密钥即立即切签，`t0` 应按新密钥提交/生效时刻记录。旧密钥仍留在集合中用于验签 |
| `EV-S07` | `jwk/handler.go` `discoverJsonWebKeys`（约 97–129 行）、`GetOrGenerateKeys`（约 46–78 行） | 公开 JWKS 端点或签名路径发现 key set 不存在/为空时会调用 `GenerateAndPersistKeySet` 自动生成密钥 | 密钥生成不局限于 Admin API；空库、误删 key set 或首次公开访问可能触发自动生成，必须在生命周期和验收中控制与告警 |
| `EV-S08` | `hsm/manager_hsm.go`（`//go:build hsm`，约 4–5、63–120 行）；`hsm/manager_nohsm.go`（`//go:build !hsm`，约 4–6、35–37 行）；`.docker/Dockerfile-test-hsm` | HSM 支持受 `hsm` 构建标签控制；PKCS#11 通过 `crypto11`；支持 RS256（RSA 4096）、ES256、ES512；不支持 HS256/HS512/EdDSA。默认 `!hsm` 构建启动 HSM 会 fatal；测试镜像使用 `-tags sqlite,hsm` | 原生 HSM 是可选构建能力，不是默认二进制必然具备；目标环境可用性 `UNVERIFIED` |
| `EV-S09` | `hsm/manager_hsm.go` `GenerateAndPersistKeySet`（约 63–120 行）、`deleteExistingKeySet`（约 323–334 行）、`AddKey/AddKeySet/UpdateKey/UpdateKeySet`（约 236–250 行） | 生成新密钥前先删除同一 key set 的全部已有密钥；预生成密钥导入/更新返回 `ErrPreGeneratedKeys`；`GetKeySet` 返回 HSM 密钥集合，使用 `cryptosigner.Opaque` | 原生 HSM 单 key set 只保留一把生成密钥；无法通过 Admin API 做双密钥重叠轮换，旧 Token 会随替换失效；与 `D-04` 旧公钥保留要求冲突 |
| `EV-S10` | `jwk/manager_strategy.go` `GetKey`/`GetKeySet`/`DeleteKey`/`DeleteKeySet`（约 73–133 行）；`AddKey`/`UpdateKey`（约 45–71 行） | `GenerateAndPersistKeySet` 始终走 HSM；但 `GetKey`/`GetKeySet` 在 HSM 返回 `NotFound` 时回退软件 key manager；`Add/Update` 走软件 key manager | 启用 HSM 时若数据库仍有旧软件密钥，可能静默回退到软件密钥；且 `PUT` 写入软件库后，在 HSM 集合存在时可能不被 `GetKeySet` 返回。迁移前后必须清理并验证，不能假定 HSM 模式天然隔离 |
| `EV-S11` | `go.mod` / `hsm/manager_hsm.go` / 源码检索 | v2.3.0 原生 HSM 仅见 PKCS#11/crypto11；未发现云 KMS 或 Vault Transit 原生 KeyManager | 云 KMS/HSM、Vault Transit 等需要代码改造或升级；不属于 v2.3.0 现成能力 |
| `EV-S12` | `hsm/manager_hsm.go` 中 `GetKey`/`GetKeySet`（约 122–160 行）；`jwk/helper.go` | HSM 密钥以 opaque signer 返回，不含原始私钥材料；Admin API 对 opaque 私钥只返回公钥；HSM PIN 通过 `hsm.pin` 配置，需按密钥材料保护 | 在构建/属性/非导出验证成立时，HSM 路径可满足签名密钥不出 HSM；但 PIN 管理和 HSM 可用性是新的关键控制面 |

**只读核查的覆盖限制：** 以上为静态源码/配置核查，没有在目标 HSM 或实际部署环境中运行；所有“HSM 实际不可导出”“代理不可绕过”“缓存刷新证据可得”等结论仍须由 WP-05 的验收测试证明。

### 1.3 状态标记

- `OWNER_DECIDED`：Owner 已在 `OD-Q3A-02` 决策记录中决定；不自动等于控制已生效或实施已授权。
- `PROPOSED_NOT_IMPLEMENTED`：本文设计建议，尚未实施。
- `PROPOSED_NOT_APPROVED`：待 Owner 决策的建议。
- `UNVERIFIED`：尚未在目标环境或隔离环境验证。
- `NOT_GRANTED`：未获授权。

## 2. WP-01 Admin API 安全设计

### 2.1 威胁模型与安全目标

保护对象：Hydra Admin API 的全部管理能力，尤其是 JWT 签名密钥的读取/生成/导入/更新/删除、OAuth2 Client 管理、登录/同意请求处理、Token introspection 与 session 管理。

主要威胁：

1. 公网或业务网直接访问 Admin 监听（默认 `4445` 或误发布端口）；
2. 通过公开入口路径重写、代理配置错误或同端口/同主机混布绕过 Admin 隔离；
3. 无凭证、共享长期凭证、凭证泄露或越权角色调用管理操作；
4. 有权限的调用者通过 `GET/POST/PUT /admin/keys*` 获取或注入软件私钥；
5. 代理访问日志、Hydra 日志、错误响应或审批记录泄露私钥、Token、Client Secret；
6. 内部人员或攻陷的运维终端绕过变更审批执行密钥操作；
7. 主机 root、进程注入、容器逃逸或供应链入侵（本文只能降低和检测，不能宣称消除）。

安全目标：默认拒绝、强制身份认证、最小权限、管理面与公开面隔离、私钥不因日常管理操作暴露、所有敏感操作可追溯且不可由同一执行账号静默删除、关键能力失败时 fail-closed。

### 2.2 信任边界图

```mermaid
flowchart TB
  subgraph Z1["Z1 不可信区：公网 / 业务网络"]
    U["业务客户端 / 用户"]
    ATT["攻击者 / 未授权进程"]
  end

  subgraph Z2["Z2 AS 运行区（受限）"]
    PUB["Hydra Public 进程\nserve public\n公开 OIDC / Token / /.well-known/jwks.json"]
    DB[("Hydra 数据库\n软件密钥记录 / 运行状态")]
  end

  subgraph Z3["Z3 管理区（强控制）"]
    OP["授权管理员工作站\n持有 mTLS 客户端证书"]
    PROXY["认证代理 / 策略执行点\nmTLS 认证 + RBAC + 路径规范化\n审计 + 敏感响应保护"]
    ADM["Hydra Admin 进程\nserve admin\n仅 Unix socket，无 TCP 管理端口"]
    BRK["Break-glass 工作站\n按事件启用、限时凭证"]
  end

  subgraph Z4["Z4 密钥保护边界（评估 / 未实施）"]
    KMS["HSM / KMS / 外部签名\nPKCS#11 或自定义 KeyManager"]
  end

  subgraph Z5["Z5 独立审计区"]
    LOG["只追加日志存储 / WORM\nOwner 可读，运维不可改"]
    ALERT["告警与值班通道\nOwner 可见"]
  end

  U -->|"HTTPS 公开入口，仅公开路由"| PUB
  ATT -.->|"应不可达 / 超时"| ADM
  ATT -.->|"应被拒绝"| PROXY
  OP -->|"mTLS 管理入口"| PROXY
  BRK -.->|"限时 break-glass，单独告警"| PROXY
  PROXY -->|"本地 Unix socket，组权限"| ADM
  PUB -->|"软件模式：读取私钥签名"| DB
  ADM -->|"软件模式：管理软件密钥"| DB
  PUB -.->|"HSM 路线：opaque 签名句柄"| KMS
  ADM -.->|"HSM 路线：PKCS#11 密钥管理"| KMS
  PROXY -->|"元数据审计，禁止密钥正文"| LOG
  LOG --> ALERT
  PROXY -.->|"敏感操作 / 认证失败告警"| ALERT

  classDef proposed fill:#fff7e6,stroke:#d48806,stroke-dasharray: 5 3;
  classDef blocked fill:#fff1f0,stroke:#cf1322;
  class PROXY,LOG,ALERT proposed;
  class ADM blocked;
```

> 图例：实线为主要访问路径；虚线为评估路线、建议控制或告警。黄色虚线框为尚未实施的设计组件；红色 Admin 框表示必须被隔离和保护的监听。图中不表示网络已有相应配置。

### 2.3 部署与网络边界基线（建议）

1. **进程角色拆分：** 在目标部署中分别运行 `hydra serve public` 与 `hydra serve admin`，共享同一数据库和同一套密钥配置；Admin 进程不提供任何公开业务路由，Public 进程不启动 Admin 监听。若因运维原因必须使用 `serve all`，仍须满足以下 Admin 边界要求，并作为偏离基线记录理由和风险。
2. **Admin 监听：** 建议 `serve.admin.host: unix:/run/hydra-admin/admin.sock`，目录由专用组 `hydra-admin` 管理（目录权限建议 `0750`，socket 建议 `hydra:hydra-admin 0660`，具体值以实际运行时验证为准）；不配置 `0.0.0.0`、不发布容器/host 端口 4445、不将 Admin 端口加入任何 Service/LoadBalancer。若确需 TCP，仅绑定专用管理接口/loopback，并由网络策略限制为仅认证代理来源，同时强制 TLS；不得把 loopback 绑定当作身份认证。
3. **管理入口：** 唯一入口为管理区认证代理（如支持 mTLS 客户端证书校验和细粒度策略的反向代理/网关）。代理监听与公开入口分离（独立管理域名/端口/监听器/网络），不接受公网 Ingress 路由。建议使用 mTLS 客户端证书身份（工作负载可用 SPIFFE/内部 CA 证书；人员使用受管终端证书），不使用共享长期 bearer token。
4. **网络策略：** 默认拒绝南北向和东西向访问 Admin 进程；只有认证代理可建立到 Admin socket/管理地址的连接；公开 Pod/网络无法路由到管理区。管理区不得通过 hostPath 等方式把 Admin socket 暴露给其他容器。
5. **代理失败模式：** 代理启动失败、证书校验组件失败、授权策略不可用时必须 fail-closed（拒绝转发）；不能配置 `auth_request` 失败放行或可选的“旁路路径”。
6. **CORS：** Admin 入口关闭 CORS（v2.3.0 配置默认示例允许 CORS，不应沿用）；管理调用只来自受控 CLI/自动化。
7. **公网入口隔离：** 公开 Ingress/反向代理只允许公开 AS 路径（`/oauth2/*`、`/userinfo`、`/.well-known/*`、健康检查等必要端点）；显式拒绝 `/admin`、`/admin/*` 及编码/大小写/双斜杠变体，禁止路径重写到 Admin。

### 2.4 认证、授权与最小权限（建议）

代理以 mTLS 客户端证书作为身份源，证书 SAN/SPIFFE ID 映射到唯一主体；每个主体绑定角色。代理从零信任出发对每个请求执行“身份有效 → 角色允许 → 方法与路径精确匹配 → 资源范围允许 → 审计写入成功”后才转发；任何一步失败返回 401/403，不把请求转发到 Hydra。

**建议角色矩阵（初始基线，实施前须按 v2.3.0 路由表生成精确白名单，禁止 `/admin/*` 通配）：**

| 角色 | 建议身份 | 允许范围 | 明确禁止 / 说明 |
|---|---|---|---|
| `monitor-reader` | 监控工作负载 mTLS 身份 | `GET /health/*`、`GET /version`，必要时只读 `/admin/metrics/prometheus` | 禁止 keys、clients、oauth2 管理端点；metrics 如含敏感信息需单独评审 |
| `login-consent-svc` | 登录/同意应用工作负载身份 | 仅精确匹配登录/同意流程所需的 `/admin/oauth2/auth/requests/*` 等路由 | 禁止 keys、clients、introspection、删除 Token；不得因业务需要赋予 keys 权限 |
| `client-admin` | 客户端管理角色（可与 `IQ-11` 流程对接，但审计分账） | 仅 `/admin/clients` 及经批准的 client 子路由 | 禁止任何 keys 路由；不得共享运维密钥账号 |
| `token-introspection-client` | 确需 introspection 的内部服务身份 | 仅精确的 introspection 路由（如保留该路径） | 禁止 keys、clients、删除/轮换；是否必须走 Admin introspection 需在 AS 设计中确认，不能用它替代 Q8c |
| `key-custodian` | 签名密钥保管/执行角色（软件模式下须同时满足响应保护条件） | 仅获批轮换窗口内的 `POST /admin/keys/{set}`；按需允许读取清洗后的公钥信息 | 禁止 `PUT` 导入/替换、禁止 `DELETE`、禁止读取含私钥的原始响应；未完成响应保护验证前该角色不得启用 |
| `key-deletion-operator` | 旧公钥删除执行角色 | 仅已通过删除闸门并关联变更单的 `DELETE /admin/keys/{set}/{kid}` | 禁止创建/读取/导入；每次删除单独审批、单独告警；`DELETE /admin/keys/{set}` 整集删除默认禁止 |
| `break-glass` | 限时、单独签发的应急证书（默认禁用） | 仅在 Owner 明确授权的事件窗口内开放所需的最小端点 | 每次启用触发最高级别告警；响应正文不入日志；事件后立即吊销并复核；不得作为日常运维角色 |

**代理策略细节：**

- 精确匹配规范化后的路径和方法；拒绝包含 `..`、编码斜杠 `%2f/%5c`、双斜杠、分号路径参数、异常大小写和超长路径的请求，不依赖后端二次规范化。
- 丢弃客户端传入的 `X-Forwarded-*`、`X-Original-URL`、`X-Rewrite-URL`、`X-Admin-*` 等身份/重写头，由代理重新生成可信的追踪头；禁止通过 Host 头路由到 Admin。
- 设置请求体大小上限、连接/读取超时和速率限制；对 keys 管理端点使用最小化请求体限制。
- 只记录元数据日志，不记录请求/响应正文、`Authorization`、Cookie、私钥 JWK 字段或完整证书；日志写入独立于 Hydra/运维主机权限的只追加存储。

**Admin keys 端点风险与默认策略（基于 v2.3.0 源码）：**

| 端点 | v2.3.0 软件模式行为 | HSM 模式行为 | 建议默认策略 |
|---|---|---|---|
| `GET /admin/keys/{set}`、`GET /admin/keys/{set}/{kid}` | 返回 key set/key，含软件私钥字段（`ExcludeOpaquePrivateKeys` 不剥离普通私钥） | HSM opaque 私钥转为公钥返回 | 默认全部拒绝；不得作为日常巡检接口（公钥巡检使用公开 JWKS）。仅在 HSM 验证通过后可另设只读公钥角色；软件模式仅 break-glass |
| `POST /admin/keys/{set}` | 生成新密钥并立即成为签名密钥；响应含 key set（软件私钥可被调用者看到） | 生成新密钥前删除同 set 旧密钥；响应仅含 opaque 公钥 | 软件模式仅 `key-custodian` 在审批窗口内使用，且必须经响应清洗后才能返回；未验证清洗前仅 break-glass。HSM 模式不用于常规轮换（见 WP-04） |
| `PUT /admin/keys/{set}`、`PUT /admin/keys/{set}/{kid}` | 导入/更新并回显 key/key set；可写入或替换私钥；整集 `PUT` 会删除原 set 后写入 | `Add/Update` 走软件 key manager，可能写入数据库并形成回退/不一致风险 | 默认全部拒绝；仅 break-glass 且 Owner 逐次授权；HSM 模式下默认禁用并需验证 |
| `DELETE /admin/keys/{set}/{kid}` | 删除指定密钥；无内置删除闸门 | 删除 HSM 中对应密钥；无回滚 | 仅 `key-deletion-operator` 在删除闸门通过后执行；常规轮换与紧急事件分别记录 |
| `DELETE /admin/keys/{set}` | 删除整个 key set；随后公开 JWKS/签名路径可能触发自动生成新密钥 | 删除该 set 全部 HSM 密钥 | 默认禁止；仅 break-glass 且需明确灾难恢复方案；不允许作为轮换手段 |

### 2.5 防绕过设计要点

1. **网络层：** Admin 进程不暴露任何公网/业务网可达端口；容器不 `EXPOSE`/不发布 4445；Kubernetes 不创建指向 Admin 的 Service；NetworkPolicy 仅允许代理到 Admin（若使用 TCP）或无需网络入口（Unix socket）。防火墙默认拒绝管理区入站。
2. **主机/进程层：** Admin socket 目录权限仅允许 Hydra 运行用户和代理运行用户/组；公开进程容器不挂载该目录；代理与 Admin 分属最小权限账号，不以 root 运行；禁止其他业务 sidecar 共享 PID/文件系统命名空间。
3. **应用层：** 公开 Hydra 进程只跑 `serve public`；公开路由表不含 `/admin/*`；如果使用 `serve all`，必须在代理/Ingress 层拒绝 `/admin/*` 并额外验证直接访问 4445 不可达。
4. **代理层：** 认证先于路由；没有“内网跳过认证”分支；拒绝所有未在精确白名单中的方法和路径；拒绝使用 `X-Forwarded-*` 决定身份或后端；代理管理接口本身不暴露给业务网。
5. **验证要求：** 必须执行 WP-05 中的 `T-01`～`T-07` 负向测试；未取得测试证据前，不得对外宣称“不可绕过”。

### 2.6 私钥导出面与响应保护设计

v2.3.0 的事实约束：软件密钥模式下 Admin keys 读取/创建/更新端点会返回私钥字段；v2.3.0 没有 `jwks.admin_api.expose_private_keys` 或等价配置。因此设计必须选择下列路线之一，不能在文档中假定原生已隐藏：

- **路线 A（推荐用于软件密钥模式）：代理默认阻断 + 受控响应清洗。** 默认拒绝所有 `GET /admin/keys*`；`POST /admin/keys/{set}` 仅向 `key-custodian` 开放于审批窗口，代理在返回前解析并剥离 `d`、`p`、`q`、`dp`、`dq`、`qi`、`oth` 等私钥字段，只返回公钥与元数据；若响应格式异常、非 JSON 或流式边界无法可靠清洗，代理必须拒绝整个响应并告警（fail-closed）。代理不得记录原始响应正文。该清洗实现与流式/大响应/错误响应行为必须由 `T-08` 验证；未验证前视为未控制。
- **路线 B（仅 break-glass）：** 不提供日常读取/生成接口；所有 keys 读取、创建、导入仅通过限时 break-glass 工作站执行，明确视为私钥导出事件，按 `ADM-07` 逐次审批、记录和告警。此路线不满足“日常运维不接触私钥”的目标，只作为过渡或事件处置。
- **路线 C（升级/替代评估）：** 评估升级到支持隐藏私钥响应开关或具备更好 HSM 轮换能力的 Hydra 版本，或采用外部签名方案。该路线超出 v2.3.0 现状，必须在独立评估中验证，不作为当前基线。

此外，`EV-S07` 表明公开 JWKS 或签名路径在 key set 缺失时会自动生成密钥；因此必须把“key set 预置/启动顺序”作为操作控制：在公开入口开放前完成经批准的密钥初始化；对公开 JWKS 的 `kid` 变化设置监控告警；禁止通过删除整个 key set 触发自动重建来实现轮换。

### 2.7 审计与告警（接口给 WP-03）

认证代理是 Admin API 审计的权威记录点，至少记录：`event_id`、UTC 时间、主体身份（证书 SAN/SPIFFE）、源地址、目标环境、HTTP 方法、规范化路径、目标资源（set/`kid`/client id，如有）、动作、决策结果、状态码、请求 ID、变更单号、break-glass 标记。禁止记录请求/响应正文、`d/p/q/dp/dq/qi/oth`、Token、client secret、`Authorization`、Cookie。

敏感操作（keys 的读/创建/导入/更新/删除、整集删除、break-glass 使用、Admin 策略变更）应触发实时告警并写入与运维账号隔离的只追加存储；告警通道至少 Owner 可见。具体事件、级别和保存要求见 §4.3。

## 3. WP-02 JWT 签名密钥全生命周期设计

### 3.1 密钥集、算法与责任

- 密钥集：`hydra.openid.id-token`、`hydra.jwt.access-token`（如启用）；每个集合独立建账、独立轮换，不共用 `kid` 台账。
- 算法：沿用 `Q10d` 的 `RS256`；不因本设计引入 ES/HS 算法变更。HSM 路线若未来选用，原生支持 RS256（RSA 4096）、ES256、ES512，不支持 HS256/HS512/EdDSA；算法选择需另行决策，不改变既有 Q10d。
- 责任模型：`KM-2`（Owner 目标决策，尚未 EFFECTIVE）：Owner 保留最终批准责任；安全负责人负责策略、轮换/保留规则、删除复核与审计；运维负责环境、执行、留存证据。当前 `wuxiaoxian` 兼任现实按 `D-02` 如实记录，不宣称独立双人控制。

### 3.2 密钥生命周期状态（外部台账逻辑）

Hydra v2.3.0 本身没有“待激活/已退休”等状态字段；下列状态由外部 `kid` 台账和工单记录表达，不表示 Hydra 内置状态机：

| 状态 | 含义 | 进入条件 | 允许操作 |
|---|---|---|---|
| `PLANNED` | 计划轮换或新建 | 已批准轮换计划/首次初始化计划 | 不生成密钥；核对 RS 就绪与保留策略 |
| `ACTIVE` | 当前签名密钥 | 新密钥创建/导入并开始签名（软件模式创建即生效）；记录 `t0`/启用时间 | 签发 Token；公钥发布在 JWKS |
| `RETIRING` | 已停止签发新 Token 的旧密钥 | 新密钥生效，旧密钥不再用于签发；记录 `t0` | 公钥继续保留并在 JWKS；禁止删除直到闸门通过 |
| `REMOVED` | 旧公钥已从 Hydra JWKS 移除 | 删除闸门通过并执行 `DELETE`；记录删除时刻 | 仅保留审计和公钥快照；存在 RS 缓存残余风险 |
| `DESTROYED` | 私钥材料已不可恢复 | 软件库/备份按保留期清理，或 HSM 密钥销毁 | 仅保留公开元数据；禁止用于验签/签名 |

### 3.3 常规轮换流程（软件密钥模式，建议）

`90 天` 管理周期来自 `D-04`，属于待落实的管理规则，不是协议参数。软件模式流程：

1. **计划与预检（PLANNED）：** 安全负责人确认当前 key set、算法、当前 `kid`、全部 RS 清单与缓存上限、有效 Token 窗口、公网 JWKS 可用性；确认全部 RS 对未知 `kid` 的刷新策略（`Q10d`：单次刷新冷却 30s、`fail-closed`）已在实施设计中验证；准备轮换工单和回滚方案。
2. **准备新密钥：** 在批准的变更窗口，通过受控入口调用 `POST /admin/keys/{set}` 生成新密钥。注意：v2.3.0 没有“仅发布但不激活”的原生状态，新密钥创建后按 `created_at DESC` 立即成为签名密钥；因此 **`t0` 取新密钥提交/生效时刻**，而不是另设的后续切签时刻。代理必须保护创建响应，运维不得接收原始私钥字段。
3. **切签验证：** 验证新签发 Token 的 `kid` 为新 `kid`；验证旧 `kid` 的未过期 Token 仍可验证；确认公开 JWKS 同时包含新旧公钥且无 `d/p` 等私钥字段；记录 `t0`、新旧 `kid` 和 JWKS 快照。
4. **观察：** 在 `300s` Token 有效窗口内检查验证成功率、未知 `kid` 刷新、异常错误率；确认新旧公钥在 JWKS 中；更新台账为 `ACTIVE`/`RETIRING`。
5. **保留与到期核验：** 旧密钥在整个保留期内继续留在 key set；按 §3.4 公式计算 `T_keep,min`，从 `t0` 起算。不得因“新密钥稳定”提前删除。
6. **删除闸门与执行：** 满足 §3.4 全部条件后，由 `key-deletion-operator` 调用 `DELETE /admin/keys/{set}/{kid}`，记录删除时刻、响应和 JWKS 前后快照；状态更新为 `REMOVED`。
7. **归档与复核：** 归档工单、`kid` 台账、审批、缓存证据、日志和复核结论；与 `IQ-11` 的 `client_secret` 轮换记录分开存档。

**回滚说明：** 软件模式下旧公钥是公开材料，删除前应保存旧公钥 JWK 快照（不含私钥）以便必要时重新发布以恢复验签；该回滚能力需在隔离环境验证（`PUT` 语义和代理策略），本文不宣称已可用。HSM 原生模式下旧公钥随 key set 删除，`GetKeySet` 只返回 HSM 集合，数据库回写旧公钥不会自动合并到 JWKS，因此原生 HSM 缺少同等回滚能力（见 WP-04）。

### 3.4 旧公钥保留与删除闸门（基于 D-04）

**保留公式：**

\[
T_{\text{keep,min}} = 300\text{s（Token 最大有效接受窗口）} + C_{\text{RS,max}}\text{（全部 RS 实际生效的 JWKS 缓存上限）} + 300\text{s（建议操作余量）}
\]

- 例：全部 RS 最大缓存上限为 `300s` → 最低保留 `900s`；任一 RS 允许 `600s` → 最低保留 `1200s`。
- 公式是 `D-04` 采纳的管理控制下限，不替代风险评估和 Owner 批准；PoC 约 `1213s` 仅是该次实测值，不得固化为通用参数。
- `t0` 定义为旧密钥停止签发新 Token 的时刻（软件模式即新密钥生效时刻）；保留时间从 `t0` 起算。

**删除闸门（两阶段检查）：**

**阶段 A——删除前审批与预检：**

- [ ] 已记录旧密钥停止签发的 `t0`、新密钥 `kid`、密钥集和算法；
- [ ] 已核对当前最大有效 Token 接受窗口不超过 `300s`（`TTL=270s + skew=30s`），且对两个 key set 分别确认；
- [ ] 已建立全部 RS 清单：实例/服务 ID、配置文件或生效值、缓存上限、unknown `kid` 刷新策略、负责方、取证时间；
- [ ] 已确认 `C_RS,max`（含是否存在 `600s` 配置）；有未知项时按最大实际上限/硬上限取值，不得按最低值估算；
- [ ] 已核算 `T_keep,min` 并确认 `t_now − t0 ≥ T_keep,min`；
- [ ] 已确认无仍需旧公钥验证的未过期 Token，或已记录并接受例外；
- [ ] 已确认旧公钥仍出现在公开 JWKS 且无意外提前删除；已保存删除前 JWKS 快照和旧公钥 JWK（仅公钥）；
- [ ] 常规轮换已留存安全负责人复核与 Owner 批准；紧急事件有 Owner 单独授权和事件记录；
- [ ] 已确认删除后 RS 刷新触发机制可用（通知/自动刷新/受控探针），并记录预期刷新时限。

**阶段 B——删除后刷新确认与收尾：**

- [ ] 执行 `DELETE` 后记录删除时刻、操作者、`kid`、返回状态；保存删除后 JWKS 快照；
- [ ] 逐 RS 取得删除后的 JWKS 拉取/刷新证据（日志、指标或受控探针），确认旧 `kid` 不再被解析；仅“通知已发送”不算证据；
- [ ] 对未取得刷新证据的 RS，按从删除时刻起的实际最大缓存上限计算残余窗口；在窗口结束前持续视为“旧公钥仍可能被接受”，不得宣称已彻底清除；
- [ ] 若删除后出现旧 Token 验证异常，软件模式评估重新发布旧公钥回滚（需验证），HSM 模式按事件处理并记录无法回滚的可用性风险；
- [ ] 安全负责人复核证据并关闭工单；台账状态更新为 `REMOVED`，记录残余风险接受情况。

**闸门判定规则：**

1. 任一阶段 A 项缺失，不得执行删除；
2. 仅凭“已经等待足够时间”不能证明所有 RS 已刷新；没有逐 RS 证据时只能按最坏缓存上限等待并记录残余风险；
3. 紧急泄露场景以止损为先，但必须记录“JWKS 下架不等于即时撤销”的缓存残余窗口，并由 Owner 决定是否启用按 `kid` 拒绝、强制刷新或其他临时阻断措施；
4. 本闸门与 `K1` 的客户端凭据撤销/自然过期是不同问题，不共用证据、清单或结论。

### 3.5 备份与恢复设计（建议）

**软件密钥模式：**

- 数据库备份包含加密的私钥记录；`secrets.system`/密钥加密材料必须与数据库备份分开保存、分开授权、分开审计，禁止放在同一备份介质或同一访问域。
- 备份读取、恢复、介质销毁需审批和记录；恢复前确认目标环境和密钥集范围；恢复后校验：`kid` 台账一致、公开 JWKS 只含公钥、没有额外/未知密钥、新旧 Token 验证符合预期。
- 恢复演练必须在隔离环境进行，记录 RTO/RPO 实测；恢复后若发现旧备份密钥复活，按事件处理，不得直接暴露到生产 JWKS。

**HSM 模式（若未来采用）：**

- 私钥不可导出时，备份对象是 HSM 自身的安全备份/集群复制，不由 Hydra 数据库备份承担；需验证 HSM 备份的加密、访问控制、恢复演练和灾备切换。
- 迁移到 HSM 必须清理/禁用数据库旧软件密钥并验证 `ManagerStrategy` 回退行为，否则恢复场景可能回到软件密钥。

### 3.6 紧急泄露与退役（基于 D-06）

1. **发现与上报：** 任何 suspected 私钥泄露、Admin 越权、异常 `kid`/JWKS 变化或导出响应进入事件流程；安全负责人评估影响范围（key set、`kid`、签发时间、`aud`/client 范围、是否可能已被复制或缓存）。
2. **决策：** Owner 负责重大事件决策；安全负责人提出影响范围和技术方案；运维仅在明确授权下执行。本流程本身不构成生产密钥操作的预先授权。
3. **止损：** 经授权后停止受影响密钥签发（生成/切换到新密钥）、从 JWKS 下架受影响旧公钥、吊销/轮换相关管理员证书或凭证、必要时启用临时按 `kid` 拒绝/强制刷新（由 Owner 在事件响应方案中决定）；记录下架时刻和 RS 缓存残余窗口，不宣称即时撤销。
4. **验证与留证：** 保存事件前后 JWKS 快照、Admin 审计日志、代理日志、操作时间线、审批记录、受影响 Token/客户端范围；验证新密钥签发与旧 Token 过期行为；禁止覆盖/删除证据。
5. **事后复核：** Owner/安全负责人复盘根因、控制失效点、补偿控制和改进项；评估是否需要调整 `D-04` 窗口、Admin 策略或 HSM 路线。
6. **与 K1 区分：** 本流程不处理 `client_secret` 轮换；`K1` 的客户端凭据撤销/自然过期按原流程和清单处理。

### 3.7 `kid` 台账与审计分账

`kid` 台账最小字段：密钥集、`kid`、算法、用途、环境、生成时间、启用/切签时间 `t0`、旧公钥保留下限 `T_keep,min`、计划删除时间、实际删除时间、`C_RS,max` 取证引用、操作者、复核人、批准人、证据路径、状态。不得包含私钥明文、`d/p/q` 字段或 `secrets.system`。

JWT 签名密钥操作日志与 `client_secret` 轮换日志分账：独立存储路径/索引/保留策略，权限分离；不得用同一清单互相替代或合并统计。

## 4. WP-03 责任与审计设计

### 4.1 `KM-2` 目标责任矩阵（角色级，非人员分离声明）

| 活动 | Owner | 安全负责人 | 运维 | 独立审计/Reviewer |
|---|---|---|---|---|
| 制定/变更密钥管理政策、周期和保留公式 | 最终批准 | 起草、维护、解释 | 提供环境可行性输入 | 复核政策与证据一致性 |
| 常规轮换计划 | 批准 | 制定、核对 RS/Token 窗口 | 准备环境、执行预检 | 抽查 |
| 生成/发布/切签新密钥 | 批准窗口 | 复核参数与响应保护 | 在授权窗口执行 | 事后抽查日志 |
| 旧公钥保留与删除闸门 | 常规删除批准；紧急事件决策 | 复核证据、确认残余风险 | 收集证据、执行删除 | 抽查删除记录 |
| 私钥读取/导出/break-glass | 逐次批准 | 评估必要性、监督 | 按授权执行 | 事后复核 |
| 备份/恢复演练 | 批准演练与恢复 | 制定验证要求 | 执行、保存记录 | 复核结果 |
| 紧急泄露事件 | 重大事件决策 | 影响范围、技术方案、定性 | 按明确授权执行、留证 | 事后复核 |
| 日志/告警/审计分账 | 月度/定期抽查 | 设计规则、调查异常 | 维护管道、保留日志 | 独立抽查 |
| KMS/HSM 评估与供应商责任 | 决定方向和采购边界 | 安全要求、责任边界评估 | 集成/运维可行性、成本输入 | 复核评估结论 |

> 当前实际人员可能由同一人（`wuxiaoxian`）兼任多个角色。上表为目标角色职责，不表示已经实现人员分离或独立双人控制；所有对外表述必须同时说明兼任现实和残余风险。

### 4.2 兼任补偿控制（基于 D-02，尚未落实）

1. **独立保存日志：** 代理和 Hydra 管理操作日志实时发送到独立账号/租户/项目中的只追加（对象锁/WORM）存储；运维管理账号无权删除或改写入库；Owner 保有读取权限与独立凭证。
2. **敏感操作实时告警：** keys 读取/创建/导入/更新/删除、整集删除、break-glass 使用、认证失败突增、非管理区来源、JWKS `kid` 变化向 Owner 可见通道告警；告警不能仅落在运维可静默的邮箱/群。
3. **分账审计：** JWT 签名密钥操作与 `client_secret` 轮换分账；Admin 管理操作与业务登录/同意日志分账；按密钥生命周期事件可完整追溯。
4. **Owner 抽查：** Owner 定期（建议至少每月及每次轮换后）抽查 Admin 操作日志、告警、删除闸门证据与 `kid` 台账一致性；抽查记录留档，不能只口头确认。
5. **账户与凭证：** 即使同一人兼任，也使用按角色区分的独立 mTLS 身份/证书，不共享长期通用管理员凭证；break-glass 证书单独保管并按次启用；所有证书可吊销、限期。
6. **限制与披露：** 以上均为补偿控制，不能消除同一人同时掌握策略、执行与日志访问权限的风险；在人员分离前，相关风险须在风险清单和 Owner 报告中如实披露。

### 4.3 审计事件与告警规则（建议）

| 事件 | 触发条件 | 建议级别 | 告警/处置 |
|---|---|---|---|
| `ADMIN_AUTH_FAILURE` | 无证书、证书无效/吊销、签名不匹配、来源不在管理区 | 中 | 阈值告警；突增升级；不记录证书私密内容 |
| `KEY_READ` | 任何 `GET /admin/keys*` 被允许或尝试 | 高 | 实时告警；默认拒绝时记录拒绝尝试；允许即视为敏感读取事件 |
| `KEY_CREATE` | `POST /admin/keys/{set}` 成功/失败 | 高 | 实时告警；核对变更单、`t0`、JWKS 快照 |
| `KEY_IMPORT_UPDATE` | `PUT /admin/keys*` 尝试/成功 | 高 | 实时告警；默认应拒绝，出现允许即需 Owner 解释 |
| `KEY_DELETE` / `KEY_SET_DELETE` | `DELETE` 成功/失败 | 高 | 实时告警；核对删除闸门与快照；整集删除最高级 |
| `BREAK_GLASS_USE` | break-glass 身份认证或使用 | 最高 | 立即通知 Owner；事件结束后强制复核和吊销 |
| `POLICY_CHANGE` | 代理策略、监听、网络策略、日志配置变更 | 高 | 变更单/评审记录；变更后回归负向测试 |
| `JWKS_KID_CHANGE` | 公开 JWKS 的 `kid` 集合变化 | 中/高 | 与轮换工单对账；非计划变化立即调查 |
| `RS_REFRESH_MISSING` | 删除后超过预期窗口仍无 RS 刷新证据 | 高 | 暂停收尾，按残余窗口处理并上报 Owner |

日志字段、脱敏、保存期限、访问控制和告警渠道的具体实现列入后续实施工单；未实施前不得宣称已经具备。

## 5. WP-04 KMS/HSM 技术评估

### 5.1 评估范围与方法

范围：技术可行性、私钥不可导出性、Hydra v2.3.0 集成能力、责任边界、可用性和成本。方法：只读检查 v2.3.0 源码/配置 schema 和 Ory 官方文档；没有采购、接入、安装、启动任何 KMS/HSM，也没有进行性能或兼容性实验室测试。因此所有厂商相关结论为 `UNVERIFIED`。

### 5.2 候选方案比较

| 方案 | 私钥不可导出性 | Hydra v2.3.0 集成 | 轮换/旧公钥兼容 | 责任/运维/成本 | 结论 |
|---|---|---|---|---|---|
| A. 软件密钥（Hydra 数据库 + `secrets.system` 加密） | 私钥可在 Hydra 进程内存中使用；Admin API 可返回私钥；数据库/备份可能包含加密私钥。**不可称为不可导出** | 原生、已由 PoC 观察 | 支持同一 key set 多把密钥；新增即切签，旧公钥可保留验签；适合 `D-04` 窗口（需代理保护响应） | 成本较低；运维/审计负担在林内；`secrets.system` 和备份是核心秘密 | 技术可行但残余风险高；只能配合严格 Admin 控制、响应保护、审计和 Owner 风险接受 |
| B. 原生 PKCS#11 HSM（`-tags hsm`） | 目标为私钥不出 HSM；opaque signer；Admin 对 opaque 仅返回公钥。**验证 HSM 属性和构建后才可称不可导出** | 需要 `hsm` 构建标签、CGO/PKCS#11 库、PIN/Token 配置；默认构建不支持 | **不兼容 `D-04` 平滑轮换**：`GenerateAndPersistKeySet` 先删除已有 key set，单 set 单密钥，不能导入预生成密钥；旧 Token 会失败；NotFound 时可能回退 DB | 硬件/云 HSM、集成、HA、备份、培训成本；供应商与内部共同责任 | 原生能力存在，技术部分可行；但作为现成无感轮换方案**不可行**；需实验室验证并由 Owner 决定是否接受限制/改造 |
| C. 原生云 KMS/外部签名（AWS/GCP/Azure/Vault Transit） | 取决于服务；通常密钥不导出 | v2.3.0 未发现原生 KeyManager；需自定义代码/fork/升级 | 需自行实现多版本映射、JWKS 发布、旧 `kid` 退役 | 云服务费、改造工程、可用性/锁定/合规评估；当前无采购授权 | 原生**不可行**；改造路线 `UNVERIFIED`，超出本设计范围 |
| D. 数据库静态加密当作 HSM 方案 | 否；数据库加密只覆盖静态存储 | 原生 | 兼容轮换 | 成本低但会误导安全结论 | **不可行/不可接受**：不得在申请、设计或对外材料中包装为 HSM 或不可导出 |
| E. 升级 Hydra 版本或自定义外部签名 | 取决于新版本/改造 | 当前未验证；官方当前文档提及较新版本可能有隐藏私钥开关，但 v2.3.0 无此配置 | 需重新验证 HSM 轮换、JWKS、兼容性 | 升级/回归/改造工程；版本锁定风险 | `UNVERIFIED`；列为后续可选评估，不改变 v2.3.0 结论 |

### 5.3 明确区分：可行 / 不可行 / 未验证

**在 v2.3.0 能力范围内可行（但均需实施/验证）：**

- 拆分 `serve public` 与 `serve admin`；Admin 仅 Unix socket/受控管理地址；不发布管理端口；
- 认证代理前置，mTLS + 角色授权 + 路径规范化 + 独立日志 + 响应清洗/阻断；
- 软件密钥模式在同一 key set 内保留新旧密钥，实现 `D-04` 保留公式；创建新密钥即切签并通过台账记录 `t0`；
- 使用 `-tags hsm` 和受支持 PKCS#11 token 构建 HSM 签名路径（实验室可行，不等于生产可用）；
- 使用独立日志/WORM、告警、Owner 抽查作为兼任补偿控制。

**仅基于 v2.3.0 原生能力不可行：**

- 依赖 Hydra 内建认证/授权保护 Admin API（源码无此能力）；
- 在 v2.3.0 中通过配置隐藏软件私钥响应（schema 无 `expose_private_keys` 等开关）；
- 原生云 KMS/HSM/Vault Transit 外部签名集成；
- 原生 HSM 模式下的双密钥重叠/无感轮换（生成会删除已有 key set，且不能导入预生成密钥）；
- 从 JWKS 删除旧公钥即即时撤销所有 RS 已缓存公钥；
- 将数据库静态加密等同为 HSM/不可导出。

**未验证（必须在后续实验室或目标环境验证）：**

- 目标 HSM 厂商/云 HSM 的 PKCS#11 兼容性、CKA_EXTRACTABLE/CKA_SENSITIVE 属性、PIN/Token 策略、FIPS/合规要求；
- `-tags hsm` 产物的构建、发布、运行环境依赖与默认发行二进制是否包含 HSM；
- HSM `NotFound` 回退到软件密钥管理器是否可禁用或通过清空 DB 完全规避；
- 预置多把 HSM 密钥时 `FindKeyPairs` 顺序与签名选择（即使可行也不应依赖未支持行为）；
- 当前 Ory 文档所述较新版本 `jwks.admin_api.expose_private_keys` 或改进的 HSM 轮换能力；
- HSM 签名延迟、吞吐、单点/集群可用性、故障切换、备份恢复、成本量化；
- 代理响应清洗的完整性、流式/分块响应、错误路径和审计安全性。

### 5.4 关键技术约束（评估结论依据）

1. **构建门槛：** 默认 `!hsm` 包中 `NewContext` fatal；HSM 不是“只改配置即可启用”，需要带 `hsm` 标签的构建产物，且依赖 PKCS#11 库和 CGO。目标镜像/二进制必须验证。
2. **单密钥限制：** HSM `GenerateAndPersistKeySet` 删除旧集后只生成一把；不支持 Add/Update 预生成密钥。按 `D-04` 的 90 天轮换，如果每 90 天替换一次，所有尚未过期的旧 Token 会在删除旧 key set 时失效，且旧公钥无法保留；这与“无感轮换”直接冲突。
3. **回退风险：** `ManagerStrategy` 在 HSM `NotFound` 时回退软件库；如果数据库曾用于软件密钥且未清理，HSM 故障/配置错误可能静默使用软件密钥，导致“不可导出”保证失效；必须清理并验证。
4. **PIN 与运营：** `hsm.pin` 是新的关键秘密；需放入受控密钥管理/受限环境变量，最小权限、轮换、审计；HSM 不可用时签名服务可能不可用，需可用性设计。
5. **非导出语义：** 只有在 HSM 构建、PKCS#11 属性禁止导出、Admin 返回 opaque 公钥、数据库无旧软件密钥且无回退时，才能表述为“签名私钥不出 HSM”。仅购买 HSM 或启用配置不等于已满足。

### 5.5 责任边界与成本（定性）

- **原生 HSM：** HSM 供应商负责硬件/固件/PKCS#11 接口和（若云服务）SLA；Ds Bit 负责 HSM 分区/Token/PIN/访问策略、密钥备份与恢复演练、Hydra 集成、监控和审计；Owner 负责方向与风险接受。成本包含硬件/云服务、许可、HA/灾备、集成与改造、人员培训和审计；当前未做量化报价。
- **云 KMS/外部签名：** 除服务费外还有自定义 KeyManager/适配层的开发、测试、升级维护和供应商锁定风险；在 v2.3.0 无原生集成时，不能按“配置即可用”估算成本。
- **软件密钥：** 直接成本低，但需要承担私钥导出面、数据库/备份保护、严格代理与审计的持续运维成本；适合作为短期受控方案的前提是 Owner 接受残余风险并落实补偿控制。

### 5.6 评估结论与建议

1. 不采购、不接入、不部署任何 KMS/HSM；本评估不构成采购依据或实施授权。
2. **原生 PKCS#11 HSM 不是 v2.3.0 下的平滑轮换替代品**：其非导出路径真实存在，但单密钥替换与 `D-04` 冲突，且存在软件回退风险；若 Owner 将“不可导出”置于“无感轮换”之前，可另立隔离实验室工单验证并重新决策；若两者都必须满足，则需评估自定义外部签名/升级版本，或调整轮换要求。
3. **短期可审查基线**是软件密钥 + 严格 Admin API 边界 + 代理默认拒绝/响应清洗 + 独立审计 + 删除闸门；但必须明确其私钥仍在 Hydra 进程内存/数据库中，属于残余风险，不是 HSM 等价方案。
4. KMS/HSM 不能替代 Admin API 安全边界整改；即使采用 HSM，仍必须落实 WP-01 的网络隔离、mTLS、最小权限和审计。

## 6. WP-05 验收设计

### 6.1 验收原则与证据要求

- 所有测试先在隔离的非生产环境执行；不得使用生产密钥或把生产私钥写入测试证据；测试密钥使用后销毁。
- 每个测试记录：测试 ID、环境/版本/构建标签、UTC 开始结束时间、操作者、测试步骤、预期/实际结果、原始命令输出或配置快照、证据 SHA-256、复核人。原始证据中的敏感字段必须脱敏，不得包含私钥 `d/p/q/...`、Token、client secret 或完整证书。
- 验收分阶段：设计验证（本工单仅定义）；实施后验收（需后续授权）。任何“通过”必须有可复核证据，不能以口头确认、截图局部或执行侧声明替代。
- 负向测试与正向测试同等重要；未通过负向测试的“不可绕过”表述无效。

### 6.2 验收测试矩阵（建议）

| ID | 范围 | 测试方法与通过标准 | 证据要求 | 阶段 |
|---|---|---|---|---|
| `T-01` | Admin 网络隔离 | 从公网/业务网/管理区外扫描目标主机和容器：4445 及任何 Admin 端口不可达；访问 `/admin/keys` 返回拒绝/超时而非 200 | 端口扫描输出、网络策略/防火墙快照、请求响应记录 | 实施后 |
| `T-02` | Admin 监听与 socket 权限 | 检查进程只监听 Unix socket/受控地址；无 TCP Admin 端口；`stat` 确认 socket owner/group/mode；非授权 UID/GID 连接 socket 返回权限拒绝 | `ss -lx`/进程监听、`stat`、连接失败日志、配置快照 | 实施后 |
| `T-03` | 认证 fail-closed | 无客户端证书、错误 CA、过期/吊销证书、错误主机名校验均被代理拒绝；代理认证组件故障时请求被拒绝而非转发 | 代理日志、TLS 握手/HTTP 响应、吊销检查记录、故障注入记录 | 实施后 |
| `T-04` | 最小权限 RBAC | 对每个角色执行允许/禁止用例：`client-admin` 不能访问 keys；`key-custodian` 不能读原始 keys/删除；`monitor-reader` 不能访问任何管理资源；未列出的方法和路径全部 403 | 角色矩阵对照表、请求响应输出、策略配置快照 | 实施后 |
| `T-05` | 路径/头部绕过 | 尝试 `/admin/keys/../keys`、`//admin//keys`、`%2f`/`%5c`、大小写变体、分号、`X-Original-URL`、`X-Rewrite-URL`、伪造 `X-Forwarded-For`/Host，均不得到达 Hydra Admin | 请求样本与响应、代理规范化日志、后端访问日志（无越权记录） | 实施后 |
| `T-06` | 公开入口隔离 | 通过公开 Ingress/负载均衡访问 `/admin`、`/admin/keys`、编码变体和路径重写，均被拒绝且未转发到 Admin；公开端口不提供管理 API | Ingress/代理配置、请求响应和访问日志 | 实施后 |
| `T-07` | 公开进程无 Admin 通道 | 检查 public 容器/进程无 Admin socket 挂载、无 4445 监听、无法解析/路由管理区；如使用 `serve all`，验证仍不能从业务网直连 Admin | 进程/挂载/网络命名空间检查、连接失败记录 | 实施后 |
| `T-08` | 软件模式私钥响应保护 | 在隔离环境构造测试 key set：验证 v2.3.0 原始 `GET/POST/PUT` 会返回私钥字段（基线事实）；验证部署后代理默认阻断或清洗响应，返回不含 `d/p/q/dp/dq/qi/oth`，异常/流式响应 fail-closed；日志无密钥字段 | 脱敏响应样例、字段扫描结果、代理配置、日志抽样、测试密钥销毁记录 | 实施后 |
| `T-09` | 空 key set 自动生成 | 隔离环境准备空 key set，分别触发公开 JWKS 和签发路径，记录自动生成行为、`kid` 与日志；验证生产操作控制能阻止未计划自动生成或能告警 | 时间线、JWKS 快照、告警记录、配置/启动顺序审查 | 实施后 |
| `T-10` | 新密钥立即切签 | 隔离环境创建新密钥，验证新 Token 立即使用新 `kid`、旧 Token 仍可验证、JWKS 同时含新旧公钥；记录 `t0` 判定方法 | 前后 Token `kid`、JWKS 快照、日志与台账样例 | 实施后 |
| `T-11` | HSM 构建与 opaque 公钥 | 使用 `-tags hsm` 构建连接隔离 SoftHSM/测试 HSM；验证启动、生成、签名；验证 Admin 响应无 `d`、私钥不可由 PKCS#11 导出（`CKA_EXTRACTABLE=false` 等属性）；验证默认构建启用 HSM 会失败而非静默软件运行 | 构建日志/版本信息、配置快照、PKCS#11 属性查询、Admin 响应（脱敏）、默认构建失败记录 | 实验室评估 |
| `T-12` | HSM 轮换冲突复现 | 在隔离 HSM 中生成密钥 A 并签发 Token，再 POST 新密钥 B；观察 key set 是否被替换、A 是否消失、旧 Token 是否失败；验证无法导入预生成密钥/无法双密钥重叠 | 操作时间线、前后 key set/`kid`、旧 Token 验证结果、源码引用 | 实验室评估 |
| `T-13` | HSM 回退行为 | 在 HSM 中删除/缺失 key set，同时数据库保留旧软件密钥，验证 `GetKey`/`GetKeySet` 是否回退软件库；验证清理 DB 后行为及告警 | 日志、JWKS 响应、数据库/ HSM 快照、配置与清理记录 | 实验室评估 |
| `T-14` | RS JWKS 缓存与刷新证据 | 在测试 RS 配置 `300s`/`600s` 缓存，测量旧公钥在删除后仍被接受的时间；验证 RS 刷新日志/指标可逐实例取证；模拟无刷新证据场景，确认闸门不得放行 | 缓存配置、时间线、RS 日志/指标、探针结果、闸门判定记录 | 实施后 |
| `T-15` | 删除闸门拒绝与通过 | 缺少 `t0`、未知缓存上限、未满 `T_keep,min`、无刷新证据、无审批时，删除请求必须被流程/工具拒绝；证据齐全时允许并留存快照 | 闸门检查表、请求/拒绝/通过记录、审批与快照 | 实施后 |
| `T-16` | 审计、脱敏与告警 | 触发 keys 读取/创建/删除、break-glass、认证失败、策略变更；验证日志字段完整、无密钥/Token/Secret、只追加存储、告警到达 Owner 通道；验证运维账号不能改日志 | 日志样例（脱敏）、告警记录、权限测试、WORM/对象锁配置 | 实施后 |
| `T-17` | 备份恢复演练 | 隔离环境执行软件密钥备份/恢复（含 `secrets.system` 分离）或 HSM 备份恢复；验证 `kid`、JWKS、签名、无额外密钥、恢复耗时与审批记录 | 演练计划、备份/恢复日志、JWKS 快照、验证结果、问题清单 | 实施后/实验室 |
| `T-18` | 紧急响应桌面演练 | 模拟旧私钥泄露：验证 Owner/安全/运维职责、授权链、JWKS 下架与 RS 缓存残余记录、证据保存；确认不宣称即时撤销，且与 K1 流程分离 | 演练脚本、决策与操作记录、时间线、复盘改进项 | 实施后 |

> 说明：`T-08`、`T-09` 等涉及测试密钥的用例只能在隔离测试 key set/环境执行；不得在生产 key set 上生成或导出真实私钥。

### 6.3 验收通过门槛与失败处理

- `T-01`～`T-08`、`T-14`～`T-16` 是 Admin API 边界与删除闸门的关键门槛；任一关键门槛失败，不得宣称控制有效或进入生产变更；
- HSM 相关测试（`T-11`～`T-13`）为评估门槛，不通过则 HSM 路线维持 `UNVERIFIED`，不得采购或部署；
- 失败项必须记录根因、风险、修复与复测证据；对无法修复的残余风险，提交 Owner 明确接受，不得用文字弱化；
- 验收结论需区分“测试通过”“仅设计完成”“未验证”三种状态，不能混写。

## 7. 残余风险清单

| 风险 ID | 残余风险 | 影响 | 现有/建议控制 | 状态与 Owner 决策点 |
|---|---|---|---|---|
| `R-01` | 当前 `wuxiaoxian` 兼任 Owner/安全/运维，无法实现独立双人控制 | 内部越权、误操作、审计独立性不足 | `D-02` 补偿控制：独立 WORM 日志、敏感告警、分账审计、Owner 抽查；如实披露 | 兼任现实持续；补偿控制未落实；需 Owner 确认风险接受与资源 |
| `R-02` | v2.3.0 软件模式 Admin `GET/POST/PUT /admin/keys*` 返回私钥 JWK 字段 | 私钥导出、备份/日志泄露、越权签名 | 代理默认阻断 + 响应清洗（路线 A）；或 break-glass（路线 B）；升级评估（路线 C） | 高；清洗未实现/未验证；需 Owner 选择路线 |
| `R-03` | 公开 JWKS/签名路径在 key set 缺失时自动生成密钥 | 未审批生成、误删后意外切换、台账缺失 | 启动前初始化；公开 `kid` 变化监控告警；禁止整集删除作为轮换手段 | 中；需在实施中验证与告警 |
| `R-04` | 原生 HSM 单密钥替换与 `D-04` 平滑轮换冲突；NotFound 可能回退软件密钥 | 旧 Token 立即失效；不可导出保证失效 | 不在生产使用未验证 HSM；实验室 `T-11`～`T-13`；清理 DB 旧密钥；Owner 决定优先级/改造 | 高（若选 HSM）；`UNVERIFIED` |
| `R-05` | 云 KMS/Vault Transit 无 v2.3.0 原生集成 | 需要定制改造/升级，周期与成本不确定 | 仅作为后续评估项；不按现成能力承诺 | 中；未验证；需 Owner 决定是否评估 |
| `R-06` | 数据库/备份中的软件私钥与 `secrets.system` 可能同时泄露 | 私钥被解密，历史 Token 可伪造 | 分离备份与秘密、访问控制、恢复演练；迁移 HSM 时清理旧密钥 | 高；未落实；需 Owner 接受或迁移决策 |
| `R-07` | JWKS 下架不等于 RS 立即撤销；缓存期间旧 `kid` 伪造 Token 可能通过验签 | 泄露后残余接受窗口；可用性/安全风险 | `D-04` 保留公式；删除闸门；逐 RS 刷新证据；无法确认按最大缓存上限；Owner 决定紧急阻断 | 高；依赖 RS 遥测和 Q8c 后续验证；当前 `UNVERIFIED` |
| `R-08` | v2.3.0 创建新密钥即切签，无“先发布后激活”原生状态 | 若 RS 不兼容未知 `kid` 或缓存异常，轮换产生验证失败 | 轮换前预检 RS；`T-10`/`T-14`；灰度/观察窗口；保留旧公钥 | 中；RS 行为未验证；需实施前验证 |
| `R-09` | 认证代理是单点执行者；代理/宿主机 root 被控制可绕过 | 全部 Admin 控制失效 | 最小权限、分离管理区、独立日志、入侵检测、补丁；不宣称对 root 不可绕过 | 中；主机与代理安全未纳入本工单实施 |
| `R-10` | 非 keys 的 Admin 端点（clients、introspect、consent/login 请求等）权限面宽 | 客户端/Token/流程被滥用 | 按资源生成精确白名单；角色隔离；不使用 `/admin/*` 通配；默认拒绝 | 中；路由白名单待实施 |
| `R-11` | 同一人可访问或篡改审计日志（若日志与运维同权限） | 补偿控制失效、事件不可追溯 | 独立账号/租户/WORM/对象锁；Owner 独立读取；日志管道权限分离 | 中；未落实；需实施验证 |
| `R-12` | HSM 运营未知项：PIN、HA、延迟、备份、厂商锁定、成本 | 可用性、恢复、成本与合规风险 | 隔离实验室评估、SLA/责任边界评审、备份演练；不采购不部署 | 中/高（若选 HSM）；`UNVERIFIED` |
| `R-13` | HSM 模式下旧公钥删除不可回滚，软件库回写不会合并到 HSM key set | 轮换失败时可用性恢复困难 | 严格预检与观察；接受 `D-04` 限制或改造；事件预案 | 中；若采用 HSM 需 Owner 接受 |

> 上表为定性初始清单，不替代正式风险评估；风险等级为设计判断，实施前需由安全负责人确认。

## 8. 后续实施工单拆分建议

以下均为**建议工单**，尚未创建、尚未发出，不构成实施授权；是否拆分、先后顺序和范围由 Owner 在复核后决定。当前不建议直接拆出 Hydra 生产部署工单或 KMS/HSM 采购工单。

| 建议工单（拟） | 目标 | 建议范围 | 依赖/边界 |
|---|---|---|---|
| `WO_OD_Q3A_04_ADMIN_API_HARDENING` | 落地 Admin API 安全边界（先在隔离/非生产验证） | 拆分 public/admin 进程；Admin Unix socket/无 TCP；mTLS 代理、RBAC、路径规范化；独立审计日志与告警；响应清洗验证；执行 `T-01`～`T-09`、`T-16` | 依赖 Owner 对 §9 `O3-D-01`/`O3-D-02` 决策；不含生产部署和真实密钥操作；需单独授权 |
| `WO_OD_Q3A_05_KEY_LIFECYCLE_AND_DELETION_GATE` | 落地密钥台账、轮换流程和删除闸门 | `kid` 台账/工单模板；RS 清单与缓存遥测；刷新证据采集；删除闸门工具/检查表；备份恢复演练；执行 `T-10`、`T-14`、`T-15`、`T-17`、`T-18` | 依赖 `WO_OD_Q3A_04` 的审计与代理能力；不含生产密钥轮换；需单独授权 |
| `WO_OD_Q3A_06_HSM_LAB_EVALUATION` | 隔离实验室 HSM 技术验证（如 Owner 保留 HSM 方向） | SoftHSM/测试 HSM 上 `-tags hsm` 构建；非导出属性、性能/延迟、HA/备份、回退行为、单密钥轮换冲突复现；执行 `T-11`～`T-13` | 仅实验室，不采购/不接入生产/不部署；依赖 Owner 对 `O3-D-03` 决策 |
| `WO_OD_Q3A_07_EXTERNAL_SIGNER_OR_UPGRADE_EVAL`（条件性） | 若 Owner 要求同时满足不可导出与平滑轮换 | 评估升级 Hydra、`expose_private_keys` 等新版本能力、自定义外部签名 KeyManager/网关的改造边界与成本；不做实际升级或代码改造 | 仅在 Owner 认为必须同时满足两项要求时提出；超出 v2.3.0 原生范围，不预设可行 |

建议顺序：先由 Owner 决定 Admin 边界和软件私钥响应处理路线；再授权 `WO_OD_Q3A_04` 与 `WO_OD_Q3A_05` 的非生产验证；HSM 路线是否启动由 Owner 单独决定，不与 Admin 加固捆绑。

## 9. 待 Owner 决定事项（本工单产出，不代作决定）

| 编号 | 待决事项 | 选项 | 建议/边界 | 状态 |
|---|---|---|---|---|
| `O3-D-01` | 是否接受 Admin API 目标部署基线 | A. 接受拆分 public/admin + Admin Unix socket/无 TCP + mTLS 代理 + 默认拒绝（推荐）；B. 调整；C. 暂不接受 | 接受后仍仅进入后续实施工单授权，不自动生效 | `OPEN` |
| `O3-D-02` | v2.3.0 软件模式私钥响应的处理路线 | A. 代理响应清洗并列为强制验证项；B. 仅 break-glass 操作并接受导出风险；C. 暂停启用软件密钥管理，先评估升级/HSM | 推荐 A；未验证前不得启用日常 `key-custodian` | `OPEN` |
| `O3-D-03` | KMS/HSM 后续方向 | A. 维持评估不启动实验室；B. 授权隔离实验室评估（不采购/不部署）；C. 授权评估升级/自定义外部签名；D. 暂不采用 KMS/HSM，接受软件模式残余风险 | 原生 HSM 与 `D-04` 轮换存在冲突；若选 B/C，需明确是否允许调整版本/改造范围 | `OPEN` |
| `O3-D-04` | 后续实施工单是否发出及优先级 | 先 `WO_OD_Q3A_04`、先 `WO_OD_Q3A_05`、两者并行、暂不发出 | 不直接发出生产部署或采购工单 | `OPEN` |

## 10. 状态与授权边界

- `WO_OD_Q3A_03`: `DESIGN_COMPLETED`
- `REVIEWER_CONTENT_REVIEW`: `PENDING`
- `OD-Q3A-02`: `OPEN`
- `KM-2`: `OWNER_DECIDED_TARGET_MODEL_NOT_EFFECTIVE`
- `ADM-01`～`ADM-10`: `OWNER_ACCEPTED_AS_DESIGN_BASELINE_NOT_IMPLEMENTED`
- `KEY_ROTATION_POLICY`: `OWNER_DECIDED_MANAGEMENT_RULE_NOT_EFFECTIVE`（`D-04` 公式）；执行流程 `PROPOSED_NOT_IMPLEMENTED`
- `KMS_HSM_EVALUATION`: `COMPLETED_AT_DESIGN_LEVEL_NOT_PROCUREMENT`
- `AS_FINAL_APPROVAL`: `NOT_GRANTED`
- `Q5_IMPLEMENTATION`: `NOT_GRANTED`
- `Q8c_IMPLEMENTATION`: `NOT_GRANTED`
- `PRODUCTION_DEPLOYMENT`: `NOT_GRANTED`
- `FORMAL_REGISTRATION_CHANGE`: `NOT_GRANTED`
- `IMPLEMENTATION_AUTHORIZATION`: `NOT_GRANTED`

本文件不构成 AS 最终批准，不授权 Hydra 安装或部署、生产密钥生成/导入/导出/轮换、Admin API 生产变更、网络/DNS/Nginx/TLS 变更、KMS/HSM 采购/接入/部署、Q5、Q8c、生产部署或正式登记变更。

## 11. 证据索引

| 编号 | 文件/位置 | 用途 |
|---|---|---|
| `EV-D01` | `OWNER_DECISION_OD_Q3A_02_20261223.md`（签署版） | `D-01`～`D-08` 决策输入；`SIGNED` / `wuxiaoxian` / `2026-12-23` |
| `EV-D02` | `WO_OD_Q3A_02_KEY_MANAGEMENT_RESPONSIBILITY_20261223.md` | 前序工单范围与基线 |
| `EV-D03` | `OD_Q3A_02_KEY_MANAGEMENT_RESPONSIBILITY_AND_ADMIN_API_BOUNDARY_20261223.md` | `KM-2`、`ADM-01`～`ADM-10`、`D-04` 公式与责任基线 |
| `EV-D04` | `ORY_HYDRA_POC_EVAL_REPORT_20261223.md` §4、§5、§11 | PoC 密钥轮换、Admin 暴露与 Q10d 参数证据 |
| `EV-D05` | `ORY_HYDRA_POC_DESTRUCTION_RECORD_20261223.md`、`SHA256SUMS.txt` | 冻结材料与历史 PoC 边界（本工单未修改） |
| `EV-S01`～`EV-S12` | 本文 §1.2 Hydra v2.3.0 源码/配置只读核查 | 技术事实依据；临时源码目录不是交付物 |
| `EV-DOC` | Ory 官方文档（只读参考）：`https://www.ory.com/docs/hydra/self-hosted/production`、`https://www.ory.com/docs/hydra/self-hosted/hsm-support`、`https://www.ory.com/docs/hydra/jwks`、`https://www.ory.com/docs/hydra/self-hosted/secrets-key-rotation` | 背景说明；与 v2.3.0 源码不一致时以 v2.3.0 源码和后续实测为准 |

---

> 本文件为设计交付物，不构成已批准方案或已完成整改。`OD-Q3A-02` 维持 `OPEN`；待 Reviewer 内容复核及 Owner 对后续事项作出决定后，再由另行授权的工单推进。