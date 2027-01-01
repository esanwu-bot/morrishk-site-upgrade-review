# N6-C 方案 REV4 修订说明（仅两处文档精度修订 / N6-C 仍 NOT_GRANTED）

- 修订依据：Owner REV3 复核结论（主体方案通过，仅做两项文字精度修订后最终复核；方案仍 PENDING_REVIEW，不构成 N6-C 授权）。
- 提交链：8df269f → 6b54ed0（REV1）→ 1be86f8（REV2）→ 3eed5f67f55627c7a85d46d79963fec81887f745（REV3）→ REV4（本次普通非强制追加提交，父提交精确为 REV3 3eed5f6...）。历史完整保留，不 rebase、不强推、不建 PR、不 Merge。

## 修改点 1：C-07 A 消除 L_rev0 同名歧义
- 位置：仅主方案 C-07 块的 4 个字段行（操作步骤、预期 HTTP 状态和业务结果、测试证据、失败判据）。C-07 的其余 4 个字段经断言与 REV3 逐字相等，C-07 整体设计不变。
- 修改前：变量 L_rev0 既表示 /sessions 活跃会话数量，又表示 PG audit_events 审计行数基线，导致证据和执行脚本歧义。
- 修改后：
  - `active_sessions_before_revoke`：登出前 /api/auth/sessions 返回 items 中 active=true 的活跃会话数量（仅会话数记录）；
  - `audit_rev0`：登出前 PG audit_events 只读 count（审计行数基线）；
  - `audit_rev1`：登出后 PG audit_events 只读 count（审计行数）；
  - 公式固定为 `revoke_action_delta = audit_rev1 - audit_rev0`（审计行数差值，与 active_sessions_before_revoke 无关）。
- 自检断言：C-07 块内 L_rev0 与 L_rev1 字面出现次数均为 0，prep_a_delta 为 0，上述新字段与公式齐全。

## 修改点 2：REVIEW_REQUEST.md 授权清单索引更正
- 位置：审核包 `REVIEW_REQUEST.md` 第 1 节索引行，由 `A-1～A-10 待授权清单` 更正为 `A-1～A-11 待授权清单`（原文精确命中 1 次并断言全文不再含 A-1～A-10 字样），并在该文件末尾追加第 7 节 REV4 更新记录。

## 未触碰项逐字断言（与 REV3 完全相等）
- 已通过的 **C-08 整块**（L0→登录→L1→logout→L2 与两个公式）与 REV3 逐字相等；
- **A-3 行、A-5 行、A-11 行**与 REV3 逐字相等；
- **C-07 其余 4 个字段**（前置条件、需要读取或写入的数据、需要的服务及配置、是否需要额外 Owner 授权）与 REV3 逐字相等；
- 9 个场景 × 每场景 8 个字段结构完整性断言通过。

## SHA 清单与边界声明
- 包内总文件数更新为 19（含 .gitattributes 与 SHA256SUMS.txt 两个元文件），SHA256SUMS.txt 收录其余 17 个文件字节级 SHA-256（提交后用 git show HEAD: 复算核对）。
- 本轮仅做上述文档与审核包精度修订，**没有任何 N6-C 实施动作**：未启停服务/进程，未做真实登录/TOTP/Token/登出，未读取任何 Secret/密码/TOTP 文件内容，未执行 SQL 或数据库访问写入，未改 Keycloak、业务代码/测试或 N6-B 工作区（保持未提交原样），未建 PR/Merge/部署，未在业务仓提交推送。
- 最终状态保持不变：**N6-C：`NOT_GRANTED`；N6-C 方案：`PENDING_REVIEW`；N6-B：`OWNER_ACCEPTED_WITH_DISCLOSURE`（未提交）**。即便 REV4 最终复核通过，也只代表方案审核完成，不代表 N6-C 获得实施授权。
