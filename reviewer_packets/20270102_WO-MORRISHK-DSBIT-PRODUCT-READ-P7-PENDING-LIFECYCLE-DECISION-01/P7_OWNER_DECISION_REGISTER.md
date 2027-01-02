# P7 Owner 决策登记表 — Pending → Confirmed 生命周期

> 修订记录：
> - REV1（2027-01-02，初次交付）：仅列待决事项，全部保持 `NOT_DECIDED`/`OPEN`/`NOT_GRANTED`。
> - REV2（2027-01-02，Owner 复核后登记）：按 Owner 复核意见修正 P7-D6 状态登记（S1 已由 P5/P6 决定并继续生效；S2 未批准），并登记 Owner 对 P7-D1～D10 的正式决定及验收结论。本修订不重跑 P7 分析、不改变设计结论。
>
> 说明：本登记表记录 Owner 决定，**仍不构成任何实现、数据操作、Schema 变更、服务操作或业务仓库 Git 写授权**；任何实施需另立工单并逐项授权。

## 1. 继承的既有决定（已生效）

| 编号 | 决定 | 状态 |
|---|---|---|
| INH-1 | P5 U-1 Option A：保留冲突路径 fail-closed 空 HTTP 500；不修改 `product.read v4`；不新增 409/错误码；空 500 非契约响应；底层冲突根因未修复 | `OWNER_DECIDED`（P5，2027-01-02） |
| INH-2 | P6 方案 D：维持 P5 Option A 现状，采取监控与治理方向；不授权监控代码/基础设施实施；不清理 WP04 合成夹具；不修改读取逻辑、v4 契约或 Schema；真实数据重复 `NOT_VERIFIED`、真实数据访问 `NOT_GRANTED`；A/B/C 变更均未获实施授权 | `OWNER_DECIDED`（P6，2027-01-02） |
| INH-3 | 真实业务/生产数据重复情况 `NOT_VERIFIED`；真实数据访问 `NOT_GRANTED` | 持续有效 |
| INH-4 | 审核仓推送按 Owner 指示“送审”执行；反馈/交付文档超过 3 份时自动送审（2027-01-02 规则）；业务仓库推送、PR/合并、代码/DB/服务变更仍不在自动授权内 | 持续有效 |

## 2. P7 决策事项与 Owner 决定（2027-01-02 复核登记）

| 编号 | 决策事项 | Owner 决定 | 状态 | 备注 |
|---|---|---|---|---|
| **P7-D1** | pending 记录转正后旧 pending 行的生命周期策略 | **D：暂不决定，维持 P6 方案 D**；暂不选择 A、B、C，不要求马上解决生命周期问题；继续维持当前 fail-closed 行为；不为恢复合成夹具对应的读取结果而擅自删除记录或修改查询 | **`OWNER_DECIDED`** | 后续如确有业务需求，再依据明确业务需求另立完整实施工单 |
| **P7-D2** | 若选 A：删除时机与事务边界 | 暂不决定（未选择 A） | **`NOT_APPLICABLE_YET`** | 仅在选择 A 时适用 |
| **P7-D3** | 若选 A：旧 pending 审计线索留存位置与期限 | 暂不决定（未选择 A） | **`NOT_APPLICABLE_YET`** | 仅在选择 A 时适用 |
| **P7-D4** | 若选 B：如何避免历史 pending 被误判为当前有效记录 | 暂不决定（未选择 B） | **`NOT_APPLICABLE_YET`** | 仅在选择 B 时适用 |
| **P7-D5** | 若选 C：状态语义与状态机、存量回填、读取过滤、迁移与回滚 | 暂不决定（未选择 C） | **`NOT_APPLICABLE_YET`** | 仅在选择 C 时适用 |
| **P7-D6** | 两表并存时的业务语义 | **S1：始终 fail-closed，沿用 P5 U-1 Option A 与 P6 方案 D 的已生效决定；不批准任何 S2 例外** | **`OWNER_DECIDED`**（S1）；**`NOT_GRANTED`/`NOT_APPROVED`**（S2） | **状态登记修正（REV2）**：REV1 将 D6 整项标为 `NOT_DECIDED` 不准确；S1 已由 P5/P6 确认并继续生效，S2 尚未批准任何例外 |
| **P7-D7** | 若设并存例外：例外条件与对外行为 | 不批准任何 S2 例外 | **`NOT_GRANTED`** | 例外未定义、未批准、未实现 |
| **P7-D8** | 后续是否授权修改读取逻辑、`product.read v4` 契约、Schema/迁移/测试 | 不授权 | **`NOT_GRANTED`** | 与 P6 方案 D 一致 |
| **P7-D9** | 后续是否授权访问真实业务/生产数据（只读） | 不授权 | **`NOT_GRANTED`** | 与 P6 真实数据边界一致 |
| **P7-D10** | 是否授权针对 A/B/C 任一方案开展后续设计或实施工单 | 暂不授权 | **`NOT_GRANTED`** | 不自动启动 P8，也不授权任何 A/B/C 实施 |

## 3. 验收状态（2027-01-02）

| 项 | 内容 |
|---|---|
| 工单 | `WO-MORRISHK-DSBIT-PRODUCT-READ-P7-PENDING-LIFECYCLE-DECISION-01` |
| 审核提交（初审） | `1b66040724e602930853a0cc8e0e5610088bfc41`（审核分支 `review/20270102-wo-morrishk-dsbit-product-read-p7-pending-lifecycle-decision-01`，父 P6 `d539919`） |
| 技术复核 | `PASS_WITH_DISCLOSURE` |
| Owner 验收 | **`OWNER_ACCEPTED_WITH_DISCLOSURE`**；P7 接受并关闭 |
| 复核披露项 | ① P7-D6 状态登记修正（本表 REV2）；② 执行报告推送时间阶段表述补充（见 `P7_EXECUTION_REPORT.md` REV2 补充说明）；③ SHA256SUMS 由执行方逐项校验，Owner 未独立重算全部文件哈希 |
| 后续边界 | 不清理 WP04 合成夹具；不修改 Ds Bit 业务代码、读取逻辑或 v4 契约；不修改数据库、Schema 或索引；不访问真实业务/生产数据；不触碰 PID `78144`；不自动启动 P8，不授权任何 A/B/C 实施；建议到此暂停本产品读取链路生命周期改造 |

## 4. 不涉及决策的已确认事实（供参考）

- 当前隔离测试库唯一跨表重叠为 WP04 合成夹具 `WP04_DOC_AMBIGUOUS`（`pending_reasons=["SYNTHETIC_AMBIGUITY_FIXTURE"]`），非真实业务数据（P6）。
- 当前读取实现：两表并存同一 `document_id` → 2 行 → `ProductReadAmbiguityError` → 空 500 → BFF 502；其余情况 200/403(b) 不变（P5/P6）。
- 现有 Schema 无 lifecycle/取代状态列、无跨表约束/触发器；`product_identities` 无 `pbk1` 唯一约束（设计使然，Stage A §2.5）。
- 仓库内未发现 pending→confirmed 的生产写入/提升实现；真实转换流程 `NOT_VERIFIED`。

## 5. 登记规则

1. 本表状态仅在 Owner 明确书面决定后更新；更新须注明决定日期与依据来源，不得倒签或推断。
2. 任何方案获批均需另立工单明确实施边界（代码/Schema/DB/服务/Git 授权分项），不得以本设计交付替代实施授权。
3. 未决/未适用/未授权项不得在后续文档中被表述为已决定或已批准。
