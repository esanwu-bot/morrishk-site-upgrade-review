# WP-05 真实 Provider 联调测试计划（REAL_PROVIDER_INTEGRATION_TEST_PLAN）

| 项 | 值 |
|---|---|
| 所属工单 | `WO-MORRISHK-SITE-FOUNDATION-03`（Owner 本人 2026-12-25 批准，方案 A，仅本地准备，暂不 push） |
| 固定站点基线 | `morrishk-site` `fd25ab5811f9111c24cfd9f7309bcb171f68dbf9`（`OWNER_ACCEPTED` / `PASS_WITH_DISCLOSURE`） |
| 执行边界 | 严格按工单 WP-05：**T0 仅梳理现有证据；T1～T6 全部只做测试设计，本工单不新增任何真实连接、不连接 Keycloak、不获取 Token、不连接 Ds Bit 服务、不连接真实数据库** |
| 状态边界 | `INTEGRATION_PREPARATION_DELIVERED`。本计划的存在不构成任何测试执行授权 |

---

## 1. 阶段总表与全局停止总线

### 1.1 阶段总表（本工单执行情况）

| 阶段 | 测试目标（工单定义） | 本工单是否执行（工单规定） | 本工单实际执行状态 |
|---|---|---|---|
| T0 | 固定 Mock 基线和现有回归测试 | 仅梳理现有证据 | **仅完成只读证据梳理**（见 §2；未重跑测试、未改文件） |
| T1 | Provider 契约一致性测试设计 | 设计，不新增真实连接 | **已完成设计**（见 §3；未编写/运行任何测试代码） |
| T2 | HTTP Client、超时、异常和错误映射测试设计 | 设计 | **已完成设计**（见 §4；仅用文字/表格描述用例） |
| T3 | Keycloak 认证与 Scope 验证测试设计 | 设计 | **已完成设计**（见 §5；未连接任何 Keycloak，包括本地 `127.0.0.1:8081`） |
| T4 | Ds Bit 测试环境端到端联调设计 | 设计，不连接 | **已完成设计**（见 §6；未连接任何 Ds Bit 实例） |
| T5 | 稳定性、安全性和异常恢复测试设计 | 设计 | **已完成设计**（见 §7；未执行压测/故障注入） |
| T6 | 生产接入前验收条件与发布检查 | 设计 | **已完成设计**（见 §8；未执行发布检查） |

### 1.2 适用于 T1～T6 所有阶段的通用前置纪律与“立即停止”总线（Stop-the-line）

1. **独立授权门禁**：T1/T2 中涉及纯本地 stub 的回放测试，仍需纳入获批的后续实施工单；凡涉及真实网络连接（T3 连 Keycloak、T4 连 Ds Bit RS、T5 故障演练、T6 生产检查）的测试，必须同时具备：
   - 针对该测试阶段的独立 Owner 实施/联调授权（写明目标环境、允许域名/IP 白名单、时间窗口、责任人）；
   - 非生产凭证专项授权（IQ-21 仅是非生产凭证的政策方向，明确**不授权**凭据签发/创建/读取/使用本身）。
2. **环境硬校验（测试脚本启动前自检）**：
   - 目标 Base URL 与 Token Endpoint 主机名必须命中该测试工单书面授权的主机白名单；
   - **严禁指向 G0 冻结环境 `dsb.0668xgwl.com`**（Q10c 明确 G0 冻结不重用），严禁指向任何生产域名（除非处于 T6 明确获批的生产发布窗口）；
   - 本地测试若允许 loopback，必须显式核对 `127.0.0.1` / `[::1]`，禁止 `0.0.0.0` 监听暴露给局域网。
3. **合成数据红线**：T1～T5 的所有业务输入数据**必须使用合成数据**（延续 `SYNTH-` 前缀约定与 IQ-02 `DEMO_FIXTURE` 标记原则）；严禁复制生产数据库全量、真实客户邮箱/公司名、真实未公开询价或真实用户 Token。若测试过程中发现返回中出现非预期的疑似真实个人/客户数据，**立即停止测试、断开连接、保留脱敏现场并报告 Owner 与安全负责人**。
4. **凭证与 Token 证据保护**：
   - 测试代码、fixture、断言参数、日志、截图、终端输出中**绝不打印** `client_secret` 或完整 JWT/access_token；
   - 认证证据文件只保存**非敏感 claim 子集**（如 `iss`、`aud`、`azp`、`iat`、`exp`、`exp-iat`、`scope`、token 类型、`kid` 前 8 位或哈希）以及原始 token 的 SHA-256 摘要（仅用于比对两次运行是否为同一 token，不可逆推原文）；
   - 测试完成后按 IQ-21 要求**撤销测试用凭证**（非生产凭证第三条附加限制：测试结束后撤销凭证），并留存撤销动作完成记录（不记录 secret 值）。
5. **禁止“修绿测试”式作弊**：不得为了让测试通过而关闭 TLS 证书校验（生产/预发代码中不得留 `verify=false` 开关被带入发布包）、放宽身份准入断言、把错误场景改成 Mock 兜底、或在断言里排除真实出现的失败。任何断言变更必须说明契约依据并经 Reviewer 复核。

---

## 2. T0：固定 Mock 基线与现有回归测试——现有证据梳理（本工单不执行测试）

### 2.1 基线与证据来源核对（本工单已做的只读核验）

- 实施工作区 `E:\workspace\独立站\morrishk-site-foundation-wt`：
  - `git rev-parse HEAD` = `fd25ab5811f9111c24cfd9f7309bcb171f68dbf9`（与工单指定已验收提交完全一致）；
  - tree = `7135c7b938587b04acd502377651151589339c4b`；
  - `git status --porcelain` 行数 = `0`（工作树无未提交变更，固定提交与本地工作树一致，无后续未验收代码混入）；
  - 远端状态：按 WO-02 已推送至 Codeup `origin` 同名分支 `feat/20261225-morrishk-site-foundation-01`（`PUSH_VERIFIED`），远端 `main` 未合并、未改动。
- 本工单**未**在 `morrishk-site-foundation-wt` 内执行 Codeception/phpunit/构建/E2E 命令（避免写入 `runtime/`、缓存锁文件或日志而破坏已验收工作区 0 变更状态）。下述结果均来自固定提交内文档与测试代码的只读核对，属于**既有证据转录**，不冒充本工单新跑的测试结果。

### 2.2 既有测试证据明细（来源：`fd25ab5:docs/implementation/WO-MORRISHK-SITE-FOUNDATION-01/ACCEPTANCE_REPORT.md` 与 `tests/mockapi/`）

| 证据项 | 既有记录结果 | 覆盖场景与对应基线安全不变量 | 证据可追溯文件（位于 `fd25ab5` 或审核分支） |
|---|---|---|---|
| 固定源码完整性 | `SHA256SUMS.txt` 116 项；R4 交付时全新只读检出核对 116/116 通过 | 源码、配置、文档未被篡改 | `docs/implementation/WO-MORRISHK-SITE-FOUNDATION-01/SHA256SUMS.txt` |
| Reviewer 复核与 Owner 验收 | Reviewer `PASS_WITH_DISCLOSURE`；F-01/F-02/F-03 全部 `CLOSED`；Owner `OWNER_ACCEPTED` | 并发锁互斥、租约边界、询盘并发幂等 | 审核仓库 `review/20261225-morrishk-site-foundation-impl` @ `5591e81` 审核材料与 R4 复核结论 |
| Codeception mockapi | `OK（57 tests, 1323 assertions）`；R4 最终代码连续 10 次全套 OK；PHP 7.4.3 NTS `php -l` 0 失败（报告总表 81 / AC-04 记 82 文件，统计口径差异已披露） | 正常映射（SYN-001/005/特殊字符）、未公开过滤（SYN-002～004/011/012）、非法身份组合与 MPN 不一致拒绝、404/400/409/503 错误映射、Provider 禁用缓存前 fail-closed、预算数学模型、缓存无 stale-if-error、日志 9 字段脱敏、多进程单飞锁跨租约边界 | `tests/mockapi/*.php`、`tests/mockapi/support/*.php`、报告 AC-04～AC-19 |
| 前端检查与构建 | `tsc --noEmit` exit 0；`vitest run` 8 files / 54 tests 通过；`next build --webpack` exit 0（29/29 静态页）；Node v22.23.4（非精确 22.22.2 已披露） | client.ts 解耦、前端不直连上游、五语种文案、JSON-LD 不含 `document_id` | 报告 AC-03/AC-13、前端测试文件 |
| 四模式 HTTP E2E | Mock 独立 4/4；Yii2 Mock real 45/45；timeout 8/8；`dsbit` 禁用配置 2/2（另验 `DSBIT_PRODUCT_READ_ENABLED=true` 503 `50301` 且缓存 `bypass`） | 端到端页面/API 行为、超时显示可恢复错误态而非空列表/404/Mock、真实开关禁用 fail-closed | 报告 AC-01/AC-02/AC-05～AC-14、AC-21 |
| 人工/视觉披露项 | 12 张 CDP 截图无横向溢出；键盘可达性仅静态语义/焦点检查（未做自动化逐键验证） | 可访问性边界 | 报告 AC-20 `PASS_WITH_DISCLOSURE` |

### 2.3 T0 已覆盖与未覆盖边界总结（作为后续测试补位清单）

- **T0 已证明**：在纯合成 Mock 下，站点应用层具备明确的错误分类外壳（`ProviderException` → 503 `50301`）、发布准入过滤、歧义剔除、缓存/单飞锁与配置 fail-closed。
- **T0 未证明（不可外推到真实 Provider）**：
  1. 没有真实 HTTP Client、TokenProvider 或 Bearer 头传输；
  2. `FakeDsBitProductProvider` 只在构造时由测试预先给出 `document_id` 列表拉取数据，未验证真实场景下 MPN→上游标识→详情的动态解析与分页搜索；
  3. `MOCK_SCENARIO` 注入的异常在 `guardProviderRead()` 一次抛出，未验证真实 HTTP 流中“读取到一半超时/返回 200 但 body 截断/返回 200 空体或 HTML 错误页”等部分响应异常；
  4. `SyntheticPublicationPolicy` 依赖 `synthetic=true`，对真实数据无验证价值；
  5. 未验证多机/多容器缓存与锁共享，也未验证产品撤回缓存即时失效。

---

## 3. T1：Provider 契约一致性测试设计（仅设计，不新增真实连接）

### 3.1 目标与范围

验证未来的真实 Provider 适配器（无论是实现 `DsBitProductProvider::readByDocumentId` 还是新的上游搜索/详情端口与 `ProductViewRepository` 桥接层）与最终确认的 Ds Bit 契约在请求构造、响应解析、字段类型、枚举、空值与异常分类上保持一致。

### 3.2 前置条件、环境与依赖

- **前置条件**：
  - WP-A 契约收敛完成：`CQ-01`（选 v4 还是候选 v1 或组合）与 `CQ-05/CQ-07/CQ-09/CQ-10`（身份键、多文档、身份状态、发布规则）有 Owner 书面结论；若选 v4 则按 v4-r4 冻结文本，若选候选端点则需其对应版本冻结。
  - 后续实施工单批准编写 Provider 适配器代码与契约测试代码（本工单不写代码）。
- **测试环境**：纯本机隔离环境（`127.0.0.1` loopback 临时测试 HTTP server 或 PHP 进程内 stub HTTP transport）；**不访问外部网络，不需要 Keycloak，不需要真实凭证**（测试 Token 使用固定假字符串如 `test-only-synthetic-token-not-jwt` 仅验证 Header 拼接，或本地即时生成的无权限测试字符串）。
- **依赖**：PHPUnit/Codeception（沿用现有 `tests/mockapi` 框架，不引入未经批准的新 composer 依赖，若需 Guzzle MockHandler 则使用项目已有依赖——`fd25ab5` composer 是否有 Guzzle 需实施前检查 composer.lock，若无则用自写假 Transport 接口注入）。

### 3.3 测试用例矩阵（输入数据 → 预期结果 → 判据）

| 用例 ID | 输入 / 模拟上游行为（全部合成 fixture） | 预期结果 | 成功判据 | 失败判据 |
|---|---|---|---|---|
| T1-C01（若选 v4）200 标准八字段 | 合法双确认 8 字段 JSON 裸对象（`brand_status=CONFIRMED, mpn_status=CONFIRMED`，非空 `uid/pbk1/document_id/document_version/normalizer_version`） | 返回正确映射的内部视图/快照；公开 `toSummary/toDetail` 不含 `document_id` | 全部字段值精确相等；`document_version` 键保留；无 PHP warning/notice | 出现字段错位（如把 `code` 包解析套用到 v4）、`document_id` 泄露到公开数组 |
| T1-C02（若选 v4）可选空值矩阵 | `document_version=null`；未双确认时 `uid=null, pbk1=null` 且 `identity_status` 为 `PENDING_BRAND/CONFIRMED` 等 3 种组合 | 键全部存在、null 位置正确 | `array_key_exists('document_version', ...)` 为 true 且值 `=== null` | 把 null 键删掉、把 `uid` 默认值写成 `""` 或字符串 `"null"` |
| T1-C03 非法身份与生命周期拒绝 | 分别构造：①缺任一必填键（含 `document_version` 键缺失）；②夹带 `lifecycle_status:"ACTIVE"` 或 `lifecycle`；③`brand_status`/`mpn_status` 未知枚举；④待确认却带非空 `uid`；⑤双确认但 `uid=""`；⑥`uid` 为数组/int；⑦`mpn=""` | 按契约抛协议拒绝/身份拒绝（`ProviderProtocolException` 或 `IdentityRejectedException`），**不形成公开视图、不写缓存** | 逐例断言异常类型、`getCategory()` 与零缓存写入 | 任何非法组合被放行形成 `ProductView` 或污染缓存 |
| T1-C04 字段弱类型防御 | `brand` 为 `true`/`123`、`identity_status` 为字符串、`mpn` 为数组、`uid` 含控制字符/超长字符串 | 严格类型校验拒绝（不因 PHP `(string)` 强转把 `true` 变成 `"1"`）；`MorrishkDisplayData` 等展示字段同样改为严格校验后测试 | 抛出预期协议异常；无 PHP `Array to string conversion` 警告 | 数组被强转成 `"Array"` 进入领域对象 |
| T1-C05（若选候选 v1）包络与模型适配 | 按冻结后候选 schema 生成 `ProductEnvelope`（含 `code/message/data/request_id/meta`）与 `Product`（`identity/technical/categories/documents/release`）fixture | 正确拆解外层包络并映射字段；识别 `identity_state` 单枚举映射规则 | 与 WP-A 确认的字段映射表 1:1 一致 | 把外层 `message` 当商品描述、遗漏 `meta` 中 `degraded_allowed` 判断 |
| T1-C06 Repository 契约可替换性回归 | 让参数化的 `RepositoryContractTest` 跑新的真实仓储实现（指向 T1 本地 stub server），用合成数据等价复现原公开集 | 与 `MockProductViewRepository` 满足**经 WP-A 修订后确认**的应用仓储契约（公开/404/过滤/分页/故障抛 `ProviderException`） | 原契约测试中有意调整的项（如多文档规则按 CQ-07 裁定）有 Owner 变更依据，其余 100% 通过 | 上游失败返回 `[]` 或部分数据伪装正常；同 key 不同次调用结果不确定 |
| T1-C07 v4 认证错误结构保真（回放模拟） | 按 v4 §2.2/2.4/2.7 精确回放 400/401/403 响应 JSON 与 `WWW-Authenticate` 头（固定 message 常量、`error.correlation_id`） | Client 解析出精确字符串 `error.code` 与 `correlation_id`，对外不暴露原始包体 | 解析出的 `error.code` 分别为 `INVALID_REQUEST`/`MISSING_CREDENTIALS`/`INVALID_TOKEN`/`FORBIDDEN`；日志含 `correlation_id` 且不含 token | 期望 v4 错误为整型 `code` 而解析失败；把上游 message 原样透传给浏览器 |

### 3.4 证据、停止条件与配合方

- **测试证据**：Codeception/pytest 输出日志、脱敏 fixture 文件（纳入版本库前过敏感扫描）、每个用例的断言计数与失败堆栈（不含敏感值）。
- **阻断问题与停止条件**：上游契约未冻结却要求按猜测字段断言；测试中发现真实代码路径发起非 loopback 外呼（静态扫描/网络代理拦截发现立即终止测试）。
- **必须使用合成数据**：全部（T1 100% 合成数据）。
- **需要 Ds Bit / Keycloak 配合方**：T1 本身**不需要**实时配合；仅需 Ds Bit 负责人在 WP-A 阶段提供书面契约 schema/示例确认。

### 3.5 T1 七要素核对小结（对照工单 WP-05 要求）

1. **测试前置条件**：WP-A 契约选型与身份/多文档/发布规则书面冻结；后续实施工单批准编写适配器与契约测试。
2. **测试环境和依赖**：本机 `127.0.0.1` 临时 Stub HTTP server 或进程内假 Transport；Codeception/PHPUnit 既有测试框架；不依赖外部网络、Keycloak 或凭证。
3. **输入数据与预期结果**：见 §3.3 `T1-C01～T1-C07`（全部合成 fixture 的合法/空值/非法组合/弱类型/包络/错误结构输入及预期映射结果）。
4. **成功判据和失败判据**：见 §3.3 各用例“成功判据 / 失败判据”列；任何非法身份组合形成公开视图或 `document_id` 外泄即整体 FAIL。
5. **测试证据及日志要求**：Codeception 断言输出、脱敏 fixture 文件与版本哈希、断言通过数/失败堆栈（不含 token/secret）；测试目录运行后日志不含上游原始秘密。
6. **阻断问题和停止条件**：上游契约未冻结却要求按猜测字段断言；静态扫描或代理监控发现测试进程发起非 loopback 外呼（立即停止）。
7. **合成数据与外部配合要求**：100% 使用合成数据；本阶段测试执行**无需** Ds Bit 或 Keycloak 实时配合（仅需 WP-A 阶段契约书面确认）。

---

## 4. T2：HTTP Client、超时、异常和错误映射测试设计（仅设计）

### 4.1 目标与范围

验证真实 HTTP Client 在不可靠网络、畸形/空体响应、权限/防枚举状态码、限流与服务端故障下的**超时预算、有限重试、单次 Token 恢复、错误映射和日志脱敏**行为。

### 4.2 前置条件、环境与依赖

- **前置条件**：CQ-11（状态码与 404/403(b)/503 映射）、CQ-12（JWKS/依赖故障空体 500 形态）、CQ-14（429 配额与 `Retry-After`）已有书面结论；后续实施授权允许编写 HTTP Client 代码。
- **测试环境**：本机 `127.0.0.1` 上的**可编程故障 HTTP Stub Server**（例如 PHP/Python 编写的本地测试脚本服务，支持按请求路径配置延迟、分块慢写、截断连接、返回指定 header/状态码/原始字节体，并记录每次收到的请求头与方法）。不使用外部公网 echo 服务。
- **时钟与预算**：生产代码使用可注入时钟/单调时钟（`hrtime`），测试中注入虚拟时钟断言预算数学模型 + 少量真实墙钟测试验证 OS socket 超时生效（容差如 ±150ms，避免 CI 抖动误报）。

### 4.3 测试用例矩阵（重点覆盖工单 §6“失败、超时、权限不足和安全边界”）

| 用例 ID | 模拟输入 / 故障注入 | 预期行为与重试次数 | 成功判据 | 失败判据 |
|---|---|---|---|---|
| T2-H01 Bearer 头与编码正确性 | 记录 Stub 收到的请求；路径参数含 `+`、`/`、空格、中文后缀的合成 `mpn` 或含特殊字符路径段 | 请求仅 1 个 `Authorization: Bearer <token>` 头；query/form 中无 token/secret；路径百分号编码正确 | Stub 侧检查 `Authorization` 计数 == 1，query 无 `access_token`/`client_secret` | Token 出现在 URL query、日志或 body；路径因未编码被截断 |
| T2-H02 连接拒绝 / 连接超时 | 连接一个已关闭的本机回环端口；或用 `iptables` 之外的无侵入方式（如路由黑洞不可用时以虚拟时钟+自定义 Transport stub）模拟 connect 超时 | 快速转换为 `ProviderTimeoutException`（连接失败类别不泄露 IP 给浏览器），在预算内按批准次数重试 | 总耗时 ≤ 设定预算上限；对外 HTTP 503 `code=50301`；Stub 收到尝试次数精确符合配置（如最多 2 次尝试，含首次） | 未捕获底层连接异常直接冒泡为 500 `50001`；重试次数超过设定或每次用满固定超时导致总耗时超预算 |
| T2-H03 读取超时 / 慢响应头 / 慢滴漏 body（Slow-drip） | Stub 接受连接后延迟发送响应头超过单次 timeout；或先返回 HTTP 200 与部分 JSON 然后每 1s 吐 1 字节永不结束 | 命中总读取 deadline 中断传输，抛 `ProviderTimeoutException`；残缺 JSON 绝不进入 `json_decode` 后续映射 | 总耗时 ≤ 预算上限；缓存中无该 key 的半成品数据 | 只设了 socket 阻塞超时导致慢滴漏永不超时；残缺 JSON 被解析并部分公开 |
| T2-H04 共享预算耗尽后不启动新尝试 | 第一次尝试已消耗预算大部分，使 `remainingMs < backoff + nextOpTimeoutMs` | 不发起第二次 HTTP 连接，直接抛超时异常 | Stub 收到请求次数 == 1；`ProviderCallBudget` 模型断言通过 | 超时后仍盲发第 2 次导致总耗时突破 5000ms |
| T2-H05 Token 获取 + 业务请求共享预算与单飞窗口配比 | 模拟 Token 端点耗时 1.2s 成功，业务请求耗时 1.5s 成功；另模拟 Token 端点超时场景 | 业务总耗时小于外部单飞等待窗口（确保 waiting 线程不会因 leader 还在正常执行就先 503） | 并发 20 请求在 stub 总耗时 < `refreshWaitTimeoutMs` 下全部得到一致结果，业务上游调用次数 == 1，Token 调用次数 == 1 | Token 慢导致等待者全部超时但 leader 后来写入缓存（可接受但需符合预期策略）；Token 请求并发发起 >1 次（无单飞） |
| T2-H06 401 `MISSING_CREDENTIALS` 与 `INVALID_TOKEN` 精确处理 | Stub 第一次返回 v4 401 `INVALID_TOKEN`（带 `error="invalid_token"` 挑战头），第二次收到新 Token 后返回 200 | Client 清缓存重取 Token **1 次**并重放 **1 次**成功返回 200；若 Stub 连续 3 次返回 401，则 Client 最多重放 1 次后 fail-closed | 统计 Stub 的 Token 端点调用次数 == 2（初次+重取）、业务端点调用次数 ≤2；最终成功时不缓存旧 token | 无限“401→刷 Token→401”循环；遇到 401 连刷 3 次以上 Token 打挂 AS |
| T2-H07 401 挑战头细节校验（v4 冻结值） | 分别返回 401 `MISSING_CREDENTIALS`（无 error 参数）与 401 `INVALID_TOKEN`（含 `error="invalid_token"`），以及多 `WWW-Authenticate` 头/含异常参数情况 | Client 不因为挑战头格式问题崩溃；识别标准值；解析逻辑只用状态码+白名单 `error` 参数类别，不把未知挑战头当指令执行 | 无 header 解析异常；不触发 Bearer 以外的认证跳转 | 把挑战头中的 `scope`/`realm` 参数当可执行命令或反射到公开响应 |
| T2-H08 403(a) 与 403(b) 区分测试（v4 核心边界） | A：403 + `WWW-Authenticate: Bearer realm="dsbit-business-api", error="insufficient_scope", error_description="...", scope="product.read"`；B：403 **无** `WWW-Authenticate` 头，body 与 A 完全相同 | A 归为 scope 权限不足（`forbidden_scope` 内部类别）：**0 次重试、0 次重刷 Token**，触发配置告警；B 归为资源层拒绝/不存在（按 CQ-11 裁定的对外映射） | 两者内部日志 `error_category` 可区分；A 绝不返回 404 伪装资源不存在；B 按裁定映射且对外不带挑战头 | 因 body 相同把 A 误判为 404（掩盖生产 Client 权限配置故障）；或把 B 当 Token 过期去刷 Token |
| T2-H09 400 认证格式错误与 422（若候选）区分 | 返回 400 `error.code="INVALID_REQUEST"`（v4 语义：认证格式错）与候选业务参数 40001/422 | v4 400 归为 Client 请求构造 bug（`ProviderProtocolException`/上游协议类别，不重试）；候选业务 400/422 归为参数拒绝不重试 | 所有 4xx（除明确批准的 401 单次恢复外）业务重试次数均为 0 | 把 400 当 5xx 重试 2 次 |
| T2-H10 5xx / 空体 500 / 非 JSON HTML 错误页 | 返回 500 空 body（模拟当前 Ds Bit WP-03/04 JWKS/DB/审计故障）、500 带 v4 JSON、502 Bad Gateway HTML、503、504 | 全部安全转换为上游不可用 `ProviderException`（对外 503 `50301`），绝不因 `json_decode(null)` 或访问数组键报错变成未捕获 TypeError 500 `50001`；**不因收到空体 500 去刷新 Token** | 响应 JSON 均为 `{code:50301, message:"Service temporarily unavailable", ...}`；日志 `correlation_id` 为空或有合法值，不含 HTML 片段 | 抛出未捕获异常暴露 HTML 错误页；把 500 当 `INVALID_TOKEN` 触发 AS 取 Token 风暴 |
| T2-H11 429 限流与 `Retry-After` | 返回 429 + `Retry-After: 1`（若契约为 42901 带 JSON）与 `Retry-After: 120`（超过当前预算）两种情况 | 尊重 Retry-After：剩余预算够时按预算等待重试（最多 1 次且加抖动）；`Retry-After` 超预算时立即 fail-closed 503，不睡眠占满 PHP worker 120 秒 | 记录 Client 实际等待时间（用虚拟时钟断言）；不无视 `Retry-After` 立即重试猛打上游 | 忽略 Retry-After 0ms 后立即重试；睡眠 120s 导致 worker 耗尽 |
| T2-H12 跨主机重定向与 SSRF 防护 | Stub 返回 `302 Location: http://127.0.0.1:<另一个端口>/evil`（模拟外泄目标）或 `Location: http://169.254.169.254/...`（云元数据地址） | HTTP Client **不跟随跨主机/非白名单重定向**（或跟随但**剥离 `Authorization` 头且目标必须在白名单**——建议直接禁止非白名单重定向）；错误码按非 2xx 处理 | 目标 `/evil` 端点收到请求次数 == 0（或未收到 `Authorization` 且测试判为不符合白名单预期）；不访问 link-local 地址 | Bearer Token 被发送到重定向目标主机；跟随 `file://` 或非 HTTP scheme |
| T2-H13 超大响应体防御 | Stub 持续返回 50MB JSON body（配置 Client 最大响应体例如 2MB/5MB，具体上限待实施确认） | 超过字节上限立即中断读取并抛 `ProviderProtocolException` / 上游响应超限异常 | Client 内存增量有界，不 OOM；不写完整超大 body 到磁盘或日志 | 把 50MB 全部读入内存且无长度检查 |
| T2-H14 熔断 / 失败放大防护 | 模拟上游持续超时/5xx，同时打入 100 个并发 CLI 请求（模拟冷缓存 + 多 key 或同 key） | 单飞合并同 key 请求；熔断器打开期间新请求快速失败（短路时间符合配置，如几十毫秒级返回 503），不在每个请求上重试 2 次把故障拉长 | 统计上游 Stub 接收到的总请求速率/次数低于无熔断基线（量化阈值在设计评审时固定）；恢复后熔断器能半开自愈 | 100 个并发请求每个都独立打上游 2 次共 200 次请求放大 |

### 4.4 T2 证据、停止条件与配合方

- **证据要求**：Stub 收到的请求日志（脱敏：仅记方法、路径模板、`Authorization` 头**是否存在**及 Token 的 SHA-256 前 8 位标识，不记完整 token）、Client 尝试次数、耗时测量、映射后的 HTTP/code/category 表格、9 字段白名单日志样本与 secret 扫描结果。
- **停止条件**：测试进程出现无法终止的挂起（外层测试 runner 强制超时 60s kill 并判 FAIL）；发现测试请求试图连出本机 loopback。
- **合成数据要求**：100% 合成数据与合成 token。
- **外部配合方**：**不需要** Ds Bit 或 Keycloak 实时配合（全靠本地 Stub）。

### 4.5 T2 七要素核对小结（对照工单 WP-05 要求）

1. **测试前置条件**：CQ-11/12/14（错误映射、空体 500、429 限流）有书面结论；后续实施工单批准编写 HTTP Client 代码。
2. **测试环境和依赖**：本机 `127.0.0.1` 可编程故障 HTTP Stub Server（模拟延迟/慢滴漏/截断/重定向/异常字节流）+ 虚拟时钟与单调时钟预算；无外部网络依赖。
3. **输入数据与预期结果**：见 §4.3 `T2-H01～T2-H14` 的故障注入输入与预期处理/重试行为。
4. **成功判据和失败判据**：见 §4.3 各用例判据列，核心为不超预算、重试/重刷次数精确、状态码映射正确、跨主机不带 Bearer、日志无秘密。
5. **测试证据及日志要求**：Stub 脱敏请求计数日志（仅记 `Authorization` 存在性与 token 哈希前缀，不记原文）、尝试次数与耗时记录、9 字段白名单 JSONL 日志样本、secret 扫描报告。
6. **阻断问题和停止条件**：runner 60s 看门狗强制终止挂起测试并判 FAIL；发现请求试图连出本机 loopback 立即停止；出现 Token/URL 敏感信息泄露判阻断失败。
7. **合成数据与外部配合要求**：100% 合成数据与合成 token；**无需** Ds Bit 或 Keycloak 实时配合。

---

## 5. T3：Keycloak 认证与 Scope 验证测试设计（仅设计，本工单不连接）

### 5.1 目标与边界

验证 Morrishk `TokenProvider` 与真实 Keycloak AS 的 Client Credentials 流程兼容，确认 Token 声明（`iss/aud/azp/exp/scope`）符合 Q3a/Q10d/Q2a 预期，验证凭证轮换、禁用、错误 scope 行为及缓存/单飞/脱敏正确性。

**职责边界**：T3 中“Keycloak 签发的 Token 能否被 Ds Bit RS 用 JWKS 验证通过”属于 **AS ↔ RS 联合验证**，需要 Ds Bit RS 配合（见 T3-10/T4）。Morrishk 侧单独测试时只验证 Token 获取、声明结构（解码不验签）与 Keycloak JWKS 可达性证据，不替代 RS 验签测试。

### 5.2 前置条件、环境与依赖

1. **书面授权**：T3 执行工单明确批准：连接指定非生产 Keycloak 实例（写明 host:port，如本地 `127.0.0.1:8081` 或经批准的 staging AS 域名）、使用专用非生产测试 Client 与测试 Secret；若涉及创建/修改/轮换 Client 或 Secret，还需 Admin API/管理控制台操作授权与执行人。
2. **Keycloak 实例治理前提**：
   - 若使用本地实例：先完成 `DsBit-Keycloak-Local` `abae218` 的**独立 Reviewer 复核**与 Owner 对本地部署的确认（当前状态为第一轮 `CHANGES_REQUIRED` 后实施方整改自测 14 PASS，复核/验收未闭环）；确认本地参数偏差（TTL 270s vs 300s、Issuer `127.0.0.1:8081` vs `localhost:8080`）已有 Owner 书面处置口径（CQ-20）。
   - 若使用 staging AS：需 IQ-10/IQ-22 书面确认、独立 staging Keycloak + 独立 DB 已部署并通过安全验收。
3. **测试 Client**：优先为测试专门注册独立测试 Client（测试结束撤销/删除），**不破坏**他人正在使用的 `morrishk-local` 开发 Client；测试 Secret 从受控环境变量注入测试进程，测试脚本不接收命令行明文 secret 参数。
4. **合成数据**：不涉及产品业务数据；测试身份仅使用专用测试 Client（`azp` 即测试标识）。

### 5.3 测试用例矩阵

| 用例 ID | 测试步骤（后续授权后执行） | 预期结果 | 成功判据 | 失败判据 / 风险解释 |
|---|---|---|---|---|
| T3-01 `client_secret_basic` 基础签发 | `TokenProvider` 通过 `Authorization: Basic` 头（body 仅 `grant_type=client_credentials&scope=product.read`）请求 `{issuer}/protocol/openid-connect/token` | HTTP 200；返回 JSON 含 `access_token`（3 段 JWT）、`token_type="Bearer"`、正整数 `expires_in`、`scope` 含 `product.read` | 状态码 200；`token_type` 匹配；`expires_in` 与批准 TTL（300s，或经批准的本地偏差值）一致 | 返回 401 `invalid_client`（检查 Client Authenticator 是否支持 Basic、secret 是否正确 urlencode 编码、Client 是否被禁用） |
| T3-02 显式 scope 请求必要性验证（Optional scope 行为） | 对照两次请求：A 带 `scope=product.read`；B 不带 `scope` 参数（仅 `grant_type=client_credentials`） | A 的 JWT `scope` 恰含 `product.read`（本地实测行为）；B 在 Optional scope 配置下 `scope` **不含** `product.read`（记录实际返回以验证配置） | 确认生产 `TokenProvider` 代码**总是显式发送 `scope` 参数**（静态代码审查 + mock 断言请求 body 含 `scope=product.read`） | 若实施者误以为不传 scope 也能拿到 `product.read`，联调必现 403(a)；本用例提前暴露 |
| T3-03 Scope 独立性（G5） | 专用测试 Client 同时配置 Optional `product.read` 与 `evidence.read` 时：C1 只请求 `product.read`；C2 只请求 `evidence.read`；C3 请求 `scope=product.read evidence.read` | C1 `scope` 只含 `product.read`；C2 只含 `evidence.read`；C3 两者均含且以空格分隔（`jwt_verifier.py` 按空格 split） | 三个 Token 解析出的 scope 集合分别精确匹配（注意 `Full Scope Allowed=false` 前提） | 授予一个 scope 自动附带另一个；scope 分隔符非空格导致 RS 解析失败 |
| T3-04 JWT 声明与 Q10d 对齐检查（仅解码 claim 白名单，不验签） | 解析 T3-01 Token payload 中的白名单字段（`iss, aud, azp, iat, exp, scope`），计算 `exp-iat` 并核对 Token header `alg`/`kid` 存在性 | `alg="RS256"`、`kid` 非空；`iss` 与配置逐字一致（不多尾斜杠、host 不为 `localhost` 与 `127.0.0.1` 混用）；`aud == "dsbit-business-api"` 或为包含它的数组；`azp` 等于测试 `client_id`；`exp-iat` 等于配置 TTL 且 `≤ 300` | 全部布尔断言通过；证据文件仅落这些 claim 字段与 token SHA-256 摘要 | `exp-iat > 300`（超过 Q10d 上限会被 RS 拒绝）；`iss` 因 Host 写法不同与 RS `ICPDF_PRODUCT_READ_ISSUER` 不一致；`azp` 缺失（RS `jwt_verifier.py` 要求 `azp` 必填） |
| T3-05 错误 Secret / 未知 Client 行为 | 使用故意错误的合成 secret（通过临时测试配置传入，不记录该假 secret）请求 Token | Token 端点返回 HTTP 401（或 400）且 JSON `error == "invalid_client"`（RFC 6749 §5.2） | Client 捕获并抛脱敏 `ProviderAuthException`（配置/凭证类别），不进入业务 API 请求（上游 API Stub 收到 0 次请求）；无无限重试 | 客户端在 invalid_client 后连续重试导致触发 Keycloak 暴力破解锁定 |
| T3-06 未授权 scope 请求（`invalid_scope` 实测口径） | 请求一个明确未在 Client Optional/Default scopes 中授予的测试 scope（如临时定义的 `test.unauthorized.scope`） | 记录 Keycloak 实际行为：预期 HTTP 400 `invalid_scope`（若 Keycloak 配置为严格拒绝）或返回 200 但 token 裁剪掉该 scope | 两种情况都被 Client 正确处理：前者映射配置 fail-closed；后者在调用 RS 前能通过对 `scope` 响应字段的非空检查提前告警或安全请求并由 RS 403(a) 兜底 | 未预判 Keycloak 是“报错”还是“静默裁剪”导致错误处理分支写错——本测试目的就是拿到书面实测事实 |
| T3-07 Secret 轮换与双活窗口实证（专用测试 Client 上） | 在专用临时测试 Client 上执行：S1 取 token 成功 → 轮换 Secret 得到 S2 → 立即用 S1 请求 token、用 S2 请求 token（需授权 Admin API 或运维配合执行） | 记录 S1 是否立即 `401 invalid_client`（本地 KC-09 历史证据为立即 401）、S2 是否 `200`；检查 Keycloak 是否支持配置多 Secret 并存窗口 | 输出轮换事实报告并据此更新《Client Secret 轮换 Runbook》（若无双活，必须写明同步切换原子性与维护窗口要求） | 凭想象假设“轮换有 5 分钟双活窗口”而不实测，导致生产轮换即故障 |
| T3-08 Client 禁用与 K1 Option A 残余窗口验证（需 RS 配合部分标 RS） | 禁用测试 Client → 请求新 Token；随后用禁用前已签发的未过期 JWT（若 T3 配 RS 联验）调 RS | 新 Token 请求立即失败（401/400 `invalid_client`）；已签发 JWT 在无撤销名单机制下是否继续有效至 `exp` 由 Ds Bit RS 实测确认（预期 ≤300s 自然过期） | 书面确认 K1 Option A 的实际残余窗口与 Owner 预期一致 | 团队误以为禁用 Client 会立即终止所有在飞 JWT（产生错误的安全预期） |
| T3-09 Token 缓存与单飞并发 | 本地进程内缓存过期边界测试 + 20 个并发 CLI worker 同时请求需要 Token 的 stub 业务接口（Token 端点指向真实非生产 Keycloak 计数或代理计数） | 所有 worker 使用同一个有效 Token；在 TTL 内对 Keycloak Token 端点的请求次数为 **1 次**（单飞刷新） | 通过临时只读计数（或测试代理计数）验证 Token 请求数为 1；无 token 明文写入共享日志 | 20 个 worker 并发打 Token 端点 20 次（浪费且可能触发速率/暴力破解防护） |
| T3-10（DS BIT RS 责任方主导，Morrishk 配合）Keycloak JWT 在 RS 的端到端验签 | 用本地/非生产 Keycloak 签发的真实 RS256 JWT，调指向同一 Keycloak issuer/JWKS 的 Ds Bit RS `/product/read/{合成 document_id}` | RS 通过 JWKS 拉取公钥验签成功（不再用 WP-03/WP-04 的临时合成 JWKS server），返回 200（合成文档存在时） | 这是目前完全缺失的一环：证明 `jwt_verifier.py` 与真实 Keycloak 26.8.4 签发的 JWT（`aud` 格式、scope 格式、kid、issuer）完全兼容 | 任一失败即暴露 AS 与 RS 配置/实现不匹配（如 `aud` 数组 vs 字符串、`scope` 格式、`exp-iat` 上限、Keycloak `iss` 双斜杠），必须阻塞后续 T4 |
| T3-11 测试证据脱敏与测试后凭证撤销 | 扫描 T3 全部输出文件、stdout/stderr、临时目录与 Shell 历史；测试结束后撤销测试 Client 凭证或删除临时测试 Client | 输出中 0 处 `client_secret`、0 处完整 JWT 串（正则匹配 `eyJ[A-Za-z0-9_-]+\.eyJ` 三段式串扫描为 0）；临时测试 Client/Secret 已清理或轮换撤销 | 脱敏扫描工具退出码 0 + 撤销操作记录截图/JSON（不含 secret） | 证据目录遗留原始 token 或 secret 未撤销 |

### 5.4 T3 前置配合方与停止条件

- **需配合方**：Ds Bit 团队（Keycloak Client 注册/轮换权限，IQ-11）、运维/安全（网络与凭证保管、IQ-21 限制落实）、Ds Bit 后端（T3-10 RS 联合验签环境）。
- **T3 专属停止条件**：Token 端点返回的 `exp - iat` 超过 300s（直接违反 Q10d，RS 必然拒绝，立即停止并报告 Owner）；发现测试 Token 的 `iss`/`aud` 指向非预期环境（如误连生产 Keycloak）立即停止并安全丢弃 token（不写入任何文件）。

### 5.5 T3 七要素核对小结（对照工单 WP-05 要求）

1. **测试前置条件**：T3 执行工单明确授权连接目标 Keycloak 及凭据操作（IQ-21 本身不授权凭据操作）；若用本地实例须先完成 `abae218` 独立 Reviewer 复核与 Owner 对 270s/8081 偏差的确认；测试 Secret 经受控环境变量注入。
2. **测试环境和依赖**：指定的非生产 Keycloak（本地 `127.0.0.1:8081` 或经批准的 staging AS）；Admin API 或运维配合（仅 T3-07/T3-08 轮换/禁用用例）；T3-10 另需配置好该 issuer/JWKS 的 Ds Bit RS 环境。
3. **输入数据与预期结果**：见 §5.3 `T3-01～T3-11`（Basic 取 Token、显式/缺省 scope 对照、scope 独立性、claim 白名单核对、错误 secret、未授权 scope、轮换、禁用、并发单飞等）。
4. **成功判据和失败判据**：见 §5.3 判据列；`exp-iat` 必须 ≤300s、`azp` 非空、`iss` 逐字匹配、`aud` 含 `dsbit-business-api`；T3-10 RS 必须用 Keycloak 真实签发的 Token 验签通过。
5. **测试证据及日志要求**：脱敏结果文件 `t3_results.json`（仅含 HTTP 状态码、`error` 字符串、白名单 claims 子集与 token SHA-256 摘要、断言布尔结果）、`t3_summary.txt`、T3-11 脱敏正则扫描报告（`eyJ...` 三段式 token 与 secret 0 命中）及测试结束凭证撤销记录。
6. **阻断问题和停止条件**：Token `exp-iat > 300`；`iss`/`aud` 指向非授权环境（如误连生产 AS）；发现 secret/完整 token 落入输出文件立即停止并清理。
7. **合成数据与外部配合要求**：只使用合成测试 Client 与非生产数据，不使用生产凭证；**需要** Ds Bit 团队（IQ-11 Client 注册/轮换）、运维/安全（网络与凭证保管）配合，T3-10 还需 Ds Bit RS 负责人配合。

---

## 6. T4：Ds Bit 测试环境端到端联调设计（仅设计，本工单不连接）

### 6.1 目标与拓扑

验证在真实 AS（Keycloak）+ 真实 RS（Ds Bit `product.read` 或经确认的最终接口）+ 非生产数据集下，从浏览器到上游的完整链路功能、错误语义与发布边界。

目标拓扑：
```text
Browser → Next.js（frontend，API_MODE=real）→ Yii2 /api/v1（独立入口）
  → ProductViewService（缓存+单飞）→ 真实 ProductViewRepository / Provider 适配
  →（HTTPS 或受控内网，Bearer JWT）→ Ds Bit RS（配置 Keycloak issuer + JWKS 验签）
  → Ds Bit 非生产产品数据库（仅含批准的合成测试数据集）
```
（同时确认 Ds Bit RS 进程访问的 Keycloak JWKS URL 网络可达；RS `ICPDF_PRODUCT_READ_HOST` 当前代码限制 `127.0.0.1`，外部访问须经运维配置的反向代理。）

### 6.2 前置条件与环境依赖

1. **实施与联调授权全部到位**：
   - Morrishk 侧获得 `REAL_PROVIDER_IMPLEMENTATION_AUTHORIZED`（针对明确提交与环境）与非生产联调授权；
   - 非生产凭证操作授权（IQ-21 三限制落实：仅非生产域名/数据、secret 不入库、测试后撤销）；
   - Ds Bit 侧提供联调环境接入授权与测试数据预置授权。
2. **P0 契约问题已书面闭合**（`CONTRACT_OPEN_QUESTIONS.md` 中 CQ-01～CQ-05、CQ-07～CQ-11、CQ-13、CQ-18～CQ-20）：接口选型、URL/路由前缀、键编码与多文档规则、展示字段来源、真实发布规则、错误映射表、Scope 对照表全部冻结；客户端解析器按该版本实现并通过 T1/T2/T3。
3. **Ds Bit RS 环境就绪**：
   - 固定 commit（推送至远端、Reviewer 复核状态明确）部署在约定的非生产环境；
   - RS 的 `ICPDF_PRODUCT_READ_ISSUER` 指向联调 Keycloak 的精确 issuer，且已通过 T3-10 验证；
   - RS 连接的是**独立的非生产测试数据库**，不含生产客户/未脱敏生产数据（IQ-21）。
4. **预置合成测试数据（双方提前约定 ID 与预期，禁止测试中途随意改预期）**：

| 合成数据代号 | 特征 | 联调预期 |
|---|---|---|
| `E2E-SYN-CONF-A` | `brand_status=CONFIRMED, mpn_status=CONFIRMED`，完整展示映射字段，`release` 为已发布 | 列表/搜索/首页推荐（若适用）可见，详情 200，字段完整准确，`document_version` 按上游值 |
| `E2E-SYN-NULLVER` | 双确认但 `document_version=null`、部分可选展示字段缺失 | 详情 200，`document_version` 键存在且为 `null`，页面显示缺省文案而非报错 |
| `E2E-SYN-PEND-BRAND` / `PEND-MPN` | 仅 Brand 待确认 / 仅 MPN 待确认（`uid/pbk1` 均为 null） | 公开列表/详情/搜索均**不可见**（对外按既定不存在语义，不泄露待确认原因） |
| `E2E-SYN-MULTIDOC-SAME` | 同一 `(mpn_norm, brand_norm)` / 同一 `uid/pbk1`，但对应 **2 个不同 `document_id`** | 按 CQ-07 Owner 裁定的新规则验证（若裁定归同一产品正常展示，则详情 200 而非旧 `ProductLocator` 的误杀剔除；若另有版本优先级则选中预期文档）——**此用例直接验证旧歧义逻辑改造结果** |
| `E2E-SYN-MULTIBRAND` | 同一 `mpn_norm` 但不同 `brand_norm`（两个独立 `uid`/业务键） | 按 CQ-05 URL/品牌消歧方案验证不串型号、不乱合并 |
| `E2E-SYN-SPECIAL-MPN` | MPN 含 `+`、`/`（如 `SYNTH-XX+1/2`）及连字符/点号 | 详情页 URL 正确编码、直接访问与搜索跳转均 200，无路由截断或 404 |
| `E2E-SYN-UNRELEASED` | 上游存在但状态为未发布/draft/revoked（非公开状态） | 公开出口不可见；撤回/未发布对外码按 CQ-11/CQ-15 裁定执行（若为 410 或 404 必须严格匹配且**不返回缓存中的旧 200 内容**） |
| `E2E-SYN-NONEXIST` | 双方约定上游不存在的 MPN / document_id | 按 CQ-11 裁定返回预期状态（v4 上游 403(b) → 站点既定对外码），且不在日志泄露上游敏感结构 |

### 6.3 E2E 场景矩阵与成功/失败判据

| 场景 ID | 场景与操作 | 预期结果 | 成功判据 | 失败判据 |
|---|---|---|---|---|
| E2E-01 正常详情与字段完整性 | 浏览器访问 `E2E-SYN-CONF-A` 详情页与 `/api/v1/models/{mpn}` | 页面 200 渲染真实非合成数据标识，`data_source.provider` 为真实标识、`synthetic=false`，不含 `SYNTHETIC DATA` 横幅，也不含 `document_id` | API 断言字段逐项匹配上游预期；页面无 hydration 报错 | 页面显示 `synthetic=true` 或残留 Mock 横幅；响应里出现 `document_id` |
| E2E-02 正常搜索/翻页/过滤 | 以匹配关键词搜索、切换第 1/2 页、组合品牌/分类筛选 | 分页游标正常工作（不再要求 `synth:` 前缀），不重复不遗漏（在数据集静态期间）；过滤结果符合映射规则 | 逐页 item 键集合无交集且并集等于预期匹配全集（静态数据下） | 真实游标被 `/^synth:\d+$/` 拒绝为 400；第 2 页重复第 1 页数据 |
| E2E-03 身份未确认不公开 | 访问 `PEND-BRAND` / `PEND-MPN` 的详情与搜索 | 详情返回既定不可见状态码（404 或裁定值），搜索 0 命中 | 公开 JSON、HTML、sitemap、JSON-LD 均不含该型号 | 任何公开出口出现待确认型号 |
| E2E-04 多文档同产品（CQ-07 规则） | 访问 `E2E-SYN-MULTIDOC-SAME` | 按 CQ-07 书面规则精确呈现（不被误杀，也不生成重复产品） | 详情状态码与展示文档版本严格符合裁定 | 被旧 `countDistinctDocumentsForMpn > 1` 规则直接剔除为 404（若裁定应可见） |
| E2E-05 上游 401 Token 过期自动恢复 | 测试期间由运维使 Morrishk 本地缓存的 token 失效（或用短 TTL/提前过期模拟），触发下一次详情请求 | Client 自动重取 Token 1 次后成功，用户无感或仅见极短暂延迟 | 最终返回 200；日志仅记录一次受控 token refresh 成功，无 secret | 直接返回 503 需人工重启 PHP；或陷入重刷死循环 |
| E2E-06 403(a) Scope 配置错误演练 | 在隔离演练步骤中临时将测试 Client 移除 `product.read` 授权（或请求一个不含该 scope 的测试 token）后发起请求 | Morrishk 对外返回脱敏 503 `50301`（不是 404，也不是上游 403 JSON），触发 `forbidden_scope` 内部告警日志 | 状态码 503 + `code=50301`；日志含 `request_id` 与上游 `correlation_id` 关联（若有）且无 token；告警触发 | 返回 404 误导用户以为产品下架；把上游 `WWW-Authenticate` 透传给浏览器 |
| E2E-07 Ds Bit RS 宕机 / 网络超时（上游故障不伪装） | 与 Ds Bit 运维约定在故障窗口暂停测试 RS 进程（或阻断测试链路）后访问详情与搜索 | 返回 503 `50301` + 前端可恢复错误态（“Data source is temporarily unavailable”），**绝不显示 Mock 产品、绝不伪装“无此型号” 404**；RS 恢复后请求自动恢复正常 200 | 故障期 100% 请求 fail-closed 且无 Mock 数据字样；恢复期无需重启 Morrishk 即可成功；缓存中旧 60s 条目按 TTL 规则到期后不被 stale-if-error 返回（除非 Owner 另有书面 SLA 决策） | 故障期返回了 `SYNTH-` 数据；RS 恢复后仍持续 503 超过缓存 TTL |
| E2E-08 产品撤回时效与缓存失效（CQ-15） | 对已公开且有缓存的 `E2E-SYN-CONF-A` 在 Ds Bit 测试侧执行撤回/下架，测量从撤回生效到 Morrishk 详情/列表不再展示的时间 | 在 CQ-15 Owner 批准的最大传播窗口内下架；若要求“立即停止展示”，则下一次请求即不得返回旧缓存 200 | 实测传播耗时 `T_revoke` ≤ 批准 SLA；sitemap/JSON-LD 同步不再包含 | `T_revoke` 超 SLA（例如仍被 60s 缓存挡住 40 秒而 SLA 要求即时） |
| E2E-09 跨系统关联 ID 对账 | 发起 10 个包含成功与失败的测试请求，记录每个请求的 Morrishk `request_id`（响应头 `X-Request-Id`）与服务端日志中的上游 `correlation_id` | 由 Ds Bit 配合方凭 `correlation_id`（或时间窗）在 RS 审计/日志中定位到对应请求记录 | 10/10 请求可双向对上；两边日志均不含 `client_secret` 或完整 token | Morrishk 日志无上游 `correlation_id` 导致联调故障无法定位；日志出现敏感信息 |

### 6.4 T4 证据与停止条件

- **证据包**：脱敏测试执行报告（每场景请求/响应状态码与脱敏 JSON 摘要、截图）、双方日志片段（仅白名单字段）、传播时延测量表、测试结束凭证撤销记录。
- **立即停止并回滚测试配置的阻断条件**：
  - 发现任何请求实际打到了生产 Ds Bit 域名或生产 Keycloak；
  - 公开接口泄露 `document_id`、`client_secret` 或 Token；
  - 上游非公开/未确认身份产品被公开渲染；
  - 上游故障时页面出现 Mock 合成数据；
  - 出现持续超过 5 分钟的 5xx 风暴或上游 CPU/负载异常飙升（立即关闭 Client 上游开关，切回 `providerBlocked` fail-closed 状态并通知双方负责人）。

### 6.5 T4 七要素核对小结（对照工单 WP-05 要求）

1. **测试前置条件**：`REAL_PROVIDER_IMPLEMENTATION_AUTHORIZED` 与非生产 E2E 联调授权、非生产凭据操作授权齐备；P0 契约问题（CQ-01～05/07～11/13/18～20）书面闭合；T1/T2/T3（含 T3-10）已通过。
2. **测试环境和依赖**：完整非生产链路 `Browser → Next.js → Yii2 /api/v1 → Morrishk 真实 Provider → Ds Bit RS（Keycloak 验签）→ Ds Bit 非生产数据库`；双方约定的固定 commit 与非生产入口。
3. **输入数据与预期结果**：§6.2 `E2E-SYN-*` 合成数据集（双确认、可选空值、双维度待确认、同身份多文档、同 MPN 多 Brand、特殊字符 MPN、未发布/撤回、不存在）+ §6.3 `E2E-01～E2E-09` 场景预期。
4. **成功判据和失败判据**：见 §6.3 判据列；强调公开数据 `synthetic=false` 且无 `document_id`、未确认/未公开不可见、多文档按 CQ-07 新规则呈现、故障不回退 Mock、撤回在 SLA 内完成、跨系统 ID 10/10 可对账。
5. **测试证据及日志要求**：脱敏 E2E 报告与页面截图、每次请求的 `X-Request-Id` 与服务端日志上游 `correlation_id` 对照表、双方白名单日志片段、撤回传播时延记录、测试后凭证撤销凭证。
6. **阻断问题和停止条件**：误连生产 Ds Bit 或生产 Keycloak、泄露 `document_id`/secret/Token、未公开身份数据被公开、故障时出现 Mock 数据、上游负载异常飙升（任一发生立即关闭上游开关并停止）。
7. **合成数据与外部配合要求**：业务数据**必须 100% 为约定的合成数据**（严禁生产数据副本）；**必须** Ds Bit 接口负责人（环境、数据、故障注入、查审计）与 Keycloak/运维责任方配合。

---

## 7. T5：稳定性、安全性和异常恢复测试设计（仅设计）

### 7.1 前置条件与环境

- T4 已通过且非生产联调授权窗口覆盖稳定性/故障测试；使用独立的性能/稳定性测试数据（合成数据，量级如 1,000 / 10,000 条合成产品记录用于分页与缓存容量测试，规模由 Owner/性能目标确认）。
- 并发测试客户端使用多进程 CLI worker（如 `proc_open` / Python `asyncio` 多任务）而非 Windows 单进程 PHP 内建服务器压测自己；压测流量发生器与服务器资源隔离并监控 CPU/内存。

### 7.2 测试矩阵

| 用例 ID | 测试类型与负载设计 | 预期目标 / 指标（具体数值门槛在 WP-A/性能方案中由 Owner 确认） | 成功判据 | 失败判据 |
|---|---|---|---|---|
| T5-S01 缓存冷启动并发单飞压力 | 清空产品缓存，同一瞬时发起 50 个并发 CLI 请求同一 MPN 详情 + 同一搜索条件 | 单机环境下对上游同一 key 的仓储/HTTP 读取严格为 1 次（单飞），其余 49 个从缓存获得 `hit`；若为多实例部署则验证共享锁/上游 QPS 受控（按 CQ 决策） | 上游 Stub/RS 侧统计该 key 请求数 == 1；全部成功请求结果逐字节一致；无死锁 | `max_active > 1`（同 key 并发打上游）；出现缓存脏读或锁文件永久残留导致后续全部 503 |
| T5-S02 超参考租约/长耗时上游恢复 | 模拟上游处理耗时超过 `DEFAULT_LEASE_REFERENCE_SECONDS=30`（注意：不能靠调高预算掩盖，需同时验证 5000ms 单飞等待窗口的行为）以及超 `REFRESH_MAX_DURATION_MS`（20s）结果保护 | 按 R4 已验收语义：持有 `flock` 者不会因参考租约到期被抢锁；等待者超 5000ms fail-closed；超预算结果不写缓存 | 跨进程时间戳断言 `max_active=1`；超预算结果 0 写入缓存 | 锁在 A 未完成时被 B 获取并并发打上游；超预算陈旧结果被写入缓存 |
| T5-S03 上游故障持续 30 分钟的稳定性与熔断恢复 | 上游模拟持续 5xx/超时 30 分钟，期间以固定 RPS 打入流量；随后恢复上游 | ①熔断/短路保护生效，避免请求堆积耗尽 PHP-FPM worker；② Morrishk 自身内存稳定（无每请求泄漏累积）；③上游恢复后在熔断半开探测后自动恢复，无人工清缓存需求 | 记录 PHP-FPM active worker 数、内存曲线、失败响应 P99 时延；恢复后 2 个缓存周期内错误率回落至正常水平 | PHP-FPM worker 全部卡死导致连 `/health` 都无法响应；上游恢复后仍因坏缓存或坏 Token 缓存持续失败 |
| T5-S04 Keycloak 短暂不可用后自愈 | 在非生产隔离环境短暂停止 Keycloak 进程（或阻断到 AS 的网络，时长 2 分钟）——注意仅影响 Token 获取，已有缓存 Token 未过期前业务仍可用；超过 Token 寿命且 AS 仍不可用时业务 fail-closed；随后启动 Keycloak | ①已有有效 Token 继续工作；②Token 过期且 AS 不可用时返回脱敏 503 且**不重试风暴**；③Keycloak 恢复后下一次 Token 刷新自动成功 | 恢复时间 ≤ 配置探测间隔；Keycloak 端无暴力破解锁定测试 Client | AS 恢复后 Client 仍永久缓存了“认证失败”状态而不重试；H2 数据因强杀丢失配置（用优雅停服） |
| T5-S05 签名密钥轮换演练（JWKS `kid` 切换） | 在非生产 Keycloak 隔离环境生成新 Realm 签名密钥（使新签发 JWT 的 `kid` 改变），观察 RS 与 Client 行为 | 验证 Q10d JWKS 缓存（60s）与未知 `kid` 同步刷新/冷却（30s）实际表现；若轮换期间 RS 短暂拒绝旧 token 或触发冷却内部错误，Morrishk 的单次重试策略不会把问题放大成故障风暴 | 输出轮换时间线：token 何时开始签发新 `kid`、RS 何时可验证新 `kid`、旧 `kid` 是否在 `OD-Q3A-02` 公式保留窗口内继续可验；业务 5xx 峰值在可接受窗口内 | 旧 key 过早删除导致全部存量 JWT 401；RS 冷却期 bug 导致长时间持续 500 |
| T5-S06 敏感信息全链路渗透扫描 | 在测试环境埋入独特的 Canary 字符串作为测试 `client_secret` 和测试 Token 的 payload 标记，执行正常、401、403、超时、500、 malformed、熔断全部路径 | 对①HTTP 响应 body 与响应头、②HTML/JS bundle 与 `__NEXT_DATA__`、③Yii `runtime/` 全部文件与 JSONL 日志、④PHP-FPM stderr/系统日志、⑤测试证据目录做字符串搜索，**Canary 命中数 == 0** | 扫描脚本对 Canary secret、完整 Canary token 均 0 命中 | 任一日志/异常堆栈/响应中出现 Canary（定位泄露点并判 T5 阻断失败） |
| T5-S07 上游响应注入与畸形输入鲁棒性 | 上游返回包含 CRLF `\r\nSet-Cookie:` 的 `correlation_id` 或 `brand`/`mpn` 字段、包含 `<script>` 的展示字段、超大 `identity_status` 嵌套对象 | 日志输出 JSON 编码转义后不含原始换行（单行 JSON 一条一记录）；前端 React 默认转义渲染 `<script>` 为纯文本（无 XSS）；协议校验拒绝畸形结构 | 日志行数与请求数匹配（无日志伪造行）；页面 `<script>` 不执行（检查 DOM 无新增 script 节点）；无安全告警 | CRLF 注入伪造审计日志行；前端 `dangerouslySetInnerHTML` 渲染上游文本导致 XSS |
| T5-S08 缓存毒化与跨环境串扰演练 | 在同一台机器上先以 `PRODUCT_DATA_PROVIDER=mock` 预热缓存，再切换到测试用真实 Provider 配置（或不同环境 Base URL） | 两种数据源/环境的缓存 key 完全隔离，真实模式绝不会命中 Mock 缓存键；非白名单配置（如 provider 拼错）100% fail-closed 503 | 切到真实 Provider 后首个请求向上游发出（缓存 `miss` 而非 Mock 数据 `hit`） | 真实模式下返回了 `SYNTH-LM358-001`（直接判 T5 严重安全失败并停止上线流程） |
| T5-S09 NTP 时钟偏移影响演练（受控隔离环境） | 在隔离测试机/容器（不动宿主机全局时钟！使用容器 namespace 或 faketime 环境变量仅对测试进程生效）模拟 AS、RS、Client 三者时间偏差 ±2s / ±5s | 验证 `CLOCK_SKEW_SECONDS = 0` 下 ±2s 偏移对已签发 Token 验证的影响（若 Token 在偏差期间被判过期/未生效返回 401，确认监控告警能否捕获） | 输出时钟偏差敏感性报告，支撑“>1s 告警、>5s 严重告警”阈值落地 | 直接修改共享宿主机系统时间（禁止操作！只允许进程级时间注入隔离测试） |

### 7.3 证据与外部配合方

- **证据**：压测指标时间序列（RPS、P50/P95/P99、上游 QPS、错误码分布、worker 数、内存）、并发统计计数器原始 JSON（脱敏）、故障注入与恢复时间线日志、安全 Canary 扫描报告。
- **需配合方**：Ds Bit 运维/后端（RS 与 AS 故障注入窗口、JWKS 轮换窗口、RS 侧 QPS 统计）、安全负责人（安全渗透边界与审计复核）、Morrishk 运维（PHP-FPM/缓存指标采集）。
- **停止条件**：上游或 Morrishk 服务器负载不可恢复、内存持续增长疑似 OOM 趋势、影响同主机其他非测试服务（如 phpstudy 的 8080 服务）时立即停止压测。

### 7.4 T5 七要素核对小结（对照工单 WP-05 要求）

1. **测试前置条件**：T4 已通过；非生产稳定性/安全/故障演练专项授权获批（含时间窗口与同主机其他服务隔离承诺）；性能门槛指标在方案中确认。
2. **测试环境和依赖**：隔离的非生产联调环境（含独立合成测试数据集）；多进程 CLI / asyncio 压测发生器（不在 Windows 单进程内建 server 上自压自）；容器/faketime 进程级时钟隔离工具（禁止改宿主机全局时钟）；PHP-FPM 与系统监控采集。
3. **输入数据与预期结果**：见 §7.2 `T5-S01～T5-S09`（冷缓存 50 并发、超参考租约长任务、30 分钟持续故障、AS 短暂不可用、密钥 `kid` 轮换、全链路 Canary 渗透、CRLF/脚本/畸形注入、缓存跨源毒化、进程级时钟偏移）。
4. **成功判据和失败判据**：见 §7.2 判据列；任一出现锁互斥破坏（`max_active>1`）、Mock 数据串入真实缓存、Canary secret/token 泄露或 XSS 执行即整体 FAIL。
5. **测试证据及日志要求**：RPS/延迟分位/错误码分布/上游 QPS/worker 数/内存时间序列 JSON、故障注入与恢复时间线日志、脱敏的并发统计计数器输出、Canary 与正则泄露扫描报告（0 命中证据）、密钥轮换时间线表。
6. **阻断问题和停止条件**：上游或站点服务器负载不可恢复、内存持续增长疑似泄漏、波及同主机非测试业务（如 phpstudy 8080 服务）、任何安全红线触发——立即停压测并按应急步骤恢复环境。
7. **合成数据与外部配合要求**：全部负载与产品数据**必须使用合成数据**（可扩大规模至 1k/10k 合成记录但不含真实数据）；**需要** Ds Bit 运维/后端（RS 与 AS 故障窗口、密钥轮换、负载数据）、安全负责人、Morrishk 运维配合。

---

## 8. T6：生产接入前验收条件与发布检查（仅设计）

### 8.1 目标

提供一份可逐项签核的 **Production Readiness Gate（上线门禁检查单）**，只有全部 `BLOCKER` 项通过且 Owner 签署上线决定后才允许打开生产真实读取开关。

### 8.2 上线门禁检查表（Gate Checklist）

| Gate ID | 检查域 | 具体验收条件（全部满足才算通过） | 证据要求 | 责任人 / 签署方 | 是否 BLOCKER |
|---|---|---|---|---|---|
| T6-G01 | 工单与实施授权 | 已取得 Owner 签署的针对**具体实施 commit** 的真实 Provider 实施授权、生产配置授权与生产上线工单（明确发布窗口与执行人）；WO-03 准备交付已完成 Reviewer 复核与 Owner 验收 | 授权记录链接/提交哈希、Owner 签署记录 | Owner | 是 |
| T6-G02 | 代码复核与测试全绿 | 独立 Reviewer 对最终上线 commit 给出 `PASS`（或 `PASS_WITH_DISCLOSURE` 且所有披露项由 Owner 逐条书面接受）；无未关闭的 F 级/P0/P1 安全阻断问题；Codeception、前端 tsc/vitest/build、T1～T5 必需场景全部通过 | 审核结论记录、固定 commit 上的 CI/测试原始输出与 SHA256 清单 | Reviewer + Owner | 是 |
| T6-G03 | 契约与 IQ 阻断项闭合 | 上游契约版本冻结（或 `product.read` v4 边界内使用书面确认）；与本期范围相关的 `IQ-09`（若用候选包）、`IQ-12` 限流部分、`IQ-10`、`IQ-22`、`IQ-20`（若依赖模糊搜索）已书面闭合；Q10c 前置条件正式生效；CQ-01～CQ-22 中标记 P0 的问题全部关闭 | 冻结契约哈希、`DECISION_REGISTER.md` 与 `INTEGRATION_OPEN_QUESTIONS.md` 更新记录（由授权维护人填写并签署） | Owner + Ds Bit 负责人 + 运维/安全 | 是 |
| T6-G04 | 目标系统与 IQ-13 一致性 | 已书面确认本次上线应用在 IQ-13（新平台 `pd_*`）与当前站点架构中的准确落点；产品数据展示字段与发布规则符合 Owner 签字的映射表 | CQ-21 / WP-A 决策记录 | Owner | 是 |
| T6-G05 | 生产 Keycloak 独立性与安全基线 | 生产 Keycloak 独立实例 + 独立认证 DB（不与 staging 共享实例/密钥/Client）；HTTPS 强制（`SSL Required` 非 `none`）；NTP 同步正常且时钟偏移告警已配置；Realm `dsbit-business-api` 暴力破解防护开启；管理控制台/Admin API 网络访问受控 | 环境拓扑与部署验收报告、安全配置导出（脱敏） | 运维 + 安全（注意兼任情况如实披露，落实补偿审计控制） | 是 |
| T6-G06 | 生产 Client 最小权限与 Scope 实测 | `morrishk-prod`（或批准命名）Client 已注册，仅授予最小必要 scope（原则上公开读取仅需 `product.read` 对应权限），Full Scope Allowed=false；使用生产 Client 在非生产同源配置或生产受控预检中验证能取到含正确 scope 的 Token，且多余/管理性 scope 未被意外授予 | Token 白名单 claim 摘要（不含 token 原文）、Client scope 配置导出 | Ds Bit（IQ-11 责任方）+ 安全 | 是 |
| T6-G07 | 生产凭证保管与轮换预案 | `client_secret` 通过批准的 Secret 介质注入生产（不入 Git/文档/镜像/前端变量）；已完成一次**预发环境** Secret 轮换 Runbook 演练（含无双活窗口时的同步切换步骤），生产轮换周期、责任人与双活窗口按 IQ-11 书面确认；K1 Option A 下禁用 Client 后旧 JWT 最长存活 ≤300s 的残余窗口已由 Owner 书面知悉接受 | 介质 ACL 检查记录（不展示 secret 值）、轮换演练报告、IQ-11 书面规则 | Owner + 安全 + Ds Bit 运维 | 是 |
| T6-G08 | 生产禁止 Mock 回退与缓存隔离实测 | 生产配置白名单校验通过；在预发模拟 `PRODUCT_DATA_PROVIDER` 真实模式下的上游故障，验证返回 503 `50301` 而非任何 Mock 数据；缓存 key 含环境与真实 provider 前缀；确认生产环境 `MOCK_SCENARIO` 不生效或固定 `normal` 且无 `MockProductViewRepository` 装配路径 | 预发故障演练报告、生产配置审查截图（脱敏） | Morrishk 实施负责人 + Reviewer | 是 |
| T6-G09 | 数据撤回 SLA 与缓存策略验证 | 生产配置下的缓存 TTL、撤回传播/主动失效机制满足 CQ-15 批准的 SLA；410/撤回信号能正确清除缓存且不被旧缓存覆盖 | 预发撤回时延实测报告 | Owner + Morrishk 实施负责人 | 是 |
| T6-G10 | 监控、日志与告警上线就绪 | 生产审计日志只写 9 字段白名单并配置轮转/集中收集/保留期；已上线并测试触达以下告警：上游 5xx/超时率突增、403(a) `insufficient_scope`、Token `invalid_client`、单飞锁等待超时率、时钟偏移 >1s/>5s；`request_id` 与 `correlation_id` 可跨系统检索 | 告警演练触发截图（无 secret）、监控面板截图、日志样本 | 运维 + Morrishk/DS Bit 双方值班联系人 | 是 |
| T6-G11 | 回滚与应急预案（严禁回滚到 Mock 数据） | 明确一键回滚步骤与执行人：**回滚方式为回滚到上一应用发布版本，或将产品数据开关切回安全维护/不可用状态（503/明确服务维护公告）——严禁将生产真实流量回退到 `mock` 模式展示合成产品**（若产品页需要降级展示，只能展示明确的无数据/服务暂不可用说明，不得伪造产品）；回滚后缓存清理步骤已写明 | 预发回滚演练计时与结果记录、经 Owner 批准的回滚 Runbook | Owner + 运维 | 是 |

### 8.3 发布步骤与灰度检查设计（后续获批后执行）

1. **发布前冻结核对**：核对部署包 commit 与 Reviewer 验收 commit 完全一致（SHA-256/ Git commit 比对）；核对数据库/缓存命名空间配置。
2. **开关开启顺序（渐进灰度）**：
   - 第一步：仅部署代码，保持 `DSBIT_PRODUCT_READ_ENABLED=false`（安全阻断状态），确认站点原有健康检查正常；
   - 第二步：在预发/生产内部测试入口或极小范围灰度（若架构支持按内部 IP/特定路由开启；若不支持按流量灰度，则在低峰窗口开启并安排观察期）启用真实 Provider，观察 15～30 分钟关键指标；
   - 观察指标门槛（具体阈值由 WP-A/运维确定）：上游请求成功率、P95/P99 延迟、Token 刷新成功率、403(a) 计数（必须为 0）、缓存命中率、Morrishk `/api/v1` 5xx 率。
3. **观察期通过判据**：核心指标稳定、无安全/脱敏告警、Ds Bit RS 侧确认其负载在预期容量内且日志无异常。
4. **证据归档**：发布检查表逐项打勾签署、发布前后 commit 与环境变量键名（不含值中 secret 部分）核对清单、监控趋势截图、Owner 最终发布批准记录。

### 8.4 T6 七要素核对小结（对照工单 WP-05 要求）

1. **测试前置条件（准入依赖）**：WP-E（T4/T5）已通过；生产实施、生产凭证与生产发布工单获 Owner 签署；上游契约与相关 IQ 阻断项闭合；Reviewer 对上线 commit 复核通过。
2. **测试环境和依赖**：预发生产同源配置环境（Gate 演练）与生产环境（受控预检、灰度观察与回滚演练）；生产独立 Keycloak、`morrishk-prod` Client、生产 Secret 介质、监控告警与值班渠道。
3. **输入数据与预期结果**：§8.2 `T6-G01～T6-G11` 门禁项逐项核验（预期全部通过），以及预检阶段的可用性读取检查（真实配置读取验证，不向生产库写入测试产品）与预发回滚演练预期（回滚后恢复稳定且不出现 Mock 数据）。
4. **成功判据和失败判据**：`T6-G01～G11` 所有 BLOCKER 项 100% 签署通过为 Go；任何一项 BLOCKER 缺失或演练失败即 No-Go（停止发布）；灰度观察期指标阈值（见 §8.3）全部达标。
5. **测试证据及日志要求**：逐项签署的 T6 门禁检查表（附证据链接/哈希）、固定 commit 与部署包一致性证明、脱敏的配置核对清单、告警触发测试截图、监控面板趋势截图、回滚演练计时记录。
6. **阻断问题和停止条件**：Gate 任一 BLOCKER 未通过即阻断发布；灰度期间出现 secret/Token 泄露、`document_id` 泄露、真实流量展示 Mock 数据、大面积 401/403(a)/5xx 超阈值——立即停止灰度并执行回滚预案。
7. **合成数据与外部配合要求**：预检使用合成/批准验证数据，生产上线后只读真实数据、不造测试产品入生产库；**需要** Ds Bit 负责人（生产 RS 容量确认）、Keycloak/安全/运维（生产 AS 与 Secret 操作）、Morrishk 运维与 Owner 共同签署配合。

---

## 9. 汇总：各阶段所需外部配合与合成数据要求速查

| 阶段 | 是否必须合成业务数据 | 是否需 Ds Bit 责任方配合 | 是否需 Keycloak/运维配合 | 本阶段最小授权门槛 |
|---|---|---|---|---|
| T0 | 是（既有 SYNTH fixture） | 否（证据已在仓库） | 否 | 本工单内只读梳理（已完成） |
| T1 | 是（100% 合成 fixture） | 仅需前期契约书面确认（WP-A） | 否 | 后续实施工单（写测试代码，纯本地 Stub） |
| T2 | 是（本地 Stub 故障脚本） | 否（本地 Stub 模拟） | 否（本地 Stub 模拟 Token 端点） | 后续实施工单（纯本地 loopback 测试） |
| T3 | 是（不涉业务数据，仅用测试 Client） | **是**（Client 注册/轮换、IQ-11 责任方；T3-10 需 Ds Bit RS 参与） | **是**（Keycloak 环境可用性、凭证注入、网络白名单） | 非生产环境连接授权 + 凭据操作专项授权 + IQ-21 三限制 |
| T4 | **必须**（预置双方约定的合成产品集，禁生产数据） | **是**（RS 环境、测试数据、故障注入、RS 审计查询） | **是**（Keycloak Client 维护、网络放行） | `REAL_PROVIDER_IMPLEMENTATION_AUTHORIZED` + 非生产 E2E 联调授权 + 非生产凭证授权 |
| T5 | **必须**（含合成压测数据集） | **是**（RS 负载、故障窗口、密钥轮换窗口） | **是**（AS 停启/密钥轮换、网络策略变更窗口） | 非生产稳定性/安全演练专项授权（明确不影响共享环境的隔离措施） |
| T6 | 预检阶段使用合成/批准验证数据；生产上线后仅做真实读取可用性确认，不造测试产品进生产库 | **是**（生产 RS 容量确认、生产联调配合） | **是**（生产 Keycloak/Secret 操作按授权执行） | 生产实施/配置/发布全套书面授权 + 独立 Reviewer 上线前复核通过 |

**再次强调**：以上 T1～T6 在本工单内**均未执行**。本文件仅提供可审查的测试设计基线，实际执行前必须逐项核对对应阶段的前置授权与停止条件。
