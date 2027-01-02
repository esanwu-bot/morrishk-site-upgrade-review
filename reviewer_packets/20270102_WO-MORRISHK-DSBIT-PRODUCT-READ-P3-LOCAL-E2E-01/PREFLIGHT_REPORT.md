# P3 PREFLIGHT REPORT

- 工单：`WO-MORRISHK-DSBIT-PRODUCT-READ-P3-LOCAL-E2E-01`
- 授权状态：`OWNER_AUTHORIZED`
- 执行日期：`2027-01-02`
- 总体结果：`PASS_WITH_DISCLOSURE`

## 1. 基线

| 项目 | 实际值 |
| --- | --- |
| Ds Bit 仓库 | `E:\workspace\icpdf-extractor`，分支 `feat/product-read-wp04-functional-integration-20261224`，HEAD `96ec641547880910ec3989c3f797d666291e0067` |
| Morrishk 仓库 | `E:\workspace\独立站\morrishk-site`，分支 `phase2/runtime-api-readiness-20261125`，HEAD `ca9a5615fe24c5882eae6e8286b0073e8afe4524` |
| 合同 | `product.read` v4，Commit `7d237049b9772f134e90417574fc825e89ecbc0b`，SHA-256 `ac0750604f3efec51c7f4f8f9b908c3a3ad297f76a4809e0aa2ab9cf08199171` |
| Keycloak | `127.0.0.1:8081`，PID `28728`，Realm `dsbit-business-api-local` |
| Keycloak Issuer | `http://127.0.0.1:8081/realms/dsbit-business-api-local` |
| 业务 Client | `morrishk-product-read-local` |
| 业务 Scope | `product.read` |
| 业务 Audience | `dsbit-business-api` |

## 2. 工作区变更范围

### Morrishk（本工单实现）

- 修改：`config/params.php`（新增 `GET /api/v1/product/read/{document_id}` 无 `.html` 后缀路由及空 ID 路由）
- 新增：`controllers/ApiV1ProductController.php`（BFF 单文档读取代理）
- 新增：`tests/unit/ProductReadBffTest.php`（5 个无网络/本地错误路径单元测试）
- 保留原有 4 个未跟踪文档，未清理、覆盖或提交。

### Ds Bit（未修改）

- 保持既有未提交测试修改及未跟踪文件原状：
  - `tests/integration/test_product_read_request_validation.py`
  - `aq_product_read_review.patch`
  - `reviewer/p0_2_dc_decision_20261125/review_verdicts/iq01_independent_review/`

## 3. 服务与数据库

| 服务 | 地址 | PID | 状态 |
| --- | --- | --- | --- |
| Keycloak | `127.0.0.1:8081` | `28728` | 复用既有运行实例，未重启 |
| Ds Bit Business API | `127.0.0.1:8000` | `78144` | 由本工单启动并保持运行 |
| Morrishk Yii2 BFF | `127.0.0.1:8082` | `101644` | 由本工单以 PHP 7.4.3 启动并保持运行 |

- 隔离测试数据库：本地 PostgreSQL `127.0.0.1:5432` 的 `icpdf_wp02_test`，使用既有只读测试角色；本工单仅通过 Ds Bit API 读取，未执行 SQL 写入。
- Keycloak Client、Scope、Mapper、Realm 未修改；使用既有已交付 Secret 文件（仅进程内存读取）。
- 未读取或输出 Secret、Access Token、Authorization Header；未执行 Git 写入或 xgPmSys 同步。

## 4. 授权边界确认

- 唯一实现与验证路径：`GET /api/v1/product/read/{document_id}` → Keycloak Client Credentials → `GET /product/read/{document_id}`。
- 未实现产品列表、搜索、分页、`evidence.read`。
- 未调用 Morrishk 旧站 MySQL 产品表，未伪造产品数据。
