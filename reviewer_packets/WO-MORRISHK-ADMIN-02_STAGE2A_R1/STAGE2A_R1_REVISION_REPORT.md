# WO-MORRISHK-ADMIN-02 Stage 2-A R1 复核响应与修订报告

- 日期：2026-12-29（Asia/Shanghai）
- 关联固定审核对象：Stage 2-A 原审核包提交 `bda7870e49c866115dfc346eaae87971c4ebf09d`（父提交 `887e4cb894a8477a17afba937d92c58027dc5cbf`）
- 原 Stage 2-A 状态：Reviewer `PASS_WITH_DISCLOSURE`（初步/文档审查结论，非 Owner 验收，不等于 API 合同冻结或 Stage 2-C 授权）
- R1 范围：仅修订 Stage 2-A 设计文档与审核材料，不修改 `bda7870...` 固定审核包，不修改源码，不创建测试表，不进入 Stage 2-B/C
- 状态：**R1 修订待独立 Reviewer 复审；Stage 2-B 暂不开始；Stage 2-C 暂不开始；生产/共享 `morris` 写入继续 `NOT_GRANTED`**

## 1. 对 Reviewer 结论的吸收方式

Reviewer 确认提交结构、文件范围、产品 20 字段盘点、旧写逻辑风险、MyISAM/事务限制以及整体设计方向；结论为 `PASS_WITH_DISCLOSURE`。本 R1 不把该结论写成无条件 PASS，也不把 Reviewer 对 D2A-01～06 的建议写成 Owner 最终裁定。

本 R1 对指定 findings 作如下处理：

| Finding | 严重级别 | R1 处置 | 落点 |
| --- | --- | --- | --- |
| F-01 MySQL 5.7 命名锁长度可能超过 64 字符 | MEDIUM | 已修订锁名规范为 49 字符（`mka_purl_` + 40 位 SHA-1），并加入 MySQL 5.7.26 真实集成测试要求 | `STAGE2A_R1_TECHNICAL_REVISIONS.md` §2 |
| F-02 PHP 7.4 不提供原生 `fsync()` | MEDIUM | 已确认本地环境为 PHP 7.4.3、`fsync=no`；冻结持久化适配器与 fail-closed 策略，不再假设原生 `fsync`，禁止静默降级为仅 `fflush` | 同上 §3 |
| F-03 搜索索引缺失处理策略未冻结 | MEDIUM | 采纳 Reviewer 建议：唯一冻结为“同事务补建并记录异常/告警”；重复索引或关键字段不一致时拒绝修改并返回 409/40902，不自动覆盖未知状态 | 同上 §4 |
| F-04 JSONL 预写与数据库提交之间崩溃窗口 | MEDIUM | 补充 `pending_commit` 恢复机制：记录前后 revision 与 operation_id；启动/恢复扫描按数据库现状核对；可确认的补记 committed/failed，无法判断的标记待人工核查 | 同上 §5 |
| F-05 千万级表分页与 collation 差异 | LOW | 保留分页上限；新增 Stage 2-B 查询计划/响应时间证据要求；fixture 三张产品表 collation 统一改为与现库一致的 `utf8_general_ci`，并新增大小写/尾随空格/排序/前缀查询测试要求 | 同上 §6、`STAGE2A_R1_FIELD_RULES_AMENDMENT.md` §3 |
| F-06 Stage 1 安全修正尚未进入固定源码提交 | GOVERNANCE DISCLOSURE | 保留披露并明确后续处理路径：在 Stage 2 源码提交中显式纳入或单独安全修正提交；F-02 PID 测试仍仅为静态检查，不冒称运行态验证 | 本报告 §4、`STAGE2A_R1_FIELD_RULES_AMENDMENT.md` §4 |
| F-07 SHA-256 独立复算未完成 | DISCLOSURE | 保留原审核包与 R1 自校验披露；不把实施方清单校验写成 Reviewer 独立复算 | 本报告 §5 |

## 2. R1 修订文件与效力

本次在独立 R1 目录提交以下文件（不覆盖原固定包 `bda7870` 内任何字节）：

1. `STAGE2A_R1_REVISION_REPORT.md`（本文件）：复核响应、处置、状态与披露。
2. `STAGE2A_R1_TECHNICAL_REVISIONS.md`：对原 `STAGE2A_DATA_CONSISTENCY_AND_DB_IMPACT.md`、`STAGE2A_PRODUCT_API_CONTRACT_DRAFT.md`、`STAGE2A_DATA_MODEL_AND_FIELD_RULES.md` 相关章节的规范性修订，与原文档冲突时以 R1 为准（仅 Stage 2 设计范畴内）。
3. `STAGE2A_R1_FIELD_RULES_AMENDMENT.md`：字段默认值与 collation/测试边界修订。
4. `REVIEW_REQUEST.md`（审核包内新增）：R1 固定审核对象、分支、父提交与审核重点。

API 合同仍为 `PROPOSED_NOT_FROZEN`，不因 R1 修订而冻结。

## 3. D2A-01～06 Owner 决策状态登记

以下仅记录 Reviewer 建议与实施方状态，不代 Owner 作出最终裁定：

| 决策 | Reviewer 建议 | 当前 Owner 状态 | 对实施的影响 |
| --- | --- | --- | --- |
| D2A-01 新增时 `InStock`/`IsPut` 默认值 | **暂不批准** `InStock=0`、`IsPut=0`；先确认业务语义 | `PENDING_OWNER_DECISION` | **Stage 2-C 新增接口继续 BLOCKED**；原草案中的“暂定 0/0”已撤回，不再作为默认值冻结候选 |
| D2A-02 编辑字段白名单（`SmallCat/Mid/Description/Quantity/UnitPrice`；`DataAttr/PriceNew` 只读） | 接受 | `PENDING_OWNER_DECISION`（Reviewer 建议接受） | 不冻结合同；Stage 2-C 不启动 |
| D2A-03 仅在 `morrishk_admin_test` 建立三张 InnoDB 合成 fixture 表 | 接受 | `PENDING_OWNER_DECISION`（Reviewer 建议接受） | 当前未创建任何产品测试表；未获 Owner 最终决定前不执行测试库 DDL |
| D2A-04 生产/共享 `morris` 写入（DDL/迁移/INSERT/UPDATE/DELETE）继续 NOT_GRANTED | 接受 | 保持 `NOT_GRANTED` | 不连接生产、不写入 `morris` |
| D2A-05 `revision` + 行锁，不新增版本列；补充锁名和 revision 规范 | 接受，但要求修订 | R1 已补充规范；Owner 最终裁定待定 | 合同不冻结；Stage 2-C 不启动 |
| D2A-06 本地 JSONL 审计，不改数据库结构；补充崩溃恢复和 PHP 持久化能力 | 接受，但要求修订 | R1 已补充规范；Owner 最终裁定待定 | 合同不冻结；Stage 2-C 不启动 |

补充说明（D2A-01）：`IsPut` 现有分布为 `4→2,757,419`、`6→7,336,207`、`0→57`、`1→1`；`0` 存在不能证明其是新产品的正确初始值。`InStock=0` 是否代表新产品的初始库存为零同样需要业务语义确认。因此本 R1 明确撤回“暂定默认 0/0”，在 Owner 明确决定前不开放新增产品编码。

## 4. F-06：Stage 1 安全修正的固定提交状态

- 事实保持不变：源码仓库 HEAD 仍为 Stage 1 固定提交 `5631c958bcb8467c4ccdeb7e4db99d76f7f446f5`；Stage 1 审核包固定提交 `887e4cb894a8477a17afba937d92c58027dc5cbf` 未改写。
- F-01、F-03、F-04 及示例环境文件修正仍为本地工作区未提交内容；F-02 的 `start_all.ps1` 仍为本地未跟踪文件。它们**尚未进入任何固定源码提交**。
- F-02 的加固测试中对“PID 命令行无法读取”的覆盖为静态脚本检查，**不是**在 Windows 上实际模拟进程查询失败的运行态测试；该披露继续保留，后续如要升级为运行态验证需单独设计隔离测试，不能冒称已验证。
- 后续计划（待 Owner 接受 Stage 2-A/R1 并在获准进入 Stage 2 源码实施时执行）：
  1. 将 F-01～F-04 修正作为独立的安全修正提交，或在 Stage 2 第一个源码提交中明确列出文件差异并绑定父提交；
  2. 在 Stage 2 审核包中提供对应 Git patch、父提交关系、SHA-256 清单与测试日志；
  3. 不修改原 Stage 1 固定审核包，不把工作区快照描述为固定基线。
- 本 R1 不执行源码提交、不推送源码仓库，也不开始 Stage 2-B/C。

## 5. F-07：哈希与证据披露

- 原 Stage 2-A 审核包固定提交 `bda7870...` 的 18 个文件由 Reviewer 确认文件范围；Reviewer 明确未完成全部 17 项文件内容 SHA-256 独立复算，因此本报告不将原包哈希记录为 Reviewer 独立验证通过。
- R1 审核包同样包含 `SHA256SUMS.txt` 与 `PACKET_SHA256SUMS.txt`，均为实施方自校验清单，对应 Git blob 字节（统一 LF）；是否独立复算由 Reviewer 决定，本报告不预判。
- 本 R1 未连接本地 MySQL 重新执行查询或测试；原 Stage 2-A 的数据库事实沿用固定包内只读证据，并继续披露 Reviewer 未独立复现本地环境。

## 6. 当前阶段边界

| 事项 | 状态 |
| --- | --- |
| Stage 2-A 原交付 `bda7870...` | 已提交固定审核包；Reviewer `PASS_WITH_DISCLOSURE`；待 Owner 接受 |
| Stage 2-A R1 修订包 | 本次提交独立复审；仅设计/文档修订 |
| Stage 2-B 只读产品管理 | **NOT_STARTED**；等待 Owner 接受 Stage 2-A/R1 及测试库授权 |
| Stage 2-C 新增/编辑 | **NOT_STARTED / BLOCKED**；D2A-01/02/03/05/06 未完成 Owner 最终裁定、API 合同未冻结、审计/一致性修订未获确认 |
| 隔离测试库产品 fixture | 未创建；D2A-03 待 Owner 最终决定 |
| 生产/共享 `morris` 写入、DDL、迁移、引擎转换 | **NOT_GRANTED** |
| Stage 1 安全修正 | 本地工作区有修正与测试日志；未进入固定源码提交（F-06 披露保留） |
| 产品删除、图片/PDF 写入、品牌/SEO/Datasheet、生产部署、源码远程推送/合并、Stage 3 | 继续禁止 |

## 7. 下一步建议

1. Owner 对 D2A-01～06 作出明确最终决定，尤其是 D2A-01 的新增默认值/业务语义；在此之前不写 Stage 2-C 新增/编辑代码。
2. 独立 Reviewer 复审本 R1 修订包，重点核对 F-01～F-05 的规范是否可实施、可测试，以及是否仍有未冻结的二选一策略。
3. Owner 接受 Stage 2-A/R1 并授权测试库 fixture 后，再进入 Stage 2-B 只读产品管理；Stage 2-B 不得开放任何产品写接口。
4. Stage 2-C 只有在 D2A-01/02/03/05/06 裁定、API 合同冻结、fixture 准备完成、R1 审计/一致性规范确认后才启动。