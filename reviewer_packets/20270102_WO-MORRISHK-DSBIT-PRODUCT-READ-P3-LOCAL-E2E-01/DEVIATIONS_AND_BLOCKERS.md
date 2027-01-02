# P3 DEVIATIONS AND BLOCKERS

## 1. 总体结果

- 工单：`WO-MORRISHK-DSBIT-PRODUCT-READ-P3-LOCAL-E2E-01`
- 总体状态：**`PASS_WITH_DISCLOSURE`**
- 阻断项：无

## 2. 已验证

- `GET /api/v1/product/read/{document_id}` → Keycloak Client Credentials → Ds Bit `GET /product/read/{document_id}` 真实链路成功；
- 3 个测试文档成功读取，字段符合 product.read v4；
- `document_version=null` 场景符合合同；
- 不存在文档 403、冲突文档 500 空 body、非法 ID 400、POST 405 均正确处理；
- BFF 未回退旧站 MySQL，未伪造产品数据；
- Ds Bit 审计日志确认调用方为 `morrishk-product-read-local`；
- 未修改 Keycloak Client/Scope/Mapper/Realm；未输出或落盘 Secret/Token；未执行 Git 写入或 xgPmSys 同步。

## 3. 披露与限制

1. **HTTP Basic 独占性**：未执行 `client_secret_post` 负向测试，`client_secret_basic` 独占性保持 `NOT_VERIFIED`。
2. **冲突文档 500**：`doc-wp04-conflict-001` 返回 Ds Bit 合同外空 body 500（内部错误边界）；BFF 原样透传，不泄露数据。
3. **上游中断未实测**：未停止 Ds Bit API 进行真实上游中断测试；Token Endpoint 不可达错误路径已由单元测试覆盖（502 `BFF_TOKEN_ERROR`）。
4. **既有全局错误处理**：Morrishk 既有 `site/error`/`SnSiiController` 在非本路由的未匹配请求或未捕获异常时可能尝试访问 MySQL；本工单路由自身错误均已安全处理，未修改全局错误处理。
5. **未提交代码**：Morrishk 代码修改保留在工作区（未授权 Git commit/push）；Ds Bit 工作区保持原有未提交/未跟踪文件不变。
6. **服务保持运行**：Keycloak PID `28728`、Ds Bit API PID `78144`、Morrishk BFF PID `101644`。
7. **Token 基线**：Token Claims 详细验证沿用前序已验收的 `WO-KEYCLOAK-MORRISHK-AUDIENCE-MAPPER-FIX-01`；本工单未输出或持久化 Token。
