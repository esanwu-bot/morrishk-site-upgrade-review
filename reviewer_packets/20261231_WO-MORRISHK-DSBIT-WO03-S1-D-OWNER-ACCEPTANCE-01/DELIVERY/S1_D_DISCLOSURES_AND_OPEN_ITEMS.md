# S1-D 披露、未关闭事项及其影响

本文件汇总 S1-D 既有证据包、前序阶段和本次验收材料整理中需保留的披露与未关闭事项。均为已知披露或文档对账事项，不代表本次重新执行测试或数据库操作。

## 1. 验收状态与文档对账事项

| 编号 | 事项 | 状态/事实 | 对 Owner 决策的影响 |
|---|---|---|---|
| D-01 | S1-D 阶段验收尚未由 Owner 决定 | 本工单仅形成验收材料；建议状态 `COMPLETED_PENDING_OWNER_ACCEPTANCE`，未登记 `OWNER_ACCEPTED*` | 需 Owner 单独决策；不阻断本次材料审核 |
| D-02 | 工单引用的 S1-D 证据包路径错误 | 工单写 `reviewer_packets/20261231_WO-MORRISHK-DSBIT-WO03-S1-D-EVIDENCE-01/`（不存在）；实际为 `reviewer_packets/20261231_WO-MORRISHK-DSBIT-WO03-S1-D_READONLY_EVIDENCE_PACKAGE/`（提交 `cd160fac` 内，15 文件） | 不阻断验收；Owner 决定应引用实际路径；无需修改旧包 |
| D-03 | S1-D 证据包记录 S1-C-A 为待验收，后续 Owner 已接受 | 旧包 `00_S1C_A_ACCEPTANCE_STATUS_NOTE.md` 等为历史快照；后续 `OWNER_ACCEPTANCE_RECORD.md`（SHA-256 `663b33...`）已登记 S1-C-A `OWNER_ACCEPTED_WITH_DISCLOSURE` | 状态以最新接受记录为准；旧包无需回写；S1-C-A 已接受不等于 S1-D 已验收 |
| D-04 | 旧 S1-D 包内无单独独立复核记录文件 | 复核结论 `PASS_WITH_DISCLOSURE` 来自 Owner 前序复核通知（本工单已知基准），旧包内保留复核请求与校验记录 | 不阻断；建议 Owner 验收记录引用复核通知及本材料，不补造复核文件 |
| D-05 | 复核方未访问本地工作树 | 前序复核限制：本地七组证据 SHA-256 复算属于执行侧报告结果；本次复核同样未重连数据库或重跑测试 | 属于已知验证边界；接受时应保留披露 |

## 2. S1-A / S1-B1 / S1-B2 / Ledger 披露

| 编号 | 阶段 | 披露事项 |
|---|---|---|
| D-10 | S1-A | 数据库依赖测试在 S1-A 阶段全部 `NOT_EXECUTED`；R3 无数据库测试 146 passed / 0 failed / 11 deselected、S1 专项 52 passed、定向 22 passed；三个回滚脚本为无条件 fail-closed，未执行结构性回滚/恢复；`C-02` 非 CONFIRMED 身份映射仍待确认；旧 UI 文案未在 S1-A 范围调整；POSIX 审计权限分支未实测；OAuth/Keycloak、生产 WORM/SIEM 未实施 |
| D-11 | S1-B1 | 无独立审核包提交，证据为本地交付包及 68 项清单；通用 Admin PostgreSQL 集成测试（11 项）未在隔离库运行（`db.py` 校验硬编码仅允许 `dsbit_admin_local`）；0005 冲突停止仅 dry-run；回填首次报告阶段触发本地 `AttributeError`（数据已提交，随后只读核验通过，未重跑写入）；首轮真实 PostgreSQL 验证 5 项检查定义错误记录已披露（回滚探针事务内、无持久化影响），修正后 48/48 通过；执行时 `schema_migrations=0` |
| D-12 | S1-B2 | 通用 Admin PostgreSQL 集成测试未运行（同上）；执行时 `schema_migrations=0`；未执行 rollback；真实 PostgreSQL 专项验证 48/48、PBK 9/9、约束/索引/触发器 19/19、S1 无库测试 31 passed / 1 warning |
| D-13 | Ledger Registration | 独立复核结论 `PASS_WITH_DISCLOSURE`：未直接连接本机 PostgreSQL；catalog 指纹未覆盖全部对象 ACL 与角色成员关系；Owner 接受范围仅限 LR-B 三条迁移登记及 LR-C 只读复验；基线库 `dsbit_admin_local` 未改；接受不等于 S1-C/S1-D/S2–S5 授权 |

## 3. S1-C-A 披露（已保留并随 Owner 接受确认）

| 编号 | 披露事项 |
|---|---|
| D-20 | `dsbit_wo03_s1b1_owner` 读取 `pg_hba_file_rules` 被拒（`permission denied for view pg_hba_file_rules`）；`pg_hba.conf` 证据来自本地文件只读核对、配置加载时间、无 `hba_file` 覆盖/`include` 检查及无密码来源成功连接实证的相互印证 |
| D-21 | 补充 02 未检查 `PGPASSFILE` 环境变量；未通过数据库参数直接读取并核对 `SHOW hba_file`，而是按报告指定路径读取配置文件；认证来源核查不能描述为完全无遗漏 |
| D-22 | 本机 IPv4/IPv6/socket 规则均为 `trust`；实例 10 个数据库中有 9 个生效 `PUBLIC CONNECT`（8 个非模板 + `template1`），8 个非模板有 `PUBLIC TEMPORARY`，0 个有 `PUBLIC CREATE`；新 `LOGIN` 角色存在免密连接其他库的通道，但不等于自动获得其他库对象级/表级读取权限 |
| D-23 | 其他数据库内部 schema/对象级 PUBLIC 权限未全面核查；不修改其他数据库 `PUBLIC CONNECT`、不清理 `public` schema、不改默认 ACL；`dsbit_admin_local` 未连接/未修改 |
| D-24 | `dsbit_business_read` 当前不存在；`dsbit_wo03_s1b1_owner` 无 `CREATEROLE`/`SUPERUSER`，未来若授权 S1-C-B，执行身份必须在授权时明确指定（不得自动使用 `postgres`） |
| D-25 | S1-C-B 草案为未执行方案：五表 66 列列级 SELECT 并排除 `product_identities.product_business_key`、无表级 SELECT、不执行 `REVOKE EXECUTE ON ALL FUNCTIONS IN SCHEMA dsbit_admin FROM PUBLIC`、不改默认 ACL、回滚不使用无范围限定的 `DROP OWNED`/`GRANT EXECUTE ON ALL FUNCTIONS`、保留 `default_transaction_read_only=on` 但以实际 ACL 拒绝写入作为安全验证依据；`S1-C-B` 当前冻结 |

## 4. 未关闭事项与后续归属

| 未关闭事项 | 当前状态 | 后续归属 / 影响 |
|---|---|---|
| S1-D Owner 阶段验收决定 | `PENDING_OWNER_DECISION`；本工单 `COMPLETED_PENDING_OWNER_ACCEPTANCE` | Owner 需明确接受 S1-D 为 `OWNER_ACCEPTED_WITH_DISCLOSURE` 或要求补正；不自动改变 S1-D 授权状态 |
| S1-C-B 创建角色与 ACL | `NOT_GRANTED / HELD_AUTH_PRECONDITION` | 待真正需要 Business API 数据库连接时单独确定认证方案并申请授权；不在本工单范围 |
| S1-C-C / S1-C-D | `NOT_GRANTED` | 待 S1-C-B 获准并完成后再决定 |
| S2–S5 | `NOT_GRANTED` | 不启动；API-01～04 实现等另评估 |
| 通用 Admin PostgreSQL 集成测试入口限制 | 未修改；S1-B1/B2 未运行 11 项通用测试 | 后续如需要调整测试入口或隔离库配置，须单独授权；不阻断 S1-D 证据材料验收 |
| `C-02` 非 CONFIRMED 身份状态映射 | 待确认；当前仅 CONFIRMED active 映射双 CONFIRMED | Owner 决策后另行授权修订 |
| `dsbit_business_read` / 认证方案 | 角色不存在；`trust` 风险已披露 | 当前不处理全实例 `pg_hba` 或 ACL 清理；留待 S2 接入前确定 |
| S1-OPS-02 隔离库生命周期 / S1-OPS-03 角色验收记录 | 未执行 | 后续阶段独立处理 |

## 5. 是否存在阻断项

上述事项均属于**已披露的验证边界、历史状态快照或工单引用名称偏差**；S1-D 证据包提交、文件清单、哈希、前序引用链及状态区分均可核对，未发现证据缺失或需要回写既有审核提交即可修复的实质问题。因此本次材料审核不判定 `BLOCKED`，结论为 `PASS_WITH_DISCLOSURE`。
