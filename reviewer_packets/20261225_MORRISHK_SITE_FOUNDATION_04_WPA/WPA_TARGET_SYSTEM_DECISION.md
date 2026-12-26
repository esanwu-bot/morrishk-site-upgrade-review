# WP-A1 目标系统与架构方向决策（WPA_TARGET_SYSTEM_DECISION）

| 项 | 值 |
|---|---|
| 所属工单 | `WO-MORRISHK-SITE-FOUNDATION-04`（WP-A：真实 Ds Bit Provider 接入前置条件收敛工单） |
| Owner 批准记录 | Owner 本人于 2026-12-25 明确回复：“WO-03 本阶段交付验收通过（OWNER_ACCEPTED，固定提交 c672dbe）。批准 WO-04（WP-A）按默认安排执行，本地提交，暂不 push。” |
| 后续推送授权与送审记录（两时点并存，不覆盖历史） | 上述初始批准中的“暂不 push”为时点 1 约束；初始提交 `075c17f8622d6dee384fa7fa775ea3487e289462` 形成后，Owner 于同一日明确指示“直接push 送审”（时点 2），该分支已推送至审核仓库远端并送 Reviewer 复核（Reviewer 对固定提交 `075c17f` 结论为 `CHANGES_REQUIRED`，含 F-01/F-02/F-03）。本轮修订在 `075c17f` 之上追加新提交，不改写历史；精确新 HEAD SHA 与推送后 `ls-remote` 核验值由执行方在提交推送后汇报给出 |
| 本工单交付分支 / 目录 | `review/20261225-morrishk-site-foundation-04-wpa`（基于 `origin/main` = `acab0473d64dd5a4e9eac621625e04de16924584`） / `reviewer_packets/20261225_MORRISHK_SITE_FOUNDATION_04_WPA/` |
| WO-03 固定输入基线 | 审核仓库提交 `c672dbe002a1a215cc0c7c1e12a4b75c47fc6ef2`（分支 `review/20261225-morrishk-site-foundation-03-prep`，Reviewer `PASS_WITH_DISCLOSURE`，Owner 本阶段 `OWNER_ACCEPTED`） |
| 站点固定基线 | `morrishk-site` `fd25ab5811f9111c24cfd9f7309bcb171f68dbf9`（tree `7135c7b938587b04acd502377651151589339c4b`） |
| 本文件主责决策项 | `OD-WPA-01`、`OD-WPA-02`（完整签署块仅在本文件出现一次，其他文档仅引用编号） |
| 关联 CQ | **CQ-21（主）**；关联 CQ-01、CQ-05、CQ-08、CQ-13、CQ-17 |
| 决策状态红线 | 本文件中 `OD-WPA-01`（Option A + 接受 IQ-13 澄清）与 `OD-WPA-02`（Mode R + 六项边界）已由 Owner 于 2026-12-25 在会话中明确裁定，按 `WPA_DECISION_AND_BLOCKER_REGISTER.md` §1 规则 2 由执行方在新提交中记录为 **`OWNER_SIGNED`**（2026-12-26 补充：其余 `OD-WPA-03`～`15` 亦已分别于 2026-12-25 / 2026-12-26 裁定并记录为 `OWNER_SIGNED`，WP-A 当前为 15/15 `OWNER_SIGNED`）。实施 Agent **未代 Owner 选择任何选项、未代填手写签名**（仅逐字记录 Owner 会话指令原文与日期）。`OWNER_SIGNED` 不等于对应 CQ 闭合：凡 `CloseRule` 要求 `E` 而外部确认未取得者，在 `WPA_IMPLEMENTATION_ENTRY_ASSESSMENT.md` 中仍一律计为未满足（P0 满足仍为 1/15，准入仍 `BLOCKED`）。 |

---

## 1. 问题陈述：为什么不能直接在 Yii2 仓库写真实 Provider

WO-03 已验收的 `fd25ab5` 是位于 Yii2 代码库 `morrishk-site` 上的独立 `/api/v1` 入口（`config/api.php`），具有以下固定事实：

- **无数据库架构**：`config/api.php` 不加载 `config/web.php`、`db`、`mailer` 或 Session，禁 Cookie/CORS/CSRF；生产读取链路全部经由 `ProductViewRepository` 注入 `MockProductViewRepository`，无持久化商品表。
- **Mock 宿主不等于真实宿主**：站点有 Next.js 前端目录（`frontend/`），同时存在 IQ-13 已登记裁定——“只对接 Morrishk **新平台业务数据库**；旧站不再作为目标系统；两侧自增内部 ID 均不得作跨系统身份”（引自 WO-03 `CONTRACT_OPEN_QUESTIONS.md` CQ-21）。注意该 IQ-13 在 `DECISION_REGISTER.md` v1.3 §2.4 中“签署”列仍为“待签署”、独立 Reviewer 验收为 `PENDING`（详见 CQ-22 与 `OD-WPA-15`），但在 Owner 明确废止或澄清前，Agent 不得自行宣布 IQ-13 失效，也不得擅自把 `fd25ab5` 当作 IQ-13 所指的“新平台”。（2026-12-25 更新：Owner 已在 `OD-WPA-01` 中接受 IQ-13 澄清文本——IQ-13 仅指不再以旧站 MySQL 和旧商品主数据作为新平台产品数据的目标存储及权威来源，不排斥当前 `/api/v1` 作为无状态、过渡期的新平台产品读取 BFF/API 接入层；该 API 层不因此获得旧站商品数据库的读取或写入授权。IQ-13 的治理签署效力仍由 `OD-WPA-15`/CQ-22 跟踪。）
- **上游展示数据缺口与存储模式耦合**：无论选哪套上游接口（v4 单文档 8 字段或候选 v1），上游均不提供完整的价格、库存、SEO `slug`、描述、品牌展示信息；搜索分页与展示字段来源高度依赖“实时拉取”还是“同步入本地业务库”的架构选择。

**工单纪律遵守声明**：本分析严格遵循 WO-04 WP-A1 要求——**不因当前 Mock 实现在 Yii2 代码库中，就推定真实 Provider 也必须在该代码库实施**。下表将 Yii2 宿主与新平台宿主放在同等地位比较。

---

## 2. 系统角色与候选关系梳理（基于现有证据，不补造未知系统事实）

| 系统 / 组件 | 当前已知证据事实 | 未知或未确认事实（禁止臆测） |
|---|---|---|
| Yii2 `morrishk-site` `/api/v1`（`fd25ab5`） | 已验收无 DB 独立 API；5 条已注册路由（`health`/`home`/`search`/`models/<mpn>`/`POST inquiries`）；同步调仓储 + 60s 文件缓存 + 单机 flock 单飞；`PRODUCT_DATA_PROVIDER` 非 mock 时缓存前 fail-closed。 | **已由 `OD-WPA-01`（2026-12-25，Option A + IQ-13 澄清）裁定**：定位为新平台过渡期产品读取 BFF/API 接入层；旧站 MySQL 不作为新平台产品数据目标存储或权威来源；该 API 层不获得旧站商品数据库读取或写入授权。真实 Provider 仍不在本工单实施。 |
| Next.js 前端（`frontend/`） | 存在于 `morrishk-site` 仓库，调用 `/api/v1`（`client.ts` 已经 R1～R4 验收）。 | Next.js 是仅作展示前端，还是未来新平台也有独立 Node/服务端 BFF——未确认。 |
| Morrishk 新平台业务数据库 `pd_*` | IQ-13 文本提及目标为 `pd_*` 业务库，ID 不跨系统共享。 | `pd_*` 所在**新平台后端代码库路径、语言/框架、ORM/迁移工具、当前建设进度、负责人、是否已有表结构**均未在已读资料中出现（资源矩阵记 `MISSING`）。 |
| Ds Bit 产品域数据 | v4 `product.read`（冻结）只给身份/文档 8 字段；候选 v1（未冻结）有 `Product`/`technical`/`release` 等，但无价格库存；Ds Bit RS 代码仅实现 `GET /product/read/{document_id}`。 | 上游是否提供增量同步接口、撤回流与卡片列表字段——未确认（`EC-DSB-01`、`EC-DSB-12`）。 |

### 并行、迁移与兼容期问题（工单 WP-A1 要求回答）

若真实 Provider 最终宿主与 `fd25ab5` 不同，必然产生过渡形态，三种典型形态对比：

| 形态 | 并行运行方式 | 对旧链接 / SEO 的影响 | 主要代价与风险 |
|---|---|---|---|
| **无并行一次性切换** | 新宿主完成后直接替换流量入口 | 若 URL 结构变化且不做重定向会损失收录/旧书签 | 切换风险集中；要求新宿主一次覆盖全部功能 |
| **过渡期双跑 + 只读回切** | 旧 `/api/v1` 继续提供既有能力，新平台并行灰度部分流量 | 可保持 URL 兼容 | 两套缓存/身份映射并存，若撤回 SLA 不一致会出现“一边已下架一边仍在卖” |
| **过渡 BFF 代理模式** | 前端仍调现有入口，底层逐步切换数据源 | URL 最稳定 | 若旧 Yii2 入口本身被 IQ-13 判定为“旧站”，则把真实 Provider 写进旧 Yii2 会加深技术债 |

---

## 3. 决策简报 OD-WPA-01：真实 Provider 的目标系统与宿主代码库

- **决策编号**：`OD-WPA-01`
- **关联 CQ / 优先级**：CQ-21（`P0`）+ 关联 CQ-01；WO-03 `O-1`
- **当前状态**：`OWNER_SIGNED`（2026-12-25，Option A + 接受 IQ-13 澄清；见下方签署块记录）
- **回答方**：Owner（Morrishk 项目 Owner）

### 备选方案对照

| 选项 | 方案内容 | 与 IQ-13 的关系 | 对代码与数据架构的影响 | 主要优点 | 主要风险 / 前提条件 |
|---|---|---|---|---|---|
| **Option A（过渡 BFF 定位）** | 明确当前 Yii2 `morrishk-site` 的 `/api/v1` 被授权定位为 **Morrishk 新平台在过渡期的产品读取 BFF/API 宿主**（不是 IQ-13 所指的被废弃旧站商品库）；真实 Provider 在 `morrishk-site` 新分支实现。 | 需要 Owner **同步书面澄清 IQ-13** 中“旧站不再作为目标系统”的边界（例如：IQ-13 指不接旧站 MySQL/旧商品主数据，而 `/api/v1` 作为无状态新平台接入层允许存在）。 | 若保持无 DB 设计，则必须依赖上游具备足够搜索/详情能力（受 CQ-13 制约），或允许引入本地缓存/索引存储；复用 `fd25ab5` 安全外壳（错误包、日志白名单、单飞 flock、fail-closed）。 | 最大化复用已验收代码与安全测试（Codeception 57/1323、E2E 矩阵）；交付路径最短。 | 若 Owner 不澄清 IQ-13，则与 IQ-13 字面冲突；若上游搜索/字段不足，无 DB 模式无法独立补齐展示数据。 |
| **Option B（新平台后端宿主）** | 严格遵循 IQ-13：真实 Provider **不在 Yii2 代码库实施**，而在新平台后端（服务 `pd_*` 业务库）实施；`fd25ab5` `/api/v1` 仅保留为前端联调 Mock 参考或逐步废弃。 | 与 IQ-13 字面方向一致，但 IQ-13 自身仍需按 `OD-WPA-15` 确认签署效力。 | 数据自然落入/读取 `pd_*` 本地库，适合候选 README §3.5“同步 + 撤回流”模式；可绕开 `ProductLocator`/`SyntheticPublicationPolicy` 的部分旧包袱（但身份消歧与公开规则仍需重新实现）。 | 长期架构最干净，数据权威边界清晰；支持本地搜索索引与主动撤回失效。 | **重大未知前提**：当前资料中**没有新平台后端代码库路径、语言栈、负责人、建设进度与 `pd_*` 表结构证据**；选择 B 后必须先补充这些信息并新建实施工单，交付周期不可按复用 `fd25ab5` 估算。 |
| **Option C（双阶段演进）** | 第一阶段在 `fd25ab5` 做受控过渡接入（限定仅非生产验证或限定功能范围），同时明确退出条件；第二阶段迁入新平台 `pd_*` 后端。 | 需 Owner 批准“临时双轨/过渡例外”，并写明过渡期限与禁止事项。 | 需维护两套适配器或抽象层，过渡期需保证两套出口身份消歧与撤回下线规则一致。 | 兼顾短期验证诉求与长期新平台目标。 | 双倍开发与复核成本；过渡态易长期化；若撤回规则不一致会产生合规风险（WO-03 RK-03/RK-12）。 |

### Agent 客观提示（非决策）
- 若 Owner 选 **Option A**，必须在签署块或随附 Owner 决定中**一并写明对 IQ-13 的适用范围澄清**，否则 Reviewer 在复核时仍会发现与 IQ-13 的直接冲突。
- 若 Owner 选 **Option B**，请在随附说明中提供：新平台后端仓库地址/本地路径、语言与框架、负责团队、当前 `pd_*` 建设状态。在这些信息提供前，即便 Option B 被选定，也只能关闭“方向选择”，**不能据此编写具体实施代码工单的技术方案**（须先补该输入）。
- Agent 推荐倾向：**不建议在缺乏上游搜索与展示字段保证的情况下盲选纯无 DB 实时拉取**；若新平台后端确实已存在或即将建设，Option B（配本地库/缓存）在数据完整性与撤回控制上更稳；若业务要求尽快基于已验收外壳落地且上游书面承诺提供冻结搜索/详情接口，Option A（附带 IQ-13 书面澄清）路径最短。

### Owner 签署块（由 Owner 填写或 Owner 在会话中明确指令后记录于新提交）

```text
Decision ID: OD-WPA-01
Decision: [x] Option A   [ ] Option B   [ ] Option C   [ ] 其他（附文字）
补充裁定 / 对 IQ-13 的边界澄清或新平台仓库信息（选 B 必填）：
IQ-13 中“旧站不再作为目标系统”，是指不再以旧站 MySQL 和旧商品主数据作为新平台产品数据的目标存储及权威来源；不排斥当前 Yii2 /api/v1 作为无状态、过渡期的新平台产品读取 BFF/API 接入层。该 API 层不得因此获得旧站商品数据库的读取或写入授权。
生效条件 / 过渡期限（选 C 必填）：不适用（未选 C）
Owner Signature / 明确指令引用：Owner 2026-12-25 会话指令原文：“A”（对 OD-WPA-01 三选项的裁定）；“接受”（对上述 IQ-13 澄清文本的确认）
Date: 2026-12-25
```

> 记录方式：按 `WPA_DECISION_AND_BLOCKER_REGISTER.md` §1 规则 2，由执行方在 Owner 通过会话明确指令后记录于新提交（父提交 `6602de003ab739ef100e1eb20b6016478d859ab1` 不改写）；本记录为 Owner 会话指令引用，不是 Owner 手写签名。`OD-WPA-01` 裁定仍不等于真实 Provider 实施授权，也不授权旧站商品数据库读取或写入。

---

## 4. 决策简报 OD-WPA-02：数据获取架构（实时拉取 vs 本地同步库）

- **决策编号**：`OD-WPA-02`
- **关联 CQ / 优先级**：关联 CQ-21、CQ-01、CQ-08、CQ-13、CQ-15；WO-03 `O-1①`
- **当前状态**：`OWNER_SIGNED`（2026-12-25，Mode R + 六项边界；见下方签署块记录）
- **回答方**：Owner

> 当前裁定组合（2026-12-25）：`OD-WPA-01` = Option A + `OD-WPA-02` = Mode R。Mode R（无业务库实时拉取）与 Option A（无 DB `/api/v1` 过渡 BFF）架构自洽。Owner 同步确认的六项边界见下方“Owner 裁定边界”。Mode R 的四项关键前置仍待相应 OD/EC 闭合：① 上游搜索/列表/详情能力须由 `OD-WPA-03`/`OD-WPA-04` 与 `EC-DSB-01` 确认；② 撤回机制与 SLA 须由 `OD-WPA-12` 与 `EC-DSB-12` 确认；③ 上游故障 fail-closed；④ 多实例缓存一致性须单独裁定。本裁定不授权数据库接入、迁移、后台同步任务、真实 Provider 编码、部署或生产连接。

### 与 `OD-WPA-01` 的组合约束

| `OD-WPA-02` 选项 | 机制描述 | 与 `OD-WPA-01` 的兼容关系 | 数据库/迁移依赖 | 撤回与缓存特征 |
|---|---|---|---|---|
| **Mode R：同步实时拉取 + 短期缓存**（`fd25ab5` 当前形态） | 页面请求 → Provider/Repository 实时调上游 → 内存映射 → 文件/共享缓存（当前 TTL 60s）。 | 兼容 Option A（无 DB）；若选 Option B 也可用，但放弃 `pd_*` 本地存储优势。 | 无业务 DB（但多副本部署需共享缓存，否则单飞仅单机有效）。 | 已缓存正常结果在 TTL 内继续返回 200；撤回必须靠极短 TTL + 实时状态校验或主动失效机制（见 `OD-WPA-12`）。对上游可用性与列表字段要求极高（禁 N+1）。 |
| **Mode S：上游同步入本地业务库 + 页面只读本地库/缓存**（候选 README §3.5 方向） | 后台任务/webhook 增量同步上游产品与发布状态到本地表（`pd_*` 或指定库），前台只查本地库 + 缓存，撤回流驱动本地立即下架。 | 天然适合 Option B（`pd_*`）；若配 Option A 则意味着 `morrishk-site` 需要打破 `config/api.php` 当前“不加载 db”架构或另建独立同步服务（属重大架构变更）。 | **需要数据库与迁移授权**；若建新表还受 IQ-15（引擎/字符集）、IQ-14（同步调度位置）`OPEN` 项约束。 | 可实现毫秒～秒级本地撤回（前提是撤回流/轮询 SLA 可达）；搜索可支持本地富过滤/facets；代价是同步一致性、运维复杂度与 DB 授权。 |
| **Mode H：混合模式（本地存展示/搜索投影，上游实时读关键发布态）** | 本地库存展示与搜索投影；详情/关键发布校验在预算内实时查上游或高频短缓存校验。 | 两者均可，需定义投影库归属（同 Mode S 的 DB 依赖）。 | 需要本地存储。 | 一致性较好，但上游故障时“本地投影是否继续展示”必须另定降级策略——注意：**只允许本地已发布且未收到撤回的数据继续展示，绝不允许回退 Mock**。 |

> 说明：Mode H 中的“上游故障时继续使用已同步本地数据”属于**本地真实发布数据缓存/投影的可用性策略**，与“故障回退 Mock 假数据”性质完全不同，但仍需 Owner 明确是否允许及允许的最大数据陈旧时间（staleness SLA），并在安全契约中写明。

### 备选方案结论摘要与 Agent 客观提示
- 若 `OD-WPA-01` 选 Option B 且新平台已有 `pd_*` 与同步基础设施，**Mode S** 与候选架构方向、IQ-13 数据落点、撤回即时性最匹配；但必须先把 IQ-14/IQ-15 与撤回流 SLA 纳入确认。
- 若 `OD-WPA-01` 选 Option A 且坚持当前无 DB `/api/v1` 不改架构，则只能选 **Mode R**；此时 Owner 必须接受：`package/stock/price/sort/facets` 等上游不支持的搜索能力**无法在站点侧凭空实现**（只能由上游提供或砍掉前端功能，见 `OD-WPA-04`），详情展示字段也必须有上游接口或外部数据源支撑。

### Owner 裁定边界（2026-12-25 确认 Mode R 时同步确认）

1. 保持当前 `/api/v1` 无数据库、无旧站 MySQL 依赖的过渡 BFF 定位。
2. 产品数据实时从经确认的 Ds Bit 上游接口读取。
3. 仅保留经 `OD-WPA-03`/`OD-WPA-04` 确认可由上游支撑的查询和展示功能。
4. 上游故障时 fail-closed，不回退 Mock，不把上游故障伪装成成功空结果，不默认展示未经确认的陈旧数据。
5. 缓存 TTL、撤回传播 SLA、主动失效机制由 `OD-WPA-12` 单独裁定，并取得 `EC-DSB-12` 外部证据。
6. 不因此授权数据库接入、迁移、后台同步任务、真实 Provider 编码、部署或生产连接。

### Owner 签署块

```text
Decision ID: OD-WPA-02
Decision: [x] Mode R（实时拉取+缓存）   [ ] Mode S（同步本地库）   [ ] Mode H（混合）   [ ] 其他
若选 Mode H / 含本地投影：是否允许上游暂时故障期间展示本地已发布未撤回数据？
  [ ] 允许，最大允许陈旧时间 ______ 秒   [x] 不允许，故障即 fail-closed（503）（Mode R 无本地投影，不适用故障期间展示陈旧数据）
数据库/迁移范围确认说明（涉及 Mode S/H 时必填，本工单不执行迁移）：
不适用（Mode R 不引入本地业务库；本决策不授权数据库接入、迁移或后台同步任务）
Owner Signature / 明确指令引用：Owner 2026-12-25 会话指令原文：“确认”（对“是否确认按上述六项边界选择 Mode R？”的确认；该裁定记录为 OD-WPA-02 = Mode R）
Date: 2026-12-25
```

> 记录方式：按 `WPA_DECISION_AND_BLOCKER_REGISTER.md` §1 规则 2，由执行方在 Owner 通过会话明确指令后记录于新提交（父提交 `6602de003ab739ef100e1eb20b6016478d859ab1` 不改写）；本记录为 Owner 会话指令引用，不是 Owner 手写签名。本裁定仅确定数据获取架构方向，不代表上游搜索/字段/撤回能力已具备，也不是真实 Provider 实施授权。

---

## 5. WP-A1 结论对 CQ-21 的状态影响

- 本文已给出 CQ-21 的完整备选方案、与 IQ-13 的冲突点、未知的新平台仓库输入缺口以及签署模板。
- **2026-12-25 状态更新**：Owner 已在会话中明确裁定 `OD-WPA-01` = **Option A**（当前 Yii2 `/api/v1` 作为新平台过渡期产品读取 BFF/API，旧站 MySQL 不作为目标存储或权威来源）并**接受 IQ-13 澄清文本**；随后确认 `OD-WPA-02` = **Mode R**（实时拉取 + 短期缓存，附六项边界）。两项均由执行方按 `WPA_DECISION_AND_BLOCKER_REGISTER.md` §1 规则 2 在本新提交的签署块中记录为 `OWNER_SIGNED`（不改写固定提交 `6602de0`）。
- 对照 `WPA_IMPLEMENTATION_ENTRY_ASSESSMENT.md` §2.3 表 A 的 CQ-21 `CloseRule`（`O_ONLY`：`OD-WPA-01` 选定宿主 + `OD-WPA-02` 数据获取模式与之自洽 + 书面澄清与 IQ-13 的关系）：三项子项均已具备——Option A 与 Mode R（无 DB 实时拉取）架构自洽；IQ-13 边界澄清已由 Owner 接受；不适用 X；`BL-11` 治理记录引用可核验。据此 **CQ-21 记 `CLOSED_MET`（`MET_O_ONLY`）**，P0 满足数由 `0/16` 更新为 `1/16`（随后 `CQ-17` 按 `OD-WPA-04` 方案 B 裁剪移出 P0 分母，原分母 16→15，现为 `1/15`；待 Reviewer 核验）。
- 该纸面 `MET` **仅代表目标系统/宿主与数据获取模式方向已确定**，不代表：真实 Provider 实施授权（仍 `BLOCKED`/`NOT_READY_FOR_IMPLEMENTATION_APPROVAL`）、`REAL_PROVIDER_IMPLEMENTATION_AUTHORIZED`、上游搜索/字段/撤回能力已具备、数据库接入或迁移获授权、旧站 MySQL 获得读取或写入授权。
- 按 WO-04 §7 停止条件第 1 条与 Owner 后续裁定范围边界，**本工单不继续推导任何具体实施代码设计，也不编写目标系统的代码**；截至 2026-12-26，`OD-WPA-03`～`15` 均已记录为 `OWNER_SIGNED`（仅为规划方向裁定，详见各决策文档签署块），`EC-*` 21 项仍 `PREPARED_NOT_SENT`（外发准备按 Owner 2026-12-26 B 节安排逐份报批）；后续工作包准入结论详见 `WPA_IMPLEMENTATION_ENTRY_ASSESSMENT.md` 与 `NEXT_PHASE_IMPLEMENTATION_RECOMMENDATION.md`。
