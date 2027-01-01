# A-11 RERUN-02 Review Request

## 1. 本次请求

请 Owner 复核 `WO-DSBIT-ADMIN-OAUTH-N6-C-A11-READONLY-RERUN-02` 执行结果与脱敏证据包。

## 2. 执行摘要

| 项目 | 结果 |
| --- | --- |
| 授权依据 | A-11 REV3 `OWNER_AUTHORIZED` + RERUN-02（用户名 `admin`） |
| 身份分支 | `MASTER_BACKUP` / `HIGH_PRIVILEGE_CREDENTIAL_USE` |
| Keycloak 启动/复用 | 复用运行中实例 `127.0.0.1:8081`（Java PID 47836），未启动/停止/重启 |
| Discovery/JWKS | `PASS`（均 HTTP 200，issuer 正确） |
| Token 获取 | `PASS`（1 次 Token POST，HTTP 200） |
| Admin REST GET | `PASS`（46 次，R1=23、R2=23，全部 HTTP 200） |
| 两轮一致性 | `PASS`（无差异） |
| Full Scope Allowed | 实际值 `true` |
| Protocol Mappers | 已读取（Client 直接为空；8 个关联 Scope 全部读取） |
| A-11 总体 | `PASS_WITH_DISCLOSURE` |
| P0 Admin REST 配置核验 | `PASS_WITH_DISCLOSURE` |
| A-5～A-10 | 仍 `NOT_GRANTED`，未执行 |

## 3. 关键发现与披露

1. **Full Scope Allowed 实际值为 `true`**：对应 Keycloak deprecated 警告；仅记录实际值，不直接认定可利用漏洞，也不认定最小权限合规。
2. **Optional Client Scopes 保留**：`address`、`phone`、`offline_access`、`organization`、`microprofile-jwt`；其中 `offline_access` Scope 关联 realm role `offline_access`，`microprofile-jwt` 含 `groups` 角色映射。当前 Admin 应用代码配置请求 `scope=("openid","profile")`，不主动请求这些 Optional Scopes；若其他授权请求携带 Optional Scopes，实际 Token 行为本次未验证。
3. **默认 Scope 与关键 Mapper 符合既有契约**：默认 Scope 为 `acr`、`profile`、`dsbit-admin-login-identity`；`dsbit_admin_user_id` 与 `acr loa level` Mapper 位于默认 Scope，配置与契约一致；Client 直接角色/映射/Mapper 均为空。
4. **两轮一致**：46 次白名单 GET 全部 200，`diff_paths=[]`；未发生重定向、重试或非白名单请求。
5. **最小权限风险需 Owner 决策**：本次仅核验、未修改配置；建议 Owner 评估是否需要后续关闭 `Full Scope Allowed` 或移除非必要 Optional Scopes。
6. **高权限凭据使用**：使用 master 备用分支管理员凭据换取临时 Token；Token 仅内存使用，未输出/落盘；凭据文件仅内存读取。

## 4. 证据文件（9 份）

- `PREFLIGHT_REPORT.md`
- `DISCOVERY_JWKS_REPORT.md`
- `HTTP_REQUEST_AUDIT.md`
- `A11_CONFIG_EVIDENCE_REDACTED.json`
- `TWO_ROUND_COMPARISON.md`
- `A11_READONLY_FINDINGS.md`
- `POST_RUN_INTEGRITY_REPORT.md`
- `SHA256SUMS.txt`
- `REVIEW_REQUEST.md`

`SHA256SUMS.txt` 覆盖除自身之外的其余 8 份交付文件；清单自身不纳入计算。

## 5. 未执行与边界确认

- 未修改 Keycloak 配置、Realm、Client、Client Scope、Mapper、Role、用户或 MFA。
- 未执行 A-5～A-10；未执行真实用户登录、Token Exchange 或 Logout；未读取用户角色分配。
- 未连接 PostgreSQL；未修改业务代码、应用配置或 Schema；未执行 Git commit/push/PR/Merge；未执行 xgPmSys 同步。
- 未保存或输出密码、Token、Cookie、TOTP 或 Secret。
- Keycloak 保持运行（未停止、未重启）。
- 本审核包不代表 Owner 验收决定。
