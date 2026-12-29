# WO-MORRISHK-ADMIN-02 Stage 2-A 独立审核请求

- 请求日期：2026-12-29（Asia/Shanghai）
- 请求对象：WO-MORRISHK-ADMIN-02（Morrishk Admin 产品管理功能开发）**Stage 2-A（数据模型与接口设计）**
- 审核仓库分支：`review/20261229-wo-morrishk-admin-02-stage2a`
- 审核包父提交：`887e4cb894a8477a17afba937d92c58027dc5cbf`（Stage 1 审核包固定提交；本提交应恰好领先父提交 1 个提交）
- 源码仓库基线：`5631c958bcb8467c4ccdeb7e4db99d76f7f446f5`（Stage 1 源码固定提交；**Stage 2-A 仅文档与设计，无新增 Stage 2 源码提交**）
- Stage 0 审核包基线：`fe56b6a8b0058efa5fbfc2fb42ee48167dda7f1d`
- 当前状态：**Stage 2-A 待独立 Reviewer 审查；Stage 2-B 暂不开始；Stage 2-C 暂不开始；生产/共享 `morris` 写入继续 `NOT_GRANTED`**

## 1. 审核对象与文件清单

### 1.1 Owner 要求的核心交付物

| 文件 | 说明 |
| --- | --- |
| `STAGE2A_REPORT.md` | Stage 2-A 阶段实施/核查报告与待决事项 |
| `STAGE2A_DATA_MODEL_AND_FIELD_RULES.md` | 真实表结构、旧业务逻辑、20 字段规则与不可变/只读边界 |
| `STAGE2A_PRODUCT_API_CONTRACT_DRAFT.md` | 产品列表/详情/新增/编辑 API 合同草案（`PROPOSED_NOT_FROZEN`） |
| `STAGE2A_DATA_CONSISTENCY_AND_DB_IMPACT.md` | 数据库影响分析、InnoDB 合成 fixture 设计、事务/并发/审计方案 |
| `SHA256SUMS.txt` | 本包根目录 11 个阶段交付文件的 SHA-256 清单 |

### 1.2 证据与补充材料

- `STAGE2A_READONLY_DB_EVIDENCE.txt`：本地只读数据库核查输出。
- `STAGE1_REMEDIATION_REPORT.md`：Stage 1 Reviewer F-01～F-04 定向修正记录；F-05/F-06 未伪造说明。
- `STAGE1_HARDENING_TEST.log`（10 passed / 0 failed）、`STAGE1_INTEGRATION_TEST.log`（48 passed / 0 failed）、`STAGE1_FRONTEND_TEST.log`（5 passed / 0 failed）、`STAGE1_FRONTEND_BUILD.log`（构建成功）。
- `STAGE1_WORKTREE_STATUS.txt`：源码工作区 HEAD 与未提交改动记录。
- `SUPPLEMENTARY_STAGE1_FIXES/`：Stage 1 安全修正的只读参考快照（`STAGE1_F01_F03_F04_TRACKED.patch`、`tests_admin-api_stage1_hardening.php`、`LOCAL_UNTRACKED_start_all.ps1`），详见其 `README.md`。这些是工作区未提交内容，**不属于 Stage 1 固定提交或审核包，也不是 Stage 2 实现代码**。
- `PACKET_SHA256SUMS.txt`：包含本 `REVIEW_REQUEST.md`、`SHA256SUMS.txt`、全部根目录文件及补充快照的总清单。

## 2. 固定对象与校验说明

1. 请先验证审核仓库 `review/20261229-wo-morrishk-admin-02-stage2a` 分支相对父提交 `887e4cb894a8477a17afba937d92c58027dc5cbf` 恰好领先 1 个提交、没有落后，且只新增 `reviewer_packets/WO-MORRISHK-ADMIN-02_STAGE2A/` 目录下文件，不改写既有 Stage 0/Stage 1 审核包。
2. 请独立复算 `SHA256SUMS.txt`（11 个根目录文件）和 `PACKET_SHA256SUMS.txt`（包含 `REVIEW_REQUEST.md`、`SHA256SUMS.txt` 与补充快照）。
3. 本次审核对象是**设计与核查文档**，Stage 2-A 没有源码提交；源码仓库仍停在 `5631c95`，工作区存在未提交的 Stage 1 F-01～F-04 修正、前序登录页开发测试账号面板和本地未跟踪 `start_all.ps1`，详见 `STAGE1_WORKTREE_STATUS.txt` 与补充快照说明。
4. 本包不包含 `.env.local`、数据库密码、Session 密钥或任何真实生产数据。

## 3. 已核查事实与核心设计摘要（请独立判断）

### 3.1 已核查事实

- `morris.snsii_product`：10,093,684 行、**MyISAM**、20 列、`utf8_general_ci`；`PartNumber`/`Md5` 唯一，`PartUrl` 仅普通索引且旧 `Str::getLinks` 转换可能碰撞；无外键、无版本列。
- 本地 `morris` **不存在** `snsii_product_search` 与 `snsii_product_category`（`snsii_product%` 仅 `snsii_product`、`snsii_product_cache`）；本地无法验证搜索表 DDL。
- 旧 `ProductController` 新增无字段白名单、无事务、主档后单独插搜索表；旧编辑 `load+save` 可批量改派生字段且不同步搜索表，不能复用。
- `morrishk_admin_test` 当前只有 `snsii_manage`（InnoDB，5 个合成账号），无产品表。
- Stage 2-A 未对 `morris` 写入/迁移，未创建任何测试产品表。

### 3.2 设计结论与待决事项

- 不对现有 MyISAM `morris` 开放写操作；Stage 2-C 写验证仅在隔离 `morrishk_admin_test` 的 InnoDB 合成 fixture 中进行；写服务必须 fail-closed 断言测试库与 InnoDB 引擎。
- 建议 fixture：`snsii_product`（20 列同构 InnoDB）、`snsii_product_search`（`id, PartNumber, BigCat, SmallCat, Mid`）、`snsii_product_category`（`id, Pid, Name` 最小分类夹具）；应用账号无 DELETE、无 `morris` 权限。
- 字段白名单、API 合同、事务/回滚/并发/审计方案见四份核心文档；待 Owner 决策项编号为 S2A-D01～D06（Owner 在审核请求中使用的编号为 D2A-01～06，二者一一对应）。
- 已按 Owner 提出的两条补充约束更新设计文档：
  1. `revision` 必须在后端事务内读取当前记录并校验，冲突返回 HTTP 409（`40903`），不能依赖前端传值或静默覆盖；
  2. JSONL 审计采用提交前预写 + 提交后确认：预写审计失败必须回滚业务事务且不得报告成功；提交后确认失败保留可追踪预写记录并告警；审计记录不得含密码、Cookie、Session ID、CSRF Token、数据库凭据。

## 4. 当前阶段与授权边界（重要）

- Owner 在本次送审消息中说明：尚未看到 Stage 2-A 审核包分支/固定提交/文件，只能基于摘要作**初步 Owner 决策建议**，不构成对四份文件的独立审阅或最终裁定；本审核包即为补齐固定对象。
- Stage 2-A：文档交付并送独立 Reviewer 审查。
- Stage 2-B（只读产品查询）：**暂不开始**，待 Stage 2-A Reviewer 审查与 Owner 决策。
- Stage 2-C（新增/编辑）：**暂不开始**，须待 D2A-01～06 明确裁定、接口合同冻结、隔离 InnoDB fixture 准备完成。
- 生产/共享 `morris` 写入（含 DDL、迁移、INSERT、UPDATE、DELETE）：继续 `NOT_GRANTED`。
- 仍禁止：产品删除、生产数据库连接/写入/迁移、生产部署、生产管理员接入、真实数据导入、品牌/SEO/Datasheet 新字段、图片/PDF 上传替换/文件系统写入、Business API 合同或 Ds Bit/OAuth 变更、未经额外授权的源码远程推送/合并、Stage 3。

## 5. 时间顺序与披露

- 2026-12-29 先完成 Stage 2-A 只读核查与文档草案，随后提交独立 Reviewer 审查；这是**先完成、后独立复核**的时间顺序，不得表述为执行前已获 Reviewer PASS。
- Stage 1 F-01～F-04 修正及测试已在工作区完成并先于本次审核提交；未改写 Stage 1 固定源码提交 `5631c95` 与 Stage 1 审核包提交 `887e4cb`。
- Reviewer 仅能读取审核仓库，不能直接访问本地源码工作区、运行态进程、隔离测试数据库或 `.env.local`；因此 Stage 2-A 本地数据库事实、测试运行和 SHA-256 自校验不能由本包自动升级为 Reviewer 独立复现，请按披露评审。
- 审核通过与否仅针对固定审查对象；不自动授予 Stage 2-C、生产写入、迁移、部署或源码远程推送权限。

## 6. 建议审核重点

1. 固定提交、父提交、文件范围、Stage 0/Stage 1 基线是否未被改写；`SHA256SUMS.txt` / `PACKET_SHA256SUMS.txt` 是否可独立复算。
2. 字段规则是否与本地只读证据一致，是否遗漏字段、派生字段、唯一性、长度、只读/默认值或路径泄露风险。
3. API 合同草案的白名单、分页/搜索边界、错误码、权限/CSRF、禁止接口和 `revision` 定义是否足够明确、安全且可测试。
4. 一致性与数据库影响设计：MyISAM 结论、隔离 fixture 范围、事务顺序与回滚、`PartUrl` 碰撞处理、并发/重复提交、审计失败策略、以及是否越界触及 `morris`/生产。
5. Stage 1 F-01～F-04 修正说明及补充快照是否与报告一致；F-05/F-06 披露是否充分。
6. 范围合规性：Stage 2-A 是否保持只读核查与设计边界，未提前实现 Stage 2-B/C 产品读写代码或创建测试产品表。

请给出独立审核结论（`PASS` / `PASS_WITH_DISCLOSURE` / `FAIL`）、findings（含严重级别）及对 Stage 2-B/C 推进条件的意见。