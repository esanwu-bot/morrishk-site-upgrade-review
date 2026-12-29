# WO-MORRISHK-ADMIN-01 Stage 1 决策与边界记录

- 日期：2026-12-29
- 性质：Stage 1 实施边界说明；不是新的 Reviewer 结论，也不替代 Owner 对 D-ADM-09 的正式授权文件。

## D-ADM-01～09 状态

| 编号 | 事项 | 本轮状态 | 说明 |
| --- | --- | --- | --- |
| D-ADM-01 | 前端架构 | `OWNER_DECIDED` + 已实现 | 按用户明确决定采用独立 React + Vite SPA，不复用 `frontend/` Next.js 工程。 |
| D-ADM-02 | 登录认证方式 | `STAGE1_BASELINE_IMPLEMENTED` | Yii2 Session + HttpOnly Cookie + 服务端 Session CSRF；新增匿名 `GET /api/admin/auth/csrf`；暂不引入 JWT/Refresh Token/OAuth。生产环境最终认证契约仍待设计冻结。 |
| D-ADM-03 | 管理员资格与权限 | `STAGE1_DEFAULT_DENY_IMPLEMENTED`；业务语义待裁定 | 采用默认拒绝与显式账号/角色白名单；本地仅配置 `MORRISHK_ADMIN_ALLOWED_USER_IDS=1`，角色白名单为空。`Role=1/2` 的生产业务含义及正式允许账号仍 `NOT_DECIDED`。 |
| D-ADM-04 | 本地测试数据库 | `LOCAL_TEST_BASELINE_CREATED` | 已创建独立 `morrishk_admin_test`（5 个合成账号，独立只读应用账号）；不复制生产数据、不修改 `morris`。正式迁移与生产库仍 `NOT_GRANTED`。 |
| D-ADM-05 | 产品数据一致性 | `NOT_IMPLEMENTED`（Stage 2 边界保留） | 本阶段无产品编辑 API；第一阶段暂不允许修改 PartNumber、派生字段由统一后端事务维护的建议不变。 |
| D-ADM-06 | 产品字段范围 | `NOT_IMPLEMENTED`（Stage 2 边界保留） | 本阶段无 Brand/SEO/Datasheet/Image/Pdf 编辑；Image/Pdf 默认只读、禁止任意文件路径写入的要求保留为 Stage 2 前置条件。 |
| D-ADM-07 | InStock/IsPut 枚举 | `NOT_STARTED` | 本轮未开展实际取值与业务语义盘点；不猜测枚举含义，不开放编辑。 |
| D-ADM-08 | 部署与 Cookie 配置 | `STAGE1_LOCAL_DEFAULTS_IMPLEMENTED`；生产拓扑待冻结 | 本地采用同源代理默认值：Cookie `HttpOnly`、`Path=/api/admin`、`SameSite=Lax`、不设 Domain（host-only）、`Secure` 由环境变量控制。生产 HTTPS、域名、反代最终配置仍待确认。 |
| D-ADM-09 | Stage 1 实施授权 | 按用户直接指令执行 Stage 1 最小范围 | 已实施登录 API、CSRF 初始化/校验/轮换/登出、`/auth/me`、最小管理员白名单、独立 SPA 基础框架、自动化测试与合成数据验证。Stage 2 产品管理、生产部署、正式迁移、角色/ACL 扩展仍 `NOT_GRANTED`。 |

## 本轮明确不做

- 不实现产品新增、修改、删除及任何产品字段写入。
- 不修改生产认证方式、OAuth/Scope/ACL、真实 Keycloak Client。
- 不执行正式数据库迁移，不连接生产数据库，不修改现有 `morris`。
- 不推送远程仓库、不合并、不部署生产。
- 不将 Stage 1 自测结果表述为独立 Reviewer 通过或 Owner 正式验收。