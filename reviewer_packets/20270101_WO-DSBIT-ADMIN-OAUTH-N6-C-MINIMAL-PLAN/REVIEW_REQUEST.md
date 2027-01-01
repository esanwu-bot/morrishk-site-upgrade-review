# N6-C 最小执行方案审核请求（仅方案评审，N6-C 为 NOT_GRANTED）

- 工作令：WO-DSBIT-ADMIN-OAUTH-N6-LOCAL-INTEGRATION-01
- 审核包相对目录：reviewer_packets/20270101_WO-DSBIT-ADMIN-OAUTH-N6-C-MINIMAL-PLAN
- 业务基线：N5 已验收提交 54ed51f3dfa3d46fb11e2c0a162bd6efdf0ed97b
- N6-B 状态：OWNER_ACCEPTED_WITH_DISCLOSURE，两处修改仍为工作区未提交状态（未 commit、未 Push）。本包内 EVIDENCE/N6_B/ 收录了已验收的完整未提交 Diff 与测试日志供核对，不包含新的代码改动。
- N6-C 当前状态：NOT_GRANTED。本包仅为 N6-C 最小执行方案（N6_C_MINIMAL_EXECUTION_PLAN.md）供 Owner 审阅与授权决策，不代表已执行任何 N6-C 实施或真实集成测试。

## 1. 包内材料索引

- N6_C_MINIMAL_EXECUTION_PLAN.md：主审阅文档。含 C-01～C-09 每场景 8 字段明细（前置条件、操作步骤、预期状态、数据读写、依赖服务、证据、失败判据、所需授权）、执行顺序 P0–P5、A-1～A-11 待授权清单、Secret/MFA 安全、回滚策略与证据目录规划。
- EVIDENCE/N6_A/：N6-A 汇总报告及 A1、A2（在线补核定稿）、A3 报告副本（供方案第 2 节交叉引用查看，均与已验收版本字节一致）。
- EVIDENCE/N6_B/：N6-B 已验收未提交修改的两份 Diff、合并 Diff、定向测试日志（114 passed）、全量回归日志（330 passed / 13 skipped / 0 failed）及原文件哈希清单。
- EVIDENCE/PREFLIGHT/n6c_plan_preflight_readonly.json：编制方案时（2027-01-01 17:31）的只读预检原始结果（不含 Secret 值、密码或 Token）。
- SHA256SUMS.txt：包内文件字节级 SHA-256（相对包目录路径）；根目录 .gitattributes 设 * -text 冻结换行，便于 git show 直接复算核对。

## 2. 当前关键环境结论（影响 N6-C 是否可立即执行）

截至 2027-01-01 17:31 只读实测：本地 Keycloak 127.0.0.1:8081 当前未运行（无监听、无 java 进程），因此 N6-C 若立即执行将处于 BLOCKED，需先由 Owner 决定启动方式。PostgreSQL 5432 正常监听，prod_mgr 在 PG 中 user_id=SEED-PROD_MGR、roles=[R2]、active=true。本轮仅做公开端点 GET 与 PG READ ONLY 事务查询，未启动任何服务、未做真实登录或 PG 写入。

## 3. 边界声明

- 仅推送到本独立审核仓库的独立审核分支；基于 origin/main 新建，不混入未合并的 N5 审核分支，不创建 PR，不 Merge。
- 不推送业务主仓库；业务 worktree 保持 HEAD 54ed51f3... 与 N6-B 两处未提交修改原样。
- 不修改任何 Owner 验收状态或 xgPmSys 工单字段；N6-C 保持 NOT_GRANTED。

## 4. REV1 更新记录（最新提交）

- 初版审核提交：8df269f0d6c54ef7b68998172f9211c7ddd5adfd（历史保留）。
- 本次 REV1 为追加提交（非强制更新）：按 Owner 初步审阅修订方案 3 项并新增 REV1_PLAN_CHANGELOG.md 与更新后的主方案/SHA256SUMS.txt，详见 REV1_PLAN_CHANGELOG.md。
- 方案本身当前状态：PENDING_REVIEW；N6-C 仍为 NOT_GRANTED；C-03d 七项 Token 负向细项真实联调默认 NOT_TESTED。

## 5. REV2 更新记录（最新提交）

- 提交链：初版 8df269f → REV1 6b54ed0 → REV2（本次追加提交，普通非强制 push，父提交为 6b54ed0fe1ee7ef64652371745ccf95bcb17fa40）。
- REV2 修订说明与位置对照：见 REV2_PLAN_CHANGELOG.md。
- 状态不变：N6-C 方案 PENDING_REVIEW；N6-C NOT_GRANTED；N6-B OWNER_ACCEPTED_WITH_DISCLOSURE（未提交原样）。

## 6. REV3 更新记录（最新提交）

- 提交链：8df269f → 6b54ed0（REV1）→ 1be86f8（REV2）→ 本次 REV3（普通非强制追加提交，父提交为 REV2 1be86f8c60d40f67b95aa205398c3f19daf6656e，保留全部旧历史）。
- REV3 仅按 Owner 指定修订 3 点（C-07 前置非本场景会话隔离与本场景 session_id 计数、删除 C-07 A prep_a_delta、A-11 受限身份认证/凭据授权与不自动降级 master），详见 REV3_PLAN_CHANGELOG.md；已通过的 C-08 L0/L1/L2 与 A-3/A-5 部分保持不变。
- 状态不变：N6-C 方案 PENDING_REVIEW；N6-C NOT_GRANTED；N6-B OWNER_ACCEPTED_WITH_DISCLOSURE（未提交原样）。

## 7. REV4 更新记录（最新提交）

- 提交链：8df269f → 6b54ed0（REV1）→ 1be86f8（REV2）→ 3eed5f6（REV3）→ 本次 REV4（普通非强制追加提交，父提交为 REV3 3eed5f67f55627c7a85d46d79963fec81887f745）。
- 本次仅做 Owner 指定的两处文字精度修订：C-07 A 变量名去歧义（active_sessions_before_revoke / audit_rev0 / audit_rev1，公式 revoke_action_delta = audit_rev1 - audit_rev0）；本索引 A-1～A-10 更正为 A-1～A-11。C-08、A-3/A-5、A-11 与 C-07 其余设计未改。
- 详见 REV4_PLAN_CHANGELOG.md。状态不变：N6-C 方案 PENDING_REVIEW；N6-C NOT_GRANTED；N6-B OWNER_ACCEPTED_WITH_DISCLOSURE（未提交原样）。
