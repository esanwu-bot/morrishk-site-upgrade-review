# 08 — 后续工单拆分（规划编号 WO-02～WO-07，未批准）

| 字段 | 内容 |
|---|---|
| 报告日期 | 2026-12-30（Asia/Shanghai） |
| 性质 | **仅为规划建议**；`WO-02`～`WO-07` 是逻辑编号，不代表已创建、已批准或已排期；所有工单默认 `PROPOSED_NOT_APPROVED` / 实施授权 `NOT_GRANTED` |
| 当前工单 | `WO-MORRISHK-DSBIT-INTEGRATION-HANDOFF-01`（只读核查与计划编制）；本文件不启动任何后续工单 |
| 前置基线 | 01～07 报告；`WO-INT-01` 的 D-INT-01～12 仍 `NOT_DECIDED`；契约 `CONTRACT_PROPOSED`；Production 数据/部署/Push 均未授权 |

## 0. 拆分原则

1. **先合同后实现**：WO-02 未完成前，不进入 WO-03/04/05 的编码；当前只有 `product.read` v4 单文档接口，无法支撑列表/搜索/文档/产物/QC 展示。
2. **先桥接后接入**：WO-03 未实现前，Morrishk 接入不到 Admin 文档/解析数据；不得让 Morrishk 直连 Ds Bit DB/文件。
3. **读写分离、职责分离**：Ds Bit Admin 保留资料上传/解析/审核/发布；Morrishk 首期只读；R3/R4 保持独立账号与独立权限。
4. **独立授权**：每个工单实施前单独 Owner 批准，不因前一工单验收自动获得下一工单授权；数据库/权限/OAuth/Keycloak/API 合同变更与源码实现分别计入授权范围。
5. **数据最小化与不伪造**：六类产物、`NOT_PRODUCED`、`PASS_WITH_WARNINGS`、`CONFIRMED≠FORMAL`、内部路径隔离、来源披露均为每单硬验收点。
6. **不扩大首期**：`evidence.read` 不属首期；正式参数发布不进入首期成功路径；生产部署/生产数据/十份 PDF 批量解析均不自动纳入。

## 1. 工单总览

| 编号 | 名称 | 主要目标 | 前置依赖 | 建议状态 | 实施授权 |
|---|---|---|---|---|---|
| WO-02 | Business API 只读合同与安全语义冻结 | 决定最小只读端点/字段/Scope/OAuth/错误体/审计语义并冻结合同 | Handoff 01–07 完成；Owner 决策 | `PROPOSED_NOT_APPROVED` | `NOT_GRANTED` |
| WO-03 | Ds Bit Admin 只读投影与数据桥接 | 在 Ds Bit 内部建立 Admin→对外读模型的受控投影与只读 API 实现 | WO-02 合同冻结；DB/迁移/ACL 独立授权 | `PROPOSED_NOT_APPROVED` | `NOT_GRANTED` |
| WO-04 | Morrishk OAuth Client 与真实只读 Provider | 服务端 OAuth Client Credentials + Token 缓存 + 真实 DsBitProductProvider（fail-closed） | WO-02 冻结；WO-03 可用；测试 Keycloak Client 授权 | `PROPOSED_NOT_APPROVED` | `NOT_GRANTED` |
| WO-05 | Morrishk 前台/后台只读集成 UI | 统一前台基线，只读展示产品/文档/解析摘要；无写入口 | WO-02/03/04；前台基线统一决策 | `PROPOSED_NOT_APPROVED` | `NOT_GRANTED` |
| WO-06 | Evidence/Candidate 与正式参数能力（分段独立决策） | 06A 评估/设计 Evidence/Candidate 只读边界；06B 独立设计正式参数模型与发布（默认不启动） | 独立 Owner 决策；`evidence.read` 不在首期；正式参数需独立Work Order | `PROPOSED_NOT_APPROVED` | `NOT_GRANTED` |
| WO-07 | 受控端到端集成验收 | 在隔离测试环境按 07 方案执行全链路验收与独立复核 | WO-02～WO-05 完成；测试环境/凭证授权；数据夹具审批 | `PROPOSED_NOT_APPROVED` | `NOT_GRANTED` |

## 2. 各工单详细规划

### WO-02 — Business API 只读合同与安全语义冻结

| 字段 | 规划内容 |
|---|---|
| 目标 | 在不改代码/数据库/OAuth 的前提下，由 Owner 对最小只读 Business API 合同、Scope、认证、错误体、审计与数据最小化作出决策，并形成可冻结合同文本 |
| 输入 | 01～07 报告；`WO-INT-01` 的 D-INT 台账；当前 v4 `product.read` 实现与 `product_read` 限制 |
| 范围内（建议） | 定义是否/如何提供产品列表搜索、按业务键详情、产品文档摘要、版本摘要、Parser Run/QC/产物摘要的只读端点；字段白名单/分页/排序/过滤/空值语义；数据来源披露；`product.read` v4 兼容策略；新 Scope 命名与矩阵（含 `evidence.read` 冲突处理，但首期不授权）；OAuth Client Credentials/Token TTL/Keycloak 角色/撤销；400/401/403 已冻结行为与 500/503/429/JWKS 故障错误体；审计字段/保留/访问控制；不暴露内部路径/Evidence/参数（除非另行决策） |
| 范围外（明确禁止） | 任何源码实现、DB 迁移、Keycloak 注册/修改、真实凭证、Scope/ACL 变更、部署、Push、Evidence 首期开放、正式参数发布 |
| 交付物 | 合同决策包：端点/字段 schema、Scope-Endpoint 矩阵、错误与审计规范、数据最小化与路径禁止清单、D-INT 决策台账、冻结/未冻结结论；独立 Reviewer 复核（如 Owner 要求） |
| 验收条件 | Owner 逐项裁定并记录 approved scope/exclusions；D-INT 不再处于未记录状态；合同版本与基线提交固定（若授权提交审核仓库，需另行明确 push 授权） |
| 主要风险 | 端点过度扩张导致泄漏/权限蔓延；Scope 命名冲突；把候选设计误当冻结；未定义 500/503 错误合同 |

### WO-03 — Ds Bit Admin 只读投影与数据桥接

| 字段 | 规划内容 |
|---|---|
| 目标 | 在 Ds Bit 内部建立从 Admin 产品/文档/版本/Run/产物/QC 到对外只读模型的受控数据投影或查询能力，使 Business API 能返回 WO-02 冻结的最小字段，同时保持内部定位不外泄 |
| 范围内（建议，需单独授权） | 投影/查询层设计、只读 schema/view 或受控服务、数据来源/同步/一致性/对账策略、失败与审计；将 `product.read` 数据源从仅 `icpdf_wp02_test` 测试路径如何过渡到受控投影（仅测试/隔离环境先行）；为列表/搜索/文档摘要/产物/QC 提供只读 Business API 实现；继续保留 v4 单接口兼容或明确版本策略；不暴露 `storage_relpath/source_origin_path/run_dir` |
| 范围外 | Morrishk 代码；生产 DB 写入/迁移；真实 Keycloak；上传/解析/审核/发布写 API；正式参数建模（留给 WO-06B）；Evidence 明细首期开放；生产部署 |
| 前置授权 | WO-02 合同冻结；若涉及 DDL/迁移/DB 角色/ACL，须另行明确数据库变更授权；本轮不得把现有只读测试迁移当作已批准修改生产 |
| 交付物 | 数据投影设计、迁移/回滚脚本草案或获批实现、只读查询/接口实现、权限/审计测试、隔离环境验证证据、路径/字段泄漏负向测试、兼容性说明 |
| 验收条件 | 每个对外字段均可映射到 Ds Bit 权威数据并带来源/状态；不存在直连 Db 绕过投影；列表/搜索/文档/摘要合同测试通过；内部路径零泄漏；`NOT_PRODUCED`/`PASS_WITH_WARNINGS` 原样保留；现有 v4 字段不变（除非合同明确变更） |
| 主要风险 | 同步/投影陈旧导致错误展示；把 Admin 行自动当公开；权限过滤遗漏；文档版本/当前 Run 语义混淆；DDL 扩大范围 |

### WO-04 — Morrishk OAuth Client 与真实只读 Provider

| 字段 | 规划内容 |
|---|---|
| 目标 | 在 Morrishk 服务端实现真实 OAuth 2.0 Client Credentials 客户端与 `DsBitProductProvider` 只读方法，使 Morrishk 能在受控测试环境安全调用 WO-02/03 冻结的 Business API；默认保持 mock/禁用，启用必须显式配置且 fail-closed |
| 范围内（建议，需单独授权） | 服务端 HTTP Client、OAuth token 获取/缓存/提前刷新/超时/重试上限/故障映射；Scope 请求仅限获批；映射合同 DTO 到 Morrishk ProductView/查询 DTO；`ProductServiceFactory` 真实 Provider 接入；配置/密钥只从服务端环境读取；审计/脱敏日志；禁用/未配置/上游失败时 fail-closed 且不回退 mock；单测/隔离集成测试 |
| 范围外 | 前端 UI 大改（WO-05）；Ds Bit 代码；真实 Keycloak Client 注册/修改/Scope 授予；生产凭证/生产数据/部署；写操作/Evidence 首期读取/正式参数 |
| 前置授权 | WO-02 合同与 WO-03 可用；测试 Keycloak Client/Scope/凭证独立授权；不得复用生产凭证 |
| 交付物 | 真实 Provider 实现与配置文档、密钥/环境变量清单（不含真实 secret）、OAuth 边界测试（401/403/超时/500/刷新/并发）、协议/DTO 映射测试、fail-closed 负向测试、日志脱敏证据 |
| 验收条件 | 默认配置不发起外部请求；启用后只访问获批端点和 Scope；token 不落浏览器/日志；上游错误按合同映射且不泄漏；不返回 mock 替代；测试覆盖真实受控 Business API 端到端读取；无直连 DB/文件 |
| 主要风险 | 凭证泄漏；重试风暴/刷新并发；错误回退 mock；DTO 未严格校验导致字段注入；测试凭证误连生产 |

### WO-05 — Morrishk 前台/后台只读集成 UI

| 字段 | 规划内容 |
|---|---|
| 目标 | 在统一后的 Morrishk 基线上实现只读产品查询/详情与后台“Ds Bit 资料与解析”面板；不提供上传/删除/解析启动/审核/发布 |
| 范围内（建议，需单独授权） | 先由 Owner 决定前台基线统一（`058d4c3` 与 `0146cee` 分叉处理），再实现公开前台只读产品搜索/详情/文档摘要/解析/QC 摘要展示、来源与合成标识；管理后台 Stage 2-C 产品详情只读面板；空/错误/加载/服务不可用状态；响应字段白名单；浏览器不接触 token；仅调用 Morrishk 同源 BFF；可访问性/响应式与隔离测试 |
| 范围外 | 上传 PDF、删除/替换产品/文档、启动/取消 Parser、创建/修改 Candidate/Evidence/Review、link/unlink 文档、发布产品生命周期或正式参数、展示 Evidence 明细/内部路径/Artifact 原始内容下载；不修改已验收 Stage 2-C 记录/UI 自动化测试；不处理本地写凭据 OPEN |
| 前置依赖 | WO-02/03/04；Owner 批准前台基线合并策略；无 Ds Bit 直接调用 |
| 交付物 | 页面/组件与 BFF 映射实现（获批后）、API 错误/空状态测试、Playwright/隔离 UI 测试与截图、字段白名单/路径泄漏扫描、可访问性与来源披露证据 |
| 验收条件 | 只读 UI 无写操作入口；字段与合同一致；`NOT_PRODUCED`/`PASS_WITH_WARNINGS`/null 版本显示正确；无内部路径/token；Mock 数据不被标为真实；已接受 Stage 2-C 文件不被意外改写；默认配置仍合成/禁用标识 |
| 主要风险 | 基线分叉导致重复实现/回归；把本地 `pdfId/hasPdf` 当 Ds Bit 文档；缓存过期展示；UI 泄漏内部引用；误加写按钮 |

### WO-06 — Evidence/Candidate 与正式参数能力（分段独立决策）

| 字段 | 规划内容 |
|---|---|
| 定位 | **默认不启动**；仅登记为未来独立能力，不纳入本首期成功路径。必须先由 Owner 对 Evidence Scope 与正式参数发布作出明确决策，再分别立单。 |
| WO-06A（可选，只读评估/接口设计） | 评估/设计 Candidate/Evidence 对外只读接口与独立 `evidence.read` Scope 合同；明确与 `product.evidence.read` 命名冲突；设计 Evidence 最小字段/截图/路径/权限/审计/保留；不得在 WO-06A 自动开放或扩大首期 Scope；如需实现须独立授权 |
| WO-06B（独立，不随 06A 自动启动） | 设计正式参数实体/版本、来源 Candidate/Evidence 不可变引用、R3 审核与 R4 发布职责分离、发布/撤回/替代/回滚、幂等/并发、审计保留、QC warnings/来源披露保留；实现前须独立 Owner 决策与工作单；**不允许把 CONFIRMED 自动发布** |
| 范围外 | 在首期 API/UI 中夹带 Evidence 读取或 Artifact 原始文件下载；未授权创建/修改 Review；任何正式参数发布成功路径；复用 `product.read` 绕过 Evidence Scope |
| 交付物（若启动） | 独立决策包与合同变更、数据模型/迁移评审（另授权）、实现与测试、独立安全复核、发布负向/审计验证 |
| 验收条件（若启动） | 与 WO-02 分开的 Scope 授权；Evidence 与产品读权限完全隔离；正式参数发布有独立状态机与发布审计，任何非授权角色/路径不能发布；当前 `formal_parameter_count=0` 的基线不被偷偷改写 |
| 当前建议 | 保持 `evidence.read` 不授权；正式参数仅设计/不实现；若 Owner 决定暂不启动，WO-06 保持未立项注明，不得阻塞首期只读集成 |

### WO-07 — 受控端到端集成验收

| 字段 | 规划内容 |
|---|---|
| 目标 | 在隔离测试环境中按 07 报告执行 WO-02～WO-05 的真实受控联调与验收，形成独立证据包和 Reviewer 复核结论 |
| 范围内（建议，需单独授权） | 准备隔离环境/测试夹具（建议 1 个合成 PDF，来源标识明确）、测试 Keycloak Client/Scope、测试库与测试账号；执行 07 的 BASE/API/CHAIN/MR/E2E 用例；负向、权限、篡改、泄漏、审计、冲突测试；整理证据 SHA-256 与独立复核；Owner 验收 |
| 范围外 | 生产数据/生产库/生产凭证、十份 PDF 批量解析、生产部署/灰度、远程 Push、正式参数成功发布、Evidence 首期开放、修改已接受基线或既有证据 |
| 前置依赖 | WO-02～WO-05 完成并有获批交付物；测试环境与凭证授权；数据夹具审批；独立 Reviewer 可用；WO-06 不阻塞首期且不得夹带执行 |
| 交付物 | 测试计划执行记录、脱敏请求/响应/日志/截图/HAR、隔离 DB 只读快照、产物 SHA-256 清单、负向/安全测试报告、披露清单、独立 Reviewer 报告、Owner 验收记录 |
| 验收条件 | 07 §5 全部通过；无触发停止条件；所有证据可复算； Reviewer 给出 `PASS` / `PASS_WITH_DISCLOSURE` / `FAIL`；验收范围明确排除生产部署/正式参数发布/Evidence 首期开放；后续动作另行授权 |
| 主要风险 | 混入 Mock/合成数据导致“假通过”；测试数据来源不清；用 Admin 内部接口绕过 Business API；遗忘路径/token 泄漏扫描；测试后擅自清理/改写证据 |

## 3. 依赖关系与建议执行顺序

```text
WO-02（合同/安全语义冻结，先决策；不改代码）
   │
   ├──> WO-03（Ds Bit 只读投影/接口实现；DB/ACL 若要变更另授权）
   │       │
   │       └──> WO-04（Morrishk OAuth + 真实只读 Provider，测试 Client 另授权）
   │                   │
   │                   └──> WO-05（前台/后台只读 UI；先解决基线分叉）
   │                               │
   │                               └──> WO-07（隔离环境受控 E2E + 独立复核/验收）
   │
   └──> WO-06（仅独立决策/不阻塞首期；06A Evidence 与 06B 正式参数发布均须另行授权，默认不启动）
```

**建议的下一步（待 Owner 决定）**：

1. 先审阅本 handoff 的 01～08 报告与 `09-evidence-sha256.txt`，决定是否接受其只读结论与实施计划；
2. 仅针对 **WO-02** 发布明确决策/授权（合同范围、Scope 命名、OAuth/错误/审计/是否首期不开放 Evidence 与正式参数）；**未获授权前不启动 WO-03～WO-07 编码**；
3. 同时决定 Morrishk 前台基线（`058d4c3` 与 `0146cee` 分叉）如何在后续合并/取舍；本工单不合并、不提交、不推送；
4. 保持 `DSBIT_PRODUCT_READ_ENABLED=false`、`PRODUCT_DATA_PROVIDER=mock`、`evidence.read` 不授权、正式参数发布不立项/不授权，直到独立工单明确变更这些状态。

## 4. 本工单（Handoff-01）边界确认

- 本轮只生成 8 份报告 + `09-evidence-sha256.txt`；未修改 Morrishk/Ds Bit 业务源码、测试、数据库、权限、OAuth/Keycloak、API 合同、配置文件；未上传/解析 PDF、未触发 Parser、未创建/修改审核或正式参数、未部署、未提交、未 Push、未清理任何既有测试数据/证据。
- `WO-02`～`WO-07` 仅为本报告中的规划编号；本报告不构成任何实施授权、合同冻结、预算/排期批准或验收结论。