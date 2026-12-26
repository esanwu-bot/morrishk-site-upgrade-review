# Reviewer 复核请求（WP-A：OD-WPA-05～15 裁定回填、准入矩阵更新与 EC 外发准备核验）

| 项 | 值 |
|---|---|
| 请求对象 | 独立 Reviewer |
| 审查目标 | 包含本文件的提交 `HEAD`（由 `git rev-parse HEAD` 确定；其父提交为 `2abe413cd00d88f335bde74a5703d2597c3c0d1a`；历史固定提交均不改写） |
| 审核分支 | `review/20261226-dsbit-admin-02-readiness`（审核仓库 `esanwu-bot/morrishk-site-upgrade-review`；非强制 fast-forward 推送；`main` 保持 `acab0473d64dd5a4e9eac621625e04de16924584`） |
| 请求日期 | 2026-12-26 |
| 请求复核范围 | ① `OD-WPA-05`～`OD-WPA-15` 共 11 项签署块的 `OWNER_SIGNED` 回填与 Owner 2026-12-26 正式裁定 A.1～A.11 原文逐字对应、未裁定子项是否如实留白；② 规划文档与决策/阻断登记册同步更新且保留原始依据、版本及状态（C.1）；③ 准入矩阵表 B / 统计块与资源矩阵的一致性（P0 是否仍为 1/15、`CloseRule` 是否被放宽、`G-07` 是否被豁免）；④ 按 B.1～B.7 生成的 14 份独立 EC 准备/裁剪文件（21 份全覆盖分类、封面与正文分离、裁剪脱敏、双哈希、具名接收方占位与重算规则、条件触发与拓扑判断）是否准确落实且未构成发送授权；⑤ 包内 `SHA256SUMS.txt` 与 EC 目录 `SHA256SUMS.txt` 的一致性 |
| 明确不请求事项 | **不请求确认或授予任何 `EC-*` 的实际发送授权**（14 份均为未填具名接收方的占位报批/核验版本，须填入具名接收方并重算哈希后再逐份报 Owner 批准）；不请求 `OD-WPA-05`～`15` 之外的重新签署；不请求 WP-A 阶段 B～F 实施授权、真实 Provider 编码、数据库接入、真实环境/凭据操作、部署或生产发布授权；不请求豁免 `G-07` 或修改 `product.read = NOT_READY`、`WP-02 = NOT_AUTHORIZED` |

---

## 1. 提交背景与本轮工作依据

1. 前序材料：`20261226_WPA_OWNER_DECISION_AND_ADMISSION_ASSESSMENT.md`（提交 `bd81545810e2bc87c98d4bb2ff86dbbeb81039a6` 形成，经 `2abe413cd00d88f335bde74a5703d2597c3c0d1a` R1 修订）获 Reviewer `PASS_WITH_DISCLOSURE`，可作为 Owner 决策输入；Reviewer 保留的披露要求为：`EC-OPS-01`/`EC-OPS-05` 原始未裁剪函件不得直接外发，须生成独立裁剪版本、明确接收方/披露范围/脱敏、计算最终版本 SHA-256 并提交 Owner 审批。
2. Owner 于 2026-12-26 在会话中出具正式《Owner 对 WP-A 决策建议及 EC 外发安排的裁定》（A 节 11 条 OD 裁定、B 节 7 条 EC 外发安排、C 节 5 条后续工作），并明确：**以上为规划方向和相应文档修订的裁定，不等于实施、部署、真实环境操作、凭证配置或生产发布授权；外部函件发送仍按 B 节逐份审批**。
3. 本提交在 `2abe413` 之上以**新提交**完成 C.1～C.3 要求的文档回填与送审，不改写 `2abe413`、`2c59ddb25d661d623a0af5a672a59f6fcc303b58`、`6602de0` 等历史提交。按 Owner 既有规则“改动审核都是要推送的……直接改动 commit 和 push 送审”，本次仅将 WP-A 相关改动 commit 并非强制 push 至审核分支（分支上的 `OD-WPA-05`～`15` 裁定回填与此前 `dsbit-admin` 已推送提交共用该审核分支）。

---

## 2. 提交链（固定提交级）

| 提交 | 说明 |
|---|---|
| `6602de003ab739ef100e1eb20b6016478d859ab1` | WP-A 固定交付提交（Reviewer `PASS_WITH_DISCLOSURE`；Owner `OWNER_ACCEPTED` 材料交付验收；不改写） |
| `163037972d55fe9b303b68adb852dada6e7dd4d6` / `2c59ddb25d661d623a0af5a672a59f6fcc303b58` | 记录 `OD-WPA-01`～`04` 裁定并补正 `OD-WPA-04` 七项搜索参数引用（不改写） |
| `bd81545810e2bc87c98d4bb2ff86dbbeb81039a6` / `2abe413cd00d88f335bde74a5703d2597c3c0d1a` | Owner 决策与准入评估材料及其 R1 修订（本提交的直接父提交为 `2abe413`；不改写） |
| 本文件所在提交 `HEAD` | 记录 `OD-WPA-05`～`15` 裁定、同步登记册/准入矩阵/资源矩阵/规划建议，新增 14 份 EC 准备文件与核验登记，更新本复核请求与 `SHA256SUMS.txt` |

---

## 3. 11 项 OD 签署块与 Owner 裁定 A 节逐字对应（重点复核项 ①）

各 OD 完整签署块位置：`OD-WPA-05`～`09` 在 `WPA_PRODUCT_IDENTITY_DECISIONS.md` §2～§6；`OD-WPA-10`/`11`/`13`/`14` 在 `WPA_SECURITY_AND_ERROR_CONTRACT.md` §4/§5/§7/§8；`OD-WPA-12` 在 `WPA_CACHE_AND_REVOCATION_REQUIREMENTS.md` §4；`OD-WPA-15` 在 `WPA_UPSTREAM_CONTRACT_DECISION.md` §6。每块 `Owner Signature / 明确指令引用` 均为下表逐字原文：

| OD | 勾选结果摘要 | 未裁定/待验证子项（如实留白或未勾选） | Owner 2026-12-26 裁定原文（逐字引用） |
|---|---|---|---|
| `OD-WPA-05` | D1；多 Brand 返回候选；保留旧链接兼容 | 具体重定向/候选页形态留后续设计 | “OD-WPA-05：接受 D1。详情定位采用 `mpn + brand` 参数；多 Brand 情形返回候选，并保留旧链接兼容要求。” |
| `OD-WPA-06` | N1 | 非法/空 MPN 输入边界待 `EC-DSB-06` 明确 | “OD-WPA-06：接受 N1。采用 `EC-DSB-06` 规范，实行单一版本化实现，并保留 `mpn_raw`。” |
| `OD-WPA-07` | 情形 1～4 处理原则；附加“无可靠权威排序不自动选定主文档”；同意后续修订 SYN-012 相关规划文档 | 不以 `document_id` 字典序兜底；本次未修改上游数据；未擅自改写上游 SYN-012 文件（仅同意后续按决定修订规划文档） | “OD-WPA-07：接受情形 1～4 的处理原则。无可靠上游权威排序依据时，不自动选定主文档；同意后续按本决定修订 SYN-012 相关规划文档。此项不构成上游数据修改或实施授权。” |
| `OD-WPA-08` | B1（首期纯询价制、不展示未经确认的价格和库存、不用 Mock 补齐） | 展示字段真源选定列未逐项指定（保持未勾选） | “OD-WPA-08：接受 B1。首期采用纯询价制，不展示未经确认的价格和库存，不使用 Mock 或虚构数据补齐。” |
| `OD-WPA-09` | P1（三重门 + 纵深二次过滤、公开枚举仅 `CONFIRMED`、最小 scope） | 唯一公开上游发布态取值待 `EC-DSB-07` 对齐，不预填 | “OD-WPA-09：接受 P1。采用三重门及纵深二次过滤；公开枚举仅允许 `CONFIRMED`；scope 按公开读取的最小必要原则配置。” |
| `OD-WPA-10` | E1（含建议状态码映射方向） | 附加“不泄露不必要的内部资源信息” | “OD-WPA-10：接受 E1。按建议的状态码映射方向处理，并确保不泄露不必要的内部资源信息。” |
| `OD-WPA-11` | 原则接受依赖故障方向；5000ms 预算与最多 1 次重试作设计约束；过渡兼容不成长期模糊契约 | 单次连接/读超时、熔断阈值与窗口、单飞细节留待验证冻结 | “OD-WPA-11：原则接受所提依赖故障处理方向。5000ms 预算、最多一次重试及熔断参数先作为设计约束，须结合端到端耗时和故障放大风险验证后再冻结；过渡兼容行为不得成为长期不明确的契约。” |
| `OD-WPA-12` | S-B 方向；≤30s 暂作目标值；fail-closed `50301` | 正式 SLA 待核验 `EC-DSB-12` 后冻结；轮询 worker 未单独批准；sitemap/残余窗口风险待随正式 SLA 确认 | “OD-WPA-12：接受 S-B 方向。≤30s 暂作为目标值，先取得并核验 `EC-DSB-12` 相关事实，再冻结正式 SLA；如验证结果不足以支持该目标，应重新提交 Owner 裁定。” |
| `OD-WPA-13` | L1；三方逐字一致；仅本地环境规划 | 不代表已完成服务配置或部署 | “OD-WPA-13：接受 L1。本地 Keycloak 地址、TTL 自适应、文档纠正及三方逐字一致按建议处理。本决定仅确定本地环境规划，不代表已完成服务配置或部署。” |
| `OD-WPA-14` | 凭证轮换与回滚原则；生产回滚禁用 Mock | 存储介质选型、非生产 Secret 细节确认、三限制确认与默认窗口未勾选（须在环境设计中明确并验证） | “OD-WPA-14：接受建议的凭证轮换与回滚原则。具体执行步骤、恢复能力和非生产限制须在相应环境设计中明确并验证；回滚不得使用 Mock。” |
| `OD-WPA-15` | G3 混合方案 | 效力顺序清单文件与哈希未另行指定；Phase 0 IQ-05/09/15 仍须补齐签署并通过 Reviewer 验收 | “OD-WPA-15：接受 G3 混合方案。已签署的安全决策按其有效范围作为治理依据；Phase 0 的 IQ-05、IQ-09、IQ-15 仍须补齐签署并通过 Reviewer 验收。” |

> 治理披露：上述签署均为按登记册 §1 规则 2 记录的 **Owner 会话指令引用**（含日期 2026-12-26），**不是 Owner 手写签名**，Git 提交亦未做 GPG/SSH 签名（与前次披露一致）。C.1 要求“保留原始依据、版本及状态”：各文档原选项分析、原始确认函正文与 `WPA_EXTERNAL_CONFIRMATION_REGISTER.md` 状态标签均保留；`WPA_TARGET_SYSTEM_DECISION.md` 仅同步了全包 15/15 已签后的红线说明文字（不改 `OD-WPA-01`/`02` 签署块）。

---

## 4. 准入矩阵与 CQ 状态一致性（重点复核项 ②）

- **统计不变量**：P0 分母 **15**（`CQ-17` 已按 `OD-WPA-04` 方案 B 以 X 记 `MOVED_OUT_OF_P0_BY_SCOPE`，原分母 16→15），满足 **1/15**（仅 `CQ-21` `MET_O_ONLY`），其余 **14** 项 `UNMET`；条件 P0 `CQ-02` 已触发仍 `UNMET`；`CQ-22` 为 P1 `OPEN`（G3 治理原则 O 具备但授权维护人状态更新 `E` 未提供，标 `PARTIAL`）。
- **`O` 具备但 `E` 全缺**：`OD-WPA-05`～`15` 签署只改变 `O`（且部分仅为 `O` 部分具备/方向具备/原则接受），21 份 `EC` 仍为 `PREPARED_NOT_SENT`（0 外发、0 回复），因此 `O_AND_E` 项全部不能判 `MET`。请核对 `WPA_IMPLEMENTATION_ENTRY_ASSESSMENT.md` 表 B 各行与表 A `CloseRule` 一致、`PARTIAL` 未计入 `MET`。
- **条件依赖未被误改**：
  - `CQ-20` 的 `CloseRule` 仍要求 `E(EC-DSB-03/EC-OPS-01)`；`EC-OPS-05` 仅按最终环境拓扑（Q10c/公网/共享拓扑）需要时才纳入外发，但 `CloseRule` 本身未放松。
  - `CQ-02` 因 `OD-WPA-03` 选 U2 条件已触发，`OD-WPA-15` G3 不免除 Phase 0 IQ-05/09/15 补齐签署与 Reviewer 验收。
- **资源矩阵**：56 项 `WPR-*` 重算为 `AVAILABLE` 15 / `MISSING` 19 / `NEEDS_CONFIRMATION` 15 / `NOT_AUTHORIZED` 7（仅 `WPR-25` 因本地偏差裁定记录签署由 `NEEDS_CONFIRMATION` 转 `AVAILABLE`，16→15；`WPR-02` 文本同步）。`AVAILABLE` 仅指纸面记录可用，不等于配置完成或实施/部署授权；WO-03 原 70 项物理资源统计未变。

---

## 5. EC 外发准备与核验安排核查指引（重点复核项 ③）

详细登记见仓库相对路径 `reviewer_packets/20261226_WPA_EC_DISPATCH_PREPARATION.md`，独立文件位于 `reviewer_packets/20261226_WPA_EC_DISPATCH/`：

1. **21 份全覆盖且无遗漏**：第一批准备与逐份审批范围 11 份（其中 `EC-DSB-02` 标注条件 P0：因选 U2 触发条件成立，但仍须逐份核验与报批后申请，非无条件必发）；`EC-DSB-04` 单独审批 1 份；`EC-OPS-01`/`EC-OPS-05` 独立裁剪报批 2 份；暂不外发 7 份（`EC-DSB-09`/`11`/`13`、`EC-OPS-02`/`03`、`EC-PM-01`/`02`，未生成发送版本，原状态不变）。
2. **原始版本未替代、未删改**：`WPA_EXTERNAL_CONFIRMATION_REGISTER.md` §3 原始 21 份草案正文原样保留，总索引表状态列严格为单一标签 `PREPARED_NOT_SENT`（仅新增 Owner 外发安排说明行指向准备目录）。
3. **封面/正文分离与裁剪脱敏**：14 份文件均含“内部留存、不随函外发”的封面与披露/脱敏核对段，以及 `## 函件正文（外发内容）` 正文段。两份 `*_TRIMMED.md` 为重新拟定的干净外发文稿，正文不含原 C-07 数据库版本/类型询问、`5.7.44`、`MySQL`、内部个人账号名 `wuxiaoxian`（改为角色兼任披露问题）、内网全拓扑/完整防火墙全表索取；内部删除明细只写在封面。全部 14 份正文经脚本断言不含上述内部信息或内部审批措辞。
4. **双哈希与未闭合占位如实披露**：登记文档给出每份正文的完整 64 位 SHA-256 与整文件 SHA-256（复算脚本附于该文档 §4）。**当前 14 份正文均保留 `<具名接收方：待 Owner 指定具体人员>` 占位**（`EC-OPS-05` 另有选定环境占位），封面与登记均明确标为“未闭合、未获发送授权”：Owner 指定姓名（及选定环境）后必须写入正文、重算正文 SHA-256 与整文件 SHA-256，再将最终确切版本 SHA-256 报 Owner 逐份审批。
5. **`E` 充分性审查预置标准**：登记文档 §7 预置了回复归档哈希、具名/会签核对、逐 CQ `CloseRule` 子项核验（含 `OD-WPA-12` 若 ≤30s 不被支撑须重新报 Owner 裁定）、空泛回函排除及 WP-A 自身准入/Reviewer 复核流程，供后续执行。

---

## 6. 文件清单与哈希校验范围

### 6.1 WP-A packet 目录（`reviewer_packets/20261225_MORRISHK_SITE_FOUNDATION_04_WPA/`）

- 包内 `SHA256SUMS.txt` 覆盖除自身外的 **14 个文件**：`.gitattributes`、12 份主 `.md`（`NEXT_PHASE_IMPLEMENTATION_RECOMMENDATION.md`、`WPA_API_CAPABILITY_MATRIX.md`、`WPA_CACHE_AND_REVOCATION_REQUIREMENTS.md`、`WPA_DECISION_AND_BLOCKER_REGISTER.md`、`WPA_EXTERNAL_CONFIRMATION_REGISTER.md`、`WPA_IMPLEMENTATION_ENTRY_ASSESSMENT.md`、`WPA_PRODUCT_DATA_AUTHORITY_MATRIX.md`、`WPA_PRODUCT_IDENTITY_DECISIONS.md`、`WPA_RESOURCE_READINESS_MATRIX.md`、`WPA_SECURITY_AND_ERROR_CONTRACT.md`、`WPA_TARGET_SYSTEM_DECISION.md`、`WPA_UPSTREAM_CONTRACT_DECISION.md`）与 `REVIEW_REQUEST.md`。格式为 `<sha256> *<文件名>`，LF 行尾。
- 其中本轮修改 11 个文件（10 份既有文档 `.md` + 本 `REVIEW_REQUEST.md`），`WPA_API_CAPABILITY_MATRIX.md`、`WPA_PRODUCT_DATA_AUTHORITY_MATRIX.md` 与 `.gitattributes` 未改动但继续纳入哈希覆盖；另顺手补齐了 `NEXT_PHASE_IMPLEMENTATION_RECOMMENDATION.md` 时点 6 表格原先缺失的第 3 列表格单元（仅表格结构修正，内容不变）。

### 6.2 EC 准备目录（仓库级路径，位于 `reviewer_packets/` 下，不在 WP-A packet 目录内）

- `reviewer_packets/20261226_WPA_EC_DISPATCH_PREPARATION.md`：总登记与核验文档（不纳入 WP-A packet 内 `SHA256SUMS.txt`，避免跨目录清单混淆；其整文件哈希可在克隆后直接用 `sha256sum` 复算并与 git blob 核对）。
- `reviewer_packets/20261226_WPA_EC_DISPATCH/SHA256SUMS.txt`：覆盖其下 3 个子目录共 **14 份** `.md` 函件文件（不含自身），格式 `<sha256> *<相对 SHA256SUMS 所在目录的路径>`。

---

## 7. 建议复核命令（固定提交级）

```bash
# 1) 获取并固定审查目标提交（<HEAD-SHA> 以推送后分支实际 HEAD 为准）
git fetch origin review/20261226-dsbit-admin-02-readiness
git checkout <HEAD-SHA>

# 2) 包内哈希校验（14/14 OK）
cd reviewer_packets/20261225_MORRISHK_SITE_FOUNDATION_04_WPA
sha256sum -c SHA256SUMS.txt

# 3) EC 准备文件整文件哈希校验（14/14 OK）
cd ../..   # 回到仓库根目录（当前位于 reviewer_packets/<WP-A packet>）
cd reviewer_packets/20261226_WPA_EC_DISPATCH
sha256sum -c SHA256SUMS.txt
cd ../../..

# 4) 零 CR 与正文敏感词独立复算（在仓库根目录执行）
python - <<'PY'
import glob, hashlib
files = (glob.glob('reviewer_packets/20261225_MORRISHK_SITE_FOUNDATION_04_WPA/*')
         + glob.glob('reviewer_packets/20261226_WPA_EC_DISPATCH/*/*.md')
         + ['reviewer_packets/20261226_WPA_EC_DISPATCH_PREPARATION.md'])
files = [f for f in files if not f.endswith('SHA256SUMS.txt')]
print('CR files:', [f for f in files if b'\r' in open(f, 'rb').read()])
hits = []
for p in sorted(glob.glob('reviewer_packets/20261226_WPA_EC_DISPATCH/*/*.md')):
    t = open(p, encoding='utf-8').read()
    body = t.split('## 函件正文（外发内容）\n\n', 1)[1].split('<!-- BODY_END -->', 1)[0]
    for bad in ('wuxiaoxian', '5.7.44', 'MySQL', '不得发送', '未获发送授权', '单独审批'):
        if bad in body:
            hits.append((p, bad))
print('Body forbidden hits:', hits)
PY

# 5) 关键状态与原文核对
grep -rn "会话裁定原文（A 节第" reviewer_packets/20261225_MORRISHK_SITE_FOUNDATION_04_WPA/ | wc -l
```

> 预期：两个 `SHA256SUMS.txt` 均 14/14 OK；`CR files: []` 且 `Body forbidden hits: []`；`会话裁定原文（A 节第` 命中恰好 **11** 处（每个 OD 唯一签署块各 1 处）。注：`wuxiaoxian`/`5.7.44` 字样仅允许出现在两份 `*_TRIMMED.md` 的**封面内部裁剪说明段**（不随函外发），外发正文段零命中。EC 准备目录另附 `.gitattributes`（`* -text`）且仓库根 `.gitattributes` 已为 `* text=auto eol=lf`，双重确保 `autocrlf=true` 下保持 LF。

---

## 8. 披露与状态边界

1. 本轮仅为 Owner 规划方向裁定与 EC 外发准备/审批安排的文档回填，未向任何外部个人或团队发送邮件、消息或网络请求，未连接任何真实服务，未读取、申请或配置任何凭证。
2. 未修改 `SYN-012` 上游契约源文件或其他非本审核仓库代码/契约基线；`OD-WPA-07` 中“同意后续按本决定修订 SYN-012 相关规划文档”仅作为后续修订方向的授权记录，不在本轮执行上游数据修改。
3. 真实实施准入仍为 **`BLOCKED` / `NOT_READY_FOR_IMPLEMENTATION_APPROVAL`**；`REAL_PROVIDER_IMPLEMENTATION_AUTHORIZED` 未授予；`product.read = NOT_READY`、`WP-02 = NOT_AUTHORIZED`；候选 v1 仍为 `CANDIDATE_NOT_FROZEN`；`G-07` 外部约束继续按 WP-A 自身准入规则执行、不豁免。
4. 审查目标提交 SHA 以远端分支实际引用为准（文件无法自包含自身提交 SHA）；远端推送后将用 `git ls-remote` 核验分支 HEAD 与 `main` 未变，并在 `core.autocrlf=true` 下全新克隆复核 `SHA256SUMS.txt` 与零 CR。
