# 外部确认函件（准备/报批版本，未发送）

## 封面与审批核验信息（内部留存，**不随函外发**）

| 项 | 值 |
|---|---|
| 确认编号 | `EC-DSB-10`（第一批外发准备与逐份审批范围） |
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
- **具名接收方**：当前为角色 `Ds Bit Resource Server 鉴权负责人`，具体人员姓名待 Owner 指定后写入正文。

---

## 函件正文（外发内容）

# 确认函：EC-DSB-10：RS 最终校验 Scope 全集与端点映射确认

致：<具名接收方：待 Owner 指定具体人员>（角色：Ds Bit Resource Server 鉴权负责人）　**关联 CQ**：CQ-18（P0）　**优先级**：P0

> **关联已签决策补充（2026-12-26）**：Owner 已签 `OD-WPA-09` 最小 Scope 原则（仅授公开读取必需 scope，不授 `product.publish.read` 等管理读 scope；精确字符串以本函回复的 RS 校验结果为准）。本阶段 Morrishk 首版不调用分类接口（`OD-WPA-04` 已签分类下线），请针对已纳入端点给出精确 scope 映射。
- **当前已有资料与缺口**：v4 仅要求 `product.read`；候选有 `product.read`、`product.publish.read`、`product.version.read`、`product.evidence.read`、`product.category.read`；本地 Realm 只有 Optional `product.read` 与 `evidence.read`（两者命名不同：`evidence.read` vs `product.evidence.read`）。
- **请书面确认的问题**：
  1. Ds Bit RS 代码/最终配置中对每个提供给 Morrishk 的端点**精确校验的 scope 字符串**是什么（逐字符大小写敏感）？`scope` claim 是否始终按空格分隔字符串解析（非数组）？
  2. 证据读取到底校验 `evidence.read` 还是 `product.evidence.read`（还是两者均可）？
  3. 若 Client Token 中只有一个 scope 或多个 scope，多个 scope 空格分隔解析是否已在 RS 实测覆盖？`aud` 是否固定为 `dsbit-business-api`？
- **需提供的证据附件**：`端点 → 精确 scope 字符串` 对照表（负责人书面确认）。
- **对后续实施的影响**：直接决定 Keycloak Client Scope 创建清单与 TokenProvider `scope` 配置值（`OD-WPA-09` 最小权限）；错配会导致 Token 端点 `invalid_scope` 或业务全量 403(a)。
- **责任方回复区**：端点-scope 对照表：________；scope claim 解析格式确认：________；确认人/日期：________
<!-- BODY_END -->
