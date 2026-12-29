# WO-MORRISHK-ADMIN-02 Stage 2-A R2 独立复审请求

- 请求日期：2026-12-29（Asia/Shanghai）
- 复审对象：Stage 2-A R2 小修订（修复 R1 阻断项 F-08、F-09，并固定 revision 类型规范）
- 审核仓库分支：`review/20261229-wo-morrishk-admin-02-stage2a-r2`
- 审核包父提交：`39441be1bfb2ff2ba5e61dd3d2395f0e70abe368`（Stage 2-A R1 固定提交；本提交应恰好领先 1 个提交）
- 原基线：Stage 2-A 原包 `bda7870e49c866115dfc346eaae87971c4ebf09d`；Stage 1 审核包 `887e4cb894a8477a17afba937d92c58027dc5cbf`；源码固定提交 `5631c958bcb8467c4ccdeb7e4db99d76f7f446f5`
- Owner 对 R1 的已记录状态：`OWNER_ACCEPTED_WITH_DISCLOSURE`（接受设计修订，不代表批准 Stage 2-B/C 实施）
- 当前状态：**R2 待独立复审；Stage 2-B `NOT_STARTED`；Stage 2-C `NOT_STARTED/BLOCKED`；D2A-01～06 `PENDING_OWNER_DECISION`；创建 InnoDB fixture `NOT_GRANTED`；生产/共享 `morris` 写入/迁移 `NOT_GRANTED`；部署及源码仓库推送 `NOT_GRANTED`**

## 1. 本 R2 包内容

本 R2 为增量小修订，不修改原 Stage 2-A（`bda7870...`）或 R1（`39441be...`）固定包；R2 目录包含：

| 文件 | 说明 |
| --- | --- |
| `STAGE2A_R2_REVISION_REPORT.md` | R2 修订报告、Owner/Reviewer 结论登记、保留披露与授权矩阵 |
| `STAGE2A_R2_F08_F09_TECHNICAL_REVISIONS.md` | F-08/F-09 规范修订、revision 类型规范化、错误码和必测项 |
| `SHA256SUMS.txt` | 上述 2 份文档的 SHA-256 清单 |
| `PACKET_SHA256SUMS.txt` | 包含 `REVIEW_REQUEST.md`、`SHA256SUMS.txt` 与 2 份文档的总清单 |

## 2. F-08 修订摘要

1. **禁止无变化更新**：事务内锁定当前行，按服务端规范化值比较可编辑字段（`SmallCat/Mid/Description/Quantity/UnitPrice`）；所有提交字段均无变化时返回 HTTP 422 / `42202`，`message="NO_CHANGES"`，不写产品/搜索表、不写 pending/committed/failed 审计。
2. **防御性恢复规则**：若历史/异常 update pending 中出现 `before_revision === expected_after_revision`，恢复一律追加 `recovery_unresolved`（`reason="revision_ambiguous_no_change"`），不得自动判定 committed/failed。
3. **固定 revision 类型规范**：20 字段固定顺序；所有非 NULL 值写 JSON 字符串（不写 JSON number/float），NULL 写 JSON null；整数按严格十进制字符串（无前导零、非负/有符号按 schema）；`UnitPrice` 固定 5 位小数精确字符串；字符串按数据库 UTF-8 原样保留（NULL 与空串区分）；紧凑 JSON + `JSON_UNESCAPED_UNICODE|JSON_UNESCAPED_SLASHES|JSON_THROW_ON_ERROR`；`sha256-<64位小写hex>`；`expected_after_revision` 由服务端事务内计算，写入后从数据库重读校验一致。

## 3. F-09 修订摘要

将 `COMMIT` 结果分为三类，不再把客户端未收到成功响应等同于未提交：

| 提交结果 | 审计处理 | API 响应 |
| --- | --- | --- |
| 明确成功 | 追加 `committed`（追加失败则告警并保留 pending） | 201/200 |
| 明确确认未提交（COMMIT 发出前失败/已确认回滚/数据库明确拒绝且确认未提交） | 追加 `failed` | 非 2xx（按原错误） |
| 连接中断/超时/无响应/任何无法确认是否生效的不确定结果 | **保留 `pending_commit`，绝不追加 `failed` 或 `committed`**；交由恢复扫描按 before/after revision 核对；仍不能确定则 `recovery_unresolved` | **503 / `50301`，`COMMIT_RESULT_UNKNOWN`** |

已明确：不确定提交不得尝试在异常连接上 `ROLLBACK` 后写 failed；恢复只读业务表、只追加审计，不访问 `morris`。

## 4. 保留披露

- F-02：PHP 7.4 外部持久化助手仍为设计方案，尚未实现/实测；`.NET FileStream WriteThrough + Flush(true)` 不等于已证明当前 Windows/文件系统/运行账户下的持久化行为；Stage 2-C 必须通过实际中断/失败注入测试，无法验证即禁用写接口。
- F-06：Stage 1 F-01～F-04 修正尚未进入固定源码提交；F-02 PID 失败场景仍仅静态检查。
- F-07：原 Stage 2-A 17 项哈希未由 Reviewer 独立复算；R1 5/5 独立复算通过仅记于 R1；R2 清单为实施方自校验，未预称 Reviewer 复算。
- 本 R2 未执行代码修改、数据库查询/写入、fixture 创建或测试运行；仅设计文档修订。

## 5. 时间顺序与边界

- 先取得 Reviewer 对 R1 的复审意见（F-08/F-09 阻断）与 Owner 对 R1 的 `OWNER_ACCEPTED_WITH_DISCLOSURE` 裁定，再完成本 R2 修订，随后请求独立复审；不冒称修订前已获 R2 复审通过。
- 本 R2 不代替 Owner 对 D2A-01～06 的最终裁定；不构成 Stage 2-B/C 或 fixture 创建授权。
- 仍禁止：Stage 2-B/C 未授权实施、产品删除、生产/共享 `morris` 连接/写入/DDL/迁移/引擎转换、生产部署、真实数据导入、品牌/SEO/Datasheet 字段、图片/PDF 上传替换、Business API/Ds Bit/OAuth 变更、未经额外授权的源码远程推送/合并、Stage 3。

## 6. 建议复审重点

1. F-08 无变化更新是否正确阻断且不产生审计；恢复对 `before == after` 是否严格 unresolved；revision canonicalization 是否对 PHP/PDO 类型差异完全确定、是否覆盖 NULL/空串/小数/NULL 字段/UTF-8/JSON 编码失败。
2. F-09 提交结果分类是否覆盖成功、明确未提交、不确定提交；不确定提交是否绝不写 failed/committed 且保留 pending；HTTP 503/`50301` 与恢复逻辑是否一致；是否存在恢复不可达或误判路径。
3. 是否与 R1 锁/fixture/search 索引/分页范围冲突；是否未越界进入实现、fixture 创建、Stage 2-B/C。
4. 保留披露（F-02/F-06/F-07）是否完整。

请给出 R2 复审结论（`PASS` / `PASS_WITH_DISCLOSURE` / `FAIL`）及是否仍存在 Stage 2-C 阻断项。