# 07 — 端到端验收方案

| 字段 | 内容 |
|---|---|
| 报告日期 | 2026-12-30（Asia/Shanghai） |
| 方案性质 | 后续受控实施与验收计划；**本轮未执行任何测试/联调、未连接任何服务或数据库** |
| 验收目标 | 在获得独立授权且隔离的受控环境中，证明 Morrishk 只能经受控 Ds Bit Business API 获得最小允许数据，全链路可追溯、fail-closed、不泄漏内部路径、不自动发布正式参数、不伪造成 PASS/NOT_PRODUCED |
| 数据边界 | 默认仅使用专用合成测试 PDF 夹具与隔离测试库/测试 OAuth 客户端；**不上传或批量解析十份 PDF、不访问生产数据、不写生产、不部署、不推送**；任何真实数据/生产环境验证须另行 Owner 授权 |
| 验收角色建议 | 实施方（开发/运维，按获批工单）、独立 Reviewer（只读复核代码/证据）、R3 审核测试账号、R4 发布测试账号、Owner 验收人；R3/R4 必须为不同账号 |

## 0. 证据口径与原则

- 本报告中的测试用例、环境与通过条件均为 **Agent 推断或建议**；当前未执行，不能作为已完成验收。
- 验收证据必须区分：
  - **已由代码证实**：固定提交源码与文件；
  - **已由测试证实（本次执行）**：仅指后续在隔离环境真实执行产生的日志/JUnit/JSON/截图/DB 查询结果；
  - **仅文档声明**：历史报告结论；
  - **尚未验证 / 被阻断**：未执行或权限/环境不允许项。
- 真实集成验收不得引用 Mock/Synthetic 结果冒充：Mock 测试只能证明本地行为；只有经过真实受控 Business API 的调用链才可标为“真实集成已验证”。

## 1. 前置条件与授权门（Prerequisite Gates）

| 门 | 条件 | 当前状态（本工单核查） | 不满足时的处理 |
|---|---|---|---|
| G0 | 固定代码基线（Morrishk、Ds Bit、Parser）与工作区状态记录；无未披露改动 | 基线见 01；Morrishk 工作区非干净（既有 Stage 2-C 未提交项），rev1 未合并 | 先冻结验收提交/构建产物，记录 diff；不清理/不自动提交 |
| G1 | WO-02 Business API 合同/Scope/OAuth/错误语义完成 Owner 决策并冻结 | `CONTRACT_PROPOSED`、D-INT 未决、`NOT_GRANTED` | 不得启动真实 API 合同验收；仅能做内部只读检查 |
| G2 | WO-03 Admin `dsbit_admin` → 对外只读投影/API 实现完成并获授权 | 当前无桥接、无列表/搜索/文档摘要/产物外部 API | 不得把 Admin 本地预览当对外 API 验收 |
| G3 | 测试 Keycloak Client、Scope、凭证、网络/TLS/CORS 拓扑已独立授权配置 | 未授权、未检查 | 真实 OAuth 联调 `BLOCKED`；不得注册/修改真实 Client 或复用生产凭证 |
| G4 | 隔离测试库与测试夹具准备完毕，含只读/写入测试账号与测试数据来源标记 | 当前未连接；本地写凭据既有 `OPEN` 属独立事项 | 未准备则不得执行需要真实数据的用例 |
| G5 | R3/R4 独立测试账号、审计 sink、日志脱敏策略可用 | 未配置/未验证 | 审核/发布负向用例做静态检查，不能以真实审核替代 |

**建议顺序**：WO-02 → WO-03 → WO-04 → WO-05 → WO-07 受控 E2E；WO-06（Evidence/正式参数）单独授权、不阻塞首期，也不得在首期“顺手”测试成功发布。

## 2. 分阶段验收路线

| 阶段 | 范围 | 允许动作（需独立授权后） | 退出门 |
|---|---|---|---|
| P0 基线只读 | 核对固定提交、迁移、合同、工作区 diff、六类产物样本与哈希 | 只读检查/哈希复算 | 01～06 报告与证据索引一致；无未披露改动 |
| P1 Ds Bit 内部链路 | 在隔离库登记测试文档/版本、上传 1 个测试 PDF、启动 1 次 Parser、核对六类产物/DB/verify | 隔离测试库与本地存储写入（需测试环境授权） | 六类产物分类正确；`DERIVED_PDF NOT_PRODUCED`；哈希 100% 匹配；QC warnings 保留；无路径泄漏 |
| P2 Business API 合同 | 使用测试 OAuth 客户端/测试 Token 验证 `product.read` v4 与（若冻结）新增只读端点、Scope、错误映射、审计 | 仅隔离测试环境；仅获批只读端点 | 认证/Scope/资源存在性/错误体/审计通过；禁止 Mock 回退；无内部路径 |
| P3 Morrishk 真实 Provider | 开启受控测试配置的 `PROVIDER=dsbit` / `DSBIT_PRODUCT_READ_ENABLED=true`，仅连接测试 Business API | 修改测试环境配置（需授权），不改生产 | 成功读取授权范围数据；断开/401/403/500 时 fail-closed；无 Mock 回退 |
| P4 前台/后台只读 UI | 展示产品摘要、文档摘要、解析/QC 摘要、`NOT_PRODUCED` 状态；错误/空/加载/来源披露 | 浏览器验收（隔离环境） | 无上传/删除/解析/审核/发布按钮；无内部路径/token；合成/真实来源标识正确 |
| P5 解析→审核负向闭环 | 启动 1 次隔离 Parser Run；R3 创建/修订 Review；验证仅记录 Review、不产生正式参数、不自动发布；R3/R4 权限互斥 | 仅隔离测试数据；需明确授权 R3 测试审核 | Review append-only/revision 冲突/权限拒绝/`formal_parameter_count=0`/`auto_published=false` 全通过 |
| P6 独立复核与 Owner 验收 | Reviewer 只读复核、证据 SHA-256 清单、披露与遗留项 | 只读复核 | 形成独立报告与 Owner 决定；生产部署/正式参数发布另行授权 |

## 3. 测试用例矩阵

> 用例编号仅为本方案规划；执行时必须形成独立日志与证据文件。

### 3.1 基线、配置与安全边界

| ID | 场景 | 预期结果 | 证据 |
|---|---|---|---|
| BASE-01 | 记录 Morrishk/DsBit/Parser 固定 commit 与工作区状态 | 与验收包声明一致；任何 dirty 文件列入披露，不自动清理/提交 | `git rev-parse`、`git status --porcelain`、diff 哈希 |
| BASE-02 | 默认 Morrishk 配置（mock、DsBit 关闭） | `product-finder` 显示合成标识；不发起真实 DsBit 请求 | 配置快照、网络/日志、页面截图 |
| BASE-03 | 将 `PRODUCT_DATA_PROVIDER` 设为非 mock 或打开 DsBit 开关但未配置真实 Provider/凭证 | 服务 fail-closed，返回受控不可用；不构造 Mock 替代、不泄漏内部错误；不发起外部 I/O | 单测/HTTP 响应/日志脱敏检查 |
| BASE-04 | 检查 Morrishk 代码/配置是否存在直连 DsBit DB/Admin 文件路径 | 不存在；代码扫描、配置、依赖/环境变量均无 DB 连接串或内部路径 | 静态扫描报告、配置清单 |
| BASE-05 | 检查 `evidence.read` 是否被授予 Morrishk 测试 Client | 未授予；首期测试 Client 无该 Scope；相关端点不存在或拒绝 | Token 声明解析、403(a) 响应、Scope 配置快照 |

### 3.2 Business API v4 认证 / Scope / 输出

| ID | 场景 | 预期结果 | 证据 |
|---|---|---|---|
| API-01 | 无 `Authorization` 头请求 `GET /product/read/{document_id}` | 401 `MISSING_CREDENTIALS`，固定错误体 + `WWW-Authenticate`，不触达 repository | HTTP 请求/响应、审计事件 |
| API-02 | 无效签名/过期/错误 issuer/audience/kid 的 Bearer Token | 统一 401 `INVALID_TOKEN`，不泄漏具体失败细节 | HTTP 响应、负向测试日志 |
| API-03 | 合法 Token 但无 `product.read` scope | 403(a) `FORBIDDEN` + `insufficient_scope` 挑战头，repository 调用数为 0 | HTTP 响应、mock repository/spy 计数 |
| API-04 | 合法 Token + `product.read`，请求不存在或不可见 `document_id` | 403(b) 最小错误体、无 `WWW-Authenticate`，与 400/401 不可区分存在性 | HTTP 响应、对比测试 |
| API-05 | 合法请求已存在文档 | 200 仅 8 个字段，模型 `extra=forbid` 校验通过；无 life/Evidence/参数/路径/内部 ID 字段 | 响应 JSON schema 校验、字段白名单测试 |
| API-06 | 身份维度组合：仅 brand 未确认、仅 mpn 未确认、两者未确认、两者确认 | 前三种 `uid` 与 `pbk1` 必须为 null；双确认才允许非 null；`identity_status` 两维独立；`document_version` 字段必在，可 null | fixture 参数化测试、响应对比 |
| API-07 | 重复/畸形认证头、token 放在 query/form、非 Bearer scheme | 按 v4 400 `INVALID_REQUEST` / 401 `MISSING_CREDENTIALS` 固定语义，不误放行 | 认证边界参数化测试 |
| API-08 | 500/503/JWKS 不可用/数据库异常（若已冻结新错误合同） | 按获批错误合同返回统一错误体并保留 correlation_id；不返回内部路径/SQL/堆栈；不降级 200，不回退 Mock | 故障注入日志、响应体、审计 |
| API-09 | 审计 sink 写失败 | 按已冻结策略执行（当前成功读取 fail-closed）；无不含审计的成功响应；记录固定告警字段 | 故障注入、审计日志 |
| API-10 | 访问日志/审计/错误日志扫描 | 无 token/secret、无内部路径、无 Evidence 全文、无完整响应体 | 日志扫描报告 |
| API-11 | 对未冻结/未授权端点（列表、搜索、Evidence、产物内容、写操作）发请求 | 仅当获批实现后测试其正确权限；未获批的返回 404/405/合同定义拒绝，不意外暴露 Admin 接口或内部预览 | 路由清单、负向 HTTP 探测（隔离环境） |

### 3.3 内部数据链与六类产物（隔离测试库）

| ID | 场景 | 预期结果 | 证据 |
|---|---|---|---|
| CHAIN-01 | 登记测试文档 + 1 个合成 PDF 版本（标注合成来源） | 文档/版本状态正确，SOURCE_PDF 登记且哈希匹配，`data_origin` 为合成/测试来源，未触发 Parser | DB 只读快照、Admin API 日志、文件哈希 |
| CHAIN-02 | 启动 1 次 Parser Run | Run 经过 QUEUED→RUNNING→COMPLETED；固定 Parser commit 校验；根 manifest 哈希记录；无并发活跃 Run 冲突 | Run 记录、manifest、子进程日志、时间线 |
| CHAIN-03 | 六类产物登记核对 | 5 类实际产物 REGISTERED；`DERIVED_PDF` 为 `NOT_PRODUCED`，无文件/哈希/大小/定位；排除 PNG、日志、重复 source 不登记 | DB artifact 查询、manifest 分类核对 |
| CHAIN-04 | Artifact verify / content 完整性 | 23/23 manifest 文件本地独立复算一致（样本基准）；篡改测试文件后 verify 失败、content 拒绝；缺失文件时 verify 失败，不把登记行当文件存在 | SHA-256 清单、负向篡改测试、HTTP 响应 |
| CHAIN-05 | 根 manifest 异常：commit 不匹配、缺必需文件、未列 manifest 的多余文件/PDF、计数不一致 | fail-closed，Run FAILED 对应 `failed_stage`；不登记不完整产物；不更新版本为成功；保留受限错误信息 | 负向夹具日志、Run 状态、DB 快照 |
| CHAIN-06 | QC 结果保留 | `PASS_WITH_WARNINGS` 原文保留，warnings 计数与内容不被改写成 PASS；`FAIL` 不进入成功终态 | qc_report、Run/Version DB 与 API 响应对比 |
| CHAIN-07 | 候选/Evidence 计数与关联 | 当前样本 16 原始候选/16 Evidence/3 quarantined 参数/1 skipped row group；Evidence 与参数 evidence_ids 对得上；无 missing evidence | 解析 JSON 与 DB/内部结果接口对比 |
| CHAIN-08 | R3 创建/修订审核（CONFIRMED/REJECTED/DEFERRED） | 审核记录 append-only，revision 递增，`supersedes_review_id` 正确；旧记录不被覆盖；409 处理并发 revision 冲突 | 审核 API 日志、DB 记录、并发测试 |
| CHAIN-09 | R3/R4 权限边界 | R1/R2/R5 无法审核；R4 不能调用 `review.act`；R3/R4 不能同账号；R3 无法发布生命周期；越权返回 403 | 权限矩阵参数化测试、响应 |
| CHAIN-10 | 审核后正式参数负向断言 | `formal_parameter_count` 仍为 0；`formal_parameter_set.parameters=[]`；无正式参数写入；`auto_published=false`、`formal_parameter_count_unchanged` 返回当前计数 0；不因 CONFIRMED 自动发布 | DB 查询、结果接口、审计 |
| CHAIN-11 | 正式参数发布端点探测 | 无发布端点；即使尝试非法请求也不产生正式参数/生命周期发布；不得执行成功发布 | 路由清单、负向请求、DB 快照 |

### 3.4 Morrishk 真实 Provider 与只读 UI（需 WO-02/03/04/05 完成后）

| ID | 场景 | 预期结果 | 证据 |
|---|---|---|---|
| MR-01 | 测试环境仅配置一个合法测试 Client/Scope（`product.read` + WO-02 冻结读 Scope） | 仅服务端持有凭证；Token 不进入浏览器/日志；可成功调用获批端点 | 配置脱敏快照、Token 不落日志扫描、网络记录 |
| MR-02 | 产品列表/搜索（若合同冻结并实现） | 只返回合同字段；分页游标稳定；无内部 ID/路径；合成来源标识正确 | API/页面/截图、响应 schema |
| MR-03 | 产品详情/文档摘要 | 展示品牌/MPN/身份状态/文档摘要/解析/QC 状态；`NOT_PRODUCED` 显示正确；`document_version=null` 显示无可靠版本；不展示价格/库存假数据 | 页面截图、DOM/网络比对 |
| MR-04 | 后台 Stage 2-C 只读面板 | 只显示资料/解析摘要与“未关联/无数据”状态；无上传/删除/解析/审核/发布按钮；无 DsBit Admin 内部 API 调用 | 页面截图、路由/网络审计 |
| MR-05 | 上游 401/403/404/500/超时/断网 | 前端显示统一不可用/无权限，不区分资源存在性；fail-closed，无 Mock 回退；无堆栈/路径/token；可重试但不无限重试 | 故障注入、截图、日志扫描 |
| MR-06 | 合成数据 vs 真实数据标识 | 合成夹具显示合成披露；真实测试数据按合同显示来源；不混用；不把 Mock 标成真实 | 页面/来源元数据检查 |
| MR-07 | 浏览器安全边界 | 无跨域直连 Ds Bit Admin；无 token/Cookie 暴露；无内部存储路径出现在 HTML/JS/JSON | 浏览器网络 HAR（脱敏）、源码/响应扫描 |

### 3.5 真实集成与正式发布负向断言

| ID | 场景 | 预期结果 | 证据 |
|---|---|---|---|
| E2E-01 | 受控隔离环境从 Morrishk 测试页面读取 Ds Bit 测试文档摘要（仅获批范围） | 只经 Business API；返回数据与 Ds Bit 内部基线可追溯；无直连 DB/文件；请求全链路有 correlation/audit | HAR（脱敏）、两端日志、correlation 关联、DB 只读快照 |
| E2E-02 | 修改/撤回测试数据后下一次读取 | 不展示陈旧发布状态；缓存策略符合合同；不可见资源统一拒绝；不泄漏存在性 | 变更时间线、响应对比 |
| E2E-03 | 审核 CONFIRMED 后检查 Morrishk 可见数据 | 不出现“正式参数已发布”；不出现正式参数值；`formal_parameter_count` 保持 0；无自动发布事件 | 两端响应/DB/审计对比 |
| E2E-04 | 正式参数发布独立授权缺失时尝试任何发布路径 | 无可用发布接口/权限被拒绝；不产生正式参数；不在 Morrishk 出现发布按钮 | 负向探测、权限快照、页面截图 |
| E2E-05 | 证据/产物内容越权访问（首期） | `evidence.read` 拒绝；Artifact 原始内容下载不可用；无内部路径 | 负向请求、响应体、日志 |
| E2E-06 | 全链路数据来源与披露核对 | 所有测试数据可追溯为合成/测试夹具；不出现真实生产数据；验收报告中不存在“Mock 通过=真实集成通过” | 数据血缘、来源清单、报告交叉核对 |

## 4. 必须提交的验收证据

1. **固定基线**：Morrishk、Ds Bit Admin/API、Parser 的 commit、分支、`git status --porcelain`、测试构建产物哈希；任何既有 dirty 状态列入披露。
2. **测试执行记录**：命令、退出码、开始/结束时间、环境变量脱敏快照、测试日志/JUnit/JSON/截图（UI）。
3. **API 证据**：脱敏 HTTP 请求/响应、状态码、错误体、Scope 声明摘要（不记录 token 原文）、审计事件与 correlation_id；负向用例必须给出具体拒绝行为。
4. **数据库只读证据**：隔离库查询结果快照（文档/版本/Run/Artifact/Review/Formal 计数）、只读事务标记或只读账号说明；禁止生产库。
5. **文件与哈希证据**：六类产物清单、根 manifest、独立复算 SHA-256/大小、`DERIVED_PDF NOT_PRODUCED` 证明；篡改/缺失负向结果。
6. **权限证据**：R1～R5 权限矩阵执行结果、R3/R4 账号分离、`evidence.read` 未授予证明、越权拒绝记录。
7. **泄漏扫描**：日志、响应、截图、HAR、告警中检索 token/secret、内部路径、文件名、DB 连接串、Evidence 原文；记录检索命令与结果。
8. **披露与遗留项**：未执行/被阻断用例、环境限制、既有本地写凭据 `OPEN`、人工现场验收 `DEFERRED/NOT_TESTED`、未授权生产部署/推送等。

## 5. 通过标准（Exit Criteria）

### 5.1 必须全部满足（首期）

- G0～G5 对应授权与环境前提有记录；未授权项未被偷偷执行。
- API-01～API-07、API-10 全部通过；API-08/09 按已冻结策略通过；API-11 负向边界通过。
- CHAIN-01～CHAIN-11 在隔离测试库通过，且：
  - 六类产物分类正确，`DERIVED_PDF=NOT_PRODUCED`；
  - 23/23 样本文件哈希独立复算一致（或新夹具同等完整性）；
  - `PASS_WITH_WARNINGS` 保留；
  - 审核 append-only/revision/权限互斥通过；
  - 正式参数计数保持 0，无自动发布。
- MR-01～MR-07 在获批只读 UI 下通过；无内部路径/token/写按钮/直连 DB 或文件。
- E2E-01～E2E-06 全通过，且不包含生产数据、不执行成功正式参数发布。
- 所有证据经 SHA-256 清单固定；独立 Reviewer 给出明确结论（`PASS` / `PASS_WITH_DISCLOSURE` / `FAIL`），披露项完整。
- Owner 明确接受验收范围；生产部署、远程 Push、正式参数发布、OAuth/Scope/ACL 变更等仍保持各自独立的未授权状态。

### 5.2 任一条件触发即停止（Stop / FAIL）

- 任何 Mock/Synthetic 数据被标记为真实 Ds Bit 集成结果。
- 任何内部路径、内部文件名、`storage_relpath/source_origin_path/run_dir`、DB 连接信息、Token/Secret、Evidence 原文/截图泄漏至浏览器、对外响应或日志。
- 任何 `DERIVED_PDF` 被伪造为存在/有哈希/可下载；任何 `NOT_PRODUCED` 被改写为成功。
- 任何 `PASS_WITH_WARNINGS` 被改写为无警告 PASS；任何 QC 通过被当作自动发布。
- 任何 Review `CONFIRMED` 导致正式参数产生、`formal_parameter_count` 非零或出现自动发布。
- 任何 Morrishk 直连 Ds Bit PostgreSQL / Admin 文件目录 / 底层存储，或绕过 Business API 的调用。
- 任何未授权写操作（上传、启动 Parser、修改 Candidate/Evidence/Review、发布生命周期/正式参数、改 DB/权限/OAuth/合同、部署、Push）发生。
- 使用了生产数据或生产库，或未授权真实 Keycloak Client/真实凭证。

## 6. 遗留与边界说明

- 本报告不是执行结果；本轮未启动任何测试环境。P1～P6 均需后续独立工作单授权后实施。
- 历史 Stage 2-C UI 自动化 16 passed、人工现场验收 `DEFERRED/NOT_TESTED`、本地写凭据 `OPEN` 属于既有 Stage 2-C 披露，不得通过本集成工单“补跑/修复/关闭”；应保持原验收记录不变。
- 首期验收不测试成功正式参数发布，不开放 `evidence.read`，不开放 Artifact 原始内容下载；这些属于独立决策与工作单。
- 生产部署、远程 Push、清理既有测试数据/证据、替换已接受基线均未授权，验收完成后也不自动获得授权。