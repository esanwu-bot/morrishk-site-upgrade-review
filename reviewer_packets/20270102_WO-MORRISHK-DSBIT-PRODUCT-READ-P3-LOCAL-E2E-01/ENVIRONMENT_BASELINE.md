# P3 ENVIRONMENT BASELINE

## 1. 运行时服务

- Keycloak 26.8.4：`127.0.0.1:8081`，PID `28728`（既有实例，未重启）
- Ds Bit Business API：`127.0.0.1:8000`，PID `78144`
  - 入口：`python -m icpdf.api.server`
  - 工作目录：`E:\workspace\icpdf-extractor`
  - `PYTHONPATH=E:\workspace\icpdf-extractor\src`
  - 非敏感运行配置名称：`ICPDF_PRODUCT_READ_ISSUER`、`ICPDF_PRODUCT_READ_DATABASE_URL`、`ICPDF_PRODUCT_READ_AUDIT_LOG`、`ICPDF_PRODUCT_READ_HOST`、`ICPDF_PRODUCT_READ_PORT`
  - 审计日志：`E:\workspace\.scratch\product-read-p3-evidence\dsbit_audit.jsonl`
- Morrishk Yii2 BFF：`127.0.0.1:8082`，PID `101644`
  - PHP：`D:\phpstudy_pro\Extensions\php\php7.4.3nts\php.exe`（PHP 7.4.3）
  - 工作目录：`E:\workspace\独立站\morrishk-site`
  - 路由：`GET /api/v1/product/read/{document_id}`（无 `.html` 后缀）

## 2. 配置项名称（不含 Secret 值）

- `MORRISHK_DSBIT_API_BASE_URL=http://127.0.0.1:8000`
- `MORRISHK_DSBIT_TOKEN_ENDPOINT=http://127.0.0.1:8081/realms/dsbit-business-api-local/protocol/openid-connect/token`
- `MORRISHK_DSBIT_CLIENT_ID=morrishk-product-read-local`
- `MORRISHK_DSBIT_CLIENT_SECRET_FILE=C:\SecureStore\keycloak\morrishk-product-read-local.secret`
- `MORRISHK_DSBIT_SCOPE=product.read`

Secret 文件内容仅在 BFF 进程内存中读取用于 Client Credentials HTTP Basic；未输出、未写入日志或证据、未重新交付。

## 3. 数据库

- 隔离测试数据库：`icpdf_wp02_test`（本地 PostgreSQL，`127.0.0.1:5432`）
- 只读测试角色：`icpdf_wp02_test_role`
- Ds Bit API 通过既有 PostgreSQL repository 读取；本工单未执行数据库结构变更、写入或直接 SQL 写入。
- 可用测试文档（只读确认）：
  - `doc-wp04-confirmed-001`
  - `doc-wp04-confirmed-002`
  - `doc-wp04-confirmed-nullver-001`
  - `doc-wp04-conflict-001`

## 4. 合同与权限基线

- 合同：`product.read` v4
- 唯一业务读取接口：`GET /product/read/{document_id}`
- Issuer：`http://127.0.0.1:8081/realms/dsbit-business-api-local`
- Audience：`dsbit-business-api`
- Scope：`product.read`
- Grant：Client Credentials；认证：HTTP Basic（`client_secret_basic` 路径）
- `client_secret_basic` 独占性保持 `NOT_VERIFIED`
