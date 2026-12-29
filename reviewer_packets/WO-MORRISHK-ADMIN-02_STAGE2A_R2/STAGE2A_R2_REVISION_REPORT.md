# WO-MORRISHK-ADMIN-02 Stage 2-A R2 修订报告（F-08 / F-09）

- 日期：2026-12-29（Asia/Shanghai）
- 关联基线：Stage 2-A R1 固定提交 `39441be1bfb2ff2ba5e61dd3d2395f0e70abe368`（父 `bda7870e49c866115dfc346eaae87971c4ebf09d`）
- R2 范围：仅设计文档小修订，修复 Reviewer 对 R1 提出的阻断项 F-08、F-09，并固定 revision 的 PHP/MySQL 类型规范化规则；不修改任何既有固定审核包，不写源码，不建测试表，不开始 Stage 2-B/C
- 当前状态：**Stage 2-A R1 `OWNER_ACCEPTED_WITH_DISCLOSURE`；R2 待独立复审；Stage 2-B `NOT_STARTED`；Stage 2-C `NOT_STARTED/BLOCKED`；D2A-01～06 仍为 `PENDING_OWNER_DECISION`；创建 InnoDB fixture `NOT_GRANTED`；生产/共享 `morris` 写入及迁移 `NOT_GRANTED`；部署及源码仓库推送 `NOT_GRANTED`**

## 1. 对 Owner 裁定与 Reviewer 复审结论的登记

### 1.1 Owner 裁定（按 Owner 消息原文登记）

- 对象：WO-MORRISHK-ADMIN-02 Stage 2-A R1 设计修订交付
- 审核仓库：`esanwu-bot/morrishk-site-upgrade-review`
- 固定提交：`39441be1bfb2ff2ba5e61dd3d2395f0e70abe368`
- Owner 状态：`OWNER_ACCEPTED_WITH_DISCLOSURE`
- Reviewer 结论：`PASS_WITH_DISCLOSURE`
- R1 自身 SHA-256：Reviewer 独立复算 **5/5 PASS**
- 明确限制：接受 R1 只是接受设计修订，不代表批准 Stage 2-B/C 实施；D2A-01～06 仍待 Owner 单独裁定；API 合同冻结、InnoDB fixture 创建、生产/共享 `morris` 写入和迁移、部署及源码仓库推送均为 `NOT_GRANTED`。

### 1.2 保留事项（继续保留披露）

1. 原 Stage 2-A（`bda7870...`）17 项哈希未由 Reviewer 独立复算；R1 5/5 独立复算通过不追溯改变该历史披露。
2. Stage 1 F-01～F-04 修正尚未进入固定源码提交；仍为本地工作区内容（`start_all.ps1` 仍未跟踪）；后续 Stage 2 源码提交必须显式纳入或单独形成安全修正提交，并绑定父提交、文件差异和测试证据。F-02 PID 查询失败场景测试仍为静态检查，不冒称运行态模拟。
3. PHP 7.4 外部持久化助手仍是 R1 设计方案，尚未实现、尚未实测；外部助手（`.NET FileStream WriteThrough + Flush(true)`）的设计要求不等于已验证当前 Windows/文件系统/运行账户环境下的持久化行为，Stage 2-C 需通过实际中断/失败注入测试，无法验证则禁用写接口。
4. F-08、F-09 为 Stage 2-C 阻断项，由本 R2 修复。
5. R2 包 SHA-256 清单为实施方自校验，未预称 Reviewer 已复算。

## 2. R2 对 F-08、F-09 的修复摘要

### 2.1 F-08：禁止无变化更新 + revision 恢复歧义

1. **禁止无变化更新**：编辑事务内先锁定当前行并比较可编辑字段的目标值与当前值；若没有任何实际变化，直接返回 `422 / 42202`，`message = "NO_CHANGES"`，不执行 UPDATE、不写 `pending_commit`、不写搜索索引、不产生业务审计记录。
2. **恢复状态机防御规则**：若审计恢复仍遇到 `before_revision == expected_after_revision` 的 update pending 记录，一律标记 `recovery_unresolved`（原因 `revision_ambiguous_no_change`），不得自动判定 committed 或 failed。
3. **固定 revision 类型规范化**：逐字段规定 PHP/PDO 返回值到 canonical JSON 的转换（所有非 NULL 字段统一为 JSON 字符串，NULL 为 JSON null，整数按十进制无前导零字符串，`UnitPrice` 固定 5 位小数，字符串原样保留；固定字段顺序、UTF-8 紧凑 JSON、SHA-256 小写 hex，前缀 `sha256-`），避免 PDO 返回 int/string 差异导致不同 revision。
4. 新增操作（create）保持 `before_revision=null`；若 create pending 出现非 null before_revision，恢复直接标记 `recovery_unresolved`，不自动推断。

### 2.2 F-09：COMMIT 结果不确定时不得追加 failed

1. 重写提交结果分类：
   - `COMMIT` 明确成功 → 追加 `committed`；
   - 明确确认事务未提交（且未发送 COMMIT 或数据库明确拒绝且确认回滚）→ 追加 `failed`；
   - 连接中断/超时/无响应/任何无法确认 COMMIT 是否生效的情况 → **保留 `pending_commit`，绝不追加 `failed`**，交给恢复程序核对 revision 后确定；仍无法确定则 `recovery_unresolved`。
2. 不确定提交的 HTTP 响应：新增 `503 / 50301`，`message = "COMMIT_RESULT_UNKNOWN"`，指示客户端查询详情/等待恢复，不返回成功、不误报失败落库。
3. 恢复程序遵守“已存在 `failed` 即视为关闭”的规则，但只有确认未提交才允许写 `failed`；对不确定提交保留 pending，使恢复逻辑始终可达。
4. 增加 Stage 2-C 失败注入测试：模拟“数据库实际已提交但客户端收到连接中断”、模拟“提交前失败且回滚确认”、模拟“连接不确定且恢复仍不确定”等场景。

## 3. R2 交付文件

1. `STAGE2A_R2_REVISION_REPORT.md`（本文件）
2. `STAGE2A_R2_F08_F09_TECHNICAL_REVISIONS.md`：F-08/F-09 与 revision 类型规范、合同错误码和必测项
3. `REVIEW_REQUEST.md`（审核包内）：R2 固定审核对象与复审重点

R2 与 R1 原文档冲突时，以 R2 为准；原 Stage 2-A 和 R1 固定审核包字节不变。

## 4. 阶段与授权矩阵（按 Owner 最新裁定保持不变）

| 事项 | 状态 |
| --- | --- |
| Stage 2-A R1 设计交付 `39441be...` | `OWNER_ACCEPTED_WITH_DISCLOSURE`；Reviewer `PASS_WITH_DISCLOSURE`；R1 SHA-256 5/5 独立复算通过 |
| Stage 2-A R2（F-08/F-09 小修订） | 本次提交独立复审；不改变下表的未授权事项 |
| D2A-01～06 | `PENDING_OWNER_DECISION` |
| Stage 2-B 只读产品管理 | `NOT_STARTED` |
| Stage 2-C 新增/编辑 | `NOT_STARTED` / `BLOCKED`（F-08/F-09 修订待复审；D2A 决策、合同冻结、fixture 均未完成） |
| API 合同冻结 | `NOT_GRANTED` |
| 创建 InnoDB fixture | `NOT_GRANTED` |
| 生产/共享 `morris` 写入及迁移（DDL/INSERT/UPDATE/DELETE/引擎转换） | `NOT_GRANTED` |
| 部署及源码仓库推送 | `NOT_GRANTED` |
| 产品删除、图片/PDF 写入、品牌/SEO/Datasheet、Stage 3 | 继续禁止 |

## 5. 响应 Owner 下一步建议

- Owner/Reviewer 建议先单独裁定 D2A-01～06，并将 Stage 2-B 只读开发与 Stage 2-C 的 F-08/F-09 修订分开推进。
- 本 R2 完成 F-08/F-09 设计修订，不自行启动 Stage 2-B/C，不自行创建 fixture 或修改源码；等待 Owner 对 R2 的复审与后续明确授权。
- D2A-01 仍保持撤回 `InStock=0`/`IsPut=0` 暂定默认值；Owner 最终裁定前不开放新增产品编码。