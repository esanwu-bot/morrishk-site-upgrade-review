# ORY HYDRA 非生产受控 PoC 评估报告（2026-12-23）

- **工单编号：** `WO_ORY_HYDRA_NONPROD_POC_EVAL_20261223`
- **授权人：** Owner `wuxiaoxian`（2026-12-23 批准受控 PoC）
- **执行日期：** 2026-12-23（UTC）
- **当前状态：** `POC_EXECUTED_PENDING_OWNER_REVIEW`（Reviewer 第三轮定点复核：文本修订通过 `REVIEWER_CONTENT_REVIEW: PASS`；哈希独立核验待完成 `REVIEWER_HASH_VERIFICATION: PENDING`；整体验收待 Owner 决定，**不签署为全部验收通过**）
- **Reviewer 建议状态字段（已按第二轮及第三轮复核同步）：**
  - `POC_TECHNICAL_EVALUATION: SUBSTANTIALLY_COMPLETED`
  - `ENVIRONMENT_DEVIATION: PENDING_OWNER_DECISION`
  - `POC-05_EVIDENCE_GAP: DISCLOSED`
  - `POC-09_DESTRUCTION: PENDING_OWNER_VERIFICATION`
  - `OD-Q3A-01: OWNER_DECIDED`
  - `OD-Q3A-02: OPEN`
  - `Q10c: OWNER_DECIDED`
  - `Q10d: OWNER_DECIDED`
  - `K1: OWNER_DECIDED`
  - `REVIEWER_CONTENT_REVIEW: PASS`
  - `REVIEWER_HASH_VERIFICATION: PENDING`
  - `AS_FINAL_APPROVAL: NOT_GRANTED`
  - `Q5_IMPLEMENTATION: NOT_GRANTED`
  - `Q8c_IMPLEMENTATION: NOT_GRANTED`
  - `PRODUCTION_DEPLOYMENT: NOT_GRANTED`
  - `FORMAL_REGISTRATION_CHANGE: NOT_GRANTED`
- **Owner 参数决策同步说明：** `Q10c`、`Q10d`、`K1` 的状态参照 Owner 于 2026-12-23 签署的 `OWNER_DECISION_Q10CD_K1_PARAMS_20261223.md`（状态 `OWNER_DECIDED`，签名人 `wuxiaoxian`）。本报告中的 `OWNER_DECIDED` **仅表示 Owner 已作出参数决定**，**不等于** `EFFECTIVE`、实施授权、部署授权、凭据授权或正式登记变更。
- **POC-09 销毁核验人：** `wuxiaoxian`（本报告不代签核验结论；销毁记录状态为 `PENDING_OWNER_VERIFICATION`）
- **交付范围：** PoC 验证结果、证据摘要、技术分析与待 Owner 决定事项；**不构成** AS 产品最终批准、实施、部署、注册、凭据签发/存储、JWT 验签实现（Q8c）、Q5 存储实施或任何正式登记变更授权。

## 0. 结论摘要

1. **Hydra v2.3.0 的 `client_credentials + JWT access token` 路径在隔离 PoC 中可运行**：签发 `RS256` JWT，`kid` 正确指向 `hydra.jwt.access-token` 密钥集，JWKS 仅暴露公钥（无 `d`）。
2. **独立测试 RS（非正式 Q8c）验证了头白名单可行性**：拒绝 `alg=none`、`HS256`（含公钥混淆）、带 `jku` / `x5u` / 内嵌 `jwk` 头的 RS256 Token，拒绝错误 `iss`、错误 `aud`、空 `aud`、过期 Token；合法 RS256 Token 与正常对照 Token 通过。
3. **Hydra `client_secret` 以 PBKDF2-SHA256 哈希存储**（长度 94，`i=25000,l=32`）；但 **Admin API 默认无认证且 `GET /admin/keys/...` 可直接返回含 `d`、`p` 的私钥 JWK**，属于 Q5 R2 的关键风险证据。**Reviewer 判定：重大架构风险，不接受未经整改的 Admin API 暴露方案**；公共端口与 Admin 端口分离本身不构成完整管理面安全控制，Admin API 访问权限等同签名密钥控制权，必须进入 OD-Q3A-02 决策与整改边界。
4. **常规切签实测**：新增 `poc-rs256-20261223-02` 后新 Token 立即改用新 `kid`，旧公钥 `poc-rs256-20261223-01` 持续保留在 JWKS；在切签时刻 `t0` 后约 902s、1201s 两次快照中旧公钥仍存在，删除时实测**旧公钥在切签时刻 `t0` 后继续保留约 1213s**，满足 ≥900s，也满足“600s 缓存下 ≥1200s”的保留下界。该 `1213s` 是从 `t0` 到删除的切签后保留时长，不是旧密钥自身创建至删除的总存续时间；旧密钥自其创建至删除的总存续时间另行计算（约 1267.42s）。
5. **`300s` 预算实测**：Hydra 配置 `TTL_ACCESS_TOKEN=270s` 时 `exp-iat=270s`；独立测试 RS 以 `skew=30s` 验证了 `exp-29s` 仍接受、`exp-31s` 拒绝；`nbf` 超前 35s 拒绝；可选 RS 纵深校验 `exp-iat ≤ 300s` 时，360s 长期 Token 被拒绝。
6. **K1 选项 A 行为得到验证，且 Owner 已选定选项 A**：删除合成客户端后新 Token 请求立即返回 `401 invalid_client`，但已签发 JWT 在 RS 侧仍被接受，直到 `exp+30s` 后才因过期被拒绝；**无 S4 撤销名单时无法早于 `TTL+skew ≤ 300s` 撤销**。Owner 已在 `OWNER_DECISION_Q10CD_K1_PARAMS_20261223.md` 中决定 K1 采用选项 A（`OWNER_DECIDED`，不等于实施授权）。
7. **fail-closed 行为**：未知 `kid` 仅触发一次强制 JWKS 刷新，仍未知则拒绝；JWKS/AS 不可用时冷缓存拒绝；热缓存仅在缓存 TTL 内继续接受已知公钥，缓存过期后刷新失败即拒绝。Hydra 实际停止后复核结果一致。
8. **重要发现（供 Q10d/Q10c 后续实施设计输入）**：Hydra v2.3 JWT access token 使用 **`scp` 数组**（如 `["api.read"]`）而不是 `scope` 字符串；若客户端请求不传 `audience`，Token 的 `aud` 为 `[]`。PoC 测试 RS 以 `aud=dsbit-business-api` 为契约并拒绝缺失/空数组/其它 audience；最终 `aud` 契约需在实施设计中冻结。JWKS 同时包含 `hydra.openid.id-token` 密钥与 access-token 密钥，RS 必须以 `kid` 选择并管理密钥退役。上述为 PoC 观察与实施设计输入，不替代 Owner 已决参数或任何实施授权。
9. **POC-05 关键证据缺口（Reviewer 复核强调）**：最后一枚 Hydra 实际签发的旧密钥 Token 的**最终拒绝时间未直接观测**，原始临时 Hydra/测试环境已按 POC-09 销毁，无法补测；必须标记 `HYDRA_ISSUED_OLD_TOKEN_FINAL_REJECTION_TIME = NOT_DIRECTLY_OBSERVED`，**不得**用 `exp+30s` 推导值或离线诊断 Token 的拒绝时间替代。POC-05 结果判定为 `PARTIALLY_PASSED`（部分通过，证据缺口已披露）。

### 0.1 Reviewer 定点复核结果与处置（2026-12-23）

| 检查项 | Reviewer 判断 | 本报告处置/状态 |
|---|---|---|
| POC-01 隔离条件 | 有条件通过 | 网络/挂载/公网入口隔离证据充分，但非本机 Docker 环境且 `--pid=host` 弱化 PID 隔离；环境偏差保留为独立 Owner 决策（`PENDING_OWNER_DECISION`） |
| POC-02 Hydra/JWT | 通过 | 保留 Hydra 侧与独立测试 RS 边界；不冒充 Q8c |
| POC-03 S1/Admin API | 通过，发现重大架构风险 | 保留“不接受未经整改的 Admin API 暴露方案”结论；进入 OD-Q3A-02 |
| POC-04 常规切签 | 通过 | 旧公钥在切签时刻 `t0` 后保留约 1213s，满足 600s 缓存对应 ≥1200s 要求（`1213s` 非旧密钥自身创建至删除的总存续时间） |
| POC-05 紧急下架 | 部分通过 | 补充 `NOT_DIRECTLY_OBSERVED` 标记；诊断 Token 不替代 Hydra 实际 Token 证据；`POC-05_EVIDENCE_GAP: DISCLOSED` |
| POC-06 300s 预算 | 通过 | 270s TTL + 30s skew，未扩大到 360s |
| POC-07 K1 | 通过 | 证实删除客户端不等于撤销既有 JWT |
| POC-08 故障处理 | 通过 | 未知 kid、冷/热缓存与 AS 不可用行为均有记录 |
| POC-09 销毁 | 执行记录基本通过，待 Owner 签收 | 保持 `PENDING_OWNER_VERIFICATION`；执行清理不等于 Owner 核验完成 |

**Reviewer 总体结论：** 技术验证有较高参考价值，但当前不能签署为全部验收通过；保留 `POC_EXECUTED_PENDING_OWNER_REVIEW`。环境偏差、POC-05 证据缺口、POC-09 Owner 签收作为三个独立事项处理。AS 产品最终批准、Q5/Q8c 实施、JWT 签名密钥管理责任、K1 实施/生效授权与生产部署均未授予。

### 0.2 第二轮 Reviewer 定点复核与修订状态（2026-12-23）

- Reviewer 第二轮意见确认：上一轮已正确保留“技术验证基本完成不等于整体验收通过”、POC-05 `NOT_DIRECTLY_OBSERVED`、POC-09 `PENDING_OWNER_VERIFICATION` 等边界；但报告未同步 Owner 已签署的 `OWNER_DECISION_Q10CD_K1_PARAMS_20261223.md`（状态 `OWNER_DECIDED`，签名人 `wuxiaoxian`），仍将 `Q10c` / `Q10d` / `K1` 列为 `OPEN` 或待选，属于正式决策状态未同步。
- 本版修订：
  1. 将 `Q10c`、`Q10d`、`K1` 同步为 `OWNER_DECIDED`，并在第 1、11 节引用 Owner 决策文件；明确 `OWNER_DECIDED ≠ EFFECTIVE`、不等于实施授权或正式登记变更；
  2. 将第 11.1、11.2、11.4 改为“既有 Owner 决定 + 仍待决技术细节/未选择备选”结构；第 11.5、11.6 移除已完成的 Q10c/Q10d/K1 参数决策，聚焦环境偏差、POC-05 证据缺口、POC-09 签收和 OD-Q3A-02；
  3. 统一 POC-04 时间口径：`1213s` 是切签时刻 `t0` 后至旧公钥删除的保留时长，不是旧密钥自身创建至删除的总存续时间（后者约 1267.42s，另行记录）；
  4. 重算并核对本报告与销毁记录的 SHA-256，更新 `SHA256SUMS.txt`。该核对为执行侧计算；**Reviewer/归档方对最终文件字节的独立哈希核验仍待完成**，本报告不声称已完成独立验证。
- 本轮后整体状态仍为 `POC_EXECUTED_PENDING_OWNER_REVIEW`；环境偏差、POC-09 签收与 OD-Q3A-02 仍由 Owner 分别决定，不由 Reviewer 或执行 Agent 代签。

### 0.3 第三轮 Reviewer 定点复核与处置（2026-12-23）

- Reviewer 第三轮意见确认：Q10c/Q10d/K1 状态同步、第 11 节待决事项、POC-04 时间口径、POC-05 证据缺口、POC-09 签收边界及授权边界均已通过，**未发现新的足以阻断报告文本定稿的状态矛盾**；报告文本可进入归档候选版本，无需再做一轮大范围修改。
- `REVIEWER_CONTENT_REVIEW: PASS`；但 Reviewer 尚未取得三个原始文件字节，不能独立确认哈希与文件内容匹配或清单七项均已独立验证，故保持 `REVIEWER_HASH_VERIFICATION: PENDING`。执行侧已在交付前重算并核对 `SHA256SUMS.txt`，该执行侧核对不替代 Reviewer/归档方独立核验。
- Reviewer 提醒的后续实施事项（不构成本轮报告阻断项）：Q10d 的 600s 缓存上限在后续轮换设计中必须与旧公钥最短保留时间绑定，并设置删除前检查闸门，不能把本次“约 1213s”实测值直接固化为轮换规范，也不能允许运维提前删除旧公钥；该事项纳入 `OD-Q3A-02` 后续责任矩阵与轮换设计（见 11.3）。
- 整体状态继续保持 `POC_EXECUTED_PENDING_OWNER_REVIEW`；环境偏差、POC-09 Owner 签收、`OD-Q3A-02` 仍为独立待决/待签收事项，哈希独立核验由 Reviewer/归档方另行完成。

> **环境偏差（必须先披露）**：受控 PoC 原表述为“本机 Docker”，但本地 Windows 主机无 `docker` 命令、无 Docker Desktop，WSL 功能为 `Disabled`，无法在本机运行 Linux 容器；实际在在线云主机 `vm`（Ubuntu 22.04.5，内核 6.6.95，sandbox）使用静态 Docker 29.10.2 + rootlesskit 构建**隔离网络命名空间**完成。容器以 `--network=host --pid=host` 运行，共享的是 rootlesskit `unshare -n` 创建的**仅含 `lo` 的隔离 netns**，不是云主机宿主网络；`--pid=host` 是为绕过 sandbox 内 runc 挂载 `/proc` 限制的必要偏差。该偏差是否接受、或是否要求在本机 Docker 重新执行 POC-01～POC-09，留待 Owner 决定；本报告不自行视为已接受。

## 1. 已有决定、登记事实与责任边界（不得扩大解释）

以下为报告写作时仍有效、未被本 PoC 更改的边界：

| 类别 | 事项 | 状态/边界 |
|---|---|---|
| 已有 Owner 决定 | `OD-Q3A-01 = A` | `OWNER_DECIDED`：`AS-2 + JWT`（优先评估 Ory Hydra、备选 Keycloak）为**有条件架构方向确认**，非产品最终批准 |
| 已有 Owner 决定 | `OD-Q3A-02 = OPEN` | JWT 签名密钥管理与轮换责任人待定；**严禁**扩大解释 `IQ-11`；不因 Q10c/Q10d/K1 已有 Owner 参数决定而关闭 |
| 已有 Owner 决定 | `OD-Q3A-04/05 = CONFIRM` | `300s` 为有效接受窗口硬上限原则；`clock-skew` 纳入 300s 预算，禁止 `300s+60s=360s`；维持 `Q4=JWT`，不重开 Opaque |
| 已有 Owner 参数决定（`OWNER_DECIDED`，未正式登记/未生效授权） | `Q10c = OWNER_DECIDED` | 依据 `OWNER_DECISION_Q10CD_K1_PARAMS_20261223.md`（签名人 `wuxiaoxian`，2026-12-23）：生产 Issuer 为 `https://auth.dsbit.0668xgwl.com`；staging/dev 使用对应独立环境域名；严格精确匹配、无尾斜杠、单环境单 Issuer。`OWNER_DECIDED` 不等于 `EFFECTIVE`、实施授权或正式登记变更 |
| 已有 Owner 参数决定（`OWNER_DECIDED`，未正式登记/未生效授权） | `Q10d = OWNER_DECIDED` | 依据同一 Owner 决策文件：`RS256`；`TTL=270s + skew=30s = 300s`；JWKS 缓存 `300s`、上限 `600s`；未知 `kid` 单次刷新冷却 `30s`；`fail-closed`。`OWNER_DECIDED` 不等于 `EFFECTIVE`、实施授权或正式登记变更 |
| 已有 Owner 参数决定（`OWNER_DECIDED`，未正式登记/未生效授权） | `K1 = OWNER_DECIDED` | 依据同一 Owner 决策文件：选择选项 A，不引入 S4 撤销名单，依赖不超过 `300s` 的自然过期窗口。`OWNER_DECIDED` 不等于 `EFFECTIVE`、实施授权或正式登记变更 |
| 已正式登记 | `IQ-11` | Ds Bit 团队负责 OAuth 客户端注册与 `client_secret` 轮换；**不扩大解释为 JWT 签名密钥管理与轮换责任** |
| 已正式登记 | `IQ-21` | 非生产凭证政策许可不等于实际凭据签发、注册、存储、分发、使用或部署授权 |
| 已正式登记 | `IQ-10` | 入口和环境方向已获确认；实际 DNS、Nginx、TLS、网络与部署操作仍需单独授权 |
| 无实施/生效授权 | `Q5`、`Q8c` 及 `Q10c`/`Q10d`/`K1` 的落地 | `Q5` 无认证存储授权；`Q8c` 无 JWT 验签实现授权；`Q10c`/`Q10d`/`K1` 仅处于 `OWNER_DECIDED`，无正式登记、部署、编码或实施授权 |
| 责任方确认 | `Ds Bit` 团队 | 仅确认 IQ-11 所述 OAuth 客户端注册与 `client_secret` 轮换职责（POC 未新增或修改责任方确认） |
| 技术分析/建议 | 本报告第 2～10 节 | 仅为 PoC 观察与决策输入，不是正式登记、批准或实施 |
| 尚待 Owner 决定 | 第 11 节勾选项 | 包括环境偏差接受、`OD-Q3A-02` 密钥管理责任与 Admin API 整改方向、POC-09 Owner 签收、POC-05 证据缺口处置与后续是否另立工单；Q10c/Q10d/K1 参数已 `OWNER_DECIDED`，不再列为待决参数 |

## 2. POC-01：隔离条件与基线启动

### 2.1 执行环境与隔离事实

- 云主机 `vm`：Ubuntu 22.04.5，内核 6.6.95；初始无 Docker，外网可访问镜像下载；`apt` 源返回 503，故使用静态二进制与 `crane` 离线导入镜像。
- Docker：静态 `docker-29.10.2.tgz`；`dockerd` 在 `rootlesskit v2.3.1` + `unshare -n` 的独立 netns 中启动，参数含 `--bridge=none --storage-driver=vfs --iptables=false --ip6tables=false --ip-forward=false --ip-masq=false --userland-proxy=false`。
- 容器运行：`poc-hydra-pg-20261223`（`postgres:16.9-alpine`，`--user 70:70`）与 `poc-hydra-as-20261223`（`oryd/hydra:v2.3.0`，镜像内 `nonroot`）；两者均 `--network=host --pid=host`、`restart=no`、无端口发布、无特权。
- 关键隔离证据（采集于 2026-12-23T03:05:34Z）：
  - `dockerd_netns=net:[4026532740]`，宿主当前 `netns=net:[4026531840]`，**不同**；
  - 隔离 netns 接口仅 `lo UNKNOWN 127.0.0.1/8 ::1/128`，`ip route` 为空；
  - `docker network ls` 仅内置 `host`、`none`（`bridge` 已禁用，无自定义网络）；
  - 从宿主 netns 访问 `127.0.0.1:4444`、`4445`、`5432` 均 `UNREACHABLE`；
  - `docker port` 无任何发布端口，`PublishAllPorts=false`；
  - Hydra 容器 `Mounts=[]`；PostgreSQL 仅挂载 PoC 命名卷 `poc-hydra-pgdata-20261223:/var/lib/postgresql/data`（`Type=volume`，非主机 bind、非业务卷、非密钥目录）；
  - 容器环境白名单检查 `URLS_SELF_ISSUER=http://127.0.0.1:4444`、`DSN` 仅 `127.0.0.1:5432`；扫描 `dsb.0668xgwl.com`、`icpdf`、`morrishk`、`G0` 等生产/G0 特征命中 **0**；合成客户端名称明确标注 `POC_ONLY_NOT_A_CREDENTIAL`。

### 2.2 五项隔离/有效期条件核验

| 条件 | 结果 | 证据摘要 |
|---|---|---|
| 独立 Docker 网络，不加入 G0/业务网络 | PASS（网络隔离） | `unshare -n` 独立 netns，仅 `lo`、空路由表；无自定义 Docker 网络；宿主不可达 PoC 端口 |
| 不挂业务卷、业务配置或密钥目录 | PASS | Hydra `Mounts=[]`；PostgreSQL 仅 PoC 命名卷 `poc-hydra-pgdata-20261223`；无主机 bind mount |
| 不开放公网入口 | PASS | 无 `-p`、`PortBindings={}`、`PublishAllPorts=false`；仅隔离 netns 内 `127.0.0.1` 监听；宿主访问被拒绝 |
| 不配置生产/G0 地址与凭据 | PASS | `URLS_SELF_ISSUER`/DSN/监听地址均为 `127.0.0.1`；敏感特征扫描 0 命中；凭据均为 PoC 一次性合成并标注 `POC_ONLY_NOT_A_CREDENTIAL` |
| 有效期上限 7 天 | PASS | 2026-12-23 启动，最迟 2026-12-30；实际于 2026-12-23T03:24Z 完成 POC-09 销毁；`restart=no` |

**POC-01 Reviewer 判定：CONDITIONAL_PASS（有条件通过）。** 网络隔离、挂载隔离、公网入口隔离证据较充分；但**执行环境不符合原授权指定的本机 Docker 条件**，且 `PidMode=host` 属于明确的 PID 隔离弱化项。因此 `ENVIRONMENT_DEVIATION = PENDING_OWNER_DECISION`，不得自动视为已满足原授权；Owner 应在以下两个独立选项中选择（见 11.5）：
- **ENV-DEV-01：** 接受本次云主机 rootless Docker 产生的技术证据，但**明确不等于本机 Docker 环境验收**；
- **ENV-DEV-02：** 要求本机具备 Docker 后，重新执行必要的隔离验证（不自动否定本次技术发现）。

**额外披露：** 容器 `PidMode=host` 与 rootless Docker 的 `NetworkMode=host` 均为 sandbox 限制下的适配写法；`PidMode=host` 使容器进程与 `dockerd` 共享 PID 命名空间，是相对默认 PID 隔离的弱化项。容器进程宿主 UID/GID 为 `65532:65532`（非 root），且无主机目录挂载。

### 2.3 Hydra 基线

- Hydra `v2.3.0`（Git Hash `ee8c339ddada3a42529c0416897abc32bad03bbb`）；PostgreSQL `16.9-alpine`；全部 Hydra 迁移成功应用。
- 启动方式：`hydra serve all --dev`；监听 public `127.0.0.1:4444`、admin `127.0.0.1:4445`；`STRATEGIES_ACCESS_TOKEN=jwt`、`TTL_ACCESS_TOKEN=270s`；`URLS_SELF_ISSUER=http://127.0.0.1:4444`（**POC-only 合成 issuer，不是 Q10c 已决定的任一环境 Issuer，也不作为生产值**）。
- OIDC Discovery（`/ .well-known/openid-configuration`）关键字段：`issuer=http://127.0.0.1:4444`，`jwks_uri=http://127.0.0.1:4444/.well-known/jwks.json`，`token_endpoint=/oauth2/token`，`authorization_endpoint=/oauth2/auth`，`revocation_endpoint=/oauth2/revoke`；`introspection_endpoint=null`；`grant_types_supported` 含 `client_credentials`；`id_token_signing_alg_values_supported=["RS256"]`。
- JWKS 示例：初始包含 access-token 密钥 `poc-rs256-20261223-01` 与 Hydra 内部 `hydra.openid.id-token` 密钥 `7e5bae9a-c9d0-4d3e-9457-6e2c6410ab0b`；所有对外 JWK 均无 `d`。说明 JWKS 同时发布多个密钥集的公钥，RS 必须按 `kid` 选择并管理密钥退役。

## 3. POC-02：Hydra 签发与独立测试 RS 头校验

### 3.1 Hydra 侧观察

- 临时合成客户端：`client_id=poc-cc-client-20261223`，`grant_types=["client_credentials"]`，`response_types=["token"]`，`scope="api.read api.write"`，`audience=["dsbit-business-api"]`，`token_endpoint_auth_method=client_secret_basic`，`access_token_strategy=jwt`。
- Token 响应：HTTP 200，`token_type=bearer`，`expires_in=269/270`；JWT 头为 `{"alg":"RS256","kid":"poc-rs256-20261223-01 或 -02","typ":"JWT"}`。
- Token 声明：`iss=http://127.0.0.1:4444`；`sub=client_id`；`client_id=poc-cc-client-20261223`；`iat`/`nbf`；`exp=iat+270`；`jti`；`ext={}`；**`scp=["api.read"]`（数组，无 `scope` 字符串声明）**。
- **audience 实测**：请求参数带 `audience=dsbit-business-api` 时 `aud=["dsbit-business-api"]`；不带 `audience` 时 `aud=[]`。因此客户端必须显式请求 audience，RS 必须要求精确 `aud` 并拒绝空数组/缺失。
- JWKS 公钥检查：所有返回 key 的 `has_private_d=false`。

### 3.2 独立测试 RS（POC-only，非正式 Q8c）

> 该测试 RS 仅用于 PoC 验证；不写入 `icpdf-extractor` 正式 RS 代码，不构成 Q8c 实现或授权。

测试 RS 配置：只允许 `RS256`；拒绝 `jku`/`x5u`/`jwk`/`x5c`/`crit` 头；必须 `kid`；精确匹配 `iss`、`aud=dsbit-business-api`；`leeway=30s`；`require=["exp","iat","iss","aud"]`；未知 `kid` 最多一次强制刷新 JWKS。测试结果全部符合预期：

| 用例 | 期望 | 实测 |
|---|---|---|
| Hydra 签发合法 RS256 JWT | 接受 | 接受（`ok`） |
| `alg=none` 无签名 Token | 拒绝 | 拒绝（`alg_not_allowed`） |
| `HS256` 对称密钥 Token | 拒绝 | 拒绝（`alg_not_allowed`） |
| `HS256` 使用 RSA 公钥 PEM 作 HMAC 密钥（算法混淆） | 拒绝 | 拒绝（`alg_not_allowed`） |
| RS256 带 `jku` 头 | 拒绝 | 拒绝（`forbidden_header`） |
| RS256 带 `x5u` 头 | 拒绝 | 拒绝（`forbidden_header`） |
| RS256 带内嵌 `jwk` 头 | 拒绝 | 拒绝（`forbidden_header`） |
| 自签合法 RS256 正常对照 | 接受 | 接受（`ok`） |
| 错误 `iss` | 拒绝 | 拒绝（`InvalidIssuerError`） |
| 错误 `aud` | 拒绝 | 拒绝（`InvalidAudienceError`） |
| 空 `aud=[]` | 拒绝 | 拒绝（`MissingRequiredClaimError`） |
| 超过 skew 的过期 Token | 拒绝 | 拒绝（`ExpiredSignatureError`） |

**scope 声明格式发现：** Hydra v2.3 的 JWT access token 实际声明键为 `scp`（`List[str]`），不是 `scope` 字符串。Q10d 参数已由 Owner 决定（见 11.2）；若后续实施采用 Hydra，RS 必须显式解析并校验 `scp` 数组（或明确声明的兼容映射），不能假设 `scope` 字段存在；本 PoC 未将 scope 策略实现为正式 Q8c。

## 4. POC-03：S1 哈希存储、运行身份分离与 Admin API 私钥暴露（Q5 R2）

- **客户端 secret 存储**：`hydra_client.client_secret` 长度 94，`split_part($,2)=pbkdf2-sha256`，`i=25000,l=32`；`client_secret_expires_at=0`（PoC 未设置到期，生产需结合 IQ-11 客户端 secret 生命周期管理）。
- **日志泄漏检查**：Hydra 与 PostgreSQL 容器日志中均未出现客户端 secret 字面量、`SECRETS_SYSTEM` 字面量或 PostgreSQL 密码字面量（均为 `false`）。
- **运行身份分离**：Hydra 容器 `Config.User=nonroot`；宿主进程实测 UID/GID `65532:65532`；public `127.0.0.1:4444` 与 admin `127.0.0.1:4445` 分离监听。
- **Admin API 暴露面实测**：
  - public 端口访问 admin 路径 `/admin/keys/...` 返回 `404`；
  - 宿主 netns 访问 `127.0.0.1:4445` 连接拒绝；
  - **但在隔离 netns 内、无任何认证头访问 `GET /admin/keys/hydra.jwt.access-token/poc-rs256-20261223-02` 返回 HTTP 200，响应 `{"keys":[...]}` 内含 `d`、`p` 等私钥字段（12 个字段）**；创建 JWK 的 Admin 响应同样返回含 `d=true` 的私钥材料。
- **结论（Q5 R2 关键证据 / Reviewer 判定：通过但发现重大架构风险）**：Hydra v2.3 Admin API 默认未认证且具备导出私钥能力，相当于“私钥托管控制面”。数据库中的客户端 secret 哈希存储**不代表** JWT 签名私钥具备不可导出保护；Admin API 的访问权限实际上具有签名密钥控制权，仅区分 public/admin 两个监听端口不构成完整管理面安全控制。即使 RS 验签逻辑完全正确，Admin API 被未授权访问仍可能导致整个 JWT 信任体系失陷。
  - **Reviewer 建议：不接受未经整改的 Admin API 暴露方案；** 必须明确 Admin API 的网络边界、认证、授权、审计和运维访问责任；单独决定是否需要 KMS/HSM 或其他不可导出密钥管理方案；将 JWT 签名密钥管理责任与 IQ-11 的 `client_secret` 轮换责任严格分开。该发现应作为 OD-Q3A-02 的重要决策输入，**不得**直接认定 Hydra 已满足正式生产密钥管理要求。
  - 本 PoC 未实施任何正式 Q5 存储、Admin API 认证/网络加固或权限改造，也未生成任何整改授权。

## 5. POC-04：常规切签与旧公钥保留

- 密钥时间线（Hydra `hydra_jwk.created_at` 与快照）：
  - 2026-12-23T03:00:50.197598Z 创建 `poc-rs256-20261223-01`（旧密钥）；
  - 2026-12-23T03:01:44.382356Z 创建 `poc-rs256-20261223-02`（新密钥，切签时刻 `t0`）；
  - 切签后立即申请的 Token 头 `kid` 变为 `poc-rs256-20261223-02`；
  - 2026-12-23T03:16:46Z（约 `t0+902s`）JWKS 快照：旧公钥 `-01` 仍存在，`has_private_d=false`；
  - 2026-12-23T03:21:46Z（约 `t0+1201s`）JWKS 快照：旧公钥 `-01` 仍存在，`has_private_d=false`；
  - 2026-12-23T03:21:57Z 通过 Admin API 删除旧密钥 `-01`（HTTP 204；精确 `t_before_delete=1797996117.615033`，即 `03:21:57.615033Z`）；**旧公钥在切签时刻 `t0` 后继续保留约 1213.23s**（`t_before_delete - t0 = 1213.2327s`）。旧密钥自身从创建（`03:00:50.197598Z`）至删除的总存续时间约 **1267.42s**，另行记录，不用于切签后保留结论。
- **机制说明**：Hydra v2.3 在新增第二枚签名密钥后自动用新密钥签发新 Token，但**不会自动删除旧公钥**；旧公钥保留与下架依赖显式运维操作（Admin API/CLI 删除）。因此生产需要明确的轮换作业、保留下界闸门与下架审批记录。
- **结论**：PoC 实测旧公钥在切签时刻 `t0` 后继续保留约 **1213s**，满足工单“≥900s”与“600s 缓存下 ≥1200s”的切签后保留下界；该 `1213s` 不是旧密钥自身创建至删除的总存续时间。

## 6. POC-05：旧密钥下架、RS 缓存失效与四个时间点

> **与 K1 的边界：** 本节记录的是“签名公钥信任窗口 / RS JWKS 缓存”的时间线；K1 的 `300s` 是 Token 自身 `TTL+skew` 的自然过期窗口（Owner 已决定 K1 选项 A）。二者必须分开记录、分开验收；旧公钥保留 900/1200s 不代表 Token 可存活 900/1200s（Token 仍严格受 270s+30s 限制）。

> **Reviewer 判定：POC-05 = PARTIALLY_PASSED（部分通过）。** 缓存行为与诊断 Token 的下架时序验证成立，但**最后一枚 Hydra 实际签发旧 Token 的最终拒绝时间证据不完整**；原始临时 Hydra/测试数据库已按 POC-09 销毁，当前无法补测，必须如实标记 `NOT_DIRECTLY_OBSERVED`，不得用推导值或离线诊断 Token 的拒绝时间替代。

**强制证据字段：**

```text
HYDRA_ISSUED_OLD_TOKEN_ISSUED_AT=2026-12-23T03:01:22Z
HYDRA_ISSUED_OLD_TOKEN_EXP=2026-12-23T03:05:52Z
HYDRA_ISSUED_OLD_TOKEN_AUD=[]
HYDRA_ISSUED_OLD_TOKEN_FINAL_REJECTION_TIME=NOT_DIRECTLY_OBSERVED
POC-05_EVIDENCE_GAP=DISCLOSED
```

### 6.1 实测四个时间点（UTC）

| 指标 | 实测时间/值 | 说明 |
|---|---|---|
| 1. JWKS 下架时间 | **2026-12-23T03:21:57Z** | `DELETE /admin/keys/hydra.jwt.access-token/poc-rs256-20261223-01` HTTP 204；删除前 `t_before=03:21:57Z`，删除后立即 GET JWKS 已无 `-01`，仍有 `-02` 与内部 id-token key |
| 2. RS 缓存失效触发时间 | **2026-12-23T03:22:57Z** | 测试 RS 于 `03:21:57Z` 加载 JWKS，缓存 TTL=60s；`loaded_at+60s` 即到期触发刷新 |
| 3. RS 实际停止接受旧密钥 Token 时间 | **2026-12-23T03:22:58Z**（针对离线诊断旧密钥 Token） | 到期后首次验证请求触发 JWKS 刷新；旧 `kid` 不在新 JWKS 中，返回 `unknown_kid_after_one_refresh`；新 `kid=-02` 同时仍接受。该时间仅证明“下架+缓存”机制，不替代第 4a 项 Hydra 实际 Token 最终拒绝时间 |
| 4a. 最后一枚 Hydra 签发旧密钥 Token（真实样本） | 签发 **03:01:22Z**；`exp=03:05:52Z`；`aud=[]`；**`FINAL_REJECTION_TIME = NOT_DIRECTLY_OBSERVED`** | 该 Token 头 `kid=-01`、`alg=RS256`，签名在旧公钥 `-01` 下验证有效；因首次 POC 请求省略 `audience` 导致 `aud=[]`（PoC 工件，非合法业务 audience Token）。**实际最终拒绝时间未被直接观测**：原始 Hydra/测试环境已销毁，无法补测；`exp+30s=03:06:22Z` 仅为基于规则的推导截止，不是观察值；POC-07 的 `03:06:57Z` 拒绝属于 `kid=-02` 的另一枚 Token，也不能作为本项证据。 |
| 4b. 诊断旧密钥 Token（离线自签，PoC-only） | 签发时间 `03:21:57Z` 前；最终拒绝时间 **03:22:58Z** | 使用 PoC 临时旧私钥 JWK 离线签发 `aud=dsbit-business-api`、长 `exp` 的 POC-only 诊断 Token，仅用于隔离“下架+缓存”机制；**不是 Hydra 签发，不能替代 4a 的 Hydra 实际 Token 拒绝时间证据**；删除前接受、删除后立即缓存命中仍接受、03:22:58Z 缓存刷新后拒绝 |

### 6.2 补充实测

- 删除后冷缓存 RS（首次拉取 JWKS）验证旧密钥诊断 Token：立即拒绝 `unknown_kid_after_one_refresh`（首次加载 + 一次未知 kid 强制刷新，共 2 次拉取）；新密钥 Token 同时接受。
- 删除后缓存命中 RS（缓存未到期）：旧密钥诊断 Token 仍被接受（缓存中的旧公钥继续可用，直到 TTL 到期）；新密钥 Token 也接受。
- **600s 缓存受控时钟测试**：删除前于 `t_cache=03:21:57Z` 加载 JWKS；删除后 `t_cache+599s` 旧密钥 Token 仍接受；`t_cache+601s` 触发刷新并拒绝 `unknown_kid_after_one_refresh`。**该受控时钟测试不是 600 秒实际墙钟等待**（报告已如实披露）；生产若采用 600s 缓存，应按“≥1200s 旧公钥保留”执行（本次旧公钥在切签后实际保留约 1213s，已满足）。
- **证据缺口处置：** 若 Owner 后续要求补齐 `HYDRA_ISSUED_OLD_TOKEN_FINAL_REJECTION_TIME` 的直接观察值，只能另立受控 PoC 工单并单独授权后重测；在此之前保持 `POC-05_EVIDENCE_GAP=DISCLOSED`，不得在已销毁环境上推断或补齐为“已观测”。

## 7. POC-06：300s 预算与过期边界

- Hydra 配置 `TTL_ACCESS_TOKEN=270s`，实测 JWT `exp-iat=270s`，`expires_in=269/270`；`skew=30s` 时总接受窗口 = **270+30=300s**，未出现 360s。
- 独立测试 RS 以真实时钟验证：
  - 有效 Hydra Token 在 03:03:55Z 接受；
  - 构造 `exp=now-31s` Token 拒绝（`ExpiredSignatureError`）；`exp=now-29s` Token 接受（skew 内）；
  - `nbf=now+35s` Token 拒绝（`ImmatureSignatureError`）；
  - 使用可信密钥签发的 `exp-iat=365s` 长期 Token，在 RS 开启纵深校验 `max_lifetime=300s` 时拒绝（`token_lifetime_exceeds_max`）；`exp-iat=300s` 在签发时刻接受；
  - POC-07 中真实 Token（`exp=03:06:14Z`）在 `03:06:57Z`（超过 `exp+30s`）实测拒绝 `ExpiredSignatureError:Signature has expired`。
- **注意**：`exp-iat ≤ 300s` 的 RS 校验属于可选纵深防御；主约束仍应落在 AS TTL 配置与运维检查。`skew` 不应加到 300s 之外；若采用 30s skew，TTL 必须 ≤270s。时区无关，依赖 UTC 与 NTP；本 PoC 在同一沙箱时钟下，未测试跨主机时钟漂移。

## 8. POC-07：客户端停用与 K1 选项 A（Owner 已决定）

- 操作：通过 Admin API `DELETE /admin/clients/poc-cc-client-20261223` 删除一次性合成客户端（HTTP 204；随后 `GET` 返回 404）。Hydra v2.3 的该客户端表/CLI 未提供独立 `disabled` 字段，PoC 以删除客户端作为“停用”语义。
- 结果：
  - 新 Token 请求立即返回 **HTTP 401 `invalid_client`**；
  - 删除前已签发的 JWT（`kid=-02`，`iat=03:01:44Z`，`exp=03:06:14Z`，`aud=dsbit-business-api`）在删除后立即验证仍 **接受**；
  - 同一 Token 在 `03:06:57Z`（`exp+30s` 之后）验证被拒绝：`ExpiredSignatureError:Signature has expired`。
- **K1 选项 A 结论与 Owner 决定**：无 S4 撤销名单时，停用客户端可立即阻止新签发，但已签发 JWT 仍可在 RS 被接受到 `exp+skew`（≤300s）；不能提供快于 300s 的即时撤销。Owner 已于 2026-12-23 在 `OWNER_DECISION_Q10CD_K1_PARAMS_20261223.md` 中决定 K1 采用**选项 A**（状态 `OWNER_DECIDED`，不引入 S4 撤销名单，依赖不超过 300s 的自然过期窗口）。选项 B（S4 撤销存储/状态查询）为**未选择的备选方向**，会引入 Q5 存储依赖、Q8c 验签扩展及 AS/RS 故障耦合；本 PoC 未实施，且该 Owner 决定不构成任何实施授权。

## 9. POC-08：JWKS/AS 不可用与未知 `kid` 的 fail-closed

- 未知 `kid`（live JWKS）：测试 RS 在已缓存 JWKS 的情况下对未知 `kid` 只执行 **1 次**强制刷新（`refresh_delta=1`），刷新后仍无该 `kid`，拒绝 `unknown_kid_after_one_refresh`。
- JWKS 不可用（冷缓存，指向关闭端口）：直接拒绝 `jwks_unavailable`，`fetch_errors=1`。
- JWKS 不可用（热缓存）：在缓存 TTL 内，已知 `kid` 仍从缓存公钥验证通过（无每次请求 AS 依赖）；TTL 到期后刷新失败则拒绝 `jwks_unavailable` 并清空缓存。此行为属于“有界缓存可用性”；若 Owner 要求 AS 不可用时立即拒绝所有 Token，需要把缓存 TTL 设为 0 或额外策略，但会牺牲可用性/增加 AS 耦合。
- **实际停止 Hydra 验证**：2026-12-23T03:23:22Z 执行 `docker stop -t 5 poc-hydra-as-20261223`，返回 0；隔离 netns 内访问 `4444` 产生连接错误。冷缓存 RS 拒绝 `jwks_unavailable`；停止前已热缓存的 RS 在 TTL 内仍接受新密钥诊断 Token，TTL 到期刷新失败后拒绝 `jwks_unavailable`。
- 撤销存储不可用：K1 选项 A（Owner 已决定）无 S4 存储，因此无此依赖；若未来改选未选择的选项 B，必须另行决策并明确撤销状态查询失败时 `fail-closed`（拒绝），同时对 AS/RS 依赖做可用性评估。

## 10. POC-09 销毁结果

- 2026-12-23T03:24:06Z～03:24:20Z 完成销毁并核验：删除全部 POC 容器、命名卷、镜像；停止 rootlesskit/dockerd/containerd；删除 `/tmp/hydra-poc-*` 下工具、镜像 tar、临时密钥/配置/证据目录；恢复 `/etc/subuid`、`/etc/subgid` 为原始 `user:100000:65536` 并校验哈希一致；确认无残留 PoC 进程、临时挂载或 `/tmp/hydra-poc*` 文件。
- **Reviewer 复核判定：执行记录基本通过，清理流程完整；但 POC-09 Owner 核验尚未完成。** 按原工单责任分离，执行 Agent 完成清理不等于 POC-09 完成 Owner 签收；状态保持 **`PENDING_OWNER_VERIFICATION`**，由 `wuxiaoxian` 对照命令输出确认后才能签收。
- 详细命令输出与核验记录见同目录 `ORY_HYDRA_POC_DESTRUCTION_RECORD_20261223.md`。

## 11. 对 Q10c / Q10d / OD-Q3A-02 / K1 的 Owner 决策同步与剩余决策事项

Owner 已于 2026-12-23 在 `OWNER_DECISION_Q10CD_K1_PARAMS_20261223.md`（状态 `OWNER_DECIDED`，签名人 `wuxiaoxian`）中对 `Q10c`、`Q10d`、`K1` 作出参数决定。本节将已决定内容作为**既有 Owner 决定**同步，并将尚未决定的 `OD-Q3A-02`、环境偏差、POC-05 证据缺口与 POC-09 签收事项单列。`OWNER_DECIDED` 不等于 `EFFECTIVE`、正式登记、部署或实施授权。

### 11.1 Q10c — Issuer（`OWNER_DECIDED`）

- **Owner 已决定（既有决定，不再列为待决）：**
  - 生产 Issuer 为 `https://auth.dsbit.0668xgwl.com`；
  - staging/dev 使用对应独立环境域名；
  - 严格精确匹配、无尾斜杠、单环境单 Issuer。
- `OWNER_DECIDED` 不等于 `EFFECTIVE`、正式登记、DNS/TLS/部署或实施授权；各环境主机名、DNS、TLS 与部署配置仍需按对应授权流程落实。本报告不新增、改写或推断 Owner 决策文件中的环境字面值。
- PoC 仅使用 `http://127.0.0.1:4444` 作为合成 issuer，不能作为生产/staging/dev 取值；不得将 API Base URL 或 PoC 回环地址当作 `iss`。实现侧应按 Owner 已决定规则执行严格精确匹配，禁止多 `iss` 通配、前缀匹配或跨环境放宽。

### 11.2 Q10d — JWT 验签参数与 300s 预算（`OWNER_DECIDED`）

**Owner 已决定参数（`OWNER_DECIDED`，不等同 `EFFECTIVE` 或实施授权）：**

| 参数 | Owner 决定 | PoC 依据/说明 |
|---|---|---|
| 签名算法 | `RS256` | Hydra 实际签发 `RS256`；独立测试 RS 拒绝 `none`/`HS*` 及 `jku`/`x5u`/`jwk` 头 |
| 有效接受窗口 | `TTL=270s + skew=30s = 300s` | 实测 `exp-iat=270s`；`exp-31s` 拒绝、`exp-29s` 接受；未扩大到 360s |
| JWKS 缓存 | 缓存 `300s`，上限 `600s` | 600s 缓存测试为受控时钟测试，不是 600 秒实际墙钟等待 |
| 未知 `kid` 刷新 | 单次刷新，冷却 `30s` | 未知 `kid` 最多一次强制刷新后仍未知则拒绝 |
| JWKS/AS 失败策略 | `fail-closed` | 冷缓存不可用拒绝；缓存到期刷新失败拒绝 |

**仍待决/需要在实施设计中冻结的技术细节（不是 Owner 已决参数，不授权编码）：**

- `aud` 的最终契约与校验实现：PoC 观察到只有请求携带 `audience` 时 `aud` 才非空，否则为 `[]`；精确 audience 目标值及空/错值拒绝策略需在实施设计中冻结。
- `scp` 数组与 `scope` 的兼容策略：Hydra v2.3 实测声明键为 `scp` 数组（无 `scope` 字符串），RS 解析与映射方式需在实施设计中明确。
- `kid` 必填、JWKS 密钥选择、未知 `kid` 刷新与冷却的具体实现细节，以及 JWKS 刷新计数/告警。
- `exp`/`iat`/`nbf` 等必需声明的完整集合，以及是否启用 `exp-iat ≤ 300s` 的 RS 纵深校验（PoC 已验证候选行为，但未作为 Owner 已决参数）。
- `fail-closed` 在冷缓存、热缓存 TTL 内和 AS/JWKS 不可用场景下的具体可用性边界与测试口径。
- 旧公钥保留下限、轮换与下架操作、生产网络路径 IQ-22 适配：不属 Q10d 已决参数范围；密钥管理责任归 `OD-Q3A-02`（仍 `OPEN`），网络/DNS/TLS 仍需单独授权。

### 11.3 OD-Q3A-02 — JWT 签名密钥管理与轮换责任（`OPEN`）

PoC 发现 Hydra Admin API 可无认证读取/返回私钥 JWK，Hydra 数据库/服务侧密钥托管不具备 HSM 不导出语义；Reviewer 判定这是**重大架构风险**，不接受未经整改的 Admin API 暴露方案。`Q10c`/`Q10d`/`K1` 的参数决定不关闭 `OD-Q3A-02`，也不解决 Admin API 私钥导出风险。建议 Owner 选择独立于 `IQ-11`（客户端 secret 轮换）的责任矩阵，至少明确：

- 密钥生成责任人/环境（AS 内建 vs KMS/HSM/外部密钥管理）；
- Admin API 的网络边界、认证、授权、审计和运维访问责任（禁止仅以 public/admin 双端口作为完整控制）；
- 私钥保管、备份、恢复与导出控制（是否采用 KMS/HSM 或其他不可导出密钥管理方案需单独决定）；
- 常规轮换周期与切签操作责任人（当前 PoC 需手动添加/删除 JWK；Hydra 不会自动删除旧公钥）；
- 紧急泄露撤销流程（新密钥切换 + 旧公钥下架 + 已签发 Token 的最长 300s 窗口处置）；
- 旧公钥保留下架窗口（至少覆盖最大有效窗口与 RS 缓存：≥900s / 600s 缓存 ≥1200s；POC-04 已证明切签后保留约 1213s 可行）；
- **旧公钥删除前检查闸门（Reviewer 第三轮提醒，纳入 OD-Q3A-02 轮换设计）：** 旧公钥最短保留时间必须与实际生效的 JWKS 缓存上限绑定（如 300s 缓存对应 ≥900s，600s 上限对应 ≥1200s，并留出操作余量）；删除前须核验缓存过期/最大 TTL 条件并留存审批或检查记录，不得把本次约 1213s 实测值直接固化为固定轮换规范，也不得允许运维提前删除旧公钥；
- `kid` 台账与审计证据归档。

- **待 Owner 决定：** `OD-Q3A-02` 责任归属矩阵与批准方式；是否另行决定 KMS/HSM 或 Admin API 整改；不得把 `IQ-11` 的 `client_secret` 轮换解释为 JWT 签名密钥管理责任，也不得直接认定 Hydra 已满足正式生产密钥管理要求。

### 11.4 K1 — Token 撤销传播（`OWNER_DECIDED`）

- **Owner 已决定（既有决定，不再列为 A/B 待选）：** 选择**选项 A**，不引入 S4 撤销名单，依赖不超过 `300s` 的自然过期窗口（`OWNER_DECIDED`，签名人 `wuxiaoxian`，2026-12-23）。
- **选项 A（已决定，PoC 已实测）**：停止签发（客户端删除/停用）+ 已签发 Token 依赖 `TTL+skew ≤300s` 自然过期；无需新增 Q5/Q8c 状态查询与 AS 每请求耦合；无法快于 300s 撤销，已签发 Token 在窗口内仍被接受。
- **选项 B（未选择的备选方向，未实施）**：引入 S4 撤销名单/状态查询可支持快于 300s 或即时撤销，但会新增 S4 存储（Q5 无授权）、RS 验签扩展（Q8c 无授权）、AS/RS 故障耦合与可用性/一致性要求；本 PoC 未实施。若未来改变 Owner 已决方向，须另行 Owner 决定并另立工单授权。
- `OWNER_DECIDED` 不等于 `EFFECTIVE`、实施授权或正式登记变更；本报告未实施任何 K1 变更。

### 11.5 环境偏差与后续授权（独立决定项）

- **环境偏差必须单独决定，不得自动视为满足原授权：**
  - [ ] **`ENV-DEV-01`：** 接受本次云主机 `vm` + rootless Docker 隔离 netns（含 `--pid=host` 弱化偏差）产生的技术证据，但**明确不等于本机 Docker 环境验收**；
  - [ ] **`ENV-DEV-02`：** 要求本机具备 Docker 后重新执行必要隔离验证（需先具备本机 Docker 条件；不自动否定本次技术发现）。

- **其余待 Owner 勾选/决定：**
  - [ ] 确认 POC-05 证据缺口处理：本报告已标记 `NOT_DIRECTLY_OBSERVED`，或另立受控工单补测；
  - [ ] 复核 POC-09 销毁记录并签收（由 `wuxiaoxian` 对照命令输出确认；当前 `PENDING_OWNER_VERIFICATION`）；
  - [ ] 决定 `OD-Q3A-02` 的 JWT 签名密钥管理责任、Admin API 整改边界及是否采用 KMS/HSM 等不可导出密钥方案（仍 `OPEN`）；
  - [ ] 是否另行授权下一阶段工作（另立工单并单独授权）；本报告不自动产生任何 AS 安装/编码/部署、凭据、DNS/Nginx/TLS、Q5、Q8c 或正式登记变更授权。

> **已完成的参数决策不重复列为待决：** `Q10c`、`Q10d`、`K1` 参数已由 Owner 在 `OWNER_DECISION_Q10CD_K1_PARAMS_20261223.md` 中决定（`OWNER_DECIDED`），但仍未正式登记、未生效、未授权部署或实施；后续如需正式登记/落地，应另立工单或按既有治理流程单独授权。

### 11.6 建议下一步决策顺序（Reviewer 建议）

1. Owner 决定是否接受云主机 rootless Docker 环境偏差（`ENV-DEV-01` / `ENV-DEV-02` 二选一）；
2. 正式注明 POC-05 最后一枚 Hydra 签发旧 Token 的拒绝时间证据缺口（本报告已标记 `NOT_DIRECTLY_OBSERVED`；如需补齐，另立受控工单）；
3. Owner 复核 POC-09 销毁记录并签收；
4. 单独处理 `OD-Q3A-02` 的 JWT 签名密钥管理责任及 Admin API 私钥导出风险；
5. 按单独授权流程处理 `Q10c`/`Q10d`/`K1` 的正式登记与实施准备（参数已 `OWNER_DECIDED`，不再重复作参数二选一；不构成实施授权）；
6. 如需下一阶段工作，另立工单并单独授权；**不要立即进入 Hydra 安装、部署或正式 RS 编码**。

## 12. 证据索引（均已脱敏；原始临时目录已在 POC-09 销毁）

| 证据 ID | 内容 | 关键结果/时间 |
|---|---|---|
| `E-POC-01` | 隔离条件、netns、挂载、端口、环境扫描、基线 | 03:05:34Z 采集；网络/挂载/公网入口/凭据/时限证据充分；POC-01 为 `CONDITIONAL_PASS`（非本机 Docker、`--pid=host` 弱化，环境偏差待 Owner） |
| `E-POC-02` | Hydra 签发 + 独立测试 RS 头/声明用例 | 全部期望匹配；`none`/`HS256`/`jku`/`x5u`/`jwk` 均拒绝；合法 token 接受 |
| `E-POC-02S` | Hydra JWT `scope` 声明格式 | `scp=["api.read"]`，无 `scope` 字符串 |
| `E-POC-03` | 客户端 secret 哈希、日志检查、Admin API 私钥返回 | `pbkdf2-sha256` 长度 94；Admin GET 无认证 200 且返回 `d/p`；**重大架构风险** |
| `E-POC-04` | 切签与 900s/1200s JWKS 快照 | 切签 `t0=03:01:44.382356Z`；902s、1201s 快照旧公钥仍在；旧公钥在 `t0` 后保留约 1213.23s 至删除；旧密钥自身创建至删除约 1267.42s（另行计算） |
| `E-POC-05` | 下架/缓存失效/停止接受/旧 Token 四时间点 | 下架 03:21:57Z；缓存失效触发 03:22:57Z；停止接受（诊断 Token）03:22:58Z；Hydra 实际旧 Token 签发 03:01:22Z/exp 03:05:52Z，**`FINAL_REJECTION_TIME=NOT_DIRECTLY_OBSERVED`**；POC-05 = `PARTIALLY_PASSED` |
| `E-POC-06` | 270s TTL、30s skew、nbf、300s 上限 | 全部期望匹配；过期/长期 Token 拒绝；`exp-29s` 接受 |
| `E-POC-07` | 客户端删除与既有 JWT 自然过期 | 删除 204；新 token 401；既有 token 删除后仍接受；03:06:57Z 过期拒绝 |
| `E-POC-08` | 未知 kid、JWKS/AS 不可用 fail-closed | 未知 kid 一次刷新后拒绝；冷缓存拒绝；热缓存 TTL 内接受、到期拒绝；03:23:22Z 实际停 Hydra 复核 |
| `E-POC-09` | 销毁、路径清理、恢复 subuid/gid | 03:24:06Z～03:24:20Z；无残留容器/镜像/卷/进程/临时目录；subuid/gid 哈希恢复一致；执行记录基本通过，`PENDING_OWNER_VERIFICATION` 待 Owner 签收 |

## 13. 局限与未覆盖项

- 未在本地 Windows Docker 执行（环境偏差如第 0 节及 2.2 节）；未验证本机 Docker 网络隔离与端口行为；该项为独立 `ENVIRONMENT_DEVIATION: PENDING_OWNER_DECISION`。
- 仅使用 HTTP 回环 `--dev` 合成环境，**未验证 TLS/HTTPS、证书链、代理、DNS、Nginx、WAF、mTLS、真实 issuer 域名**。
- 未接入 HSM/KMS；Hydra 私钥存储在 PoC PostgreSQL 且 Admin API 可导出，不能代表正式 Q5 密钥托管；Reviewer 判定不接受未经整改的 Admin API 暴露方案。
- 未执行正式 Q8c 实现、未创建正式 Q5 S1–S4 存储、未接入生产/G0、未验证生产网络路径 IQ-22。
- 独立测试 RS 为 PoC 小脚本，仅单实例、单客户端、低并发；未做性能/HA/故障恢复/时钟漂移/多实例同步/密钥轮换自动化测试。
- 未验证 introspection（Discovery 中 `introspection_endpoint` 为 null）与撤销端点行为；未测试 Authorization Code/OIDC 登录同意流程。
- PoC 初始真实旧密钥 Token 因请求省略 audience 导致 `aud=[]`，不能作为合法业务 audience 样本；该 Token 的最终拒绝时间**未被直接观测**（`NOT_DIRECTLY_OBSERVED`），且原始环境已销毁无法补测。相关旧密钥/缓存时序使用离线诊断 Token 隔离测量，**不能替代** Hydra 实际 Token 的拒绝时间证据。
- 600s 缓存测试为受控时钟测试，不是 600s 实际墙钟等待；已在 POC-05 披露。
- 本报告不改变任何正式登记文件、`Reviewer: PENDING` 状态或 `Q5`/`Q8c` 无实施授权边界；`Q10c`/`Q10d`/`K1` 的 Owner 参数决定状态为 `OWNER_DECIDED`，不等于 `EFFECTIVE`、正式登记、部署或实施授权。未执行任何 OAuth/AS/JWT 生产授权、凭据、DNS/Nginx/TLS、部署或 Git 操作。AS 产品最终批准、Q5/Q8c 实施、JWT 签名密钥管理责任、K1 实施/生效授权与生产部署均未授予。