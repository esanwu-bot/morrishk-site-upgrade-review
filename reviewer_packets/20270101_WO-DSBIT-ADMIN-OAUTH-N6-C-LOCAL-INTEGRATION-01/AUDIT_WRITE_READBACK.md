# AUDIT_WRITE_READBACK — WO-DSBIT-ADMIN-OAUTH-N6-C-LOCAL-INTEGRATION-01 工单 REV4

| 项目 | 结果 |
|---|---|
| 授权 | A-4 `GRANTED`（先于 A-2/A-3 数据库访问步骤） |
| 数据库 | `127.0.0.1:5432` / `dsbit_production_pilot_local` / 角色 `dsbit_admin_app` |
| 连接方式 | 既有本地回环连接，无密码；未读取/输出数据库密码；未创建账号、未修改角色/权限/GRANT |
| 只读核对 | `SHOW transaction_read_only` = `on`；`statement_timeout=5000ms`；查询后回滚；未导出全表/全库 |
| 写入路径 | 仅 Admin 应用既有业务路径触发（OIDC 登录成功、state 失败、本地登出）；未执行直接 SQL INSERT/UPDATE/DELETE |
| 未修改既有数据 | 未修改或删除既有审计记录；未修改 `users` 表任何数据 |
| Schema/权限 | 未修改 Schema、索引、约束、迁移文件、角色或权限 |

## 1. 身份映射只读核对

查询限定为 `dsbit_admin.users` 中 `username='prod_mgr'` 的单行，字段限 `user_id`、`username`、`active`、`roles`；未读取密码哈希、密码材料、其他用户或其他字段。

| 字段 | 值 |
|---|---|
| `user_id` | `SEED-PROD_MGR` |
| `username` | `prod_mgr` |
| `active` | `true` |
| `roles` | `["R2"]` |

与 Admin `/api/auth/me` 响应一致；证据：`evidence/pg_baseline.json`、`evidence/a4_pg_verify.json`、`evidence/http_integration.json`。

## 2. 审计写入与计数

| 阶段 | `audit_events` 总行数 | 说明 |
|---|---|---|
| 基线（Preflight/A-4 前） | 359 | 见 `evidence/pg_baseline.json` |
| 本批结束后 | 364 | 新增 5 行；见 `evidence/a4_pg_verify.json` |
| C-08 L0（独立重新登录前） | 362 | C-01 成功 1 行 + C-03c 失败 2 行已计入 |
| C-08 L1（独立登录后） | 363 | `preparation_login_delta = 1` |
| C-08 L2（本地登出后） | 364 | `logout_action_delta = 1`；单调递增 |

## 3. 本批新增审计记录（脱敏）

| 序号 | event_code | occurred_at（+08:00） | actor_id | object_type | outcome | reason | object_id 脱敏 |
|---|---|---|---|---|---|---|---|
| 1 | `AUD-ADM-001` | 2027-01-01 20:00:03.562732 | `SEED-PROD_MGR` | `admin_session` | `SUCCESS` | `oidc_pkce_mfa_login` | 会话类，长度 20，未记录完整值 |
| 2 | `AUD-ADM-001` | 2027-01-01 20:00:05.660886 | `anonymous` | `admin_session` | `FAILURE` | `oidc_pkce_login_failed` | `oidc_pkce_login`（非会话 ID） |
| 3 | `AUD-ADM-001` | 2027-01-01 20:00:05.721082 | `anonymous` | `admin_session` | `FAILURE` | `oidc_pkce_login_failed` | `oidc_pkce_login`（非会话 ID） |
| 4 | `AUD-ADM-001` | 2027-01-01 20:01:32.340095 | `SEED-PROD_MGR` | `admin_session` | `SUCCESS` | `oidc_pkce_mfa_login` | 会话类，长度 20，未记录完整值 |
| 5 | `AUD-ADM-001` | 2027-01-01 20:01:32.558952 | `SEED-PROD_MGR` | `admin_session` | `LOGOUT` | `null` | 会话类，长度 20，未记录完整值 |

汇总：`AUD-ADM-001:SUCCESS` 2 行；`AUD-ADM-001:FAILURE` 2 行；`AUD-ADM-001:LOGOUT` 1 行。

## 4. 对应关系说明

- 第 1 行：C-01 真实登录成功（Admin 应用在 `complete_callback` 正常写入）。
- 第 2、3 行：C-03c 错误 state 与已消费 state 重放两次拒绝，Admin 应用按既有失败路径写入 `FAILURE`（`reason=oidc_pkce_login_failed`）。
- 第 4、5 行：C-08 独立重新登录成功 + 本地登出（`LOGOUT`）。
- C-02 错误密码/错误 TOTP 在 Keycloak 侧被拒绝，未到达 Admin 回调，因此未产生 Admin 审计行；C-08 五拍计数也印证 L0=362（此前仅 C-01 与 C-03c 共 3 行新增）。
- 未发现非预期数据库写入；未记录完整 session_id 或任何凭据。

## 5. 证据文件

- `evidence/pg_baseline.json`（基线 359、prod_mgr 行、只读事务状态）
- `evidence/c08_logout_audit.json`（L0/L1/L2、窗口内 2 行、logout 结果）
- `evidence/a4_pg_verify.json`（最终 364、5 行明细、prod_mgr 复核）
