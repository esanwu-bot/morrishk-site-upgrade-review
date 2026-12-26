# 外部确认函件（准备/报批版本，未发送）

## 封面与审批核验信息（内部留存，**不随函外发**）

| 项 | 值 |
|---|---|
| 确认编号 | `EC-OPS-04`（第一批外发准备与逐份审批范围） |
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
- **具名接收方**：当前为角色 `Keycloak 运维负责人 + 安全负责人（按 IQ-11 指定 Secret 轮换责任团队）`，具体人员姓名待 Owner 指定后写入正文。

---

## 函件正文（外发内容）

# 确认函：EC-OPS-04：Keycloak 各环境 Scope 配置计划与 Secret 轮换 Runbook 确认

致：<具名接收方：待 Owner 指定具体人员>（角色：Keycloak 运维负责人 + 安全负责人（按 IQ-11 指定 Secret 轮换责任团队））　**关联 CQ**：CQ-18（P0）及 IQ-11/IQ-12 剩余子项　**优先级**：P0（配置方案书面确认）

> **关联已签决策补充（2026-12-26）**：Owner 已签 `OD-WPA-09`（最小 Scope 原则）与 `OD-WPA-14`（接受凭证轮换与回滚原则；**具体执行步骤、恢复能力和非生产限制须在相应环境设计中明确并验证；回滚不得使用 Mock**）。请在问题 3 中特别明确：① 轮换失败后**回滚恢复能力**（旧 Secret 在 Keycloak 是否可回设/恢复）及对应验证方式；② 多实例防 `invalid_client` 锁定的具体操作步骤。
- **当前已有资料与缺口**：Q3a 定了三环境独立 Keycloak 实例+独立 DB、`client_secret_basic`；IQ-11=B 定了 Ds Bit 负责注册与轮换（不含签名密钥），但轮换周期/双活窗口/执行方式/审计/保管仍 `OPEN`；本地 KC-09 实测**换 Secret 后旧 Secret 立即 401 无并存窗口**；本地 Realm 开暴力破解防护；本地只有测试 Client `dsbit-local-synthetic-client`；`OD-Q3A-02` 定 JWT 签名密钥 90 天轮换（保留窗口公式 `300s + RS JWKS 缓存上限 + 建议操作余量 300s`），但签名密钥 Runbook 对 Keycloak Realm Keys 的具体操作尚未成文。
- **请书面确认的问题**：
  1. 三个环境（local/staging/prod）计划创建的正式 Client ID 是否确认为 `morrishk-local` / `morrishk-staging` / `morrishk-prod`？由谁在什么时间执行创建（属后续专项凭据授权范围）？
  2. 每个环境 Realm 计划创建哪些 Client Scopes（名称、是否 Optional、audience mapper 写法是否与本地一致写 `aud` 字符串）？分配给 `morrishk-*` 的精确 scope 清单（按 `OD-WPA-09` 最小权限 + `EC-DSB-10` RS 校验结果）是什么？Client 是否统一 `Full Scope Allowed=false`、开启 Service Accounts？
  3. `client_secret` 轮换规程：① 轮换周期多少天（是否与 JWT 密钥 90 天区分或同周期）？② 在 Keycloak 26.8.4 标准轮换旧 Secret 立即 401 的前提下，轮换操作采用什么顺序、维护窗口多长、如何避免多实例同时 `invalid_client`？③ Keycloak 是否配置了支持多 Secret/双 Secret 并存的方法（若无，明确写“无并存窗口”）？④ 轮换失败回滚步骤是什么？⑤ 凭证交付给 Morrishk 的安全渠道（非 Git/非明文聊天）与到期/撤销登记流程是什么？
  4. JWT **签名密钥**在 Keycloak Realm Keys 上的轮换操作步骤与旧公钥保留窗口（代入公式 `300s + RS JWKS 缓存上限(当前 60s) + 余量(建议 300s)` = 当前参数下约 660s，若 RS JWKS 缓存参数调整需重算）由谁在 Runbook 中确认？（注意旧公钥保留主要保障 RS 缓存内旧 `kid` 验签，而非延长已签发 JWT `exp` ≤300s。）
- **需提供的证据附件**：Client 注册配置计划表（脱敏）、`client_secret` 轮换 Runbook 草案、签名密钥轮换 Runbook 章节。
- **对后续实施的影响**：未确认最小 scope 集与轮换流程，后续 WP-B 凭证申请无法写明权限边界，生产轮换存在业务中断风险（RK-08）。
- **责任方回复区**：正式 Client ID 确认：________；Realm Client Scopes 与分配清单：________；轮换 Runbook 要点（含双活有无）与交付渠道：________；确认人（注明运维/安全角色及是否兼任）/日期：________
<!-- BODY_END -->
