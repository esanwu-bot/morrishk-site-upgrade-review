# WP-A 决策与阻断项总登记册（WPA_DECISION_AND_BLOCKER_REGISTER）

| 项 | 值 |
|---|---|
| 所属工单 | `WO-MORRISHK-SITE-FOUNDATION-04`（WP-A） |
| 固定输入基线 | WO-03 提交 `c672dbe002a1a215cc0c7c1e12a4b75c47fc6ef2`（`CONTRACT_OPEN_QUESTIONS.md`、`NEXT_PHASE_READINESS_SUMMARY.md`）；站点 `fd25ab5811f9111c24cfd9f7309bcb171f68dbf9` |
| 用途 | 全包唯一的“索引总账”：15 个 Owner 决策简报（OD）、21 个外部确认项（EC）、硬阻断项（HB）、CQ-01～CQ-22 全覆盖追踪矩阵 |
| 单一事实源约定 | **每个 OD 的完整签署块只在“签署块所在文件”列指定的一份文档中出现一次**；其他文档对该 OD 的提及均为引用，不另设冲突签署栏。每个 EC 的完整确认函只在 `WPA_EXTERNAL_CONFIRMATION_REGISTER.md` 出现一次。 |

---

## 1. Owner 决策简报总登记（15 项：全部 `OWNER_SIGNED`）

| 决策编号 | 决策主题 | 关联 CQ | 签署块所在文件（唯一） | 关联外部确认函（EC） | 当前状态 |
|---|---|---|---|---|---|
| `OD-WPA-01` | 目标系统与真实 Provider 宿主代码库 | CQ-21（关联 CQ-01） | `WPA_TARGET_SYSTEM_DECISION.md` | 无（已选 Option A，不需新平台仓库信息） | `OWNER_SIGNED`（2026-12-25，Option A + 接受 IQ-13 澄清；签署块引用见 `WPA_TARGET_SYSTEM_DECISION.md` §3） |
| `OD-WPA-02` | 数据获取架构（实时拉取 / 本地同步库 / 混合） | 关联 CQ-21、CQ-01、CQ-08、CQ-15 | `WPA_TARGET_SYSTEM_DECISION.md` | `EC-DSB-12`（撤回机制与 SLA 外部证据，仍未发送） | `OWNER_SIGNED`（2026-12-25，Mode R + 六项边界；签署块引用见 `WPA_TARGET_SYSTEM_DECISION.md` §4） |
| `OD-WPA-03` | 上游接口契约体系与端点范围选型 | CQ-01、关联 CQ-02、CQ-09 | `WPA_UPSTREAM_CONTRACT_DECISION.md` | `EC-DSB-01`、`EC-DSB-02`（仍未发送） | `OWNER_SIGNED`（2026-12-25，Option U2：Business API v1 核心端点 `GET /products/search`、`GET /products/{product_business_key}`，分类端点留待 `OD-WPA-04`；候选 v1 仍 `CANDIDATE_NOT_FROZEN`；签署块引用见 `WPA_UPSTREAM_CONTRACT_DECISION.md` §2） |
| `OD-WPA-04` | 前台搜索、过滤、排序、分面与游标取舍 | CQ-13、关联 CQ-17、IQ-20 | `WPA_UPSTREAM_CONTRACT_DECISION.md` | `EC-DSB-01`、`EC-PM-02`（仅 exact，loose 语义不触发）、`EC-DSB-13`（分类已下线，转后续阶段） | `OWNER_SIGNED`（2026-12-25，方案 B：首版整体下线分类维度；另由 Owner 同会话明确指令“其余 OD-WPA-04 建议项仍按上一轮方案：MPN exact only、Brand 单选、下线 Package/Stock/Price、上游默认排序、不要求 facets、对外 limit 最大 50、不透明 cursor 安全透传。”逐项列名采纳其余七项；签署块与逐项依据对照见 `WPA_UPSTREAM_CONTRACT_DECISION.md` §3） |
| `OD-WPA-05` | 详情定位键与公开详情 URL 方案 | CQ-05 | `WPA_PRODUCT_IDENTITY_DECISIONS.md` | `EC-DSB-05`（未发送） | `OWNER_SIGNED`（2026-12-26，Option D1：`mpn + brand` 参数；多 Brand 返回候选；保留旧链接兼容要求；签署块引用见 `WPA_PRODUCT_IDENTITY_DECISIONS.md` §2） |
| `OD-WPA-06` | MPN 规范化规则与统一复用 | CQ-06 | `WPA_PRODUCT_IDENTITY_DECISIONS.md` | `EC-DSB-06`（未发送） | `OWNER_SIGNED`（2026-12-26，Option N1：采用 `EC-DSB-06` 规范、单一版本化实现、保留 `mpn_raw`；签署块引用见 `WPA_PRODUCT_IDENTITY_DECISIONS.md` §3） |
| `OD-WPA-07` | 多文档消歧与 `ProductLocator`/SYN-012 修订授权 | CQ-07 | `WPA_PRODUCT_IDENTITY_DECISIONS.md` | `EC-DSB-05`（未发送） | `OWNER_SIGNED`（2026-12-26，接受情形 1～4 处理原则 + 无可靠上游权威排序依据时不自动选定主文档 + 同意后续按本决定修订 SYN-012 相关规划文档，不构成上游数据修改或实施授权；签署块引用见 `WPA_PRODUCT_IDENTITY_DECISIONS.md` §4） |
| `OD-WPA-08` | 价格/库存权威来源与询价制策略 | CQ-08 | `WPA_PRODUCT_IDENTITY_DECISIONS.md` | `EC-DSB-07`、`EC-PM-01`（未发送） | `OWNER_SIGNED`（2026-12-26，Option B1：首期纯询价制，不展示未经确认的价格和库存，不使用 Mock 或虚构数据补齐；展示字段真源选定列未逐项指定；签署块引用见 `WPA_PRODUCT_IDENTITY_DECISIONS.md` §5） |
| `OD-WPA-09` | 真实发布公开策略与最小 Scope 原则 | CQ-10、关联 CQ-09、CQ-18 | `WPA_PRODUCT_IDENTITY_DECISIONS.md` | `EC-DSB-07`、`EC-DSB-10`（未发送） | `OWNER_SIGNED`（2026-12-26，Option P1：三重门 + 纵深二次过滤；公开枚举仅 `CONFIRMED`；scope 按公开读取最小必要原则；签署块引用见 `WPA_PRODUCT_IDENTITY_DECISIONS.md` §6） |
| `OD-WPA-10` | 上游状态码到站点对外映射与防枚举 | CQ-11（关联 CQ-14） | `WPA_SECURITY_AND_ERROR_CONTRACT.md` | `EC-DSB-08`、`EC-DSB-02`、`EC-DSB-09`（未发送） | `OWNER_SIGNED`（2026-12-26，Option E1：按建议状态码映射方向处理，确保不泄露不必要的内部资源信息；签署块引用见 `WPA_SECURITY_AND_ERROR_CONTRACT.md` §4） |
| `OD-WPA-11` | 依赖故障（含空体 500）与重试/熔断策略 | CQ-12 | `WPA_SECURITY_AND_ERROR_CONTRACT.md` | `EC-DSB-09`（未发送） | `OWNER_SIGNED`（2026-12-26，原则接受所提方向：5000ms 预算、最多一次重试及熔断参数先作为设计约束，须结合端到端耗时与故障放大风险验证后再冻结；过渡兼容行为不得成为长期不明确的契约；签署块引用见 `WPA_SECURITY_AND_ERROR_CONTRACT.md` §5） |
| `OD-WPA-12` | 产品撤回传播 SLA 目标与缓存失效模式 | CQ-15 | `WPA_CACHE_AND_REVOCATION_REQUIREMENTS.md` | `EC-DSB-12`、`EC-OPS-02`（未发送） | `OWNER_SIGNED`（2026-12-26，Option S-B 方向：≤30s 暂作目标值，先取得并核验 `EC-DSB-12` 相关事实再冻结正式 SLA；验证不足时重新提交 Owner 裁定；签署块引用见 `WPA_CACHE_AND_REVOCATION_REQUIREMENTS.md` §4） |
| `OD-WPA-13` | 本地 Keycloak 开发参数偏差处置 | CQ-20（本地偏差部分） | `WPA_SECURITY_AND_ERROR_CONTRACT.md` | 与 `EC-OPS-05` 域名/拓扑区分 | `OWNER_SIGNED`（2026-12-26，Option L1：本地 Keycloak 地址、TTL 自适应、文档纠正及三方逐字一致按建议处理；仅确定本地环境规划，不代表已完成服务配置或部署；签署块引用见 `WPA_SECURITY_AND_ERROR_CONTRACT.md` §7） |
| `OD-WPA-14` | 凭证保管/轮换维护窗口与生产回滚禁 Mock | O-9 / IQ-11/12 剩余（安全治理） | `WPA_SECURITY_AND_ERROR_CONTRACT.md` | `EC-OPS-04`（未发送） | `OWNER_SIGNED`（2026-12-26，接受建议的凭证轮换与回滚原则：具体执行步骤、恢复能力和非生产限制须在相应环境设计中明确并验证；回滚不得使用 Mock；签署块引用见 `WPA_SECURITY_AND_ERROR_CONTRACT.md` §8） |
| `OD-WPA-15` | IQ 治理签署闭环与决策效力顺序 | CQ-22、关联 CQ-02 | `WPA_UPSTREAM_CONTRACT_DECISION.md` | `EC-DSB-02`（未发送） | `OWNER_SIGNED`（2026-12-26，Option G3 混合：已签署的安全决策按其有效范围作为治理依据；Phase 0 的 IQ-05、IQ-09、IQ-15 仍须补齐签署并通过 Reviewer 验收；签署块引用见 `WPA_UPSTREAM_CONTRACT_DECISION.md` §6） |

**签署有效性核验规则（供 Reviewer 检查）**：
1. 上表 15 行全部为 `OWNER_SIGNED`，均按规则 2 由执行方在新提交中记录（非 Owner 手写签名）：`OD-WPA-01`（Option A + 接受 IQ-13 澄清）、`OD-WPA-02`（Mode R + 六项边界）、`OD-WPA-03`（Option U2 + 5 项冻结前补齐要求）与 `OD-WPA-04`（方案 B：首版整体下线分类维度 + 同会话另一段明确指令逐项列名采纳的七项搜索契约参数）记录于 2026-12-25，签署块逐字引用 Owner 会话指令原文（“A”“接受”“确认”“Owner 已明确选择方案 B”，以及“其余 OD-WPA-04 建议项仍按上一轮方案：MPN exact only、Brand 单选、下线 Package/Stock/Price、上游默认排序、不要求 facets、对外 limit 最大 50、不透明 cursor 安全透传。”）；`OD-WPA-05`～`OD-WPA-15` 共 **11 行**于 2026-12-26 依据 Owner 对 WP-A 决策建议及 EC 外发安排的会话裁定记录，签署块逐字引用对应裁定原文（如“接受 D1”“接受 N1”“接受 B1”“接受 P1”“接受 E1”“接受 S-B 方向”“接受 L1”“接受 G3 混合方案”等，逐项见各签署块）。**上述 15 项均不含 Owner 手写签名或代填签名**；全部 15 项裁定仅为规划决策与文档修订方向，**不等于**实施、部署、真实环境操作、凭证配置或生产发布授权。
2. 后续 Owner 若通过会话指令作出裁定：应由执行方在**新提交**中把 Owner 的明确指令原文与日期引用到对应签署块、并将该行状态改为 `OWNER_SIGNED`（仅限 Owner 明确选定的项，未签项保持不变），同时更新 `WPA_IMPLEMENTATION_ENTRY_ASSESSMENT.md`。
3. 若 Owner 直接在文档副本上填写签署：需提交签署的 diff 或签署版 PDF/哈希归档，Reviewer 核对签署块内容与所选选项无矛盾（例如不能一边选 `OD-WPA-01` Option B 新平台后端，一边在 `OD-WPA-03` 限定只能用 Yii2 `fd25ab5` 内部类）。

---

## 2. 外部确认函总登记（21 项，全部 `PREPARED_NOT_SENT`）

完整确认函文本见 `WPA_EXTERNAL_CONFIRMATION_REGISTER.md`。此处给出跨文档索引：

> **Owner EC 外发安排（2026-12-26 会话裁定，仅确定外发准备与审批安排，不构成对尚未逐份核验版本的发送授权）**：① 纳入第一批外发准备与逐份审批范围（11 份）：`EC-DSB-01`、`EC-DSB-02`（条件 P0，仅在其触发条件成立时申请外发，不视为无条件必发）、`EC-DSB-03`、`EC-DSB-05`、`EC-DSB-06`、`EC-DSB-07`、`EC-DSB-08`、`EC-DSB-10`、`EC-DSB-12`、`EC-OPS-04`、`EC-DSB-14`；上述函件须逐份核对最终版本、具名接收方、披露范围及脱敏内容并提供对应 SHA-256，**未核验最终版本前不得发送**。② `EC-DSB-04` 逐项申请、单独审批。③ `EC-OPS-01`、`EC-OPS-05` 当前不批准原始版本外发：须先生成独立裁剪版本，明确具名接收方、披露范围和脱敏内容，计算最终版本 SHA-256，再将确切版本提交 Owner 审批，未经该项审批不得发送；`EC-OPS-05` 是否需要外发先根据最终环境拓扑判断，如不触发 Q10c、公网或共享拓扑条件，不要求为满足形式而外发。④ 暂不外发：`EC-DSB-09`、`EC-DSB-11`、`EC-DSB-13`、`EC-OPS-02`、`EC-OPS-03`、`EC-PM-01`、`EC-PM-02`。⑤ 本表 21 行状态仍全部为 `PREPARED_NOT_SENT`（0 外发、0 回复）；准备与核验记录另见 `reviewer_packets/20261226_WPA_EC_DISPATCH_PREPARATION.md`（未授权发送）。

| 确认编号 | 简短名称 | 主要责任方 | 阻断级别（主） | 关联 OD | 当前状态 |
|---|---|---|---|---|---|
| `EC-DSB-01` | 接口范围/版本/搜索分页能力与计划 | Ds Bit 负责人 | P0 | `OD-WPA-03`、`OD-WPA-04` | `PREPARED_NOT_SENT` |
| `EC-DSB-02` | Phase 0 IQ-09/05/15 与冻结证明 | Ds Bit + Reviewer | 条件P0 | `OD-WPA-03`、`OD-WPA-15` | `PREPARED_NOT_SENT` |
| `EC-DSB-03` | 三环境 Base URL 与路由前缀映射 | Ds Bit + 运维 | P0 | 支撑 CQ-03（无单独 OD） | `PREPARED_NOT_SENT` |
| `EC-DSB-04` | RS commit 基线与部署反代方案 | Ds Bit + 运维 | P0（书面方案） | 支撑 CQ-04 | `PREPARED_NOT_SENT` |
| `EC-DSB-05` | 四键编码、多文档唯一性、跨表冲突 | Ds Bit 负责人 | P0 | `OD-WPA-05`、`OD-WPA-07` | `PREPARED_NOT_SENT` |
| `EC-DSB-06` | `MpnNormalizer` 规范与测试向量 | Ds Bit 负责人 | P0 | `OD-WPA-06` | `PREPARED_NOT_SENT` |
| `EC-DSB-07` | 响应 Schema、身份/发布枚举与字段清单 | Ds Bit 负责人 | P0 | `OD-WPA-08`、`OD-WPA-09` | `PREPARED_NOT_SENT` |
| `EC-DSB-08` | RS 防枚举/状态码/挑战头与 `X-Request-Id` | Ds Bit 负责人 | P0（主） | `OD-WPA-10` | `PREPARED_NOT_SENT` |
| `EC-DSB-09` | JWKS/DB/审计故障响应与限流现状 | Ds Bit 负责人 | P1 | `OD-WPA-11` | `PREPARED_NOT_SENT` |
| `EC-DSB-10` | RS 最终 Scope 全集与端点映射 | Ds Bit 负责人 | P0 | `OD-WPA-09` | `PREPARED_NOT_SENT` |
| `EC-DSB-11` | Token 端点 Keycloak OIDC 拓扑确认 | Ds Bit + 运维/安全 | P1（编码前） | 关联 CQ-19（`OD-WPA-13` 本地 Issuer 区分） | `PREPARED_NOT_SENT` |
| `EC-DSB-12` | 撤回机制、查询新鲜度与 SLA | Ds Bit 负责人 | P0 | `OD-WPA-12`、`OD-WPA-02` | `PREPARED_NOT_SENT` |
| `EC-DSB-13` | 分类治理 IQ-03 与分类端点范围 | Ds Bit 负责人 | 条件P0 | `OD-WPA-04` | `PREPARED_NOT_SENT` |
| `EC-DSB-14` | 具名 Ds Bit 对接人与响应窗口 | Ds Bit 负责人 | P1（联调前） | 无（组织协同项） | `PREPARED_NOT_SENT` |
| `EC-OPS-01` | 网络路径、出口放通与网关透传 | 运维 + 安全 | P0 | 支撑 CQ-03/19/20 | `PREPARED_NOT_SENT` |
| `EC-OPS-02` | 限流配额与 `Retry-After`（IQ-12 剩余） | 运维 + Ds Bit | P1 | `OD-WPA-11`、`OD-WPA-12`（配额约束轮询） | `PREPARED_NOT_SENT` |
| `EC-OPS-03` | 审计日志位置、保留期与联查流程 | 运维 + Ds Bit | P2 | 支撑 CQ-16 | `PREPARED_NOT_SENT` |
| `EC-OPS-04` | Realm Client Scope 计划与 Secret/密钥轮换 Runbook | Keycloak 运维 + 安全（Ds Bit IQ-11） | P0（书面计划） | `OD-WPA-09`、`OD-WPA-14` | `PREPARED_NOT_SENT` |
| `EC-OPS-05` | IQ-10/IQ-22 完整确认（RQ-01～09）与 Q10c 生效 | 运维 + 安全 | P0 | `OD-WPA-13`（仅本地偏差部分区分） | `PREPARED_NOT_SENT` |
| `EC-PM-01` | PM 种子/参数字典与 IQ-04/05 | PM / 客户业务 | 条件P0 | `OD-WPA-08`、`OD-WPA-04` | `PREPARED_NOT_SENT` |
| `EC-PM-02` | IQ-20 MPN 模糊查找业务裁定 | 客户业务 + Owner | P0（搜索前置） | `OD-WPA-04` | `PREPARED_NOT_SENT` |

---

## 3. 硬阻断项登记（`HB-01`～`HB-06`）

> 硬阻断项描述“即使把 WP-A 文档写得再完整，只要客观事实未改变就不能开工”的现实障碍。下表注明消除该硬阻断所需的具体证据，以及它属于 WP-A 纸面还是 WP-B/WP-C 执行阶段。

| 硬阻断编号 | 阻断内容 | 当前证据 | 消除所需的书面/客观证据 | 归属消除阶段 |
|---|---|---|---|---|
| `HB-01` | 上游实施总授权处于关闭态：`product.read = NOT_READY`、`WP-02 = NOT_AUTHORIZED` | 2026-12-24 Owner 决策文件明确保留上述状态 | Owner 在 WP-A 的全部 P0 按 `WPA_IMPLEMENTATION_ENTRY_ASSESSMENT.md` §2 各 CQ 的 `CloseRule` 证据组合规则满足（P0 `MET` 比例 100%）、Reviewer §8 复核达 `PASS`/`PASS_WITH_DISCLOSURE` 后，**另行签署**真实 Provider 实施授权文件 | WP-A 闭合后由 Owner 单独签署（WP-C 启动前置） |
| `HB-02` | 目标系统与上游接口契约未定且候选 v1 未冻结、未实现 | **目标系统子项已闭合**：`OD-WPA-01`（Option A）与 `OD-WPA-02`（Mode R）已记录为 `OWNER_SIGNED`，CQ-21 记 `CLOSED_MET`（`MET_O_ONLY`，待 Reviewer 核验）；**上游契约体系已选定但未闭合**：`OD-WPA-03` 已签 Option U2（Business API v1 核心端点子集），但候选 v1 仍 `CANDIDATE_NOT_FROZEN`、16 端点代码零实现、IQ-05/09/15 `OPEN`，CQ-01/CQ-02 仍 `OPEN`（缺 `EC-DSB-01`/`EC-DSB-02` 外部确认与冻结） | Owner 签署 `OD-WPA-03`（已签 Option U2；`OD-WPA-01/02` 亦已签）+ Ds Bit 书面确认接口范围与排期（`EC-DSB-01`）+ 候选正式冻结契约及哈希（`EC-DSB-02`） | WP-A 纸面 P0（代码实现端点属 WP-B/Ds Bit 交付，时间须写入承诺） |
| `HB-03` | 产品身份定位、多文档消歧、展示字段真源与真实发布闸门未定 | **Owner 决策 `O` 部分已具备**：`OD-WPA-05`～`OD-WPA-09` 已于 2026-12-26 记录为 `OWNER_SIGNED`；但 `CQ-05`～`CQ-10` 仍全部未闭合（缺 `EC-DSB-05/06/07` 外部确认与展示字段真源选定列；分类维度已按 `OD-WPA-04` 移出本阶段，CQ-17 记 `MOVED_OUT_OF_P0_BY_SCOPE`，不阻断本项）；现有策略依赖 `synthetic=true` 与 `document_id` 计数 | Ds Bit 键/Normalizer/Schema 书面确认（`EC-DSB-05/06/07`）；`OD-WPA-05`～`09` 已签但须与外部确认合取满足 `CloseRule` | WP-A 纸面 P0 |
| `HB-04` | 撤回 SLA、错误映射与 Scope 契约未定 | **Owner 决策 `O` 部分已具备**：`OD-WPA-10`（E1）、`OD-WPA-12`（S-B 方向，≤30s 暂作目标值）、`OD-WPA-09`（最小 scope 原则）已于 2026-12-26 记录为 `OWNER_SIGNED`；`OD-WPA-11` 仅原则接受（参数待验证后冻结）；但 `CQ-11`/`CQ-15`/`CQ-18` 仍 `UNMET`（缺 `EC-DSB-08/10/12` 书面确认，`CQ-15` 正式 SLA 未冻结） | `EC-DSB-08/10/12` 书面确认；`OD-WPA-12` 须先取得并核验 `EC-DSB-12` 事实后冻结正式 SLA | WP-A 纸面 P0（撤回实测在 T4） |
| `HB-05` | Q10c 域名前置未满足（IQ-10/IQ-22 书面确认缺失），RS 权威 commit 未远端固化/未与 Keycloak 联验 | RQ-01～09 9/9 未答复；RS `96ec641` 未推远端、`origin/main` 无 RS 代码；无 Keycloak↔RS JWT 验签证据。**Owner EC 安排（2026-12-26）**：`EC-DSB-03`、`EC-OPS-04` 已纳入第一批准备与逐份审批范围（未核验最终版本前不得发送）；`EC-OPS-01` 当前不批准原始版本外发，须先生成独立裁剪版本并将确切版本提交 Owner 审批；`EC-OPS-05` 是否需要外发先根据最终环境拓扑判断（不触发 Q10c、公网或共享拓扑条件时不要求外发）；`EC-DSB-04` 逐项申请、单独审批 | `EC-DSB-03`/`EC-DSB-04`（URL 与 commit/部署方案书面确认）+ 按最终环境拓扑确定的 `EC-OPS-05`（如触发 Q10c/公网/共享拓扑，须裁剪并报批后取得 IQ-10/22 确认）+ 裁剪并报批后取得的 `EC-OPS-01`；实例部署与 **T3-10 联验**在 WP-B 完成 | WP-A 闭合书面部分（IQ-10/22、URL、commit 方案）；WP-B 闭合实例与 T3-10 |
| `HB-06` | 正式 OAuth Client 未注册、无任何已授权可用凭证 | `morrishk-*` Client 未建；Secret 未申请；凭证操作 `NOT_AUTHORIZED` | WP-A 先书面确认 Scope 表与最小权限原则（`EC-DSB-10`、`EC-OPS-04` 已纳入第一批准备与逐份审批范围、`OD-WPA-09` 已签 2026-12-26）；实际注册与 Secret 交付需 Owner **WP-B 非生产凭据专项授权** | 书面 Scope/计划属 WP-A；注册与凭据使用属 WP-B（生产凭据属 WP-F） |

---

## 4. CQ-01 ～ CQ-22 全覆盖追踪矩阵（22 项：1 项 `CLOSED_MET`，1 项 `MOVED_OUT_OF_P0_BY_SCOPE`，20 项 `OPEN`）

> 诚实声明：**WP-A 文档编写本身不关闭任何 CQ；任何关闭只来自有效的 Owner 决策或外部书面证据。** 截至固定交付提交 `6602de0`，22 项全部为 `OPEN`；依据 Owner 2026-12-25 会话明确指令（`OD-WPA-01` = Option A + 接受 IQ-13 澄清；`OD-WPA-02` = Mode R + 六项边界）将 `CQ-21` 记为 `CLOSED_MET`（`MET_O_ONLY`，证据引用见 `WPA_TARGET_SYSTEM_DECISION.md` §3/§4 签署块，待 Reviewer 核验），其余 21 项仍为 `OPEN`。`OD-WPA-03` 已签 Option U2 仅使 `CQ-01`/`CQ-02` 的 `O` 部分具备（`PARTIAL`），因缺 `EC-DSB-01`/`EC-DSB-02` 外部确认与候选冻结，`CQ-01`/`CQ-02` 保持 `OPEN`/`UNMET`；`OD-WPA-04` 已签方案 B（首版整体下线分类维度）并由 Owner 同会话指令逐项列名采纳七项搜索契约参数（依据对照见 `WPA_UPSTREAM_CONTRACT_DECISION.md` §3），`CQ-17` 按 X 记 `MOVED_OUT_OF_P0_BY_SCOPE`（移出 P0 分母并转 P1 后续待办，不计入 `MET` 分子），`CQ-13` 的 `O` 部分具备但因缺 `EC-DSB-01` 仍 `OPEN`（`UNMET`）。**2026-12-26 更新**：Owner 已对 `OD-WPA-05`～`OD-WPA-15` 共 11 项作出裁定并记录为 `OWNER_SIGNED`，使 `CQ-05`、`CQ-06`、`CQ-07`、`CQ-08`、`CQ-09`、`CQ-10`、`CQ-11`、`CQ-15`、`CQ-18`、`CQ-20`、`CQ-22` 的 `O` 部分具备（`PARTIAL`），但 `EC-*` 外发数为 **0**、外部书面回复数为 **0**，按 `CloseRule` 合取规则这些 CQ **全部保持 `OPEN`/`UNMET`（P0 满足数不因本轮 OD 裁定增加，仍为 1/15）**；`CQ-02` 因 `OD-WPA-15` 已签 G3 但 Phase 0 IQ-05/09/15 仍须补齐签署并通过 Reviewer 验收、`EC-DSB-02` 未取得，保持条件已触发且 `UNMET`。
>
> **关闭状态回填规则（F-02 修订，与 `WPA_IMPLEMENTATION_ENTRY_ASSESSMENT.md` §2 完全一致）**：不得因单项证据到位就改状态。只有满足该 CQ 在表 A 中的 `CloseRule` 组合（`close_mode`）且通过底线检查时，才可改为 `CLOSED_MET`（并在引用中写明对应的 `MET_O_AND_E` / `MET_O_ONLY` / `MET_BY_SCOPED_X` 证据组合出处，附各 `O`/`E`/`X` 文件 SHA-256 或 Owner 指令引用）；仅有 `O` 或仅有 `E` 而缺另一方时只能标注 `PARTIAL`（P0 仍判 `UNMET`）。若按 `SCOPE_CUT_ELIGIBLE` 规则移出本阶段范围，则记 `NOT_TRIGGERED_BY_SCOPE`（CQ-02）或 `MOVED_OUT_OF_P0_BY_SCOPE`（CQ-17），**不伪装成已实现的 `MET`**。下表“close_mode”列与表 A 逐行一致。覆盖率：**22 / 22 = 100%**，无遗漏编号。

| CQ 编号 | 原优先级（WO-03 核心） | 本评估门禁级别 | close_mode | 归属 WP-A 工作包（主 / 辅） | 主说明文档（章节） | 关联 OD | 关联 EC | 当前 CQ 状态 |
|---|---|---|---|---|---|---|---|---|
| CQ-01 | `P0` | `P0` | `O_AND_E` | WP-A2（主）/ WP-A1 | `WPA_UPSTREAM_CONTRACT_DECISION.md` §2；`WPA_API_CAPABILITY_MATRIX.md` | `OD-WPA-03`（关联 `OD-WPA-02`） | `EC-DSB-01` | `OPEN` |
| CQ-02 | `P0（若候选 v1 被选用）` | `条件P0-单列` | `SCOPE_CUT_ELIGIBLE` | WP-A2（主）/ WP-A6 | `WPA_UPSTREAM_CONTRACT_DECISION.md` §1/§2/§6；`WPA_DECISION_AND_BLOCKER_REGISTER.md` | `OD-WPA-03`、`OD-WPA-15` | `EC-DSB-02` | `OPEN` |
| CQ-03 | `P0（联调前必须确认）` | `P0` | `O_AND_E` | WP-A2（主）/ WP-A5 | `WPA_UPSTREAM_CONTRACT_DECISION.md` §4.1；`WPA_API_CAPABILITY_MATRIX.md` §3 | 无独立 OD（事实拓扑确认项） | `EC-DSB-03`、`EC-OPS-01` | `OPEN` |
| CQ-04 | `P0` | `P0`（纸面 commit/方案部分） | `O_AND_E` | WP-A2（主）/ WP-A5 | `WPA_UPSTREAM_CONTRACT_DECISION.md` §4.2 | 无独立 OD（事实基线确认项） | `EC-DSB-04`（实例运行门禁另在 WP-B） | `OPEN` |
| CQ-05 | `P0` | `P0` | `O_AND_E` | WP-A3（主） | `WPA_PRODUCT_IDENTITY_DECISIONS.md` §1/§2；`WPA_PRODUCT_DATA_AUTHORITY_MATRIX.md` | `OD-WPA-05`（已签，2026-12-26） | `EC-DSB-05` | `OPEN`（`PARTIAL`：`O` 具备，缺 `E`） |
| CQ-06 | `P0` | `P0` | `O_AND_E` | WP-A3（主） | `WPA_PRODUCT_IDENTITY_DECISIONS.md` §3 | `OD-WPA-06`（已签，2026-12-26） | `EC-DSB-06` | `OPEN`（`PARTIAL`：`O` 具备，缺 `E`） |
| CQ-07 | `P0` | `P0` | `O_AND_E` | WP-A3（主） | `WPA_PRODUCT_IDENTITY_DECISIONS.md` §4 | `OD-WPA-07`（已签，2026-12-26） | `EC-DSB-05` | `OPEN`（`PARTIAL`：`O` 具备，缺 `E`） |
| CQ-08 | `P0` | `P0` | `O_AND_E` | WP-A3（主） | `WPA_PRODUCT_IDENTITY_DECISIONS.md` §5；`WPA_PRODUCT_DATA_AUTHORITY_MATRIX.md` §3 | `OD-WPA-08`（已签 B1，2026-12-26；字段真源选定列未逐项指定） | `EC-DSB-07`、`EC-PM-01` | `OPEN`（`PARTIAL`：`O` 部分具备，缺 `E`） |
| CQ-09 | `P0（若混用两套数据）` | `P0`（保守计入） | `O_AND_E` | WP-A2（主模型表）/ WP-A3（公开准入） | `WPA_UPSTREAM_CONTRACT_DECISION.md` §5；`WPA_PRODUCT_IDENTITY_DECISIONS.md` §6 | `OD-WPA-09`（公开准入联动；已签，2026-12-26） | `EC-DSB-07` | `OPEN`（`PARTIAL`：`O` 部分具备，缺 `E`） |
| CQ-10 | `P0` | `P0` | `O_AND_E` | WP-A3（主）/ WP-A4 | `WPA_PRODUCT_IDENTITY_DECISIONS.md` §6 | `OD-WPA-09`（已签，2026-12-26） | `EC-DSB-07` | `OPEN`（`PARTIAL`：`O` 具备，缺 `E`） |
| CQ-11 | `P0` | `P0` | `O_AND_E` | WP-A4（主） | `WPA_SECURITY_AND_ERROR_CONTRACT.md` §2/§3/§4 | `OD-WPA-10`（已签 E1，2026-12-26） | `EC-DSB-08` | `OPEN`（`PARTIAL`：`O` 具备，缺 `E`） |
| CQ-12 | `P1（联调 T2/T4 前必闭合）` | `P1` | `O_AND_E` | WP-A4（主） | `WPA_SECURITY_AND_ERROR_CONTRACT.md` §5 | `OD-WPA-11`（原则接受，2026-12-26；参数待验证后冻结） | `EC-DSB-09` | `OPEN`（P1，最晚 T2/T4 前闭合） |
| CQ-13 | `P0` | `P0` | `SCOPE_CUT_ELIGIBLE` | WP-A2（主）/ WP-A3（游标与前端） | `WPA_UPSTREAM_CONTRACT_DECISION.md` §3；`WPA_API_CAPABILITY_MATRIX.md` §1 | `OD-WPA-04` | `EC-DSB-01`、`EC-PM-02` | `OPEN` |
| CQ-14 | `P1` | `P1` | `O_AND_E` | WP-A4（主，按 Owner 批准默认安排补入） | `WPA_SECURITY_AND_ERROR_CONTRACT.md` §6.3；`WPA_CACHE_AND_REVOCATION_REQUIREMENTS.md`（配额约束轮询） | `OD-WPA-11`（退避联动，签署块在 `WPA_SECURITY_AND_ERROR_CONTRACT.md`） | `EC-OPS-02`、`EC-DSB-09` | `OPEN` |
| CQ-15 | `P0` | `P0` | `O_AND_E` | WP-A4（主） | `WPA_CACHE_AND_REVOCATION_REQUIREMENTS.md` | `OD-WPA-12`（已签 S-B 方向，2026-12-26；正式 SLA 待 `EC-DSB-12` 核验后冻结） | `EC-DSB-12` | `OPEN`（`PARTIAL`：`O` 方向具备，缺 `E` 与正式 SLA 冻结） |
| CQ-16 | `P2` | `P2` | `O_AND_E` | WP-A4（主） | `WPA_SECURITY_AND_ERROR_CONTRACT.md` §6.4 | 无独立 OD（按确认规则桥接） | `EC-DSB-08`、`EC-OPS-03` | `OPEN` |
| CQ-17 | `P1（若首页/搜索保留分类维度则升为 P0）` | `P1`（原 `P0` 保守计入；已按 `OD-WPA-04` 裁剪移出 P0 分母，2026-12-25） | `SCOPE_CUT_ELIGIBLE` | WP-A3（字段/映射）/ WP-A2（搜索范围） | `WPA_PRODUCT_DATA_AUTHORITY_MATRIX.md` §3（`category` 行）与 §5；`WPA_UPSTREAM_CONTRACT_DECISION.md` §3 | `OD-WPA-04`（已签：首版整体下线分类维度） | `EC-DSB-13`、`EC-PM-01`（转后续阶段事项，未发送） | `MOVED_OUT_OF_P0_BY_SCOPE`（`OD-WPA-04` 方案 B，2026-12-25；不计入 `MET`，转 P1 后续待办；待 Reviewer 核验） |
| CQ-18 | `P0` | `P0` | `O_AND_E` | WP-A4（主）/ WP-A3（最小权限） | `WPA_SECURITY_AND_ERROR_CONTRACT.md` §6.1；`WPA_PRODUCT_IDENTITY_DECISIONS.md` §6 | `OD-WPA-09`（最小 scope 原则） | `EC-DSB-10`、`EC-OPS-04` | `OPEN` |
| CQ-19 | `P1（实施 TokenProvider 前必须确认 URL）` | `P1` | `O_AND_E` | WP-A4（主） | `WPA_SECURITY_AND_ERROR_CONTRACT.md` §6.2 | 无独立 OD（依 Q3a 已决方向 + 书面 URL 确认） | `EC-DSB-11`、`EC-OPS-01` | `OPEN` |
| CQ-20 | `P0` | `P0` | `O_AND_E` | WP-A4（主）/ WP-A5 | `WPA_SECURITY_AND_ERROR_CONTRACT.md` §6.2/§7；`WPA_UPSTREAM_CONTRACT_DECISION.md` §4.1 | `OD-WPA-13`（本地偏差部分；已签 L1，2026-12-26） | `EC-OPS-05`（IQ-10/22 部分；是否外发先按最终环境拓扑判断）、`EC-DSB-03`、`EC-OPS-01`（裁剪后报批） | `OPEN`（`PARTIAL`：本地 `O` 具备，缺 `E`） |
| CQ-21 | `P0` | `P0` | `O_ONLY` | WP-A1（主） | `WPA_TARGET_SYSTEM_DECISION.md` | `OD-WPA-01`、`OD-WPA-02`（均已 `OWNER_SIGNED`，2026-12-25） | 无外部 EC（Owner 决策项） | `CLOSED_MET`（`MET_O_ONLY`：Option A + IQ-13 澄清、Mode R 自洽；待 Reviewer 核验） |
| CQ-22 | `P1` | `P1` | `O_AND_E` | WP-A2（契约治理）/ WP-A6（准入矩阵） | `WPA_UPSTREAM_CONTRACT_DECISION.md` §6；`WPA_IMPLEMENTATION_ENTRY_ASSESSMENT.md` §2 | `OD-WPA-15`（已签 G3，2026-12-26；治理口径 O 已具备） | `EC-DSB-02`（授权维护人状态口径部分；纳入第一批准备与逐份审批范围，未发送） | `OPEN`（`PARTIAL`：G3 治理原则 `O` 已签，但授权维护人尚未按 G3 更新权威登记册或出具版本一致性说明，`E` 未提供，IQ-01/02/13/21 正式签署与 Reviewer 验收亦未闭环） |

> 补充说明（2026-12-25，保留原始时点记录）：`CQ-01` 的 `O` 部分已具备（`OD-WPA-03` 已签 Option U2；与 `OD-WPA-04` 的组合已自洽——`OD-WPA-04` 已签，保留功能限定为 MPN exact 搜索 + 单选 Brand + 上游默认排序 + limit≤50 + 不透明 cursor，分类/package/stock/price 筛选排序下线），但因缺 `EC-DSB-01`/`EC-DSB-02` 外部确认与候选冻结，仍为 `OPEN`（`PARTIAL`，P0 仍 `UNMET`）；`CQ-02` 因选 U2 依赖候选 v1，条件已触发，因 IQ-05/09/15 与冻结证明未闭合仍为 `OPEN`（`UNMET`）；`CQ-09` 因候选 v1 身份模型待 `EC-DSB-07` 与 `OD-WPA-09`，仍为 `OPEN`；`CQ-13` 的 `O` 已具备（`OD-WPA-04` 已签，含七项搜索契约参数；依据对照见 `WPA_UPSTREAM_CONTRACT_DECISION.md` §3），因缺 `EC-DSB-01` 对保留功能的上游参数/游标依据仍为 `OPEN`（`UNMET`）；`CQ-17` 已按 `OD-WPA-04` 的 X 记 `MOVED_OUT_OF_P0_BY_SCOPE`（P0 分母 16→15）。

> 补充说明（2026-12-26）：① 15/15 `OD` 已 `OWNER_SIGNED`（新增 11 项逐字裁定引用见各签署块），但未裁定子项（如 `OD-WPA-08` 展示字段真源选定列、`OD-WPA-11` 未冻结超时/熔断参数、`OD-WPA-14` 未验证执行步骤、`OD-WPA-12` 未冻结正式 SLA 等）均如实留白或标设计约束，不计为已冻结契约参数。② `CQ` 总状态计数不变：1 项 `CLOSED_MET`（`CQ-21`）、1 项 `MOVED_OUT_OF_P0_BY_SCOPE`（`CQ-17`）、20 项 `OPEN`（其中计入 P0 的 14 项在准入矩阵表 B 判 `UNMET`，多数为 `PARTIAL`）。③ 22 项中 `CQ-22` 的 `O` 仅为 G3 治理原则（`PARTIAL`）；`CQ-14`/`CQ-19` 等无独立 OD 或仍缺非第一批 EC（`EC-DSB-09`/`11`、`EC-OPS-02`）的项保持 `OPEN` 并如实注明。④ 上述 Owner 裁定不改变 `product.read = NOT_READY`、`WP-02 = NOT_AUTHORIZED`、`G-07` 外部约束及阶段 B～F 实施授权边界。

---

## 5. 自洽性与冲突组合预警（防止 Owner 分开签署后出现矛盾组合）

当 Owner 分批签署不同 OD 时，以下组合约束必须同时满足，否则 Reviewer 应判 `CHANGES_REQUIRED` 或提请 Owner 二次确认：

1. **`OD-WPA-01` 与 `OD-WPA-02`**：若 `OD-WPA-01` 选 Option B（严格按 IQ-13 新平台后端 `pd_*`）且 `OD-WPA-02` 选 Mode R（坚持无 DB 实时拉取），虽不绝对禁止，但必须接受 Option B 不用 `pd_*` 存储产品数据的架构解释并在签署备注说明；若 `OD-WPA-02` 选 Mode S/H（本地库同步），则**必须同时闭合 IQ-14/IQ-15 与数据库授权**（见 `WPR-13`/`WPR-14`），不能在无 DB 架构下假装选了本地库就能直接写。**现状（2026-12-25）**：`OD-WPA-01` 已选 Option A、`OD-WPA-02` 已选 Mode R——二者自洽（无 DB 实时拉取）；上游搜索/展示字段能力须由 `OD-WPA-03`（已签 Option U2，候选 v1 未冻结）/`OD-WPA-04` 与 `EC-DSB-01` 确认，撤回机制与 SLA 须由 `OD-WPA-12` 与 `EC-DSB-12` 确认；本组合不授权数据库接入或迁移。
2. **`OD-WPA-03`（U1 纯 v4）与 `OD-WPA-04`（保留丰富搜索）**：若 `OD-WPA-03` 选 Option U1（仅 v4 单文档）但 `OD-WPA-04` 保留 `q` 模糊/多 Brand/分类/价格库存筛选搜索，则**自相矛盾**——纯 v4 无搜索接口，必须要么 `OD-WPA-02` 选 Mode S/H 且有已确认的本地同步数据源，要么 `OD-WPA-04` 同步砍掉这些搜索功能。**现状（2026-12-25）**：`OD-WPA-03` 已选 U2（候选 v1 核心端点）、`OD-WPA-04` 已签方案 B（整体下线分类维度，下线 package/stock/price 筛选与排序，MPN exact only、单选 Brand、上游默认排序、不要求 facets、limit≤50、不透明 cursor；七项均由 Owner 同会话明确指令逐项列名采纳，依据对照见 `WPA_UPSTREAM_CONTRACT_DECISION.md` §3），与 Mode R 无 DB 自洽；保留的最小查询路径仍须 `EC-DSB-01` 确认上游参数与游标语义。
3. **`OD-WPA-01` Option B/C 与 `OD-WPA-03` U1**：若目标是新平台 `pd_*` 本地库，用 v4 按 `document_id` 拉身份需要一个“从哪拿到全量/增量 `document_id` 列表”的来源；`EC-DSB-05` 或 `EC-DSB-01` 未给出文档发现/增量通道前，此组合**不具备可执行性**。
4. **`OD-WPA-08`（B1 询价制）与 `OD-WPA-04`（保留价格/库存筛选排序）**：选 B1 表示无价格库存权威源，则 `OD-WPA-04` 第 4 项必须选“本阶段下线/隐藏价格库存筛选与排序”，否则前端展示的是无来源筛选。
5. **`OD-WPA-05`（URL 含 Brand 或业务键）与站点现有 `ModelController`**：若选 D1/D2/D4 任一非裸 MPN 定位方案，后续 WP-C 必须同步修改 API 路由参数解析与前端详情链接（新分支实施，另经 Reviewer 复核），不能假设 `fd25ab5` 现状已支持。
6. **`OD-WPA-12`（撤回 SLA）与 `EC-DSB-12`（上游 SLA/索引新鲜度）**：Owner 定的 Morrishk 侧撤回 SLA **不能小于上游查询索引/撤回流自身延迟**（例如上游确认搜索索引延迟 60s，则 Owner 不能只靠搜索接口过滤承诺 5s 搜索撤回，除非有绕过索引的详情实时校验或上游推送直删机制支撑）。
