# S1-D 遗留问题、保留披露与未授权边界

## 1. 状态与验收相关

| 项 | 现状 / 披露 | 后续处理 |
|---|---|---|
| S1-C-A 最终验收状态 | 最新状态表为“等待最终验收”；消息中的接受表述与状态表存在冲突，执行 Agent 未自行登记 `OWNER_ACCEPTED_WITH_DISCLOSURE`，包内保持 `COMPLETED_PENDING_OWNER_ACCEPTANCE` | 待 Owner 明确确认；确认后可登记接受范围及披露 |
| S1-C-B | `NOT_GRANTED / HELD_AUTH_PRECONDITION`；`dsbit_business_read` 不存在；未执行任何角色/ACL 变更 | 未来需先确定认证方案及明确执行身份后再单独申请授权 |
| S1-C-C / S1-C-D | `NOT_GRANTED` | 待 S1-C-B 获准并完成后再决定 |
| S1-D / S2–S5 | `NOT_GRANTED` | 本包仅为 S1-D 只读证据整理准备；不启动 S2，不开展新功能实现 |
| `S1-C-SIMPLIFIED-SCOPE` | `OWNER_CONFIRMED` | 方案修订保持最小范围，不做全实例 ACL/函数/默认 ACL 清理 |
| S1-B1 独立审核包 | 审核仓库未发现 S1-B1 独立 packet 分支；其交付为本地 `wo-morrishk-dsbit-wo03-s1b1-delivery-01`，并在 S1-B2/Ledger 前置依据中引用 | 作为证据链观察项披露；不补造审核提交 |

## 2. 认证与实例级权限披露（S1-C-A 补充 01/02）

| 项 | 披露内容 |
|---|---|
| 本机认证规则 | `pg_hba.conf` 生效规则 `local all all trust`、`host all all 127.0.0.1/32 trust`、`host all all ::1/128 trust` 等全部为 `trust`；无密码来源成功连接目标库。按 v1.1 草案创建 `LOGIN ... PASSWORD NULL` 会存在免密连接通道，故 `S1-C-B` 暂缓 |
| 实例 PUBLIC CONNECT | 10 个数据库中 9 个生效 `PUBLIC CONNECT`（8 个非模板 + `template1`）；8 个非模板有 `PUBLIC TEMPORARY`；0 个 `PUBLIC CREATE`；新 LOGIN 角色因实例级作用域可连接其他存在 PUBLIC CONNECT 的库 |
| 不扩大为全实例治理 | 上述连接通道不等于自动获得其他数据库的表数据读取权限；其他库对象级 PUBLIC 权限未全面核查，不能据此断言其他库可读。按 Owner 简化范围，不修改其他库 PUBLIC CONNECT、不清理 `public` schema、不改默认 ACL |
| `pg_hba` 证据边界 | `dsbit_wo03_s1b1_owner` 读取 `pg_hba_file_rules` 被拒；报告依据本地配置文件只读、配置加载时间、无 `hba_file` 覆盖/`include` 检查及无密码来源连接实证相互印证。补充 02 未检查 `PGPASSFILE` 环境变量，且未通过 `SHOW hba_file` 直接读取并核对数据库参数路径 |
| S1-C-B 简化方案要点（未执行） | 采用五张业务表 66 列列级 SELECT，排除 `product_identities.product_business_key`，不授予表级 SELECT；不执行 `REVOKE EXECUTE ON ALL FUNCTIONS IN SCHEMA dsbit_admin FROM PUBLIC`；不修改默认 ACL；回滚不使用无范围限定的 `DROP OWNED` 或 `GRANT EXECUTE ON ALL FUNCTIONS`；保留 `default_transaction_read_only=on` 但以实际 ACL 拒绝写入作为安全验证依据；凭据、`pg_hba`、连接配置不在本次补充工作范围 |
| S1-C-B 执行身份 | `dsbit_wo03_s1b1_owner` 无 `CREATEROLE`/`SUPERUSER`；若未来授权执行，必须在授权时明确执行身份（实例中仅观察到 `postgres` 具备能力），不得因草案已就绪自动使用 `postgres` |

## 3. 测试与数据库验证披露

| 项 | 披露内容 | 证据 |
|---|---|---|
| 通用 Admin PostgreSQL 集成测试 | S1-B1/S1-B2 期间未运行既有 11 项通用 PG 集成测试（`db.py` 的 `validate_admin_database_url()` 硬编码仅允许 `dsbit_admin_local`，在不修改已验收代码边界下无法指向隔离库）；以真实 PostgreSQL 专项验证 48/48 覆盖迁移/约束/触发器/归档恢复/data_version/嵌套事务/并发 | S1-B1 执行报告 §5、S1-B2 执行报告 |
| S1-B1 回填报告脚本异常 | 首次回填数据已提交后，证据组装阶段触发本地 Pydantic `AttributeError`；未回滚或重置数据库，随后只读校验通过（3 条回填/3 条审计/0 NULL/重复/非法），未重跑写入 | S1-B1 执行报告 §5 |
| S1-B1 首轮验证检查定义错误 | `10_failed_checks_scene.txt` 保留首轮 5 项检查定义错误记录，均发生在回滚探针事务中、无持久化影响；修正检查定义后复跑 48/48 通过 | S1-B1 执行报告 §5、交付包原始记录 |
| 0005 冲突停止 | 合法归档恢复已在真实 PostgreSQL 执行；歧义/异常指针冲突停止通过 dry-run 及单元测试核验，未破坏性构造真实失败场景 | S1-B1 执行报告 §5 |
| 回滚脚本 | `0004A`/`0005`/`0004B` 三个 rollback 脚本均为无条件 fail-closed；S1-B1 实际调用均退出 3 且前后指纹一致；S1-B2 未调用；不存在已执行的结构回滚或恢复验证 | S1-B1 报告、S1-B2 报告、S1-A 回滚边界审查 |
| Ledger 独立复核披露 | 复核方未直接连接本机 PostgreSQL；catalog 指纹未覆盖全部对象 ACL 与角色成员关系，未修改 ACL/角色主要依据脚本静态检查、执行日志和角色存在性检查；LR-A 与 LR-B 均为 `PASS_WITH_DISCLOSURE` | `INDEPENDENT_REVIEW_RECORD.md` |
| S1-C-A 原始只读核查 | `dsbit_business_read` 不存在；`dsbit_admin` 下 3 个触发器函数默认有 PUBLIC EXECUTE（本次不清理）；`pg_default_acl` 无记录；基线库 `dsbit_admin_local` 未连接/未修改 | `10_s1c_a_precheck_report.md` |
| S1-A 数据库依赖项 | S1-A 阶段所有数据库依赖测试为 `NOT_EXECUTED`；S1-A 的 R3 测试为无数据库测试（假连接/内存/静态），不代表真实 PostgreSQL 行为已验证 | `S1-A_TEST_REPORT.md` §3、§4 |

## 4. 其他未完成/后续归属事项

1. **`C-02` 非 CONFIRMED 身份状态映射**：保持待确认；当前仅 CONFIRMED active 映射双 CONFIRMED，其他身份状态不可见，不猜测、不合并。
2. **真实只读仓储/写路径端到端**：S1-A 的 `PostgresCatalogReader`、`PostgresAdminStore.transaction()/flush_data_versions()` 仅有假连接与单元验证；S1-B1 48 项专项覆盖 S1 迁移相关 PostgreSQL 行为，但真实 Business Read 角色权限与只读连接查询仍待 S1-C-B/S2 阶段。
3. **OAuth/Keycloak/OIDC/JWKS/Scope/Client**：未配置、未验证；真实认证链路归 S3 及后续独立授权。
4. **生产 WORM/SIEM 审计**：当前为本地 JSONL 审计；生产保留/不可篡改存储归 S2/S3 独立授权。
5. **UI 旧文案**：`admin/src/dsbit_admin/app.js` 仍可能显示旧 UI 文案（PBK 未冻结/六状态旧文案）；不属于 S1-A/S1-D 本次范围，待后续前端授权同步。
6. **平台差异**：JSONL 审计 POSIX 0700/0600 分支未在 POSIX 实测；当前仅 Windows `icacls` 验证。
7. **隔离测试库生命周期与角色验收记录**：`S1-OPS-02`、`S1-OPS-03` 未执行；隔离测试库 `dsbit_wo03_s1b1_test` 保留，未清理。
8. **外部部署/推送**：业务源码仓库仅本地分支提交，未执行远程 Push/Merge/Deploy；无生产/预生产环境操作；无外部网络开放。
