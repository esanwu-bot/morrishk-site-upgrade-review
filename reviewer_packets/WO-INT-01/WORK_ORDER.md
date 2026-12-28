# WORK_ORDER — WO-INT-01 Morrishk ↔ Ds Bit Business API 契约与安全语义决策工单

| 字段 | 内容 |
|---|---|
| 工单编号 | WO-INT-01 |
| 工单版本 | v1.0（由 Owner 下发原文固化） |
| 交付包状态 | `CONTRACT_PROPOSED`（本包仅提交 Owner 决策，尚未经正式独立 Review，亦未获 Owner 对任何 D-INT 项的批准） |
| 原工单状态 | `PROPOSED_NOT_APPROVED` |
| 本轮执行授权 | 仅限 §3.1 只读调查与契约方案设计（Owner 于 2026-12-28 通过交互确认“批准启动（仅只读与契约设计）”） |
| 实施授权 | `NOT_GRANTED` |
| 前置依据 | `WO-MORRISHK-DSBIT-END-TO-END-INTEGRATION-ASSESSMENT-01`（固定审核包 commit `2fcb41cc8b2129d0243836f6333079bc12e72114`，分支 `review/20261228-wo-morrishk-dsbit-end-to-end-integration-assessment-01`） |
| 前置评审结果（按 Owner 2026-12-28 澄清） | `OWNER_ACCEPTED_WITH_DISCLOSURE`；保留披露“尚无正式 PR Review 记录”。工单原文的 `PASS_WITH_DISCLOSURE` 不作为正式 Reviewer 结论引用 |
| 调查日期 | 2026-12-28（Asia/Shanghai） |
| 交付目录 | `reviewer_packets/WO-INT-01/` |

## 1. 工单目标

建立 Morrishk 作为业务调用方、Ds Bit 作为产品数据提供方时的正式 API 契约与安全语义决策基线，回答以下问题：

1. Morrishk 应通过什么 API 路径读取产品数据；
2. 产品读取接口使用什么资源标识与查询语义；
3. 产品数据、Evidence、Document、Formal Parameter 的边界如何定义；
4. OAuth 2.0 Client Credentials、JWT、Issuer、Audience、Scope、Realm 等安全语义如何统一；
5. 认证失败、权限不足、资源不存在、资源不可见、上游异常如何区分；
6. 哪些数据允许 Morrishk 读取，哪些数据必须留在 Ds Bit 内部；
7. 当前本地 `product.read` 实现与目标正式契约之间有哪些差异；
8. 哪些决策必须由 Owner 明确批准，哪些内容可以在后续实现工单中处理。

本包不是未经批准的技术实现，也不是已冻结的正式 Business API 契约。

## 2. 当前基线口径（重要纠偏）

本工单原文 §2 将“候选 Business API 契约仍为 `CANDIDATE_NOT_FROZEN`”列为起点。本次只读核对发现必须区分两个层次：

| 层次 | 当前状态 | 事实标签 |
|---|---|---|
| 单一 `product.read` 本地契约 v4（8 字段 + 400/401/403 认证错误 + 挑战头） | `CONTRACT_FROZEN`（Owner 2026-12-12 11:11，审核仓库 commit `7d237049b9772f134e90417574fc825e89ecbc0b`） | `VERIFIED` |
| 单一 `product.read` 契约 v3 | 已被 v4 取代、原样保留（commit `f1626dc4ed9a5f4eae713aabe9fae7c0006dbc79`） | `VERIFIED` |
| 候选 Business API v1 全量契约（16 操作、5 个 `product.*` scope、分页/错误包络等） | `CANDIDATE_NOT_FROZEN`，未冻结、未获批实现 | `VERIFIED` |
| Session B 的 75 个 Scope × Endpoint 组合 | 候选授权 75/75、`CONFIRMED_AUTHORIZATION=0/75`、正式可执行授权 `0/75`；SA-1 未发生 | `VERIFIED`（来源为就绪登记文件，非实时运行态） |
| 五道 Gate 的 `CONTRACT_FROZEN` 总闸 | 未通过；v4 冻结仅限 `product.read` 单一契约，不等于总闸通过 | `VERIFIED` |

因此，本交付包同时将 `product.read` v4 作为**现行已冻结基线**，将本包其余内容及候选 Business API 扩展作为**待 Owner 决策的提案**。不得将两者混同。

## 3. 范围与授权边界

### 3.1 已获准执行（只读 + 契约设计）

- 阅读现有 API 契约、认证设计、权限设计与实现代码；
- 只读检查路由、请求响应模型、JWT 验证配置及 Scope 检查逻辑；
- 整理当前实现与候选契约差异；
- 设计 API Endpoint、Request、Response、Error、Authentication、Authorization 契约草案；
- 对资源可见性、错误语义、数据暴露与安全边界给出选项和推荐；
- 为每个 Owner 决策项给出推荐方案、替代方案、影响和未决依赖；
- 编制后续实现验收标准与负面测试要求；
- 在审核仓库形成可核验的证据包与 SHA-256 清单。

本轮未启动服务、未连接业务数据库、未执行测试、未调用任何外部接口、未修改任何应用代码或配置。

### 3.2 明确未授权（继续禁止）

- 修改 Morrishk 或 Ds Bit 业务代码；
- 修改现有 API 路由、Response Schema 或错误处理；
- 冻结或替换现有 Scope；
- 创建真实 OAuth Client 或发放真实 Credential；
- 部署 Keycloak 或其他 Authorization Server；
- 生成、轮换或部署生产 JWT Signing Key；
- 修改数据库 Schema、Migration、ACL 或角色权限；
- 开放 `evidence.read` 或 `product.evidence.read`；
- 开放 Product Search、List、Batch、Pagination 或 Write API；
- 接入真实业务数据或真实 PDF；
- 修改 Admin Parser、Artifact Review 或已验收的 R1/T3/Stage B-1 固定基线；
- 生产部署、生产推送或真实上游联调；
- 修改 Business API 契约、OAuth/Scope/ACL、真实 Keycloak Client、真实 Morrishk Provider、Formal Parameter Schema、候选参数自动发布或扩大存储权限。

## 4. 事实标签约定

| 标签 | 含义 |
|---|---|
| `VERIFIED` | 本次在固定提交或固定文件中直接读取、可复现核对的事实 |
| `REPORTED_NOT_INDEPENDENTLY_VERIFIED` | 来自既有报告/交付物摘要，本次未重新独立核验 |
| `PROPOSED` | 本包提出的候选设计或建议，尚未获 Owner 批准 |
| `UNKNOWN` | 现状未核实或缺乏可核验证据 |
| `NOT_IMPLEMENTED` | 设计存在或候选存在，但当前代码未实现 |
| `NOT_AUTHORIZED` | 现有授权明确排除或未获授权 |

## 5. 必须交付物清单（本包均已生成）

1. `WORK_ORDER.md`：本工单及范围；
2. `CURRENT_STATE_INVENTORY.md`：当前接口、认证、Scope、错误语义只读事实清单；
3. `API_CONTRACT_OPTIONS.md`：Endpoint、Request、Response、字段和版本策略方案；
4. `AUTHENTICATION_SECURITY_OPTIONS.md`：OAuth、JWT、Issuer、Audience、Key、Credential 生命周期方案；
5. `SCOPE_ENDPOINT_MATRIX.md`：Scope × Endpoint 授权矩阵；
6. `ERROR_VISIBILITY_MATRIX.md`：错误码、资源可见性和信息泄露规则；
7. `DATA_EXPOSURE_MATRIX.md`：产品、Document、Evidence、Artifact 等字段外部暴露边界；
8. `OWNER_DECISION_MATRIX.md`：D-INT-01 至 D-INT-12 决策表；
9. `IMPLEMENTATION_ACCEPTANCE_CRITERIA.md`：后续实现验收标准；
10. `OPEN_ISSUES_AND_DEPENDENCIES.md`：未决事项、风险及依赖；
11. `EVIDENCE_INDEX.md`：证据来源、路径、版本、Commit 和验证方式；
12. `SHA256SUMS.txt`：本目录交付文件 SHA-256 清单（不含其自身）。

## 6. 验收标准（交独立 Reviewer 核验）

- 覆盖全部 12 项 Owner 决策；
- 准确区分现有实现、候选设计与正式授权；
- 核对当前接口及其真实 Request/Response；
- 提供完整 Scope × Endpoint 矩阵（含现行生效面与候选 75 组合摘要）；
- 区分认证、授权和资源可见性；
- 明确 401、403、404、429、5xx 的语义边界；
- 覆盖 JWT 的 Issuer、Audience、算法、Key Rotation 和缓存问题；
- 定义 Evidence 与 Product 的权限隔离；
- 避免暴露内部存储路径、Secret 和敏感数据；
- 明确上游异常时 fail-closed、不回退 Mock；
- 明确后续实现、真实客户端注册、数据库变更和部署仍需单独授权；
- SHA-256 清单可独立复算，交付内容与固定 Commit 一致。

验收结果采用：`PASS` / `PASS_WITH_DISCLOSURE` / `BLOCKED` / `FAIL`。任何涉及未授权实现、真实 Credential、生产访问或数据库变更的行为，均应按范围违规处理。

## 7. 本工单与后续阶段的关系

本工单完成后预期形成：Owner 对 API 契约的逐项决策、Owner 对认证及授权语义的逐项决策、可供后续契约冻结的候选版本、后续实现工单的明确边界与验收标准。

本工单本身不自动授权：API 契约冻结、Keycloak 或其他 AS 实施、真实 Client 注册及 Credential 发放、`product.read` 或 Evidence Scope 的正式授权、Morrishk Provider 替换、真实数据联调、数据库 Schema 或 ACL 变更、生产部署。

## 8. Owner 审批栏（本包建议）

| 字段 | 当前值 |
|---|---|
| 本工单只读执行授权 | 已由 Owner 于 2026-12-28 批准（仅只读调查与契约设计） |
| 本交付包验收 | 待 Owner 决定（`NOT_DECIDED`） |
| D-INT-01 至 D-INT-12 Owner 决策 | 全部 `NOT_DECIDED` |
| 后续实施授权 | `NOT_GRANTED` |
| 契约冻结授权 | `NOT_GRANTED` |