# WP-A Owner 决策与准入评估材料（`OD-WPA-05`～`15` / P0 阻断 / `EC-*` 外发 / `G-03`·`G-05`·`G-06`）

| 项 | 值 |
|---|---|
| 材料性质 | Owner 决策与准入评估材料（建议稿）；**不代签 OD、不外发 EC、不构成任何授权** |
| 评估对象 | `WO-MORRISHK-SITE-FOUNDATION-04`（WP-A）：已签 `OD-WPA-05`～`15`（OD 裁定已完成）、P0 阻断项、`EC-*` 外发筛选、`G-03`/`G-05`/`G-06` 缺口 |
| 权威基线（只读引用） | WP-A packet `reviewer_packets/20261225_MORRISHK_SITE_FOUNDATION_04_WPA/`（固定提交 `2c59ddb`，零变更）；`WO-DSB-ADMIN-02` `R01`～`R07`（固定提交 `a0daa31`，`OWNER_ACCEPTED`）；`OD-DSB-ADMIN-01`～`04` 决策记录（`41a78c7`） |
| 日期 | 2026-12-26 |
| 修订 | R1（2026-12-26）：按 Reviewer 对 `bd81545` 的 `RETURN_FOR_REVISION` 最小修订 P1-01（`CQ-20` 对 `EC-OPS-05` 的条件依赖）、P1-02（`EC-OPS-01`/`EC-OPS-05` 外发信息范围与脱敏）、P2-01（12/15 所需 OD 与 EC 分类）、P2-02（`OD-WPA-07` 字典序兜底限制）；见 §7 |
| 证据标注 | `【A 事实】` / `【B 决策】` / `【C 待确认】` / `【D 新待决策】` |
| 当前状态 | WP-A 准入 `BLOCKED` / `NOT_READY_FOR_IMPLEMENTATION_APPROVAL`；P0 满足 **1/15**（仅 `CQ-21` 记 `MET_O_ONLY`）；`OD-WPA-05`～`15` 11 项已全部 `OWNER_SIGNED`（连同 `OD-WPA-01`～`04` 共 15/15 项 `OWNER_SIGNED`，以当前权威登记册为准）；21 份 `EC-*` 全部 `PREPARED_NOT_SENT`（0 回复，实际发送授权仍须逐份取得）；候选 Business API v1 `CANDIDATE_NOT_FROZEN`；阶段 B～F 未授权；`EC-*` 外发实际发送授权 `NOT_GRANTED`（第一批 11 份仅为准备与逐份审批范围） |

---

## 0. 摘要与后续待 Owner 决定的事项（OD 裁定已完成）

### 0.1 一句话结论

`【A 事实】` WP-A 仍为 `BLOCKED`（P0 满足 1/15）。**OD 裁定已完成**：`OD-WPA-05`～`15`（连同 `OD-WPA-01`～`04` 共 15 项）均已 `OWNER_SIGNED`。后续可推进的 Owner 动作主要是：**对必要 `EC-*` 的最终定稿与逐份外发审批**（注意：第一批 11 份目前仅为**准备与逐份审批范围**，21 份仍全部 `PREPARED_NOT_SENT`，实际发送授权须逐份单独取得）以及 **`G-05` 基础补齐安排**。按本材料筛选的 10 份（**9 份主 P0 + 1 份条件 P0 `EC-DSB-02`**）全部获发送授权且收到实质回复、且关闭对应 CQ 所需的**最小 OD 集合**（`OD-WPA-05`～`10`、`12`、`15` 均已 `OWNER_SIGNED`；详见 §2.2）已具备的条件下，P0 最高可至 **12/15**；`CQ-03` 依赖 `EC-OPS-01`、`CQ-04` 依赖 `EC-DSB-04`、`CQ-20` 依赖 `EC-OPS-01`（**仅当使用 Q10c/公网/共享拓扑时**另需 `EC-OPS-05`）。三份当前均被 `OD-DSB-ADMIN-04` 暂不授权外发，故**当前情形下** P0 上限为 12/15，`G-07` 仍不能转绿；但 `EC-OPS-05` 是否必要取决于 `OD-WPA-13` 最终选定的环境范围（选本地隔离回环时公网 DNS/TLS 等子项可裁剪推迟），不能推导为“无论选什么环境都必须同时恢复三份”。是否恢复 `EC-DSB-04`/`EC-OPS-01` 的外发授权（以及 `EC-OPS-05` 在选定 Q10c/公网/共享拓扑时是否恢复）是本轮需要 Owner 明确的一个实际决策点；`EC-OPS-01`/`EC-OPS-05` 的外发须先完成最小化裁剪与接收方/脱敏限定（§3.5）。

### 0.2 OD 裁定结果与后续待 Owner 决定事项

| 编号 | 事项 / 请求决定 | 材料位置 | 当前状态 / 建议（供参考，不代签） |
|---|---|---|---|
| `D-1`（已完成） | `OD-WPA-05`～`15` 共 11 项逐项裁定**已完成**：连同 `OD-WPA-01`～`04` 全部 15 项均已 `OWNER_SIGNED`（权威签署块与当前权威登记册为准，本文件不代签、不改写） | §1（裁定方案与建议留档） | OD 裁定步骤已完成；但外部 `E` 仍未取得（相关 `EC-*` 0 回复），各 CQ 不因 OD 已签而自动关闭 |
| `D-2` | 逐份审批 `EC-*` 外发定稿与实际发送授权（21 份筛选结论见 §3；第一批 11 份现仅为**准备与逐份审批范围**） | §3 | 建议授权外发 10 份（**9 份主 P0 + 1 份条件 P0 `EC-DSB-02`**）；`EC-DSB-14` 可随批（低成本）；`EC-OPS-01`/`EC-OPS-05` 须先按 §3.5 最小化裁剪并限定接收方/脱敏后再报批；其余按 §3 分批/不发。填入具名接收人并重算双 SHA-256 后，实际发送授权仍须**逐份**取得，全部保持 `PREPARED_NOT_SENT` 直至获批发送 |
| `D-3` | 对 `EC-DSB-04`、`EC-OPS-01`、`EC-OPS-05` 逐项决定（维持 `OD-DSB-ADMIN-04` 暂缓，或单独授权） | §3、§3.5、§2 汇总 | 三份均不涉及真实环境操作、不请求凭据、不传输业务数据，但 `EC-OPS-01`/`EC-OPS-05` 的确认内容属敏感基础设施信息与安全配置元数据（§3.5），须先最小化裁剪并限定接收方/脱敏。必要性：`EC-DSB-04` 为 `CQ-04` 必要；`EC-OPS-01` 为 `CQ-03`、`CQ-20` 共同必要；`EC-OPS-05` 仅在 `OD-WPA-13` 选 Q10c/公网/共享拓扑时必要（选本地隔离回环可裁剪推迟）。若维持三份暂缓：接受 P0 上限 12/15、`G-07` 无法转绿；若希望推进 `G-07`：至少需恢复 `EC-DSB-04` 与 `EC-OPS-01`（裁剪后），`EC-OPS-05` 视环境范围而定 |
| `D-4` | `G-05` 基础补齐安排，以及 `OD-DSB-ADMIN-04` 暂缓事项（技术栈/环境）在阶段 B 前的再决策时点 | §4.2 | 指定 `FC-04` 仓库、`FC-20` 团队；技术栈/环境/存储与 `OD-DSB-ADMIN-04` 合并决策；`FC-15` 合成数据方案 |

### 0.3 与 `OD-DSB-ADMIN-01`～`04` 的衔接

| `OD-DSB-ADMIN` 决策（`41a78c7`） | 与 WP-A 的衔接 |
|---|---|
| `OD-DSB-ADMIN-01` 认证选 B（OIDC，独立 Client/权限映射；MFA 由身份服务统一执行；前提是身份服务可用性与运维责任得到确认）；审计保留期待 `EC-OPS-03` | 与 `OD-WPA-13`（本地 Keycloak 偏差）、`OD-WPA-14`（凭据保管/轮换）方向一致；`EC-OPS-03`、`EC-OPS-04` 同时服务后台与站点认证边界 |
| `OD-DSB-ADMIN-02` 首期单租户（D-29 原始出处未找到，不作为已核实原始决策） | 阶段 B 数据模型不引入多租户设计；不影响 WP-A 现有 OD，仅作为契约冻结时的口径输入 |
| `OD-DSB-ADMIN-03` 选①（不引入自动低置信度判定；不确定身份人工复核、不自动合并/确认；唯一性仅对 `CONFIRMED` 且 `ACTIVE` 生效；`normalizer_version` 纳入版本管理；`PENDING_REVIEW` 仅内部状态、不对外） | 与 `OD-WPA-06`（统一版本化 Normalizer）、`OD-WPA-07`（多文档消歧不随机取一）、`OD-WPA-09`（公开准入仅 `CONFIRMED`）方向一致；`normalizer_version` 规范与测试向量仍待 `EC-DSB-06` |
| `OD-DSB-ADMIN-04` 选③（暂缓最终部署环境与技术栈；阶段 B 前明确责任人；首期环境隔离/凭据管理/数据边界必须明确；**暂不授权外发 `EC-DSB-04`、`EC-OPS-01`、`EC-OPS-05`**，后续如有必要逐项申请） | 直接影响 §3 的 `EC-*` 筛选（3 份暂不授权）与 §4 的 `G-05`（`FC-05/06/07/09/10/13`）及 `G-03`（`EC-DSB-04` 基线确认）；本材料按“逐项申请”口径提交，不视为已恢复授权 |

### 0.4 本材料明确不做的事

不启动阶段 B～F 实施；不进行数据库/DDL/迁移、环境、凭据、真实接口操作；不改变 `G-07` 外部约束；不代签任何 `OD-*`；不外发任何 `EC-*`；不修改已验收 packet（`WO-02` packet `a0daa31`、`01` packet `cc9fd93`、WP-A packet `2c59ddb`）；不改变任何 `OD-*`/`EC-*`/`CQ-*` 状态。

---

## 1. `OD-WPA-05`～`15` 决策材料（逐项）

> 说明：每项按“问题 / 建议 / 依据 / 影响范围 / 待确认事项 / 关联门禁”列明；**建议仅为供裁定的建议，不代替 Owner 决定**。签署块唯一位置在 WP-A packet 指定文件（只读引用，不改写 packet）；签署后的回填按 `WPA_DECISION_AND_BLOCKER_REGISTER.md` §1 规则 2 在新提交中记录 Owner 指令原文与日期。

### 1.1 `OD-WPA-05` 详情定位键与公开详情 URL 方案

| 项 | 内容 |
|---|---|
| 关联 | CQ-05（P0）；`EC-DSB-05`；签署块唯一位置：`WPA_PRODUCT_IDENTITY_DECISIONS.md` §2 |
| 问题 | 站点现详情 `GET /api/v1/models/<mpn>`（`findPublicByMpn`）仅按 `identity->mpnText` 匹配、完全不看 Brand；IQ-01 明确同 MPN 不同 Brand 为两个独立产品，裸 MPN 无法唯一确定详情，多 Brand 命中时存在串号风险 |
| 建议（供裁定） | 优先 **Option D1**：保留 `/api/v1/models/<mpn>` 并增加显式品牌参数（`?brand=`，内部映射为 `(mpn_norm, brand_norm)` → `product_business_key`）；无 `brand` 且命中多个 Brand 时返回品牌候选（具体 HTTP 码与 `OD-WPA-10` 对齐），不得随机取一；同时明确旧 `/models/{mpn}` 链接兼容策略（重定向／候选页／404）。D2（品牌段路径）SEO 更好但需同步改前端路由与既有链接；D4（业务键定位）与已选 U2 的 `GET /products/{product_business_key}` 匹配，但旧裸 MPN 入口仍需一次解析；D3 不推荐（违反 IQ-01，串号风险） |
| 依据 | `WPA_PRODUCT_IDENTITY_DECISIONS.md` §1 四键事实（`document_id` 仅文档标识、`uid`/`pbk1` 生命周期与等价关系未确认、`product_business_key` 编码待定）与 §2 核心矛盾；IQ-01 方向；`OD-WPA-03` 已签 Option U2；`fd25ab5` `ProductLocator` 现状 |
| 影响范围 | CQ-05（P0）；`EC-DSB-05`；工作包 `W2`/`W3`/`W7`；阶段 B、C；后续 WP-C 需改 `ModelController`/`findPublicByMpn`（不在本工单）；与 `OD-WPA-07`（消歧）、`OD-WPA-10`（消歧对外码）联动；缓存键/反向索引（`OD-WPA-12`） |
| 待确认事项 | `EC-DSB-05` 四键等价/编码/唯一性；无 `brand` 多 Brand 命中时对外响应形态（结合 `OD-WPA-10`）；旧链接兼容策略（签署块留空）；品牌 slug↔`brand_norm` 映射归属与维护方 |
| 关联门禁 | G-03（阶段 B 契约冻结：详情定位与 URL 契约）；CQ-05（P0） |

### 1.2 `OD-WPA-06` MPN 规范化规则统一

| 项 | 内容 |
|---|---|
| 关联 | CQ-06（P0）；`EC-DSB-06`；签署块唯一位置：`WPA_PRODUCT_IDENTITY_DECISIONS.md` §3 |
| 问题 | `fd25ab5` `ProductLocator::normalizeMpn` 仅 `strtoupper(trim($mpn))`，不处理内部空白、全角/半角连接符、`/`、`+`、后缀分隔符与 Unicode NFKC；IQ-01 要求统一版本化 `MpnNormalizer`、禁止各模块各自清洗，站点 `mpn_norm` 必须与上游逐字一致，否则查询键、缓存键、多 Brand 去重与上游不一致 |
| 建议（供裁定） | **Option N1**：由 Ds Bit 书面发布 `MpnNormalizer` 正式规范与测试向量（`EC-DSB-06`），站点适配层仅保留一个带版本常量的 Normalizer 实现，查询键/缓存键/身份匹配统一调用，保留 `mpn_raw` 用于展示/日志；缓存 key 纳入 `normalizer_version`，版本升级自动隔离旧缓存。N2（继续 `strtoupper(trim())`）与 IQ-01 冲突，不建议。与 `OD-DSB-ADMIN-03` 第 4 项方向一致 |
| 依据 | `WPA_PRODUCT_IDENTITY_DECISIONS.md` §3 差距与规则要求；IQ-01；v4 八字段含 `normalizer_version`；`OD-DSB-ADMIN-03` 决策记录（`41a78c7`） |
| 影响范围 | CQ-06（P0）；`EC-DSB-06`；`W3`；阶段 B、C；缓存隔离（`OD-WPA-12`）；后台归一/复核队列（`W3`） |
| 待确认事项 | `EC-DSB-06` 规范版本号（`MPN-NORM-v1` 或确认版本）与测试向量；非法/空 MPN 输入边界（如不参与查询、返回 400，签署块留空）；`normalizer_version` 升级时缓存失效与旧数据兼容策略 |
| 关联门禁 | G-03；CQ-06（P0） |

### 1.3 `OD-WPA-07` 多文档消歧与 `ProductLocator`/SYN-012 修订授权

| 项 | 内容 |
|---|---|
| 关联 | CQ-07（P0）；`EC-DSB-05`；签署块唯一位置：`WPA_PRODUCT_IDENTITY_DECISIONS.md` §4 |
| 问题 | `fd25ab5` 对同一规范化 MPN 的不同 `document_id` 计数 `>1` 即整组剔除（`ambiguous_document`），SYN-012 断言两个不同 `document_id` 的详情都 404，且 Mock 把 `uid/pbk1` 也设为不同；IQ-01 方向为同 `(mpn_norm, brand_norm)` 多来源文档可关联同一产品身份——若真实上游对同一产品多份数据手册给出相同 `uid/pbk1`，现有逻辑会把正常商品全部误杀为 404。改规则等于修改已验收基线 `fd25ab5` 的安全测试预期，须 Owner 明确授权 |
| 建议（供裁定） | 确认 §4 情形 1～4 建议规则，并勾选批准在后续获批实施工单中修订 `ProductLocator` 与 SYN-012 预期：情形 1（同业务键多 `document_id`）按建议优先级选主文档（上游显式主文档/最新有效发布版本 → `document_version` 或 `updated_at` 最新）；**第三层“`document_id` 字典序兜底”只能提供确定性，不能证明文档最新、有效或最适合公开**，建议改为：无上游主文档标识、可靠版本语义或可信更新时间时，**不自动选定“主文档”**，保留多文档关联但暂不选定主文档，由上游补充权威排序规则，或经 Owner 明确接受相应展示风险后再决定；其余文档保留关联；情形 2（同 `mpn_norm`+`brand_norm` 不同业务键/`uid`）判真身份歧义，整组 fail-closed 不公开并高优告警；情形 3（同 MPN 不同 Brand）按 `OD-WPA-05` 分别定位；情形 4（跨表冲突空体 500）按上游 5xx 故障 fail-closed `50301`，绝不公开任一来源。与 `OD-DSB-ADMIN-03` 第 1、2 项方向一致 |
| 依据 | `WPA_PRODUCT_IDENTITY_DECISIONS.md` §4 直接冲突说明与情形 1～4 表；IQ-01；`OD-WPA-03` U2；`OD-DSB-ADMIN-03` 决策记录 |
| 影响范围 | CQ-07（P0）；`EC-DSB-05`；`W3`/`W4`；阶段 B、C；SYN-012 已验收测试预期（后续新分支实施工单）；缓存反向索引（`OD-WPA-12`） |
| 待确认事项 | `EC-DSB-05` 对同身份多 `document_id` 的 `uid/pbk1` 保证、`document_version` 语义、主文档标识/权威排序规则、跨表冲突是否正式设计；无权威排序时是否接受“暂不选定主文档”策略 |
| 关联门禁 | G-03；CQ-07（P0） |

### 1.4 `OD-WPA-08` 价格/库存权威来源与询价制策略

| 项 | 内容 |
|---|---|
| 关联 | CQ-08（P0）；`EC-DSB-07`、`EC-PM-01`；签署块唯一位置：`WPA_PRODUCT_IDENTITY_DECISIONS.md` §5 |
| 问题 | v4 与候选 v1 均无 `price`/`stock`/`inquiry_only` 等商业字段；上游没有价格与库存来源，站点现有 Mock 固定值（如 `qty=100`）不得沿用；须由 Owner 拍板商业模式与字段真源，否则触碰 `BL-08`（不得编造商业数据） |
| 建议（供裁定） | **Option B1 纯询价制**：真实产品统一 `inquiry_only=true`、不输出 `price`、库存不伪造（不输出数字或伪造 `in_stock`），引导 `POST /api/v1/inquiries`；前端价格/库存筛选与排序保持下线（与 `OD-WPA-04` 已签第 4 项一致）。展示字段真源按 `WPA_PRODUCT_DATA_AUTHORITY_MATRIX.md` §3 最终选定列由 Owner 确认；真实数据 `synthetic` 恒 `false`、`data_source` 明确标识真实来源。B2（接本地/ERP）需 ERP/DB 集成接口文档与授权，当前不具备；B3（要求 Ds Bit 扩展）排期不可控，需 `EC-DSB-07` 明确 |
| 依据 | `WPA_PRODUCT_IDENTITY_DECISIONS.md` §5 逐字段现状表；`OD-WPA-04` 已签（下线 Package/Stock/Price 筛选与排序）；`OD-WPA-02` Mode R（无本地库，B2 不匹配）；`BL-08` |
| 影响范围 | CQ-08（P0）；`EC-DSB-07`、`EC-PM-01`（参数子项条件）；`W2`/`W8`；阶段 B、C；前端价格/库存区块与询价入口；`CQ-17` 已移出 P0 |
| 待确认事项 | `EC-DSB-07` 上游可提供字段清单/Schema/类型与空值约束、明确无哪些商业字段；`description`/SEO `slug` 等无来源字段的允许为空规则；若首期展示 `technical` 参数则需 `EC-PM-01` 参数命名/单位/种子；字段映射表 Owner 选定列 |
| 关联门禁 | G-03；CQ-08（P0） |

### 1.5 `OD-WPA-09` 真实发布公开策略与最小 Scope 原则

| 项 | 内容 |
|---|---|
| 关联 | CQ-10（P0），关联 CQ-09（P0）、CQ-18（P0）；`EC-DSB-07`、`EC-DSB-10`、`EC-OPS-04`；签署块唯一位置：`WPA_PRODUCT_IDENTITY_DECISIONS.md` §6 |
| 问题 | `SyntheticPublicationPolicy` 只放行 `synthetic===true` 双重为真，不实现真实产品发布策略；伪造 `synthetic=true` 违反真实数据语义与 `BL-06`；候选存在 `VisibleState`/`release_state`/`gates` 三套发布命名空间未收敛；候选 `40302 PRODUCT_NOT_RELEASED` 可能泄露存在性；`/status` 需 `product.publish.read` 管理向 scope |
| 建议（供裁定） | **Option P1**：白名单发布态 + 身份准入 + 非撤回三重门，站点侧纵深二次过滤（不信任上游单方过滤）；唯一公开上游发布态取值待 `EC-DSB-07` 收敛后填（不预填）；若最终采用候选单枚举 `IdentityState`，建议仅 `CONFIRMED` 公开（`PENDING_BRAND`/`PENDING_CONFLICT`/`INVALID` 不公开），与 `OD-DSB-ADMIN-03` 第 3、5 项方向一致；最小 Scope 原则：仅授公开读取必需 scope（`product.read` 等），不授 `product.publish.read`/未使用 `product.version.read`/`evidence.read`（除非 Owner 明确确认前台展示证据链必需），精确字符串以 `EC-DSB-10` 为准并经 Owner/安全批准；`Full Scope Allowed=false`，Token 请求显式带 `scope`；真实模式 `synthetic` 恒 `false`。P2（仅依赖上游默认只返公开数据）不建议 |
| 依据 | `WPA_PRODUCT_IDENTITY_DECISIONS.md` §6 背景与备选；`BL-05`/`BL-06`/`BL-10`；`OD-WPA-03` U2；`OD-DSB-ADMIN-03` 第 3、5 项；已签 Q3a/Q10d 认证边界 |
| 影响范围 | CQ-09、CQ-10、CQ-18（均 P0）；`EC-DSB-07`、`EC-DSB-10`、`EC-OPS-04`；`W4`/`W5`/`W7`；阶段 B、C、D |
| 待确认事项 | `EC-DSB-07` 发布/可见状态唯一权威字段与命名空间收敛、无 `lifecycle_status` 时判定可公开的依据字段、身份状态模型与枚举全集；`EC-DSB-10` RS 实际校验 scope 全集与端点映射；`EC-OPS-04` Realm Client Scope 与 audience mapper 配置；单枚举准入值（若适用，签署块留空） |
| 关联门禁 | G-03；CQ-09/CQ-10/CQ-18（P0） |

### 1.6 `OD-WPA-10` 上游状态码到站点对外映射与防枚举

| 项 | 内容 |
|---|---|
| 关联 | CQ-11（P0），关联 CQ-14（P1）；`EC-DSB-08`、`EC-DSB-02`、`EC-DSB-09`；签署块唯一位置：`WPA_SECURITY_AND_ERROR_CONTRACT.md` §4 |
| 问题 | `ProviderErrorMapper` 把一切 `ProviderException` 统一映射 503 `50301`；v4 403(b)（无 `WWW-Authenticate`）表示资源不存在/不可见，映射 503 会让正常查不到的型号显示服务不可用（伤害 SEO/UX），映射 404 是否违背上游防枚举初衷需 Owner/Reviewer 书面确认；403(a)（scope 配错，属我方配置事故）绝不能映射 404 掩盖故障（`BL-07`） |
| 建议（供裁定） | **Option E1**（区分“不存在 404”与“故障/配置事故 503”，403(a) 强制 503 + 专属高优告警），逐项确认：① v4 403(b) → 对外 404/`40401`；② 候选 40302（未发布）/410（撤回）→ 对外统一 404/`40401`（对外防枚举；若 Owner 要公开区分撤回可选 410）；③ 上游 429 → 503/`50301`（若选 429+`Retry-After` 需同步更新站点 OpenAPI）；④ 403(a)、401 重试后仍失败、空体 500/5xx、超时 → 503/`50301`，绝不回退 Mock，403(a) 绝不映射 404。E2（沿用统一 503）不建议 |
| 依据 | `WPA_SECURITY_AND_ERROR_CONTRACT.md` §2.1 v4 精确契约、§2.2 候选错误码、§3 安全状态机；`BL-02`/`BL-07`/`BL-09`；站点现有 `40401`/`50301` 语义与 `ProviderErrorMapper` 现状 |
| 影响范围 | CQ-11（P0）；关联 CQ-14（P1，429 对外码）；`EC-DSB-08`、`EC-DSB-02`、`EC-DSB-09`；`W5`/`W7`；阶段 B、D、E |
| 待确认事项 | `EC-DSB-08` 最终上游错误体系（v4 挑战头 vs 候选整型包）、精确 `WWW-Authenticate` 头值与错误 body schema；若选候选整型包需 `EC-DSB-02`；429 对外码选择；撤回对外是否区分 410 |
| 关联门禁 | G-03；CQ-11（P0） |

### 1.7 `OD-WPA-11` 依赖故障（含空体 500）与重试/熔断策略

| 项 | 内容 |
|---|---|
| 关联 | CQ-12（P1，联调 T2/T4 前必闭合），关联 CQ-14（P1）；`EC-DSB-09`、`EC-OPS-02`；签署块唯一位置：`WPA_SECURITY_AND_ERROR_CONTRACT.md` §5 |
| 问题 | Q10d 未确认 JWKS/验签依赖故障的对外状态与 body；v4 冻结文本不含 500 空体；A-code 实测 JWKS 缓存冷却期、DB 不可用、同 `document_id` 跨表冲突、成功审计写入失败均返回 HTTP 500 空体；Client 必须对空体/非 JSON 安全容错、5xx 绝不刷 Token，并把重试与熔断约束在总预算内（`BL-09`） |
| 建议（供裁定） | ① 上游故障契约方向：建议 Ds Bit 统一为 503 + 契约错误包（含 `correlation_id`，可选 `Retry-After`），过渡期 Client 兼容 500 空体（需 `EC-DSB-09` 书面确认）；② 参数建议值（供 Owner 在签署块填）：总业务预算 ≤5000ms（含 Token 获取开销分配），幂等 GET 最多 1 次额外重试且任何重试前检查剩余预算 ≥ 单次最小超时阈值（如 500ms），连续失败 5 次熔断打开 10～30s（建议 15s），熔断期间 fail-closed `50301`、不返回 Mock/旧缓存（除非 `OD-WPA-02`/`12` 明确允许）；与单飞等待者 5000ms 窗口匹配或同步调整 |
| 依据 | `WPA_SECURITY_AND_ERROR_CONTRACT.md` §5 双层收敛；`BL-09`；`OD-WPA-02` Mode R 无 DB；`WPA_CACHE_AND_REVOCATION_REQUIREMENTS.md` §3.4 单飞与预算配比；WO-03 RK-06 串行重试放大 |
| 影响范围 | CQ-12（P1）；关联 CQ-14（P1）；`EC-DSB-09`、`EC-OPS-02`；`W6`/`W7`；阶段 C、D、E |
| 待确认事项 | `EC-DSB-09` 依赖故障响应格式、`Retry-After` 与限流实现现状；总预算分解、重试次数、熔断阈值与窗口具体数值（签署块留空）；单飞等待者窗口匹配规则 |
| 关联门禁 | P1（不直接计入 P0 分母）；建议阶段 B 前签署、WP-C 编码前闭合 |

### 1.8 `OD-WPA-12` 产品撤回传播 SLA 目标与缓存失效模式

| 项 | 内容 |
|---|---|
| 关联 | CQ-15（P0）；`EC-DSB-12`、`EC-OPS-02`；签署块唯一位置：`WPA_CACHE_AND_REVOCATION_REQUIREMENTS.md` §4 |
| 问题 | `fd25ab5` 缓存为单机 Yii2 FileCache、TTL 60s、`flock` 单机有效、缓存 key 无 env/provider/契约版本/Normalizer 版本前缀、`invalidateDocument` 生产调用为 0；上游撤回机制与索引新鲜度未确认（`EC-DSB-12`）；撤回 SLA 不能小于上游实际撤递延迟（登记册 §5 第 6 条）；Token 自然过期 ≠ 产品撤回（概念区分红线） |
| 建议（供裁定） | 先发 `EC-DSB-12` 再定具体 SLA 数值；若 Owner 希望先签方向，建议签 **S-B（≤30s 事件/短轮询平衡档）** 作为目标并注明以 `EC-DSB-12` 回复作一致性复核，若上游仅支持索引型延迟则退回 **S-C（≤60s，需书面风险接受）**；S-A（≤5s）仅在 `EC-DSB-12` 确认上游查询实时反映撤回且能承载详情不缓存 QPS 时可选。其余项：撤回通道优先级以 `EC-DSB-12` 确认实际支持为准（webhook → 轮询撤回流 → 短 TTL + 实时回源兜底）；是否批准后续引入受控后台轮询 worker（本工单不部署）；上游故障无法确认发布态时建议 fail-closed `50301`；sitemap/前端 SSR·ISR 是否纳入同一 SLA（需技术确认）；残余窗口风险接受说明。缓存 key 强制命名空间隔离与反向索引/epoch 逻辑失效见缓存文档 §3 |
| 依据 | `WPA_CACHE_AND_REVOCATION_REQUIREMENTS.md` §1 事实、§2 链路、§3 要求；`BL-05`；`OD-WPA-02` Mode R（无 worker，轮询需新增部署并另行授权）；`OD-WPA-04` 列表源头过滤；登记册 §5 第 6 条组合约束 |
| 影响范围 | CQ-15（P0）；`EC-DSB-12`、`EC-OPS-02`；`W5`/`W6`/`W7`；阶段 B、D、E；缓存实现与 T4 撤回实测 |
| 待确认事项 | `EC-DSB-12` 上游撤回机制/事件键/查询过滤实时性/可承诺 SLA；`EC-OPS-02` 限流配额（轮询频率约束）；sitemap/SSR 现状技术确认；SLA 数值与残余窗口说明 |
| 关联门禁 | G-03（撤回/缓存契约）；CQ-15（P0） |

### 1.9 `OD-WPA-13` 本地 Keycloak 开发参数偏差处置

| 项 | 内容 |
|---|---|
| 关联 | CQ-20（P0，本地偏差子项）；`EC-OPS-05`、`EC-DSB-03`、`EC-OPS-01`；签署块唯一位置：`WPA_SECURITY_AND_ERROR_CONTRACT.md` §7 |
| 问题 | R2 签署表为本地 `http://localhost:8080/realms/dsbit-business-api`、TTL 300s；实际本地 Keycloak 为 `http://127.0.0.1:8081/realms/dsbit-business-api`（8080 被 phpstudy 占用）、TTL 270s、本地部署文档写 `skew=30s`（RS 代码实际 `0.0`）、本地测试 Client 与正式 Client 配置不同、I-1 域名 `auth-dev.dsbit.0668xgwl.com` 被误称已决 dev Issuer。`iss` 必须逐字匹配（Q10d） |
| 建议（供裁定） | **Option L1**（批准本地登记偏差）：本地开发专用 Issuer 为 `http://127.0.0.1:8081/realms/dsbit-business-api`；TTL 270s 偏差允许、Client 按响应 `expires_in` 自适应；要求后续更正本地文档 `skew=30s` 与 I-1 已决误称；三方逐字一致（Client issuer、Keycloak `--hostname`、RS `ICPDF_PRODUCT_READ_ISSUER`）；NTP 时钟同步与偏差监控（>1s 预警、>5s 严重告警）纳入 WP-B 前置检查。L2（调回 8080 + 300s）需环境变更另行授权且需先解决 8080 占用，不建议。与 `OD-DSB-ADMIN-01` 认证选 B（OIDC）方向一致；本地偏差不覆盖线上 Q10c（仍须 `EC-OPS-05`） |
| 依据 | `WPA_SECURITY_AND_ERROR_CONTRACT.md` §7 偏差对照表；Q10d `iss` 逐字/skew=0；Q2a TTL 300s；Q3a `client_secret_basic`；`BL-10` |
| 影响范围 | CQ-20（P0，本地偏差子项）；`EC-OPS-05`、`EC-DSB-03`、`EC-OPS-01`；`W1`；阶段 B、C |
| 待确认事项 | `EC-OPS-05` 线上 IQ-10/IQ-22（RQ-01～09，当前 `OD-DSB-ADMIN-04` 暂不授权外发）；`EC-DSB-03`/`EC-OPS-01` 本地 URL/拓扑；本地 Keycloak `abae218` 的 Reviewer 复测与 Owner 验收（WP-B 门禁） |
| 关联门禁 | G-03；CQ-20（P0；该 CQ 仍需 `EC-OPS-05`/`EC-DSB-03`/`EC-OPS-01` 的 E） |

### 1.10 `OD-WPA-14` 凭证保管/轮换维护窗口与生产回滚禁 Mock 原则

| 项 | 内容 |
|---|---|
| 关联 | WO-03 `O-9`；IQ-11 剩余子项；`EC-OPS-04`、`EC-DSB-10`；签署块唯一位置：`WPA_SECURITY_AND_ERROR_CONTRACT.md` §8 |
| 问题 | Keycloak 标准 Secret 轮换后旧 Secret 立即 `401 invalid_client`、新 Secret `200`，无旧 Secret 双活并存窗口（本地 KC-09 实测）；多实例用旧 Secret 换 Token 会集体 `invalid_client`，处理不当触发重试风暴并可能被暴力破解防护锁死 Client；生产回滚禁 Mock 红线需 Owner 确认 |
| 建议（供裁定） | ① 生产 Secret 存储介质：建议受控 Secret 管理服务（Vault/云 Secret Manager）或受控 CI/CD 环境变量注入（由 Owner 勾选），禁止硬编码 `config/api.php` 明文；非生产本地 Secret 继续仅限受保护本地文件（不读取、不入文档、不共享）；② 批准无并存窗口假设下的轮换安全原则：业务低峰维护窗口、先更新安全存储引用→原子重启/热加载→验证新 Token 获取成功→确认旧 Token 自然过期 ≤300s；`invalid_client` 立即暂停自动重试并告警；轮换失败回滚步骤明确；具体 Runbook 在 WP-B/WP-F 编写并实测；③ 确认非生产凭证三限制；④ 确认生产回滚红线：只允许回滚代码版本或切至维护/服务不可用状态，严禁回切 Mock 数据展示。与 `OD-DSB-ADMIN-04` 第 2、3 项方向一致 |
| 依据 | `WPA_SECURITY_AND_ERROR_CONTRACT.md` §8 关键实证约束与决策原则；IQ-11/IQ-21；`BL-02`/`BL-03`；`OD-WPA-02` Mode R |
| 影响范围 | CQ-18 最小 Scope 相关 / IQ-11 剩余；`EC-OPS-04`；`W1`/`W6`/`W7`；阶段 B、E、F |
| 待确认事项 | `EC-OPS-04` Realm Client Scope 计划与 Secret 轮换 Runbook；`EC-DSB-10` Scope 全集；生产 Secret 介质具体选型与默认轮换维护窗口（签署块留空）；是否需 T3-07 实测 Keycloak 多 Secret/双活 |
| 关联门禁 | 非 P0 计数（安全原则/治理）；影响 G-03 安全边界与阶段 F 回滚；建议阶段 B 前签署 |

### 1.11 `OD-WPA-15` IQ 治理签署闭环与决策效力顺序

| 项 | 内容 |
|---|---|
| 关联 | CQ-22（P1），关联 CQ-02（条件 P0）；`EC-DSB-02`；签署块唯一位置：`WPA_UPSTREAM_CONTRACT_DECISION.md` §6 |
| 问题 | `DECISION_REGISTER.md` v1.3 规定“全部 7 行填写并签署前 Phase 0 未完成，契约不得冻结”，IQ-05/09/15 裁定栏空（`OPEN`）；§2.4 IQ-01/02/13/21 “待签署”、Reviewer 验收 `PENDING`；`INTEGRATION_OPEN_QUESTIONS.md` v1.4 写部分 `REGISTERED`；两文件口径不一。`OD-WPA-03` 已选 Option U2（依赖候选 v1），故 CQ-02 条件已触发 |
| 建议（供裁定） | **Option G3 混合**（推荐）：对安全/认证已 `SIGNED` 的决策（Q3a/Q2a/Q10d 等）由 Owner 书面确认效力；对 Phase 0 契约冻结相关的 IQ-05/09/15 严格走 G1（补齐签署与独立 Reviewer 验收），并附/确认“实施依据决策文件效力顺序清单”。G2（仅 Owner 书面效力清单）最快但不能跳过 Phase 0 阻断，若候选 v1 仍被引用则 CQ-02 仍无法闭合；G1 最严谨但依赖 Reviewer 与签署人排期 |
| 依据 | `WPA_UPSTREAM_CONTRACT_DECISION.md` §6 双文件口径差异；`OD-WPA-03` U2；CQ-22（P1）/CQ-02（条件 P0）；`BL-11` |
| 影响范围 | CQ-22（P1）；CQ-02（条件 P0）；`EC-DSB-02`；`W7`/`W3`；阶段 B |
| 待确认事项 | 若选 G2/G3 需附或确认效力顺序清单文件名/哈希；授权文档维护人更新登记册或出具版本一致性书面说明；Reviewer 补验记录；`EC-DSB-02` 的 Phase 0 冻结证明 |
| 关联门禁 | G-03（契约冻结治理前提）；CQ-22（P1）、CQ-02（条件 P0） |

---

## 2. WP-A 剩余 P0 阻断项复核（逐项可验证关闭条件）

> 口径引用 `WPA_IMPLEMENTATION_ENTRY_ASSESSMENT.md` §2：`CloseRule` 为合取（`O ∧ E`），`PARTIAL` 一律计入未满足；P0 分母 15（`CQ-17` 已按 `OD-WPA-04` 移出，原 16 → 15），`CQ-02` 为条件 P0 单列；`CQ-21` 已记 `MET_O_ONLY`（证据 `OD-WPA-01`/`02` 签署块，待 Reviewer 核验），`CQ-17` 记 `MOVED_OUT_OF_P0_BY_SCOPE`（不计入 `MET` 分子）。

### 2.1 逐项关闭条件、责任方与证据要求

| CQ | 现状 | 可验证关闭条件（`CloseRule` 要点） | 责任方 | 证据要求 | 依赖 |
|---|---|---|---|---|---|
| CQ-01 | `UNMET`（`PARTIAL`：`OD-WPA-03` 已签 U2） | `O`（`OD-WPA-03` 路线与端点清单，与 `OD-WPA-01/02/04` 自洽）∧ `E`（`EC-DSB-01` 逐端点确认能力/参数/响应范围/版本依据/交付计划；引用候选另满足 CQ-02） | Owner（O 已具备）/ Ds Bit | `OD-WPA-03` 签署块（已有）+ `EC-DSB-01` 书面回复：逐 `METHOD /path`、版本、契约文档 SHA-256/链接、里程碑日期 | `OD-WPA-03/04`（已签）；`EC-DSB-01`；CQ-02 |
| CQ-02（条件 P0） | `UNMET`（条件已触发） | `O`（Owner 完成 IQ-05/09/15 有效裁定并在 `OD-WPA-03`/`15` 确认适用所选契约）∧ `E`（`EC-DSB-02` 授权维护方完成 Phase 0 登记、出具正式冻结契约文件与 SHA-256、附复核状态说明） | Owner / Ds Bit / 授权文档维护人 + Reviewer | `OD-WPA-15` 签署块 + 更新签署后的 `DECISION_REGISTER` 或冻结决定（含 commit/哈希）+ 冻结版 OpenAPI 与契约 Markdown SHA-256 + Reviewer 复核记录 | `OD-WPA-15`；`EC-DSB-02`；`OD-WPA-03` |
| CQ-03 | `UNMET` | `O`（Owner 确认本阶段目标环境清单与站点侧 Base URL 配置边界）∧ `E`（`EC-DSB-03` 完整 Base URL/前缀/精确路径 ∧ `EC-OPS-01` 网络路由/反代透传/`Authorization` 头不剥离） | Owner / Ds Bit / 运维+安全 | 环境清单裁定 + `EC-DSB-03` URL 映射矩阵 + `EC-OPS-01` 网络与反代确认 | `EC-DSB-03`（建议授权）；`EC-OPS-01`（**暂不授权，须先裁剪后报批**，见 §3.5） |
| CQ-04 | `UNMET` | `O`（Owner 确认非生产部署位置/网关反代安全边界/排期，涉本地偏差联动 `OD-WPA-13`）∧ `E`（`EC-DSB-04` 确认权威分支与精确 commit SHA、推送远端及合并 main 计划、部署拓扑、完成日期） | Owner / Ds Bit / 运维 | `EC-DSB-04` 回复（commit SHA、合并计划、部署与反代拓扑） | `EC-DSB-04`（**暂不授权，逐项申请**）；实例部署属 WP-B 门禁 |
| CQ-05 | `UNMET` | `O`（`OD-WPA-05` 选定定位键与 URL 方案，与 IQ-01 一致）∧ `E`（`EC-DSB-05` 确认四键生成/编码/映射、唯一性边界、同 MPN 多 Brand 键表现） | Owner / Ds Bit | `OD-WPA-05` 签署块 + `EC-DSB-05` 回复（键编码规范+版本+SHA-256） | `OD-WPA-05`；`EC-DSB-05` |
| CQ-06 | `UNMET` | `O`（`OD-WPA-06` 确认统一复用上游版本化规则、禁止各自清洗、`normalizer_version` 绑定）∧ `E`（`EC-DSB-06` 精确版本化 `MpnNormalizer` 规范/代码版本 + 边界测试向量与预期输出） | Owner / Ds Bit | `OD-WPA-06` 签署块 + `EC-DSB-06` 规范文档与测试向量（版本+SHA-256） | `OD-WPA-06`；`EC-DSB-06` |
| CQ-07 | `UNMET` | `O`（`OD-WPA-07` 签署多文档规则并授权后续实施工单修订 `ProductLocator` 与 SYN-012 预期；主文档选择须含“无权威排序时不自动选定”的限制）∧ `E`（`EC-DSB-05` 确认同身份多 `document_id`、`document_version` 语义、唯一性保证、跨表歧义错误行为） | Owner / Ds Bit | `OD-WPA-07` 签署块（含修订授权勾选）+ `EC-DSB-05` 回复 | `OD-WPA-07`；`EC-DSB-05` |
| CQ-08 | `UNMET` | `O`（`OD-WPA-08` 商业模式、字段来源原则、空值降级、字段映射表）∧ `E`（`EC-DSB-07` 字段清单/Schema/类型与空值约束、明确无哪些商业字段；涉 PM 参数另加 `EC-PM-01`） | Owner / Ds Bit（PM 条件） | `OD-WPA-08` 签署块 + 字段矩阵选定列 + `EC-DSB-07` 回复（+ 如展示 `technical` 参数则 `EC-PM-01` 种子） | `OD-WPA-08`；`EC-DSB-07`；`EC-PM-01`（条件） |
| CQ-09 | `UNMET`（保守计入 P0） | `O`（身份状态到公开准入映射：§5 模型映射表 + `OD-WPA-09` 联动）∧ `E`（`EC-DSB-07` 确认上游实际身份状态模型、枚举全集及与 `uid/pbk1` 不变量） | Owner / Ds Bit | `OD-WPA-09` 签署块（含单枚举准入值或纯 v4 声明）+ `EC-DSB-07` 回复 | `OD-WPA-09`；`EC-DSB-07` |
| CQ-10 | `UNMET` | `O`（`OD-WPA-09` 真实发布公开闸门与 fail-closed 策略）∧ `E`（`EC-DSB-07` 确认发布/可见状态字段语义、`VisibleState` 与 `release_state` 收敛、无 `lifecycle_status` 时可公开判定依据字段） | Owner / Ds Bit | `OD-WPA-09` 签署块（唯一公开上游发布态取值）+ `EC-DSB-07` 回复 | `OD-WPA-09`；`EC-DSB-07` |
| CQ-11 | `UNMET` | `O`（`OD-WPA-10` 状态/错误码对外映射表与防枚举策略）∧ `E`（`EC-DSB-08` 确认最终错误体系、精确 `WWW-Authenticate` 头值与错误 body schema） | Owner / Ds Bit | `OD-WPA-10` 签署块（逐项 1～4 勾选）+ `EC-DSB-08` 回复（挑战头/状态码矩阵） | `OD-WPA-10`；`EC-DSB-08` |
| CQ-13 | `UNMET`（`PARTIAL`：`OD-WPA-04` 已签） | `O`（`OD-WPA-04` 逐项确认保留功能与参数语义——已签）∧ `E`（`EC-DSB-01` 对每项保留功能提供真实接口/参数名/取值范围/游标格式/分页上限依据；IQ-20 loose 语义因 exact only 不触发） | Owner（已具备）/ Ds Bit | `OD-WPA-04` 签署块（已有）+ `EC-DSB-01` 回复（搜索参数、游标、limit、`items` 字段） | `OD-WPA-04`（已签）；`EC-DSB-01`；`EC-PM-02` 口径见 §3.4 |
| CQ-15 | `UNMET` | `O`（`OD-WPA-12` 最大撤回下线窗口 SLA、缓存 TTL/主动失效模式、残余窗口风险接受）∧ `E`（`EC-DSB-12` 确认上游撤回机制/索引延迟/可承诺时效，且上游时效+链路开销 ≤ 站点 SLA 或有满足 SLA 的直达机制） | Owner / Ds Bit | `OD-WPA-12` 签署块 + `EC-DSB-12` 回复（机制/延迟/SLA）+ 组合约束核对记录 | `OD-WPA-12`；`EC-DSB-12` |
| CQ-18 | `UNMET` | `O`（`OD-WPA-09` 最小权限原则、最小 scope 集合、Token 显式带 scope）∧ `E`（`EC-DSB-10` RS 实际校验 scope 字符串全集与端点映射 ∧ `EC-OPS-04` Realm Client Scope 与 audience mapper 方案保证 `aud` 符合 `dsbit-business-api`） | Owner / Ds Bit / Keycloak 运维+安全 | `OD-WPA-09` 签署块 + `EC-DSB-10` 回复 + `EC-OPS-04` 回复（Scope 表/配置方案） | `OD-WPA-09`；`EC-DSB-10`；`EC-OPS-04` |
| CQ-20 | `UNMET` | `O`（`OD-WPA-13` 裁定本地偏差并明确本阶段非生产目标环境范围）∧ `E`（**无论何种环境**：`EC-DSB-03`/`EC-OPS-01` 确认该环境 issuer、JWKS URL、Token URL 拓扑一致；**仅当使用 Q10c 域名/公网/共享拓扑**：另需 `EC-OPS-05` 对 IQ-10/22 及 DNS/TLS/网络前置书面确认） | Owner / 运维+安全 / Ds Bit | `OD-WPA-13` 签署块 + `EC-DSB-03`/`EC-OPS-01` 回复 +（仅 Q10c/公网/共享拓扑）`EC-OPS-05` 回复 | `OD-WPA-13`；`EC-DSB-03`；`EC-OPS-01`（**暂不授权，须先裁剪后报批**）；`EC-OPS-05`（**条件性**：仅 Q10c/公网/共享拓扑；当前**暂不授权，须先裁剪后报批**） |

### 2.2 P0 可达性汇总（基于 §3 筛选结果）

**`CQ-03` / `CQ-04` / `CQ-20` 的外部确认依赖（按权威 `CloseRule` 区分必要与条件性）**：

| CQ | 必要外部确认 | 条件性外部确认 |
|---|---|---|
| CQ-03 | `EC-DSB-03` + `EC-OPS-01` | 无 |
| CQ-04 | `EC-DSB-04` | 无 |
| CQ-20 | `EC-DSB-03` + `EC-OPS-01` | 使用 Q10c/公网/共享拓扑时另需 `EC-OPS-05` |

**P0 可达性场景**：

| 场景 | 可闭合 P0 | 说明 |
|---|---|---|
| 9 份主 P0 + 1 份条件 P0（`EC-DSB-02`）获授权并收到实质回复 + 签署关闭对应 CQ 所需的最小 OD 集合（`OD-WPA-05`～`10`、`12`、`15`） | **12/15**（`CQ-01`、`05`、`06`、`07`、`08`、`09`、`10`、`11`、`13`、`15`、`18` + 已闭合的 `CQ-21`） | `CQ-03`/`CQ-04`/`CQ-20` 因 `EC-OPS-01`/`EC-DSB-04` 未发仍 `UNMET`（`CQ-20` 即使选本地隔离回环仍缺 `EC-OPS-01`）；条件 P0 `CQ-02` 可随 `OD-WPA-15` + `EC-DSB-02` 闭合（单列，不计入 15 分母）。**12/15 不要求机械签完全部 11 项 OD**：`OD-WPA-11` 属 P1，`OD-WPA-13` 对应被排除的 `CQ-20`，`OD-WPA-14` 不在上述 P0 关闭条件内；全部 11 项 OD 作为完整规划与后续 `G-03`/`G-06` 准备目标，与 P0 计数分开说明 |
| 在上一场景基础上，后续恢复 `EC-DSB-04` 与 `EC-OPS-01`（裁剪后）授权并获回复；若 `OD-WPA-13` 选 Q10c/公网/共享拓扑，另需 `EC-OPS-05`（裁剪后） | 具备 **15/15** 可能（仍需逐项 `E` 充分性审查与 Reviewer 复核） | `EC-OPS-05` 是否必要取决于环境范围，不能推导为“无论选什么环境都必须同时恢复三份”；`G-07` 仍须经 WP-A 自身准入流程与 Reviewer 复核，不由本材料改变 |
| 维持 `EC-DSB-04`/`EC-OPS-01`/`EC-OPS-05` 暂缓 | 上限 **12/15** | 当前情形下成立；`G-07` 无法通过 WP-A 自身流程转绿；`G-03` 亦缺 `EC-DSB-04` 基线确认 |

---

## 3. `EC-*` 外发筛选与逐份审批

### 3.1 筛选口径

1. 只保留**直接决定 P0 `CQ` 关闭或 OD 签署所需外部事实**的 `EC-*`；`P1`/`P2` 项不占首轮（可在 T2/T4、TokenProvider 编码前、后台阶段 B 再发）。
2. 已被 `OD-WPA-04` 裁剪移出 P0 的 `CQ-17` 相关项（`EC-DSB-13`）与 `OD-WPA-04` 已排除的模糊搜索语义（`EC-PM-02`）不申请。
3. 已被 `OD-DSB-ADMIN-04` 第 4 项明确暂不授权外发的 3 份（`EC-DSB-04`、`EC-OPS-01`、`EC-OPS-05`）**不自动恢复**，按该决策“后续如有必要逐项申请”的口径逐项提请 Owner 决定；其中 `EC-OPS-05` 仅在 `OD-WPA-13` 选 Q10c/公网/共享拓扑时才必要，`EC-OPS-01`/`EC-OPS-05` 的外发须先按 §3.5 完成最小化裁剪、接收方与脱敏限定。
4. 外发纪律：未经 Owner 明确授权前一律不外发，21 份状态保持 `PREPARED_NOT_SENT`；授权后由 Owner 自行转发或由 Owner 明确指定执行方外发；外发后状态才可改 `SENT_PENDING_RESPONSE`（记录时间/渠道/接收人）；只有收到责任方真实书面回复并核对证据附件后才可标 `CONFIRMED`；回复归档需含回复人/职务/日期/文件版本与 SHA-256，并按 `WPA_IMPLEMENTATION_ENTRY_ASSESSMENT.md` §2.2 做 `E` 充分性审查（空泛回函不算）。

### 3.2 逐份筛选与审批表（21 份）

| EC | 主题（简） | 关联 CQ（级别） | 筛选结论 | 建议（供审批） | Owner 审批（待填） |
|---|---|---|---|---|---|
| `EC-DSB-01` | 接口范围、版本、搜索分页能力与交付计划 | CQ-01、CQ-13（P0） | 本轮必要 | 建议授权外发 | □授权 □暂缓 □不发 |
| `EC-DSB-02` | 候选 v1 Phase 0（IQ-09/05/15）与冻结证明 | CQ-02（条件 P0）、CQ-22（P1） | 本轮必要 | 建议授权外发 | □授权 □暂缓 □不发 |
| `EC-DSB-03` | 三环境 Base URL、前缀与网关映射 | CQ-03、CQ-20（P0） | 本轮必要 | 建议授权外发 | □授权 □暂缓 □不发 |
| `EC-DSB-04` | RS 权威 commit/分支合并基线与反代部署方案 | CQ-04（P0） | 必要，受既有暂不授权约束 | 逐项申请：建议 Owner 决定是否恢复授权（不发则 CQ-04 保持 `UNMET`）；如恢复，按 §3.5 同类口径限定接收方/最小范围/脱敏 | □授权 □维持暂缓 □不发 |
| `EC-DSB-05` | 四键关系/编码、多文档唯一性、跨表冲突 | CQ-05、CQ-07（P0） | 本轮必要 | 建议授权外发 | □授权 □暂缓 □不发 |
| `EC-DSB-06` | `MpnNormalizer` 规范、版本与测试向量 | CQ-06（P0） | 本轮必要 | 建议授权外发 | □授权 □暂缓 □不发 |
| `EC-DSB-07` | 响应 Schema、身份/发布枚举收敛、可提供字段 | CQ-08、CQ-09、CQ-10（P0） | 本轮必要 | 建议授权外发 | □授权 □暂缓 □不发 |
| `EC-DSB-08` | RS 防枚举状态码/挑战头与 `X-Request-Id` | CQ-11（P0）、CQ-16（P2） | 本轮必要 | 建议授权外发 | □授权 □暂缓 □不发 |
| `EC-DSB-09` | JWKS/DB/审计故障响应、`Retry-After` 与限流现状 | CQ-12、CQ-14（P1） | 非本轮必要 | 第二批（T2/T4 前） | □授权 □暂缓 □不发 |
| `EC-DSB-10` | RS 最终校验 Scope 全集与端点映射 | CQ-18（P0） | 本轮必要 | 建议授权外发 | □授权 □暂缓 □不发 |
| `EC-DSB-11` | Token Endpoint 直连 Keycloak OIDC 拓扑 | CQ-19（P1） | 非本轮必要 | 第二批（TokenProvider 编码前） | □授权 □暂缓 □不发 |
| `EC-DSB-12` | 撤回机制、查询新鲜度与 SLA | CQ-15（P0） | 本轮必要 | 建议授权外发 | □授权 □暂缓 □不发 |
| `EC-DSB-13` | 分类治理（IQ-03）与分类端点范围 | CQ-17（已移出 P0） | 不必要 | 暂不申请（后续阶段） | □授权 □暂缓 □不发 |
| `EC-DSB-14` | 具名对接人与响应窗口 | P1（联调前）；`FC-18`/`FC-20` | 建议随批 | 建议随 P0 批次一并发出（低成本，支撑其余 EC 时效） | □授权 □暂缓 □不发 |
| `EC-OPS-01` | 网络路径、出口放通与网关透传 | CQ-03、CQ-19、CQ-20（P0） | 必要（`CQ-03`/`CQ-20` 共同必要），受既有暂不授权约束，且须先最小化裁剪 | 逐项申请：先按 §3.5 裁剪并限定接收方/脱敏后再由 Owner 审批；裁剪前不建议批准外发；不发则 `CQ-03`/`CQ-20` 无法闭合 | □授权（裁剪后） □维持暂缓 □不发 |
| `EC-OPS-02` | 限流配额与 `Retry-After` | CQ-14（P1） | 非本轮必要 | 第二批（T4/上线前） | □授权 □暂缓 □不发 |
| `EC-OPS-03` | 非生产审计日志位置、保留期与联查 | CQ-16（P2）；`OD-DSB-ADMIN-01` 审计保留期 | 非本轮必要 | 第二批（后台阶段 B 或联调前） | □授权 □暂缓 □不发 |
| `EC-OPS-04` | Realm Client Scope 计划与 Secret 轮换 Runbook | CQ-18（P0） | 本轮必要 | 建议授权外发 | □授权 □暂缓 □不发 |
| `EC-OPS-05` | IQ-10/22 RQ-01～09 与 Q10c 前置 | CQ-20（P0，**仅 Q10c/公网/共享拓扑时**） | 条件性；受既有暂不授权约束，且须先最小化裁剪 | 若 `OD-WPA-13` 选本地隔离回环：本轮不发（公网 DNS/TLS 等子项按范围裁剪推迟）；若选 Q10c/公网/共享拓扑：先按 §3.5 删除 C-07 等无关项、仅保留关闭 `CQ-20` 所需内容并限定接收方/脱敏后再报批 | □仅公网/共享拓扑时授权（裁剪后） □维持暂缓 □不发 |
| `EC-PM-01` | PM 分类/参数种子、IQ-04/05 | 原 CQ-17（已移出 P0）；CQ-08 参数子项（条件） | 条件性 | 待 `OD-WPA-08` 决策后再定（若首期不展示 `technical` 参数则不发） | □授权 □暂缓 □不发 |
| `EC-PM-02` | IQ-20 MPN 模糊查找业务裁定 | CQ-13（登记册标 P0） | 本轮不必要 | 建议不发：`OD-WPA-04` 已选 MPN exact only，loose 语义不触发；后续恢复 loose 再发 | □授权 □暂缓 □不发 |

**计数**：本轮建议授权外发 **10 份**（**9 份主 P0**：`EC-DSB-01`、`03`、`05`、`06`、`07`、`08`、`10`、`12` + `EC-OPS-04`；**1 份条件 P0**：`EC-DSB-02`）；建议随批 **1 份**（`EC-DSB-14`）；逐项申请/待 Owner 决定 **3 份**（`EC-DSB-04` 逐项申请；`EC-OPS-01` 必要但须先裁剪后报批；`EC-OPS-05` 条件性、须先裁剪后报批）；第二批或暂不申请 **7 份**（`EC-DSB-09`、`11`、`13`、`EC-OPS-02`、`03`、`EC-PM-01`、`02`）。合计 21 份。

### 3.3 授权后的执行与归档（建议）

1. Owner 在 §3.2 勾选并给出授权措辞/发送渠道后，执行方按授权范围逐份外发或由 Owner 自行转发；未勾选/未授权项一律保持 `PREPARED_NOT_SENT`。
2. 外发后记录：发送时间、渠道、接收人、授权依据；状态改 `SENT_PENDING_RESPONSE`。
3. 回复到达后归档到审核仓库指定目录（不含 Secret/真实数据），记录回复人/职务/日期/附件 SHA-256，并按 `E` 充分性审查；结论不足的 CQ 保持 `UNMET` 并向 Owner 报告（工单 §7 停止条件第 3 条）。
4. 任何 WP-A 准入状态更新仍走 WP-A 自身权威流程与 Reviewer 复核；本材料不代替该流程。

### 3.4 口径待确认（披露）

`WPA_IMPLEMENTATION_ENTRY_ASSESSMENT.md` 表 A 的 CQ-13 `CloseRule` 仅在“涉 IQ-20 模糊匹配语义”时另加 `EC-PM-02`；`OD-WPA-04` 已签 MPN exact only，loose 语义不触发。但同文件表 B 仍将 `EC-PM-02` 列为“未发送”，`WPA_EXTERNAL_CONFIRMATION_REGISTER.md` 仍标注其主级别 P0。本材料据此建议本轮不发 `EC-PM-02`，以 `EC-DSB-01` 作为 CQ-13 的 `E` 依据。**Reviewer 对 `bd81545` 复核已确认该口径正确**（`EC-PM-02` 本轮不发送、`OD-WPA-04` exact-only 与 CQ-13 的关系、CQ-13 保留查询能力仍需 `EC-DSB-01` 均正确），并建议在后续 WP-A 权威登记册更新流程中同步澄清分类差异；本材料不擅自修改登记册。

### 3.5 `EC-OPS-01` / `EC-OPS-05` 外发信息最小化与脱敏要求（按 Reviewer P1-02）

1. **性质更正**：`EC-DSB-04`、`EC-OPS-01`、`EC-OPS-05` 均不涉及实际环境操作、不请求凭据、不传输业务数据，但这**不等于“无敏感信息”**。`EC-OPS-01` 询问 AS/API 域名、主机承载、内网或公网网络路径、防火墙/安全组/IP 白名单、Nginx 反代规则及认证响应头透传；`EC-OPS-05` 的 RQ-01～RQ-09 涉及环境拓扑、主机归属、网络连通、DNS/TLS、域名与白名单，并包含 C-01～C-08（其中 C-07 为 Morrishk 生产 MySQL 版本 5.7.44 的资料差异，与本轮产品 API 环境准入无直接关系）。上述内容属**敏感基础设施信息与安全配置元数据**。
2. **`EC-OPS-05` 裁剪**：删除与本轮 `CQ-20` 无关的 **C-07（Morrishk 生产 MySQL 版本确认）**；不无差别打包 RQ-01～RQ-09、C-01～C-08，只保留所选环境下关闭 `CQ-20` 真正需要的条目（若 `OD-WPA-13` 选本地隔离回环，公网 DNS/TLS 及 IQ-10/22 相关子项按范围裁剪推迟为 WP-B 后续待办）。
3. **`EC-OPS-01` 裁剪**：只问所选环境关闭 `CQ-03`/`CQ-20` 所需的最小集合（该环境入口 URL/路径、反代到内部应用路径的映射、`Authorization` 头透传与不剥离确认、出口放通所需域名），不扩展到与本阶段无关的内网拓扑细节。
4. **接收方与脱敏**：两份函件均须明确具名接收方（责任人/职务）、允许披露的信息范围（最小必要）、脱敏要求（不含 Secret/凭据/完整内网拓扑/个人数据）及回复归档位置与哈希；由 Owner 确认接收方与范围后再外发。
5. **审批建议**：在完成最小化裁剪、接收方与脱敏限定前，不建议 Owner 批准 `EC-OPS-01`/`EC-OPS-05` 外发。`EC-DSB-04` 后续如申请恢复，也建议按同一接收方/最小范围/脱敏口径处理。
6. **状态不变**：本节仅为裁剪与脱敏要求，不改变 21 份 `EC-*` 的 `PREPARED_NOT_SENT` 状态，不构成外发授权。

---

## 4. `G-03`、`G-05`、`G-06` 实际缺口与依赖关系

### 4.1 `G-03` 阶段 B 契约冻结

| 缺口 | 现状 | 依赖 / 责任方 | 补齐路径 |
|---|---|---|---|
| `OD-WPA-05`～`15`（11 项） | 全部已签（`OWNER_SIGNED`；连同 `01`～`04` 共 15/15 项） | Owner（已完成裁定） | §1 方案与建议留档；契约冻结核心为 `05`～`09`，错误/撤回为 `10`/`12`，治理前提为 `15`。**注意：OD 已签不代表契约已冻结——外部 `E` 仍未取得（相关 `EC-*` 全部 0 回复）** |
| `EC-DSB-01`/`02`/`05`/`06`/`07`（及 `08`/`10`/`12`） | 未发送、0 回复 | Owner 授权外发 → Ds Bit 回复 | §3 建议授权 10 份 P0 `EC-*`；回复须通过 `E` 充分性审查 |
| 候选 Business API v1 冻结 | `CANDIDATE_NOT_FROZEN`；IQ-05/09/15 `OPEN`；Phase 0 未完成 | Owner（`OD-WPA-15` 裁定）+ Ds Bit + Reviewer/授权文档维护人 | `EC-DSB-02` 冻结证明 + 正式契约文件 SHA-256；`OD-WPA-15` 治理裁定 |
| RS 权威 commit / 部署基线 | `96ec641` 未推远端；`origin/main` 无 RS 代码 | Ds Bit + 运维 | `EC-DSB-04`（当前暂不授权外发）；实例部署属 WP-B 门禁 |
| 数据模型 / 契约冻结 | D08 逻辑模型未冻结为阶段 B 契约；后台审计字段/保留期受 `OD-DSB-ADMIN-01` 决策内容与 `EC-OPS-03`/`04` 约束；单租户与身份唯一性口径受 `OD-DSB-ADMIN-02`/`03` 约束 | Owner + Ds Bit | 阶段 B 前由后续工单形成冻结稿并复核；本材料不启动 |

**判定**：`G-03` 仍 **未满足**。

### 4.2 `G-05` 实施基础（`R02` 口径：4 已有 / 8 待确认 / 10 缺失）

| 分组 | `FC` 项 | 现状 | 阻塞 / 影响 | 补齐路径与责任方 |
|---|---|---|---|---|
| 缺失 | `FC-04` 管理后台代码仓库 | 缺失 | 阻塞 `W1`～`W8` 实施落点 | Owner/Ds Bit 指定仓库地址、默认分支、目录约定、评审合并流程（`FC-Q-01`） |
| 缺失 | `FC-05`/`FC-06` 技术栈与前端实现 | 缺失 | 阻塞 `W1`～`W8` | `OD-DSB-ADMIN-04` 已选③暂缓，阶段 B 前再决策（`FC-Q-02`） |
| 缺失 | `FC-09`/`FC-10` 业务库与文档文件存储 | 缺失 | 阻塞 `W2`～`W8` | Owner/Ds Bit 运维指定产品/版本/归属/访问控制（`FC-Q-05`/`06`）；依赖 `OD-DSB-ADMIN-04` |
| 缺失 | `FC-13` 部署环境与运行归属 | 缺失 | 阻塞阶段 F | `OD-DSB-ADMIN-04` 第 2 项：阶段 B 前明确责任人（`FC-Q-09`） |
| 缺失 | `FC-15` 合成数据方案 | 缺失 | 阻塞阶段 D/E 验证 | Owner/Ds Bit 确定生成方式/存放位置（`FC-Q-11`） |
| 缺失 | `FC-16` CI/CD 与制品管理 | 缺失 | 影响 `W1`～`W8` 工程 | Owner/Ds Bit（`FC-Q-12`） |
| 缺失 | `FC-17` 监控告警与值班 | 缺失 | 阻塞阶段 F | Owner/Ds Bit 运维（`FC-Q-09`） |
| 缺失 | `FC-20` 团队与角色 | 缺失 | 阻塞阶段 C～F | Owner/Ds Bit 指定具名人员与投入；`EC-DSB-14`（`FC-Q-13`/`14`） |
| 待确认 | `FC-07` 非生产环境 | 待确认 | 阻塞阶段 C/D | `OD-DSB-ADMIN-04` 暂缓 + `EC-OPS-01`（暂不授权，须先裁剪后报批） |
| 待确认 | `FC-08` 认证提供方 | 待确认 | `W1`/`W6` | `OD-DSB-ADMIN-01` 已选 B（OIDC）；待身份服务可用性与运维责任确认（前提）+ `EC-OPS-04` |
| 待确认 | `FC-11` 审计与日志存储 | 待确认 | `W6` | `OD-DSB-ADMIN-01` 保留期待 `EC-OPS-03` |
| 待确认 | `FC-12` 凭据与轮换 | 待确认 | `W1`/`W6`/`W7` | `EC-OPS-04` + `OD-WPA-14` |
| 待确认 | `FC-14` 网络与入口反代 | 待确认 | `W7`/`W8` | `EC-OPS-01`（暂不授权，须先裁剪后报批）+ `EC-DSB-03` |
| 待确认 | `FC-18` Business API 契约与联调资源 | 待确认 | `W5`/`W7` | `EC-DSB-01`/`02`/`14` + `OD-WPA-15` |
| 待确认 | `FC-19` 业务规则输入 | 待确认 | `W2`～`W5` | `EC-DSB-05`/`06`/`07` + `OD-WPA-05`～`08` + `OD-DSB-ADMIN-03`（已有决策内容） |
| 待确认 | `FC-21` 安全合规前提 | 待确认 | `W1`/`W6`/`W7`；阶段 E/F | `EC-OPS-05`（条件性；当前暂不授权，须先裁剪后报批） |

**判定**：`G-05` 仍 **未满足**；已有 4 项（`FC-01`/`02`/`03`/`22`），待确认 8 项，缺失 10 项。缺口主要是 Owner/Ds Bit 的资源与选型决定，不能靠文档补齐。

### 4.3 `G-06` 实施工单

- **现状**：未起草、未批准；`R05` 仅为授权边界草案（不构成授权）。
- **必要内容**：批次（`C1`～`C4`，均受 `G-07` 约束）、工作包/任务范围（`W1`～`W8`、`T-Wx-yy`）、代码仓库与分支（`FC-04`）、非生产环境（`FC-07`）、合成数据（`FC-15`）、允许/禁止操作（`R05` §2.5）、验收与证据要求（`R05` §6）、有效期与暂停/撤销条件（`R05` §5）。
- **依赖**：`G-03`（契约冻结）∧ `G-05`（基础补齐）∧ `G-07`（WP-A 准入，外部约束不可豁免）∧ `G-08`（如需 `EC-*` 回复）；`G-04` 按 `R05` 口径可视为已满足（保留条件见 `OD-DSB-ADMIN-01`～`04` 决策记录 §2）。
- **建议**：在 `G-03`/`G-05` 实质推进前不起草 `G-06` 正文，避免在契约未冻结、仓库/技术栈未定时空转；本材料不启动阶段 B～F。

### 4.4 依赖关系

```text
Owner 决定
  ├─ 签 OD-WPA-05～15（§1）──────────────────────────────┐
  ├─ 授权外发 10 份（9 主 P0 + 1 条件 P0，§3）→ 回复 → E 充分性审查 ┤
  ├─ 逐项决定 EC-DSB-04 / EC-OPS-01（裁剪后）/ EC-OPS-05（仅公网/共享拓扑；裁剪后）┤→ CQ 关闭 → WP-A 自身准入复核
  │     └─ 维持暂缓 → CQ-03/04/20 仍 UNMET → P0 上限 12/15 ┘   （G-07 仅经 WP-A 流程改变）
  └─ 补齐 G-05 基础（FC-04/05/06/07/09/10/12/15/20 等）──┐
                                                          ├→ G-06 实施工单（Owner 批准，阶段 C 批次）
G-03（契约冻结）← OD-WPA-05～15 + EC 回复 + 候选冻结 ─────┘
G-04 已满足（OD-DSB-ADMIN-01～04 已决策）；G-07 仍 BLOCKED；G-08 仍 NOT_GRANTED
```

---

### 4.5 Priority-3 EC 内部闭环状态同步（2026-12-26 Owner 最新规则）

> **规则来源（Owner 2026-12-26 会话裁定）**：自 Owner 最新指令起，**所有 EC / issue 采用「内部 Review → Owner 确认 → PASS」闭环**：不要求发送外部确认函、不等待外部答复、不把发送或答复作为 issue 关闭的前置条件；仅确实影响功能、安全、授权或交付质量的问题保留为待解决事项，且该规则适用于后续同类 issue。本节同步**内部 issue 闭环结论与实现约束**；**WP-A 原始 packet、`CloseRule`（`O∧E`）、P0 统计、外发事实字段及实施授权边界均未修改**。本节针对这三份 Priority-3 EC 的内部闭环优先级高于上文 §0/§3/§4.4/§5 中旧有的“先外发报批、等回复后才能推进”表述。

#### 4.5.1 三项闭环结论（0 外发、0 外部答复，不虚报 `SENT` 或外部 `E`）

| Issue | 定稿文件（提交 `345b87c`） | 内部 Review | Owner 最终状态 | 闭环方式 | 正文字节数 / `BODY_SHA256` | `FILE_SHA256` | 外部发送/答复事实 |
|---|---|---|---|---:|---|---|---|
| `EC-DSB-06` | `reviewer_packets/20261226_WPA_EC_DISPATCH/batch1/EC-DSB-06.md` | `PASS` | **`PASS`** | 内部 Review → Owner 确认 | 1824 / `5ac3dda2f6e409bf4973d94b8d7cd28fcbb484af81238380097f89f8d2ba9c00` | `3c283fe1624d0606e9abc67654d223645dfad9af64b7f4da4a2b7105128014f7` | `PREPARED_NOT_SENT`（0 发送 / 0 回复） |
| `EC-DSB-05` | `reviewer_packets/20261226_WPA_EC_DISPATCH/batch1/EC-DSB-05.md` | `PASS` | **`PASS`** | 内部技术 Review → Owner 确认 | 2612 / `fd224c8a2c1db31ac54e9b5dc719c0fea513bb8e2d725974b90ebdf36f9fb76a` | `70c5bbfd925003db161e441c0df95c3c534fadf3f3abb3168bd133cfdfba3e4b` | `PREPARED_NOT_SENT`（0 发送 / 0 回复） |
| `EC-DSB-01` | `reviewer_packets/20261226_WPA_EC_DISPATCH/batch1/EC-DSB-01.md` | `PASS` | **`PASS`** | 内部技术 Review → Owner 确认 | 3248 / `782eeae34c5225434b199345102fbf7964e11f798c5f0894b448bed37be90792` | `684efcbbe42acf70edd0981f683e3c8e56894ea109e3bab579802ef59d563f22` | `PREPARED_NOT_SENT`（0 发送 / 0 回复） |

#### 4.5.2 保留的实现约束（进入后续实现任务与测试验收，不因 `PASS` 取消）

1. **业务键与身份键（`EC-DSB-05` 确认约束）**：`product_business_key` 只作为上游返回值的 **opaque string 原样透传**，站点**禁止本地生成、重算或自行推导**（集成测试可用合成 `pbk1_<64位hex>`，但不得把测试约定当作正式契约）；四键职责严格区分——`document_id`（来源文档处理标识）、`uid`（v4 响应字段，对应内部代理键 `product_uid`）、`pbk1`（v4 业务哈希字段）、`product_business_key`（候选 v1 业务键），**禁止把内部代理键 `uid` 当作跨系统业务键**；`uid`/`pbk1` 仅在 Brand 与 MPN 均 `CONFIRMED` 时非空，`pending` 记录不得当作已确认业务身份。
2. **定位、品牌候选数据来源与参数映射（`EC-DSB-01`/`05` 确认约束，含冲突 A 修正）**：详情定位按 `OD-WPA-05` D1 采用 `mpn + brand`；上游搜索传 `mpn`（**Raw MPN，客户端不预归一**）+ `mpn_match=exact` + 映射后的品牌字符串（前端 `brand` slug → 真实品牌字符串，**不盲传 slug**）；**MPN exact 查询必须携带有效 `brand`**（候选契约规定缺 `brand` 返回 `422 PRODUCT_IDENTITY_INCOMPLETE`）；**无品牌输入时不调用要求 `brand` 的 exact 搜索接口；只有具备可靠品牌候选数据来源时才展示真实品牌候选列表；没有候选数据来源时明确提示用户补充品牌，不得伪造候选列表；不得随机选择品牌**；未来上游正式支持跨品牌 exact 查询时再由 Provider 层接入；旧 `/models/{mpn}` 链接兼容的具体形态在 WP-C 实施工单确定。
3. **分页、字段裁剪与最小 Scope（`OD-WPA-04` + 候选 OpenAPI 核对）**：站点对外及请求上游的 `limit` 均限制在 `≤50`（候选上游 `1..200` 默认 `50`）；`cursor` 废除 `/^synth:\d+$/` 限制，按安全白名单不透明透传（限长、禁控制字符/CRLF），响应分页读取 `meta.next_cursor`/`meta.has_more`，**不依赖 `total`**；列表读取 **`data.items`**（非顶层 `items`）；首版不启用 `loose`/前缀模糊、多 Brand 过滤、分类（`taxonomy_id`/`category_id`）、package/stock/price 筛选与排序、自定义 sort 与 facets；**最小 scope 仅 `product.read`**（不申请 `product.publish.read`）。
4. **多文档与身份歧义处理（`OD-WPA-07` + `EC-DSB-05` 审查）**：同 `(mpn_norm, brand_norm)` 同业务键的多个 `document_id` **不再按现有 `ProductLocator` 的 `>1 document_id` 规则整组误杀为 404**（修订 `SYN-012`/`ProductLocator` 预期仅在后续获批实施工单中进行）；**无可靠主文档标记和排序依据时，不自动选定主文档，也不按 `document_id` 字典序兜底**（已核实 v4 DTO 无 `updated_at`、`document_version` 可空且表示无可靠版本依据），保留多文档关联；具备显式主文档标识或可靠权威排序依据时才按优先级选主并保留其余文档关联；同 `(mpn_norm, brand_norm)` 对应不同业务键/不同 `uid` 判为真身份歧义，搜索与详情均 fail-closed 不公开并告警。
5. **认证与错误映射（`BL-10` + `OD-WPA-10` E1 + `OD-WPA-11` 方向）**：认证直连 Keycloak OIDC 标准 token 端点、`client_secret_basic`、RS256 JWT、TTL 300s（**禁用候选旧 opaque Token / TTL 900s / skew 60s 描述**）；上游未发布/撤回/不存在（含候选 `403 40302`/`410 41001`/`404`）对外统一映射 **`404`/`40401`**（防枚举）；`403(a)`、401 重试后仍失败、空体 500/5xx、超时、上游 429 对外 **`503`/`50301`**（**`403(a)` 绝不映射 404 掩盖配置事故、500/5xx 绝不刷 Token、绝不回退 Mock**）；跨表冲突上游 500 按上游故障处理，不伪装成产品不存在也不公开冲突记录；上游错误解析采用 **HTTP 状态码优先 + 已知错误码白名单辅助 + 未知错误 fail-closed**（容忍 `IQ-09` 错误包络未冻结）；不透传上游 `WWW-Authenticate`、内部 `correlation_id`/异常堆栈等信息。
6. **MPN Normalizer（`EC-DSB-06` / `OD-WPA-06` N1）**：采用站点**单一版本化 `MpnNormalizer`** 并保留 `mpn_raw`；上游 `MPN-NORM-v1` 精确规则与标准测试向量未获外部交付，本地实现与缓存键须隔离/纳入 `normalizer_version` 版本命名空间，**不得宣称已通过上游官方测试向量 100% 一致性验证**。

#### 4.5.3 不随内部 `PASS` 解除的实质交付待办与门禁事实

- **上游候选端点零实现、契约未冻结**：本地代码库 `src/` 实测仅实现 v4 `GET /product/read/{document_id}` 一条业务路由；候选 `GET /products/search`、`GET /products/{product_business_key}` 在本地代码中零实现，候选 OpenAPI（SHA-256 `fdeec48ecf44439776e61245ca7b98fc94f7ce0d481a7c9aea639900f1e71023`）仍为 `CANDIDATE_NOT_FROZEN`，`servers` 为占位地址（`127.0.0.1:8787/api/v1`、`dsbit.invalid`），Base URL/前缀未确认。真实 Provider 联调/上线须在将来上游实际实现并交付冻结契约后另行授权进行；此前只能做基于候选契约的本地合成/Stub 验证，不得把 Stub 测试称为真实上游联调。`OD-WPA-03` 签署块“候选正式确认并冻结前不得视为已生效接口”的 Owner 限制继续有效。
- **候选冻结阻断项**：`IQ-09`（错误包络）、`MPN-NORM-v1`（Normalizer/key 编码 `PROPOSED`）、`IQ-15`（表引擎/字符集）及 **B6**（查询参数 `release_state` 枚举 `RELEASED/REVOKED/PENDING` 与展示态 `visible_state` 枚举 `DRAFT/IN_REVIEW/RELEASED/WITHDRAWN` 不一致，候选文档明文禁止执行方自行改名或合并）仍未闭合；`IQ-05`（分类 410 窗口）因首版方案 B 下线分类，不阻塞首版两个核心接口。
- **WP-A 准入与授权不变**：WP-A 仍 `BLOCKED` / `NOT_READY_FOR_IMPLEMENTATION_APPROVAL`，按原 `CloseRule` 的 P0 满足数仍为 **1/15**（`CQ-01`/`CQ-05`/`CQ-07`/`CQ-13` 等外部 `E` 仍未取得；内部 issue `PASS` 不等同外部 `E`），`G-07` 外部约束未豁免；真实 Provider 实施授权、真实环境/DB/Keycloak/凭据授权均为 `NOT_GRANTED`。

---

## 5. 建议的最小推进顺序（均为文档/授权动作，不启动实施）

前置状态：关闭 12/15 所需的最小 OD 集合（`OD-WPA-05`～`10`、`12`、`15`）及其余 `OD-WPA-05`～`15` 均已完成 `OWNER_SIGNED` 签署（`OD-WPA-01`～`04` 亦已签），原“Owner 裁定/签署 OD”步骤已完成并从下列顺序中移除。当前外部 `E` 仍未取得。
> 2026-12-26 Owner 最新规则补充：EC / issue 内部闭环不再要求外发或等待外部答复（见 §4.5）；下文第 1、2 步属于**旧有的外部函件外发与回复审查路径记录**，不再作为 EC issue 内部闭环的前置步骤。

1. **Owner 逐份核验并审批外发定稿与实际发送**（§3.2）：第一批 11 份目前仅为**准备与逐份审批范围**，21 份仍全部 `PREPARED_NOT_SENT`；须先指定具名接收人（`EC-OPS-05` 另须删至仅保留实际选定环境域名）并重算正文/整文件双 SHA-256，再逐份报 Owner 批准实际发送。建议授权外发 10 份（9 份主 P0 + 1 份条件 P0 `EC-DSB-02`；可加 `EC-DSB-14` 随批）；对 `EC-DSB-04`（逐项申请）、`EC-OPS-01`（必要但须先裁剪后报批）、`EC-OPS-05`（仅 Q10c/公网/共享拓扑时必要，须先裁剪后报批）明确决定。`EC-OPS-01`/`EC-OPS-05` 须先按 §3.5 完成最小化裁剪与接收方/脱敏限定，裁剪前不建议批准外发。执行方在未获逐份发送授权前不外发、不改变 `PREPARED_NOT_SENT`。
2. **回复到达后**：归档回复原件（回复人/日期/版本/哈希）→ 按 `WPA_IMPLEMENTATION_ENTRY_ASSESSMENT.md` §2.2 做 `E` 充分性审查 → 由 WP-A 自身流程更新准入矩阵并经 Reviewer 复核；`G-07` 不因本材料改变。
3. **G-05 基础补齐**：与 `OD-DSB-ADMIN-04` 暂缓事项（技术栈/环境）在阶段 B 前合并决策；`FC-04` 仓库、`FC-20` 团队等由 Owner/Ds Bit 指定；`FC-15` 合成数据方案确定后再进入阶段 D/E 验证。
4. **G-06 实施工单**：在 `G-03`/`G-05` 实质推进后再起草；本材料不启动阶段 B～F，不进行数据库/环境/凭据/真实接口操作。

---

## 6. 效力边界与本次未做事项

1. 本材料为评估与建议，**不代签任何 OD、不填写签署块、不外发任何 EC、不改变任何 `OD-*`/`EC-*`/`CQ-*` 状态**。
2. 当前状态：`OD-WPA-05`～`15` 11 项已全部 `OWNER_SIGNED`（连同 `OD-WPA-01`～`04` 共 15/15 项 `OWNER_SIGNED`）；外部 `E` 仍未取得，21 份 `EC-*` 仍全部 `PREPARED_NOT_SENT`（0 回复；第一批 11 份仅为准备与逐份审批范围），**实际发送授权仍须逐份单独取得**；候选 Business API v1 仍 `CANDIDATE_NOT_FROZEN`；Priority-3 中 `EC-DSB-06`/`05`/`01` 三项 issue 已按内部 Review → Owner 确认闭环记为 `PASS`（见 §4.5，外发事实仍 `PREPARED_NOT_SENT`、0 回复）；WP-A 准入仍 `BLOCKED` / `NOT_READY_FOR_IMPLEMENTATION_APPROVAL`（P0 1/15）；`G-04` 按 `R05` 口径可视为已满足；`G-03`/`G-05`/`G-06`/`G-07`/`G-08` 未满足；后台实施授权 `NOT_GRANTED`；真实环境授权 `NOT_GRANTED`；`EC-*` 外发 `NOT_GRANTED`；阶段 B～F 未授权。
3. 未进行数据库、环境、凭据、真实接口操作；未修改已验收 packet（`WO-02` packet `a0daa31`、`01` packet `cc9fd93`、WP-A packet `2c59ddb` 零变更）；未改写既有固定提交。
4. 本材料按 Owner 2026-12-26 指示直接 commit + push 送审；复核通过前不代表任何批准。本次 R1 修订仅涉及本文件，不改写 `bd81545`；随后本次**状态同步修订**亦仅涉及本文件首页、§0、§4.1、§5、§6 的 OD 签署与外发审批状态表述，保留 R1 四项实质修订不变，不改写 `bd81545`/`838de14` 既有提交；未修改 WP-A 原始 packet、已验收 packet、权威登记册、`OD-*`/`EC-*`/`CQ-*` 状态与任何授权边界，未外发任何函件。

---

## 7. 修订记录

| 版本 | 日期 | 说明 |
|---|---|---|
| Priority-3 内部闭环状态同步 | 2026-12-26 | 按 Owner 最新规则新增 §4.5 并同步 §5/§6 指针：`EC-DSB-06`/`05`/`01` 记为内部 Review → Owner 确认 `PASS`（0 外发、0 回复），列出实现约束与保留交付待办；不改三份 EC 定稿文件、`SHA256SUMS.txt`、WP-A packet/`CloseRule` 或 P0 `1/15` 判定 |
| R1 | 2026-12-26 | 首次编制：`OD-WPA-05`～`15` 决策材料、P0 剩余阻断逐项关闭条件、`EC-*` 逐份外发筛选与审批表、`G-03`/`G-05`/`G-06` 缺口与依赖、建议推进顺序 |
| R1 修订（按 Reviewer 对 `bd81545` 的 `RETURN_FOR_REVISION`） | 2026-12-26 | 最小修订四项：**P1-01** 修正 `CQ-20` 对 `EC-OPS-05` 的条件依赖（§2.2 新增必要/条件性对照表；`EC-OPS-05` 仅在 Q10c/公网/共享拓扑时必要，本地隔离回环可裁剪推迟；`EC-OPS-01` 为 `CQ-03`/`CQ-20` 共同必要）；**P1-02** 收缩 `EC-OPS-01`/`EC-OPS-05` 外发信息范围（新增 §3.5：删除 `EC-OPS-05` 中与 `CQ-20` 无关的 C-07 生产 MySQL 版本确认、不无差别打包 RQ/C 条目、明确接收方/允许披露范围/脱敏要求、不把“书面确认”等同于“无敏感信息”，裁剪前不建议批准外发）；**P2-01** 澄清 12/15 所需 OD 为对应 CQ 的最小决策集合（`OD-WPA-05`～`10`、`12`、`15`），非全部 11 项，并把 10 份 EC 精确为 9 份主 P0 + 1 份条件 P0（`EC-DSB-02`）；**P2-02** `OD-WPA-07` 字典序兜底改为“无上游主文档标识、可靠版本语义或可信更新时间时不自动选定主文档”。未修改已验收 packet、权威登记册、OD/EC/CQ 状态与授权边界 |
