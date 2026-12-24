# WP-00 基线、提交历史与授权适用性核实

- **工单：** `WO-PRODUCT-READ-REMEDIATION-01`（当前标注 `PROPOSED` / 待 Owner 签发）
- **本轮范围：** 仅执行只读 `WP-00`；未进入 `WP-01`–`WP-05`
- **核实日期：** 2026-12-24（Asia/Shanghai）
- **最终结论：** `STOPPED_AT_WP-00` —— 无法证明现有代码修改授权覆盖当前基线待实施的 WP-01 修改，按工单停止条件暂停全部源码修改，提交 Owner 决定

## 1. 工单停止状态

```text
WP-00_BASELINE_AUTHORIZATION_CHECK: COMPLETED
WP-00_AUTHORIZATION_APPLICABLE_TO_PENDING_CHANGE: NOT_PROVEN
WP-01_ROUTE_ERROR_FIX: NOT_STARTED / BLOCKED
WP-02_REAL_OAUTH: NOT_STARTED / BLOCKED
WP-03_PERSISTENT_REPOSITORY: NOT_STARTED / BLOCKED
WP-04_D15_AUDIT: NOT_STARTED / BLOCKED
WP-05_E2E_VERIFICATION: NOT_STARTED / BLOCKED
SOURCE_CONFIG_MODIFIED: NONE
DATABASE_CREDENTIAL_DEPLOY_ACTION: NONE
```

## 2. 仓库归属与提交历史核实

| 核实项 | 结果 | 证据 |
|---|---|---|
| 应用仓库 | `E:\workspace\icpdf-extractor`，远程 `https://codeup.aliyun.com/5f0af04d5fd102f22f6b747c/icpdf-extractor.git` | `git remote -v`、`git rev-parse --show-toplevel` |
| 应用仓库当前基线 | 分支 `docs/p0-2-dc-decision-20261125`，HEAD `818bcadfbf056337df2c2c598c24ac6689415c46`，父提交 `1672491434e2a581a1ca8889a46f8ac910ea8c04` | `git status --short --branch`、`git log -8` |
| 应用仓库工作区 | 已跟踪文件无 diff；存在两个既有未跟踪项：`aq_product_read_review.patch`、`reviewer/p0_2_dc_decision_20261125/review_verdicts/iq01_independent_review/` | `git status --short --branch` |
| `818bcad` 是否在审核仓库 | 否，审核仓库中不存在该对象（`git cat-file -t` 失败） | 审核仓库 Git 对象检查 |
| `8539f81` 是否在应用仓库 | 否，应用仓库中不存在该对象（`git cat-file -t` 失败） | 应用仓库 Git 对象检查 |
| `8539f81` 所在仓库与提交信息 | 审核仓库 `esanwu-bot/morrishk-site-upgrade-review`；提交 `8539f8116b33dc575583170a5553c31a91ca1bf0`，父提交 `f1626dc4ed9a5f4eae713aabe9fae7c0006dbc79`，时间 2026-12-03 09:44:04 +0800 | `git show --no-patch 8539f81` |
| `8539f81` 变更内容 | 仅新增 `reviewer_packets/20261203_OWNER_DECISION_PRODUCT_READ_API_AUTHORIZED/OWNER_DECISION_PRODUCT_READ_API_AUTHORIZED_20261203.md` 与 `SHA256SUMS`；**不包含任何应用源码文件** | `git diff-tree --name-status 8539f81` |

**归属结论：** `818bcad` 与应用源码属于 `icpdf-extractor` 仓库；`8539f81` 是 `morrishk-site-upgrade-review` 审核仓库中的 Owner 决定文档提交。两者**不在同一仓库、无共同提交链**；`8539f81` 不是当前应用基线的代码提交，也不能从提交对象层面被解释为对 `818bcad` 的直接授权绑定。

## 3. `8539f81` 授权内容与适用边界

`8539f81` 的 `OWNER_DECISION_PRODUCT_READ_API_AUTHORIZED_20261203.md` 记载：

- 授权状态：`PRODUCT_READ_API_IMPLEMENTATION = AUTHORIZED`，裁定性质为**仅授权编写 `product.read` API 代码**，依据为冻结的契约 v3（`cd120ef`，冻结裁定 `f1626dc`）。
- 明确不代表：部署到任何环境（含隔离环境）、开放给 Morrishk 实际调用、发放 OAuth 凭证、`evidence.read` 或任何写操作、`STORAGE_AUTHORIZATION`、S2/B-1、五道 Gate 的通过。
- 明确未决：具体隔离测试执行环境尚未指定；`lifecycle_status` 枚举未定义且排除在本轮之外。
- 授权文本未指定 `icpdf-extractor` 的具体分支、HEAD 或可修改文件清单；它是一条**按 v3 契约编写 `product.read` 代码**的阶段性授权，而不是对 `818bcad` 基线或后续任何修改的逐提交授权。

## 4. 当前基线（`818bcad`）的其他授权来源核查

当前应用 HEAD 包含 `8539f81` 之后新增的 v4 认证框架提交链：

```text
2db6ffb feat(api): RS-side auth framework per contract v4 ...
60c7551 fix(api): strict Bearer SP-only separator ...
f62ff78 fix(api): strip outer OWS of Authorization field value ...
1672491 test(api): rename m1 HTAB test ...
818bcad test(api): AC-5(i) pairs bare Bearer and Bearer-plus-single-SP ...
```

审核仓库中可核实的相关记录：

| 记录 | 内容 | 对当前修改的适用性 |
|---|---|---|
| `7d23704`（2026-12-12 11:22） | 冻结 `product.read` 契约 v4（新增 400/401 与 `WWW-Authenticate`）；v3 保留；明确 **不授权**认证实现、AS、凭证、存储、部署 | 只冻结契约，不构成源码修改授权 |
| `4651992` 内含 `OWNER_DECISION_P1-2_Q8_SCOPE_20261212.md`（14:04） | 授权在 `icpdf-extractor` 按冻结 v4 编写 RS 侧认证框架与测试：请求格式检查、401、403(a)、挑战头、抽象校验接口、测试替身及可用测试替身验证的 AC；明确不授权 JWT 验签、issuer、AS、存储、审计、部署、外部调用 | 覆盖 Q8 认证框架范围，不包含路由缺失路径参数处理 |
| `4651992` 内含 `OWNER_DECISION_P1-2_Q8_D1-D3_20261212.md`（14:31）与 `OWNER_DECISION_Q8_G1-G3_20261212.md`（15:05） | 细化 `ErrorDetail.code` 四个值、未注入校验器空体 500、G1/G2 修复范围 | 范围限定于 Q8 认证框架修订 |
| `18afee9` 内含 `OWNER_DECISION_Q8_PUSH_20261212.md`（17:09） | 允许 `icpdf-extractor` 快进推送至 `818bcad`；明确不授权部署、外部暴露、Token 验签（Q10c/Q10d 仍 OPEN）、AS、凭证、认证存储、D-15 审计实现、Morrishk 实际调用 | 只授权推送已有 Q8 提交，不构成 `818bcad` 之后新源码修改的授权 |

**授权链结论：**

1. `8539f81` 只覆盖按 v3 契约编写 `product.read` 代码的阶段性范围，且其文本明确排除部署、存储、凭据与写操作；
2. `818bcad` 中的 v4 认证框架由 `4651992`、`18afee9` 所载的 Q8 系列 Owner 决定覆盖，但 Q8 授权范围和推送授权均未包含“对 `818bcad` 之后新增修改的通用授权”；
3. 未找到任何 Owner 决定或工单记录，明确授权在 `818bcad` 基线上实施 `WO-PRODUCT-READ-REMEDIATION-01` 的 WP-01，或授权修改 `src/icpdf/api/` 中与路由缺失路径参数相关的行为。

## 5. WP-01 的契约前置缺口

WP-01 要求修复“缺少 `document_id` 路径段时返回框架默认 404、未符合约定错误响应”的问题，同时要求“遵守现行 API 契约”且“不引入未经批准的新错误码或契约字段”。但现行两份冻结契约均未定义该情形：

- **v3（`f1626dc`）**：仅定义 200 响应与 403 错误结构；未定义缺少路径参数时的状态码或响应体。
- **v4（`7d23704`）**：§2.7 的 400 `INVALID_REQUEST` 明确“只限 §2.6 中标为 400 的认证请求格式情形”“不用于业务参数校验（422 仍是框架默认行为，不在本契约范围内）”；v4 对照表亦明确“500 空体 / 422 / `lifecycle_status` 不在契约内”。缺少 `document_id` 路径段的 404 或替代错误体同样未被定义。
- 现有错误码闭集（`FORBIDDEN`、`MISSING_CREDENTIALS`、`INVALID_TOKEN`、`INVALID_REQUEST`）均没有对应“缺少路径参数”的契约授权；将 `INVALID_REQUEST` 复用到路由层会超出 v4 §2.7 的限定。

因此，**即使假定存在一般代码编写授权，WP-01 的“预期错误响应”也缺少契约依据**；需要 Owner 先决定目标状态码/响应体，或决定是否补充契约。不得由执行侧自行选择新的错误语义。

## 6. 停止条件已触发：需要 Owner 决定的最小事项

按工单 WP-00 停止条件，自本轮起暂停所有源码修改，等待以下 Owner 决定（不自行扩大授权）：

1. **当前基线修改授权**：是否授权在 `E:\workspace\icpdf-extractor` 分支 `docs/p0-2-dc-decision-20261125`、HEAD `818bcad` 上实施本工单的 WP-01；若授权，请明确允许修改的文件/模块、提交与推送边界。
2. **WP-01 目标行为**：缺少 `document_id` 路径段时应返回什么状态码与响应体；是否修改 v3/v4 契约或增加明确的契约条款。若维持“不引入新错误码/字段”，需明确可复用的现有错误码与 challenge 头规则。
3. **后续 WP 前置条件**（当前均未满足，不阻塞其余已授权工作，但均不可启动）：
   - WP-02：Q10c（issuer）、Q10d（Token 校验方式/算法/密钥来源）、真实认证实现与凭据操作授权；
   - WP-03：Storage Stage B 设计与隔离数据库连接/DDL/迁移授权；
   - WP-04：D-15 审计实现及相关数据操作授权；
   - WP-05：隔离非生产环境、测试凭据与部署操作授权。

## 7. 本轮执行记录

- 已读取应用仓库与审核仓库的 Git 状态、提交历史、`8539f81` 决定文档、v3/v4 冻结契约正文及相关 Q8 Owner 决定记录。
- 未修改任何源码、配置或测试文件；未连接数据库、未创建或使用任何凭据、未部署或重启服务、未连接生产服务、未发送外部请求。
- 未执行 `WP-01`–`WP-05`，未对 `product.read` 进行任何功能变更；此前核实轮次的 `227 passed` 结果仍作为基线记录保留，本轮未重跑测试，也未将测试替身结果表述为真实集成测试通过。