# WO-MORRISHK-ADMIN-02 Stage 2-A R3 补充修订报告（F-10 恢复期并发写入门禁）

- 日期：2026-12-29（Asia/Shanghai）
- 基线：Stage 2-A R2 固定提交 `b0c2383c703f904518c30826d02ef445328bcad0`（父 `39441be1bfb2ff2ba5e61dd3d2395f0e70abe368`）
- R3 范围：仅新增一个很小的设计补充文件，处理 Reviewer 对 R2 提出的新阻断项 F-10（恢复期间同产品并发写入导致 revision 误判）；不改源码，不建测试表，不开始 Stage 2-B/C
- 当前状态：**Stage 2-A R1 `OWNER_ACCEPTED_WITH_DISCLOSURE`；R2 Reviewer `PASS_WITH_DISCLOSURE`（待 Owner 接受）；F-08/F-09 已解决；R3 待独立复审；F-10 在 R3 修订后仍待复审确认；D2A-01～06 `PENDING_OWNER_DECISION`；Stage 2-B/C `NOT_STARTED`；InnoDB fixture `NOT_GRANTED`；生产/共享 `morris` 写入/迁移 `NOT_GRANTED`；部署及源码仓库推送 `NOT_GRANTED`**

## 1. 对 Reviewer R2 复审结论的登记

- Reviewer 对 R2 固定提交 `b0c2383...` 的结论为 `PASS_WITH_DISCLOSURE`：
  - 固定提交/父提交/文件范围 PASS；
  - F-08 无变化更新及 revision 类型规范 PASS / PASS_WITH_DISCLOSURE；F-08 恢复歧义处理 PASS；
  - F-09 COMMIT 三类结果、不确定提交保留 pending、错误码与前端提示 PASS；
  - F-02/F-06/F-07 历史披露 PASS；
  - R2 SHA-256 独立复算**未完成**（保留披露，R3 不改变该历史记录）。
- R2 仍仅为设计修订交付，不自动改变 Owner 已设定的授权边界；Owner 对 R2 的接受状态以 Owner 后续明确记录为准，本报告不代填。

## 2. F-10 问题与 R3 处置

Reviewer 指出：R2/R1 的恢复逻辑通过当前 revision 是否等于 `before_revision`/`expected_after_revision` 判定 pending 操作的最终状态，隐含前提是“结果不确定后至恢复核对完成前，没有其他操作改变同一产品”。若另一写操作在恢复前修改同一产品并把字段改成 A 的目标/原始状态，恢复可能误判 A 为 committed/failed。

R3 冻结如下保护规则：

1. **按产品 ID 的审计 pending 写入门禁**：只要某产品存在未关闭的 pending（`pending_commit` 尚未被持久化 `committed`/`failed`/`manual_resolution` 关闭，或已标记 `recovery_unresolved`），禁止对该产品发起任何新的写操作，返回 `409 / 40905`、`message = "PENDING_RECOVERY"`；不进入业务事务、不修改产品/搜索表、不新增业务审计。
2. **启动扫描必须先完成，不能跳过**：Admin API 启动/重启后写接口初始处于关闭状态，必须先完成全部保留审计文件（含轮转文件）的扫描与恢复；扫描未完成/失败/审计文件不可读/损坏/恢复锁不可用时，写接口一律 fail-closed 拒绝（`503 / 50302`，`AUDIT_GATE_UNAVAILABLE`），不得默认“没有 pending”。读接口可继续，但不得返回成功写响应。
3. **`recovery_unresolved` 不自动解除阻塞**：必须人工核查并通过显式 `manual_resolution` 持久化记录处理后才解除该产品门禁；重启或再次扫描不得自动解锁。
4. **跨进程串行化**：写请求与恢复扫描都必须先获取按产品 ID 的进程间门锁（本地文件锁/命名互斥锁，不新增数据库字段），再读取审计待处理索引并执行写入/恢复；门锁覆盖 pending 登记至提交结果落审计/恢复完成；进程崩溃时 OS 释放锁，下一次请求重新扫描审计文件看到 pending 后继续阻塞，不能因锁释放而放行。
5. **恢复期间的数据库读取**：恢复程序只在隔离测试库按只读查询当前行并计算 revision；已解决（committed/failed）需持久化追加后才释放门禁；不确定则追加 `recovery_unresolved` 并保持阻塞。

详细规范、错误码和必测项见 `STAGE2A_R3_F10_RECOVERY_WRITE_GATE.md`。

## 3. R3 交付文件

1. `STAGE2A_R3_REVISION_REPORT.md`（本文件）
2. `STAGE2A_R3_F10_RECOVERY_WRITE_GATE.md`：F-10 门禁、启动扫描、unresolved 人工处理、并发锁与必测项
3. `REVIEW_REQUEST.md`（审核包内）：R3 固定审核对象与复审重点

本 R3 为增量补充，不修改原 Stage 2-A、R1、R2 固定包字节；与 R2/R1/R0 冲突处以 R3 为准。

## 4. 保留披露与授权边界

- F-02：PHP 7.4 外部持久化助手仍为设计方案，尚未实现/实测；Stage 2-C 必须通过实际中断/失败注入测试，无法验证则禁用写接口。
- F-06：Stage 1 F-01～F-04 修正尚未进入固定源码提交；F-02 PID 场景仍仅静态检查。
- F-07：原 Stage 2-A 17 项哈希、R2 清单未由 Reviewer 独立复算；R1 5/5 独立复算仅适用于 R1；R3 清单为实施方自校验。
- 授权边界保持不变：
  - D2A-01～06：`PENDING_OWNER_DECISION`（D2A-01 新增默认值仍未批准，新增接口 Blocked）；
  - Stage 2-B/Stage 2-C：`NOT_STARTED` / `BLOCKED`；
  - 创建 InnoDB fixture、API 合同冻结：`NOT_GRANTED`；
  - 生产/共享 `morris` 写入及迁移、部署及源码仓库推送：`NOT_GRANTED`；
  - 产品删除、图片/PDF 写入、品牌/SEO/Datasheet、Stage 3：继续禁止。
- 本 R3 未执行代码修改、数据库查询/写入、fixture 创建或测试运行；仅设计文档补充并送复审。