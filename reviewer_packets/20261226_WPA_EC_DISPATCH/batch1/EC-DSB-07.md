# 外部确认函件（准备/报批版本，未发送）

## 封面与审批核验信息（内部留存，**不随函外发**）

| 项 | 值 |
|---|---|
| 确认编号 | `EC-DSB-07`（第一批外发准备与逐份审批范围） |
| 来源与版本依据 | 原始草案：`reviewer_packets/20261225_MORRISHK_SITE_FOUNDATION_04_WPA/WPA_EXTERNAL_CONFIRMATION_REGISTER.md` §3（原始版本保留不改写正文）；本文件为逐份核对后的独立函件版本（按已签 OD 裁定补充范围对齐说明，未删改原问题实质） |
| 当前状态 | **`PREPARED_NOT_SENT`**（未外发、未收到任何回复；本文件仅为准备与审批用版本，**未获发送授权**） |
| 具名接收方核验 | **未闭合**：当前正文中的接收方为占位符 `<具名接收方：待 Owner 指定具体人员>`，须由 Owner 指定具体人员后写入正文并重新计算正文 SHA-256；角色范围见正文称呼 |
| 披露范围 | 见下节“披露范围与脱敏核对”（正文中仅含书面确认问题与合成/公开契约事实，不含 Secret） |
| 脱敏核对 | 不含 `client_secret`、Access Token、私钥、JWT、内部个人账号标识；不要求对方提供凭证或执行环境配置变更 |
| 发送前置条件 | ① Owner 指定具名接收方并写入正文；② 核对最终披露范围/脱敏后重算正文 SHA-256；③ 将**确切正文版本及其 SHA-256** 提交 Owner 审批并获明确发送批准；④ 外发后仅回填发送时间/渠道与状态，回复到达后归档并做 `E` 充分性审查 |
| 哈希口径 | **正文 SHA-256**：对下方“函件正文（外发内容）”标题行之后、HTML 注释 `BODY_END` 标记行之前（不含该标记行，含末尾一个 LF）的精确 UTF-8 字节计算；**整文件 SHA-256**：对本文件全部 UTF-8/LF 字节执行 `sha256sum` |

## 披露范围与脱敏核对（内部核验记录）

- **允许披露**：本项目公开/内部非秘密契约背景（v4 冻结字段名、候选 `CANDIDATE_NOT_FROZEN` 状态、已签 OD 的范围方向）、要求对方确认的问题清单与回复模板。
- **允许对方提供（回复侧）**：接口范围、参数/Schema 说明、脱敏合成示例、规范与测试向量文件哈希。
- **禁止披露/索取**：任何 Secret/Token/私钥；完整内网拓扑或主机 IP 资产表；未脱敏的生产业务数据；与所选环境无关的基础设施信息。
- **具名接收方**：当前为角色 `Ds Bit 产品接口 Schema/契约负责人`，具体人员姓名待 Owner 指定后写入正文。

---

## 函件正文（外发内容）

# 确认函：EC-DSB-07：响应 Schema、身份/发布状态模型与可提供字段确认

致：<具名接收方：待 Owner 指定具体人员>（角色：Ds Bit 产品接口 Schema/契约负责人）　**关联 CQ**：CQ-08（P0）、CQ-09（条件 P0，本评估保守按 P0 阻断）、CQ-10（P0）　**优先级**：P0

> **关联已签决策补充（2026-12-26）**：Owner 已签 `OD-WPA-08` = B1（首期纯询价制，不展示未经确认的价格和库存，不使用 Mock 或虚构数据补齐）与 `OD-WPA-09` = P1（白名单发布态 + 身份准入 + 非撤回三重门、纵深二次过滤；若采用候选单枚举公开仅 `CONFIRMED`）。请重点确认问题 2 的**唯一权威发布字段与枚举**（以消除三套命名空间歧义）与问题 1 的身份模型；价格库存字段按 B1 无需提供，但请明确确认上游不提供这些字段的事实。
- **当前已有资料与缺口**：v4 8 字段（双 `identity_status`）；候选 `IdentityState` 单枚举、`VisibleState`/`release_state`/`gates` 三套发布命名空间不一致；`Product` 有 `technical`/`categories`/`documents`/`release`/`updated_at`/`data_version` 但无价格库存/slug；`technical` 字典依赖 PM 种子。
- **请书面确认的问题**：
  1. 对 Morrishk 最终输出的接口，身份状态采用 v4 双维度 `identity_status` 还是候选单枚举 `identity_state`？若采用单枚举，请提供与 v4 双维度及 `uid/pbk1` 置空规则的**精确无损转换表**（并说明 `PENDING_CONFLICT`/`INVALID` 何时出现）。
  2. 产品发布状态对外唯一权威字段与枚举是什么（请统一 `VisibleState`、`release_state`、`/status` 的 `gates` 三套命名）？`WITHDRAWN` 与 `REVOKED` 有何区别？
  3. 请逐项确认上游接口实际能提供 `WPA_PRODUCT_DATA_AUTHORITY_MATRIX.md` §3 中的哪些字段（`technical`、`documents`、`categories`、`updated_at`、`data_version` 等的精确 JSON 类型、可空性、示例）？是否完全确认**不提供** `price`、`stock`、`slug`、SEO `description`、`image_url`、`rohs`、`alternatives`？
  4. `technical` 参数结构是否包含单位字段与参数 `code`（还是只有 `parameter_id/name`）？`verification_status` 除 `VERIFIED/AUDITED` 外还有哪些值？
  5. 响应顶层是否有 `{code,data}` 包装还是裸 JSON（v4 为裸 JSON；候选 OpenAPI 响应包结构请确认）？接口版本兼容政策（字段新增、废弃周期、`data_version` 语义）是什么？
- **需提供的证据附件**：各端点 200 响应 JSON Schema（冻结稿或明确候选修订稿）+ 字段/枚举字典 + 脱敏合成 JSON 示例。
- **对后续实施的影响**：决定映射器与 `OD-WPA-09` 真实发布闸门；字段未确认部分站点不得填 Mock 默认值。
- **责任方回复区**：身份模型选择：________；发布状态唯一字段与枚举：________；可提供字段清单与 schema 附件：________；确认人/日期：________
<!-- BODY_END -->
