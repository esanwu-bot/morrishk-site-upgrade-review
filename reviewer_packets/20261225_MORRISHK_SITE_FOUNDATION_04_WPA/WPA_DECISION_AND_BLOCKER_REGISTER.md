# WP-A 决策与阻断项总登记册（WPA_DECISION_AND_BLOCKER_REGISTER）

| 项 | 值 |
|---|---|
| 所属工单 | `WO-MORRISHK-SITE-FOUNDATION-04`（WP-A） |
| 固定输入基线 | WO-03 提交 `c672dbe002a1a215cc0c7c1e12a4b75c47fc6ef2`（`CONTRACT_OPEN_QUESTIONS.md`、`NEXT_PHASE_READINESS_SUMMARY.md`）；站点 `fd25ab5811f9111c24cfd9f7309bcb171f68dbf9` |
| 用途 | 全包唯一的“索引总账”：15 个 Owner 决策简报（OD）、21 个外部确认项（EC）、硬阻断项（HB）、CQ-01～CQ-22 全覆盖追踪矩阵 |
| 单一事实源约定 | **每个 OD 的完整签署块只在“签署块所在文件”列指定的一份文档中出现一次**；其他文档对该 OD 的提及均为引用，不另设冲突签署栏。每个 EC 的完整确认函只在 `WPA_EXTERNAL_CONFIRMATION_REGISTER.md` 出现一次。 |

---

## 1. Owner 决策简报总登记（15 项：4 项 `OWNER_SIGNED`，11 项 `PROPOSED_PENDING_OWNER_SIGNATURE`）

| 决策编号 | 决策主题 | 关联 CQ | 签署块所在文件（唯一） | 关联外部确认函（EC） | 当前状态 |
|---|---|---|---|---|---|
| `OD-WPA-01` | 目标系统与真实 Provider 宿主代码库 | CQ-21（关联 CQ-01） | `WPA_TARGET_SYSTEM_DECISION.md` | 无（已选 Option A，不需新平台仓库信息） | `OWNER_SIGNED`（2026-12-25，Option A + 接受 IQ-13 澄清；签署块引用见 `WPA_TARGET_SYSTEM_DECISION.md` §3） |
| `OD-WPA-02` | 数据获取架构（实时拉取 / 本地同步库 / 混合） | 关联 CQ-21、CQ-01、CQ-08、CQ-15 | `WPA_TARGET_SYSTEM_DECISION.md` | `EC-DSB-12`（撤回机制与 SLA 外部证据，仍未发送） | `OWNER_SIGNED`（2026-12-25，Mode R + 六项边界；签署块引用见 `WPA_TARGET_SYSTEM_DECISION.md` §4） |
| `OD-WPA-03` | 上游接口契约体系与端点范围选型 | CQ-01、关联 CQ-02、CQ-09 | `WPA_UPSTREAM_CONTRACT_DECISION.md` | `EC-DSB-01`、`EC-DSB-02`（仍未发送） | `OWNER_SIGNED`（2026-12-25，Option U2：Business API v1 核心端点 `GET /products/search`、`GET /products/{product_business_key}`，分类端点留待 `OD-WPA-04`；候选 v1 仍 `CANDIDATE_NOT_FROZEN`；签署块引用见 `WPA_UPSTREAM_CONTRACT_DECISION.md` §2） |
| `OD-WPA-04` | 前台搜索、过滤、排序、分面与游标取舍 | CQ-13、关联 CQ-17、IQ-20 | `WPA_UPSTREAM_CONTRACT_DECISION.md` | `EC-DSB-01`、`EC-PM-02`（仅 exact，loose 语义不触发）、`EC-DSB-13`（分类已下线，转后续阶段） | `OWNER_SIGNED`（2026-12-25，方案 B：首版整体下线分类维度；另由 Owner 同会话明确指令“其余 OD-WPA-04 建议项仍按上一轮方案：MPN exact only、Brand 单选、下线 Package/Stock/Price、上游默认排序、不要求 facets、对外 limit 最大 50、不透明 cursor 安全透传。”逐项列名采纳其余七项；签署块与逐项依据对照见 `WPA_UPSTREAM_CONTRACT_DECISION.md` §3） |
| `OD-WPA-05` | 详情定位键与公开详情 URL 方案 | CQ-05 | `WPA_PRODUCT_IDENTITY_DECISIONS.md` | `EC-DSB-05` | `PROPOSED_PENDING_OWNER_SIGNATURE` |
| `OD-WPA-06` | MPN 规范化规则与统一复用 | CQ-06 | `WPA_PRODUCT_IDENTITY_DECISIONS.md` | `EC-DSB-06` | `PROPOSED_PENDING_OWNER_SIGNATURE` |
| `OD-WPA-07` | 多文档消歧与 `ProductLocator`/SYN-012 修订授权 | CQ-07 | `WPA_PRODUCT_IDENTITY_DECISIONS.md` | `EC-DSB-05` | `PROPOSED_PENDING_OWNER_SIGNATURE` |
| `OD-WPA-08` | 价格/库存权威来源与询价制策略 | CQ-08 | `WPA_PRODUCT_IDENTITY_DECISIONS.md` | `EC-DSB-07`、`EC-PM-01` | `PROPOSED_PENDING_OWNER_SIGNATURE` |
| `OD-WPA-09` | 真实发布公开策略与最小 Scope 原则 | CQ-10、关联 CQ-09、CQ-18 | `WPA_PRODUCT_IDENTITY_DECISIONS.md` | `EC-DSB-07`、`EC-DSB-10` | `PROPOSED_PENDING_OWNER_SIGNATURE` |
| `OD-WPA-10` | 上游状态码到站点对外映射与防枚举 | CQ-11（关联 CQ-14） | `WPA_SECURITY_AND_ERROR_CONTRACT.md` | `EC-DSB-08`、`EC-DSB-02`、`EC-DSB-09` | `PROPOSED_PENDING_OWNER_SIGNATURE` |
| `OD-WPA-11` | 依赖故障（含空体 500）与重试/熔断策略 | CQ-12 | `WPA_SECURITY_AND_ERROR_CONTRACT.md` | `EC-DSB-09` | `PROPOSED_PENDING_OWNER_SIGNATURE` |
| `OD-WPA-12` | 产品撤回传播 SLA 目标与缓存失效模式 | CQ-15 | `WPA_CACHE_AND_REVOCATION_REQUIREMENTS.md` | `EC-DSB-12`、`EC-OPS-02` | `PROPOSED_PENDING_OWNER_SIGNATURE` |
| `OD-WPA-13` | 本地 Keycloak 开发参数偏差处置 | CQ-20（本地偏差部分） | `WPA_SECURITY_AND_ERROR_CONTRACT.md` | 与 `EC-OPS-05` 域名/拓扑区分 | `PROPOSED_PENDING_OWNER_SIGNATURE` |
| `OD-WPA-14` | 凭证保管/轮换维护窗口与生产回滚禁 Mock | O-9 / IQ-11/12 剩余（安全治理） | `WPA_SECURITY_AND_ERROR_CONTRACT.md` | `EC-OPS-04` | `PROPOSED_PENDING_OWNER_SIGNATURE` |
| `OD-WPA-15` | IQ 治理签署闭环与决策效力顺序 | CQ-22、关联 CQ-02 | `WPA_UPSTREAM_CONTRACT_DECISION.md` | `EC-DSB-02` | `PROPOSED_PENDING_OWNER_SIGNATURE` |

**签署有效性核验规则（供 Reviewer 检查）**：
1. 上表 15 行中，`OD-WPA-01`（Option A + 接受 IQ-13 澄清）、`OD-WPA-02`（Mode R + 六项边界）、`OD-WPA-03`（Option U2 + 5 项冻结前补齐要求）与 `OD-WPA-04`（方案 B：首版整体下线分类维度 + 同会话另一段明确指令逐项列名采纳的七项搜索契约参数）已按规则 2 由执行方在 2026-12-25 的新提交中记录为 `OWNER_SIGNED`，其签署块逐字引用 Owner 会话指令原文（“A”“接受”“确认”“Owner 已明确选择方案 B”，以及“其余 OD-WPA-04 建议项仍按上一轮方案：MPN exact only、Brand 单选、下线 Package/Stock/Price、上游默认排序、不要求 facets、对外 limit 最大 50、不透明 cursor 安全透传。”）与日期，非 Owner 手写签名；其余 **11 行**仍全部为 `PROPOSED_PENDING_OWNER_SIGNATURE`，不含已填写的 `Owner Signature` 或真实 `Date`。
2. 后续 Owner 若通过会话指令作出裁定：应由执行方在**新提交**中把 Owner 的明确指令原文与日期引用到对应签署块、并将该行状态改为 `OWNER_SIGNED`（仅限 Owner 明确选定的项，未签项保持不变），同时更新 `WPA_IMPLEMENTATION_ENTRY_ASSESSMENT.md`。
3. 若 Owner 直接在文档副本上填写签署：需提交签署的 diff 或签署版 PDF/哈希归档，Reviewer 核对签署块内容与所选选项无矛盾（例如不能一边选 `OD-WPA-01` Option B 新平台后端，一边在 `OD-WPA-03` 限定只能用 Yii2 `fd25ab5` 内部类）。

---

## 2. 外部确认函总登记（21 项，全部 `PREPARED_NOT_SENT`）

完整确认函文本见 `WPA_EXTERNAL_CONFIRMATION_REGISTER.md`。此处给出跨文档索引：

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
| `HB-03` | 产品身份定位、多文档消歧、展示字段真源与真实发布闸门未定 | CQ-05～10 未闭合（分类维度已按 `OD-WPA-04` 移出本阶段，CQ-17 记 `MOVED_OUT_OF_P0_BY_SCOPE`，不阻断本项）；现有策略依赖 `synthetic=true` 与 `document_id` 计数 | Owner 签署 `OD-WPA-05`～`09` + Ds Bit 键/Normalizer/Schema 书面确认（`EC-DSB-05/06/07`） | WP-A 纸面 P0 |
| `HB-04` | 撤回 SLA、错误映射与 Scope 契约未定 | CQ-11/15/18 未闭合；上游撤回机制未确认 | `OD-WPA-10`、`OD-WPA-12` 签署 + `EC-DSB-08/10/12` 书面确认 | WP-A 纸面 P0（撤回实测在 T4） |
| `HB-05` | Q10c 域名前置未满足（IQ-10/IQ-22 书面确认缺失），RS 权威 commit 未远端固化/未与 Keycloak 联验 | RQ-01～09 9/9 未答复；RS `96ec641` 未推远端、`origin/main` 无 RS 代码；无 Keycloak↔RS JWT 验签证据 | `EC-OPS-05`（IQ-10/22 确认）+ `EC-DSB-03/04`（URL 与 commit/部署方案书面确认）；实例部署与 **T3-10 联验**在 WP-B 完成 | WP-A 闭合书面部分（IQ-10/22、URL、commit 方案）；WP-B 闭合实例与 T3-10 |
| `HB-06` | 正式 OAuth Client 未注册、无任何已授权可用凭证 | `morrishk-*` Client 未建；Secret 未申请；凭证操作 `NOT_AUTHORIZED` | WP-A 先书面确认 Scope 表与最小权限原则（`EC-DSB-10`、`EC-OPS-04`、`OD-WPA-09`）；实际注册与 Secret 交付需 Owner **WP-B 非生产凭据专项授权** | 书面 Scope/计划属 WP-A；注册与凭据使用属 WP-B（生产凭据属 WP-F） |

---

## 4. CQ-01 ～ CQ-22 全覆盖追踪矩阵（22 项：1 项 `CLOSED_MET`，1 项 `MOVED_OUT_OF_P0_BY_SCOPE`，20 项 `OPEN`）

> 诚实声明：**WP-A 文档编写本身不关闭任何 CQ；任何关闭只来自有效的 Owner 决策或外部书面证据。** 截至固定交付提交 `6602de0`，22 项全部为 `OPEN`；本新提交仅依据 Owner 2026-12-25 会话明确指令（`OD-WPA-01` = Option A + 接受 IQ-13 澄清；`OD-WPA-02` = Mode R + 六项边界）将 `CQ-21` 记为 `CLOSED_MET`（`MET_O_ONLY`，证据引用见 `WPA_TARGET_SYSTEM_DECISION.md` §3/§4 签署块，待 Reviewer 核验），其余 21 项仍为 `OPEN`。`OD-WPA-03` 已签 Option U2 仅使 `CQ-01`/`CQ-02` 的 `O` 部分具备（`PARTIAL`），因缺 `EC-DSB-01`/`EC-DSB-02` 外部确认与候选冻结，`CQ-01`/`CQ-02` 保持 `OPEN`/`UNMET`；`OD-WPA-04` 已签方案 B（首版整体下线分类维度）并由 Owner 同会话指令逐项列名采纳七项搜索契约参数（依据对照见 `WPA_UPSTREAM_CONTRACT_DECISION.md` §3），`CQ-17` 按 X 记 `MOVED_OUT_OF_P0_BY_SCOPE`（移出 P0 分母并转 P1 后续待办，不计入 `MET` 分子），`CQ-13` 的 `O` 部分具备但因缺 `EC-DSB-01` 仍 `OPEN`（`UNMET`）。
>
> **关闭状态回填规则（F-02 修订，与 `WPA_IMPLEMENTATION_ENTRY_ASSESSMENT.md` §2 完全一致）**：不得因单项证据到位就改状态。只有满足该 CQ 在表 A 中的 `CloseRule` 组合（`close_mode`）且通过底线检查时，才可改为 `CLOSED_MET`（并在引用中写明对应的 `MET_O_AND_E` / `MET_O_ONLY` / `MET_BY_SCOPED_X` 证据组合出处，附各 `O`/`E`/`X` 文件 SHA-256 或 Owner 指令引用）；仅有 `O` 或仅有 `E` 而缺另一方时只能标注 `PARTIAL`（P0 仍判 `UNMET`）。若按 `SCOPE_CUT_ELIGIBLE` 规则移出本阶段范围，则记 `NOT_TRIGGERED_BY_SCOPE`（CQ-02）或 `MOVED_OUT_OF_P0_BY_SCOPE`（CQ-17），**不伪装成已实现的 `MET`**。下表“close_mode”列与表 A 逐行一致。覆盖率：**22 / 22 = 100%**，无遗漏编号。

| CQ 编号 | 原优先级（WO-03 核心） | 本评估门禁级别 | close_mode | 归属 WP-A 工作包（主 / 辅） | 主说明文档（章节） | 关联 OD | 关联 EC | 当前 CQ 状态 |
|---|---|---|---|---|---|---|---|---|
| CQ-01 | `P0` | `P0` | `O_AND_E` | WP-A2（主）/ WP-A1 | `WPA_UPSTREAM_CONTRACT_DECISION.md` §2；`WPA_API_CAPABILITY_MATRIX.md` | `OD-WPA-03`（关联 `OD-WPA-02`） | `EC-DSB-01` | `OPEN` |
| CQ-02 | `P0（若候选 v1 被选用）` | `条件P0-单列` | `SCOPE_CUT_ELIGIBLE` | WP-A2（主）/ WP-A6 | `WPA_UPSTREAM_CONTRACT_DECISION.md` §1/§2/§6；`WPA_DECISION_AND_BLOCKER_REGISTER.md` | `OD-WPA-03`、`OD-WPA-15` | `EC-DSB-02` | `OPEN` |
| CQ-03 | `P0（联调前必须确认）` | `P0` | `O_AND_E` | WP-A2（主）/ WP-A5 | `WPA_UPSTREAM_CONTRACT_DECISION.md` §4.1；`WPA_API_CAPABILITY_MATRIX.md` §3 | 无独立 OD（事实拓扑确认项） | `EC-DSB-03`、`EC-OPS-01` | `OPEN` |
| CQ-04 | `P0` | `P0`（纸面 commit/方案部分） | `O_AND_E` | WP-A2（主）/ WP-A5 | `WPA_UPSTREAM_CONTRACT_DECISION.md` §4.2 | 无独立 OD（事实基线确认项） | `EC-DSB-04`（实例运行门禁另在 WP-B） | `OPEN` |
| CQ-05 | `P0` | `P0` | `O_AND_E` | WP-A3（主） | `WPA_PRODUCT_IDENTITY_DECISIONS.md` §1/§2；`WPA_PRODUCT_DATA_AUTHORITY_MATRIX.md` | `OD-WPA-05` | `EC-DSB-05` | `OPEN` |
| CQ-06 | `P0` | `P0` | `O_AND_E` | WP-A3（主） | `WPA_PRODUCT_IDENTITY_DECISIONS.md` §3 | `OD-WPA-06` | `EC-DSB-06` | `OPEN` |
| CQ-07 | `P0` | `P0` | `O_AND_E` | WP-A3（主） | `WPA_PRODUCT_IDENTITY_DECISIONS.md` §4 | `OD-WPA-07` | `EC-DSB-05` | `OPEN` |
| CQ-08 | `P0` | `P0` | `O_AND_E` | WP-A3（主） | `WPA_PRODUCT_IDENTITY_DECISIONS.md` §5；`WPA_PRODUCT_DATA_AUTHORITY_MATRIX.md` §3 | `OD-WPA-08` | `EC-DSB-07`、`EC-PM-01` | `OPEN` |
| CQ-09 | `P0（若混用两套数据）` | `P0`（保守计入） | `O_AND_E` | WP-A2（主模型表）/ WP-A3（公开准入） | `WPA_UPSTREAM_CONTRACT_DECISION.md` §5；`WPA_PRODUCT_IDENTITY_DECISIONS.md` §6 | `OD-WPA-09`（公开准入联动） | `EC-DSB-07` | `OPEN` |
| CQ-10 | `P0` | `P0` | `O_AND_E` | WP-A3（主）/ WP-A4 | `WPA_PRODUCT_IDENTITY_DECISIONS.md` §6 | `OD-WPA-09` | `EC-DSB-07` | `OPEN` |
| CQ-11 | `P0` | `P0` | `O_AND_E` | WP-A4（主） | `WPA_SECURITY_AND_ERROR_CONTRACT.md` §2/§3/§4 | `OD-WPA-10` | `EC-DSB-08` | `OPEN` |
| CQ-12 | `P1（联调 T2/T4 前必闭合）` | `P1` | `O_AND_E` | WP-A4（主） | `WPA_SECURITY_AND_ERROR_CONTRACT.md` §5 | `OD-WPA-11` | `EC-DSB-09` | `OPEN` |
| CQ-13 | `P0` | `P0` | `SCOPE_CUT_ELIGIBLE` | WP-A2（主）/ WP-A3（游标与前端） | `WPA_UPSTREAM_CONTRACT_DECISION.md` §3；`WPA_API_CAPABILITY_MATRIX.md` §1 | `OD-WPA-04` | `EC-DSB-01`、`EC-PM-02` | `OPEN` |
| CQ-14 | `P1` | `P1` | `O_AND_E` | WP-A4（主，按 Owner 批准默认安排补入） | `WPA_SECURITY_AND_ERROR_CONTRACT.md` §6.3；`WPA_CACHE_AND_REVOCATION_REQUIREMENTS.md`（配额约束轮询） | `OD-WPA-11`（退避联动，签署块在 `WPA_SECURITY_AND_ERROR_CONTRACT.md`） | `EC-OPS-02`、`EC-DSB-09` | `OPEN` |
| CQ-15 | `P0` | `P0` | `O_AND_E` | WP-A4（主） | `WPA_CACHE_AND_REVOCATION_REQUIREMENTS.md` | `OD-WPA-12` | `EC-DSB-12` | `OPEN` |
| CQ-16 | `P2` | `P2` | `O_AND_E` | WP-A4（主） | `WPA_SECURITY_AND_ERROR_CONTRACT.md` §6.4 | 无独立 OD（按确认规则桥接） | `EC-DSB-08`、`EC-OPS-03` | `OPEN` |
| CQ-17 | `P1（若首页/搜索保留分类维度则升为 P0）` | `P1`（原 `P0` 保守计入；已按 `OD-WPA-04` 裁剪移出 P0 分母，2026-12-25） | `SCOPE_CUT_ELIGIBLE` | WP-A3（字段/映射）/ WP-A2（搜索范围） | `WPA_PRODUCT_DATA_AUTHORITY_MATRIX.md` §3（`category` 行）与 §5；`WPA_UPSTREAM_CONTRACT_DECISION.md` §3 | `OD-WPA-04`（已签：首版整体下线分类维度） | `EC-DSB-13`、`EC-PM-01`（转后续阶段事项，未发送） | `MOVED_OUT_OF_P0_BY_SCOPE`（`OD-WPA-04` 方案 B，2026-12-25；不计入 `MET`，转 P1 后续待办；待 Reviewer 核验） |
| CQ-18 | `P0` | `P0` | `O_AND_E` | WP-A4（主）/ WP-A3（最小权限） | `WPA_SECURITY_AND_ERROR_CONTRACT.md` §6.1；`WPA_PRODUCT_IDENTITY_DECISIONS.md` §6 | `OD-WPA-09`（最小 scope 原则） | `EC-DSB-10`、`EC-OPS-04` | `OPEN` |
| CQ-19 | `P1（实施 TokenProvider 前必须确认 URL）` | `P1` | `O_AND_E` | WP-A4（主） | `WPA_SECURITY_AND_ERROR_CONTRACT.md` §6.2 | 无独立 OD（依 Q3a 已决方向 + 书面 URL 确认） | `EC-DSB-11`、`EC-OPS-01` | `OPEN` |
| CQ-20 | `P0` | `P0` | `O_AND_E` | WP-A4（主）/ WP-A5 | `WPA_SECURITY_AND_ERROR_CONTRACT.md` §6.2/§7；`WPA_UPSTREAM_CONTRACT_DECISION.md` §4.1 | `OD-WPA-13`（本地偏差部分） | `EC-OPS-05`（IQ-10/22 部分）、`EC-DSB-03` | `OPEN` |
| CQ-21 | `P0` | `P0` | `O_ONLY` | WP-A1（主） | `WPA_TARGET_SYSTEM_DECISION.md` | `OD-WPA-01`、`OD-WPA-02`（均已 `OWNER_SIGNED`，2026-12-25） | 无外部 EC（Owner 决策项） | `CLOSED_MET`（`MET_O_ONLY`：Option A + IQ-13 澄清、Mode R 自洽；待 Reviewer 核验） |
| CQ-22 | `P1` | `P1` | `O_AND_E` | WP-A2（契约治理）/ WP-A6（准入矩阵） | `WPA_UPSTREAM_CONTRACT_DECISION.md` §6；`WPA_IMPLEMENTATION_ENTRY_ASSESSMENT.md` §2 | `OD-WPA-15` | `EC-DSB-02`（授权维护人状态口径部分） | `OPEN` |

> 补充说明（2026-12-25）：`CQ-01` 的 `O` 部分已具备（`OD-WPA-03` 已签 Option U2；与 `OD-WPA-04` 的组合已自洽——`OD-WPA-04` 已签，保留功能限定为 MPN exact 搜索 + 单选 Brand + 上游默认排序 + limit≤50 + 不透明 cursor，分类/package/stock/price 筛选排序下线），但因缺 `EC-DSB-01`/`EC-DSB-02` 外部确认与候选冻结，仍为 `OPEN`（`PARTIAL`，P0 仍 `UNMET`）；`CQ-02` 因选 U2 依赖候选 v1，条件已触发，因 IQ-05/09/15 与冻结证明未闭合仍为 `OPEN`（`UNMET`）；`CQ-09` 因候选 v1 身份模型待 `EC-DSB-07` 与 `OD-WPA-09`，仍为 `OPEN`；`CQ-13` 的 `O` 已具备（`OD-WPA-04` 已签，含七项搜索契约参数；依据对照见 `WPA_UPSTREAM_CONTRACT_DECISION.md` §3），因缺 `EC-DSB-01` 对保留功能的上游参数/游标依据仍为 `OPEN`（`UNMET`）；`CQ-17` 已按 `OD-WPA-04` 的 X 记 `MOVED_OUT_OF_P0_BY_SCOPE`（P0 分母 16→15）。

---

## 5. 自洽性与冲突组合预警（防止 Owner 分开签署后出现矛盾组合）

当 Owner 分批签署不同 OD 时，以下组合约束必须同时满足，否则 Reviewer 应判 `CHANGES_REQUIRED` 或提请 Owner 二次确认：

1. **`OD-WPA-01` 与 `OD-WPA-02`**：若 `OD-WPA-01` 选 Option B（严格按 IQ-13 新平台后端 `pd_*`）且 `OD-WPA-02` 选 Mode R（坚持无 DB 实时拉取），虽不绝对禁止，但必须接受 Option B 不用 `pd_*` 存储产品数据的架构解释并在签署备注说明；若 `OD-WPA-02` 选 Mode S/H（本地库同步），则**必须同时闭合 IQ-14/IQ-15 与数据库授权**（见 `WPR-13`/`WPR-14`），不能在无 DB 架构下假装选了本地库就能直接写。**现状（2026-12-25）**：`OD-WPA-01` 已选 Option A、`OD-WPA-02` 已选 Mode R——二者自洽（无 DB 实时拉取）；上游搜索/展示字段能力须由 `OD-WPA-03`（已签 Option U2，候选 v1 未冻结）/`OD-WPA-04` 与 `EC-DSB-01` 确认，撤回机制与 SLA 须由 `OD-WPA-12` 与 `EC-DSB-12` 确认；本组合不授权数据库接入或迁移。
2. **`OD-WPA-03`（U1 纯 v4）与 `OD-WPA-04`（保留丰富搜索）**：若 `OD-WPA-03` 选 Option U1（仅 v4 单文档）但 `OD-WPA-04` 保留 `q` 模糊/多 Brand/分类/价格库存筛选搜索，则**自相矛盾**——纯 v4 无搜索接口，必须要么 `OD-WPA-02` 选 Mode S/H 且有已确认的本地同步数据源，要么 `OD-WPA-04` 同步砍掉这些搜索功能。**现状（2026-12-25）**：`OD-WPA-03` 已选 U2（候选 v1 核心端点）、`OD-WPA-04` 已签方案 B（整体下线分类维度，下线 package/stock/price 筛选与排序，MPN exact only、单选 Brand、上游默认排序、不要求 facets、limit≤50、不透明 cursor；七项均由 Owner 同会话明确指令逐项列名采纳，依据对照见 `WPA_UPSTREAM_CONTRACT_DECISION.md` §3），与 Mode R 无 DB 自洽；保留的最小查询路径仍须 `EC-DSB-01` 确认上游参数与游标语义。
3. **`OD-WPA-01` Option B/C 与 `OD-WPA-03` U1**：若目标是新平台 `pd_*` 本地库，用 v4 按 `document_id` 拉身份需要一个“从哪拿到全量/增量 `document_id` 列表”的来源；`EC-DSB-05` 或 `EC-DSB-01` 未给出文档发现/增量通道前，此组合**不具备可执行性**。
4. **`OD-WPA-08`（B1 询价制）与 `OD-WPA-04`（保留价格/库存筛选排序）**：选 B1 表示无价格库存权威源，则 `OD-WPA-04` 第 4 项必须选“本阶段下线/隐藏价格库存筛选与排序”，否则前端展示的是无来源筛选。
5. **`OD-WPA-05`（URL 含 Brand 或业务键）与站点现有 `ModelController`**：若选 D1/D2/D4 任一非裸 MPN 定位方案，后续 WP-C 必须同步修改 API 路由参数解析与前端详情链接（新分支实施，另经 Reviewer 复核），不能假设 `fd25ab5` 现状已支持。
6. **`OD-WPA-12`（撤回 SLA）与 `EC-DSB-12`（上游 SLA/索引新鲜度）**：Owner 定的 Morrishk 侧撤回 SLA **不能小于上游查询索引/撤回流自身延迟**（例如上游确认搜索索引延迟 60s，则 Owner 不能只靠搜索接口过滤承诺 5s 搜索撤回，除非有绕过索引的详情实时校验或上游推送直删机制支撑）。
