# OD 签署块逐字摘录（来源：本审核仓库分支 review/20261226-dsbit-admin-02-readiness）

说明：以下为 canonical 仓库文件的逐行原样摘录（`git show HEAD:<path>` 原始字节），仅为阅读便利；正式核验请直接读取同一仓库对应 commit 的文件路径与 Git blob。

## 各文件 Git 对象身份

| 仓库内相对路径 | HEAD 上的 Git blob SHA-1 | 整文件 SHA-256 |
| --- | --- | --- |
| `reviewer_packets/20261225_MORRISHK_SITE_FOUNDATION_04_WPA/WPA_UPSTREAM_CONTRACT_DECISION.md` | `8dfbfeb3e65305d938237c697d00e3752e816194` | `0dd70dbadf363ae840e40ce98c2f4727075f56ce65d876d8b3d3d5100d7c9ce8` |
| `reviewer_packets/20261225_MORRISHK_SITE_FOUNDATION_04_WPA/WPA_PRODUCT_IDENTITY_DECISIONS.md` | `ef2f79d48b052c1652eff5bb9ca6afaeeffb88f4` | `2fa003f65668f3a16c91be6f6ebcc5a0a3d37513b2b3f498ab5dd585087fc45c` |
| `reviewer_packets/20261225_MORRISHK_SITE_FOUNDATION_04_WPA/WPA_SECURITY_AND_ERROR_CONTRACT.md` | `e214603fc2629ba4e8c1f348c337425f13f1af3f` | `5669341b4972d30334783ef489697c9a7ce801a5d7b520b90b2c2e9a0c313236` |
| `reviewer_packets/20261225_MORRISHK_SITE_FOUNDATION_04_WPA/WPA_DECISION_AND_BLOCKER_REGISTER.md` | `b883177a4e102f450ea62bd9e70c4803ad0dac9f` | `ab1738e2832f7bd26d78194efc3f21490f30851995ebbf24698a9a281239b72a` |
| `reviewer_packets/20261225_MORRISHK_SITE_FOUNDATION_04_WPA/WPA_IMPLEMENTATION_ENTRY_ASSESSMENT.md` | `9ed274f9798910d7d08ae8f9d0c2c7abae4aac79` | `df65437ee5a980b76c3ec030d96eb4dbfe10fe630e49578c063a41d06aec04e4` |

## OD-WPA-04 签署块（含不透明游标逐项）
文件 `reviewer_packets/20261225_MORRISHK_SITE_FOUNDATION_04_WPA/WPA_UPSTREAM_CONTRACT_DECISION.md`（`8dfbfeb3e65305d938237c697d00e3752e816194`）第 83–101 行：

```text
L83: ### Owner 签署块
L84: 
L85: ```text
L86: Decision ID: OD-WPA-04
L87: Decision（逐项勾选处置）：
L88: 1. q 参数定位：[x] 仅映射为 MPN 搜索（mpn + mpn_match，exact only）   [ ] 由本地库支持泛关键词   [ ] 其他：______
L89: 2. MPN 模糊/前缀搜索（IQ-20）：[ ] 支持（待 EC-PM-02 裁定与上游 loose 定义）   [x] 仅 exact
L90: 3. 本阶段分类维度（category 筛选 / 首页分类区 / CQ-17 是否升 P0）：
L91:    [ ] 保留（则 CQ-17 按 P0 阻断处理，需映射表与 EC-PM-01/EC-DSB-13）
L92:    [x] 本阶段下线/隐藏（方案 B：首版整体下线分类维度 → CQ-17 按 X 记 MOVED_OUT_OF_P0_BY_SCOPE，移出 P0 分母并转 P1 后续待办；附风险接受：首版接受分类导航和分类检索缺失造成的产品发现能力下降，以及相应 SEO 和用户体验影响；分类能力保留为后续阶段事项，不以隐藏前端控件的方式掩盖尚未实现的接口能力）
L93: 4. package / stock / price_min_max / price·stock sort： [ ] 保留（依赖本地库或上游扩展）  [x] 本阶段下线/隐藏
L94: 5. limit 上限：50（对外最大 50）；上游游标：废除 synth: 白名单，按不透明字符串安全透传 [x] 同意 [ ] 调整：____
L95: 6. 排序与分面： [x] 上游默认排序，不要求 facets； [x] Brand 单选查询
L96: Owner Signature / 明确指令引用（Owner 2026-12-25 会话指令原文，分两段）：
L97:   ① 分类维度下线（对应第 3 项及 CQ-17 裁剪）：“Owner 已明确选择方案 B”“OD-WPA-04 的分类维度决策确定为：首版整体下线分类维度”+ 下列 6 项范围、风险接受与 CQ-17 处理；
L98:   ② 其余搜索契约参数（对应第 1、2、4、5、6 项）：“其余 OD-WPA-04 建议项仍按上一轮方案：MPN exact only、Brand 单选、下线 Package/Stock/Price、上游默认排序、不要求 facets、对外 limit 最大 50、不透明 cursor 安全透传。”
L99:   说明：第 1、2、4、5、6 项的依据是上述②的逐项列名指令，不是从“方案 B”推导；第 3 项依据①。
L100: Date: 2026-12-25
L101: ```
```

## OD-WPA-05 签署块
文件 `reviewer_packets/20261225_MORRISHK_SITE_FOUNDATION_04_WPA/WPA_PRODUCT_IDENTITY_DECISIONS.md`（`ef2f79d48b052c1652eff5bb9ca6afaeeffb88f4`）第 49–58 行：

```text
L49: ### Owner 签署块
L50: 
L51: ```text
L52: Decision ID: OD-WPA-05
L53: Decision: [x] Option D1（mpn + brand 参数）   [ ] Option D2（品牌段路径/slug）   [ ] Option D4（业务键定位）   [ ] Option D3   [ ] 其他
L54: 无 brand 参数且命中多个 Brand 时的站点行为： [x] 返回品牌候选列表（HTTP 码建议 200 特定 type 或 409，结合 OD-WPA-10 定） [ ] 其他：____
L55: 旧 /models/{mpn} 链接兼容策略（重定向 / 候选页 / 404）：保留旧链接兼容要求（Owner 裁定“并保留旧链接兼容要求”；具体重定向/候选页形态由后续实施工单在满足旧链接兼容的前提下设计，本次未指定单一形态）
L56: Owner Signature / 明确指令引用：Owner 2026-12-26 会话裁定原文（A 节第 1 条）：“OD-WPA-05：接受 D1。详情定位采用 `mpn + brand` 参数；多 Brand 情形返回候选，并保留旧链接兼容要求。”
L57: Date: 2026-12-26
L58: ```
```

## OD-WPA-07 签署块
文件 `reviewer_packets/20261225_MORRISHK_SITE_FOUNDATION_04_WPA/WPA_PRODUCT_IDENTITY_DECISIONS.md`（`ef2f79d48b052c1652eff5bb9ca6afaeeffb88f4`）第 119–134 行：

```text
L119: ### Owner 签署块
L120: 
L121: ```text
L122: Decision ID: OD-WPA-07
L123: Decision（对上述情形 1～4 的规则确认）：
L124: 情形 1（同业务键多 document_id）：[x] 按建议优先级选主文档并保留其余文档关联   [ ] 固定取首条（上游须保证排序）   [ ] 其他：____
L125:   Owner 附加限制（2026-12-26）：无可靠上游权威排序依据时，不自动选定主文档（不采用 document_id 字典序作为自动选定主文档的兜底；保留多文档关联但暂不选定主文档，待上游补充权威排序规则或 Owner 明确接受展示风险后再决定）
L126: 情形 2（同 mpn_norm+brand_norm 不同业务键）：[x] 整组 fail-closed 不公开并告警（详情/搜索均不公开）
L127: 情形 3（同 MPN 不同 Brand）：[x] 视为独立产品按 OD-WPA-05 定位
L128: 情形 4（上游跨表冲突空体 500）：[x] 按上游 5xx 故障 fail-closed（50301），不公开
L129: 授权在后续获批实施工单中修订 ProductLocator 与 SYN-012 测试预期：
L130:   [x] 批准上述修订方向   [ ] 暂不批准（保持剔除，但须接受正常产品可能 404 的后果）
L131:   （Owner 裁定原文：“同意后续按本决定修订 SYN-012 相关规划文档。此项不构成上游数据修改或实施授权。”）
L132: Owner Signature / 明确指令引用：Owner 2026-12-26 会话裁定原文（A 节第 3 条）：“OD-WPA-07：接受情形 1～4 的处理原则。无可靠上游权威排序依据时，不自动选定主文档；同意后续按本决定修订 SYN-012 相关规划文档。此项不构成上游数据修改或实施授权。”
L133: Date: 2026-12-26
L134: ```
```

## OD-WPA-08 签署块
文件 `reviewer_packets/20261225_MORRISHK_SITE_FOUNDATION_04_WPA/WPA_PRODUCT_IDENTITY_DECISIONS.md`（`ef2f79d48b052c1652eff5bb9ca6afaeeffb88f4`）第 167–177 行：

```text
L167: ### Owner 签署块
L168: 
L169: ```text
L170: Decision ID: OD-WPA-08
L171: 商业模式选择：[x] Option B1（统一询价制 inquiry_only，不展示价格，库存不伪造）   [ ] Option B2（接本地/ERP，注明来源系统与接口文档位置：______）   [ ] Option B3（要求 Ds Bit 扩展，以 EC-DSB-07 回复为准）
L172: 各展示字段真源确认方式：[ ] 批准采用《WPA_PRODUCT_DATA_AUTHORITY_MATRIX.md》§3 最终选定列（Owner 在该表选定后签字/指令确认）  [ ] 另附字段映射裁定文件：______
L173:   （本次裁定未逐项指定展示字段真源选定列，保留待 Owner 逐字段确认/以 `EC-DSB-07` 回复为依据回填；不得由 B1 推定为已选定）
L174: synthetic 与 data_source 语义：[x] 真实数据 synthetic 恒 false；data_source 明确标识真实来源（如 dsbit_product_read 或上游最终名），前端/JSON-LD 不显示“合成”标记（依据裁定“不使用 Mock 或虚构数据补齐”）
L175: Owner Signature / 明确指令引用：Owner 2026-12-26 会话裁定原文（A 节第 4 条）：“OD-WPA-08：接受 B1。首期采用纯询价制，不展示未经确认的价格和库存，不使用 Mock 或虚构数据补齐。”
L176: Date: 2026-12-26
L177: ```
```

## OD-WPA-10 签署块
文件 `reviewer_packets/20261225_MORRISHK_SITE_FOUNDATION_04_WPA/WPA_SECURITY_AND_ERROR_CONTRACT.md`（`e214603fc2629ba4e8c1f348c337425f13f1af3f`）第 130–145 行：

```text
L130: ### Owner 签署块
L131: 
L132: ```text
L133: Decision ID: OD-WPA-10
L134: Decision: [x] Option E1（区分不存在 404 与故障/配置事故 503，403(a) 强制 503+专属告警）
L135:           [ ] Option E2（沿用当前上游异常统一 503）   [ ] 按下方逐项自定义
L136: 逐项确认：
L137: 1. v4 403(b)（不存在/不可见）→ 对外：[x] 404 / 40401   [ ] 503 / 50301
L138: 2. 候选 40302（未发布）/ 410（撤回）（若适用）→ 对外：[x] 统一 404 / 40401（对外防枚举）   [ ] 410   [ ] 503
L139: 3. 上游 429 → 对外：[x] 503 / 50301   [ ] 429 + Retry-After（需同步更新站点 OpenAPI）
L140: 4. 403(a)、401 重试后仍失败、空体 500/5xx、超时 → 对外 503 / 50301，且绝不回退 Mock、403(a) 绝不映射 404：
L141:    [x] 确认
L142: 补充约束（Owner 裁定“确保不泄露不必要的内部资源信息”）：对外错误响应不得包含上游内部资源信息（上游 `WWW-Authenticate` 挑战头、上游 `correlation_id`、内部异常/堆栈等均不透传公网；详见 §4 对外响应头约束与 §3 日志白名单）
L143: Owner Signature / 明确指令引用：Owner 2026-12-26 会话裁定原文（A 节第 6 条）：“OD-WPA-10：接受 E1。按建议的状态码映射方向处理，并确保不泄露不必要的内部资源信息。”
L144: Date: 2026-12-26
L145: ```
```
