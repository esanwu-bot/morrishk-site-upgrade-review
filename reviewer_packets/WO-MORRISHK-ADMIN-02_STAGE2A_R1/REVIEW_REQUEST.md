# WO-MORRISHK-ADMIN-02 Stage 2-A R1 独立复审请求

- 请求日期：2026-12-29（Asia/Shanghai）
- 复审对象：WO-MORRISHK-ADMIN-02 Stage 2-A R1（对 Reviewer `PASS_WITH_DISCLOSURE` 与 F-01～F-07 的修订响应）
- 审核仓库分支：`review/20261229-wo-morrishk-admin-02-stage2a-r1`
- 审核包父提交：`bda7870e49c866115dfc346eaae87971c4ebf09d`（Stage 2-A 原固定审核包；本提交应恰好领先父提交 1 个提交）
- 更早基线：Stage 1 审核包 `887e4cb894a8477a17afba937d92c58027dc5cbf`；Stage 1 源码固定提交 `5631c958bcb8467c4ccdeb7e4db99d76f7f446f5`
- 当前状态：**Stage 2-A R1 待独立 Reviewer 复审；Stage 2-B 暂不开始；Stage 2-C 暂不开始；生产/共享 `morris` 写入继续 `NOT_GRANTED`**

## 1. 本 R1 包内容

本 R1 为增量修订包，不修改原审核包 `reviewer_packets/WO-MORRISHK-ADMIN-02_STAGE2A/` 下任何文件；原四份交付文档仍在父提交 `bda7870...` 中。R1 目录包含：

| 文件 | 说明 |
| --- | --- |
| `STAGE2A_R1_REVISION_REPORT.md` | Reviewer 结论响应、F-01～F-07 处置、D2A-01～06 状态登记、阶段边界 |
| `STAGE2A_R1_TECHNICAL_REVISIONS.md` | F-01～F-05 规范性技术修订（锁名、PHP 持久化、搜索索引状态、审计恢复、分页/collation、revision 算法） |
| `STAGE2A_R1_FIELD_RULES_AMENDMENT.md` | D2A-01 默认值撤回、collation/fixture 修订、API 合同边界修订、F-06/F-07 披露 |
| `SHA256SUMS.txt` | 上述 3 个文档的 SHA-256 清单 |
| `PACKET_SHA256SUMS.txt` | 包含 `REVIEW_REQUEST.md`、`SHA256SUMS.txt` 与全部 3 个文档的总清单 |

## 2. 固定对象核验请求

1. 验证 `review/20261229-wo-morrishk-admin-02-stage2a-r1` 相对父提交 `bda7870e49c866115dfc346eaae87971c4ebf09d` 恰好领先 1 个提交、落后 0 个；只新增 `reviewer_packets/WO-MORRISHK-ADMIN-02_STAGE2A_R1/` 目录文件；未改写 Stage 0、Stage 1 及原 Stage 2-A 审核包。
2. 独立复算 `SHA256SUMS.txt` 与 `PACKET_SHA256SUMS.txt`（文件按 LF 提交，清单对应 Git blob 字节）；本轮仍不预称 Reviewer 已完成复算。
3. 本 R1 是设计文档修订，不包含 Stage 2 产品实现代码；源码仓库未新增提交，仍停在 `5631c95`，Stage 1 F-01～F-04 修正仍是本地工作区未提交内容。

## 3. 对原 Reviewer Findings 的修订摘要

| Finding | R1 修订 |
| --- | --- |
| F-01 命名锁超长 | 锁名改为 `mka_purl_` + 40 位 SHA-1（固定 49 字符 <= 64），加入长度断言与 MySQL 5.7.26 双连接真实锁测试要求（同 PartUrl 互斥、不同 PartUrl 不碰撞、finally 释放） |
| F-02 PHP 7.4 无 `fsync` | 已复核本地 PHP 7.4.3、`fsync=no`；设计双路径持久化适配器：PHP>=8.1 原生 `fsync`，或 PHP 7.4 受控外部持久化追加助手（FileStream WriteThrough + `Flush($true)` + 互斥锁）；启动探针失败则禁用写接口；明确禁止静默降级为仅 `fflush` |
| F-03 搜索索引缺失处理未冻结 | 冻结为：搜索行缺失 → 同事务补建并记录异常/告警；关键字段与旧产品不一致、重复或异常 → 回滚返回 409/`40902`，不自动覆盖未知状态；无二选一残留 |
| F-04 审计预写崩溃窗口 | 增加 `operation_id`、`before_revision`、`expected_after_revision`；启动/CLI 恢复扫描按当前数据库行 revision 核对：命中 after 补记 committed、命中 before 补记 failed、无法判断标 `recovery_unresolved` 待人工核查；异常/损坏文件不自动修复；恢复只追加审计不改业务表 |
| F-05 千万级分页与 collation | 保留分页上限；要求 Stage 2-B 记录隔离库 `EXPLAIN` 与响应时间，不冒称生产性能；fixture 三张产品表 collation 改为与现库一致的 `utf8_general_ci`，补充大小写唯一性、尾随空格、前缀查询测试要求 |
| F-06 Stage 1 修正未固定 | 保留披露不冒称进入固定基线；后续在 Stage 2 源码提交中显式纳入或单独安全修正提交；F-02 PID 场景仍仅静态检查 |
| F-07 SHA-256 未独立复算 | 保留披露；原包及 R1 清单均不标注为 Reviewer 独立验证 |

## 4. D2A-01～06 状态（未把 Reviewer 建议当作 Owner 决定）

- D2A-01 新增默认值：Reviewer 建议**暂不批准** `InStock=0`、`IsPut=0`；Owner 尚未作最终决定；原“暂定 0/0”已撤回；**Stage 2-C 新增接口保持 BLOCKED**。
- D2A-02 / D2A-03 / D2A-04：Reviewer 建议接受；Owner 最终裁定待定；当前未创建任何测试产品表、未连接/写入 `morris`，生产写入保持 `NOT_GRANTED`。
- D2A-05 / D2A-06：Reviewer 建议接受但要求修订；本 R1 已补充锁名、revision 算法、审计持久化与恢复规范；仍待 Owner 最终裁定与 Reviewer 复审，不冻结 API 合同。

## 5. 披露与边界

- 本 R1 未执行任何数据库查询/写入（除只读确认本地 PHP/MySQL 版本文本）；未重跑原测试，未创建 fixture，未开始 Stage 2-B/C 编码。
- 本 R1 不改变原 Stage 2-A 固定包 `bda7870...` 与 Stage 1 固定提交 `5631c95`；不构成 Owner 对 D2A-01～06 的裁定，也不构成 Stage 2-B/C 授权。
- 时间顺序为：先收到 Reviewer 对 `bda7870...` 的审查结论，再完成本 R1 修订，随后请求独立复审；不冒称修订前已获复审通过。
- 仍禁止：Stage 2-B/C 提前开发、产品删除、生产数据库连接/写入/迁移、生产部署、真实数据导入、品牌/SEO/Datasheet 字段、图片/PDF 上传替换、Business API/Ds Bit/OAuth 变更、未经额外授权的源码远程推送/合并、Stage 3。

## 6. 建议复审重点

1. F-01 锁名格式/长度与 5.7.26 测试设计是否闭合，是否仍有截断或碰撞风险。
2. F-02 PHP 7.4.3 下外部持久化助手方案的语义是否足够可验证，是否仍未静默跳过同步。
3. F-03 搜索索引缺失/不一致/异常三分支是否冻结明确且 fail-closed。
4. F-04 恢复状态机是否覆盖 pending/committed/failed/unresolved、损坏日志、并发恢复与失败重试，是否避免臆断。
5. F-05 分页要求与 collation 对齐是否充分，测试是否可执行且不越界接触生产数据。
6. 范围与决策边界：D2A-01 保持未批准、Stage 2-C 保持阻塞、未创建 fixture、未改固定包。

请给出复审结论（`PASS` / `PASS_WITH_DISCLOSURE` / `FAIL`）及是否还有阻断 Stage 2-C 的 findings。