# P4 ENVIRONMENT BASELINE

## 1. 既有运行服务（P4 未停止/重启）

| 服务 | 地址 | PID | 说明 |
| --- | --- | --- | --- |
| Keycloak 26.8.4 | `127.0.0.1:8081` | `28728` | 复用，未重启 |
| Ds Bit Business API | `127.0.0.1:8000` | `78144` | 复用，未重启 |
| Morrishk Yii2 BFF | `127.0.0.1:8082` | `101644` | PHP 7.4.3，复用，未重启 |

## 2. 配置名称（不含 Secret 值）

- `MORRISHK_DSBIT_API_BASE_URL=http://127.0.0.1:8000`
- `MORRISHK_DSBIT_TOKEN_ENDPOINT=http://127.0.0.1:8081/realms/dsbit-business-api-local/protocol/openid-connect/token`
- `MORRISHK_DSBIT_CLIENT_ID=morrishk-product-read-local`
- `MORRISHK_DSBIT_CLIENT_SECRET_FILE=C:\SecureStore\keycloak\morrishk-product-read-local.secret`
- `MORRISHK_DSBIT_SCOPE=product.read`
- Ds Bit：`ICPDF_PRODUCT_READ_ISSUER`、`ICPDF_PRODUCT_READ_DATABASE_URL`、`ICPDF_PRODUCT_READ_AUDIT_LOG`、`ICPDF_PRODUCT_READ_HOST`、`ICPDF_PRODUCT_READ_PORT`

## 3. 数据库

- 隔离测试库 `icpdf_wp02_test`，本地 PostgreSQL `127.0.0.1:5432`，只读角色 `icpdf_wp02_test_role`。
- 本阶段未执行写入、Schema 修改或迁移。

## 4. 工作区

- Morrishk 工作区：`config/params.php` 修改，新增 `controllers/ApiV1ProductController.php`、`tests/unit/ProductReadBffTest.php`；原有 4 个未跟踪文档保留。
- Ds Bit 工作区保持原有未提交测试修改及未跟踪文件不变。
- 临时故障注入测试使用的 fake upstream 与临时 PHP 测试实例已结束；未触碰上述既有运行服务。

## 5. 合同与权限基线

- `product.read` v4；接口 `GET /product/read/{document_id}`；BFF 路由 `GET /api/v1/product/read/{document_id}`；
- Realm `dsbit-business-api-local`；Issuer `http://127.0.0.1:8081/realms/dsbit-business-api-local`；
- Audience `dsbit-business-api`；Scope `product.read`；Client `morrishk-product-read-local`。
