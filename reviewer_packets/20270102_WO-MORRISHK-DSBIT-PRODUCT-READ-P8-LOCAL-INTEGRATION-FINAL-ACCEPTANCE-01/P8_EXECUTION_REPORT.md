# P8 执行报告 — Morrishk → Ds Bit `product.read v4` 本地最终集成验收

| 项 | 内容 |
|---|---|
| 工单 | `WO-MORRISHK-DSBIT-PRODUCT-READ-P8-LOCAL-INTEGRATION-FINAL-ACCEPTANCE-01` |
| 授权状态 | `OWNER_ACCEPTED_SCOPE`（Owner 确认 P8 范围，授权在继承限制内一次性执行） |
| 执行日期 | 2027-01-02（Asia/Shanghai） |
| 执行结论（待 Owner 验收） | **`PASS_WITH_DISCLOSURE`** |
| 验收对象 | 仅 `GET /api/v1/product/read/{document_id}`（Morrishk BFF）→ `GET /product/read/{document_id}`（Ds Bit API） |
| 证据目录 | `E:\workspace\.scratch\dsbit-product-read-p8-local-integration-final-acceptance-01\` |

## 1. 执行摘要

本阶段在继承限制内完成：

1. 汇总 P4～P7 已验收证据与继承披露（见 `P8_DISCLOSURES_AND_INHERITED_ITEMS.md`）；
2. 只读核对运行服务、配置名称与调用链（见 `P8_CONFIG_AND_CALL_CHAIN_REVIEW.md`）；
3. 复用既有运行中的 Keycloak / Ds Bit API（PID `78144`）/ Morrishk BFF，执行 12 项本地 HTTP 验证：**12/12 符合预期**（见 `P8_INTEGRATION_ACCEPTANCE_MATRIX.md` 与 `P8_LIVE_HTTP_RESULTS_REDACTED.json`）；
4. 凭据隔离与敏感信息泄漏检查：TRAE 未直接读取、输出或复制 Secret/Token；响应与证据扫描无 Secret/Token 泄漏（见 `P8_CREDENTIAL_ISOLATION_AND_LEAK_CHECK.md`）；
5. 运行自动化测试与回归：Ds Bit DB-free 套件 **252 passed（exit 0）**；Morrishk BFF 单元测试 **6 tests / 22 assertions OK**（见 `P8_TEST_AND_REGRESSION_RESULTS.md` 与原始日志）；
6. 数据库只读验证：live 请求前后隔离库三表行数与内容 md5 **完全一致**，未写数据库、未改 Schema（见 `P8_DB_STATE_BEFORE.txt` / `P8_DB_STATE_AFTER.txt`）；
7. 整理验收矩阵、配置调用链、凭据隔离、测试结果、披露与证据包。

## 2. 验收结论总览

| 验收维度 | 结果 | 依据 |
|---|---|---|
| 认证（401 缺失凭据 / 无效 Token） | **PASS** | Ds Bit 直连 live：`MISSING_CREDENTIALS` / `INVALID_TOKEN` + 合规 `WWW-Authenticate`；DB-free AC-1/AC-2/AC-9～AC-12 |
| 授权（403(a) scope 不足） | **PASS（自动化）/ 实时 `NOT_EXECUTED`** | DB-free AC-3 覆盖；实时需铸造低 scope Token（需 Secret 或改 Keycloak，均禁止），已披露 |
| 成功读取（confirmed / pending / null version） | **PASS** | BFF live 5 个文档 200，8 字段精确，身份状态/空值正确，`Cache-Control: no-store` |
| 不存在文档 403(b) | **PASS** | BFF live 403 `FORBIDDEN`，无挑战头，错误体三字段；符合 v4 AC-4 |
| 冲突/重复记录错误映射 | **PASS_WITH_DISCLOSURE** | 上游空 500 → BFF 502 `BFF_UPSTREAM_INTERNAL_ERROR` JSON；空 500 非 v4 契约响应，维持 P5 Option A / P6 方案 D |
| 请求校验/方法限制（400/405） | **PASS** | BFF live 非法 ID、空 ID → 400；POST → 405；均为 JSON + `correlation_id` |
| 配置与调用链 | **PASS** | Keycloak OIDC discovery、BFF 配置名/代码、Ds Bit 配置/JWT 校验/审计最小字段核对一致 |
| 凭据隔离与不泄漏 | **PASS_WITH_DISCLOSURE** | 无 Secret/Token 输出或落盘；BFF 运行时按设计在内存读取自有凭据（已披露）；响应扫描 0 泄漏 |
| 自动化测试与回归 | **PASS** | Ds Bit DB-free 252 passed；Morrishk BFF 6 tests / 22 assertions OK |
| 数据库/服务/契约/Schema 边界 | **PASS** | 隔离库前后状态一致；PID `28728`/`78144`/`101644` 未停止/重启；未改代码/契约/Schema；未做业务仓库 Git 写 |
| 真实业务/生产数据与真实停服 | **NOT_EXECUTED / NOT_VERIFIED** | 继承限制禁止访问生产数据、停止/重启服务；仅使用隔离测试库合成数据 |

## 3. 关键 live 验证结果（摘要）

- Keycloak OIDC discovery（`/realms/dsbit-business-api-local/.well-known/openid-configuration`）：200，issuer `http://127.0.0.1:8081/realms/dsbit-business-api-local`，token/jwks 端点与基线一致。
- Ds Bit API 直连（无凭据）：401 `MISSING_CREDENTIALS`，`WWW-Authenticate: Bearer realm="dsbit-business-api"`。
- Ds Bit API 直连（无效 Bearer）：401 `INVALID_TOKEN`，挑战头含 `error="invalid_token"` 与固定描述；未回显无效 Token。
- BFF 全链路（复用现有 BFF 进程）：`confirmed-001`、`confirmed-002`、`confirmed-nullver-001`、`pending-brand-001`、`pending-both-001` 均 200，字段严格为 `brand, document_id, document_version, identity_status, mpn, normalizer_version, pbk1, uid` 8 项，无内部字段。
- BFF 不存在文档：403 `FORBIDDEN`（无 `WWW-Authenticate`），错误体 `{error:{code,message,correlation_id}}`。
- BFF 冲突文档：502 `BFF_UPSTREAM_INTERNAL_ERROR`（JSON，`Cache-Control: no-store`），为上游空 500 的安全映射。
- BFF 非法 ID / 空 ID：400 `INVALID_REQUEST`；POST：405 `METHOD_NOT_ALLOWED`。
- 数据库前后快照：`product_identities` 3 行（md5 `033258e996118487d707720fc870922d`）、`product_documents` 4 行（md5 `48c8bfdb3a4ba0b043dcbbd7669b3a84`）、`pending_product_records` 4 行（md5 `d1d9015ad5652826a8c6dbbac02fbd1d`），前后 `IDENTICAL=True`。

## 4. 边界遵守

- 仅验证 `GET /api/v1/product/read/{document_id}` 与 `GET /product/read/{document_id}`；未扩展搜索/列表/分页。
- 未直接读取、输出或复制任何 Secret/Token；未创建或修改 Keycloak Client/Realm/Mapper/Role/用户；未调用 Keycloak 管理接口。
- 未写数据库、未修改 Schema/索引/约束；仅以只读角色查询隔离库 `icpdf_wp02_test`；未运行会 reset/seed 的 DB 写入测试。
- 未停止或重启 Keycloak（PID `28728`）、Ds Bit API（PID `78144`）、Morrishk BFF（PID `101644`）；未启动临时 API 实例或临时服务。
- 未访问生产数据或 xgPmSys；未部署、未创建 PR 或合并；未修改冻结 v4 契约及 P5～P7 已接受决定。
- 未修改 Ds Bit/Morrishk 业务代码；未清理 WP04 合成夹具；未执行业务仓库 Git commit/push；审核仓按“反馈文档 >3 份自动送审”规则推送本证据包。
- 未修改 `product.read v4` 契约；未改变 P5 U-1 Option A、P6 方案 D、P7 D1/D6 决定。

## 5. 披露与未执行项（详见 `P8_DISCLOSURES_AND_INHERITED_ITEMS.md`）

1. 调用现有 BFF 进行 live 验证时，由 BFF 进程按其既有设计在内存读取其配置的凭据文件换取 Token；TRAE 未直接读取、输出或复制 Secret 文件，未捕获或输出 Token。若 Owner 将“不读取 Secret”解释为禁止 BFF 运行时读取，则 live 成功路径验证无法进行；特此披露。
2. live GET 请求按既有实现可能追加 Ds Bit 审计 JSONL 与 Keycloak 登录事件（非数据库写入）；数据库前后快照完全一致。
3. 实时 403(a) scope 不足未执行（需铸造低 scope Token，涉及 Secret/Keycloak 变更，均禁止）；由 DB-free AC-3 覆盖。
4. 真实 Ds Bit 停服/中断测试未执行（禁止停止/重启 PID `78144`）；仅 P4 本地故障注入覆盖 BFF 映射。
5. 冲突文档上游仍为空 500（非 v4 契约响应），BFF 映射为 502 JSON；底层冲突未修复，维持 P5/P6/P7 决定。
6. 真实业务/生产数据未访问，仅隔离测试库合成夹具；真实数据重复情况 `NOT_VERIFIED`。
7. `client_secret_basic` 独占性仍 `NOT_VERIFIED`（P4 观察：Keycloak 亦接受 `client_secret_post`），P8 未重新探测。
8. Keycloak Client 级配置未独立查询（需管理凭据/Secret）；通过 OIDC discovery 与 BFF 成功获取 Token 间接验证。
9. Ds Bit 直连 401 响应未带 `Cache-Control`；v4 契约无缓存头条款，BFF 全部响应统一 `no-store`，仅作观察记录。
10. Morrishk 全局 `site/error` 旧 MySQL 依赖、Morrishk 未提交业务代码、v4 契约文件内残留旧 `DRAFT` 表述等继承披露保持，未处理。
11. `SHA256SUMS.txt` 由执行方逐项校验；Owner 尚未独立重算全部哈希。

## 6. 交付物清单（本目录）

| 文件 | 说明 |
|---|---|
| `P8_EXECUTION_REPORT.md` | 本报告 |
| `P8_INTEGRATION_ACCEPTANCE_MATRIX.md` | 认证/授权/成功读取/错误映射验收矩阵 |
| `P8_CONFIG_AND_CALL_CHAIN_REVIEW.md` | Keycloak / Ds Bit API / Morrishk BFF 配置与调用链核对 |
| `P8_CREDENTIAL_ISOLATION_AND_LEAK_CHECK.md` | 凭据隔离与敏感信息泄漏检查 |
| `P8_TEST_AND_REGRESSION_RESULTS.md` | 自动化测试与回归结果 |
| `P8_DISCLOSURES_AND_INHERITED_ITEMS.md` | 继承披露、未执行项与限制 |
| `P8_LIVE_HTTP_RESULTS_REDACTED.json` | live HTTP 验证脱敏结果（12 用例） |
| `P8_DB_STATE_BEFORE.txt` / `P8_DB_STATE_AFTER.txt` | 隔离库只读状态前后快照 |
| `P8_PYTEST_DB_FREE_RAW.log` | Ds Bit DB-free 测试原始日志 |
| `P8_PHP_UNIT_RAW.log` | Morrishk BFF PHP 单元测试原始日志 |
| `P8_PROCESS_AND_GIT_STATE.txt` | 服务进程/端口与两仓库工作树状态快照 |
| `SHA256SUMS.txt` | 上述文件 SHA-256 清单（不含自身） |
