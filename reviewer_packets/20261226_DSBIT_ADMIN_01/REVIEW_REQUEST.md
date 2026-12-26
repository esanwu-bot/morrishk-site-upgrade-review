# Reviewer 复核请求（WO-DSB-ADMIN-01 规划工单修订版 v1.1 · 审批前针对性复核）

| 项 | 值 |
|---|---|
| 请求对象 | 独立 Reviewer |
| 请求性质 | **审批前针对性复核**：确认 v1.1 修订是否解决 Owner/Reviewer 2026-12-26 对 v1.0 的审阅意见，以及是否保持“仅规划、非开发授权”边界 |
| 审查目标 | 包含本文件的提交 `HEAD`（由 `git rev-parse HEAD` 确定；其父提交为 `2c59ddb25d661d623a0af5a672a59f6fcc303b58`） |
| 审核分支 | `review/20261226-dsbit-admin-planning-01`（新建独立分支，基于 `2c59ddb`，不改写 WP-A 分支及提交链） |
| 审核仓库 | `esanwu-bot/morrishk-site-upgrade-review` |
| 请求日期 | 2026-12-26 |
| 复核范围 | v1.1 对 v1.0 十项修订的逐项落实；证据分层（已确认事实 / Owner 已签决策 / 外部待确认 / 新增待决策）；`D-29` 与低置信度 MPN 的降级处理；`D-15` 引用范围；`OD-DSB-ADMIN-01` 新增待决策项；状态对照草案；`OD-WPA-04` 搜索/分类边界；执行落点与推送授权约定；授权边界是否被扩大 |
| 明确不请求事项 | 不请求批准规划执行；不请求开始 D01～D12 编写；不请求真实 Provider 实施、数据库/Keycloak/OAuth/Business API 连接、旧站 MySQL 读取、部署或修改 Morrishk 应用仓库；不请求外发 21 份 `EC-*`；不请求签署 `OD-WPA-05`～`15` |

---

## 1. 背景

1. Owner/Reviewer 2026-12-26 对 `WO-DSB-ADMIN-01` v1.0 的审阅结论为“**先修订后批准**”，要求区分既有事实、Owner 已签决策、外部待确认事项与新增待决策事项，避免把未经确认的假设固化为需求；其中 `D-29` 单租户出处与“低置信度 MPN”出处应优先处理。
2. 执行方按该意见完成修订草案 v1.1，并按 Owner 2026-12-26“推送审核仓库”指令提交至本分支供针对性复核。**本推送仅送审工单修订稿，不表示工单已获批准，也不表示规划执行已开始。**
3. 本目录当前仅包含工单修订稿与复核请求；规划交付物 D01～D12 尚未开始编写，待 Owner 批准后再执行。

---

## 2. v1.0 → v1.1 修订对照

| 序号 | 审阅意见 | v1.1 落实位置 | 处理结果 |
|---|---|---|---|
| 1 | `D-29` 单租户出处须先找到原始文件+提交 SHA+哈希，否则降级为待确认假设 | §3.2、§3.3、§3.4、§7 第 11 项、§8 | 现有审核仓库与 `icpdf-extractor` 文档未检索到 D-29 原文；已降级为“规划假设（待确认）”，不再作为既有决策引用 |
| 2 | `D-15` 仅保留脱敏原则；管理后台审计字段为新增设计 | WP-ADMIN-07、D06、§7 第 10/13 项、§11 | 补 D-15 出处（`icpdf-extractor/docs/WP02_PRODUCT_READ_LOCAL_IMPLEMENTATION.md`，commit `27e7227`，SHA-256 `da8fe392…`）；明确其仅覆盖 RS 请求级最小 JSONL 审计；管理后台审计字段属新增设计，随 `OD-DSB-ADMIN-01` 待确认 |
| 3 | 低置信度 MPN 找到 IQ-01/决策登记原文再引用，否则列为待确认业务规则 | WP-ADMIN-03、D04、§7 第 12 项、§11 | 核对 `DECISION_REGISTER.md` §2.1（IQ-01，登记状态“待签署”）：仅有 Brand 缺失/无法确认/归一冲突 → 待确认；无“低置信度”定义。已拆分为 IQ-01 已登记原则 / 候选 v1 草案 / 待确认业务规则三层 |
| 4 | WP-A 依赖编号映射，不另建平行台账 | §7 全表 | 10 项依赖逐项映射 `OD-WPA-*`/`EC-*`/`CQ-*`；新增待确认项单列第 11～13 项 |
| 5 | 新增 `OD-DSB-ADMIN-01` 待 Owner 决策项，关联 `EC-OPS-04` 与 D-15 原则 | WP-ADMIN-07、D06、§7 第 10 项、§3.4 | 已新增并标注为新增待决策事项，不假定已批准 |
| 6 | 生命周期状态模型增加内部生命周期 ↔ 候选 v1 公开状态 ↔ `identity_status` 对照草案，全部标注待确认 | WP-ADMIN-05、D03、§8 | 已要求 D03 包含三套状态口径对照草案，全部标注“待 `OD-WPA-09`/`EC-DSB-07` 确认” |
| 7 | 搜索和分类边界明确引用 `OD-WPA-04`，不重新引入分类/Package/Stock/Price 等已下线能力 | WP-ADMIN-06、D07、§8 | 已增加边界条款并逐项列出 `OD-WPA-04` 已签范围；禁止重新引入或写成可选/后续默认开启 |
| 8 | 执行落点：仓库、基线、新分支、目录、交付、校验、隔离；推送另需 Owner 指令 | §1.1、§6、§10 | 已按 Owner 建议写入：仓库 `esanwu-bot/morrishk-site-upgrade-review`、基线 `2c59ddb`、分支 `review/20261226-dsbit-admin-planning-01`、目录 `reviewer_packets/20261226_DSBIT_ADMIN_01/`、D01～D12+`REVIEW_REQUEST.md`+`SHA256SUMS.txt`、SHA-256 全覆盖、零 CR、WP-A packet 隔离、规划交付物推送另需 Owner 指令 |
| 9 | 审查基线应准确表述 | §1 | 注明 `2c59ddb` 结论为 `PASS_WITH_DISCLOSURE`，含 1 项非阻断披露（资源矩阵三处历史文字） |
| 10 | 把既有事实、Owner 已签决策、外部待确认、新增待决策分清楚 | §3.4、§8、D01、D12 | 新增 §3.4 四类证据分层，要求所有规划文档显式标注；D01/D12 同步要求 |

---

## 3. 文件清单（`reviewer_packets/20261226_DSBIT_ADMIN_01/`）

| 文件 | 用途 |
|---|---|
| `WO-DSB-ADMIN-01_revised_v1.1.md` | 修订后的规划工单草案（待 Owner 审批） |
| `REVIEW_REQUEST.md` | 本复核请求 |
| `.gitattributes` | `* -text`（防 CRLF 转换） |
| `SHA256SUMS.txt` | 上述 3 个文件的 SHA-256 清单（不含自身） |

---

## 4. 建议复核命令

```bash
git fetch origin review/20261226-dsbit-admin-planning-01
git checkout <HEAD-SHA>
cd reviewer_packets/20261226_DSBIT_ADMIN_01
sha256sum -c SHA256SUMS.txt
python -c "import glob;print([f for f in glob.glob('*') if b'\r' in open(f,'rb').read()])"
grep -n "D-29\|低置信度\|OD-DSB-ADMIN-01\|OD-WPA-04\|PASS_WITH_DISCLOSURE" WO-DSB-ADMIN-01_revised_v1.1.md
```

预期：3/3 哈希 OK；CR 列表为空；`D-29` 与低置信度 MPN 均以“待确认”处理，`OD-DSB-ADMIN-01` 已登记，`OD-WPA-04` 边界已写明，审查基线注明 `PASS_WITH_DISCLOSURE`。

---

## 5. 披露与状态边界

1. 本文件所在提交为工单修订稿送审，**不是** Owner 对工单的批准，也不构成 `OWNER_ACCEPTED`；工单状态仍 `PROPOSED_PENDING_OWNER_APPROVAL`，执行状态 `NOT_STARTED`，实施授权 `NOT_GRANTED`。
2. Git 提交未做 GPG/SSH 签名（仓库未强制）。
3. 审查目标提交 SHA 以远端分支实际引用为准（文件无法自包含自身提交 SHA）；`2c59ddb`、`1630379`、`6602de0` 均未改写，WP-A packet 未修改。
4. `D-29` 出处与低置信度 MPN 规则仍未确认，已如实列为待确认；`D-15` 仅引用脱敏/最小化原则；`OD-DSB-ADMIN-01` 为待 Owner 决策项。
5. 本请求不涉及 D01～D12 编写、真实编码、数据库/Keycloak/OAuth/Business API 连接、旧站 MySQL 读取、部署、EC 外发或 `OD-WPA-05`～`15` 签署。
