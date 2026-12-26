# WP-A 下一阶段实施建议与总结（NEXT_PHASE_IMPLEMENTATION_RECOMMENDATION）

| 项 | 值 |
|---|---|
| 所属工单 | `WO-MORRISHK-SITE-FOUNDATION-04`（WP-A：真实 Ds Bit Provider 接入前置条件收敛工单） |
| 工单状态流转背景 | WO-04 原文为 `PROPOSED_NOT_APPROVED`，Owner 于 2026-12-25 明确批准按默认安排执行（当时指示本地提交、暂不 push），并同指令确认 WO-03 本阶段交付 `OWNER_ACCEPTED`（固定提交 `c672dbe`）；随后 Owner 另行明确指示“直接push 送审”（完整时间线见下方 §0） |
| 本包交付状态 | **`WP_A_PREPARATION_DELIVERED`**（WP-A 12 份文档 + 哈希清单已形成；原始快照 `075c17f8622d6dee384fa7fa775ea3487e289462` 经 Reviewer `CHANGES_REQUIRED` 后经 `922a8f1` → `5f1988e` → 固定交付提交 `6602de003ab739ef100e1eb20b6016478d859ab1` 修订，Reviewer 对 `6602de0` 结论 `PASS_WITH_DISCLOSURE`，Owner 于 2026-12-25 作出 `OWNER_ACCEPTED` 决策（材料交付验收）；其后新提交（`1630379`/`2c59ddb`）记录 `OD-WPA-01`～`04` 裁定；2026-12-26 新提交（父 `2abe413cd00d88f335bde74a5703d2597c3c0d1a`）继续记录 Owner 对 `OD-WPA-05`～`15` 的裁定并同步更新 `WPA_DECISION_AND_BLOCKER_REGISTER.md`、`WPA_IMPLEMENTATION_ENTRY_ASSESSMENT.md`、`WPA_RESOURCE_READINESS_MATRIX.md`、`WPA_EXTERNAL_CONFIRMATION_REGISTER.md` 与本文件及 `SHA256SUMS.txt`，不改写 `2c59ddb`/`6602de0` 等历史提交） |
| 真实实施准入结论 | **`BLOCKED` / `NOT_READY_FOR_IMPLEMENTATION_APPROVAL`**——当前**不具备**提交“真实 Provider 编码实施与真实环境联调授权”的条件 |
| 明确不代表（状态红线） | 不代表 `REAL_PROVIDER_IMPLEMENTATION_AUTHORIZED`、`REAL_AUTHENTICATION_CONFIGURED`、`REAL_SERVICE_CONNECTED`、`E2E_INTEGRATION_VERIFIED`、`PRODUCTION_RELEASE_APPROVED`；也不改变 `product.read = NOT_READY` 与 `WP-02 = NOT_AUTHORIZED` |

---

## 0. 交付状态与授权时间线（完整保留各时点事实，不以后续状态覆盖历史）

| 时点顺序 | 事件 | 可核验事实 / 证据 | 当时的执行边界与结果 |
|---|---|---|---|
| **时点 1**（2026-12-25，WP-A 初始批准） | Owner 批准 WO-04（WP-A）按默认安排执行，明确 WO-03 本阶段交付 `OWNER_ACCEPTED`（`c672dbe`） | Owner 原话：“WO-03 本阶段交付验收通过（OWNER_ACCEPTED，固定提交 c672dbe）。批准 WO-04（WP-A）按默认安排执行，本地提交，暂不 push。” | 按当时授权只进行本地分析与本地 commit，**当时确实未 push**。原始快照提交为 `075c17f8622d6dee384fa7fa775ea3487e289462`（父 `acab0473d64dd5a4e9eac621625e04de16924584`）。 |
| **时点 2**（2026-12-25，送审推送授权与执行） | Owner 在初始提交形成后明确指示“直接push 送审” | Agent 执行非强制 `git push` 至审核仓库 `esanwu-bot/morrishk-site-upgrade-review` 的 `review/20261225-morrishk-site-foundation-04-wpa`；`git ls-remote` 核验远端该分支 = `075c17f8622d6dee384fa7fa775ea3487e289462`，远端 `main` 保持 `acab0473d64dd5a4e9eac621625e04de16924584` 未变 | **送审推送已完成**（审核分支远端存在且指向 `075c17f`）。WO-04 §4 禁止事项第 9 条是“合并 `main` 或发布生产版本”，审核分支送审推送不属于合并 `main` 或生产发布。 |
| **时点 3**（2026-12-25，Reviewer 独立复核） | Reviewer 对固定提交 `075c17f` 给出 `CHANGES_REQUIRED` | 结论：`CHANGES_REQUIRED`（F-01 远端推送状态与文档不一致；F-02 P0 准入“三选一”规则逻辑漏洞；F-03 `client_secret_basic` 编码表述歧义）。同时确认：**真实实施准入 `BLOCKED` 结论成立、未失效**，Git 结构/CQ 覆盖/待签署待发送边界通过。 | Reviewer 明确要求：**保留 `075c17f` 原始快照、不要改写它**，在新提交中修订 F-01/F-02 并顺手修正 F-03，然后对新提交进行复核。 |
| **时点 4**（2026-12-25，针对 `CHANGES_REQUIRED` 的修订提交） | 实施 Agent 针对 F-01/F-02/F-03 做范围受控修订并送复审 | 在 `075c17f` 之上追加新 commit（父提交链保留 `075c17f`），修改范围仅限本包目录内相关 `.md` 与重新生成的 `SHA256SUMS.txt`，不动任何应用源码或其他仓库基线；后续经 `922a8f1`、`5f1988e` 两轮复审修订，形成固定交付提交 `6602de003ab739ef100e1eb20b6016478d859ab1` | 修订**只解决材料修订项**，不签署任何 OD、不外发任何 EC、不连接外部、不碰凭证；真实实施准入继续保持 **`BLOCKED`**。 |
| **时点 5**（2026-12-25，Reviewer 复审通过与 Owner 验收固定提交 `6602de0`） | Reviewer 对固定交付提交 `6602de003ab739ef100e1eb20b6016478d859ab1` 复审结论 `PASS_WITH_DISCLOSURE`（F-01/F-02/F-03 均通过；披露项：Git 提交为 `unsigned`、哈希复算边界，非阻断） | Reviewer 建议 Owner 对 `6602de0` 作 `OWNER_ACCEPTED` 决策；状态仍为 `WP_A_PREPARATION_DELIVERED`、真实实施准入 `BLOCKED`、`product.read = NOT_READY`、`WP-02 = NOT_AUTHORIZED` | Owner 明确指令：“对固定提交 6602de0 作出 WP-A 材料交付的 OWNER_ACCEPTED 决策”。验收边界：不签署 OD、不外发 EC、不授权真实 Provider 实施、不改变 `product.read`/`WP-02` 状态 |
| **时点 6**（2026-12-25，Owner 裁定 `OD-WPA-01`～`OD-WPA-04`，记录于 `1630379`/`2c59ddb`） | Owner 裁定 `OD-WPA-01`～`OD-WPA-04` 四项规划方向；执行方按登记册 §1 规则 2 记录为 `OWNER_SIGNED` 并同步准入矩阵与资源矩阵 | Owner 先对 `OD-WPA-01` 回复“A”（Option A）并回复“接受”IQ-13 澄清文本；审阅 `OD-WPA-02` 后回复“确认”（Mode R + 六项边界）；审阅 `OD-WPA-03` 后回复“确认”（Option U2 + 5 项冻结前补齐要求）；审阅 `OD-WPA-04` 后回复“Owner 已明确选择方案 B”“OD-WPA-04 的分类维度决策确定为：首版整体下线分类维度”并给出 6 项范围与风险接受（其余七项由 Owner 同会话明确指令“其余 OD-WPA-04 建议项仍按上一轮方案：MPN exact only、Brand 单选、下线 Package/Stock/Price、上游默认排序、不要求 facets、对外 limit 最大 50、不透明 cursor 安全透传。”逐项列名采纳）。签署块见 `WPA_TARGET_SYSTEM_DECISION.md` §3/§4、`WPA_UPSTREAM_CONTRACT_DECISION.md` §2/§3；准入同步结果：`CQ-21` `CLOSED_MET`（`MET_O_ONLY`）、`CQ-17` `MOVED_OUT_OF_P0_BY_SCOPE`（P0 分母 16→15，P0 满足 1/15） | 四项裁定仍**不等于**真实 Provider 实施授权；`OD-WPA-02` 仅确定架构方向、`OD-WPA-03` 仅选定契约体系与首版核心端点且候选 v1 仍 `CANDIDATE_NOT_FROZEN`、`OD-WPA-04` 仅确定首版功能范围并下线分类维度；上游搜索能力、撤回 SLA 等仍须外部确认与准入闭合。时点 6 当时其余 11 项 OD 待签（其后已于 2026-12-26 裁定并记录，见时点 7），21 份 EC 当时及当前均 `PREPARED_NOT_SENT` |
| **时点 7**（2026-12-26，Owner 裁定 `OD-WPA-05`～`OD-WPA-15` 与 EC 外发安排，本次新提交记录） | Owner 出具正式裁定《Owner 对 WP-A 决策建议及 EC 外发安排的裁定》（A：11 项 OD 逐项接受/原则接受；B：EC 外发安排 7 条；C：后续工作 5 条） | `OD-WPA-05` D1、`06` N1、`07` 情形 1～4（无权威排序不自动选定主文档，仅同意后续修订 SYN-012 相关规划文档，不构成上游数据修改或实施授权）、`08` B1、`09` P1、`10` E1、`11` 原则接受依赖故障方向（参数作设计约束，验证后冻结）、`12` S-B 方向（≤30s 暂作目标值，先核验 `EC-DSB-12` 再冻结正式 SLA）、`13` L1（仅本地环境规划）、`14` 凭证轮换与回滚原则（回滚不得使用 Mock）、`15` G3 混合；B 节确定第一批准备范围 11 份、条件外发与裁剪报批规则，全部 21 份 `EC` 仍 `PREPARED_NOT_SENT` | 执行方按登记册 §1 规则 2 在**新提交**中逐字引用 Owner 裁定原文记录 `OWNER_SIGNED`（非手写签名）；P0 满足仍为 **1/15**、准入仍 `BLOCKED`。Owner 明确：以上裁定不等于实施、部署、真实环境操作、凭证配置或生产发布授权；`G-07` 仍按 WP-A 自身准入规则执行不豁免；阶段 B～F 实施授权、`EC` 实际发送授权、真实环境操作及部署授权均不自动产生 |

> **关于 Git 提交签名（回应 Reviewer 披露的 `unsigned` 元数据）**：`075c17f` 及本仓库历史提交在 GitHub 上显示为 `unsigned`（未使用 GPG/SSH commit signing）属客观事实。WO-04 与仓库现行规则未强制要求 GPG 签名；本包核验的是 Git 对象内容寻址哈希（commit/tree/blob SHA-1）、父提交链、远端 ref 一致性及文件 `SHA256SUMS.txt`，**任何文档与汇报均不声称这些提交已通过数字签名验证**。

---

## 1. 一句话总结

WP-A 已把 WO-03 的 22 个 CQ 全部转化为 **15 份带选项对照与签署栏的 Owner 决策简报** 和 **21 份可直接转发的责任方书面确认函**（附逐字段映射模板、API 能力三层对照、错误/挑战头精确表、缓存与撤回技术要求及严格准入矩阵）；截至本提交，**Owner 已明确裁定全部 15/15 项**（`OD-WPA-01`～`04` 于 2026-12-25；`OD-WPA-05`～`15` 于 2026-12-26，选项依次为 D1/N1/情形 1～4/B1/P1/E1/原则接受依赖故障方向/S-B 方向/L1/凭证轮换与回滚原则/G3 混合，见 §6.6），但外部确认函尚未外发与回复（0/21，`PREPARED_NOT_SENT`），且多数 `O` 子项虽已具备但对应 CQ 仍需外部 `E`（`CloseRule` 合取）；按 WP-A6“不得将暂时没有资料标记为已解决”的铁律，计入 P0 门禁的 **15 项**（`CQ-17` 已按 `OD-WPA-04` 的 X 裁剪移出 P0 分母，原分母 16→15）当前满足数为 **1/15**（仅 `CQ-21` 以 `O_ONLY` 闭合为 `MET_O_ONLY`，待 Reviewer 核验；`CQ-17` 记 `MOVED_OUT_OF_P0_BY_SCOPE`，不计入 `MET` 分子），目标系统方向已确定但上游契约冻结、Scope/域名等核心前置条件仍未确定，故**当前真实实施准入结论仍为 `BLOCKED`**。

---

## 2. 对照工单 §8 的 Reviewer 评级与 Owner 验收关系说明

WO-04 §8 规定 WP-A 完成后 Reviewer 给出四档之一：
- `PASS`：所有 P0 已有有效决策或书面确认，具备提交真实 Provider 实施审批的条件；
- `PASS_WITH_DISCLOSURE`：非阻断事项仍有披露，但不影响实施方案确定；
- `CHANGES_REQUIRED`：存在可以修订的材料问题或未收敛事项；
- `BLOCKED`：目标系统、契约或安全前置条件仍无法确定。

**本包对复核结果的现实预期（如实说明，不误导 Owner）**：

1. **在保持当前未签署/未外发状态不变的情况下**，由于“目标系统（CQ-21）”“上游契约（CQ-01）”“Scope/域名前置（CQ-18/20）”等前置条件客观上仍无法确定，按 §8 字面定义，Reviewer 对**实施准入状态**应给出的结论是 **`BLOCKED`**（而不是 `PASS` 或 `PASS_WITH_DISCLOSURE`）。这与 WO-04 §7“遇到目标系统仍无法确定等停止条件，停止相关工作并报告”的要求一致：我们在文档层面完成了不依赖外部事实的全部收敛工具，对需要 Owner/外部拍板的事实部分停止推断并报告 `BLOCKED`。
2. **材料本身的质量与完整性可供 Reviewer 独立核查**：Reviewer 可以另行核对 12 份文档是否完整覆盖 WP-A1～A6 与 §5 文件要求、CQ-01～22 是否无遗漏映射、OD/EC 编号与签署块位置是否唯一一致、是否严格区分冻结 v4 / 候选 v1 / 代码事实、是否遵守十条禁止事项。若材料有笔误或逻辑不自洽，Reviewer 也可按常规提出 `CHANGES_REQUIRED` 供修订。
3. **如何从 `BLOCKED` 走向 `PASS` / `PASS_WITH_DISCLOSURE`（最小解锁闭环）**：
   - 步骤 A：Owner 审阅并**实际签署** P0 相关 `OD-WPA-*` 决策简报（或出具含相同内容的正式 Owner Decision 文件并给出 SHA-256）。
   - 步骤 B：Owner 批准/执行外发 `EC-*` 确认函，收集 Ds Bit、运维/安全、PM/客户业务的**书面回复与证据附件**并归档（记录 SHA-256）。
   - 步骤 C：将 Owner 签署结果与外部书面确认结果如实回填到本包文档（新 commit，**不篡改已固定提交（含原始快照 `075c17f`）**），重新计算 `WPA_IMPLEMENTATION_ENTRY_ASSESSMENT.md` 的 P0 矩阵——此时**只有满足该 CQ 在 `WPA_IMPLEMENTATION_ENTRY_ASSESSMENT.md` §2.3 专属 `CloseRule` 证据组合**（多数 P0 须 `O` 与 `E` 同时有效且 `E` 通过内容充分性审查；仅 CQ-21 为 `O_ONLY`；CQ-02/13/17 按 `SCOPE_CUT_ELIGIBLE` 规则处理）**且通过 §2.4 底线检查**的 P0 才能改判 `MET`。仅有 `O` 或仅有 `E` 只能记 `PARTIAL`（计入未满足）。
   - 步骤 D：若所有 P0 均已 `MET`（且 P1 中影响方案确定的 Token 端点 CQ-19、依赖故障 CQ-12 等已有书面结论或明确排期披露），重新提交 Reviewer 复核，此时 Reviewer 方可按 §8 给出 `PASS` 或 `PASS_WITH_DISCLOSURE`。
   - 步骤 E：Owner 对 WP-A 成果验收，并**另行立项、另行批准**后续 WP-B / WP-C 工单；WP-C 编码还须 Owner 明确授予 `REAL_PROVIDER_IMPLEMENTATION_AUTHORIZED` 并解除 `product.read = NOT_READY` / `WP-02 = NOT_AUTHORIZED`。

---

## 3. 给 Owner 的最小首轮行动包（按建议顺序执行，均为文档/指令动作）

### 3.1 第一批：Owner 先拍板的 P0 决策简报（优先级最高，决定其他确认怎么问）

| 建议签署顺序 | 决策编号 | 为什么先签 / 需要连带注意的组合约束 |
|---:|---|---|
| 1 | **`OD-WPA-01`**（目标系统） | **已签（2026-12-25，Option A）**：Owner 明确裁定当前 Yii2 `/api/v1` 为新平台过渡期产品读取 BFF/API，旧站 MySQL 与旧商品主数据不作为目标存储或权威来源；并接受 IQ-13 澄清文本。真实 Provider 实施授权仍未授予 |
| 2 | **`OD-WPA-02`**（数据获取模式） | **已签（2026-12-25，Mode R）**：实时拉取 + 短期缓存，六项边界（无 DB、不接旧站 MySQL、仅保留上游可支撑功能、fail-closed 不回退 Mock、TTL/撤回 SLA 由 `OD-WPA-12`+`EC-DSB-12` 定、不授权数据库/同步/编码/部署）。仍须与 `OD-WPA-03`/`OD-WPA-04` 联动确认上游实时查询能力 |
| 3 | **`OD-WPA-03`**（上游契约选型） | **已签（2026-12-25，Option U2）**：采用 Business API v1 作为目标上游合同体系；首版核心接口限定为 `GET /products/search`、`GET /products/{product_business_key}`；分类接口留给 `OD-WPA-04` 决定；候选 v1 须先补齐 `product_business_key` 映射与唯一性、列表摘要字段及详情 Schema、身份状态模型、搜索分页与游标语义、与既有 Keycloak/JWT/Scope 决策一致的认证合同，并经 Ds Bit 正式书面确认冻结；冻结前不得视为已生效接口。与 `OD-WPA-01/02` 自洽（Mode R 无 DB） |
| 4 | **`OD-WPA-04`**（搜索/分类取舍） | **已签（2026-12-25，方案 B：首版整体下线分类维度）**：首页隐藏分类导航/入口/展示区；搜索页隐藏 Category 筛选、不调用 taxonomy/category 接口；列表页不展示分类筛选项或分面；详情页不展示分类字段及分类导航；首版不维护 slug↔(taxonomy_id, category_id) 映射、不纳入分类接口；替代查询为 MPN exact 搜索 + 单选 Brand；风险接受：首版接受分类导航和分类检索缺失造成的产品发现能力下降及相应 SEO/UX 影响，分类能力保留为后续阶段事项，不以隐藏前端控件掩盖未实现接口能力。其余项：MPN exact only、Brand 单选、下线 Package/Stock/Price 筛选与排序、上游默认排序、不要求 facets、对外 limit 最大 50、不透明 cursor 安全透传。`CQ-17` 记 `MOVED_OUT_OF_P0_BY_SCOPE`（P0 分母 16→15，转 P1 后续待办，不计入 `MET`） |
| 5 | **`OD-WPA-05` + `OD-WPA-06` + `OD-WPA-07`**（身份/MPN/多文档） | **已签（2026-12-26）**：`05` D1（`mpn + brand` 参数、多 Brand 返回候选、保留旧链接兼容要求）；`06` N1（采用 `EC-DSB-06` 规范、单一版本化实现、保留 `mpn_raw`）；`07` 情形 1～4 处理原则（无可靠上游权威排序依据时不自动选定主文档；同意后续按本决定修订 SYN-012 相关规划文档，不构成上游数据修改或实施授权）。仍缺 `EC-DSB-05`/`06` 外部确认 |
| 6 | **`OD-WPA-08` + `OD-WPA-09`**（商业模式/发布闸门） | **已签（2026-12-26）**：`08` B1（首期纯询价制，不展示未经确认的价格和库存，不使用 Mock 或虚构数据补齐；展示字段真源选定列未逐项指定）；`09` P1（三重门及纵深二次过滤，公开枚举仅 `CONFIRMED`，scope 按公开读取最小必要原则）。仍缺 `EC-DSB-07`/`10` 等 `E` |
| 7 | **`OD-WPA-10` + `OD-WPA-12`**（对外错误映射 / 撤回 SLA） | **已签（2026-12-26）**：`10` E1（按建议状态码映射方向处理，确保不泄露不必要的内部资源信息）；`12` S-B 方向（≤30s 暂作目标值，先取得并核验 `EC-DSB-12` 相关事实再冻结正式 SLA，验证不足时重新提交 Owner 裁定）。正式 SLA 未冻结，`CQ-15` 仍 `UNMET` |
| 8 | `OD-WPA-13`（本地偏差）/ `OD-WPA-15`（IQ 治理效力） | **已签（2026-12-26）**：`13` L1（本地地址/TTL 自适应/文档纠正/三方逐字一致按建议处理；仅确定本地环境规划，不代表已完成服务配置或部署）；`15` G3 混合（已签署的安全决策按其有效范围作为治理依据；Phase 0 IQ-05/09/15 仍须补齐签署并通过 Reviewer 验收） |
| 9 | `OD-WPA-11`（重试/熔断参数）/ `OD-WPA-14`（凭证与回滚红线原则） | **已签（2026-12-26）**：`11` 原则接受依赖故障处理方向（5000ms 预算、最多一次重试及熔断参数先作设计约束，须结合端到端耗时与故障放大风险验证后冻结；过渡兼容不得成为长期不明确契约）；`14` 接受凭证轮换与回滚原则（具体步骤/恢复能力/非生产限制在环境设计中明确并验证；回滚不得使用 Mock） |

> 如果 Owner 对某项**暂时不想拍板但希望 WP-A 在特定范围内继续推进**，唯一合规方式是在该 OD 签署块中明确写出“本阶段暂不纳入 X 功能/端点 + 替代方案 + 风险接受”，由本包在下一增量提交中核验是否符合 `WPA_IMPLEMENTATION_ENTRY_ASSESSMENT.md` §5 的可裁剪边界。

### 3.2 第二批：批准/执行外发外部确认函（Owner 已确定 2026-12-26 外发准备与审批安排；原“3 组打包”建议已取代，仅作历史依据保留）

> **现行规则（Owner 2026-12-26 裁定 B 节，逐字口径）**：
> 1. 纳入**第一批外发准备与逐份审批范围**：`EC-DSB-01`、`02`、`03`、`05`、`06`、`07`、`08`、`10`、`12`、`EC-OPS-04`、`EC-DSB-14`。
> 2. `EC-DSB-02` 仍为**条件 P0**，仅在其触发条件成立时申请外发，不视为无条件必发（注：因 `OD-WPA-03` 已选 U2 依赖候选 v1，按表 A `CQ-02` `CloseRule` 条件已触发；但“触发条件成立”只意味着可以逐份核验后申请，仍须 Owner 对确切版本批准）。
> 3. 上述函件须**逐份核对最终版本、具名接收方、披露范围及脱敏内容，并提供对应 SHA-256**。**未核验最终版本前，不得发送。**
> 4. `EC-DSB-04` **逐项申请、单独审批**。
> 5. `EC-OPS-01`、`EC-OPS-05` **当前不批准原始版本外发**：须先生成独立裁剪版本，明确具名接收方、披露范围和脱敏内容，计算最终版本 SHA-256，再将确切版本提交 Owner 审批；未经该项审批不得发送。
> 6. `EC-OPS-05` 是否需要外发，先根据**最终环境拓扑**判断；如不触发 Q10c、公网或共享拓扑条件，不要求为满足形式而外发。
> 7. `EC-DSB-09`、`11`、`13`、`EC-OPS-02`、`03`、`EC-PM-01`、`02` **暂不外发**。
>
> **本节（B 节）仅确定外发准备及审批安排，不构成对尚未逐份核验的函件版本的发送授权。** 逐份准备与核验记录（含各函 SHA-256 与裁剪版函件）见 `reviewer_packets/20261226_WPA_EC_DISPATCH_PREPARATION.md`。

**历史原建议（已被上述 Owner 裁定取代，仅保留原始依据与版本记录，不再作为发送方案）**：原先为减轻转发负担曾建议将 21 份 `EC-*` 合并为 3 组按责任方打包外发。该打包方案与 Owner 现行逐份审批、`EC-OPS-01/05` 独立裁剪、7 份暂不外发的安排不一致，**不得按下列 3 组打包直接外发**：

| 打包组 | 包含 EC 编号（共 21 项） | 收件责任方 | 建议希望回复时限（由 Owner 填写） |
|---|---|---|---|
| **Group Ds Bit** | `EC-DSB-01`～`EC-DSB-14`（14 项，另将 `EC-OPS-02` 限流配额、`EC-OPS-04` Scope/轮换部分知会 Ds Bit） | Ds Bit 负责人（请其指定具名接口负责人，对应 `EC-DSB-14`） | 建议 ____ 个工作日（由 Owner 定） |
| **Group Ops/Sec** | `EC-OPS-01`～`EC-OPS-05`（5 项；`EC-OPS-05` 内含 IQ-10/IQ-22 RQ-01～09 逐条答复要求） | 运维 + 安全（如兼任须注明补偿披露） | 建议 ____ 个工作日 |
| **Group PM/Biz** | `EC-PM-01`～`EC-PM-02`（2 项：PM 种子与 IQ-04/05、IQ-20 裁定） | PM / 客户业务负责人 | 建议 ____ 个工作日 |

**外发纪律提醒**：本 Agent **未发送任何一份**，全部 21 份状态均为 `PREPARED_NOT_SENT`（外发 0、回复 0）；在 Owner 对逐份核验后的确切版本明确批准发送前，一律不得外发（包括第一批范围内的函件）。若 Owner 后续指示本 Agent 外发，请明确给出发送渠道/对象与授权措辞；在当前工具与合规边界下，最稳妥的方式是由 **Owner 直接通过自己的正式工作沟通渠道转发** 并将回复归档到审核仓库指定目录（不含 Secret）。

---

## 4. 工单 §7 八条停止条件逐条对照声明

| §7 停止条件 | 本轮是否触发 / 遇到 | 本工单处置方式（不推断、不补造、不越权） |
|---|---|---|
| 1. 目标系统仍无法确定 | **已闭合（2026-12-25 回填）**：Owner 已裁定 `OD-WPA-01` = Option A（过渡 BFF + 接受 IQ-13 澄清）与 `OD-WPA-02` = Mode R，`CQ-21` 记 `CLOSED_MET`（`MET_O_ONLY`，待 Reviewer 核验）；但在固定提交 `6602de0` 形成时点确未确定，且上游接口范围（`OD-WPA-03` 已选 Option U2，但候选 v1 未冻结）仍未闭合 | 原始执行阶段停止对宿主做确定性选定，产出 `OD-WPA-01`/`02` 并列 A/B/C 与 Mode R/S/H 选项；本新提交据 Owner 裁定回填 CQ-21 为 `CLOSED_MET`；真实实施准入仍 `BLOCKED` |
| 2. 上游契约选择存在互相冲突的有效决策 | **部分闭合（2026-12-25）**：Owner 已选 `OD-WPA-03` = Option U2（Business API v1 目标契约体系），但候选 v1 仍 `CANDIDATE_NOT_FROZEN`、IQ-05/09/15 仍 `OPEN`、Phase 0 未完成，尚不能作为已生效契约；IQ-01 已登记方向与 `fd25ab5` 剔除多 `document_id` 代码冲突（IQ-01 签署状态有 CQ-22 披露）仍待 `OD-WPA-07` | 严格区分 `CONTRACT_FROZEN` / `CANDIDATE_NOT_FROZEN` / `A-code`；未把候选提升为冻结，未擅自宣布 IQ-13 或 `fd25ab5` 失效；`OD-WPA-03` 签署块已写明“正式书面确认并冻结前，候选 v1 不得视为已生效接口，也不得据此宣称上游已具备实现能力” |
| 3. Ds Bit 无法确认必要接口能力 | **触发预防性停止（确认未获得）**：本阶段工单禁止连接外部、且未外发确认函，因此 Ds Bit 对搜索/字段/撤回/Scope 的必要能力**尚未给出书面确认**（代码侧也只实现单文档接口） | 不假定 Ds Bit 提供未确认接口/字段/能力；在 `WPA_API_CAPABILITY_MATRIX.md` 把候选能力与代码实现分开标；出具 `EC-DSB-01/07/10/12` 等书面确认函待外发，未确认项一律判 P0 `UNMET` |
| 4. 产品身份规则存在无法消解的歧义 | **遇到潜在歧义，已给出待裁定消解规则**：同 MPN 多 Brand 在裸 `/models/{mpn}` 下原理性歧义；多文档 `document_id` 冲突 | 提供 `OD-WPA-05`/`07` 消解规则并已由 Owner 于 2026-12-26 签署（D1 / 情形 1～4 + 无权威排序不自动选定主文档）；`EC-DSB-05` 键关系外部确认仍未取得，在 Ds Bit 书面确认前**不宣称歧义已消解**，准入矩阵保持 `UNMET` |
| 5. 认证参数与既有决策发生实质冲突 | **发现文档/候选层面冲突，均已按已签署决策处理**：候选 §8 opaque/900s/skew 60s、B-2 `270+30` skew 30s 表述、本地 TTL 270s/Issuer 8081、scope 命名不一致 | 一律以已签署 Q3a/Q2a/Q2c/Q10d/Q4 为认证基线（Q10c 注明前置未满足）；明确旧候选描述已被取代；本地偏差仅通过 `OD-WPA-13` 提请 Owner 裁定，未擅自更改既有决策 |
| 6. 发现需要真实连接或凭证才能完成确认 | **部分验证类事项确实需要，但纸面收敛不需要**：真实 RS 部署可达、Keycloak 与 RS 真实 JWT 联验、Secret 轮换实测均须连接和凭证 | 本工单**零连接、零凭证**；把这些明确划入后续 WP-B / WP-D2 的执行阶段门禁（见 §5 路线），不在 WP-A 伪造验证结果，也不因此豁免 WP-A 纸面 P0 的书面确认要求 |
| 7. 需要修改已验收实施代码才能推进 | **未来实施时确需修改 `fd25ab5` 已验收代码**：`ProductLocator` 多 `document_id` 剔除、游标 `/^synth:\d+$/` 限制、详情单 MPN 参数、`SyntheticPublicationPolicy`、缓存 key 无命名空间与 `invalidateDocument` 未接线 | 本工单**零代码修改**；把所有需改代码的点写成 `OD-WPA-05/07/09/10/12` 的决策项与缓存/安全要求文档，明确后续须在新分支实施工单中改并重新测试验收 |
| 8. 出现未经授权的架构、接口或安全边界变更 | **未发生**：本工单所有产出均为独立目录下的新增文档；未变更任何接口实现、Scope 配置、认证参数或部署边界 | 已核验实施工作区 `fd25ab5` 0 变更、审核主检出未动、`icpdf-extractor` 未动；审核分支按 Owner 时点 2“直接 push 送审”指令非强制推送至远端送审（见 §0），未 force push、未改写 `075c17f` |

---

## 5. 后续工作包路线与依赖门禁（建议方案，均未获授权）

延续 WO-03 已确立并获 Reviewer 认可的工作包框架（WP-B → WP-C → WP-D1/D2 → WP-E → WP-F），并根据 WP-A 的实际产出补充精确入口条件：

```text
[当前：WP-A 材料已交付验收；OD 15/15 已签（OD-WPA-01～04 于 2026-12-25，OD-WPA-05～15 于 2026-12-26），但 EC 0/21 外发、0 回复，CQ-21 MET_O_ONLY、CQ-17 MOVED_OUT_OF_P0_BY_SCOPE（P0 分母 15，满足 1/15）；其余 P0 缺 E → 准入 BLOCKED]
        │
        ▼
[解锁动作（本轮 WP-A 范围内或补充修订提交）：Owner 签署 OD + 外部书面回复 EC]
        │  门禁：全部 P0 满足各自 CloseRule 组合公式（WPA_IMPLEMENTATION_ENTRY_ASSESSMENT.md §2）且底线检查通过，Reviewer §8 达 PASS / PASS_WITH_DISCLOSURE
        ▼
[Owner 对 WP-A 验收，并另行批准 WP-B 工单（含非生产凭据专项授权）]
        │
        ▼
  ┌───────────────────────────────┐
  │ WP-B：非生产环境与 RS/AS 基线准备 │  部署非生产 RS（固定 commit，反代 127.0.0.1）、配置真实 Keycloak issuer/JWKS；
  │（环境部署 + 非生产凭据注册授权）   │  完成本地 Keycloak abae218 Reviewer 复测与 Owner 验收（或按 OD-WPA-13 处理）；
  └───────────────┬───────────────┘  落实 IQ-10/22 DNS/TLS/白名单与出口放通；注册最小 scope 正式 Client；预置 E2E-SYN-* 合成数据；
                  │                   核验 NTP（skew=0）。产出脱敏配置与凭证保管确认（Secret 不入文档/Git）。
                  ▼
  ┌───────────────────────────────┐
  │ WP-C：Morrishk 真实 Provider 编码 │  前提：Owner 明确签署 REAL_PROVIDER_IMPLEMENTATION_AUTHORIZED，
  │（新分支代码，不改 fd25ab5 标签）   │  解除 WP-02 NOT_AUTHORIZED / product.read NOT_READY（限本工单范围）。
  │                                 │  实现 TokenProvider（client_secret_basic、显式 scope、单调时钟 leeway、单飞）、
  │                                 │  HTTP Client（预算 deadline、防重定向泄 Token、空体/5xx 容错、不刷 Token 规则）、
  │                                 │  契约适配器（按 OD-WPA-03 选定唯一契约）、MpnNormalizer、详情定位与多文档规则、
  │                                 │  真实发布三重门（禁伪造 synthetic）、缓存 env/provider 隔离与撤回失效、熔断退避。
  └───────┬───────────────┬───────┘
          │               │
          ▼               ▼
  ┌───────────────┐  ┌───────────────────┐
  │ WP-D1         │  │ WP-D2             │
  │ T1+T2 本地 Stub│  │ T3 认证与 Scope 实测│ 前提：WP-B 就绪 + WP-C 代码复核通过 + 非生产连接窗口授权。
  │ 契约/超时/错误 │  │ 核心 T3-10：Keycloak│ T3-10 通过前，禁止宣布认证链路就绪、禁止进入 WP-E T4。
  │ 矩阵（不连外部）│  │ JWT 在 RS 验签通过 │ 另实测 Secret 轮换无双活行为与多 scope/空 scope 用例。
  └───────┬───────┘  └─────────┬─────────┘
          └────────┬──────────┘
                   ▼ （WP-D1、WP-D2 均全绿 + Owner 批准 T4/T5 联调/故障演练窗口与配额）
  ┌───────────────────────────────┐
  │ WP-E：非生产 E2E（T4）与稳定性安全 │  E2E-SYN-* 全场景、多 Brand/多文档/多 uid 冲突、撤回 SLA 实测（对照 OD-WPA-12）、
  │ （T5）演练（独立联调授权）         │  缓存跨源毒化、单飞/熔断防放大、401 不刷爆 Token、correlation_id 对账、Canary 脱敏扫描；
  └───────────────┬───────────────┘  测试结束撤销临时非生产凭证；D-15 审计日志对账与容量评估。
                  ▼ （Owner 生产实施/生产凭证/生产发布三重独立书面批准 + Reviewer 上线前复核 + T6-G01～11 全签署）
  ┌───────────────────────────────┐
  │ WP-F：生产接入（T6）与灰度发布     │  生产独立 Keycloak 与 morrishk-prod、生产 Secret 注入与轮换演练、NTP 与监控告警、
  │                                 │  生产配置禁 Mock 回退核查、灰度观察；回滚只允许回滚代码版本或切维护态（OD-WPA-14）。
  └───────────────────────────────┘
```

### 严格串行不可跳跃约束（重申）
1. **P0 未闭合不立项编码实施**：按合取关闭的德摩根规则（`NOT (O ∧ E) = (NOT O) ∨ (NOT E)`），`OD-WPA-03`（契约选型）**未签**或 Ds Bit **未书面确认**接口范围（`EC-DSB-01`），**只要任意一项缺失**，连 WP-C 的接口适配器都不应开始写，以免按错契约返工。
2. **Scope 与 Client 未确认注册前不跑 T3**：未闭合 CQ-18 与 WP-B Client 注册前，不执行任何 Token 获取请求。
3. **T3-10 通过前不进 T4**：未证明 Ds Bit RS 能真实验证 Keycloak 签发的 JWT（含 `iss` 逐字、`aud`、`azp`、scope、skew=0），不得进入端到端联调。
4. **CQ-11/CQ-15 规则未冻结前不合入发布候选分支**：错误映射与撤回 SLA 直接决定合规底线。
5. **生产前 T6 全部门禁签署**：未获生产专项书面批准，任何环境不得把 `DSBIT_PRODUCT_READ_ENABLED` 指向生产域名；回滚绝不回切 Mock 数据。

---

## 6. 本包交付物清单与输入基线完整性核验

### 6.1 固定输入基线核验（WO-03 `c672dbe`）

本工单通过 `git show c672dbe002a1a215cc0c7c1e12a4b75c47fc6ef2:reviewer_packets/20261225_MORRISHK_SITE_FOUNDATION_03_PREP/<file>` 导出 WO-03 输入文件到独立临时目录，执行 `sha256sum -c SHA256SUMS.txt`（连同 `.gitattributes`）结果 **10/10 OK**。各输入文件精确指纹如下（Reviewer 可独立复算）：

| WO-03 文件 | Git Blob SHA-1（`c672dbe` 树内） | SHA-256（工作字节） | 字节数 |
|---|---|---|---|
| `MOCK_PROVIDER_BASELINE.md` | `435a69207bb849ea7a1a56a42fe2092834c7b9b4` | `8ed8ad2311a66bf24227db0196803e260c775802ea54d9d231532be99dc11047` | 36992 |
| `REAL_PROVIDER_GAP_ANALYSIS.md` | `f4b53f0da21c0d6f06bb2fe54a19447b1ca94901` | `979ac65aa4d33015a1a33e6cb1fef53dd77754bcc6becf76e3d8a0658aa3c2a3` | 43931 |
| `DSBIT_INTERFACE_CONTRACT_MATRIX.md` | `d5e01433b45306359121b5c75b6ec416ccd470ee` | `48aca9278f7703f2124931284a9d9bea03c8d0d10c4998262c3d2564ca08054d` | 38729 |
| `CONTRACT_OPEN_QUESTIONS.md` | `4a3d426aab93e3b8658ace038bf0ff8545f7ccd5` | `a908f017a289f2cf14070aa98555c3e6e70ff8d27f9ba8b95dbc6c8de66343c0` | 43787 |
| `REAL_AUTHENTICATION_INTEGRATION_PLAN.md` | `91617e7a44525e8d0ce19065081999774f83cf9e` | `48772d97101a062192d12ea3772c00fb2d1cc747e79214f5d4fd009e040a0ce7` | 39769 |
| `AUTH_CONFIGURATION_RESOURCE_MATRIX.md` | `b5d55f16e1e9ffea46012635a6d4c51ac4afb04b` | `b843e678d5269855faf8798feb434531bcee2e77c7a492a0d8d3c6694041c35e` | 26483 |
| `REAL_PROVIDER_INTEGRATION_TEST_PLAN.md` | `f5f1cd736103e959814a115ae1115f9852fc4c26` | `4f13d2c059c19edb7255613e59df31761257e8214f9521bcf3aa0696fd1f9d23` | 69298 |
| `REAL_PROVIDER_RESOURCE_CHECKLIST.md` | `b517a491a0d26c1b27ddc60cd9b8bc2cb503ff42` | `552e2da1f88b066741f87d9b6a90db04664c3f7c91dbf802965ade4ac9f8f47d` | 30448 |
| `NEXT_PHASE_READINESS_SUMMARY.md` | `fff53964e8123400343099b0afceb877ab2f3b0b` | `128dcd1089ee3a583e45f9c3cdb430a9dbb50f10cefbb7aa92c4e4dec869de3a` | 35404 |

注：分支 `review/20261225-morrishk-site-foundation-03-prep` 远端已存在且指向 `c672dbe`（经 Owner 批准推送）；WO-03 文档内个别“暂不 push”字样为形成时快照（Reviewer 披露项 3），不影响其作为固定内容基线使用。

### 6.2 本包交付文件清单（共 14 个新增文件，全部位于本包目录）

12 份独立文档（工单 §5 列出的 12 项全部独立成文、未合并省略）：
1. `WPA_TARGET_SYSTEM_DECISION.md`（WP-A1）
2. `WPA_UPSTREAM_CONTRACT_DECISION.md`（WP-A2，含 CQ-09 模型主表与 OD-WPA-15）
3. `WPA_API_CAPABILITY_MATRIX.md`（WP-A2）
4. `WPA_PRODUCT_IDENTITY_DECISIONS.md`（WP-A3）
5. `WPA_PRODUCT_DATA_AUTHORITY_MATRIX.md`（WP-A3）
6. `WPA_SECURITY_AND_ERROR_CONTRACT.md`（WP-A4）
7. `WPA_CACHE_AND_REVOCATION_REQUIREMENTS.md`（WP-A4）
8. `WPA_EXTERNAL_CONFIRMATION_REGISTER.md`（WP-A5，21 份确认函全文）
9. `WPA_RESOURCE_READINESS_MATRIX.md`（WP-A5，56 项资源矩阵）
10. `WPA_IMPLEMENTATION_ENTRY_ASSESSMENT.md`（WP-A6，22 个 CQ 准入矩阵）
11. `WPA_DECISION_AND_BLOCKER_REGISTER.md`（WP-A6，OD/EC/HB/CQ 总索引）
12. `NEXT_PHASE_IMPLEMENTATION_RECOMMENDATION.md`（总结建议与路线）

校验与跨平台文件（2 个）：
13. `SHA256SUMS.txt`（覆盖上述 12 份 `.md` + `.gitattributes` 共 **13 项**，格式 `<64hex> *<文件名>`，LF，不含自身）
14. `.gitattributes`（内容 `* -text`，防止 Windows `core.autocrlf=true` 检出时把 LF 转 CRLF 导致哈希不一致）

### 6.3 禁止事项遵守总核对（WO-04 §4 十条）

| # | 禁止事项 | 本轮执行事实 |
|---|---|---|
| 1 | 修改 `morrishk-site` 应用源码 | 未修改；`morrishk-site-foundation-wt` 仍 `fd25ab5` 且 0 未提交变更 |
| 2 | 创建真实 `DsBitProductProvider` 实现 | 未创建任何代码文件 |
| 3 | 编写或启用真实 HTTP Client、TokenProvider | 未编写/启用，仅在文档中写未来设计要求 |
| 4 | 连接 Ds Bit API 或 Keycloak | 全程零连接（包括本地 `127.0.0.1:8081` Keycloak 也未连） |
| 5 | 申请、读取、生成、保存或配置真实凭证 | 未执行；未读取 `F:\DsBit-Keycloak\secrets\local-secrets.env` 或任何 Secret 文件；交付文档经扫描无私钥/JWT 字符串 |
| 6 | 连接或修改任何数据库 | 未连接任何数据库、未执行迁移 |
| 7 | 部署服务、修改 DNS、TLS 或防火墙 | 未执行 |
| 8 | 执行真实 E2E 联调 | 未执行（仅文档引用测试场景要求） |
| 9 | 合并 `main` 或发布生产版本 | 未合并 `main`、未发布生产版本；审核仓库 `main` 保持 `acab0473`。审核分支 `review/20261225-morrishk-site-foundation-04-wpa` 经 Owner 后续明确指示“直接 push 送审”已非强制推送至远端（原始快照 `075c17f` 已核验在远端），本次修订继续在同一送审授权与 Reviewer 复审要求下非强制推送该审核分支（严禁 force push 改写 `075c17f`） |
| 10 | 将候选接口契约直接标记为最终冻结契约 | 未发生；所有候选引用均显式标注 `CANDIDATE_NOT_FROZEN`，决策简报要求正式冻结后才作实施依据 |


### 6.4 本轮针对 Reviewer `CHANGES_REQUIRED`（固定提交 `075c17f`）的修订记录

| Reviewer 编号 | 严重级别 | 问题摘要 | 本修订处置（全部在新提交中完成，不改写 `075c17f`） | 涉及文件 |
|---|---|---|---|---|
| `F-01` | 必须修订 | 远端推送状态与文档记录不一致（文档仍写“暂不 push / 送审未执行 / WPR-55 未授权”） | 完整保留时点 1（初始批准“本地提交、暂不 push”）与时点 2（Owner 后续“直接push 送审”及 `075c17f` 推送并 `ls-remote` 核验通过）两个历史事实；更新 `NEXT_PHASE_IMPLEMENTATION_RECOMMENDATION.md`（新增 §0 时间线、表头状态、§4/§6.3 描述）、`WPA_RESOURCE_READINESS_MATRIX.md`（`WPR-16`、`WPR-55`、`WPR-48`、`WPR-56`；`WPR-55` 状态改为 `AVAILABLE` 并据此实算更新统计 `AVAILABLE` 12 / `NOT_AUTHORIZED` 7）、`WPA_TARGET_SYSTEM_DECISION.md`（追加后续授权行，保留原批准原文）。全包检索确认已不再残留把本分支当前状态描述为仅本地未推送的过时断言（§0 与批准记录中的历史时点原文引用除外）。 | `NEXT_PHASE_IMPLEMENTATION_RECOMMENDATION.md`、`WPA_RESOURCE_READINESS_MATRIX.md`、`WPA_TARGET_SYSTEM_DECISION.md` |
| `F-02` | 必须修订 | P0 准入“满足任一条件”规则存在逻辑漏洞，单证据可能误关整个 CQ | 重写 `WPA_IMPLEMENTATION_ENTRY_ASSESSMENT.md` §1/§2/§3/§5：明确 WP-A6 ①②③是证据来源资格而非通用 OR；定义 `O`/`E`/`X`/`B` 原语与 `CloseRule` 合取组合；建立逐 CQ 规则表（`O_AND_E` 18 项、`O_ONLY` 1 项 CQ-21、`SCOPE_CUT_ELIGIBLE` 3 项 CQ-02/13/17），覆盖 Reviewer 点名的 CQ-01/05/08/15/18/20 为 `O∧E`；增加 `E` 内容充分性实质审查、`PARTIAL` 计入未满足、分母变更透明披露、`BL-01`～`BL-11` 不可豁免底线清单；同步更新 `WPA_DECISION_AND_BLOCKER_REGISTER.md`（§4 增加 `close_mode` 列与组合关闭状态规则、`HB-01` 引用）、`WPA_EXTERNAL_CONFIRMATION_REGISTER.md` 与本文档（步骤 C、§5 门禁及“未签**或**未确认”德摩根表述）。 | `WPA_IMPLEMENTATION_ENTRY_ASSESSMENT.md`、`WPA_DECISION_AND_BLOCKER_REGISTER.md`、`WPA_EXTERNAL_CONFIRMATION_REGISTER.md`、`NEXT_PHASE_IMPLEMENTATION_RECOMMENDATION.md` |
| `F-03` | 建议修订 | `client_secret_basic` 编码说明易被误读为分别 Base64 | 明确写出严格四步：① 分别 form-urlencoded 编码 `client_id`/`client_secret` → ② 用裸冒号 `:` 连接两编码值 → ③ 对整个连接字符串做一次标准 Base64 → ④ 放入 `Authorization: Basic <值>`；补充“先编码后拼接防值内冒号歧义”原因、纯合成测试向量及日志脱敏红线，修正角色表中的简略表述。 | `WPA_SECURITY_AND_ERROR_CONTRACT.md` |

### 6.5 固定交付提交 `6602de0` 验收与 Owner 裁定回填记录（2026-12-25）

| 事件 | 可核验事实 | 回填处置（全部在新提交完成，不改写 `6602de0`） |
|---|---|---|
| Owner `OWNER_ACCEPTED`（`6602de0`） | Owner 明确指令：“对固定提交 6602de0 作出 WP-A 材料交付的 OWNER_ACCEPTED 决策”；Reviewer 对 `6602de0` 结论 `PASS_WITH_DISCLOSURE` | 保留 Reviewer 结论与验收边界（不签署 OD、不外发 EC、不授权真实 Provider 实施、不改变 `product.read`/`WP-02` 状态） |
| `OD-WPA-01` = Option A + 接受 IQ-13 澄清 | Owner 会话指令原文：“A”；对建议的 IQ-13 澄清文本：“接受” | `WPA_TARGET_SYSTEM_DECISION.md` §3 签署块记录为 `OWNER_SIGNED`；`WPA_DECISION_AND_BLOCKER_REGISTER.md` §1 状态同步 |
| `OD-WPA-02` = Mode R + 六项边界 | Owner 会话指令原文：“确认”（对“是否确认按上述六项边界选择 Mode R？”的确认） | `WPA_TARGET_SYSTEM_DECISION.md` §4 签署块记录为 `OWNER_SIGNED` 并载明六项边界；`WPA_DECISION_AND_BLOCKER_REGISTER.md` §1 状态同步 |
| `OD-WPA-03` = Option U2 + 5 项冻结前补齐要求 | Owner 会话指令原文：“确认”（对“记录为 OD-WPA-03：Owner 选择 Option U2”及 5 项决策内容的确认） | `WPA_UPSTREAM_CONTRACT_DECISION.md` §2 签署块记录为 `OWNER_SIGNED`（核心端点 `GET /products/search`、`GET /products/{product_business_key}`；分类接口留给 `OD-WPA-04`）；`WPA_DECISION_AND_BLOCKER_REGISTER.md` §1 状态同步 |
| `OD-WPA-04` = 方案 B：首版整体下线分类维度 | Owner 会话指令原文：“Owner 已明确选择方案 B”“OD-WPA-04 的分类维度决策确定为：首版整体下线分类维度”，并给出 6 项范围（首页/搜索页/列表页/详情页/数据与接口/替代查询方式）与风险接受；同会话另一段明确指令：“其余 OD-WPA-04 建议项仍按上一轮方案：MPN exact only、Brand 单选、下线 Package/Stock/Price、上游默认排序、不要求 facets、对外 limit 最大 50、不透明 cursor 安全透传。” | `WPA_UPSTREAM_CONTRACT_DECISION.md` §3 签署块记录为 `OWNER_SIGNED`，分两段引用上述指令原文并新增七项逐项依据对照表；`WPA_DECISION_AND_BLOCKER_REGISTER.md` §1 状态同步 |
| `CQ-21` 状态回填 | `OD-WPA-01` 与 `OD-WPA-02` 自洽且 IQ-13 澄清已接受，满足 `O_ONLY` `CloseRule` | `WPA_IMPLEMENTATION_ENTRY_ASSESSMENT.md` 表 B 记 `MET`（`MET_O_ONLY`），P0 满足 `0/16` → `1/16`（随后因 `CQ-17` 移出，分母 16→15，现为 `1/15`）；`WPA_DECISION_AND_BLOCKER_REGISTER.md` §4 记 `CLOSED_MET`；`WPA_RESOURCE_READINESS_MATRIX.md` `WPR-03`/`WPR-04` 记 `AVAILABLE`（统计 `AVAILABLE` 12→14、`MISSING` 21→19）；均待 Reviewer 核验 |
| `CQ-17` 状态回填（X 裁剪移出 P0） | `OD-WPA-04` 方案 B 满足 CQ-17 的 `X` 三要素（下线清单 + 替代方案 + 风险接受）与 `BL-04` 底线 | `WPA_IMPLEMENTATION_ENTRY_ASSESSMENT.md` 表 A 门禁级别改 `P1`（原 `P0`）、表 B 记 `MOVED_OUT_OF_P0_BY_SCOPE`、P0 分母 `16` → **`15`**（原分母与裁剪依据透明披露），P1 增列 CQ-17；`WPA_DECISION_AND_BLOCKER_REGISTER.md` §4 同步；均待 Reviewer 核验 |
| `OD-WPA-04` 签署引用补正（回应 Reviewer 2026-12-26 初审） | Reviewer 指出回执仅以“方案 B”概括，未逐项引用七项搜索契约参数的 Owner 指令；核对原始会话指令，确有逐项列名句：“其余 OD-WPA-04 建议项仍按上一轮方案：MPN exact only、Brand 单选、下线 Package/Stock/Price、上游默认排序、不要求 facets、对外 limit 最大 50、不透明 cursor 安全透传。” | 在 `1630379` 之上以新提交补正（不改写 `1630379`/`6602de0`）：`WPA_UPSTREAM_CONTRACT_DECISION.md` §3 签署块改两段指令原文引用并新增七项依据对照表；登记册/准入矩阵/资源矩阵同步；新增 `REVIEW_REQUEST.md` 并纳入 `SHA256SUMS.txt` |
| 未改变事项（2026-12-25 时点记录；11 项 OD 已于 2026-12-26 签署，现状见 §6.6） | `OD-WPA-05`～`15` 仍待签（11 项，2026-12-25 时点状态）；21 份 `EC-*` 仍 `PREPARED_NOT_SENT`；`CQ-01` 仅达 `PARTIAL`（缺 `EC-DSB-01`/`EC-DSB-02` 外部确认与候选冻结），`CQ-13` 仅达 `PARTIAL`（缺 `EC-DSB-01`），`CQ-02` 条件已触发仍 `UNMET`；真实实施准入仍 `BLOCKED` / `NOT_READY_FOR_IMPLEMENTATION_APPROVAL`；`REAL_PROVIDER_IMPLEMENTATION_AUTHORIZED` 未授予；`product.read = NOT_READY`、`WP-02 = NOT_AUTHORIZED` | 不授权数据库接入/迁移/同步任务、真实 Provider 编码、部署或生产连接 |

### 6.6 2026-12-26 Owner 裁定 `OD-WPA-05`～`15` 与 EC 外发安排的回填记录（本次新提交，不改写历史提交）

| 事项 | Owner 裁定要点（原文逐字见各签署块） | 本次回填处置 |
|---|---|---|
| `OD-WPA-05`～`09`（5 项） | D1 / N1 / 情形 1～4（含无权威排序不自动选定主文档）/ B1 / P1 | `WPA_PRODUCT_IDENTITY_DECISIONS.md` §2～§6 签署块勾选并引用 Owner 原文，状态改 `OWNER_SIGNED`（2026-12-26） |
| `OD-WPA-10`、`11`、`13`、`14`（4 项） | E1 / 原则接受依赖故障方向（参数作设计约束）/ L1（仅本地规划）/ 凭证轮换与回滚原则（回滚不用 Mock） | `WPA_SECURITY_AND_ERROR_CONTRACT.md` §4/§5/§7/§8 签署块同步记录为 `OWNER_SIGNED`（2026-12-26）；未明确指定子项如实保留未勾选 |
| `OD-WPA-12` | S-B 方向（≤30s 暂作目标值，先核验 `EC-DSB-12` 再冻结正式 SLA） | `WPA_CACHE_AND_REVOCATION_REQUIREMENTS.md` §4 签署块记录 `OWNER_SIGNED`；正式 SLA 未冻结 |
| `OD-WPA-15` | G3 混合（已签安全决策按其有效范围作治理依据；Phase 0 IQ-05/09/15 须补齐签署并通过 Reviewer 验收） | `WPA_UPSTREAM_CONTRACT_DECISION.md` §6 签署块记录 `OWNER_SIGNED`；`CQ-02` Phase 0 仍未闭合 |
| 登记册 / 准入矩阵 / 资源矩阵 | — | 登记册 §1 改 15/15 `OWNER_SIGNED`；准入矩阵表 B 更新 `O` 状态（`PARTIAL` 增多但 `E` 全缺），P0 满足保持 **1/15**，`BLOCKED` 不变；资源矩阵仅 `WPR-25` 因裁定记录就绪改 `AVAILABLE`（`AVAILABLE` 14→15），WO-03 原 70 项物理资源统计不变 |
| EC 外发安排 | 第一批 11 份准备核验、条件 P0 `EC-DSB-02`、`EC-DSB-04` 单独审批、`EC-OPS-01/05` 裁剪报批、`EC-OPS-05` 按拓扑判断、7 份暂不外发 | 全部 21 份保持 `PREPARED_NOT_SENT`；新增 `reviewer_packets/20261226_WPA_EC_DISPATCH_PREPARATION.md` 逐份准备与核验记录（含 SHA-256 与独立裁剪版本报批稿，未发送） |
| 效力边界 | 规划决策与文档修订方向；不等于实施/部署/真实环境/凭据/发布授权；`G-07` 不豁免；阶段 B～F 与 `EC` 实际发送不自动授权 | 全部文档显式保留该边界，送 Reviewer 按 WP-A 自身准入规则复核 |

> 记录方式：按 `WPA_DECISION_AND_BLOCKER_REGISTER.md` §1 规则 2 在新提交中完成，父提交 `2abe413cd00d88f335bde74a5703d2597c3c0d1a`、WP-A packet 原固定基线 `2c59ddb` 及更早提交均不改写；上述记录为 Owner 会话指令引用，不是 Owner 手写签名。
