# N6-C 方案 REV3 修订说明（PENDING_REVIEW / N6-C 仍 NOT_GRANTED）

- 修订依据：Owner 对 REV2 的复核结论（建议补充 REV3，暂不通过，仅针对 3 点修订，不做任何 N6-C 实施）。
- 分支与提交链：review/20270101-wo-dsbit-admin-oauth-n6-c-minimal-plan；初版 8df269f0d6c54ef7b68998172f9211c7ddd5adfd → REV1 6b54ed0fe1ee7ef64652371745ccf95bcb17fa40 → REV2 1be86f8c60d40f67b95aa205398c3f19daf6656e → REV3（本次普通非强制追加提交，父提交精确为 REV2 1be86f8...）。历史完整保留，不 rebase、不强推、不建 PR、不 Merge。

## 1. 本次仅改的 3 点（REV2 已通过的 C-08 与其他项原样保留）

### ① C-07 B 收尾归零 vs 不触碰其他会话（已消解冲突并给出可证明计数口径）
- 源码只读确认依据（修订阶段只读 Grep app.py 本地文件，未启动任何服务）：GET /api/auth/me 返回 session_id；GET /api/auth/sessions 返回 JSON 对象 `{"items": [...]}`，其中每项含 session_id 与 active。items 的 active=true 总数确为该用户当前有效会话总数，但接口提供了 session_id 字段可做本场景精确区分。
- 修改位置：3.1 C-07 行、C-07 全 8 字段、第 4 节 P3 与依赖说明、第 7 节归因行。
- 修订后规则：
  1) **前置活跃会话隔离硬门控**：C-07 A 前先用临时探针 T_probe 查 `/api/auth/me` 自身 session_id 并查 `/api/auth/sessions` 的 `items`，统计 `active==true 且 session_id != 探针自身` 的数量 non_scenario_active；若 non_scenario_active > 0，**只撤销探针自己（不碰任何其他会话）并将 C-07 整体记 BLOCKED、测试与收尾结果记 NOT_TESTED**，绝不判清理 FAIL，交 Owner 处置；仅当 non_scenario_active==0 时把探针自己登出并验证探针 token 访问 /me 与 /sessions 均 401，证明此刻用户活跃会话总数确为 0 才进入正式测试。
  2) **可证明的本场景会话计数**：脚本在内存中把本场景每次登录经 /me 得到的 session_id 归入本场景集合 own_set，计算 `items` 中 `active==true 且 session_id in own_set` 的本场景有效会话数；同时监控非 own_set 的外来新增活跃会话（non_scenario_drift）。
  3) **收尾口径**：收尾逐个撤销本场景会话并在每次后用对应 token 验证 /me 401、全部撤完后所有本场景 token 访问 /me 与 /sessions 均 401；本场景剩余计数用递减序列证明（不用最后一个已失效 token 去查 sessions）。只有“本场景被撤销会话的 token 访问 /me 非 401 或撤销请求本身未成功”才判 cleanup_result_status=FAIL；若仅因外来会话/前置非本场景会话导致总数不为零，记 BLOCKED 或 NOT_TESTED 而非 FAIL。

### ② 删除 C-07 A 缺基线的 prep_a_delta（采用 Owner 推荐的简洁方案）
- 修改位置：C-07 块内前置条件、操作步骤、预期结果、测试证据（证据 JSON 字段中也移除 prep_a_delta）。
- 修改前：REV2 提到准备登录记 prep_a_delta，但只给了准备登录后的 L_rev0，无准备登录前基线，公式无法计算。
- 修改后：彻底删除 C-07 块内（含全部 8 字段及证据 JSON 字段名）的 prep_a_delta（C-07 块内 0 处出现，已通过内存断言；仅在版本说明/修订记录文字中说明已删除）；C-07 A 只记录「准备登录动作已执行（login_prepared=true）」并保留 `revoke_action_delta = L_rev1 - L_rev0`（L_rev0 为准备登录完成后、logout 前读取，L_rev1 为 logout 后读取），顺序断言已验证。

### ③ A-11 受限管理身份认证方式与凭据授权、禁止自动降级 master
- 修改位置：A-11 授权行（编号不变）、A-6 前置条件行、P0 与 P4、第 6 节管理员凭据条目、第 7 节管理身份归因行、第 9 节未验证项、第 11 节决定 3。
- 修改前：REV2 只写了受限身份的权限边界，未明确受限身份如何换 Admin REST token、用哪个既有 Client/流程、谁读哪份凭据文件及需要什么授权，也未禁止代理从受限身份自动降级到 master admin。
- 修改后：
  1) 受限身份分支必须同时满足 4 条件：① 授权中明确认证方式（如密码型 admin-cli password grant 或服务账号既有 Client 的 client_credentials）与既有 Client ID / Flow（当前均 NOT_VERIFIED，仅可实施阶段验证）；② 凭据仅由授权测试脚本进程在内存读取，Owner 授权必须写明精确凭据文件路径（A-11 概括编号不自动授权读任意凭据文件）；③ 写明「不得推定存在受限身份就意味着其凭据可读取或认证流程可用」；④ 认证失败/凭据未授权时直接记 P0 Admin REST **NOT_VERIFIED**、A-6 **BLOCKED**。
  2) **禁止自动降级**：没有已授权、可验证的受限身份时直接保持 NOT_VERIFIED / BLOCKED；备用 master admin 分支必须由 Owner 在授权中**明确选择**并写明接受 `HIGH_PRIVILEGE_CREDENTIAL_USE` 标记后才可进入，严禁代理自动切到 master admin。REV2 已通过的白名单、5 项请求前校验、password grant NOT_VERIFIED 与 A-6 双授权均原样保留。

## 2. 完整性自检结果（全部写盘前内存断言）
- 13+ 项内存断言全部通过后才开始写盘：9 × 8 结构逐块精确校验通过；C-08 区块（L0→登录→L1→logout→L2 与两个公式）与 REV2 原文**逐字相等**（断言 c08_after == c08_before）；prep_a_delta 在 C-07 块内 0 次出现；A-3/A-5 与 A-11/A-6 所有已通过边界断言保留。
- 包内文件总数与 SHA256SUMS 条目同步更新：本次新增 REV3_PLAN_CHANGELOG.md，总文件 18（含 .gitattributes 与 SHA256SUMS.txt 两个元文件），SHA256SUMS 收录其余 **16** 个文件并已在提交内用 `git show HEAD:` 复算。

## 3. 本轮执行边界与仍需 Owner 决定事项
- 本轮只做本地源码只读 Grep（app.py 会话接口字段确认）与方案/审核包 Markdown 修订，**没有任何 N6-C 实施动作**：未启停服务/进程，未做真实 OIDC/密码/TOTP/Token 交换/登出，未读取任何 Secret/密码/TOTP 文件内容，未执行 SQL 或数据库访问/写入，未改 Keycloak 或业务代码/测试，未触碰 N6-B 工作区（HEAD 54ed51f3... 与两处未提交文件 SHA 原样），未在业务仓提交/推送，未建 PR/Merge/部署。
- 仍需 Owner 决定：N6-C 保持 **NOT_GRANTED**、方案保持 **PENDING_REVIEW**、N6-B 保持 **OWNER_ACCEPTED_WITH_DISCLOSURE**（未提交原样）。只有后续 Owner 单独授权才可进入实施，届时需对 A-1～A-11（尤其 A-11 是只选受限身份分支还是同时显式允许 master 备用分支及指定凭据文件路径）与 A-3/A-5 边界作明确勾选。
