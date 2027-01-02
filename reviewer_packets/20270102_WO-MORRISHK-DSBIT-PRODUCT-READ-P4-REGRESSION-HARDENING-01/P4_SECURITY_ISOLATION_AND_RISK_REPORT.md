# P4 SECURITY ISOLATION AND RISK REPORT

## 1. 已保持的安全边界

- BFF 仅允许 `MORRISHK_DSBIT_SCOPE=product.read`；扩展 Scope 被拒绝（503 `BFF_SCOPE_NOT_ALLOWED`）。
- 上游地址强制 loopback（`127.0.0.1` / `localhost` / `::1`）；非 loopback 被拒绝（503 `BFF_NON_LOCAL_UPSTREAM`）。
- Secret 仅从既有受 ACL 保护文件 `C:\SecureStore\keycloak\morrishk-product-read-local.secret` 内存读取；缺失/不可读返回 503，不尝试其他凭据。
- Access Token 仅在 BFF 进程内存中使用，不输出、不落盘；证据包已扫描确认不含 Secret 内容。
- 无旧站 MySQL 回退；未配置 MySQL 环境下 BFF 正常/错误路径均成功。
- 数据库仅通过 Ds Bit API 访问隔离测试库 `icpdf_wp02_test` 只读角色；未执行写入、Schema 修改或迁移。
- 未修改 Keycloak Client/Scope/Mapper/Realm/Role/用户；未修改 Ds Bit 业务代码；未执行生产操作、Morrishk Git commit/push、PR/Merge 或 xgPmSys 同步。

## 2. 已确认的 Token / API 边界

- 既有 Token 基线：`iss=http://127.0.0.1:8081/realms/dsbit-business-api-local`、`aud=dsbit-business-api`、`scope="product.read"`、`azp=morrishk-product-read-local`、RS256 签名。
- Ds Bit 审计日志确认 `caller_client_id=morrishk-product-read-local`、`client_ip=127.0.0.1`。
- Ds Bit API 不校验 `azp` 白名单（前序结论保持）；访问控制依赖 Keycloak Scope/Audience 分配治理。

## 3. 风险与披露

1. `client_secret_basic` 独占性未成立：Keycloak 同时接受 `client_secret_post`（HTTP 200）；BFF 自身使用 Basic。保持 `NOT_VERIFIED`，未修改 Keycloak。
2. Ds Bit 冲突文档返回合同外空 500（根因见 `P4_ERROR_HANDLING_ASSESSMENT.md`）；BFF 已映射为 502 JSON，但 Ds Bit 上游契约未修复。
3. 未做真实 Ds Bit 停服中断测试；超时/连接断开/无效响应通过本地故障注入测试覆盖。
4. Morrishk 全局 `site/error`/`SnSiiController` 仍依赖旧 MySQL，非本 BFF 路由的其他页面/未匹配路由存在风险，未授权全局修改。
5. 不存在文档返回 403 `FORBIDDEN`，未验证 404 语义；保持为观察项。
6. Morrishk 代码变更仍在工作区未提交（Git commit/push 未授权）。
