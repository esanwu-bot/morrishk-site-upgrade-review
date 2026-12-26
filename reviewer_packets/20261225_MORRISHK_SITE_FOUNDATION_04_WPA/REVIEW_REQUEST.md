# Reviewer 复核请求（WP-A 决策记录与准入状态 · 固定提交级）

| 项 | 值 |
|---|---|
| 请求对象 | 独立 Reviewer |
| 审查目标 | 包含本文件的提交 `HEAD`（由 `git rev-parse HEAD` 确定；其父提交为 `163037972d55fe9b303b68adb852dada6e7dd4d6`；固定交付提交 `6602de003ab739ef100e1eb20b6016478d859ab1` 未改写） |
| 审核分支 | `review/20261225-morrishk-site-foundation-04-wpa`（审核仓库 `esanwu-bot/morrishk-site-upgrade-review`；非强制 fast-forward 推送） |
| 请求日期 | 2026-12-26 |
| 请求复核范围 | `OD-WPA-01`～`OD-WPA-04` 签署块与 Owner 原始指令的逐项对应；`OD-WPA-04` 七项搜索契约参数的 Owner 指令依据；`CQ-21` 按 `O_ONLY` 关闭、`CQ-17` 按 `X` 移出 P0；决策登记册 / 准入矩阵 / 资源矩阵 / 统计表一致性；`SHA256SUMS.txt` 覆盖与一致性 |
| 明确不请求事项 | 不请求签署 `OD-WPA-05`～`OD-WPA-15`；不请求外发 21 份 `EC-*`；不请求真实 Provider 实施、数据库接入、部署或生产连接授权；不请求进入 `Ds Bit` 管理后台工单规划 |

---

## 1. 提交背景与本次补正

1. `1630379` 记录了 Owner 2026-12-25 对 `OD-WPA-01`～`OD-WPA-04` 的裁定并更新准入矩阵（父提交为固定交付提交 `6602de0`）。
2. Reviewer 2026-12-26 初审结论为“有条件通过，`OD-WPA-04` 待修正或举证”，指出：回执与签署块仅以“方案 B”概括，未逐项对应七项搜索契约参数（MPN exact only、Brand 单选、下线 Package/Stock/Price 筛选及排序、上游默认排序、不要求 facets、对外 limit 最大 50、不透明 cursor 安全透传）的 Owner 指令依据；并提示资源矩阵 `AVAILABLE` 不得误读为实施授权。
3. 执行方核对原始会话指令后确认：Owner 在 2026-12-25 同一会话中确有独立一句逐项列名指令——**“其余 OD-WPA-04 建议项仍按上一轮方案：MPN exact only、Brand 单选、下线 Package/Stock/Price、上游默认排序、不要求 facets、对外 limit 最大 50、不透明 cursor 安全透传。”** 因此七项保留 `OWNER_SIGNED`，但签署块必须改为直接引用该句，而不是以“接受方案 B”代替。
4. 本提交在 `1630379` 之上作**签署引用补正与举证**（不改写 `1630379` 与 `6602de0`）：
   - `WPA_UPSTREAM_CONTRACT_DECISION.md` §3 签署块改为两段 Owner 指令原文引用（① 方案 B 分类维度下线；② 七项搜索契约参数逐项列名），并新增七项逐项依据对照表；
   - `WPA_DECISION_AND_BLOCKER_REGISTER.md` §1 行与规则 1、`WPA_IMPLEMENTATION_ENTRY_ASSESSMENT.md` 表头/表 B/§3 补充、`WPA_RESOURCE_READINESS_MATRIX.md` 口径说明与 `WPR-02`、`NEXT_PHASE_IMPLEMENTATION_RECOMMENDATION.md` §0/§3.1/§6.5 同步同一口径；
   - 资源矩阵明确：`AVAILABLE` 仅表示纸面资源/决策记录可用，不等于取得 Provider 实施、认证配置、真实连接或部署授权，也不等于已完成配置或验证；
   - 新增本 `REVIEW_REQUEST.md` 并纳入 `SHA256SUMS.txt`。

---

## 2. 提交链（固定提交级）

| 提交 | 说明 |
|---|---|
| `6602de003ab739ef100e1eb20b6016478d859ab1` | WP-A 固定交付提交（Reviewer `PASS_WITH_DISCLOSURE`；Owner `OWNER_ACCEPTED`；不改写） |
| `163037972d55fe9b303b68adb852dada6e7dd4d6` | 记录 Owner 对 `OD-WPA-01`～`OD-WPA-04` 的裁定（父提交 `6602de0`；不改写） |
| 本文件所在提交 `HEAD` | `OD-WPA-04` 签署引用补正 + 本复核请求（父提交 `1630379`） |

---

## 3. Owner 指令原文与签署块对应（逐字引用）

| 决策 | Owner 2026-12-25 会话指令原文（逐字） | 记录位置（唯一签署块） |
|---|---|---|
| `OD-WPA-01` | “A”（对三选项的裁定）；“接受”（对 IQ-13 澄清文本的确认） | `WPA_TARGET_SYSTEM_DECISION.md` §3 |
| `OD-WPA-02` | “确认”（对“是否确认按上述六项边界选择 Mode R？”的确认） | `WPA_TARGET_SYSTEM_DECISION.md` §4 |
| `OD-WPA-03` | “确认”（对“记录为 OD-WPA-03：Owner 选择 Option U2”及 5 项决策内容的确认） | `WPA_UPSTREAM_CONTRACT_DECISION.md` §2 |
| `OD-WPA-04`（分类维度） | “Owner 已明确选择方案 B”“OD-WPA-04 的分类维度决策确定为：首版整体下线分类维度”+ 6 项范围 + 风险接受 + CQ-17 处理 | `WPA_UPSTREAM_CONTRACT_DECISION.md` §3 |
| `OD-WPA-04`（七项搜索契约参数） | “其余 OD-WPA-04 建议项仍按上一轮方案：MPN exact only、Brand 单选、下线 Package/Stock/Price、上游默认排序、不要求 facets、对外 limit 最大 50、不透明 cursor 安全透传。” | `WPA_UPSTREAM_CONTRACT_DECISION.md` §3 签署块与逐项依据对照表 |

---

## 4. `OD-WPA-04` 七项搜索契约参数逐项依据（回应初审重点）

| 项 | 搜索契约参数 | 签署块勾选内容 | Owner 指令原文依据（逐字） | 采纳方式 |
|---|---|---|---|---|
| 1 | MPN exact only | `q` 仅映射为 MPN 搜索（`mpn` + `mpn_match`，exact only），不启用 loose/前缀搜索 | “MPN exact only” | 同句逐项列名 |
| 2 | Brand 单选 | Brand 仅支持单选查询（非多选数组） | “Brand 单选” | 同句逐项列名 |
| 3 | 下线 Package/Stock/Price 筛选与排序 | `package`、`stock`、`price_min/max` 及价格/库存排序本阶段下线/隐藏 | “下线 Package/Stock/Price” | 同句逐项列名 |
| 4 | 上游默认排序 | 采用上游默认排序，不要求站点自定义排序 | “上游默认排序” | 同句逐项列名 |
| 5 | 不要求 facets | 首版不要求上游返回分面（facets） | “不要求 facets” | 同句逐项列名 |
| 6 | 对外 `limit` 最大 50 | 站点对外 `limit` 上限 50 | “对外 limit 最大 50” | 同句逐项列名 |
| 7 | 不透明 `cursor` 安全透传 | 废除 `/^synth:\d+$/` 限制，按不透明字符串安全白名单透传 | “不透明 cursor 安全透传” | 同句逐项列名；废除 `synth:` 限制是该指令在 `fd25ab5` 现状下的技术必然结果 |

> 说明：上述七项均由 Owner 同会话明确指令**逐项列名**采纳，**不是**从“方案 B”推导，也不是执行方自行添加的契约建议。其上游可提供性、参数名、取值范围与游标语义仍须 `EC-DSB-01` 书面确认；`CQ-13` 仍为 `UNMET`/`PARTIAL`（仅 O 具备、缺 E）。价格/库存**字段本身**的展示与权威来源仍由 `OD-WPA-08` 决定，不因本表而下线。

---

## 5. `CQ-21` 关闭依据（对照登记册原始 `CloseRule`）

- **表 A 原始 `CloseRule`（逐字）**：`O(OD-WPA-01 明确选定目标系统/宿主代码库 Option A/B/C + OD-WPA-02 数据获取模式 Mode R/S/H 与之自洽 + 书面澄清与 IQ-13 的关系（选 A 须说明相对 IQ-13 的过渡定位与边界）)`；`close_mode = O_ONLY`；不适用 `X`（必须选定宿主）；底线 `BL-11`。
- **证据**：
  1. `OD-WPA-01` = Option A + 接受 IQ-13 澄清（`WPA_TARGET_SYSTEM_DECISION.md` §3 签署块，Owner 指令原文“A”“接受”）；
  2. `OD-WPA-02` = Mode R + 六项边界（同文件 §4 签署块，Owner 指令原文“确认”）；
  3. 自洽性：Option A（无 DB 的 Yii2 `/api/v1` 过渡 BFF，不接旧站 MySQL）与 Mode R（无业务库实时拉取 + 短期缓存）架构一致；
  4. 选 A 的 IQ-13 边界澄清已按 `CloseRule` 写入签署块：“IQ-13 中‘旧站不再作为目标系统’，是指不再以旧站 MySQL 和旧商品主数据作为新平台产品数据的目标存储及权威来源；不排斥当前 Yii2 /api/v1 作为无状态、过渡期的新平台产品读取 BFF/API 接入层。该 API 层不得因此获得旧站商品数据库的读取或写入授权。”；
  5. `BL-11`：签署块逐字引用 Owner 指令原文与日期，非代签。
- **结论**：`CQ-21` 记 `CLOSED_MET`（`MET_O_ONLY`）。**该 `MET` 仅表示内部 Owner 决策闭合，不代表 Ds Bit 外部确认、候选契约冻结、接口可用或真实实施授权。**

---

## 6. `CQ-17` 与统计口径

- `CQ-17` 按 `OD-WPA-04` 方案 B 的 `X`（下线清单 + 替代方案 + 风险接受）记 `MOVED_OUT_OF_P0_BY_SCOPE`：从 P0 分母移出（16 → 15），转 P1 后续待办，**不计入 `MET` 分子**。
- 当前统计：P0 分母 **15**、满足 **1/15**（仅 `CQ-21`）；P1 5 项（含 `CQ-17`）、P2 1 项均未闭合；`CQ-01`/`CQ-13` 为 `PARTIAL`（O 已具备，缺 E）；`CQ-02` 因选 Option U2 条件已触发仍 `UNMET`。
- 其余 **11 项 `OD`** 仍为 `PROPOSED_PENDING_OWNER_SIGNATURE`；**21 份 `EC-*`** 仍为 `PREPARED_NOT_SENT`（0 外发、0 回复）。
- 资源矩阵：`WPR-03`、`WPR-04` 为 `AVAILABLE` 仅指“已签署的 Owner 决策记录”纸面就绪；统计 `AVAILABLE 14 / MISSING 19 / NEEDS_CONFIRMATION 16 / NOT_AUTHORIZED 7`（56 项 WPR）；WO-03 原 70 项物理资源统计不变。

---

## 7. 文件清单（均位于 `reviewer_packets/20261225_MORRISHK_SITE_FOUNDATION_04_WPA/`）

| 文件 | 用途 |
|---|---|
| `WPA_DECISION_AND_BLOCKER_REGISTER.md` | 决策与阻断项总登记册（15 OD 状态、21 EC 状态、CQ 追踪矩阵、组合约束） |
| `WPA_IMPLEMENTATION_ENTRY_ASSESSMENT.md` | 实施准入矩阵（表 A `CloseRule`、表 B 判定、统计块） |
| `WPA_TARGET_SYSTEM_DECISION.md` | `OD-WPA-01`、`OD-WPA-02` 决策记录与签署块 |
| `WPA_UPSTREAM_CONTRACT_DECISION.md` | `OD-WPA-03`、`OD-WPA-04` 决策记录、签署块与七项逐项依据对照表 |
| `WPA_RESOURCE_READINESS_MATRIX.md` | 资源就绪矩阵（56 项 `WPR-*`）与 `AVAILABLE` 口径说明 |
| `NEXT_PHASE_IMPLEMENTATION_RECOMMENDATION.md` | 后续实施建议与 §6.5 回填记录 |
| `WPA_EXTERNAL_CONFIRMATION_REGISTER.md` | 21 份 `EC-*` 确认函（全部 `PREPARED_NOT_SENT`） |
| `WPA_API_CAPABILITY_MATRIX.md` | API 能力三层对照 |
| `WPA_PRODUCT_IDENTITY_DECISIONS.md` | 身份决策（`OD-WPA-05`～`09` 等） |
| `WPA_PRODUCT_DATA_AUTHORITY_MATRIX.md` | 产品数据权威矩阵 |
| `WPA_SECURITY_AND_ERROR_CONTRACT.md` | 安全与错误契约 |
| `WPA_CACHE_AND_REVOCATION_REQUIREMENTS.md` | 缓存与撤回要求 |
| `REVIEW_REQUEST.md` | 本复核请求 |
| `.gitattributes` | `* -text`（防 CRLF 转换） |
| `SHA256SUMS.txt` | 除自身外全部 14 个文件的 SHA-256 清单 |

---

## 8. 建议复核命令（固定提交级）

```bash
# 1) 获取并固定审查目标提交
git fetch origin review/20261225-morrishk-site-foundation-04-wpa
git checkout <HEAD-SHA>

# 2) 哈希校验（在包目录内）
cd reviewer_packets/20261225_MORRISHK_SITE_FOUNDATION_04_WPA
sha256sum -c SHA256SUMS.txt

# 3) 零 CR 校验（autocrlf=true 检出后）
python -c "import glob;print([f for f in glob.glob('*') if b'\r' in open(f,'rb').read()])"

# 4) 关键状态核对
grep -n "OWNER_SIGNED\|PROPOSED_PENDING_OWNER_SIGNATURE" WPA_DECISION_AND_BLOCKER_REGISTER.md
grep -n "CQ-21\|CQ-17" WPA_IMPLEMENTATION_ENTRY_ASSESSMENT.md
grep -n "其余 OD-WPA-04 建议项仍按上一轮方案" WPA_UPSTREAM_CONTRACT_DECISION.md
```

预期：`SHA256SUMS.txt` 14/14 OK（不含自身）；CR 列表为空；登记册 4 项 `OWNER_SIGNED` / 11 项待签；准入矩阵 P0 分母 15、`MET` 仅 `CQ-21`、`MOVED_OUT_OF_P0_BY_SCOPE` 仅 `CQ-17`；`WPA_UPSTREAM_CONTRACT_DECISION.md` 命中七项指令原文引用。

---

## 9. 披露与状态边界

1. 本提交为 Owner 会话指令引用记录，**不是 Owner 手写签名**；Git 提交未做 GPG/SSH 签名（仓库未强制），与前次披露一致。
2. 审查目标提交 SHA 以远端分支实际引用为准（文件无法自包含自身提交 SHA）；`6602de0` 与 `1630379` 均未改写。
3. 真实实施准入仍为 **`BLOCKED` / `NOT_READY_FOR_IMPLEMENTATION_APPROVAL`**；`REAL_PROVIDER_IMPLEMENTATION_AUTHORIZED` 未授予；`product.read = NOT_READY`、`WP-02 = NOT_AUTHORIZED`；候选 v1 仍为 `CANDIDATE_NOT_FROZEN`，冻结前不得视为已生效接口。
4. `WPR-03`/`WPR-04` 的 `AVAILABLE` 不转化为 Provider、认证、真实连接或部署授权，也不表示相关资源已完成配置或验证。
5. 本请求不涉及 `OD-WPA-05`～`OD-WPA-15`、`EC-*` 外发、真实 Provider 编码、数据库接入、部署或生产连接。
