# WP-A EC 外发准备与逐份核验登记（2026-12-26 Owner 裁定回填 · 仅供复核与报批，未授权发送）

> **最新状态同步（2026-12-26 Owner 内部闭环规则）**：按 Owner 最新裁定，EC / issue 改为「内部 Review → Owner 确认 → PASS」内部闭环，不再以发送外部确认函或收到外部答复作为关闭前置。Priority-3 的 `EC-DSB-06`、`EC-DSB-05`、`EC-DSB-01` 三份已定稿文件已按此闭环记录为 **`PASS`**（结论、实现约束与保留交付待办见 `20261226_WPA_OWNER_DECISION_AND_ADMISSION_ASSESSMENT.md` §4.5）。**外发事实仍为 `PREPARED_NOT_SENT`（0 发送、0 回复），不虚报外部 `E`**；本目录 14 份函件文件与 `SHA256SUMS.txt` 未作任何改动。其余 18 份 EC 如后续按内部 Review 推进闭环，同样适用该规则。

| 项 | 值 |
|---|---|
| 所属工单 | `WO-MORRISHK-SITE-FOUNDATION-04`（WP-A） |
| 审核仓库 / 分支 | `esanwu-bot/morrishk-site-upgrade-review` / `review/20261226-dsbit-admin-02-readiness` |
| 父提交 | `2abe413cd00d88f335bde74a5703d2597c3c0d1a`（本登记随新提交进入仓库，不改写 `2abe413`、`2c59ddb`、`6602de0` 等历史提交） |
| 文件性质 | Owner 2026-12-26 EC 外发安排的**准备、脱敏核对与哈希登记**文档；同时供 Reviewer 复核与 Owner 后续逐份审批使用 |
| 当前发送状态 | **21/21 全部 `PREPARED_NOT_SENT`**；已外发 **0** 份、收到外部书面回复 **0** 份、`E` 充分性审查通过 **0** 项 |
| 发送授权状态 | **未获任何一份的发送授权**。§3.1 哈希表中 `EC-DSB-06`/`EC-DSB-05`/`EC-DSB-01` 三行已更新为填入接收邮箱 `esan.wu@gmail.com`（发送渠道 `Email`）后的**定稿版本哈希**（交付状态 `REPAIRED_PENDING_OWNER_APPROVAL`，外发状态仍 `PREPARED_NOT_SENT`、待逐份发送批准）；其余 11 份准备文件各行仍对应“当前占位版本”（正文接收方仍为占位符），仅作为版本核对基线。后续任何一份定稿填入接收对象并同步封面后，正文与整文件哈希均会改变，必须重算后将**最终确切版本双 SHA-256** 再逐份提交 Owner 审批 |

## 1. Owner 裁定原文（2026-12-26，B 节与 C 节逐字引用）

### B. EC 外发安排

```text
1. 同意将 `EC-DSB-01`、`02`、`03`、`05`、`06`、`07`、`08`、`10`、`12`、`EC-OPS-04` 及 `EC-DSB-14` 纳入第一批外发准备与逐份审批范围。
2. `EC-DSB-02` 仍为条件 P0，仅在其触发条件成立时申请外发，不视为无条件必发。
3. 上述函件须逐份核对最终版本、具名接收方、披露范围及脱敏内容，并提供对应 SHA-256。未核验最终版本前，不得发送。
4. `EC-DSB-04` 逐项申请、单独审批。
5. `EC-OPS-01`、`EC-OPS-05` 当前不批准原始版本外发。须先生成独立裁剪版本，明确具名接收方、披露范围和脱敏内容，计算最终版本 SHA-256，再将确切版本提交本人审批。未经该项审批，不得发送。
6. `EC-OPS-05` 是否需要外发，先根据最终环境拓扑判断；如不触发 Q10c、公网或共享拓扑条件，不要求为满足形式而外发。
7. `EC-DSB-09`、`11`、`13`、`EC-OPS-02`、`03`、`EC-PM-01`、`02` 暂不外发。

本节仅确定外发准备及审批安排，不构成对尚未逐份核验的函件版本的发送授权。
```

### C. 后续工作

```text
1. 按上述 OD 裁定更新对应决策记录和规划文档，保留原始依据、版本及状态。
2. 按实际依赖逐份准备和核验 EC，取得外部事实后进行 E 充分性审查。
3. 由 WP-A 自身流程更新准入矩阵并提交 Reviewer 复核。
4. `G-07` 仍按 WP-A 自身准入规则执行，不因本次 Owner 裁定或 Reviewer 结论而豁免。
5. WP-A 阶段 B～F 实施授权、EC 实际发送授权、真实环境操作及部署授权，均不因本决定自动产生。
**Owner 裁定范围：规划决策及文档修订方向；外部函件发送仍按本节逐份审批。**
```

### D. 接收方要求分级调整（2026-12-26 Owner 后续正式决策，修订 B.3 的接收方形式要求）

```text
- **一般 EC**：允许使用客户组织、部门或项目工作邮箱作为接收对象，不强制具名个人。
- **敏感 EC**：涉及凭据、敏感架构、安全配置或其他受限信息时，仍须确认具体授权接收人。
- **外发审批**：材料版本、披露范围、发送渠道及逐份 Owner 批准要求不变。
后续按此原则处理，不再因一般 EC 缺少具名个人接收方而阻塞准备工作。
这只是调整接收方要求，不代表任何 EC 已获发送授权。
```

执行口径说明（不改变任何 EC 权威状态、不改变已签 OD）：
1. 本节 Owner 决策补充修订 B.3 中“具名接收方”的**形式**：一般 EC 不再以“具体个人姓名”为接收方闭合条件，可用客户组织/部门/项目工作邮箱作为定稿接收对象；敏感 EC 仍须确认具体授权接收人（可以是明确指定的授权个人或经 Owner 确认的专属授权接收岗/受限邮箱，由 Owner 在逐份审批时认定）。
2. 现有 14 份准备文件（含 `batch1/` 11 份）**本次未改动正文或封面**，正文中 `<具名接收方：待 Owner 指定具体人员>` 与封面“具名接收方核验：未闭合”为旧形式下的占位状态；自本节生效起，一般 EC 的接收方**不再因此阻塞定稿准备**。待填入实际接收邮箱/授权接收对象后，须同步更新封面该行核验记录、重算正文与整文件双 SHA-256 并更新 `SHA256SUMS.txt` 和本登记 §3 表。
3. 接收方放宽为团队/部门工作邮箱，**不放宽回复侧 `E` 充分性审查**：外部回复仍须注明回复人姓名、职务/角色、日期并实质回答确认问题，空泛回函不予关闭 CQ。外发时仍严禁将封面与脱敏核验内部段一并发出（只发 `## 函件正文（外发内容）` 段）。

## 2. 21 份 `EC-*` 全覆盖分类与处置总表

> 分类覆盖 Owner B 节全部四组（11 + 1 + 2 + 7 = 21）。`EC-OPS-01`/`EC-OPS-05` 在 B 节同一第 5 条中合并规定裁剪报批要求，但 `EC-OPS-05` 另受第 6 条拓扑条件约束，故在下表分行标明。21 份原始草案均完整保留于 `reviewer_packets/20261225_MORRISHK_SITE_FOUNDATION_04_WPA/WPA_EXTERNAL_CONFIRMATION_REGISTER.md` §3，**原始正文未改写**。

| 确认编号 | 主级别 | 主要关联 CQ | 本轮处置分类 | Owner 依据 | 状态 / 与已签 OD 对齐说明 |
|---|---|---|---|---|---|
| `EC-DSB-01` | P0 | CQ-01、CQ-13 | 第一批准备与逐份审批 | B.1 | `PREPARED_NOT_SENT`；已签 U2 核心端点与方案 B 七项参数；loose/分类/facets 仅作摸底，首版不使用 |
| `EC-DSB-02` | 条件P0 | CQ-02、CQ-22 | 第一批范围（条件触发） | B.1、B.2 | `PREPARED_NOT_SENT`；OD-WPA-03 选 U2 已触发候选 v1 依赖；仍须逐份核验与报批，非无条件必发 |
| `EC-DSB-03` | P0 | CQ-03、CQ-20 | 第一批准备与逐份审批 | B.1 | `PREPARED_NOT_SENT`；OD-WPA-13 已签 L1：优先确认本地回环 URL/前缀；staging/prod 仅附前置条件方案 |
| `EC-DSB-04` | P0（书面方案） | CQ-04 | 逐项申请、单独审批 | B.4 | `PREPARED_NOT_SENT`；RS commit 基线与反代方案；本阶段不要求实际部署 |
| `EC-DSB-05` | P0 | CQ-05、CQ-07 | 第一批准备与逐份审批 | B.1 | `PREPARED_NOT_SENT`；OD-WPA-05 D1 与 OD-WPA-07：无权威排序不自动选定主文档 |
| `EC-DSB-06` | P0 | CQ-06 | 第一批准备与逐份审批 | B.1 | `PREPARED_NOT_SENT`；OD-WPA-06 N1：补充询问非法/空 MPN 边界 |
| `EC-DSB-07` | P0 | CQ-08、CQ-09、CQ-10 | 第一批准备与逐份审批 | B.1 | `PREPARED_NOT_SENT`；OD-WPA-08 B1 与 OD-WPA-09 P1：确认唯一发布枚举与身份字段 |
| `EC-DSB-08` | P0（主） | CQ-11（CQ-16） | 第一批准备与逐份审批 | B.1 | `PREPARED_NOT_SENT`；OD-WPA-10 E1：确认 `WWW-Authenticate` 不被网关改写等 |
| `EC-DSB-09` | P1 | CQ-12、CQ-14 | 暂不外发 | B.7 | `PREPARED_NOT_SENT`；维持 `PREPARED_NOT_SENT`，不准备本轮发送版本 |
| `EC-DSB-10` | P0 | CQ-18 | 第一批准备与逐份审批 | B.1 | `PREPARED_NOT_SENT`；OD-WPA-09 最小 Scope：首版不调分类接口，按已纳入端点给精确 scope |
| `EC-DSB-11` | P1（编码前） | CQ-19 | 暂不外发 | B.7 | `PREPARED_NOT_SENT`；维持 `PREPARED_NOT_SENT` |
| `EC-DSB-12` | P0 | CQ-15 | 第一批准备与逐份审批 | B.1 | `PREPARED_NOT_SENT`；OD-WPA-12 S-B：≤30s 仅目标值，须核验事实后再冻结正式 SLA |
| `EC-DSB-13` | 条件P0 | CQ-17（已移出 P0） | 暂不外发 | B.7 | `PREPARED_NOT_SENT`；`OD-WPA-04` 已下线分类维度，`CQ-17` 已 `MOVED_OUT_OF_P0_BY_SCOPE` |
| `EC-DSB-14` | P1（联调前） | 组织协同（无独立 CQ） | 第一批准备与逐份审批 | B.1 | `PREPARED_NOT_SENT`；用于取得 Ds Bit 具名对接人，辅助闭环其他函件具名接收方 |
| `EC-OPS-01` | P0 | CQ-03、CQ-19、CQ-20 | 独立裁剪版本报批（原始版不外发） | B.5 | `PREPARED_NOT_SENT`；已生成 `EC-OPS-01_TRIMMED.md`；不得用原始版本替代 |
| `EC-OPS-02` | P1 | CQ-14 | 暂不外发 | B.7 | `PREPARED_NOT_SENT`；维持 `PREPARED_NOT_SENT` |
| `EC-OPS-03` | P2 | CQ-16 | 暂不外发 | B.7 | `PREPARED_NOT_SENT`；维持 `PREPARED_NOT_SENT` |
| `EC-OPS-04` | P0（书面计划） | CQ-18（关联 OD-WPA-14） | 第一批准备与逐份审批 | B.1 | `PREPARED_NOT_SENT`；OD-WPA-09 与 OD-WPA-14：重点确认回滚恢复能力与防锁定步骤 |
| `EC-OPS-05` | P0 | CQ-20（IQ-10/IQ-22） | 独立裁剪版本 + 拓扑触发判断 | B.5、B.6 | `PREPARED_NOT_SENT`；已生成 `EC-OPS-05_TRIMMED.md`；是否外发先按最终环境拓扑判断 |
| `EC-PM-01` | 条件P0 | CQ-08（保留 technical 参数展示子项）、CQ-17 | 暂不外发 | B.7 | `PREPARED_NOT_SENT`；维持 `PREPARED_NOT_SENT`；如后续触发条件变化另行申请 |
| `EC-PM-02` | P0（搜索前置，针对模糊匹配） | CQ-13（仅 loose 模糊语义） | 暂不外发 | B.7 | `PREPARED_NOT_SENT`；`OD-WPA-04` 已限定 MPN exact only、不启用 loose，IQ-20 不触发 |

## 3. 14 份独立准备文件清单与精确 SHA-256（3 份 Priority-3 已定稿、11 份仍为占位版本）

### 3.1 第一批外发准备与逐份审批范围（11 份，目录 `reviewer_packets/20261226_WPA_EC_DISPATCH/batch1/`）

> 注：下表 `EC-DSB-01`/`05`/`06` 三行为已定稿版本（收件邮箱 `esan.wu@gmail.com`、渠道 `Email`），已删除 `EC-DSB-01` 遗留的 `（请指定具体人员）` 文字，结构与哈希按 `WO-WPA-EC-PRIORITY3-REPAIR-01` 复核。`SHA256SUMS.txt` 中标准无 `#` 行均为整文件哈希（`FILE_SHA256`），三份的正文哈希（`BODY_SHA256`）与正文字节数单列于 `# BODY_SHA256` 注释行，两者含义不同。

| 编号 | 文件相对路径（仓库根目录起） | 正文字节数 | 正文 SHA-256 | 整文件 SHA-256 |
|---|---|---:|---|---|
| `EC-DSB-01` | `reviewer_packets/20261226_WPA_EC_DISPATCH/batch1/EC-DSB-01.md` | 3248 | `782eeae34c5225434b199345102fbf7964e11f798c5f0894b448bed37be90792` | `684efcbbe42acf70edd0981f683e3c8e56894ea109e3bab579802ef59d563f22` |
| `EC-DSB-02` | `reviewer_packets/20261226_WPA_EC_DISPATCH/batch1/EC-DSB-02.md` | 2414 | `da5e1ed25b6f1e02f288c5df0b13440cdc268d5632510fca88496ff31750011c` | `188a88df8ea1d994afca2f817b0775822247fc415e5940ee92b1e7ca50d49064` |
| `EC-DSB-03` | `reviewer_packets/20261226_WPA_EC_DISPATCH/batch1/EC-DSB-03.md` | 2625 | `c367f3118d1b1f3c67cfb28f2d99ee0407f8816e6a8fe6cc9de64e63fe440b91` | `20539f14e4dddc6e4ecff3a49c7bb24ebc38e141cc9dcf764cb0491ac97b58e3` |
| `EC-DSB-05` | `reviewer_packets/20261226_WPA_EC_DISPATCH/batch1/EC-DSB-05.md` | 2612 | `fd224c8a2c1db31ac54e9b5dc719c0fea513bb8e2d725974b90ebdf36f9fb76a` | `70c5bbfd925003db161e441c0df95c3c534fadf3f3abb3168bd133cfdfba3e4b` |
| `EC-DSB-06` | `reviewer_packets/20261226_WPA_EC_DISPATCH/batch1/EC-DSB-06.md` | 1824 | `5ac3dda2f6e409bf4973d94b8d7cd28fcbb484af81238380097f89f8d2ba9c00` | `3c283fe1624d0606e9abc67654d223645dfad9af64b7f4da4a2b7105128014f7` |
| `EC-DSB-07` | `reviewer_packets/20261226_WPA_EC_DISPATCH/batch1/EC-DSB-07.md` | 2996 | `7346d31f020202ec99be68f6eb05bfcc6f8f790ad8579ec02e6e3b3ff343c2a1` | `bb56a15f1d577fe90618f6f74a20d8f7316a4f8e5a9f99c72f61e7e5f6e173ae` |
| `EC-DSB-08` | `reviewer_packets/20261226_WPA_EC_DISPATCH/batch1/EC-DSB-08.md` | 2430 | `073127f2ee296bdf55f9cac1c8da62756ba8e53ca9202d2cec67718587e97a00` | `99ad80fe37991138794b9b7acd7c05ff3ee76199091ba768a2357d497803b6fa` |
| `EC-DSB-10` | `reviewer_packets/20261226_WPA_EC_DISPATCH/batch1/EC-DSB-10.md` | 1946 | `60c73cff5636acbe98468eca60ab2838b86d090adf1c9fa56d089d6c35e81bf4` | `6419542951eac7314e271584d5193de7bbf0ed070e3730a83ef39971c5fc685b` |
| `EC-DSB-12` | `reviewer_packets/20261226_WPA_EC_DISPATCH/batch1/EC-DSB-12.md` | 2550 | `c4f3426ee45e39112400846d79a2764d64a85a813482cde6d4ae4583693da40d` | `afab92f0acb699e7ca5d381c1a17df0fc06caae8c9a7c824344a0acd5ead0b7a` |
| `EC-DSB-14` | `reviewer_packets/20261226_WPA_EC_DISPATCH/batch1/EC-DSB-14.md` | 1316 | `521ae7459033a2856f16f6c7ca2218fa48c04792d073244c8b3329cdcd97ef54` | `cacdd57d2e9fc68a8dcf6be8d614186b369bd379ef43f3feecaa3db61f51e770` |
| `EC-OPS-04` | `reviewer_packets/20261226_WPA_EC_DISPATCH/batch1/EC-OPS-04.md` | 3647 | `4abde6d40c3f45517175924173fab8e9cecd45329288c8f3c8fc8411610eae85` | `8025ea12103be5032ad60f24d8f42421d3c882e28a6357ab805b91d2163bf3ba` |

### 3.2 `EC-DSB-04` 单独审批版（1 份，目录 `separate_approval/`）

| 编号 | 文件相对路径 | 正文字节数 | 正文 SHA-256 | 整文件 SHA-256 |
|---|---|---:|---|---|
| `EC-DSB-04` | `reviewer_packets/20261226_WPA_EC_DISPATCH/separate_approval/EC-DSB-04.md` | 2525 | `7b3aac54a523de653b3cc1b2ebb294bdc6b4755527b97b177d04ed4364223cb5` | `6bc958b069ee3e7a732729ce611b08f51e908f760574127ef595c286be05167a` |

### 3.3 独立裁剪版本（2 份，目录 `trimmed_pending_approval/`；**原始版本不得替代**）

| 编号 | 文件相对路径 | 正文字节数 | 正文 SHA-256 | 整文件 SHA-256 |
|---|---|---:|---|---|
| `EC-OPS-01` | `reviewer_packets/20261226_WPA_EC_DISPATCH/trimmed_pending_approval/EC-OPS-01_TRIMMED.md` | 3066 | `cd3e74c144b5becc8ee230ed295eac48362a836a87cbe1a4b3a3b12ce3d70a41` | `dba98ed35bc399a8fc66a498f0a662171a40c21999d9b5cec64b2d6175342886` |
| `EC-OPS-05` | `reviewer_packets/20261226_WPA_EC_DISPATCH/trimmed_pending_approval/EC-OPS-05_TRIMMED.md` | 3787 | `0c91a68fb9aafc21dd6c7648bb3461a791afb09b3b816080eeb7f75e55569ef1` | `dbb5f6232957c34509fbd0cd7a2adbf16c269fcabc1346612bcd2cd65280f42c` |

> 另：`reviewer_packets/20261226_WPA_EC_DISPATCH/SHA256SUMS.txt` 汇总上述 14 个文件的**整文件 SHA-256**，可直接用 `sha256sum -c SHA256SUMS.txt` 校验（14/14 OK）。

## 4. 哈希口径与独立复算方法

每份独立函件文件分为两段：上半部分为 `## 封面与审批核验信息（内部留存，**不随函外发**）` 与 `## 披露范围与脱敏核对（内部核验记录）`（仅供内部审批/复核），分隔线后 `## 函件正文（外发内容）` 到 `<!-- BODY_END -->` 之间才是拟外发的函件正文。**外发时严禁把封面与脱敏核对段一并发出。**

- **正文 SHA-256**：取 `## 函件正文（外发内容）` + 一个空行之后的第一个字节，至 `<!-- BODY_END -->` 之前的精确 UTF-8 字节（文件统一 LF 行尾，正文末尾恰好一个 LF、无多余空行）的 SHA-256。该哈希对应**外发内容本身**。
- **整文件 SHA-256**：对整份 `.md` 文件全部字节计算的 SHA-256，用于核对封面、脱敏记录与正文未被篡改。
- **独立复算脚本**（在仓库根目录执行）：

```python
import hashlib, glob
for p in sorted(glob.glob('reviewer_packets/20261226_WPA_EC_DISPATCH/*/*.md')):
    raw = open(p, 'rb').read()
    t = raw.decode('utf-8')
    k = '## 函件正文（外发内容）\n\n'
    i = t.index(k) + len(k)
    j = t.index('<!-- BODY_END -->')
    body = t[i:j]
    assert body.endswith('\n') and not body.endswith('\n\n')
    print(p, hashlib.sha256(body.encode('utf-8')).hexdigest(), hashlib.sha256(raw).hexdigest())
```

## 5. 逐份披露范围、脱敏与裁剪核对要点

### 5.1 共性核对结果（已对全部 14 份正文执行脚本断言）

- **正文清洁性**：14 份拟外发正文均**不含**内部个人账号名 `wuxiaoxian`、不含生产数据库版本号 `5.7.44`、不含 `MySQL` 字样、不含内部审批过程措辞（`不得发送`、`未获发送授权`、`单独审批` 等仅保留在“不随函外发”的封面中）。
- **秘密与凭证红线**：14 份均不要求对方提供 `client_secret`、Access Token、私钥、JWT 或完整生产数据；均在正文显著位置声明“仅请求书面说明/确认，不要求进行配置变更”。
- **对齐已签 OD 范围**：11 份第一批 + `EC-DSB-04` 保留了原始问题实质，并在正文开头插入一段范围对齐说明（例如 `EC-DSB-01` 明确 loose/分类/facets 仅作能力摸底、首版按 `OD-WPA-04` 不使用；`EC-DSB-05` 明确无可靠权威排序不自动选定主文档；`EC-DSB-12` 明确 ≤30s 仅为目标值待核验）。

### 5.2 `EC-OPS-01` 独立裁剪版（相对原始草案的裁剪点）

- **原披露风险**：原始版本面向三环境泛化询问，并混入主机承载方归属、内网/公网/专线全拓扑枚举、完整防火墙/白名单现状与全量域名规则细节（Reviewer `PASS_WITH_DISCLOSURE` 披露项 §3.5 关注的基础设施信息外泄面）。
- **本版处理**：
  1. 将确认环境收敛为 `OD-WPA-13` L1 已裁定的**本地隔离回环环境（loopback）**及规划 Issuer `http://127.0.0.1:8081/realms/dsbit-business-api`，明确扩展至其他环境须另行书面说明。
  2. 仅保留关闭 `CQ-03`/`CQ-20`（及本地 Token 获取）必需的子项：完整入口 URL 前缀与 `/product/read/{document_id}` 映射、Issuer/JWKS/Token 端点与 `iss` 逐字一致、`WWW-Authenticate`/`Retry-After`/401/403/429/5xx 状态码与 `Authorization` 头透传、未来非本地环境白名单申请流程（仅流程）。
  3. 删除/不纳入：全量主机承载方与内网网段资产清单、完整防火墙规则全表、完整网关配置原文索取（改为询问透传规则结论）、与本地范围无关的泛化拓扑枚举；删除一切数据库版本/类型询问，个人账号名替换为角色描述。

### 5.3 `EC-OPS-05` 独立裁剪版（相对原始草案的裁剪点）

- **本版处理**：
  1. **删除原 C-07**（生产数据库版本/类型确认）及一切数据库版本/拓扑询问，正文与封面均核验不含 `5.7.44`/`MySQL`。
  2. **不无差别打包 RQ-01～09 与 C-01～08**：仅保留关闭所选环境 `CQ-20` 必需的子项——选定环境 Issuer/API URL 与 `iss` 一致性及路径映射、独立域名与 G0 排除（`dsb.0668xgwl.com` 不复用）、网络连通方向与 IQ-22 接入基线/白名单流程、响应头透传、所选 Q10c 域名 DNS/TLS 前置状态（只确认状态，禁止索取证书私钥）、安全与运维角色兼任披露。
  3. 原文中的内部人员账号标识 `wuxiaoxian` 已替换为**角色描述**（是否兼任安全与运维角色）。
  4. **除具名接收方外，本函正文还有一处待填占位**：`本次确认针对的环境：<由 Morrishk 按最终选定环境填写后随函定稿，仅列所选环境>`。须先由 Owner/执行方按最终环境拓扑选定具体环境填入，再连同具名接收方一并重算正文 SHA-256 后报批。

## 6. 发送前必须闭合的事项（未闭合前一律不得发送）

1. **接收方定稿信息填入进度（按 §1 D 分级处理）**：**`EC-DSB-06`、`EC-DSB-05`、`EC-DSB-01` 3 份已完成定稿与结构/哈希复核**（一般 EC，收件邮箱均为 `esan.wu@gmail.com`、渠道 `Email`，已清除 `请指定具体人员` 占位残留，实质问题逐字未改，封面与 `致：` 行已更新，双 SHA-256 已重算并同步 `SHA256SUMS.txt` 与本节 §3.1 表），但仍全部 `PREPARED_NOT_SENT`（交付状态 `REPAIRED_PENDING_OWNER_APPROVAL`）、**待 Owner 逐份批准实际发送**。其余 11 份准备文件正文仍为 `<具名接收方：待 Owner 指定具体人员>` 占位版本：后续定稿时一般 EC 填入客户组织/部门/项目工作邮箱即可，敏感 EC 填入具体授权接收人；填入并同步封面后同样须**重算双 SHA-256** 并更新清单与本登记 §3 表。
2. **`EC-DSB-02` 触发条件核验**：`OD-WPA-03` 已选 Option U2（依赖候选 Business API v1 的 `GET /products/search` 与 `GET /products/{product_business_key}`），因此“选用候选 v1 端点”的**条件触发条件成立**。但按 B.2，它**仍非无条件必发**：只能在 Owner 核验本函最终版本并单独批准该份发送后，才可申请外发。
3. **`EC-OPS-05` 拓扑触发判断**：按 B.6，须先确定最终环境拓扑。当前 `OD-WPA-13` L1 仅为本地回环环境规划：若最终采用本地回环方案、**不触发 Q10c、公网或共享拓扑条件**，则**不要求为满足形式而外发 `EC-OPS-05`**；若最终环境改为或包含公网入口、staging/prod Q10c 域名或共享拓扑，则触发其外发必要性，届时仍须先填定环境范围与具名接收方、重算 SHA-256 并获 Owner 对裁剪版的单独审批后方可发送。
4. **逐份发送批准**：除上述 3 份已定稿文件外，其余准备或裁剪文件的现有哈希对应“未填接收方的占位版本”；3 份已定稿文件亦须逐份获批后方可发送。任何一份实际发送前，必须向 Owner 展示填入具名接收方（及必要环境字段）后的**最终正文与最终 SHA-256**，取得 Owner 对该确切版本与具名接收方的明确发送批准（B.3/B.4/B.5）。Owner 自行复制发送，或明确授权由执行 Agent 外发后，方可在原确认登记册记录 `SENT_PENDING_RESPONSE` 及发送时间/渠道/具名接收人。
5. **`EC-OPS-01`/`EC-OPS-05` 原始版本禁令持续有效**：即使后续批准发送，也只能发送获批的**最终裁剪确切版本**，严禁使用 `WPA_EXTERNAL_CONFIRMATION_REGISTER.md` §3 的原始未裁剪文本替代。

## 7. 取得外部事实后的 `E` 充分性审查预置标准（对应 Owner C.2）

外部回复到达后，须依次完成以下步骤，**不得在收到空泛回函时直接把 CQ 改为 `MET` 或把 EC 状态改为 `CONFIRMED`**：

1. **证据归档与哈希**：将回复原件（邮件导出/签署 PDF/正式工单记录）及所附契约/规范文件保存到约定的证据目录，计算每份证据文件的 SHA-256，并在确认函登记册记录回复人姓名、角色、日期、渠道与对应外发函件的确切正文 SHA-256（确保回复确实针对已批准版本）。
2. **责任方与权限核对**：确认回复人是否为 Owner 指定的具名接收方或其正式授权代理人；涉及多角色会签（如 `EC-OPS-04`/`EC-OPS-05`/`EC-DSB-02`）时检查是否缺会签或是否触发兼任披露与补偿控制要求。
3. **对照 `CloseRule` 子项逐条核验（对照 `WPA_IMPLEMENTATION_ENTRY_ASSESSMENT.md` 表 A）**：
   - 对 `EC-DSB-01`：核实首版保留的 MPN exact、单选 Brand、上游默认排序、limit≤50、不透明 cursor 的真实上游参数名、取值范围与游标语义，以及 v1 端点清单/版本/交付计划；如上游要求不同的参数名或约束，须评估是否与 `OD-WPA-04` 冲突并回报 Owner，不可静默改写契约。
   - 对 `EC-DSB-02` 与 `OD-WPA-15` G3：核实 IQ-05/09/15 正式裁定签署、Phase 0 是否满足冻结规则（含子集冻结是否有正式规则依据）、IQ-01/02/13/21 状态同步与 Reviewer 验收；候选 v1 须取得正式冻结文件及 SHA-256（不再是 `CANDIDATE_NOT_FROZEN`）方可关闭 `CQ-02` 相关 `E`。
   - 对 `EC-DSB-12` 与 `OD-WPA-12`：核对上游真实撤回通道、索引最大延迟与可承诺 SLA；若验证结果不足以支撑 ≤30s 目标值，**必须按 Owner 裁定重新提交 Owner 裁定**，不得自行冻结 SLA。
   - 对 `EC-DSB-06`/`07`/`08`/`10`、`EC-OPS-04` 等：核对规范版本与测试向量哈希、身份/发布唯一枚举（`CONFIRMED` 对齐）、状态码与挑战头映射、最小 Scope 字符串、轮换与回滚恢复步骤及非生产限制是否明确且可验证。
   - 对 `EC-OPS-01`/`EC-OPS-05`：核对回复是否仅覆盖选定环境且满足 `CQ-03`/`CQ-20` 的 URL/前缀/`iss`/透传/拓扑条件；Q10c 若适用，检查 IQ-10/IQ-22 是否书面闭合。
4. **E 内容充分性实质审查**：按准入评估 §2.2 第 2 条，排除“原则上同意”“后续再看”等无实质承诺回函；对仍缺子项的回函如实标 `PARTIAL`，CQ 保持 `OPEN`/`UNMET`。
5. **WP-A 自身流程闭环（Owner C.3/C.4）**：只有在 `O ∧ E`（或合法 `X`）完整满足并通过底线 `BL-01`～`BL-11` 检查后，才在新提交中更新 `WPA_IMPLEMENTATION_ENTRY_ASSESSMENT.md` 表 B 与统计块，提交 Reviewer 复核。即使 P0 全部 `MET`，`G-07` 仍按 WP-A 自身准入规则执行、不因本次 Owner 裁定或 Reviewer 结论豁免；真实 Provider 实施、阶段 B～F、真实环境/凭据操作与部署仍须 Owner 另行签署专项授权文件（`HB-01`）。

## 8. 明确不请求事项与边界声明

- 本登记文件随 WP-A 新提交一并送 Reviewer 复核，**不请求 Reviewer 或 Owner 据此直接外发任何一份函件**。
- 不请求实施或部署授权，不请求数据库接入、真实环境连接、凭证申请/配置/轮换或生产发布授权。
- 不改变 `product.read = NOT_READY`、`WP-02 = NOT_AUTHORIZED`、候选 v1 `CANDIDATE_NOT_FROZEN` 及 P0 满足 **1/15**（仅 `CQ-21` `MET_O_ONLY`）的现状；WP-A 真实实施准入继续为 **`BLOCKED` / `NOT_READY_FOR_IMPLEMENTATION_APPROVAL`**。
