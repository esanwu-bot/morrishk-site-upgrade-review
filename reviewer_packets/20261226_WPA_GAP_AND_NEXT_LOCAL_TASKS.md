# WP-A 阻塞项与现有能力差距梳理及下一阶段任务建议（纯规划，未授权实施）

| 项 | 内容 |
| --- | --- |
| 编制日期 / 性质 | 2026-12-26；**差距梳理与下一阶段任务建议**。按 Owner 指令，仅做分析，**具体工作项尚未授权实施**；由 Owner 确定下一步授权后再开工 |
| 已接受依据基线 | WO-DSB-ADMIN-03 `OWNER_ACCEPTED` 固定基线：应用 `6372f4817140ed958125af7fc9a45e711b9179ea`、测试 `2b4ae719bfc96aedb02633b51cf39a9570971331`（Tree `bea919ea…`）。**不回改该冻结交付**；Codeup 分支 `feat/dsbit-admin-local-dev-wo03` 保持停在该 SHA |
| WP-A 事实基线 | 审核分支当前基线 `2a040fc180b51c635dafef0f81497d89b74dee36`；准入矩阵 `WPA_IMPLEMENTATION_ENTRY_ASSESSMENT.md`（`ede1b4e` 签署回填后口径） |
| 当前治理状态 | WP-A 仍 **`BLOCKED`**；P0 满足 **1/15**（仅 `CQ-21` `MET_O_ONLY`）；条件 P0 `CQ-02` 已触发且 `UNMET`；`G-07` 为**外部约束、不可豁免**；15 份 `OD-WPA-01`～`15` 均已 `OWNER_SIGNED`，但 P0 `O_AND_E` 各项所需的 `E`（外部书面确认）**全部未取得**；21 份 `EC-*` 全部 `PREPARED_NOT_SENT`（0 外发、0 回复）；候选 Business API v1 仍 `CANDIDATE_NOT_FROZEN`；`product.read = NOT_READY`；`WP-C` / WP-A 阶段 B～F 未授权 |
| 本次明确未做 | 未编写或修改任何业务代码、未改冻结分支；未连真实 Keycloak/真实凭据/数据库/DDL/迁移/旧站 MySQL；未部署环境；未发送任何 EC；未改变任何 `CQ`/`EC`/`G-*` 或授权状态 |

---

## 1. `G-07` 到底约束什么，本地任务为何可在不豁免它的前提下推进

- `G-07` 是**引用 WP-A 权威准入状态的外部约束**（见 `IMPL_AUTHORIZATION_BOUNDARY_DRAFT.md` §3）：在 WP-A `BLOCKED` 期间，不得宣称或启动具备 WP-A 准入条件的**正式阶段 C～F / C1～C4 实施批次**，也不得启动 Morrishk 侧 **WP-C** 正式编码（替换 `ProductLocator`、`SyntheticPublicationPolicy`、`ProviderErrorMapper` 及改写已验收 `SYN-012` 测试预期）。Owner 对 WO-03 的 `OWNER_ACCEPTED` **不改变**上述约束。
- **不受 `G-07` 阻断的通道**：Owner **单独签发的、仅限本地回环 + 合成数据 + 内存/替身接口 + 不碰真实凭据/DDL/外发**的窄范围组件开发与离线集成验证工单（先例即 `WO-DSB-ADMIN-03` 本地开发授权，以及 `icpdf-extractor` 仓库现有 `tests/` 中的纯离线契约测试）。其成果只证明“组件与本地契约行为达标”，**不产生 WP-A 准入效果、不关闭任何缺 `E` 的 CQ、不冒充 `REAL_SERVICE_CONNECTED`**。
- 本建议下文所有推荐任务均严格限定在该通道内；受 `G-07` 或 `G-05` 资源缺口约束的事项统一列入 §5“待单独授权、本次不启动”。

---

## 2. WP-A 未闭合事项、依赖与实际阻塞原因

### 2.1 P0（14 项 `UNMET` + 1 项已 `MET_O_ONLY`）与条件 P0 的真实卡点

`O` 为 Owner 内部裁定，`E` 为外部书面确认（合取 `O ∧ E`，`PARTIAL` 计入未满足）。15 份 OD 签署后，`O` 侧大多已具备或部分具备，**卡点主体已从“Owner 拍板”转为“外部 `E` 事实缺失”**：

| 分组 | 涉及 CQ（级别/现状） | `O` 侧剩余缺口 | `E` 侧实际阻塞（依赖 EC） | 为何本地编码无法替代 |
| --- | --- | --- | --- | --- |
| A. `O` 已具备、纯缺外部事实 | `CQ-01`、`CQ-13`（P0，`PARTIAL`） | 无（U2 + 方案 B 七项参数已签） | `EC-DSB-01`：上游 v1 真实参数名、游标格式/语义、limit 上限、分页与字段范围（`CQ-01` 还依赖 CQ-02 候选冻结） | 本地只能造“假设参数名”的请求构造器；真实上游参数名与游标语义写错即 400 或键漂移，测试替身代替不了上游承诺 |
| 同上 | `CQ-05`、`CQ-07`（P0，`PARTIAL`） | 无（D1 与情形 1～4/无权威排序不自动选主文档已签；注意 `OD-WPA-07` **仅同意后续修订 SYN-012 规划文档，不构成代码实施授权**） | `EC-DSB-05`：`document_id`/`uid`/`pbk1`/`product_business_key` 四键生成编码、唯一性、多 `document_id` 与版本语义 | `product_business_key` 编码未冻结前不能自行发明编码充当正式键；多文档上游唯一性保证决定消歧策略能否安全激活 |
| 同上 | `CQ-06`（P0，`PARTIAL`） | 无（N1 已签；非法/空 MPN 细则留白） | `EC-DSB-06`：正式版本化 `MpnNormalizer` 规范、版本号与官方边界测试向量 | 站点 `mpn_norm` 必须与上游逐字一致（`BL-04`）；本地向量只能验证管道正确，不能证明与上游规则逐字一致 |
| 同上 | `CQ-10`（P0，`PARTIAL`） | 公开策略规则已具备，唯一上游公开态取值留白待 E | `EC-DSB-07`：发布/可见状态字段语义、`VisibleState`/`release_state` 命名空间收敛 | 公开闸门判错字段即违反 `BL-05`/`BL-06`；白名单字符串不能靠猜 |
| 同上 | `CQ-11`（P0，`PARTIAL`） | 无（E1 映射方向已签） | `EC-DSB-08`：最终采用 v4 挑战头体系还是候选整型错误包、精确 `WWW-Authenticate` 与 body schema | 解析错挑战头会把 403(a) 配置事故与 403(b) 不存在混淆（`BL-07`） |
| 同上 | `CQ-18`（P0，`PARTIAL`） | 无（最小 scope 原则已签） | `EC-DSB-10`（RS 实际校验 scope 字符串全集）+ `EC-OPS-04`（Realm Client Scope 与 `aud` mapper 方案） | Scope 属安全边界（`BL-10`），精确字符串与 `aud` 配置必须书面核实 |
| B. `O` 部分具备且缺 `E` | `CQ-08`（P0，`PARTIAL`） | B1 纯询价已定，但展示字段真源选定列未逐项指定、无来源展示字段空态未逐项确认 | `EC-DSB-07`（字段 Schema/类型/空值；若展示 `technical` 参数另需 `EC-PM-01`，当前暂不外发） | 未选定的字段真源不能由开发者代选（`BL-08` 不得编造） |
| 同上 | `CQ-09`（P0，`PARTIAL`，保守计入） | 公开枚举仅 `CONFIRMED` 已签，但上游是 v4 双维度还是候选单枚举未确认，映射未最终收敛 | `EC-DSB-07`（上游身份状态模型与枚举全集） | 混用两套状态命名空间会产生准入误判 |
| 同上 | `CQ-15`（P0，`PARTIAL`） | S-B `≤30s` 仅为目标值，正式 SLA 数值与残余窗口风险接受未冻结 | `EC-DSB-12`（上游撤回机制、索引/同步延迟、可承诺时效；上游时效+链路开销须 ≤ 站点 SLA） | 规则明确禁止脱离 `E` 由 Owner 单方定更短 SLA 判 `MET`；正式 SLA 只能验证后冻结 |
| 同上 | `CQ-03`、`CQ-04`（P0，`PARTIAL`） | 本地环境方向有 L1，但“本阶段完整目标环境清单/站点 Base URL 边界”与“非生产部署位置/反代安全边界/排期”未单独签 | `CQ-03`：`EC-DSB-03`+`EC-OPS-01`；`CQ-04`：`EC-DSB-04`（`96ec641` 未推远端/合并部署方案未确认，后两者中 `EC-OPS-01`/`04` 受暂缓或逐项审批约束） | URL 前缀/反代头透传与权威部署 commit 属运行环境事实 |
| 同上 | `CQ-20`（P0，`PARTIAL`） | 本地 Keycloak L1 参数偏差已签，但未单独声明“本阶段仅限本地隔离回环、不使用 Q10c 域名”的完整环境范围 O | 无论何种环境均需 `EC-DSB-03`/`EC-OPS-01` 确认 issuer/JWKS/Token URL 拓扑一致；`EC-OPS-05` 仅在 Q10c/公网/共享拓扑时需要（且须先完成裁剪与只保留所选环境域名、明确接收方后报批） | `iss` 逐字一致是 `BL-10` 底线；选本地回环也仍需本地拓扑 `E` |
| C. 条件 P0 与治理 | `CQ-02`（条件 P0 单列，已触发 `UNMET`） | `OD-WPA-15` G3 要求 Phase 0 `IQ-05/09/15` 补齐签署**并通过 Reviewer 验收**，此步未完成 | `EC-DSB-02`：按裁定完成 Phase 0 登记并出具正式冻结契约文件与 SHA-256 + 复核状态 | 已选 U2，依赖候选 v1，按规则不可再用“纯 v4 无候选依赖”的 `X` 解除；治理签署不可由代码代办 |

P0 可达性提示（与既有裁定一致）：当前 `EC` 外发政策不恢复的前提下，即使未来第一批 P0 `EC` 全部回复并通过 `E` 审查，P0 上限也是 **12/15**（缺 `EC-OPS-01`/`EC-DSB-04` 导致 `CQ-03/04/20` 无法闭合），`G-07` 仍不会自行转绿。

### 2.2 P1 / P2 开放项（不占 P0 分子，但约束特定编码入口）

- `CQ-12`（P1，`OPEN`）：`OD-WPA-11` 只原则接受 5000ms 预算/最多 1 次重试/熔断方向，**参数未冻结**（需端到端耗时与放大风险验证）；`E` 缺 `EC-DSB-09`（暂不外发）。最晚 T2/T4 前闭合。
- `CQ-14`（P1，`OPEN`）：限流配额/统计窗口/`Retry-After` 规则未确认（`EC-OPS-02`/`09` 暂不外发）。最晚 T4/上线前闭合。
- `CQ-19`（P1，`OPEN`）：Token URL 与反代前缀未确认（`EC-DSB-11`/`EC-OPS-01` 未发）。**硬约束：Morrishk 侧真实 `TokenProvider` 编码前必须闭合**。纯接口定义与 fake Token 供给测试替身不在此限，但不能以本地测试名义实现/宣称真实 TokenProvider 就绪。
- `CQ-22`（P1，`OPEN`）：`OD-WPA-15` G3 治理 O 已具备，但授权文档维护人尚未按 G3 更新权威 `DECISION_REGISTER` 或出具版本一致性说明，`Reviewer` 补验未完成。
- `CQ-17`（已由 `X` 移出 P0）：转后续阶段分类维度待办；`CQ-16`（P2）关联头跨系统传递非阻断。

### 2.3 Admin 侧 `G-05`/`G-06` 与 WP-A 的耦合差距

- `G-06`（阶段 C 实施工单）未起草未批准，按既定口径在 `G-03`/`G-05` 实质推进前**不宜起草正文**（避免契约未冻结空转）。
- `G-05` 中可纸面/本地部分推进的只有“内部逻辑抽象与校验”（WO-03 已完成一部分）；`FC-09/10`（数据库与文件存储选型）、`FC-04`（正式后台仓库/落点，且 `OD-DSB-ADMIN-04` 暂缓技术栈）、`FC-07/13/14`（非生产环境/部署/反代）、`FC-16/17/20`（CI/CD、监控值班、具名团队）均属 **Owner/运维资源决定或外部确认**，**不能靠写代码自行补齐**。WO-03 的 Python/FastAPI `admin/` 是已验收的**本地开发验证版**，不等于正式生产后台技术栈与落点已定稿。

---

## 3. 现有能力与剩余本地差距对照

| 领域 | 已具备（可复用，无需重造） | 尚未覆盖的本地差距（有代码/复核依据） | 是否依赖 `G-07` 或外部回复才能补齐 |
| --- | --- | --- | --- |
| 公开读取守卫 | WO-03 `LocalPublicProjection` 已在 `search_public`/`get_public` 执行 `read_guard`（L6 + `SYNCED` + 三重门） | **自定义 `PublishEffectPort` 实现可不调用 `set_read_guard` 回调**（基类仅保存回调，Reviewer 披露 #3），服务层公开查询直接调用 `service.projection.search_public` | **不依赖**。纯服务层/网关层重构即可强制，本地测试可证 |
| `product.read` 缓存与撤回失效 | `ProductReadAdapter` + `InMemoryVerifiedCache`：只缓存严格校验 200、每次读重校验、过期/上游异常 fail-closed 不返回陈旧值 | ① 缓存 key 仅为 `product.read:v4:{document_id}`，**缺 env/provider/契约版本/`normalizer_version` 命名空间**（`BL-02`/缓存 §3.1 要求）；② 无**按身份/MPN 的反向索引精确失效**（只有按 key 删与全清），也无**单飞锁**防并发击穿 | **不依赖**（在本地抽象缓存组件上实现，TTL/参数注入，不冻结生产 SLA 数值） |
| 上游错误与 E1 出站映射 | 搜索参数守卫 `validate_public_search_params` 已拒分类/价格库存/重复参数（422/400）；`RepositoryProductReadTransport` 支持仓库接口 | ① `ProductReadAdapter` 把所有非 NotFound 异常统一压成 `UpstreamUnavailableError`（503），**未区分 403(a) `insufficient_scope`（配置事故 503 + 高优告警）与 403(b)（无挑战头，D-28）**；② 无 401 预算内最多 1 次重取/重放约束、429 `Retry-After` 解析接口与总耗时预算控制；③ 缺一个“参数守卫 → 出站请求 → E1 分类映射”的完整出站管线（U2 真实参数名留作可配置映射，不冒充已确认） | **核心分类与映射管线不依赖**（可用合成响应测试）；最终上游错误包 schema 待 `EC-DSB-08`、TokenProvider 真实编码待 `CQ-19`/`EC-DSB-11`（排除在本地范围外） |
| MPN Normalizer 与 D1 定位 | WO-03 `mpn_raw` 不覆盖、`normalizer_version` 绑定、唯一性仅对 `CONFIRMED`+`active` 生效（本地 stub `LOCAL-STUB-NORM-v1`） | 缺**外部测试向量包驱动的版本化 Normalizer 契约接口**与 D1 `mpn + brand` 详情定位解析、多 Brand 候选不随机取一的独立纯函数 | **组件与合成向量测试不依赖**；正式规则/向量待 `EC-DSB-06`（不阻塞抽象层） |
| 多文档主文档裁决 | WO-03 多对多关联支持手动 `PRIMARY`（须依据原因）与 `SUPPORTING` | 缺输入上游主标记/可比版本/可信时间戳的**`Selected` / `Unresolved` 纯裁决函数**（无字典序兜底） | **纯函数不依赖**；自动分支未来正式启用待 `EC-DSB-05` |
| RS `product.read` 与 Admin 贯通 | `icpdf-extractor` 已有真实 v4 RS handler（L1 JWT → L2 `product.read` scope → L3 资源，403(a) 带 `insufficient_scope`、403(b) 无挑战头、D-28 防枚举）与 `JwtTokenVerifier`（RS256、skew=0、`iss`/`aud`/`azp`，支持注入离线 `JwksFetcher`）；`create_app(repository, token_verifier, audit_sink)` 支持纯内存装配 | 现有 RS 测试多走合成 `TokenVerifier` 替身或 Postgres；WO-03 适配器测试走 `TestClient`/直接仓储接口。**尚未在“纯内存 JWKS + 真 RS256 签名验签 + 真实回环 HTTP”下把 RS v4 服务与 WO-03 适配器/公开可见性变化串成端到端验证** | **不依赖**（不连 Postgres/DDL、不启动 Keycloak、不拉远程 JWKS） |

---

## 4. 下一阶段候选本地任务建议（均未授权实施，供 Owner 选择签发）

**共同执行前提与边界（每个任务包都必须遵守）：**

1. **冻结基线不动**：以 `2b4ae719bfc96aedb02633b51cf39a9570971331` 为起点**新建工作分支**（建议名 `feat/dsbit-admin-local-next-<批次>`，目录独立 worktree）；**原分支 `feat/dsbit-admin-local-dev-wo03` 永久保持在 `2b4ae71`** 作为已验收交付指针，绝不 force push。
2. 纯本地回环 + 合成数据 + 内存/替身接口；不连接任何真实 Keycloak/JWKS URL/数据库/旧站 MySQL，不执行 DDL/migration，不读取任何真实 `client_secret`/环境凭据文件，不新增部署，不外发任何 EC。
3. 测试与交付：提供 Codeup 新分支非强制推送（已通 SSH）+ 审核仓库报告、原始 pytest/冒烟输出与文本快照（含 tree SHA），交 Reviewer **独立复跑**（鼓励 Reviewer 从 Codeup 直接 fetch 新分支对象以补齐“未本地重建 Git Tree / 未独立复跑”两条披露）。交付方自测通过不等于 Reviewer 独立通过。
4. 交付结果只记为“本地组件/集成验证达标”；WP-A `BLOCKED`、P0 `1/15`、`G-07` 不豁免、21 份 `EC` `PREPARED_NOT_SENT` 均保持不变。

### 任务包 N-1：自定义投影守卫契约强制化（直接回应 Reviewer 披露 #3）

| 维度 | 内容 |
| --- | --- |
| 目标 | 消除“注入自定义 `PublishEffectPort` 即可绕过 `read_guard`”的路径，使公开搜索/详情读取**由服务层强制经过守卫**，不依赖投影实现自觉调用回调 |
| 范围 | 新分支上最小改动 `admin/`：在服务层引入不可绕过的公开读取门面/服务层过滤收口（如服务层公开查询方法对投影返回结果再次按 `_is_publicly_readable` 过滤，且 `search_preview` 等公开查询入口只走该服务层方法；对自定义 `PublishEffectPort` 基类约定做显式文档化与运行时兜底），不改动 `6372f48`/`2b4ae71` 原提交 |
| 前置条件 | 无外部前置；WO-03 冻结基线 `2b4ae71`；Owner 单独授权本地代码修改 |
| 验收证据 | ① 注入“忽略 `set_read_guard`、原样返回 `_items`”的恶意/疏忽自定义投影替身，验证公开搜索接口与公开详情查询**仍不返回** L4/L7/L8 或 `MISMATCH` 产品（物理残留统计仍如实反映）；② 全量 pytest（80 + 新增用例）通过原始输出与干净克隆 `write-tree`；③ Reviewer 独立 checkout 与复跑记录 |
| 授权边界 | 仅 `admin/` 本地内存实现与测试；不引入数据库/SQL 驱动；不改 `icpdf/api` 源码与冻结分支 |

### 任务包 N-2：带命名空间与反向索引的本地短期缓存 + E1/挑战头分类出站管线

| 维度 | 内容 |
| --- | --- |
| 目标 | 补齐 Mode R 下缓存隔离、撤回精确失效、防并发击穿与上游错误防混淆（`BL-02`/`05`/`07`/`09`）的本地可验证组件 |
| 范围 | 新分支 `admin/` 内新增独立模块（或增强 `business_api.py` 中非破坏部分）：① 缓存 key 强制含 `env/provider/contract_version/normalizer_version` 前缀；② 按 `document_id` 与 `(mpn_norm, brand_norm)` 反向索引精确失效（撤回事件接口驱动，不做全库清空代替精确失效）；③ 单飞（single-flight）接口消除并发穿透；④ 上游响应分类器区分：403(a)（含 `insufficient_scope` 挑战）→ 503 类内部结果 + **专属高优告警分类标记**（对外错误体不泄露内部细节）；403(b)（无挑战头，RS D-28 资源拒绝）→ “不存在/不可见”语义供 BFF 按 E1 映射 404；401 → 仅在剩余预算内最多重取 1 次（通过注入的 fake Token 供给接口，**不实现真实 OAuth TokenProvider**）并重放 1 次，二次 401 终止；429 → 解析 `Retry-After` 并按策略映射 503；空体 500/5xx/超时/截断或非 JSON → fail-closed 503，**绝不刷 Token、绝不回退 Mock 或陈旧缓存**；⑤ 5000ms/最多 1 次重试/熔断阈值作为注入式配置约束，测试验证预算强制生效但**不冻结正式生产参数** |
| 前置条件 | 已签 `OD-WPA-02`/`04`/`09`/`10`/`11`（方向）；无需任何 EC 回复。上游错误体若涉候选整型包（`40401`/`40302` 等）以合成样例测试解析器可插拔性并标注 `EC-DSB-08` 未确认 |
| 验收证据 | ① E1 分类矩阵单测 100% 一致；② 缓存命名空间隔离测试（不同 `normalizer_version`/env 互不命中）与精确失效测试（只失效受影响键、无串号）；③ 并发 N 请求单飞只打上游 1 次测试；④ 超时/重试放大耗时与次数断言（验证预算约束）；⑤ 响应与日志无 token/secret 扫描断言；全量回归通过 |
| 授权边界 | 仅纯 Python 组件与合成响应测试；**不实现真实 Keycloak `client_secret_basic` TokenProvider**（避开 `CQ-19` 编码前硬门禁）；不冻结 `OD-WPA-11` 正式参数或 `OD-WPA-12` 正式 SLA；不对外声称 CQ-11/12/14/15 关闭 |

### 任务包 N-3：版本化 Normalizer 向量契约 + D1 定位解析与多文档裁决纯函数

| 维度 | 内容 |
| --- | --- |
| 目标 | 把 M2/M3 中不依赖外部事实的纯逻辑做成可独立替换规则/向量的组件（对应 `OD-WPA-05` D1、`06` N1、`07` 情形 1～4） |
| 范围 | 新分支独立模块（不改 WO-03 已验收产品身份默认行为，保持兼容）：① 版本化 `MpnNormalizer` 接口 + JSON 向量包加载器（向量集版本与 `normalizer_version` 绑定、`mpn_raw` 永不覆盖、Unicode 控制字符/零宽字符/超长/空输入安全拒绝或转明确拒绝态而非静默成功）；② D1 `mpn + brand` 参数解析与候选判定纯函数（有 `brand` 精确组合；无 `brand` 多 Brand 命中返回候选列表不随机取一，不随机 301/404）；③ 主文档裁决纯函数（上游显式主标记 → 可比 `document_version` → 可信 `updated_at` 分级；无可靠依据恒 `Unresolved` 附原因，**禁止 `document_id` 字典序兜底**；撤回/失效/非当前有效版本不进候选） |
| 前置条件 | 已签 `OD-WPA-05/06/07` 与 `OD-DSB-ADMIN-03`；内置测试向量全部标注 `synthetic_vectors_only=true`，**明确不是** `EC-DSB-06` 官方规范 |
| 验收证据 | ① 替换向量包无需改调用方代码、版本升级缓存键隔离测试；② `mpn_raw` 全流程不变断言；③ 多 Brand 不误并、同 `(mpn_norm, brand_norm)` 一致性测试；④ 静态/运行时检查证明无字典序选主路径；⑤ 全量 pytest 通过 |
| 授权边界 | 不向 `CQ-05/06/07` 回填 `MET`；`product_business_key` 保持 `None`/不透明占位（不发明 `pbk1` 编码）；不修改 Morrishk `SYN-012` 已验收测试代码或规划文档（规划文档修订按原裁定另走文档流程） |

### 任务包 N-4：RS `product.read` 真 RS256 验签 HTTP 契约 ↔ WO-03 适配/公开投影纯本地端到端验证

| 维度 | 内容 |
| --- | --- |
| 目标 | 在零数据库、零 Keycloak、零外网条件下，用真实 RS 代码与真实 RS256 JWT 验签把“公开可见性 → RS v4 响应 → Admin 适配器 fail-closed”整条链路打通并实测 |
| 范围 | 在新分支独立测试/集成工装目录（**不改 `src/icpdf/**` 与根 `pyproject.toml`**，只读复用现有 `icpdf.api`）：① 测试进程内临时生成 RSA 密钥对构造 JWKS JSON，注入 `JwtTokenVerifier(issuer="http://127.0.0.1:8081/realms/dsbit-business-api", fetcher=内存JwksFetcher, clock=可控时钟)`（私钥不落盘、不入 Git、测试结束销毁）；② 用内存 `ProductReadRepository` 实现把通过 `read_guard` 的合成公开项映射为严格 v4 8 字段 `ProductReadResponse`，装配 `icpdf.api.create_app(repository, token_verifier, audit_sink)` 并以 uvicorn 起 `127.0.0.1` 临时端口；③ 实现本地回环 HTTP `ProductReadTransport` 供 WO-03 `ProductReadAdapter` 调用（并联动 N-1/N-2 可插拔接口，若 N-2 未授权则只验证现有 adapter 的 fail-closed 行为） |
| 前置条件 | `icpdf-extractor` 现有 `src/icpdf/api` 代码与 `.venv` 依赖（`cryptography`/`pyjwt` 已具备）；不运行仓库内 `test_product_read_postgres_*` 等需数据库测试，只运行本任务离线套件与 WO-03 测试 |
| 验收证据 | ① L1 验签真测试：正确 RS256 通过；过期/`nbf` 超差、`iss` 尾斜杠或不匹配、`aud`/`azp` 不符、篡改签名 → 401 + 契约规定 `WWW-Authenticate`（利用可控 `clock` 精确验证 `skew=0`，即偏差 0 秒容忍）；② L2 scope 测试：缺 `product.read` scope → 403(a) 带 `insufficient_scope`，且计数仓储证明**仓储零调用**；③ L3 防枚举测试：不存在记录 → 403(b) **无** `WWW-Authenticate`（与 403(a) body 形态区分核对）；④ 正常 200 严格 8 字段、无多余字段；⑤ 上游 500 空体/超时/非 JSON → `ProductReadAdapter` 503 fail-closed 无 Mock/无旧缓存；⑥ Admin 侧撤回/变更重审或进入 `MISMATCH` 后，公开读取链路立即不再返回该产品；⑦ 真实 uvicorn HTTP 冒烟日志 + pytest 原始输出 + 断网/非回环出站禁用证明 |
| 授权边界 | 不连 Postgres/不跑 DDL；不启动 Keycloak 或拉取真实 JWKS；验证的是 **DS Bit RS 服务端契约**而非 Morrishk 真实 TokenProvider（`CQ-19` 边界不触碰）；不宣称 `REAL_SERVICE_CONNECTED` 或 WP-A 准入改善 |

### 推荐组合与顺序（供 Owner 授权时勾选）

- **最小收口推荐（组合 A）**：先只授权 **N-1 + N-4**。理由：N-1 直接闭合 Owner 已接受的 Reviewer 披露 #3，范围最小；N-4 纯离线即可用真 RS256 验签和真 RS v4 HTTP handler 做跨模块端到端验证，独立性强、对现有代码零侵入（不改 `src/icpdf/**`）。预计交付为一个新分支上独立提交组 + Reviewer 独立复跑。
- **扩展本地组件推荐（组合 B）**：授权 **N-1～N-4 全部四项**（可按 N-1 → N-2/N-3 并行 → N-4 综合贯通顺序执行，分模块提交便于逐包 Reviewer 复核）。N-2 与 N-3 属 M4/M5/M2/M3 的可复用纯组件，全部无需外部回函。
- **纸面顺带提示（非开发任务，不随代码工单自动执行）**：若 Owner 想顺手补齐部分 CQ 的 `O` 留白，可另行单独签发两个纯文字裁定（不改代码）：① 明确本阶段非生产目标环境**仅限本地 `127.0.0.1` 隔离回环、不使用 Q10c 域名**（完善 `CQ-03`/`CQ-20` 的部分 O，但仍需 `EC-DSB-03`/`EC-OPS-01` 的 E，P0 计数不变）；② 逐项指定 `OD-WPA-08` 展示字段真源选定列与无来源字段空态规则（完善 `CQ-08` 的 O，仍需 `EC-DSB-07` 的 E）。本建议不代拟这两项裁定文本。

---

## 5. 明确列为“待单独授权、本次不启动”的事项（边界 4）

| 类别 | 具体事项 | 必须满足的单独授权 / 前置条件 |
| --- | --- | --- |
| 真实身份服务与 Token | 真实 Keycloak 联调、Client 注册、Realm Scope/`aud` mapper 配置、Secret 生成与轮换 Runbook 实测、Morrishk 真实 `TokenProvider`（`client_secret_basic`）编码 | Owner 专项实施授权；`EC-OPS-04` / `EC-DSB-10` / `EC-DSB-11` / `EC-OPS-01` 书面确认；`CQ-18`/`CQ-19` 闭合；`OD-DSB-ADMIN-01` 身份服务可用性与运维责任前提 |
| 数据库与文件存储 | 任何真实 DB 接入、DDL/migration 执行、Postgres 或 SQLite 持久化落地、文档实体文件存储接入、旧站 MySQL 读取 | `OD-DSB-ADMIN-04` 解除存储/技术栈暂缓（`FC-09/10` 选定）+ Owner 单独数据库授权工单。（注：历史 WP-02 的“隔离合成测试库”授权仅属当时 WP-02 工单范围，不外推到本阶段或 WO-03） |
| 真实上游联调与网络 | 真实 Business API / RS 实例调用、URL 前缀与网络放通、Nginx/网关反代与 `Authorization` 头透传配置、本地外部 Keycloak 实例重启 | `EC-DSB-03`/`EC-DSB-01`（及条件所需 `EC-OPS-01` 裁剪版）书面确认；`CQ-03`/`CQ-04`/`CQ-13` 闭合；WP-B 实例部署门禁与独立联调授权 |
| WP-A / WP-C 正式编码 | 修改 Morrishk `fd25ab5` 的 `ProductLocator`、`SyntheticPublicationPolicy`、`ProviderErrorMapper` 或改写 `SYN-012` 已验收代码测试预期；Admin 正式阶段 C～F（`C1`～`C4`）实施与 `G-06` 工单执行 | 受 `G-07`（WP-A 准入，`BLOCKED`）外部硬约束**不可豁免**；须 `G-03`/`G-05` 闭合、WP-A 权威准入流程解除 `BLOCKED` 并经 Reviewer 复核后，由 Owner 单独签发实施工单。`OD-WPA-07` 现有签署只同意修订 `SYN-012` **规划文档**，不构成代码实施授权 |
| `G-05` 资源与治理落位 | 正式后台仓库与技术栈最终选定（`FC-04`/`05`/`06`）、非生产环境/部署归属（`FC-07/13`）、CI/CD（`FC-16`）、监控值班（`FC-17`）、具名团队（`FC-20`）、`FC-15` 正式合成数据方案登记、按 `G3` 更新权威 `DECISION_REGISTER` 与 IQ-05/09/15 签署补验 | 由 Owner / Ds Bit 指定资源、责任人或授权文档维护人走各自治理流程；不转化为编码任务 |
| `EC-*` 外发 | 21 份外部确认函的任何实际发送（含第一批 P0 函件与裁剪版 `EC-OPS-01`/`05`） | 继续保持 `PREPARED_NOT_SENT` 与“卡到具体编码点才单份申请”原则。本建议执行后**预计最先可能触及编码外部事实卡点的 3 份**为：`EC-DSB-06`（正式 Normalizer 规则/向量）、`EC-DSB-05`（四键与多文档唯一性）、`EC-DSB-01`（真实搜索参数/游标）；届时再按“最小问题集 + 具名接收方 + 脱敏与 SHA-256 核验”**逐份单独报 Owner 审批**（本次不申请、不发送） |

---

## 6. 提请 Owner 决定的唯一下一步

请 Owner 在以下选项中确定下一阶段授权（或另行指定子集/边界）：

- **选项 1（最小本地收口，推荐）**：授权 **N-1 + N-4**（本地守卫强制 + 真 RS256/RS v4 HTTP 离线集成验证）。
- **选项 2（本地组件扩展）**：授权 **N-1～N-4 全部四个任务包**（建议分两批交付复核：批一 N-1+N-2，批二 N-3+N-4；或按 Owner 指定顺序）。
- **选项 3（自选子集）**：仅授权 N-1～N-4 中的指定组合（如只做 N-1，或 N-1+N-2+N-3 暂不做 N-4 等）。

无论选哪项，建议授权书中同时写明：新工作分支从 `2b4ae71` 切出、`feat/dsbit-admin-local-dev-wo03` 永久冻结于 `2b4ae71`、禁止触碰 §5 全部待授权事项、验收须经 Reviewer 对固定新提交独立复核。在 Owner 作出明确授权前，执行方保持不动代码、不动环境、不外发。
