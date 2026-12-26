# 外部确认函件（准备/报批版本，未发送）

## 封面与审批核验信息（内部留存，**不随函外发**）

| 项 | 值 |
|---|---|
| 确认编号 | `EC-DSB-03`（第一批外发准备与逐份审批范围） |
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
- **具名接收方**：当前为角色 `Ds Bit 产品接口负责人（协同入口运维角色）`，具体人员姓名待 Owner 指定后写入正文。

---

## 函件正文（外发内容）

# 确认函：EC-DSB-03：三环境完整 Base URL、路由前缀与网关映射确认

致：<具名接收方：待 Owner 指定具体人员>（角色：Ds Bit 产品接口负责人（协同入口运维角色））　**关联 CQ**：CQ-03（P0）　**优先级**：P0（书面拓扑确认）

> **本阶段环境范围说明（2026-12-26 核对）**：Owner 已签 `OD-WPA-13` = L1，确定**本地环境规划**为 `http://127.0.0.1:8081/realms/dsbit-business-api`（本地规划，不代表已部署）。请优先确认**本地回环环境**完整 Base URL（RS 应用内路径 `/product/read/{document_id}` 无 `/api/v1`，外部是否另加前缀）与网关映射；staging/prod URL 仅作附前置条件（IQ-10/IQ-22 未闭合）的书面方案说明，不视为本阶段已选用公网环境。G0 域名 `dsb.0668xgwl.com` 冻结不重用。
- **当前已有资料与缺口**：RS 代码内部路由 `/product/read/{document_id}`（无 `/api/v1`）；候选相对 `/api/v1`；Q10c 给出 prod API `https://api-dsbit.0668xgwl.com`、staging API `https://staging.api-dsbit.0668xgwl.com`（附前置条件未满足）；IQ-10 RQ-09 存在 `dsb.<domain>/api/v1` 与 `dev-dsbit/staging-dsbit/dsbit.<domain>` 两套命名冲突，G0 `dsb.0668xgwl.com` vhost 无 `/api/v1`。
- **请书面确认的问题**：
  1. 请按 local / staging / prod 分别给出每个拟提供接口的**完整外部调用 URL 前缀（scheme + host + port + path prefix）**，例如单文档读取完整外部 URL 究竟是 `https://api-dsbit.0668xgwl.com/product/read/{document_id}` 还是 `.../api/v1/product/read/{document_id}`？
  2. Nginx / 网关如何把外部路径映射到 RS 应用内 `/product/read/{document_id}` 路由？若选用候选端点，外部前缀是 `/api/v1` 还是其他？
  3. 是否书面确认**不复用 G0 域名 `dsb.0668xgwl.com`**，也不改变 G0 冻结 vhost 配置？Morrishk 内部 `/api/v1` 与 Ds Bit 外部 `/api/v1` 是否通过不同域名严格隔离（消除 C-08 歧义）？
  4. 上游是否强制 HTTPS（local loopback 是否允许 HTTP）？是否存在必须遵守的 SNI/Host 头要求？
- **需提供的证据附件**：三环境入口 URL 与反向代理映射矩阵（脱敏，不含密钥/内网拓扑敏感细节超范围部分）、网关配置片段（脱敏路由段）。
- **对后续实施的影响**：URL 前缀错误将直接造成 404/403 或打到 G0 冻结路由；未确认前无法冻结 HTTP Client Base URI 配置规范。
- **责任方回复区**：三环境 URL 映射矩阵（或附件）：________；G0 排除确认：________；确认人/日期：________
<!-- BODY_END -->
