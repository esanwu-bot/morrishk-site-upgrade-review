# WP-A5 资源就绪矩阵（WPA_RESOURCE_READINESS_MATRIX）

| 项 | 值 |
|---|---|
| 所属工单 | `WO-MORRISHK-SITE-FOUNDATION-04`（WP-A） |
| 固定输入基线 | WO-03 提交 `c672dbe002a1a215cc0c7c1e12a4b75c47fc6ef2` 中的 `REAL_PROVIDER_RESOURCE_CHECKLIST.md`（SHA-256 `552e2da1f88b066741f87d9b6a90db04664c3f7c91dbf802965ade4ac9f8f47d`）与 `NEXT_PHASE_READINESS_SUMMARY.md` |
| **核心口径说明（防误读）** | WP-A 本轮是**纯文档/决策简报/确认函起草**工作，未申请凭证、未部署服务、未外发确认函、未配置 DNS/TLS/防火墙、未建库。因此，**WO-03 原 70 项外部物理与业务授权资源的实际可用性相对 WO-03 没有发生实质提升**；变化的只是部分资源的“需求规格、确认问题与关闭模板”被整理清楚了。WO-03 原 70 项统计（`AVAILABLE` 12 / `MISSING` 23 / `NEEDS_CONFIRMATION` 30 / `NOT_AUTHORIZED` 5）**继续有效，本矩阵不将其改写为更多 `AVAILABLE`**。与 WP-A 自身文档流转有关的变化是：WP-A 初始批准为“本地提交，暂不 push”，形成初始提交后 Owner 又明确指示“直接push 送审”，故 WP-A 审核分支送审推送授权已实际授予并执行（详见 `WPR-16` / `WPR-55` 的两时点完整记录，该授权仅限本审核分支送审，不改变任何外部服务、凭证或生产授权）；另随 2026-12-25 Owner 对 `OD-WPA-01`/`OD-WPA-02`/`OD-WPA-03` 的裁定记录，`WPR-03` 与 `WPR-04` 已由 `MISSING` 更新为 `AVAILABLE`；2026-12-26 Owner 裁定 `OD-WPA-05`～`15` 后，`WPR-25`（本地 Issuer/TTL 偏差裁定记录）亦由 `NEEDS_CONFIRMATION` 更新为 `AVAILABLE`（均仅指“已签署的 Owner 决策记录”这一纸面资源就绪，见 §2 与 §3 解读说明；WO-03 原 70 项物理资源统计仍不变，本次裁定不增加任何物理资源或外部确认的就绪度）。**`AVAILABLE` 仅表示对应资源/决策记录在纸面上可用，不等于取得 Provider 实施、认证配置、真实连接或部署授权，也不等于该资源已完成配置或验证。** |
| 状态标签规则 | “状态”列严格为四个单一标签之一：`AVAILABLE` / `MISSING` / `NEEDS_CONFIRMATION` / `NOT_AUTHORIZED`（定义与 WO-03 WP-06 完全一致）。本矩阵行编号用 `WPR-*` 与 WO-03 的 `R-*` 区分。 |

---

## 1. 与 WO-03 原 70 项资源基线的衔接

| 指标 | WO-03（`c672dbe`）原值 | WP-A 本轮后物理/授权实际变化 | 说明 |
|---|---|---|---|
| 统计总数 | 70 | 70（原 70 项无一条因 WP-A 而由非 AVAILABLE 变为 AVAILABLE） | 本文件 §2 另用 `WPR-*` 给出面向 WP-A 决策门禁的 56 项细化视图（含文档模板就绪度），两套视图用途不同、不可混算 |
| 原清单状态分布 | `AVAILABLE` 12 / `MISSING` 23 / `NEEDS_CONFIRMATION` 30 / `NOT_AUTHORIZED` 5 | 不变 | 唯一需注明的**非资源变化**：WO-03 `R-09-01` 文本写“暂不 push”是文档形成时快照，后经 Owner 批准 WO-03 分支已推送远端（Reviewer 披露项 3 已确认属时间快照差异，不构成修改 `c672dbe` 的理由） |

---

## 2. WP-A 资源就绪明细（56 项，9 类）

> 注意：已完成的“分析/模板文件”（如本包决策简报模板）标 `AVAILABLE` 时，含义仅限**纸面模板已就绪**；对应的“已签署决策记录”作为独立行另列且状态为 `MISSING` 或 `NEEDS_CONFIRMATION`，绝不混淆。

### 2.1 契约与决策材料（10 项）

| 编号 | 资源项 | 当前事实与依据 | 状态 | 补齐动作 / 关联项 | 责任方 |
|---|---|---|---|---|---|
| `WPR-01` | v4 `product.read` 冻结契约文本 | `CONTRACT_FROZEN`（SHA-256 `ac075060…`），8 字段与错误/挑战头精确规范可用 | `AVAILABLE` | 若选用 v4 则直接引用；不含搜索/展示字段 | Ds Bit / Owner |
| `WPR-02` | WP-A 目标系统与上游契约决策简报模板 | 本包 15 项 `OD-WPA-*` 均含选项、权衡与签署块，且全部 15 项均已由 Owner 裁定并记录为 `OWNER_SIGNED`（`OD-WPA-01`～`04` 于 2026-12-25；`OD-WPA-05`～`15` 于 2026-12-26） | `AVAILABLE` | 15 项 OD 均已签署；待 Reviewer 核验各签署块引用 | 本工单交付（后续 Reviewer 核验） |
| `WPR-03` | 已签署的“目标系统与宿主”Owner 决策记录（CQ-21 关闭证据） | **已具备**：Owner 于 2026-12-25 明确裁定 `OD-WPA-01` = Option A（当前 Yii2 `/api/v1` 作为过渡期产品读取 BFF/API，不接入旧站 MySQL）并接受 IQ-13 边界澄清；`OD-WPA-02` = Mode R，二者自洽，`CQ-21` 记 `CLOSED_MET`（`MET_O_ONLY`，待 Reviewer 核验）；记录见 `WPA_TARGET_SYSTEM_DECISION.md` §3/§4 签署块 | `AVAILABLE` | 无需补齐；待 Reviewer 核验签署块引用 | Owner |
| `WPR-04` | 已签署的“上游接口契约范围”Owner 决策记录（CQ-01 关闭证据） | **已具备 O 部分**：Owner 于 2026-12-25 裁定 `OD-WPA-03` = Option U2（目标契约体系 Business API v1；首版核心端点 `GET /products/search`、`GET /products/{product_business_key}`；分类端点留给 `OD-WPA-04`；候选 v1 须先补齐 5 项并经 Ds Bit 正式书面确认冻结）；候选 v1 仍 `CANDIDATE_NOT_FROZEN`，`CQ-01` 仍 `UNMET`（缺 `EC-DSB-01`/`EC-DSB-02` 与 `OD-WPA-04` 联动） | `AVAILABLE` | 决策记录已备；仍须 Ds Bit 书面确认接口范围与排期（`EC-DSB-01`）并完成候选冻结（`EC-DSB-02`） | Owner + Ds Bit 负责人 |
| `WPR-05` | 已冻结并附哈希的 Business API 契约（若选用候选端点） | 候选 v1 未冻结，IQ-05/09/15 仍 `OPEN`，OpenAPI 为候选版 | `MISSING` | Ds Bit/Reviewer/Owner 完成 Phase 0 与冻结并给 SHA-256（`EC-DSB-02`） | Ds Bit 负责人 + Reviewer + Owner |
| `WPR-06` | `product_business_key` 正式编码规范与四键关系说明 | `pbk1_<sha256>` 仍为待定设计项；`uid/pbk1` 与业务键关系未书面确认 | `MISSING` | Ds Bit 提供编码规范（`EC-DSB-05`，Owner 已定 URL 为 D1 `mpn + brand`） | Ds Bit 负责人 |
| `WPR-07` | `MpnNormalizer` 正式规范与测试向量 | `MPN-NORM-v1` 细节与向量未发布；站点仍是 `strtoupper(trim())` | `MISSING` | `EC-DSB-06` 提供规范+向量（`OD-WPA-06` 已签 N1，2026-12-26） | Ds Bit 负责人 |
| `WPR-08` | 身份状态枚举与发布状态枚举收敛字典 | 双维度 vs 单枚举冲突；发布三套命名空间不一致（`CQ-09`/`CQ-10`） | `NEEDS_CONFIRMATION` | `EC-DSB-07` 书面回复（`OD-WPA-09` 已签公开准入规则） | Ds Bit 负责人 + Owner |
| `WPR-09` | 真实发布公开策略与多文档消歧裁定（替代 `SyntheticPublicationPolicy` / 修订 `ProductLocator`） | `OD-WPA-07` 与 `OD-WPA-09` 已于 2026-12-26 记录为 `OWNER_SIGNED`（规则方向已定；含无权威排序不自动选定主文档限制）；但 `OD-WPA-07` 裁定仅“同意后续按本决定修订 SYN-012 相关规划文档，此项不构成上游数据修改或实施授权”，实际代码与已验收测试预期修订仍须后续获批实施工单 | `NEEDS_CONFIRMATION` | 后续实施工单中按已签方向修订（须另经实施授权与 Reviewer 复核） | Owner + Reviewer（复核） |
| `WPR-10` | 字段权威映射与商业模式最终签署表（CQ-08） | `OD-WPA-08` 已签 B1（2026-12-26：首期纯询价制，不使用 Mock 或虚构数据补齐）；但展示字段真源选定列未逐项指定，且上游字段能力未书面确认 | `NEEDS_CONFIRMATION` | `EC-DSB-07`（涉 `technical` 参数时另加 `EC-PM-01`）后由 Owner 逐字段确认选定列并回填 | Owner + Ds Bit + PM |

### 2.2 目标系统与数据存储资源（6 项）

| 编号 | 资源项 | 当前事实与依据 | 状态 | 补齐动作 / 关联项 | 责任方 |
|---|---|---|---|---|---|
| `WPR-11` | 新平台后端代码库位置、语言栈与负责人信息 | 现有资料只见 `morrishk-site` 仓库内 Next.js 前端 `frontend/` 与 IQ-13 的 `pd_*` 文字；新平台后端仓库路径/框架未见证据。**`OD-WPA-01` 已选 Option A（2026-12-25），本项在当前裁定下不构成本阶段前置**（仅若未来改选 Option B/C 才需要） | `MISSING` | 当前无需补齐；仅 Option B/C 时需要 Owner 提供 | Owner / Morrishk 技术负责人 |
| `WPR-12` | 新平台业务数据库 `pd_*` schema 与迁移工具现状 | 未在已读资料中见到 `pd_*` 建表/迁移文件或连接说明（本工单禁止连 DB） | `MISSING` | Owner 提供 `pd_*` 库 schema 文档与归属团队说明 | Morrishk 技术负责人 |
| `WPR-13` | 若采用本地同步库/混合模式：IQ-14（同步调度位置）与 IQ-15（新表引擎/字符集）裁定 | IQ-15 在 `DECISION_REGISTER` 中裁定栏空 `OPEN`；IQ-14 在 WO-03 资源 `R-09-05` 标注 `OPEN`。**`OD-WPA-02` 已选 Mode R（2026-12-25），本项在当前裁定下不触发**；若未来改选 Mode S/H 则须先闭合 | `NEEDS_CONFIRMATION` | 当前无需补齐（Mode R 不引入本地库）；仅未来改选 Mode S/H 时需 Owner 裁定 IQ-14/15 | Owner + 运维 + Morrishk 技术负责人 |
| `WPR-14` | 数据库连接与迁移执行授权 | WO-04 §4 第 6 条禁止连接或修改任何数据库；`fd25ab5` `/api/v1` 当前无 `db`；`OD-WPA-02` Mode R（2026-12-25）明确不授权数据库接入、迁移或后台同步任务 | `NOT_AUTHORIZED` | 后续若需建表/迁移，须另行提交数据库与迁移专项授权工单 | Owner |
| `WPR-15` | 已验收 Mock 安全外壳（`fd25ab5`）干净可追溯基线 | HEAD `fd25ab5811f9111c24cfd9f7309bcb171f68dbf9`，0 未提交变更，Codeception 57/1323 等证据见 `ACCEPTANCE_REPORT` | `AVAILABLE` | 后续实施另建新分支，不污染 `fd25ab5` 固定基线 | Morrishk 实施方 |
| `WPR-16` | WP-A 独立审核分支与目录环境 | 本工单独立 worktree 与分支 `review/20261225-morrishk-site-foundation-04-wpa`（基于 `acab0473`）已建立。**时点 1**：初始批准为本地提交、暂不 push，生成原始快照提交 `075c17f8622d6dee384fa7fa775ea3487e289462`；**时点 2**：Owner 后续明确指示“直接push 送审”，该分支已非强制推送至审核仓库远端，经 `git ls-remote` 核验远端分支 HEAD 为 `075c17f`、远端 `main` 仍为 `acab0473`；Reviewer 已对 `075c17f` 复核给出 `CHANGES_REQUIRED`。本修订在其上追加新提交（不改写 `075c17f`） | `AVAILABLE` | 分支已存在并用于远端送审与复审；后续仅非强制推送本审核分支供 Reviewer 复核，修订后精确 HEAD SHA 与远端核验由执行方在推送后汇报给出 | 本工单执行 Agent（推送动作依 Owner 送审指令） |

### 2.3 Ds Bit 服务与代码基线（6 项）

| 编号 | 资源项 | 当前事实与依据 | 状态 | 补齐动作 / 关联项 | 责任方 |
|---|---|---|---|---|---|
| `WPR-17` | 可连接的非生产共享 Ds Bit RS 运行实例 | 未发现已部署共享实例；代码强制监听 `127.0.0.1` | `MISSING` | WP-B 阶段按固定 commit 部署并配反代（WP-A 纸面方案由 `EC-DSB-04` 确认） | Ds Bit 团队 + 运维 |
| `WPR-18` | RS 权威联调 commit 与远端分支/合并说明 | WP-04 `96ec641` 仅本地未推远端；`origin/main` 为 `853a80d` 无 RS 代码 | `NEEDS_CONFIRMATION` | `EC-DSB-04` 确认固定 commit 与合并计划（WP-A 纸面 P0） | Ds Bit 负责人 |
| `WPR-19` | 三环境完整 Base URL 与网关路径映射书面矩阵 | 代码内路径无 `/api/v1`；外部前缀与 G0 排除未形成最终书面映射矩阵 | `NEEDS_CONFIRMATION` | `EC-DSB-03` + `EC-OPS-01` 书面确认（CQ-03） | Ds Bit 负责人 + 运维 |
| `WPR-20` | RS 最终防枚举/错误码行为与依赖故障响应确认 | 403(b) vs 404/40302/41001 冲突；JWKS/DB 故障空体 500 未入契约 | `NEEDS_CONFIRMATION` | `EC-DSB-08`（第一批准备范围）、`EC-DSB-09`（暂不外发）；`OD-WPA-10` 已签 E1、`OD-WPA-11` 原则接受 | Ds Bit 负责人 + Owner |
| `WPR-21` | 产品撤回事件/增量通道与上游查询新鲜度承诺 | 撤回流未冻结，代码无撤回端点；列表查询是否实时排除撤回未确认 | `MISSING` | `EC-DSB-12` 确认通道与 SLA（`OD-WPA-12` 已签 S-B 方向 ≤30s 目标值，正式 SLA 待 `EC-DSB-12` 核验后冻结） | Ds Bit 负责人 + Owner |
| `WPR-22` | 搜索接口参数/游标/列表项卡片字段冻结 schema | 候选无 `q`/`package`/`stock`/`sort`/facets，`ProductRef` 字段窄，游标细节未定 | `MISSING` | `EC-DSB-01` + `EC-PM-02` + `OD-WPA-04` 闭合（CQ-13） | Ds Bit 负责人 + Owner + 客户业务负责人 |

### 2.4 Keycloak 与认证配置资源（7 项）

| 编号 | 资源项 | 当前事实与依据 | 状态 | 补齐动作 / 关联项 | 责任方 |
|---|---|---|---|---|---|
| `WPR-23` | AS 选型与 Token 认证方式决策 | Q3a（Keycloak、`client_secret_basic`、三环境独立实例+DB）已签署；Q2a TTL 300s；Q10d RS 验签参数已签署 | `AVAILABLE` | 无需重复决策；不得回退候选 §8 opaque/900s | Owner |
| `WPR-24` | 本地 Keycloak 进程与 Realm（仅本机 loopback） | Keycloak `26.8.4` 在 `127.0.0.1:8081`，Realm `dsbit-business-api`，KC-01～14 自测通过；但 `abae218` 未获 Reviewer 对整改后版本的复测与 Owner 验收 | `NEEDS_CONFIRMATION` | WP-B 推进对 `abae218` 的 Reviewer 复测与 Owner 验收（本工单不连接它） | 独立 Reviewer + Owner |
| `WPR-25` | 本地 Issuer/TTL 偏差裁定记录 | 本地 Issuer `http://127.0.0.1:8081/realms/dsbit-business-api`、TTL 270s 偏差允许（Client 按 `expires_in` 自适应）、文档 `skew=30s` 与 I-1 误称纠正、三方逐字一致已由 `OD-WPA-13` 裁定批准（`OWNER_SIGNED` L1，2026-12-26，见 `WPA_SECURITY_AND_ERROR_CONTRACT.md` §7 签署块） | `AVAILABLE` | 裁定记录已备（仅本地环境规划，不代表已完成服务配置或部署；CQ-20 整体仍缺 E） | Owner |
| `WPR-26` | RS 最终校验 Scope 字符串全集与映射表 | 本地 Realm `product.read`/`evidence.read` vs 候选 `product.*.read` 命名不一致 | `NEEDS_CONFIRMATION` | `EC-DSB-10` 确认 RS 值（`OD-WPA-09` 最小权限原则已签） | Ds Bit 负责人 + Owner |
| `WPR-27` | Keycloak 各环境 Client Scopes 与正式 Client 注册计划 | 正式 `morrishk-local/staging/prod` 均未注册；Client Scope 清单待 CQ-18 收敛 | `MISSING` | `EC-OPS-04` 书面确认计划；实际注册在 WP-B 凭据专项授权下执行 | Ds Bit 团队（IQ-11）+ Keycloak 运维 |
| `WPR-28` | 预发（staging）独立 Keycloak 实例与认证 DB | Q3a 要求独立实例与独立 DB；当前未发现已部署 staging Keycloak | `MISSING` | WP-B 环境建设（依赖 IQ-10/IQ-22 域名与网络确认） | 运维 + 安全 |
| `WPR-29` | 生产（prod）独立 Keycloak 实例与认证 DB | 当前不存在 | `MISSING` | WP-F 前按独立方案建设、备份与高可用验收 | 运维 + 安全 + Owner |

### 2.5 凭证与密钥治理（6 项）

| 编号 | 资源项 | 当前事实与依据 | 状态 | 补齐动作 / 关联项 | 责任方 |
|---|---|---|---|---|---|
| `WPR-30` | 非生产凭证政策方向（IQ-21=A） | 允许非生产凭证附三限制（非生产域名/数据、不入库不泄露、测试后撤销），已 `REGISTERED`（Reviewer 验收 `PENDING` 披露） | `AVAILABLE` | 仅为政策方向，**不授权**实际创建/读取 Secret | Owner |
| `WPR-31` | 联调用非生产 `client_secret` 实际值 | 正式 Client 未注册，对应联调 Secret 未生成；本工单禁止申请/读取/生成 | `NOT_AUTHORIZED` | WP-B 取得专项凭据授权后由 Ds Bit（IQ-11）创建经安全渠道交付 | Ds Bit 团队 + 安全 |
| `WPR-32` | 生产 `client_secret` 实际值与使用授权 | 生产凭证未申请未授权 | `NOT_AUTHORIZED` | 仅 WP-F 前经 Owner 生产凭证专项批准 | Owner + Ds Bit 团队 + 安全 |
| `WPR-33` | `client_secret` 存储介质与轮换维护窗口规程原则确认 | 本地 KC-09 实测旧 Secret 立即 401 无并存；IQ-11 轮换细则 `OPEN`；`OD-WPA-14` 已签原则（2026-12-26：接受轮换与回滚原则、回滚不得使用 Mock），但生产存储介质与默认窗口未选定，具体执行步骤/恢复能力/非生产限制须在环境设计中明确并验证 | `NEEDS_CONFIRMATION` | 环境设计中明确并验证具体步骤 + `EC-OPS-04` Runbook 书面确认 | Owner + Ds Bit 团队 + 安全 |
| `WPR-34` | Keycloak JWT 签名密钥轮换 Runbook（Realm Keys 专属） | `OD-Q3A-02` 定 90 天与保留公式，但细节基于早期 Hydra 背景的文档不能直接套 Realm Keys 操作 | `MISSING` | `EC-OPS-04` 提供 Keycloak 专属签名密钥轮换与旧公钥保留步骤 | 运维 + 安全 + Owner |
| `WPR-35` | 本工单阶段读取/生成/配置任何真实或本地 Secret 的权限 | WO-04 §4 第 5 条明确禁止；受保护文件 `local-secrets.env` 全程未读取 | `NOT_AUTHORIZED` | 持续保持，直至后续独立凭据授权 | 全体执行 Agent |

### 2.6 网络、域名与 TLS（6 项）

| 编号 | 资源项 | 当前事实与依据 | 状态 | 补齐动作 / 关联项 | 责任方 |
|---|---|---|---|---|---|
| `WPR-36` | Q10c 生产/预发域名文本值（附前置条件） | `auth-dsbit…` / `staging.auth-dsbit…` 等已列于 2026-12-24 签署表，但前置条件未满足 | `NEEDS_CONFIRMATION` | `EC-OPS-05`（IQ-10/IQ-22 确认）使 Q10c 最终生效 | 运维 + 安全 + Owner |
| `WPR-37` | IQ-10 / IQ-22 完整书面确认（RQ-01～09） | RQ-01～09 为 9/9 未答复；IQ-22 `OPEN`；存在 C-01～08 冲突 | `MISSING` | `EC-OPS-05` 取得书面确认文件 | 运维 + 安全 |
| `WPR-38` | 域名 DNS 记录、有效 TLS 证书与续期机制 | 未确认目标新域名 DNS 已解析或 TLS 证书已签发就绪 | `MISSING` | 后续 WP-B 环境准备阶段配置并验证（本工单禁止配置 DNS/TLS） | 运维 |
| `WPR-39` | 防火墙 / IP 白名单放通（Morrishk 出口 → AS 与 API 双域名） | 双向放通规则未配置确认；网络路径（内网/公网）未定 | `MISSING` | `EC-OPS-01`/`EC-OPS-05` 确认流程，WP-B 获批后实施 | 运维 + 安全 |
| `WPR-40` | 主机 NTP 时钟同步保障（因 `CLOCK_SKEW_SECONDS=0`） | `skew=0` 已签署，但对各主机 NTP 同步状态的实测/监控证据未提供 | `NEEDS_CONFIRMATION` | WP-B 环境与 T3 前核验时钟偏差并配置告警（`EC-OPS-05`/`EC-OPS-04`） | 运维 |
| `WPR-41` | G0 冻结域名 `dsb.0668xgwl.com` 的排除确认 | 已知 G0 冻结不重用且 vhost 无 `/api/v1`，但跨文档入口命名冲突 C-01/C-06 未正式闭环 | `NEEDS_CONFIRMATION` | `EC-DSB-03`/`EC-OPS-01` 书面确认不复用 G0 | Ds Bit 负责人 + 运维 |

### 2.7 测试数据与联调支撑（5 项）

| 编号 | 资源项 | 当前事实与依据 | 状态 | 补齐动作 / 关联项 | 责任方 |
|---|---|---|---|---|---|
| `WPR-42` | 站点本地合成 Fixture（SYN-001～013 等） | `MockFixtures` 已验收，覆盖正常/异常/边界 Mock 场景 | `AVAILABLE` | 仅用于 Mock 回归，绝不混入真实模式 | Morrishk 实施方 |
| `WPR-43` | WP-A 外部确认函成稿包（21 份） | 本包 `WPA_EXTERNAL_CONFIRMATION_REGISTER.md` 21 项均已拟妥 | `AVAILABLE` | 仅指函件文本已备；当前均为 `PREPARED_NOT_SENT`。Owner 已确定外发准备与审批安排（第一批 11 份准备核验、`EC-OPS-01`/`05` 须独立裁剪报批等，见 `reviewer_packets/20261226_WPA_EC_DISPATCH_PREPARATION.md`），逐份核验与发送授权未完成前不得发送 | 本工单交付（Owner 逐份审批） |
| `WPR-44` | Ds Bit 侧约定合成数据集与预期断言表（`E2E-SYN-*` 对应真实数据） | WO-03 已设计 `E2E-SYN-*` 场景，但 Ds Bit 未确认并在其非生产库预置这些数据 | `MISSING` | 后续 WP-B 在授权环境准备阶段与 Ds Bit 约定并预置合成数据 | Ds Bit 团队 + Morrishk 实施方 |
| `WPR-45` | PM 参数/分类种子与单位字典 | PM 正式种子与 `code` 字典未提交 | `MISSING` | `EC-PM-01` 交付并评审 | PM / 客户业务负责人 |
| `WPR-46` | 本机三进程（Yii2 + RS + Keycloak）联调编排与端口矩阵脚本 | Keycloak 在 8081（8080 被 phpstudy 占），RS 默认 8000 绑 `127.0.0.1`；无三服务一键编排脚本 | `MISSING` | 后续本地联调工单编写端口矩阵与启停脚本（本工单不执行） | Morrishk 实施方 + 本地环境维护人 |

### 2.8 人员与治理流程（5 项）

| 编号 | 资源项 | 当前事实与依据 | 状态 | 补齐动作 / 关联项 | 责任方 |
|---|---|---|---|---|---|
| `WPR-47` | Owner 决策人与项目治理通道 | Owner 本人已多次签署决策（含 WO-03 验收与 WP-A 批准） | `AVAILABLE` | 继续由 Owner 本人签署 OD 简报，Agent 不代签 | Owner |
| `WPR-48` | 独立 Reviewer 复核通道 | 已对 WO-01 R4、WO-03 给出 `PASS_WITH_DISCLOSURE`；已对 WO-04 固定提交 `075c17f` 给出 `CHANGES_REQUIRED`（F-01/F-02/F-03），Reviewer 通道正常工作 | `AVAILABLE` | 修订后的新提交继续送独立 Reviewer 复核；后续契约冻结复核与代码复核亦由独立 Reviewer 执行 | Reviewer |
| `WPR-49` | IQ 登记表正式签署与 Reviewer 验收闭环（IQ-01/02/13/21 等） | `DECISION_REGISTER` §2.4 仍“待签署/Reviewer PENDING”，与 `IQ 台账` `REGISTERED` 表述不一 | `NEEDS_CONFIRMATION` | `OD-WPA-15` 已裁定 G3（2026-12-26），待授权维护人按 G3 更新（Agent 不代填） | Owner + 授权文档维护人 + Reviewer |
| `WPR-50` | 具名 Ds Bit 接口/联调对接人与固定响应窗口 | 仅角色未具名 | `NEEDS_CONFIRMATION` | `EC-DSB-14` 确认（已纳入第一批准备与逐份审批范围） | Ds Bit 负责人 |
| `WPR-51` | 后续真实实施开发与测试人力排期 | 实施工单尚未立项，无人力与工期承诺 | `MISSING` | 待 WP-A P0 闭合后编制 WP-B/WP-C 工单并排期 | Owner + 技术负责人 |

### 2.9 授权与环境边界（5 项）

| 编号 | 资源项 | 当前事实与依据 | 状态 | 补齐动作 / 关联项 | 责任方 |
|---|---|---|---|---|---|
| `WPR-52` | `product.read` 整体状态与 `WP-02` 实施授权状态 | 2026-12-24 Owner 决策保留 `product.read = NOT_READY`、`WP-02 = NOT_AUTHORIZED` | `NOT_AUTHORIZED` | 须待前置条件满足并由 Owner 单独签署后续实施授权文件方可改变 | Owner |
| `WPR-53` | 本工单阶段连接 Ds Bit API / Keycloak / 数据库的权限 | WO-04 §4 第 4、6 条禁止 | `NOT_AUTHORIZED` | 持续禁止直至对应联调/环境工单获批 | 全体执行 Agent |
| `WPR-54` | 本工单阶段部署服务、改 DNS/TLS/防火墙、合并 main、生产发布的权限 | WO-04 §4 第 7、9 条禁止 | `NOT_AUTHORIZED` | 持续禁止；后续各阶段单独授权 | Owner |
| `WPR-55` | 本地分支推送到远端送审的授权（WP-A 本轮，仅限审核分支非强制送审） | **同时保留两个时间点**：① Owner 初始批准原文为“批准 WO-04（WP-A）按默认安排执行，本地提交，暂不 push”；② 初始提交 `075c17f` 形成后，Owner 又明确指示“直接push 送审”，后续授权改变了①中“暂不 push”的执行约束，且推送已实际完成（`ls-remote` 曾核验远端该分支 = `075c17f`）。Reviewer 对 `075c17f` 提出修订后要求“在新提交中修订、对新提交进行复核”，在同一送审流程下本修订提交按该送审授权非强制推送 | `AVAILABLE` | 授权边界严格限定：仅限 `review/20261225-morrishk-site-foundation-04-wpa` 审核分支的非强制送审/复审推送；严禁 force push 改写 `075c17f` 历史、严禁推送或合并 `main`、不含应用实施仓库代码推送授权 | Owner |
| `WPR-56` | WP-A 材料本身交付给 Owner 验收的条件（文件与哈希完整性） | 12 份独立 MD + `SHA256SUMS.txt` + `.gitattributes` 已形成；固定交付提交 `6602de003ab739ef100e1eb20b6016478d859ab1` 已获 Reviewer `PASS_WITH_DISCLOSURE` 与 Owner `OWNER_ACCEPTED`（材料交付验收，2026-12-25）；2026-12-25 新提交记录 `OD-WPA-01`～`04` 裁定；2026-12-26 新提交再记录 `OD-WPA-05`～`15` 裁定并重新生成 `SHA256SUMS.txt`（均不改写历史提交） | `AVAILABLE` | 已交付验收；后续签署回填继续以新提交送 Reviewer 核验，**真实实施准入（仍 `BLOCKED`）另行判定** | 本工单执行 Agent |

---

## 3. 状态统计汇总（由脚本按 §2 明细行实算回填）

> 仅统计 §2 明细行（`WPR-01`～`WPR-56`，共 56 行），每行只计 1 个主状态标签；标签不混用 WP-02 差异标签。

<!--WPR_STATS_START-->

| 资源类别 | 总行数 | `AVAILABLE` | `MISSING` | `NEEDS_CONFIRMATION` | `NOT_AUTHORIZED` |
|---|---:|---:|---:|---:|---:|
| 2.1 契约与决策材料（10 项） | 10 | 4 | 3 | 3 | 0 |
| 2.2 目标系统与数据存储资源（6 项） | 6 | 2 | 2 | 1 | 1 |
| 2.3 Ds Bit 服务与代码基线（6 项） | 6 | 0 | 3 | 3 | 0 |
| 2.4 Keycloak 与认证配置资源（7 项） | 7 | 2 | 3 | 2 | 0 |
| 2.5 凭证与密钥治理（6 项） | 6 | 1 | 1 | 1 | 3 |
| 2.6 网络、域名与 TLS（6 项） | 6 | 0 | 3 | 3 | 0 |
| 2.7 测试数据与联调支撑（5 项） | 5 | 2 | 3 | 0 | 0 |
| 2.8 人员与治理流程（5 项） | 5 | 2 | 1 | 2 | 0 |
| 2.9 授权与环境边界（5 项） | 5 | 2 | 0 | 0 | 3 |
| **合计** | **56** | **15** | **19** | **15** | **7** |

<!--WPR_STATS_END-->

### 解读说明
- 历史修订曾将 `WPR-55`（WP-A 审核分支送审推送授权）由 `NOT_AUTHORIZED` 更正为 `AVAILABLE`；2026-12-25 `OD-WPA-01`～`04` 裁定记录提交将 `WPR-03` 与 `WPR-04` 由 `MISSING` 更正为 `AVAILABLE`（`AVAILABLE` 12→14、`MISSING` 21→19）。2026-12-26 `OD-WPA-05`～`15` 裁定记录提交将 `WPR-25`（本地 Issuer/TTL 偏差裁定记录，`OD-WPA-13` L1 已签）由 `NEEDS_CONFIRMATION` 更正为 `AVAILABLE`，因此 `AVAILABLE` 由 14 变为 **15**、`NEEDS_CONFIRMATION` 由 16 变为 **15**（`2.4` 类由 `1/3/3/0` 变为 `2/3/2/0`）；其余 55 行状态均未变。WO-03 原 70 项物理资源状态完全不变。
- `WPR` 表中的 `AVAILABLE` 大部分代表“已有冻结文本/已签署决策/本地模板或 Mock 基线/工作区/送审通道授权”就绪；**绝不能**被引用为“外部确认已完成”或“真实链路可上线”。
- 真正决定能否进入真实实施审批的 P0 缺口集中在 `MISSING`（如已签署的目标系统/契约范围决策、编码规范、撤回机制、IQ-10/22 书面确认）与 `NOT_AUTHORIZED`（凭证与真实连接/实施授权）。这些缺口的关闭条件与责任方已在 `WPA_IMPLEMENTATION_ENTRY_ASSESSMENT.md` 与 `WPA_DECISION_AND_BLOCKER_REGISTER.md` 逐一挂钩。
