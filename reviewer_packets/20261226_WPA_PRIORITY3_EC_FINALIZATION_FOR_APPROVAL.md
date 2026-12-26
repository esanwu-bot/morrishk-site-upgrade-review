# 优先三份 EC 定稿送批清单（仅供 Owner 逐份决定是否批准发送，当前一律未发送）

| 项 | 值 |
|---|---|
| 定稿范围 | 仅 `EC-DSB-06`、`EC-DSB-05`、`EC-DSB-01` 三份；第一批其余 8 份及其他 10 份均未处理、未改动 |
| Owner 授权依据 | Owner 2026-12-26 指令：只定稿这三份、不改函件实质问题、不发送任何函件；三份均为**一般 EC**，实际接收邮箱均为 `esan.wu@gmail.com` |
| 定稿内容 | 仅替换正文 `致：` 行中的接收方占位符为实际接收邮箱，并同步更新封面接收方核验/状态/前置条件与内部脱敏核验中的接收方说明；**所有“请书面确认的问题”、证据附件要求与 OD 对齐块逐字未动** |
| 当前状态 | 三份均 **`PREPARED_NOT_SENT`**，**未获发送授权**；Owner 对某一份明确批准前不得发送，也不改变权威确认登记册状态 |
| WP-A 边界 | WP-A 仍 `BLOCKED`（P0 `1/15`），`G-07` 未豁免；本清单提交审批本身不改变任何 CQ/OD/EC 状态 |

## 1. 逐份送批要素汇总

| 函件 | 定稿版本文件路径（仓库根目录相对路径） | 接收对象（已写入正文） | 建议发送渠道（待 Owner 确认） | 正文字节数 | 正文 SHA-256 | 整文件 SHA-256 | 当前状态 |
|---|---|---|---|---:|---|---|---|
| `EC-DSB-06` | `reviewer_packets/20261226_WPA_EC_DISPATCH/batch1/EC-DSB-06.md` | `esan.wu@gmail.com（Ds Bit 产品规范化规则负责人）` | 客户正式邮件渠道（Email 发送至 `esan.wu@gmail.com`；具体发件账号由 Owner 发送时指定） | 1824 | `5ac3dda2f6e409bf4973d94b8d7cd28fcbb484af81238380097f89f8d2ba9c00` | `f83aa6974281e24ebbf614f14a8610dec6c4e3d12d621a85b748bcfe6d32dbaf` | `PREPARED_NOT_SENT`（待批） |
| `EC-DSB-05` | `reviewer_packets/20261226_WPA_EC_DISPATCH/batch1/EC-DSB-05.md` | `esan.wu@gmail.com（Ds Bit 产品数据模型/接口负责人）` | 客户正式邮件渠道（Email 发送至 `esan.wu@gmail.com`；具体发件账号由 Owner 发送时指定） | 2612 | `fd224c8a2c1db31ac54e9b5dc719c0fea513bb8e2d725974b90ebdf36f9fb76a` | `b78b9a95ce322fda36c98420201f372e0fa974cc3cfcf41f6762140e9c8feb24` | `PREPARED_NOT_SENT`（待批） |
| `EC-DSB-01` | `reviewer_packets/20261226_WPA_EC_DISPATCH/batch1/EC-DSB-01.md` | `esan.wu@gmail.com（Ds Bit 产品接口负责人）` | 客户正式邮件渠道（Email 发送至 `esan.wu@gmail.com`；具体发件账号由 Owner 发送时指定） | 3275 | `0e937264ac54bf25d5b782ef450679cb0e5be5cbe3d4e0b66a1b7a6718068f0c` | `089df78775cd86b287da8d793d626cff1e25de2366c82aef52c0e94fa5500deb` | `PREPARED_NOT_SENT`（待批） |

> **发送操作提示**：外发时**只能发送下方“函件正文（外发内容）”段**（即从 `# 确认函：...` 起至 `<!-- BODY_END -->` 前的文本），**严禁连同文件顶部的封面与“披露范围与脱敏核对”内部段一起发出**。若邮件客户端会改写换行（LF→CRLF）或编码，建议将实际发送的纯文本另存归档并记录实际发出文本的 SHA-256。

## 2. 逐份定稿正文全文（与磁盘文件正文段逐字节一致）

### EC-DSB-06

- 接收对象：`esan.wu@gmail.com`
- 正文字节数：`1824`
- 正文 SHA-256：`5ac3dda2f6e409bf4973d94b8d7cd28fcbb484af81238380097f89f8d2ba9c00`
- 整文件 SHA-256：`f83aa6974281e24ebbf614f14a8610dec6c4e3d12d621a85b748bcfe6d32dbaf`

以下为外发正文原文（代码块内容本身以 LF 换行、末尾单个 LF）：

```text
# 确认函：EC-DSB-06：`MpnNormalizer` 正式规范与测试向量确认

致：esan.wu@gmail.com（角色：Ds Bit 产品规范化规则负责人）　**关联 CQ**：CQ-06（P0）　**优先级**：P0

> **关联已签决策补充（2026-12-26）**：Owner 已签 `OD-WPA-06` = N1（采用本函确认的 `EC-DSB-06` 规范、站点单一版本化实现、保留 `mpn_raw`）。另请在回复中明确 **非法/空 MPN 输入的处理边界**（如不参与查询、拒绝规则），该子项在签署块中保留待本规范明确。
- **当前已有资料与缺口**：IQ-01 要求版本化 `MpnNormalizer`（`MPN-NORM-v1` 候选名），细节未定；v4 返回 `normalizer_version`；站点 `fd25ab5` 用 `strtoupper(trim())`。
- **请书面确认的问题**：
  1. 正式 `MpnNormalizer` 版本标识字符串是什么（精确值，如 `MPN-NORM-v1`）？对应规范文档位置与版本哈希是什么？
  2. 对首尾/内部空白、大小写、连接符（半角 `-`、全角 `－`、连字符 `‐`）、斜杠 `/`、加号 `+`、点号 `.`、Unicode NFKC/全半角转换、前后缀/封装后缀保留规则、空值/非法字符的处理规则分别是什么？
  3. 请提供覆盖上述规则的**标准测试向量表**（输入原始 `mpn` → 期望 `mpn_norm` 输出 + 非法输入拒绝用例），供站点实现做 100% 向量一致性测试。
- **需提供的证据附件**：版本化 Normalizer 规范文件、测试向量表（JSON/CSV/表格均可，属非秘密测试数据）。
- **对后续实施的影响**：未确认前站点无法保证 `mpn_norm` 与上游匹配，可能造成漏搜或缓存键错配（`OD-WPA-06`）。
- **责任方回复区**：版本字符串：________；规范文档位置/哈希：________；测试向量附件：________；确认人/日期：________
```

### EC-DSB-05

- 接收对象：`esan.wu@gmail.com`
- 正文字节数：`2612`
- 正文 SHA-256：`fd224c8a2c1db31ac54e9b5dc719c0fea513bb8e2d725974b90ebdf36f9fb76a`
- 整文件 SHA-256：`b78b9a95ce322fda36c98420201f372e0fa974cc3cfcf41f6762140e9c8feb24`

以下为外发正文原文（代码块内容本身以 LF 换行、末尾单个 LF）：

```text
# 确认函：EC-DSB-05：标识键关系、编码规范与多文档唯一性确认

致：esan.wu@gmail.com（角色：Ds Bit 产品数据模型/接口负责人）　**关联 CQ**：CQ-05（P0）、CQ-07（P0）　**优先级**：P0

> **关联已签决策补充（2026-12-26）**：Owner 已签 `OD-WPA-05` = D1（详情定位 `mpn + brand` 参数、多 Brand 返回候选、保留旧链接兼容）与 `OD-WPA-07`（接受情形 1～4 处理原则；**无可靠上游权威排序依据时不自动选定主文档**）。请在问题 3 回复中明确：上游是否提供**显式主文档标识或可靠权威排序依据**、`document_version` 是否具备可比版本语义及可信 `updated_at`；若均无，将按 Owner 裁定保留多文档关联但暂不自动选定主文档。
- **当前已有资料与缺口**：v4 有 `document_id`、`uid`、`pbk1`；IQ-01 方向 `(mpn_norm, brand_norm)` 唯一、多文档可同身份；候选有 `product_business_key`（`pbk1_<sha256>` 编码属设计待定）；代码跨表重复 `document_id` 触发 `ProductReadAmbiguityError` 空体 500。
- **请书面确认的问题**：
  1. `pbk1` 与 `product_business_key` 是否完全等价（字符串格式是否都带 `pbk1_` 前缀）？`uid` 与它们分别是什么关系（一对一、一对多，还是不同生命周期概念）？请给出精确定义与示例（合成示例）。
  2. `product_business_key` 的正式编码算法（输入字段、规范化版本、哈希算法、编码长度/字符集）何时冻结为正式规范？在 `brand_norm` 或 `mpn_norm` 修正时该键是否保持不变？
  3. 对同一 `(mpn_norm, brand_norm)` 存在多个来源 `document_id` 时，上游是否保证它们关联同一 `uid`/`pbk1`（或 `product_business_key`）？多份文档中主文档如何标识（或 `document_version` 比较规则是什么）？
  4. 上游如何保证同一 `document_id` 不会同时出现在 `product_documents` 与 `pending_product_records`？若发生跨表冲突，对外返回空体 500 是否为正式设计还是缺陷，修复计划是什么？
- **需提供的证据附件**：键编码规范文档（版本号 + 哈希）、多文档关系与唯一性保证书面说明（或数据库约束说明）。
- **对后续实施的影响**：决定详情 URL 定位（`OD-WPA-05`）、多文档合并/剔除规则（`OD-WPA-07`）与缓存业务键索引；未确认前无法写映射器。
- **责任方回复区**：四键关系与编码规范：________；多文档唯一性保证说明：________；跨表冲突处理结论：________；确认人/日期：________
```

### EC-DSB-01

- 接收对象：`esan.wu@gmail.com`
- 正文字节数：`3275`
- 正文 SHA-256：`0e937264ac54bf25d5b782ef450679cb0e5be5cbe3d4e0b66a1b7a6718068f0c`
- 整文件 SHA-256：`089df78775cd86b287da8d793d626cff1e25de2366c82aef52c0e94fa5500deb`

以下为外发正文原文（代码块内容本身以 LF 换行、末尾单个 LF）：

```text
# 确认函：EC-DSB-01：Ds Bit 正式提供的接口范围、版本与交付计划确认

致：esan.wu@gmail.com（角色：Ds Bit 产品接口负责人（请指定具体人员））　**关联 CQ**：CQ-01（P0）、CQ-13（P0 部分）　**优先级**：P0

> **本阶段范围与已签口径（2026-12-26 核对）**：Morrishk 已签 `OD-WPA-03` = Option U2（首版核心接口 `GET /products/search`、`GET /products/{product_business_key}`）与 `OD-WPA-04` 方案 B 及七项搜索参数（MPN exact only、Brand 单选、下线 Package/Stock/Price 筛选与排序、上游默认排序、不要求 facets、对外 limit≤50、不透明 cursor）。下方问题 4 中关于 `loose`/前缀模糊、多 Brand、分类 `taxonomy_id`/`category_id`、facets 的询问**仅作上游能力边界摸底**，Morrishk 首版不使用上述已下线/未采纳能力；请重点书面确认**保留最小查询路径**（MPN exact、单选 Brand、游标/limit、列表项 `items` 字段与防 N+1）的真实参数名、取值、版本依据与交付计划。候选 v1 目前仍未正式冻结。
- **当前已有资料与缺口**：已有 `product.read` v4 `CONTRACT_FROZEN`（单文档 8 字段）及 Business API 候选 v1（16 端点，`CANDIDATE_NOT_FROZEN`）；Ds Bit 代码只实现 `/product/read/{document_id}`，候选 16 端点零实现。缺口：Ds Bit 从未书面承诺为 Morrishk 网站提供哪些端点、按什么版本和时间交付。
- **请书面确认的问题**：
  1. Ds Bit 对 Morrishk 网站产品数据正式提供的接口清单（请逐条写 `METHOD /path`、版本号、对应契约文档名与 SHA-256/链接）是什么？是仅 v4 `/product/read/{document_id}`，还是包含候选 `/products/search`、`/products/{product_business_key}` 等？
  2. 若包含候选端点：Ds Bit 计划交付的契约冻结版本、OpenAPI 文件与冻结时间、开发完成并部署非生产环境的预计里程碑日期分别是什么？
  3. 若短期仅能提供 v4 单文档接口：Ds Bit 是否有其他已存在的接口可提供产品列表/MPN 搜索/增量同步数据源（如有请提供接口文档与路径）？
  4. 搜索能力边界（若提供搜索）：是否支持 MPN `exact`/前缀/子串模糊（`loose` 精确定义）、多 `brand` 过滤、`taxonomy_id`/`category_id` 过滤？`limit` 上限、`cursor` 格式/有效期/跨页排序稳定性是什么？响应 `items` 每项具体包含哪些字段（能否直接包含卡片展示所需字段以避免每项二次调详情造成 N+1）？是否返回 `total` 与 `facets`？
- **需提供的证据附件**：接口范围说明（负责人签署或正式确认邮件）；拟定/冻结的 OpenAPI 或契约文档及版本哈希；接口字段与分页示例（合成数据示例即可，不含真实敏感数据）。
- **对后续实施的影响**：未确认前 `OD-WPA-03` 无法完成上游可行性闭环，CQ-01/CQ-13 保持 `OPEN`，**阻断**真实 Provider 实施范围确定。若回复仅提供 v4，则 Owner 必须改走本地库/裁剪功能路线并重新评估架构。
- **责任方回复区**：接口范围与版本：________；里程碑日期：________；搜索/分页/字段说明（或附件）：________；确认人/职务/日期：________
```

