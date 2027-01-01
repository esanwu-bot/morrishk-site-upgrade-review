# N6-C 方案 REV1 修订说明（PENDING_REVIEW / N6-C 仍 NOT_GRANTED）

- 修订触发：Owner 对已推送审核提交 8df269f0d6c54ef7b68998172f9211c7ddd5adfd 的初步审阅（结论：审核包推送交付可确认，方案列为 PENDING_REVIEW，修订 3 项后再作实施授权决定）。
- 历史保留：本次以普通非强制新提交追加在同一审核分支上，父提交为 8df269f...，旧审核提交与旧版方案历史完整保留，不 rebase、不强推、不建 PR、不 Merge。

## 三项修订明细

1. C-07 与 C-08 会话顺序冲突已解耦：
   - C-07 全部撤销/并发测试只用 C-07 自己重新登录产生的会话（编号 T_revoke、T_1...T_new），不再指定使用 C-01 token；
   - C-08 强制规定开始前重新独立执行一次完整密码+TOTP 登录取得专用 T_logout 与最新 SSO Cookie，严禁复用 C-01/C-06/C-07 的 token；
   - 审计增量改为场景内部独立基线核算：准备登录产生的审计增量（preparation_login_delta）与测试动作自身产生的审计增量（logout_action_delta / L2-L1）分开记录，不再跨场景用 C-01 起点一次性相减。

2. Keycloak Admin REST 管理凭据授权补齐（新增 A-11，并联动 P0、A-3、A-6、安全第 6 节与第 11 节）：
   - 明确区分 A-3（业务测试密码/TOTP 材料与 Client Secret）与 A-11（master 管理员凭据）；
   - A-11 明确凭据来源为既有本地文件 E:/workspace/keycloak-local/secrets/admin-password.txt（用户 admin），只在进程内存读取；向 master token 端点 admin-cli password grant 换取临时 access token（唯一允许的非管理类认证换票调用），临时 token 仅存内存、不落盘、不打印、不写证据；
   - 仅获 A-11 时只允许对 dsbit-business-api-local 的 Admin REST GET（禁止一切管理类 POST/PUT/PATCH/DELETE，认证换票请求除外）；仅当 A-11 与 A-6 同时获批才允许 A-6 定义的 2 次 PUT；
   - 未获 A-11 时：P0 在线 Admin REST 复核标 NOT_VERIFIED（公开 Discovery/JWKS 无凭据 GET 仍可做），A-6 即使单独勾选也标 BLOCKED 不执行。

3. C-03 验证结论分层（拆为 C-03a/b/c/d，禁止合并为全部通过）：
   - C-03a：合法 Token 端到端接受（BFF 回调 302 仅代表接受了一枚符合运行时校验的真实签发 ID Token）；
   - C-03b：独立直连真实 Token 验签与 iss/aud/azp/exp-iat/acr 字段核验（需 A-5 授权，未授权标 NOT_TESTED）；
   - C-03c：state 重放/错误 state 的会话绑定拒绝（401）；
   - C-03d：无效签名、错误 iss、错误 aud、错误 azp、过期/TTL 超限、错误 acr、缺 dsbit_admin_user_id 共 7 项独立负向 Token 拒绝——在不改 Keycloak 配置与密钥、BFF 不接收外部 id_token 的默认边界下真实联调无法构造投递，**默认全部 NOT_TESTED**（仅旁证引用离线单测，不冒充真实联调结论）。证据 JSON 也按 4 个独立顶层键存储，不设置汇总 all_pass 字段。

## 保留事实与披露
- 本轮修订未重新运行 pytest，也未重新启动 Keycloak/Admin、未执行真实登录或数据库写入；包内 EVIDENCE/N6_B/ 仍为已验收离线测试证据（114 passed 与 330 passed / 13 skipped / 0 failed，含 Owner 指出的 3 条既有 warnings：Starlette/httpx 弃用提示及弱 RSA 测试密钥长度警告），仍为离线证据而非真实联调证据。
- 截至 2027-01-01 17:31 的只读实测中本地 Keycloak 127.0.0.1:8081 未运行，N6-C 立即实施仍属 BLOCKED（需 A-1 解决）。
- N6-B 两处已验收修改继续保持业务 worktree 未提交原状，本次未改业务代码或 Git。N6-C 仍为 NOT_GRANTED，方案结论仍为 PENDING_REVIEW。
