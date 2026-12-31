# WO-MORRISHK-DSBIT-WO03-S1-B2
## 隔离测试库 PBK NOT NULL 强制约束实施授权申请

- 申请日期： 2026-12-31
- 授权状态： PROPOSED_NOT_APPROVED
- 执行状态： NOT_GRANTED
- 授权对象： WO-03 / S1-B2
- 前置阶段： S1-A、S1-B1 已 OWNER_ACCEPTED_WITH_DISCLOSURE

## 1. 授权依据

- Business API v1 冻结合同：R03 e84940b0b5b98c395b1302c3e30cc76e0cfc9c39
- S1 技术方案：R1 316bd8ecaea396646564a29e55ce8932a39ef7e1
- S1-A 实施：R2 69237f892211a1ed3936ebff4049fc19244018b3，R3 d2602650246c0455ad6004159d7d78b5a7b511e4
- S1-A 运行手册同步：35a8e8c6fe96869fb3b886d0abaa67945f903160
- S1-B1 执行报告：Owner 已于 2026-12-31 接受，状态 OWNER_ACCEPTED_WITH_DISCLOSURE
- S1-B1 隔离库：dsbit_wo03_s1b1_test
- S1-B1 门禁评估：allowed=true，仅代表就绪，不构成 B2 授权。

## 2. 本次申请目标

在已完成 S1-B1 的专用隔离测试库中执行：

- 0004B_s1_pbk_enforce.sql

将：

- products.product_business_key

从 nullable 收紧为 NOT NULL，完成数据库约束验证和迁移后终检。

本阶段只验证隔离测试库的数据库约束，不对外开放 Business Read，不改变生产或预发环境。

## 3. 申请授权范围

### S1-B2-A：执行前检查

- 确认目标数据库严格为 dsbit_wo03_s1b1_test。
- 确认执行角色为 dsbit_wo03_s1b1_owner。
- 确认连接不是 dsbit_admin_local、生产库或预发库。
- 执行迁移前 preflight。
- 检查 PBK NULL、重复、格式违规及相关约束、索引、触发器。
- 确认 S1-B1 交付的 PBK 回填结果仍满足 0 NULL / 0 duplicate / 0 invalid。
- 保存执行前 catalog 与数据指纹。

### S1-B2-B：执行 0004B

仅在上述检查全部通过后：

- 执行固定基线中的 0004B_s1_pbk_enforce.sql。
- 将 products.product_business_key 设置为 NOT NULL。
- 验证数据库实际约束和现有保护结构。
- 不修改其他业务表或无关字段。

### S1-B2-C：迁移后终检

- 确认 PBK 列 is_nullable=NO。
- 检查所有产品 PBK 均非 NULL、格式合法且唯一。
- 验证不可变约束、INSERT 必填触发器、CHECK 与唯一索引仍存在且有效。
- 验证 data_version、版本归档和软 unlink 相关结构未被破坏。
- 重跑适用的 S1 PostgreSQL 专项验证。
- 输出执行日志、对象检查、数据检查、SHA-256 清单及最终状态报告。

## 4. 失败处理和回滚边界

三个 rollback 脚本 0004A、0005、0004B 均为无条件 fail-closed。

因此：

- 不得将 rollback 脚本作为常规失败恢复手段。
- 迁移失败、检查失败、目标数据库或角色不匹配时立即停止。
- 不得删除 PBK、触发器、CHECK、唯一索引或其他保护结构。
- 不得强制恢复迁移前快照。
- 不得通过手工 DDL/DML 绕过迁移约束。
- 保留隔离库现场、原始日志和指纹，记录 FAILED_STOPPED。
- 后续恢复必须另行提交 Owner 授权申请。

## 5. 明确禁止事项

本次授权不包含：

- 创建、配置、测试 dsbit_business_read。
- 创建或修改任何 ACL、只读角色或数据库连接配置。
- 设置或验证 DSBIT_V1_READ_DATABASE_URL。
- 执行 S1-C 的只读角色权限测试。
- 修改 OAuth、Keycloak、JWKS、Client、Scope、Secret。
- 修改 Morrishk 源码、v4 Business API 或其他未授权源码。
- 对 dsbit_admin_local 执行 DDL、DML、回填或修复。
- 连接生产、预发或其他业务数据库。
- 上传 PDF、触发解析、修改 Parser Run、Artifact、Evidence 或 Formal 数据。
- 部署、外部暴露、远程 Push、Merge。
- 启动 S1-C、S1-D 或 S2～S5。

## 6. 执行交付物

Agent 应提交：

- 01_preflight_before_0004B.json
- 02_target_database_role_check.txt
- 03_0004B_execute_log.txt
- 04_pbk_not_null_verification.json
- 05_constraint_index_trigger_verification.json
- 06_s1_post_b2_validation.json
- 07_catalog_data_fingerprint.txt
- 08_execution_boundary_report.md
- 09_SHA256SUMS.txt
- REVIEW_REQUEST.md

执行报告必须明确区分：

- 实际执行成功；
- 检查通过；
- 未执行事项；
- 失败或未验证事项。

不得将 allowed=true、静态检查通过或 dry-run 结果表述为迁移已执行成功。

## 7. 完成判定

只有同时满足以下条件，才可提交 Owner 复核：

- 目标数据库和执行角色核验通过；
- 迁移前 preflight 无违规；
- 0004B 实际执行成功；
- PBK NOT NULL 已由 PostgreSQL 元数据确认；
- PBK 完整性及既有保护结构验证通过；
- S1-B2 适用的 PostgreSQL 验证通过；
- 证据文件与 SHA-256 清单齐全；
- 未突破授权范围。

执行完成状态只能登记为：

- COMPLETED_PENDING_OWNER_REVIEW

Owner 接受状态保持 PENDING，不得由 Agent 自行登记接受。

## 8. 待 Owner 明确授权

当前申请：

- S1-B2 = PROPOSED_NOT_APPROVED

请 Owner 明确回复：

- S1-B2：GRANTED

或：

- S1-B2：NOT_GRANTED

在收到明确 GRANTED 前，不得执行 0004B 或任何 S1-B2 数据库变更。

## 9. 后续阶段状态

| 阶段 | 当前状态 |
|---|---|
| S1-A | OWNER_ACCEPTED_WITH_DISCLOSURE |
| S1-B1 | OWNER_ACCEPTED_WITH_DISCLOSURE |
| S1-B2 | NOT_GRANTED（本申请待确认） |
| S1-C | NOT_GRANTED |
| S1-D | NOT_GRANTED |
| S2～S5 | NOT_GRANTED |

本申请仅请求 S1-B2 授权，不构成 S1-C 或后续阶段授权。
