# WO-MORRISHK-ADMIN-02 Stage 2-A R3 独立复审请求

- 请求日期：2026-12-29（Asia/Shanghai）
- 复审对象：Stage 2-A R3 补充修订（处理 R2 复审新发现的 F-10：恢复期间同产品并发写入导致 revision 误判）
- 审核仓库分支：`review/20261229-wo-morrishk-admin-02-stage2a-r3`
- 审核包父提交：`b0c2383c703f904518c30826d02ef445328bcad0`（Stage 2-A R2 固定提交；本提交应恰好领先 1 个提交）
- 更早基线：R1 `39441be1bfb2ff2ba5e61dd3d2395f0e70abe368`；原 Stage 2-A `bda7870e49c866115dfc346eaae87971c4ebf09d`；Stage 1 审核包 `887e4cb894a8477a17afba937d92c58027dc5cbf`；源码固定提交 `5631c958bcb8467c4ccdeb7e4db99d76f7f446f5`
- 状态：**R3 待独立复审；F-08、F-09 按 R2 Reviewer 结论已解决；F-10 Stage 2-C 阻断项由本 R3 补充；R2 为 `PASS_WITH_DISCLOSURE` 待 Owner 接受；D2A-01～06 `PENDING_OWNER_DECISION`；Stage 2-B/C `NOT_STARTED`；InnoDB fixture `NOT_GRANTED`；生产/共享 `morris` 写入及迁移 `NOT_GRANTED`；部署及源码推送 `NOT_GRANTED`**

## 1. 本 R3 包内容

本 R3 为增量小补充，不修改原 Stage 2-A / R1 / R2 固定包字节；目录包含：

| 文件 | 说明 |
| --- | --- |
| `STAGE2A_R3_REVISION_REPORT.md` | R3 修订报告、Reviewer R2 结论登记、保留披露与授权边界 |
| `STAGE2A_R3_F10_RECOVERY_WRITE_GATE.md` | F-10 产品级 pending 写入门禁、启动扫描、unresolved 人工处理、串行化协议与必测项 |
| `SHA256SUMS.txt` | 上述 2 份文档的 SHA-256 清单 |
| `PACKET_SHA256SUMS.txt` | 包含 `REVIEW_REQUEST.md`、`SHA256SUMS.txt` 与 2 份文档的总清单 |

## 2. F-10 修订摘要

1. **产品级 pending 写入门禁**：全部保留审计文件（活动 + 轮转）中，任一 `product_id` 存在未关闭 `pending_commit`（无持久化 committed/failed/manual_resolution）或 `recovery_unresolved`（无 manual_resolution）时，对该产品的任何写请求返回 `409 / 40905 PENDING_RECOVERY`，不进入事务、不修改业务表、不新增业务审计。
2. **启动扫描必须在写接口开放前完成**：重启后写接口初始关闭；完成审计初始化、全局恢复锁、全量保留审计文件扫描与 pending 恢复核对后才开放；扫描未完成/审计不可读/损坏/恢复锁不可用时写请求 `503 / 50302 AUDIT_GATE_UNAVAILABLE`；不得因重启/内存空/文件暂时不可读默认无 pending。
3. **`recovery_unresolved` 不自动解除阻塞**：重启、再次扫描不得解锁；仅人工核查后持久化 `manual_resolution`（含 operation_id、resolved_as、operator、reason）才解除；禁止通过 HTTP 解锁或改写/删除原始审计记录。
4. **跨进程产品门锁串行化**：写请求与恢复扫描均获取产品 ID 进程间门锁（本地文件锁/命名互斥锁，不新增数据库字段）；锁只用于串行化，pending 状态最终以审计扫描为准；锁超时 fail-closed 不绕过；进程崩溃释放锁后，下一次请求仍需扫描审计看到 pending 而继续阻塞。
5. **保留期/轮转保护**：活动 + 所有轮转保留文件都参与门禁扫描；含未关闭 pending/unresolved 的文件/记录不得被清理删除；不得以轮转/过期为理由放行写入。
6. **错误码补充**：`409/40905 PENDING_RECOVERY`、`503/50302 AUDIT_GATE_UNAVAILABLE`；原有 `422/42202 NO_CHANGES`、`503/50301 COMMIT_RESULT_UNKNOWN` 等保持不变；合同仍为 `PROPOSED_NOT_FROZEN`。
7. **必测项**：新增 12 项，包括 A 提交结果未知后 B 被 409/40905 拒绝、A 恢复后 B 才能继续、构造 F-10 改回 before/after 被门禁阻止、服务重启不丢门禁、审计不可读 fail-closed、unresolved 人工解除、并发同产品串行化、create pending 阻塞后续 update、轮转文件覆盖、恢复追加失败保留阻塞、锁超时 fail-closed、DB 行数/内容不变验证。

## 3. 保留披露

- F-02：PHP 7.4 外部持久化助手仍为设计方案，尚未实现/实测；Stage 2-C 必须通过实际中断/失败注入测试，无法验证即禁用写接口。
- F-06：Stage 1 F-01～F-04 修正尚未进入固定源码提交；F-02 PID 场景仍仅静态检查。
- F-07：原 Stage 2-A 17 项哈希、R2 清单未由 Reviewer 独立复算；R1 5/5 独立复算仅适用于 R1；R3 清单为实施方自校验。
- 本 R3 未执行代码修改、数据库查询/写入、fixture 创建或测试运行。

## 4. 时间顺序与边界

- 先取得 Reviewer 对 R2 的 `PASS_WITH_DISCLOSURE` 与 F-10 新阻断意见，再完成 R3 设计补充，随后请求独立复审；不冒称修订前已获 R3 通过。
- R3 不构成 Owner 对 D2A-01～06 或 R2/R3 的裁定，不改变授权边界：Stage 2-B/C 不启动、InnoDB fixture 不创建、API 合同不冻结、生产/共享 `morris` 禁止写入/DDL/迁移/引擎转换、部署与源码仓库推送不执行。
- 仍禁止：产品删除、真实数据导入、品牌/SEO/Datasheet 字段、图片/PDF 上传替换、Business API/Ds Bit/OAuth 变更、未经额外授权的源码远程推送/合并、Stage 3。

## 5. 建议复审重点

1. 产品级 pending 门禁是否覆盖 update 与 create 产生的 pending，是否真正阻断 F-10 中 B 修改同一产品的所有可能路径；unresolved 是否只能人工解除。
2. 启动扫描/运行期门禁在重启、审计不可读、损坏、轮转、恢复锁竞争、追加失败时是否严格 fail-closed，不退回“无 pending”默认。
3. 产品门锁与审计事实来源的边界是否清楚：锁超时/残留不绕过门禁；恢复与正常写入是否可能交错。
4. 错误码 409/40905、503/50302 与既有错误码/API 合同是否一致；必测项是否覆盖 Reviewer 要求的两项核心测试及所有异常路径。
5. 是否保持最小修订范围、未越界进入实现/测试/fixture/Stage 2-B/C。

请给出 R3 复审结论（`PASS` / `PASS_WITH_DISCLOSURE` / `FAIL`）及是否仍存在 Stage 2-C 阻断项。