# P8 执行报告 — Morrishk → Ds Bit `product.read v4` 本地最终集成验收（REV2 修正）

| 项 | 内容 |
|---|---|
| 工单 | `WO-MORRISHK-DSBIT-PRODUCT-READ-P8-LOCAL-INTEGRATION-FINAL-ACCEPTANCE-01` |
| 授权状态 | `OWNER_ACCEPTED_SCOPE`（继承限制内一次性执行） |
| 执行日期 | 2027-01-02（Asia/Shanghai） |
| 执行结论（REV2） | **`BLOCKED`**（独立技术复核裁定：Issuer 基线不一致；Owner 验收 `PENDING`） |
| 修订记录 | REV1：初次执行并建议 `PASS_WITH_DISCLOSURE`；**REV2（2027-01-02，Owner 独立复核后）**：撤回 PASS 建议，更正为 `BLOCKED / OWNER_ACCEPTANCE_PENDING`；修正 Issuer 基线错误、重分类 live 证据为未批准 Realm 配置验证；保留原始测试结果；详见 `P8_ISSUER_BASELINE_CONFLICT_ANALYSIS.md` |
| 验收对象 | 仅 `GET /api/v1/product/read/{document_id}`（Morrishk BFF）→ `GET /product/read/{document_id}`（Ds Bit API） |
| 证据目录 | `E:\workspace\.scratch\dsbit-product-read-p8-local-integration-final-acceptance-01\` |

## 0. 阻断项（REV2 首要结论）

- **Owner 冻结本地 Issuer 基线**：`http://127.0.0.1:8081/realms/dsbit-business-api`
- **P8 实时 OIDC Discovery 实际 issuer**：`http://127.0.0.1:8081/realms/dsbit-business-api-local`
- **比对结果：FAIL（逐字符不一致）**；`dsbit-business-api-local` 不属于获准备用 Realm。
- **获准 Issuer Discovery 只读探测**：HTTP 404 `{"error":"Realm does not exist"}`（`P8_APPROVED_ISSUER_PROBE.txt`）；获准 Issuer 的 JWKS 一致性 **`NOT_VERIFIED`**。
- 因此：
  - Discovery HTTP 200 可确认；Discovery Issuer 与 Owner 基线匹配 **FAIL**。
  - 12 项 live HTTP 结果保留原始事实，但重新定性为**未批准 Realm 配置下的验证**，**不得作为批准基线的集成通过证据**。
  - BFF 成功 200 或 Ds Bit 接受 Token 不能替代 Issuer 基线检查。
  - 本报告原 REV1 建议的 `PASS_WITH_DISCLOSURE` 已撤回；P8 状态为 **`BLOCKED / OWNER_ACCEPTANCE_PENDING`**。

## 1. 执行摘要

本阶段在继承限制内完成：

1. 汇总 P4～P7 已验收证据与继承披露（见 `P8_DISCLOSURES_AND_INHERITED_ITEMS.md`）；
2. 只读核对运行服务、配置名称与调用链（见 `P8_CONFIG_AND_CALL_CHAIN_REVIEW.md`，REV2 已撤回错误的一致性 PASS）；
3. 复用既有运行中的 Keycloak / Ds Bit API（PID `78144`）/ Morrishk BFF，执行 12 项本地 HTTP 验证：状态层面 12/12 与预期一致，但**全部针对未批准的 `-local` Realm 配置**，不作为批准基线验收证据；
4. 凭据隔离与敏感信息泄漏检查：TRAE 未直接读取、输出或复制 Secret/Token；响应与证据扫描无 Secret/Token 泄漏（见 `P8_CREDENTIAL_ISOLATION_AND_LEAK_CHECK.md`，该结果保留为未批准配置下的运行时观察）；
5. 运行自动化测试与回归：Ds Bit DB-free 套件 **252 passed（exit 0）**；Morrishk BFF 单元测试 **6 tests / 22 assertions OK**（见 `P8_TEST_AND_REGRESSION_RESULTS.md` 与原始日志；测试本身有效，但不替代 Issuer 基线检查）；
6. 数据库只读验证：live 请求前后隔离库三表行数与内容 md5 **完全一致**，未写数据库、未改 Schema；
7. 按 Owner 独立复核意见追加 `P8_ISSUER_BASELINE_CONFLICT_ANALYSIS.md`，说明错误 Realm 来源、误记 P4 基线原因，并修正证据包。

## 2. 验收结论总览（REV2）

| 验收维度 | 结论 | 依据 |
|---|---|---|
| Keycloak Discovery HTTP 可达 | **PASS** | 实时 200 |
| Discovery Issuer 与 Owner 基线匹配 | **FAIL（阻断）** | 实际 `-local` vs 基线 `dsbit-business-api` |
| 获准 Issuer 的 JWKS 一致性 | **`NOT_VERIFIED`** | 获准 Realm Discovery 404 |
| 认证（401 缺失凭据/无效 Token） | 原始 live 符合预期，但**非批准配置**；DB-free 自动化 PASS | 用例 1/2 仅作未批准配置证据；AC-1/2/9～12 自动化有效 |
| 授权（403(a) scope 不足） | 自动化 PASS / 实时 **`NOT_EXECUTED`** | 需低 scope Token（涉 Secret/Keycloak，禁止）；AC-3 自动化覆盖 |
| 成功读取（confirmed/pending/null version） | 原始 live 5 文档 200，但**非批准配置** | 不作为批准基线验收证据 |
| 不存在文档 403(b) | 原始 live 403 符合预期，但**非批准配置**；DB-free 覆盖 | 不作为批准基线验收证据 |
| 冲突/重复记录错误映射 | 原始 live 502 JSON（上游空 500），**非批准配置**；空 500 非 v4 契约响应 | 维持 P5 Option A / P6 方案 D / P7 D1、D6 |
| 请求校验/方法限制（400/405） | 原始 live 符合预期，但**非批准配置**；PHP 单测有效 | — |
| 配置与调用链 | **BLOCKED**（Issuer 基线 FAIL；BFF/Ds Bit 代码与运行链可工作但指向未批准 Realm） | `P8_CONFIG_AND_CALL_CHAIN_REVIEW.md` REV2 |
| 凭据隔离与不泄漏 | 未批准配置下运行时观察无泄漏；TRAE 未直接读 Secret/Token（BFF 运行时读取已披露） | 不作为批准基线验收证据 |
| 自动化测试与回归 | **PASS（有效）** | Ds Bit 252 passed；Morrishk BFF 6 tests / 22 assertions OK |
| 数据库/服务/契约/Schema 边界 | **PASS** | 隔离库前后一致；PID `28728`/`78144`/`101644` 未停止/重启；未改代码/契约/Schema；未做业务仓库 Git 写 |
| 真实业务/生产数据与真实停服 | **`NOT_EXECUTED / NOT_VERIFIED`** | 继承限制禁止 |
| **整体** | **`BLOCKED / OWNER_ACCEPTANCE_PENDING`** | 阻断原因：Issuer 基线不一致 |

## 3. 关键 live 验证结果（原始事实，针对未批准 `-local` 配置）

- Keycloak OIDC discovery（`/realms/dsbit-business-api-local/.well-known/openid-configuration`）：200，issuer `http://127.0.0.1:8081/realms/dsbit-business-api-local`（**与 Owner 基线不一致**），token/jwks 端点属于该未批准 Realm。
- Ds Bit API 直连（无凭据）：401 `MISSING_CREDENTIALS`，`WWW-Authenticate: Bearer realm="dsbit-business-api"`（challenge realm 为契约固定值，不代表 Keycloak Realm 批准）。
- Ds Bit API 直连（无效 Bearer）：401 `INVALID_TOKEN`，挑战头含 `error="invalid_token"` 与固定描述；未回显无效 Token。
- BFF 全链路（复用现有 BFF 进程）：`confirmed-001`、`confirmed-002`、`confirmed-nullver-001`、`pending-brand-001`、`pending-both-001` 均 200，8 字段精确，无内部字段。
- BFF 不存在文档：403 `FORBIDDEN`（无 `WWW-Authenticate`）；冲突文档：502 `BFF_UPSTREAM_INTERNAL_ERROR`；非法/空 ID：400 `INVALID_REQUEST`；POST：405 `METHOD_NOT_ALLOWED`。
- 数据库前后快照：`product_identities` 3 行（md5 `033258e996118487d707720fc870922d`）、`product_documents` 4 行（md5 `48c8bfdb3a4ba0b043dcbbd7669b3a84`）、`pending_product_records` 4 行（md5 `d1d9015ad5652826a8c6dbbac02fbd1d`），前后 `IDENTICAL=True`。
- 获准 Issuer 只读探测：`GET /realms/dsbit-business-api/.well-known/openid-configuration` → 404 `{"error":"Realm does not exist"}`（仅探测 Owner 指定 Issuer，未枚举其他 Realm）。

## 4. 边界遵守

- 仅验证 `GET /api/v1/product/read/{document_id}` 与 `GET /product/read/{document_id}`；未扩展搜索/列表/分页。
- 未直接读取、输出或复制任何 Secret/Token；未创建或修改 Keycloak Client/Realm/Mapper/Role/用户；未调用 Keycloak 管理接口。
- 未写数据库、未修改 Schema/索引/约束；仅以只读角色查询隔离库 `icpdf_wp02_test`；未运行会 reset/seed 的 DB 写入测试。
- 未停止或重启 Keycloak（PID `28728`）、Ds Bit API（PID `78144`）、Morrishk BFF（PID `101644`）；未启动临时 API 实例或临时服务。
- 未访问生产数据或 xgPmSys；未部署、未创建 PR 或合并；未修改冻结 v4 契约及 P5～P7 已接受决定。
- 未修改 Ds Bit/Morrishk 业务代码；未清理 WP04 合成夹具；未执行业务仓库 Git commit/push；审核仓按证据修正追加提交至原 P8 审核分支。
- REV2 修正期间仅对 Owner 指定 Issuer Discovery 执行一次只读 GET；未创建/切换/枚举 Realm。

## 5. 披露与未执行项（详见 `P8_DISCLOSURES_AND_INHERITED_ITEMS.md`）

0. **阻断项**：Issuer 基线不一致（见第 0 节）；获准 Realm 当前不存在（404）；不得以 live 成功替代基线检查，不得自行创建/切换/枚举 Realm。
1. 调用现有 BFF 进行 live 验证时，由 BFF 进程按其既有设计在内存读取其配置的凭据文件换取 Token；TRAE 未直接读取、输出或复制 Secret 文件，未捕获或输出 Token。若 Owner 将“不读取 Secret”解释为禁止 BFF 运行时读取，则 live 成功路径验证无法进行；特此披露。
2. live GET 请求按既有实现可能追加 Ds Bit 审计 JSONL 与 Keycloak 登录事件（非数据库写入）；数据库前后快照完全一致。
3. 实时 403(a) scope 不足未执行（需铸造低 scope Token，涉及 Secret/Keycloak 变更，均禁止）；由 DB-free AC-3 覆盖，自动化不能冒充实时覆盖。
4. 真实 Ds Bit 停服/中断测试未执行（禁止停止/重启 PID `78144`）；仅 P4 本地故障注入覆盖 BFF 映射。
5. 冲突文档上游仍为空 500（非 v4 契约响应），BFF 映射为 502 JSON；底层冲突未修复，维持 P5/P6/P7 决定。
6. 真实业务/生产数据未访问，仅隔离测试库合成夹具；真实数据重复情况 `NOT_VERIFIED`。
7. `client_secret_basic` 独占性仍 `NOT_VERIFIED`（P4 观察：Keycloak 亦接受 `client_secret_post`），P8 未重新探测。
8. Keycloak Client 级配置未独立查询（需管理凭据/Secret）；且当前获准 Realm 不存在，无法在批准基线验证 Client。
9. Ds Bit 直连 401 响应未带 `Cache-Control`；v4 契约无缓存头条款，BFF 全部响应统一 `no-store`，仅作观察记录。
10. Morrishk 全局 `site/error` 旧 MySQL 依赖、Morrishk 未提交业务代码、v4 契约文件内残留旧 `DRAFT` 表述等继承披露保持，未处理。
11. `SHA256SUMS.txt` 由执行方逐项校验；Owner/独立复核方尚未独立重算全部哈希。
12. 历史 packet `20270102_WO-DSBIT-PRODUCT-READ-JWT-CLAIMS-REVIEW-01`（commit `9035f75`）称 `-local` 为“Owner 已接受的 B-5 偏差”，与本次 Owner 裁定冲突；已如实列入 `P8_ISSUER_BASELINE_CONFLICT_ANALYSIS.md` 供 Owner 核对，不用于主张 `-local` 有效。

## 6. 交付物清单（本目录）

| 文件 | 说明 |
|---|---|
| `P8_EXECUTION_REPORT.md` | 本报告（REV2） |
| `P8_ISSUER_BASELINE_CONFLICT_ANALYSIS.md` | 阻断项说明、错误 Realm 来源、误记原因、影响重分类（REV2 新增） |
| `P8_INTEGRATION_ACCEPTANCE_MATRIX.md` | 验收矩阵（REV2：live 重分类为未批准配置验证） |
| `P8_CONFIG_AND_CALL_CHAIN_REVIEW.md` | 配置与调用链核对（REV2：撤回错误 PASS） |
| `P8_CREDENTIAL_ISOLATION_AND_LEAK_CHECK.md` | 凭据隔离与泄漏检查（运行时观察） |
| `P8_TEST_AND_REGRESSION_RESULTS.md` | 自动化测试与回归结果 |
| `P8_DISCLOSURES_AND_INHERITED_ITEMS.md` | 披露、继承项与未执行事项（REV2） |
| `P8_LIVE_HTTP_RESULTS_REDACTED.json` | live HTTP 原始脱敏结果（12 用例；未批准配置） |
| `P8_APPROVED_ISSUER_PROBE.txt` | Owner 批准 Issuer Discovery 只读探测（404）（REV2 新增） |
| `P8_DB_STATE_BEFORE.txt` / `P8_DB_STATE_AFTER.txt` | 隔离库只读状态前后快照 |
| `P8_PYTEST_DB_FREE_RAW.log` | Ds Bit DB-free 测试原始日志 |
| `P8_PHP_UNIT_RAW.log` | Morrishk BFF PHP 单元测试原始日志 |
| `P8_PROCESS_AND_GIT_STATE.txt` | 服务进程/端口与两仓库工作树状态快照 |
| `SHA256SUMS.txt` | 上述文件 SHA-256 清单（不含自身） |
