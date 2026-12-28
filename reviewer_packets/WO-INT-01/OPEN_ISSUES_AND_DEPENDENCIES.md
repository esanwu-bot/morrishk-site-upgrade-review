# OPEN_ISSUES_AND_DEPENDENCIES — 未决事项、风险与依赖

| 字段 | 内容 |
|---|---|
| 文档性质 | `PROPOSED` 决策包未决清单；不授权解决其中任何实现项 |
| 记录日期 | 2026-12-28 |
| 当前结论 | 本包仅到 `CONTRACT_PROPOSED`；全部 D-INT-01~12 待 Owner 决策；独立 Reviewer 尚未复核 |

## 1. 未决事项清单

| ID | 严重度 | 未决事项 | 现状/影响 | Owner 决策/依赖 | 状态/标签 |
|---|---|---|---|---|---|
| OI-01 | 高（阻断后续授权） | D-INT-01 至 D-INT-12 均未由 Owner 逐项决定 | 本包只能作为提案；不能宣称契约/安全语义已批准，不能进入实现或冻结 | 逐项填写 `OWNER_DECISION_MATRIX.md` 汇总表 | `NOT_DECIDED`（待决） |
| OI-02 | 高（评审完整性） | 本交付包尚无正式独立 Reviewer 复核记录；前序盘点包亦披露“尚无正式 PR Review 记录” | 本包状态只能为 `CONTRACT_PROPOSED`，不可写 `CONTRACT_REVIEWED`/`CONTRACT_FROZEN` | Reviewer 按固定 Commit/文件核验后出具 `PASS`/`PASS_WITH_DISCLOSURE`/`BLOCKED`/`FAIL` | `NOT_REVIEWED`（待评审） |
| OI-03 | 高（命名冲突） | `evidence.read`（Scope v2 既有 Owner 接受口径）与 `product.evidence.read`（候选 v1）冲突 | 若未来 Evidence 开放而未统一命名，会导致 scope 重复/权限语义混乱 | Owner 在 D-INT-07 决定唯一名称；本包推荐 `evidence.read`；不得并存 | 待决 |
| OI-04 | 高（候选与现行差异） | 候选 Business API v1 与现行 v4 存在多处未对齐：候选 16 操作/15 业务端点/5 scope、统一分页与 20 错误码、候选 OAuth opaque token 方向 vs 已决 JWT、路径 `/products/{pbk}` vs 现行 `/product/read/{document_id}`、404 `PRODUCT_NOT_FOUND` vs D-28 403 等 | 候选 v1 仍 `CANDIDATE_NOT_FROZEN`，75 组合确认 0/75；不能被本包或现行 v4 自动采用 | 后续另行契约评估/冻结工单；Owner 明确是否继续沿用候选或仅以 v4 最小面为准 | 候选未冻结；差异待决 |
| OI-05 | 高（错误契约缺口） | Q10d 明确遗留：JWKS 故障时外部 HTTP 状态码与响应体仍待决定；当前实现为内部异常边界空体 500 | 对外契约未定义该故障行为；调用方无法区分基础设施故障与内部错误 | Owner 在 D-INT-08 决定：推荐暂维持空体 500 fail-closed；若改 503/504 或带体错误，须走契约变更/冻结 | `OPEN` |
| OI-06 | 高（审计设计与实现不一致） | 当前最小 D-15 实现与 D-15 设计 v1.1 的差异：字段集（缺 `event_id`/`caller_status`/`result_summary`/`document_id` 值等）、成功路径审计失败为 fail-closed vs 设计 A5 fail-open+独立告警、client_ip A4 未定、存储介质 A6/到期 A7/访问名单 A8 未定；设计 v1.1 未再经 Reviewer 最终复核 | 不能把设计要求写成已实现；也不能把当前最小实现写成完整 D-15 合规；生产审计存储未授权 | Owner 在 D-INT-09 确认目标与阶段边界；审计存储另行申请；Reviewer 复核实现差距 | 部分实现；`NOT_AUTHORIZED`（完整生产存储） |
| OI-07 | 中-高（认证相关未决） | Q2b（refresh token）、Q9（client_secret 安全交接/轮换流程与责任人）、Q11（Morrishk token 获取/缓存/单飞/AS 不可用行为）、Q12（失败分类与重试边界）仍 OPEN；Q10c issuer 实际生效依赖 IQ-10/IQ-22 运维/安全书面确认；Q3a 已选 Keycloak 但部署/Realm/Client/签名密钥/凭据未授权、实态未核实；90 天密钥轮换责任方待书面确认 | 认证链路尚不可集成真实调用方；不能生成/使用真实 client_secret/Token；不能宣称 AS 就绪 | Owner 逐项决定；IQ-10/IQ-11/IQ-21/IQ-22 责任方书面确认；后续实施工单 | `OPEN` / `NOT_AUTHORIZED` |
| OI-08 | 中（运行态未核验） | 本轮未启动服务、未连库、未跑测试；当前 `product.read` 进程/端口/配置/日志、隔离库 `icpdf_wp02_test` 数据与权限、既有测试状态均 `UNKNOWN`；前序 `products=0` 为历史检查，不能当实时数据 | 只能给出源码事实，不能声称当前服务已在运行/已验证通过 | 后续需另获授权做只读/隔离运行验证；实施前重新核对 | `UNKNOWN` / `REPORTED_NOT_INDEPENDENTLY_VERIFIED` |
| OI-09 | 中（资源映射语义） | 一个产品 ↔ 多个 Document/多版本的关系与 `document_id` 唯一映射：当前查询多行直接 `ProductReadAmbiguityError` → 500；未定义同 `document_id` 多版本选择规则；未定义产品级入口 | 产品级查询/Morrishk 完整性展示受限；歧义数据处理路径只有 500 | D-INT-01 决策；后续如扩展产品级 API 需明确版本选择/业务主键唯一性/DB 模型与迁移另行授权 | 待决/`NOT_IMPLEMENTED` |
| OI-10 | 中（可见性策略简化） | D-28 是单租户阶段简化：资源不存在/不可见统一 403，不区分 404；不依赖且不解决 D-24（跨租户共享）、D-34（Resource Access Policy）；D-28 明确不代表全局错误策略最终确定 | 未来多租户/细粒度可见性若启用，需重新评估 D-28 与 404 边界；当前实现必须保持统一 403(b) | Owner 确认 D-INT-08 继续适用；未来 D-24/D-34 另行决策（本包不重开） | 现行决定；未来策略待决 |
| OI-11 | 高（Evidence/Formal Parameter 边界） | 当前无外部 Evidence 接口；T3 Admin 内部 evidence/candidate/artifact 审核数据（如 `auto_published=false`、`formal_parameter_count=0`、无 Formal Parameter 表/模型/API）非 Business API；候选 v1 `product.evidence.read` 与“短原文”未冻结；无 Evidence 状态/可信度外部枚举 | 误把内部审核/候选参数当外部数据会违反最小暴露与基线与授权边界；Evidence 权限隔离必须独立 | Owner 在 D-INT-04 决定 A/B/C（推荐 A）；如未来开放，另立契约、字段白名单、独立 scope、权限与负面测试 | `NOT_AUTHORIZED` / `NOT_IMPLEMENTED` |
| OI-12 | 中（运行保护未实现） | 当前无线程/限流/配额/并发限制/重试/`Idempotency-Key`/DB 语句超时/连接池/业务响应缓存；JWKS 缓存/冷却/3s 已实现；数据库连接超时 5s 固定；429/502/503/504 无映射 | 不能宣称具备生产抗压/抗滥用保护；D-INT-11 阈值依赖 IQ-22 与部署拓扑 | Owner 在 D-INT-11 批准基线与候选数值；若要 429/503 须正式契约变更；实现另行授权 | `NOT_IMPLEMENTED` / 待决 |
| OI-13 | 中（数据保留/缓存政策） | Morrishk 对允许字段的持久化期限、缓存 TTL、是否可展示给公众/匿名页面、缓存失效与清除规则未在 v4 冻结契约中定义；服务端 `Cache-Control`/ETag 未定义；审计 12 个月到期删除/归档（A7）未定 | 过度缓存或陈旧回退可能造成权威来源混淆/数据过期；审计保留未实施 | D-INT-09/10/11 及后续数据政策决定；推荐默认不缓存/短 TTL、不公开匿名展示、不 stale fallback | 待决/`PROPOSED` |
| OI-14 | 低-中（输入边界细节） | `document_id` 精确最大长度/字符集约束在 v4 冻结文本中未在本包确认（D-15 设计亦写 128 仅为候选、未定案）；审计记录 `document_id` 值时的截断规则/标记未定 | 可能影响输入校验、日志长度/DoS 防护与审计一致性 | 核对 v4 原文后由 Owner/契约变更确定；当前不得自行设上限或改行为 | `UNKNOWN` / 待决 |
| OI-15 | 中（Morrishk/旧后台未重核） | Morrishk 主仓库旧后台运行态、前端环境变量等本轮未重连重核；当前 rev1 worktree 默认 `MockProductQueryProvider`，真实 Provider 固定禁用（`DisabledDsBitProductProvider`、`providerBlocked=true`）；真实 Provider/OAuth client 未实现 | 若只按 Morrishk 页面表现会误以为有真实数据；真实 Provider 替换需另立工单与授权 | D-INT-10 确认边界；后续 Morrishk 集成实施工单；旧后台只读盘点另行 | 源码事实 `VERIFIED`；旧后台 `REPORTED_NOT_INDEPENDENTLY_VERIFIED` |
| OI-16 | 中（审核仓库脏工作区） | 审核仓库当前存在大量与本工单无关的未提交/未跟踪文件（删除的 xlsx、其他文档、既有 reviewer packets 等） | 若误提交会混入本工单证据包；本包只应提交 `reviewer_packets/WO-INT-01/` 新增文件 | 提交时仅暂存本目录文件；不清理/不修改其他既有文件；推送/PR 另行确认 | `VERIFIED` 现状；操作约束 |
| OI-17 | 低（当前契约未定义头/响应细节） | 200 响应的 `Cache-Control`/`Pragma`、`Content-Type` 之外的额外头、`ETag`、条件请求、`HEAD /product/read/{document_id}` 是否允许、未知 query 参数是否拒绝等未在 v4 摘要中定义/未核对 | 实现时若擅自加头或改变行为可能偏离冻结契约；缓存策略不明确 | 查 v4 原文/后续契约变更决定；未定前不新增行为，保持现有实现 | `UNKNOWN` / 待决 |

## 2. 依赖关系

### 2.1 决策/治理依赖

| 依赖 | 当前状态 | 阻塞什么 |
|---|---|---|
| Owner 对 D-INT-01~12 逐项决策 | 未开始（`NOT_DECIDED`） | 契约冻结、后续实现工单边界、Reviewer 最终结论 |
| 独立 Reviewer 对本包固定 Commit 复核 | 未开始 | `CONTRACT_REVIEWED` 及后续 Owner 正式冻结 |
| D-INT-12 五状态门禁 | 本包推荐待批 | 任何契约冻结/实现授权前置 |
| 真实 AS/Client/Credential/Key 授权 | `NOT_AUTHORIZED` | 真实认证联调、Morrishk Provider 替换 |
| D-15 审计存储单独申请 | 未申请/未授权 | 生产审计留存、12 个月到期、访问控制/检索 |
| 认证存储单独申请（Q5=A） | 未申请/未授权 | Keycloak 后端存储、签名密钥/JWKS 托管、Client 注册存储 |
| 前序已验收固定基线不可修改（R1 `89259ba9…`、T3 `a97fda18…`、Stage B-1 `55852f12…`） | 冻结/已验收 | 后续实现不得修改；需另立新提交/工单 |

### 2.2 组织/环境依赖

| 依赖 | 当前状态 | 影响 |
|---|---|---|
| IQ-10（根域、DNS、TLS、环境拓扑）运维/安全书面确认 | 未完成（Q10c 决定记录要求） | 正式 issuer URL、TLS/域名、部署拓扑无法最终生效 |
| IQ-22（生产/预发网络路径、白名单、限流责任） | 未完成 | 限流/配额/并发/超时/代理客户端 IP 规则无法最终确定 |
| IQ-11（`client_secret` 责任）/IQ-21（非生产凭证许可） | 未完成/待确认（据 2026-12-12 记录） | 凭据生成、保管、交接和轮换不可实施 |
| Q2b/Q9/Q11/Q12 | `OPEN` | refresh token 决策、secret 生命周期、客户端重试与失败分类未定 |
| 部署拓扑与审计 A4/A6/A7/A8 | 待定 | 审计客户端 IP 来源、介质、到期、访问名单无法实现 |

### 2.3 技术与数据依赖

| 依赖 | 当前状态 | 影响 |
|---|---|---|
| `product.read` v4 冻结文本 | 已冻结（`7d23704`；SHA `ac0750…`） | 现行接口实现验收基线；不得擅自修改 |
| 当前 `postgres_repository.py` 隔离库 `icpdf_wp02_test` 数据模型 | 源码存在；实际库状态 `UNKNOWN` | 运行态验证与数据量为空/历史结论不可直接引用 |
| 真实产品主数据/十份 PDF/Formal Parameter 发布流水线 | 未实施/未授权；T3 仅单 PDF 合成/隔离数据 | 本工单只能讨论契约，不接真实数据；不得推断产品/参数状态 |
| 候选 Business API v1 与 Session B 75 矩阵 | 候选 0/75 确认；SA-1 未发生 | 任何全量扩展需重新立项、决策与冻结 |
| Morrishk 真实 Provider/OAuth 客户端 | 未实现；当前默认 Mock/禁用 Provider | 真实集成联调不可启动；页面不能作为数据权威 |

## 3. 主要风险登记（建议 Owner 决策时关注）

| 风险 | 影响 | 缓解建议 |
|---|---|---|
| 把候选 v1 误当已冻结契约并据此实现 | 范围违规、契约冲突、权限扩大 | 本包明确分层；冻结前禁止实现；Reviewer 检查状态标签 |
| 把“Owner 接受本交付包”误读为批准 API 契约/实施授权 | 越权代码/DB/OAuth 操作 | D-INT-12 五状态门禁；审批栏分开；实施另立工单 |
| Evidence 命名冲突/被 `product.read` 顺带开放 | 权限隔离破坏、敏感证据外泄 | D-INT-04 A；D-INT-07 统一命名；独立 scope/接口；负面测试 |
| JWKS/AS 故障对外语义未定，被实现期擅自改为 401/200 | 调用方误判/安全降级/可用性混淆 | Q10d 遗留项由 Owner 决定；未定前维持空体 500 fail-closed；禁止回退过期缓存/Mock |
| D-15 审计最小实现被误表述为完整合规 | 审计缺口/日志泄露风险 | 明确差异清单；Owner 决定阶段基线；生产前按 D-15 v1.1 补齐并授权 |
| D-28 被误扩展到认证失败或擅自改为 404 | 违反 Q1=B/D-28，破坏防枚举或调用方协议预期 | 本包矩阵区分 401/403(a)/403(b)；变更须正式契约流程 |
| `document_id` 多行歧义只返回 500，未定义多版本/产品级语义 | 调用方体验/后续扩展受限、数据歧义未解决 | D-INT-01 决策；后续数据模型/入口变更另立工单 |
| 真实数据/产品身份被 Mock 或推断掩盖 | Morrishk 展示错误、下游基于假数据决策 | D-INT-10 禁止 Mock 回退与推断；真实 Provider 另立授权工单 |
| 审核仓库脏工作区导致误提交/证据包污染 | Reviewer 无法复算、混入无关材料 | 只暂存 `reviewer_packets/WO-INT-01/`；提交前后核验 `git diff --cached --name-only`；不清理其他文件 |
| 限流/超时/连接池未实现即对外暴露 | 资源耗尽/级联故障 | D-INT-11 基线审批与实施作为外部部署前门禁 |

## 4. 建议 Owner 下一步

1. 阅读 `OWNER_DECISION_MATRIX.md`，逐项填写 D-INT-01~12 的决定、日期、批准范围与排除项；
2. 如同意本包进入独立复核，指定固定 Commit/SHA 交 Reviewer；Reviewer 未出具结论前，状态保持 `CONTRACT_PROPOSED`；
3. 对 OI-05（JWKS/上游故障外显）、OI-03（Evidence scope 命名）、OI-06（D-15 对齐/阶段基线）、OI-07（Q2b/Q9/Q11/Q12）给出明确方向；
4. 在另行授权前，保持代码、数据库、OAuth/Keycloak、真实 Client/Credential、Scope/ACL、Evidence/Search/List/Write、真实数据/PDF、部署操作全部禁止。