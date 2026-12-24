# PRODUCT_READ_REMEDIATION_TASK

- **工单：** `WO-PRODUCT-READ-VERIFICATION-01`
- **目的：** 将 `product.read` 从“测试替身驱动、测试通过的 API 框架”推进到“真实可用、可集成、可交付”的功能
- **本轮授权边界：** 仅做只读核实与合成数据测试；**本文件是下一步修复工单建议，不授权修改源码、数据库、凭据、配置或部署**
- **当前交付结论：** `NOT_READY`（真实 OAuth、真实 Repository、D-15 审计、正式隔离环境均未完成）

## 1. 阻止交付的关键缺陷（按优先级）

| 优先级 | 类别 | 文件/模块 | 当前问题 | 预期修复结果 |
|---|---|---|---|---|
| P0 | 授权 + 源码缺陷 | `src/icpdf/api/auth.py`、`app.py`、`handlers.py`、新增 verifier 模块 | 只有 `TokenVerifier` 抽象接口；无真实 JWT 解析、签名校验、issuer/audience 校验、JWKS/密钥加载；无 Client Credentials 认证接入；Q10c（issuer）、Q10d（验证方法）未决 | 在 Owner 明确 Q10c/Q10d 与测试边界后，实现真实 `TokenVerifier`；有效 token → `VerifiedCaller(client_id, scopes)`；无效/过期/签名错误/audience/issuer 错误 → 401 `INVALID_TOKEN`；配置缺失 fail-closed 500；不从请求报文信任 client_id；不泄露 token/密钥 |
| P0 | 授权 + 源码缺陷 | `src/icpdf/api/repository.py`、新增持久化适配器 | 只有抽象 `ProductReadRepository` 与测试用 `SyntheticProductReadRepository`；无真实数据库连接/查询/身份注册表读取；`STORAGE_AUTHORIZATION` 仅 stage-A 设计，无 DDL/连接实现授权 | 在 Owner 授权 stage-B/存储实现和隔离数据库后，实现真实 `get_by_document_id(document_id)`；读取已确认/待确认身份及文档版本并映射为 v3 `ProductReadResponse`；不存在记录抛 `ProductNotFoundError`（HTTP 403(b)）；不得在读取路径伪造 uid/pbk1 或返回 `lifecycle_status` |
| P0 | 环境/交付缺失 | `src/icpdf/api/app.py`、新增启动模块/部署说明 | 无 `__main__`/uvicorn 启动入口；无服务配置/启动说明；部署和外部暴露目前禁止；TestClient 烟测不等同独立服务启动 | 在 Owner 指定隔离非生产环境与部署授权后，提供可运行的服务入口、环境变量配置示例（不含真实密钥）、健康检查和启动说明；仍不得连接生产或暴露公网，除非另行明确授权 |
| P1 | 授权 + 源码缺陷 | D-15 审计路径（`src/icpdf/api/` 调用链、审计 sink） | D-15 审计未实现/未授权：当前无 logging/logger/audit 落盘；`correlation_id` 不是审计记录；认证/授权失败原因未记录 | Owner 就 P1-3/D-15 作出明确授权后，接入审计事件（request/correlation_id、结果/原因、调用方标识按最小必要、禁止 token/secret/完整敏感正文）；认证失败/Scope 失败/资源不存在路径均有可验证审计证据；不将审计记录暴露给调用方 |
| P1 | 测试/环境缺陷 | `tests/`、新增集成测试与隔离环境配置 | 227 个测试全部基于内存合成 Repository + 固定字符串 TokenVerifier；无真实 DB、无真实 OAuth AS/签名校验、无网络/独立服务端到端测试；无正式隔离测试环境指定 | 指定隔离非生产测试环境与合成测试凭据/密钥管理方式；补充真实 verifier、真实 Repository（或隔离 DB fixture）、独立服务启动后的 HTTP 端到端测试；所有测试数据仍须为合成数据，禁止生产数据/真实客户凭据 |
| P2 | 契约/测试缺口 | `tests/integration/test_product_read_request_validation.py`、路由/错误契约 | 缺少 `document_id` 路径段时返回 FastAPI 默认 404 `{"detail":"Not Found"}`，非契约定义错误体；现有测试仅断言非 200；无统一参数错误响应决策 | 由 Owner/Reviewer 明确是否需要为缺少/非法 `document_id` 定义契约错误响应；如需要，补充契约条款、模型、Handler 映射与测试；如不需要，将该行为记录为框架默认边界，避免误称已冻结契约 |

## 2. 建议的下一张功能修复工单

```text
建议工单号: WO-PRODUCT-READ-REMEDIATION-01
标题: product.read 真实 OAuth 校验、真实 Repository 读取与端到端交付测试
前置决定（必须由 Owner 单独给出）:
  - Q10c: token issuer 配置
  - Q10d: token 验证方法/签名算法/密钥或 JWKS 来源
  - STORAGE_AUTHORIZATION: stage-B 实现与隔离数据库连接/DDL/迁移授权
  - D-15 审计实现授权（若本轮包含审计落盘；否则审计仍为部署前阻断项）
  - 隔离非生产环境标识、操作窗口、允许命令与部署边界
  - 合成测试凭据/密钥的创建与销毁边界（禁止生产 Secret/Token）
允许修改:
  - src/icpdf/api/（实现真实 verifier、真实 repository 适配、必要配置/入口）
  - tests/（补充真实组件驱动测试与端到端测试）
  - 隔离环境的配置与启动说明
禁止:
  - 生产连接、生产数据、真实客户凭据
  - 未授权的 DDL/迁移或数据库结构变更
  - 外部暴露/公网部署（除非另行明确授权）
  - evidence.read、写操作、其他未授权 API
```

## 3. 修复验收标准

1. **OAuth Client Credentials 真实校验**
   - 有效 token 经真实签名/issuer/audience/有效期校验，返回正确的 `VerifiedCaller.client_id` 与 scopes；
   - 无效/缺失/过期/签名错误/issuer/audience 不匹配返回 401 `INVALID_TOKEN` 或约定 `MISSING_CREDENTIALS`；
   - `client_id` 不作为请求输入被信任，不出现在响应或错误文本中；
   - 未配置 verifier 时 fail-closed，不降级为 200/401。
2. **Scope 与 Handler 行为回归**
   - `product.read` scope 缺失返回 403 `FORBIDDEN` + `insufficient_scope` 挑战头；
   - L1/L2 失败不调用 Repository；
   - 403、401、400 错误响应结构与 `correlation_id` 保持既有测试通过；
   - v3 200 响应字段、`identity_status` 双字段、`document_version=null`、无 `lifecycle_status`、`uid/pbk1` 空值约束全部保持通过。
3. **真实 Repository**
   - 能从隔离数据库/身份注册表按 `document_id` 返回符合 v3 的数据；
   - 不存在记录返回 403(b) 固定错误体；
   - Repository 异常/超时返回 500 空响应体，不泄漏内部异常、uid/pbk1、SQL/连接信息；
   - 合成测试覆盖 CONFIRMED/PENDING 组合、`document_version` 有值/为 null。
4. **端到端与交付**
   - 在指定隔离环境中启动独立服务，完成合法调用、未认证、缺 scope、产品不存在、待确认身份、Repository 异常的 HTTP 实测；
   - 测试记录包含命令、环境、结果、失败信息和证据路径；
   - 部署/使用说明明确配置项、合成测试密钥边界、禁止生产连接；
   - 所有真实功能缺口关闭后，才可进入 Owner 交付验收。

## 4. 当前最小下一步（不扩大现有授权）

1. Owner 先对两个真实依赖作出决定：**Q10c/Q10d（OAuth token 验证）** 与 **storage stage-B/真实 Repository**。
2. Owner 指定隔离非生产测试环境与合成测试凭据/密钥边界；若需要 D-15 审计才能验收，同时给出 D-15 实现授权。
3. 签发 `WO-PRODUCT-READ-REMEDIATION-01` 后，按“代码 + 配置 + 测试”一起实现，不再单独产出无实现价值的规划文档。

```text
PROPOSED_WORK_ORDER: WO-PRODUCT-READ-REMEDIATION-01
CURRENT_STATUS: DRAFT_ONLY / NOT_ISSUED / NOT_AUTHORIZED
BLOCKED_BY:
  - OWNER_DECISION_Q10C_Q10D_FOR_TOKEN_VERIFICATION
  - STORAGE_AUTHORIZATION_STAGE_B_AND_ISOLATED_DB
  - ISOLATED_TEST_ENV_AND_SYNTHETIC_CREDENTIAL_BOUNDARY
  - D15_AUDIT_AUTHORIZATION_BEFORE_DEPLOYMENT
DELIVERY_READY_NOW: NO
```