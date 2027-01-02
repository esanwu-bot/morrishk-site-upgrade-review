# P4 EXECUTION REPORT

- 工单：`WO-MORRISHK-DSBIT-PRODUCT-READ-P4-REGRESSION-HARDENING-01` REV1
- 授权状态：`OWNER_AUTHORIZED`
- 执行状态：已完成
- 总体结果：**`PASS_WITH_DISCLOSURE`**

## 1. 执行摘要

本阶段在 P3 基线上完成：

1. 完整真实端到端回归（Keycloak + Ds Bit API + 隔离 PostgreSQL + Morrishk BFF）；
2. BFF 异常处理局部修复、错误码区分及严格 JSON 顶层对象校验（`json_decode` + `is_object`）；
3. 本地故障注入测试（临时 fake upstream，仅用于错误路径验证，不计入真实 E2E）；
4. Ds Bit 冲突文档 500 根因分析；
5. Morrishk 全局 `site/error` 旧 MySQL 依赖风险评估；
6. HTTP Basic 独占性受控负向探测；
7. 证据整理、代码差异、脱敏记录与 SHA256 清单。

## 2. 回归结果

- Morrishk BFF 单元测试：**6/6 通过，22 assertions**（`P4_UNIT_TEST_LOG.txt`）；
- 真实 E2E：**8/8 用例符合预期**（`P4_E2E_RESULTS_REDACTED.json`）：
  - 正常文档 2 个：200，v4 字段正确；
  - `document_version=null` 文档：200，版本为 `null`；
  - 不存在文档：403 `FORBIDDEN`（保留为观察项，不记为 404）；
  - 冲突文档：上游空 body 500 现由 BFF 安全映射为 `502 BFF_UPSTREAM_INTERNAL_ERROR`（JSON）；
  - 非法 ID / 空 ID：400 `INVALID_REQUEST`；
  - POST：405 `METHOD_NOT_ALLOWED`。
- 本地故障注入（15/15 通过，`P4_FAULT_INJECTION_RESULTS_REDACTED.json`）：
  - 上游空 500 → `502 BFF_UPSTREAM_INTERNAL_ERROR`；
  - 上游无效 JSON → `502 BFF_UPSTREAM_INVALID_RESPONSE`；
  - 上游有效 JSON 503 → 原状态码/错误码透传；
  - 上游连接断开 → `502 BFF_UPSTREAM_UNAVAILABLE`；
  - 上游超时 → `504 BFF_UPSTREAM_TIMEOUT`；
  - Token Endpoint 无效 JSON → `502 BFF_TOKEN_INVALID_RESPONSE`。
  - 注：故障注入使用本地临时 fake upstream，不替代真实 E2E，不作为真实 Ds Bit 停服测试。

## 3. 安全与边界

- Scope 强制 `product.read`；非 loopback 上游被拒绝；Secret 文件缺失/不可读被拒绝；
- Secret 仅从 `C:\SecureStore\keycloak\morrishk-product-read-local.secret` 内存读取，未输出/落盘/重新交付；
- Access Token 仅内存使用，未输出/落盘；证据文件已扫描确认不含 Secret；
- 未修改 Ds Bit 业务代码、Keycloak 配置、数据库 Schema/数据；数据库仅隔离测试库只读访问；
- 未停止或重启既有 Keycloak / Ds Bit API / Morrishk BFF；临时故障注入测试进程已结束；
- 未执行 Morrishk 业务仓库 Git commit/push、PR/Merge、生产操作或 xgPmSys 同步；
- 审核证据分支按授权推送。

## 4. 交付物

见 `SHA256SUMS.txt` 与 `P4_CODE_CHANGES.md`、`P4_ERROR_HANDLING_ASSESSMENT.md`、`P4_REGRESSION_TEST_REPORT.md`、`P4_SECURITY_ISOLATION_AND_RISK_REPORT.md`、`P4_UNRESOLVED_ISSUES.md`、`P4_ENVIRONMENT_BASELINE.md`。
