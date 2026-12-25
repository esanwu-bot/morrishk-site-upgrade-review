# REVIEW_NOTES — 待 Owner 决策、技术风险与编制说明

| 项 | 值 |
|---|---|
| 文档编号 | `REVIEW_NOTES` |
| 版本 / 日期 | v0.2-r2-draft / 2026-12-25 |
| 关联任务 | `WO-MORRISHK-SITE-PLANNING-01` |
| R1 修订依据 | 独立 Reviewer 对 `0435cd34ec41caa72143cd602055a67bbbd8e1bf` 的 F-01～F-05；与工单 R1 边界对齐（F-01～F-04 已复核关闭） |
| R2 修订依据 | 独立 Reviewer 对 `bf0cf950dcac80c7c5ee9df691f22926eb3dc0e6` 的复核：仅勘误 F-05 算术（4900ms→4700ms）与尝试次数定义 |
| 状态 | `DRAFT_PENDING_OWNER_ACCEPTANCE` |
| 开发/联调/部署授权 | 均 `NOT_GRANTED` |

## 1. 编制结论

本轮已确认：

1. Morrishk 应用仓库为 `E:\workspace\独立站\morrishk-site`，当前分支 `phase2/runtime-api-readiness-20261125`，HEAD `ca9a5615fe24c5882eae6e8286b0073e8afe4524`，核查前后工作树干净。
2. 仓库已有 Next.js 前台页面、五语种、Mock API 适配、OpenAPI 和测试基础；首期应复用，不应重复开发页面。
3. Yii2 前台 v1 API、服务端 request_id、通用 Repository/Provider、发布过滤、Ds Bit 生产 HTTP Client 与 Token Provider/Client Credentials 尚未实现。
4. Ds Bit 侧已有本地 `product.read` 实现，但限 loopback、合成数据和隔离测试；不代表 Morrishk 已可实际调用。
5. 现行契约为 v4。单文档 `product.read` 不能直接支撑列表/搜索，真实投影填充和同步需另行设计授权。
6. 当前最适合的第一阶段是 **Mock-first 双闭环**：前端 Mock 独立运行 + `Browser → Next.js → Yii2 /api/v1`（Yii2 使用 Mock Provider）前后端运行；Ds Bit 侧本轮只做 Provider 抽象、`DisabledDsBitProductProvider` 禁用保护和测试目录内的内存 fake，不实现真实 HTTP Client、TokenProvider/Client Credentials 或 fake HTTP/token server。

## 2. 需要 Owner 决定的事项

| ID | 决策事项 | 建议/默认边界 | 未决时处理 |
|---|---|---|---|
| OD-MSF-01 | 是否接受 `WO-MORRISHK-SITE-FOUNDATION-01` 及是否另行授予实施授权 | 先 Reviewer 复核，再由 Owner 分别决定工单接受与实施授权 | 不开始 WP-00～WP-08 |
| OD-MSF-02 | 正式发布规则及 D-21 ACTIVE 的权威来源 | 双 CONFIRMED + 非空 uid/pbk1 仅为技术前置；真实生产发布在 ACTIVE 来源决定前禁用 | 仅允许明确标记的 synthetic 规则 |
| OD-MSF-03 | description/image/category/stock/price/params/documents/BrandRef 的权威来源 | 与 Ds Bit 身份数据分离，指定 Morrishk Display Data 责任方 | 真实详情不完整，不得猜测来源 |
| OD-MSF-04 | 同一 MPN 多 document_id 的选择与版本展示 | 歧义 fail-closed，不随机选记录 | 保持不可公开 |
| OD-MSF-05 | 列表/搜索的投影存储、首次填充和增量同步 | 不循环调用 product.read 冒充批量同步 | 首期仅 Mock/Projection，真实目录不可用 |
| OD-MSF-06 | AS/token endpoint/issuer/JWKS、client 注册、凭证保管和轮换 | 仅记录后续真实工作包约束；本地示例不作生产值 | 本轮不实现 TokenProvider/ClientCredentialsTokenProvider 或真实 Token 逻辑 |
| OD-MSF-07 | TTL、stale-if-error、重试与刷新预算 | 本轮 Mock 数据固定；真实 TTL 60s、无 stale、Token 与业务读取共享总预算的初始建议留待真实工作包 | 不缓存异常/未批准记录；fake 预算按工单 §8.4 测试 |
| OD-MSF-08 | OpenAPI 增量、503 错误和版本策略 | 只做向后兼容的可选字段/响应增量；统一 `/api/v1` 前缀；破坏性变更升版评审 | 不修改现有 v1 字段语义 |
| OD-MSF-09 | 直接 HTTP/测试依赖变更 | 优先现有依赖；Guzzle 直接声明与新用法、Testing Library、Playwright 等均另批 | 本轮不改 lockfile、不新增 Guzzle 调用 |
| OD-MSF-10 | 文档入库仓库、目录和分支 | 本轮放独立 Handler 目录，未写应用仓库、未 commit/push | 不擅自创建 phase3 或审核分支 |
| OD-MSF-11 | Ds Bit 当前未提交测试修改的归属与固定基线 | 由 Ds Bit 侧 Owner/执行方处理；本任务不清理 | 不把该修改当冻结契约 |
| OD-MSF-12 | 生产相关 OD-01～OD-11 及发布授权 | 继续独立决策，不与本工单捆绑 | 首期不触碰生产 |

### 2.1 发布规则建议的审查重点

建议把发布条件拆成“身份技术条件”和“业务发布条件”，避免把 `CONFIRMED` 直接等同于 ACTIVE：

- `brand_status != CONFIRMED` 或 `mpn_status != CONFIRMED`：不得公开。
- `uid` 或 `pbk1` 为空：不得公开。
- 未知状态、额外 lifecycle 字段、非法组合：不得公开。
- 多文档无法唯一定位：不得公开。
- 通过上述条件仍不代表满足 D-21 ACTIVE；生产发布还需 Owner 批准的生命周期依据。
- 本轮只实现 `IdentityAdmissibilityPolicy` 与 `SyntheticPublicationPolicy`：所有公开入口必须在 Repository/Service 边界共享这两道 synthetic 闸门，不能只在前端过滤；`ProductView.status=active` 不是 Ds Bit ACTIVE，本轮不实现真实产品发布策略、生命周期映射或真实产品公开权限。

### 2.2 R1/R2 修订记录与复核历史（F-01～F-05）

针对送审 commit `0435cd34ec41caa72143cd602055a67bbbd8e1bf` 的复核过程与处置如下：

1. 早期曾出现 `PASS_WITH_DISCLOSURE` 及 Owner 对该提交的接受记录，随后同一 Reviewer 给出更完整复核并作出 **`CHANGES_REQUIRED`** 结论（F-01～F-05）。后一结论取代前者成为对 `0435cd3…` 的有效复核结论；此前的接受记录仅作历史保留，**不构成当前修订版或任何实施的授权依据**。
2. 历史 commit 与 tag 均保留，不移动、不覆盖、不改写历史：`0435cd34ec41caa72143cd602055a67bbbd8e1bf` ↔ `morrishk-site-foundation-v0.1-review`；`bf0cf950dcac80c7c5ee9df691f22926eb3dc0e6` ↔ `morrishk-site-foundation-v0.2-r1-review`。R1 与 R2 均在同一分支 `review/20261225-morrishk-site-foundation-plan` 上以新增 commit 方式提交，并使用各自新 tag。
3. F-01～F-05 当前修订映射（F-05 行已按 R2 勘误更新）：

| 发现 | 级别 | 当前处置（R1 落地，F-05 经 R2 勘误） | 主要落点 |
|---|---|---|---|
| F-01 | 高 | WP-06 收缩为 Provider 抽象、`DisabledDsBitProductProvider` 禁用保护、测试目录内内存 fake；明确不创建 `DsBitProductApiClient`、`TokenProvider`、`ClientCredentialsTokenProvider`、真实 HTTP Client 或 fake HTTP/token server；真实 Client/Token/刷新/缓存/连接测试全部另立工作包 | 工单 §1、§6.1、§8、WP-06、AC-12/14、§12.1、§13～15；对接缺口 §4.4、§6、§7（**R1 复核已 CLOSED**） |
| F-02 | 中 | 唯一首期拓扑固定为 `Browser → Next.js（RSC / Server Actions）→ Yii2 /api/v1`；`client.ts` 仅服务端导入，`API_BASE_URL` 仅服务端可见，不开放 CORS，禁止浏览器直连 Yii2/Ds Bit | 工单 §6.2、§9、WP-01、WP-04、AC-02/13、§12；对接缺口 §1、§6（**R1 复核已 CLOSED**） |
| F-03 | 中 | 本轮仅实现 `IdentityAdmissibilityPolicy` + `SyntheticPublicationPolicy`；`active` 明确仅为 synthetic Display Data 字段而非 Ds Bit ACTIVE；不实现真实发布策略、生命周期映射或真实公开权限 | 工单 §5.2～5.3、§6.1、WP-00、WP-02、§14；对接缺口 §4.3、§6；本节 §2.1（**R1 复核已 CLOSED**） |
| F-04 | 低 | 全部首期端点统一在 `/api/v1` 下；明确 OpenAPI `servers` 含 `/api/v1`，列出完整路径与 OpenAPI 相对路径对照，测试和运行手册一致 | 工单 §6.2、§6.4、WP-01、AC-02、§12.1（**R1 复核已 CLOSED**） |
| F-05 | 低 | fake Token 获取：单独 1 次（500ms，不独立重试，仅在测试代码内模拟，不计入业务读取次数）；fake 业务读取：最多 2 次（2000ms/次，第 2 次前退避 200ms）；二者共用同一个 5000ms deadline，最坏耗时 `500ms + 200ms + 2×2000ms = 4700ms ≤ 5000ms`；剩余总预算不足时不启动下一次操作；未来真实 Token 请求同样受单一外层 deadline 约束 | 工单 §8.3～8.4、AC-15、§12.1 |

4. 修订范围控制：未重新调查应用仓库或 Ds Bit 工作树，`MORRISHK_SITE_CURRENT_STATE.md` 保持 v0.1 字节不变；R1 定点修订了工单、缺口文档、Review Notes 与 Review Request；R2 仅修订工单（§8.4、AC-15、§12.1 预算表述与版本头）、Review Notes（F-05 记录）与 Review Request，对接缺口文档在 R2 保持字节不变，并重新生成 `SHA256SUMS.txt`。
5. 修订位置：R1/R2 均在独立审核工作树 `E:\workspace\.scratch\morrishk-site-foundation-plan-review` 中进行并提交到审核仓库送审分支；`E:\workspace\zcode-handler\WO-MORRISHK-SITE-PLANNING-01\` 下的 v0.1 原始交付保持原样未动。本文 §6、§8 描述的是原 Planning Only 阶段的本地编制操作边界，不表示后续文档修订包未按审核流程 commit/push 到独立审核仓库。
6. R1（`bf0cf95…`）复核结果为 `CHANGES_REQUIRED`：F-01～F-04 `CLOSED`，F-05 `PARTIALLY_CLOSED`（仅 `500+200+2×2000` 误算为 4900ms 及 AC-15“总尝试最多 2 次”未排除 Token 模拟步骤）。R2 只修正上述两处文档精度问题，不重做 F-01～F-04。
7. R2 提交后状态：Reviewer 结论 `PENDING`（待对 R2 作 F-05 最终针对性复核）、Owner 接受 `PENDING`（需 Owner 针对 R2 固定 commit 重新确认）、实施授权 `NOT_GRANTED`、真实 Ds Bit 联调 `NOT_AUTHORIZED`、生产部署 `NOT_AUTHORIZED`。

## 3. 技术 Reviewer 重点复核项

1. **范围是否最小**：首期是否真正做到无 DB、无外部网络、无真实凭证；是否借“骨架/预留/fake server”名义实现了生产 HTTP Client、`TokenProvider`/`ClientCredentialsTokenProvider` 或真实 Token 逻辑（F-01）。
2. **双开关是否清晰**：`API_MODE` 与 `PRODUCT_DATA_PROVIDER` 是否不会让“真实 Yii2”误等同于“真实 Ds Bit”。
3. **失败是否安全**：401/403/超时/非法 JSON 是否 fail-closed，是否可能静默回退到 Mock。
4. **发布过滤是否覆盖全部出口**：list/detail/search/sitemap/JSON-LD/cache/日志与响应元数据。
5. **前端解耦是否可验证**：组件是否只依赖 Morrishk ProductView，是否可由静态扫描和契约测试证明。
6. **单读与目录矛盾是否处理**：是否存在循环单读、伪批量同步或任意选择多文档记录。
7. **状态语义是否混淆**：Ds Bit 身份状态、现有 `ModelSummary.status`、`Stock.lifecycle`、未定义的 `lifecycle_status` 是否被错误映射。
8. **v1 契约兼容性**：新增可选字段、503 和 data_source 是否破坏旧类型或页面；是否需要 v2。
9. **缓存与撤销**：TTL 内状态变化、刷新失败、stale 数据和未批准记录是否可能重新公开；PHP 跨进程 token 缓存是否被错误地假定由静态变量提供。
10. **日志与防枚举**：request_id/correlation_id 关联是否成立，是否泄露 token、document_id、SQL、内部错误或资源存在性。
11. **测试可行性**：不新增依赖能否完成核心验收；需要新依赖的项目是否明确另批。
12. **PHP 7.4/Node 22 兼容性**：实施建议是否避免 PHP 8+ 语法和非锁定 Node 版本。

## 4. 已识别版本/证据风险

### 4.1 v4 文本中的历史措辞

`PRODUCT_READ_CONTRACT_DRAFT_v4_20261212.md` 文件名和部分尾部治理表仍保留“草案/DRAFT”措辞，但文件头状态为 `CONTRACT_FROZEN`，且独立 Owner 冻结决定明确“从该裁定开始现行契约为 v4”，并绑定文本 SHA-256 `ac075060…171`。本任务按 **Owner 冻结决定 + 固定哈希** 采用 v4，不修改原文。Reviewer 如认为需勘误，应另行走文档修订，而不是由实施方静默改契约。

### 4.2 Ds Bit 未提交测试修改

`tests/integration/test_product_read_request_validation.py` 在工作树中有未提交修改，涉及缺少 document_id 路径段的 404 行为。本轮只记录 diff 事实，不运行、不修改、不纳入固定基线。该行为不在 v4 契约内，不能作为 Morrishk Client 的契约假设。

### 4.3 本地实现不等于生产可用

Ds Bit 的 WP-02～WP-04 文档和代码证明本地实现存在，但明确限定 loopback、合成数据、隔离测试库；其中 `create_app` 默认无 verifier 时 fail-closed。WP-04 D01 自述“实施完成，待独立 Reviewer 复核”，D06 还记录完整套件有 1 个既有 CRLF 字节失败；本轮未复跑，也未找到其后的独立验收结论。不能把本地测试材料写成生产 READY、Keycloak 已部署、Morrishk 已获凭证或真实联调已通过。

### 4.4 既有前台 Mock 的标识

现有 mock catalog 主要服务站点 UI，包含真实形态的元器件型号；它不是 Ds Bit 数据。首期应增加清晰的 synthetic/mock 标识，新增 Ds Bit 身份场景一律使用 `SYNTH-` 数据。是否替换全部既有演示 catalog 不在本工单强制范围，避免无必要返工。

## 5. 测试与依赖风险

- 当前前端测试以纯函数为主；页面/组件测试需在不引入新依赖的前提下实现，若 Reviewer 要求 Testing Library/Playwright，应明确批准和锁定版本。
- 现有 PHP DatabaseTest/MigrationTest 依赖真实隔离 MySQL，不应成为 Mock-only 默认验收的一部分。
- Guzzle 在 lock 中是传递依赖；本轮不新增任何 Guzzle 调用、不声明直接依赖、未安装或修改任何包，依赖审查留待后续真实 HTTP Client 授权工作包。
- 生产 PHP/MySQL 升级、迁移和发布仍是 Phase 2 OD 事项，本工单不替代那些决策。
- 自动测试和构建命令均为**实施后建议**，本轮没有执行，不能提前填写 PASS。

## 6. 文档存放与版本管理说明

应用仓库已有 `docs/phase1`、`docs/phase2`，但本任务未指定新目录、phase 编号或审核分支规则。为避免：

- 擅自创建 `phase3`；
- 向当前应用开发分支写入文档；
- 触碰其他脏 worktree；
- 在未确认规则时 commit/push；

本次五份交付文件统一放在：

`E:\workspace\zcode-handler\WO-MORRISHK-SITE-PLANNING-01\`

未写入应用仓库、未创建 commit、未推送。若 Owner 要求纳入审核仓库，请在 OD-MSF-10 中指定仓库、目录、基线和分支；届时再生成固定 commit 和对应 SHA256SUMS，不覆盖本次原始交付。

## 7. 本轮未能核实的事项

- 当前测试/构建是否通过：未运行，`UNKNOWN`。
- 真实数据库结构和数据质量：未连接，`UNKNOWN`。
- 真实 Ds Bit、Keycloak、OAuth、网络、TLS：未连接，`UNKNOWN`。
- 真实多文档分布、发布生命周期、Display Data 来源：`UNKNOWN`。
- 生产部署和兼容性：未验证，`UNKNOWN`。
- Ds Bit 当前未提交测试改动的最终归属：待其 Owner/执行方确认。

## 8. 操作范围声明

本轮仅执行本地只读检查和独立目录中的文档编制：

- 未修改 Morrishk 或 Ds Bit 应用源码、测试、配置、依赖或数据库。
- 未运行测试、构建、应用、容器或迁移。
- 未连接 Ds Bit、Keycloak、SMTP、生产或其他外部服务。
- 未创建/读取/使用真实凭证。
- 未清理任何未提交或未跟踪文件。
- 未 fetch/pull/checkout/commit/push/PR/merge。
- 未部署、未切换域名、未发布。

**是否发生任何超出只读核查和文档编制范围的操作：NO。**

本文件仅用于 Reviewer 复核和 Owner 决策，不构成开发批准、真实联调授权或生产发布授权。
