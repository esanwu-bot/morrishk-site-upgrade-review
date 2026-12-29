# Stage 2-A 阶段报告：产品数据模型、字段规则与一致性设计

- 工单：WO-MORRISHK-ADMIN-02（Morrishk Admin 产品管理功能开发）
- 阶段：Stage 2-A（数据模型与接口设计）
- 日期：2026-12-29（Asia/Shanghai）
- 状态：**Stage 2-A 文档草案已形成，待 Owner 评审确认；尚未进入 Stage 2-B/C 编码**
- 本次未执行：Stage 2-B/C 产品 API/页面代码、产品测试表创建、任何 `morris` 写入/迁移、生产数据库连接、源码提交/推送

## 1. 本阶段交付物

| 文件 | 内容 |
| --- | --- |
| `STAGE2A_REPORT.md` | 本汇总报告与阶段建议 |
| `STAGE2A_DATA_MODEL_AND_FIELD_RULES.md` | 真实表结构、旧业务逻辑、20 个字段规则、不可变/只读边界、待确认事项 |
| `STAGE2A_PRODUCT_API_CONTRACT_DRAFT.md` | 产品列表/详情/新增/编辑 API 合同草案（`PROPOSED_NOT_FROZEN`） |
| `STAGE2A_DATA_CONSISTENCY_AND_DB_IMPACT.md` | 现有 MyISAM 风险、测试库 InnoDB 合成 fixture 设计、事务/回滚/并发/审计方案、数据库影响分析 |
| `STAGE1_REMEDIATION_REPORT.md` | Stage 1 Reviewer F-01～F-04 定向修正记录；F-05/F-06 未伪造说明 |
| `STAGE2A_READONLY_DB_EVIDENCE.txt` | 本地只读数据库核查输出 |
| `STAGE1_HARDENING_TEST.log` | Stage 1 加固测试 10 passed / 0 failed |
| `STAGE1_INTEGRATION_TEST.log` | Stage 1 集成回归 48 passed / 0 failed（使用 `--env-file=tools/admin-api/.env.local`） |
| `STAGE1_FRONTEND_TEST.log` | 管理后台前端测试 5 passed / 0 failed |
| `STAGE1_FRONTEND_BUILD.log` | 管理后台生产构建成功（Vite） |
| `SHA256SUMS.txt` | 本目录交付文件 SHA-256 自校验清单（实施方计算，不等同 Reviewer 独立复算） |

## 2. Stage 2-A 核心结论

### 2.1 数据模型与旧逻辑事实

1. 本地 `morris.snsii_product`：**10,093,684 行、MyISAM、20 列、utf8_general_ci**；唯一约束仅 `PartNumber`、`Md5`；`PartUrl` 仅普通索引，可发生转换后碰撞；无外键、无版本列。
2. 本地 `morris` **不存在** `snsii_product_search` 与 `snsii_product_category`；现有 `snsii_product%` 表只有 `snsii_product`、`snsii_product_cache`。历史文档中生产 `snsii_product_search` 约 10.09M 行、MyISAM，但本地无法验证其 DDL。
3. 旧管理端新增逻辑：`load` 批量赋值 → 查分类 `Pid` 得 `BigCat` → `Str::getLinks(PartNumber)` 得 `PartUrl` → `md5(PartNumber)` 得 `Md5` → 保存主档 → 单独 `Db::insert` 搜索表；无字段白名单、无事务、无失败回滚。
4. 旧管理端编辑逻辑：`load+save` 直接保存全部字段，**不更新 `snsii_product_search`**，可修改 `PartNumber`/`PartUrl`/`Md5`/`BigCat` 等派生字段，存在搜索索引失配和任意字段写入风险；不可复用。
5. 枚举/语义：`IsPut` 分布为 `0:57 / 1:1 / 4:2,757,419 / 6:7,336,207`；`InStock` 为数值库存量（样本 `999,0,1380,2500...`），真实枚举/业务语义未确认，因此按工单要求 **InStock、IsPut 不开放编辑**。
6. 隔离测试库 `morrishk_admin_test` 当前只有 `snsii_manage`（InnoDB，5 行合成管理员），无任何产品表；应用账号当前仅 SELECT 该表。

### 2.2 核心设计结论

- **不能对现有 `morris` 开放写操作**：MyISAM 无事务/回滚保证，且本地缺搜索表/分类表；生产写入与迁移保持 `BLOCKED/NOT_GRANTED`，必须另行 Owner 决策。
- **Stage 2-B/C 的读写验证只在隔离 `morrishk_admin_test` 的 InnoDB 合成 fixture 中进行**；写服务必须 fail-closed 断言当前数据库为测试库且产品/搜索表为 InnoDB。
- 建议的隔离 fixture（待 Owner 确认后由测试库 setup 创建，当前未创建）：
  - `snsii_product`：20 列与生产同构的 InnoDB 表，保留 `PartNumber`/`Md5` 唯一键、`PartUrl` 非唯一索引；
  - `snsii_product_search`：`id, PartNumber, BigCat, SmallCat, Mid` 最小 InnoDB 表；
  - `snsii_product_category`：`id, Pid, Name` 最小 InnoDB 分类夹具表；
  - 应用账号仅 SELECT/INSERT/UPDATE（无 DELETE）。
- **API 合同草案**：
  - `GET /api/admin/products`（分页 + 白名单条件搜索；pageSize 1..100；固定 `id ASC`；偏移上限 100,000；只支持 `id`/`PartNumber`/`PartUrl` 前缀与 `BigCat`/`SmallCat`/`Mid` 精确）；
  - `GET /api/admin/products/{id}`（详情；不返回 `Image`/`Pdf` 原始路径，仅只读资源标记；返回 `revision`）；
  - `POST /api/admin/products`（权限 `product.create`；仅允许 `PartNumber/SmallCat/Mid/Description/Quantity/UnitPrice`）；
  - `PATCH /api/admin/products/{id}`（权限 `product.update`；仅允许 `SmallCat/Mid/Description/Quantity/UnitPrice` + 必填 `revision`；`PartNumber` 不可变）；
  - 无删除接口、无图片/PDF 上传或路径写入接口。
- **字段边界**：`PartUrl`/`Md5`/`BigCat` 服务端派生；`PartNumber` 创建后不可编辑；`DataAttr`/`PriceNew` 本阶段只读；`InStock`/`IsPut`/`ImgId`/`PdfId`/`Image`/`Pdf`/`Lifecycle`/`RoHS` 服务端只读或默认值；客户端提交任何禁止/未知字段返回 422 而不是静默忽略。
- **一致性**：新增/编辑均在 InnoDB 单事务内先写/锁 `snsii_product`，再同事务写入/更新 `snsii_product_search`；失败回滚；`PartUrl` 使用命名锁 + 预检拒绝碰撞；编辑使用行锁 + `revision`（基于当前关键字段的 SHA-256，不新增列）防止丢失更新，后端必须在事务内读取当前记录并校验，冲突返回 HTTP 409/40903；重复新增由唯一键返回 409；审计采用本地 JSONL 文件（不改数据库结构），按“提交前预写 + 提交后确认”两阶段执行，预写失败必须回滚且不报告成功，确认失败保留预写记录并告警，需 Owner 确认。
- **安全沿用**：Session + HttpOnly Cookie + CSRF；`product.read/create/update` 后端逐接口校验；默认拒绝；`Status` 严格校验（F-04）；测试库初始化限制本机（F-03）；配置生产强制 Secure Cookie（F-01）；启动脚本 PID 身份 fail-closed（F-02）。

## 3. Stage 2-A 待 Owner 确认事项（进入 Stage 2-C 前）

| 编号 | 待确认 | 建议默认 | 未确认前的影响 |
| --- | --- | --- | --- |
| S2A-D01 | 新增时 `InStock`、`IsPut` 默认值（非前端可编辑） | `InStock=0`、`IsPut=0` | 不开放新增写操作 |
| S2A-D02 | 编辑字段是否仅限 `SmallCat/Mid/Description/Quantity/UnitPrice`，`DataAttr/PriceNew` 暂只读 | 同意 | 不扩大编辑字段 |
| S2A-D03 | 是否允许在 `morrishk_admin_test` 创建三张 InnoDB 合成 fixture 表及分类夹具 | 同意 | 无法进行真实写入集成测试 |
| S2A-D04 | 生产/共享 `morris` 写入继续保持 NOT_GRANTED，直至独立迁移决策 | 同意 | 写服务必须拒绝非测试库 |
| S2A-D05 | 使用 `revision` 乐观并发校验 + 行锁，不新增数据库版本列 | 同意 | 并发冲突处理无法冻结 |
| S2A-D06 | 操作审计使用本地运行时 JSONL 文件（不新增数据库表）；采用提交前预写 + 提交后确认两阶段策略，预写失败回滚并拒绝报告成功，确认失败保留可追溯记录并告警 | 同意 | 审计基础方案未冻结 |

> 说明：Owner 已授权 WO-MORRISHK-ADMIN-02 本地 Stage 2，但本报告按最新指令先提交 Stage 2-A 字段和一致性报告；上述为实施设计确认项，不把文档提交当作 Owner 已批准 Stage 2-C 编码。

## 4. 建议下一步顺序

1. **Owner 审阅并确认 Stage 2-A**：字段白名单、S2A-D01～D06、API 合同草案与测试库 fixture 方案。
2. 确认后进入 **Stage 2-B（只读）**：实现列表、分页、搜索、详情、前端页面与权限/会话/CSRF 处理；此阶段不需要产品写操作，但仍只在隔离测试库验证。
3. Stage 2-B 通过后进入 **Stage 2-C（新增/编辑）**：实现写服务、事务一致性、revision 并发控制、审计与隔离库保护；不得对 `morris` 写入。
4. **Stage 2-D**：完成自动化测试、前端构建、真实 HTTP 写入集成测试、数据库/搜索索引一致性验证、交付物、固定提交与审核包（建议分支 `review/20261229-wo-morrishk-admin-02-product-management`，待后续授权/确认后推送）。

## 5. 本次运行验证汇总

| 项目 | 结果 |
| --- | --- |
| Stage 1 加固测试 | 10 passed / 0 failed |
| Stage 1 集成测试（使用本地 env 文件） | 48 passed / 0 failed |
| 管理后台前端测试 | 5 passed / 0 failed |
| 管理后台前端构建 | 成功（`tsc --noEmit && vite build`） |
| 本地服务重启后端点 | 8080 / 3000 / 8081 / 5174 均返回 200（重启使 `MORRISHK_ADMIN_ENV=local` 生效） |

## 6. 范围与披露

- 未修改 Stage 1 固定提交 `5631c95` 与审核包提交 `887e4cb`；Stage 1 安全修正和测试账号面板仍为本地未提交工作区改动。
- F-05（D-ADM-09 历史授权记录补充）未替 Owner 补签，需 Owner 明确确认。
- F-06：`SHA256SUMS.txt` 只是本目录自校验；Stage 1 审核包 SHA-256 独立复算及运行态独立复现仍未完成，不由本报告追认。
- 本报告所有结论基于本地只读核查与旧源码阅读；未连接生产数据库、未修改 `morris`、未创建测试产品表、未开始 Stage 2-B/C 编码。