# Stage 2-A 数据一致性设计与数据库影响分析

- 工单：WO-MORRISHK-ADMIN-02（Stage 2-A）
- 日期：2026-12-29
- 状态：设计草案；未执行任何 `morris` 迁移/写入，未创建测试产品表
- 结论先行：**现有 `morris.snsii_product` 为 MyISAM 且本地缺失 `snsii_product_search`/`snsii_product_category`，不具备事务一致性保障；Stage 2-C 写操作只能先在隔离 `morrishk_admin_test` 的 InnoDB 合成 fixture 中实现和验证；对 `morris`/生产库的写入继续保持 BLOCKED/需单独 Owner 决策。**

## 1. 现状证据

1. `morris.snsii_product`：
   - `ENGINE=MyISAM`、`TABLE_ROWS=10,093,684`、20 列、`utf8_general_ci`。
   - 唯一索引仅 `PartNumber`、`Md5`；`PartUrl` 普通索引非唯一；无外键、无版本列。
   - MyISAM 不支持事务回滚、行级锁；`BEGIN/ROLLBACK` 无法保证产品主档与搜索表原子性。
2. `morris.snsii_product_search`：
   - 本地 `morris` 不存在；`information_schema.TABLES` 中 `snsii_product%` 仅返回 `snsii_product`、`snsii_product_cache`。
   - 阶段文档记录生产表为 MyISAM、约 10,093,684 行、0.90 GB；本地没有可核查 DDL，不能假设本地可测试。
3. `morris.snsii_product_category`：
   - 本地不存在；旧新增逻辑 `SELECT Pid FROM snsii_product_category WHERE id=SmallCat` 无法在本地执行。
4. 旧逻辑：
   - 新增：保存 `snsii_product` 后再单独 `Db::insert('snsii_product_search', ...)`，无事务；搜索表写入失败会造成主档与搜索索引不一致。
   - 编辑：`load+save` 修改主档但不更新 `snsii_product_search`，旧逻辑本身可产生搜索索引失配。
   - 无字段白名单，可直接改 `PartNumber`/`PartUrl`/`Md5`/`BigCat` 等派生字段。
5. 隔离测试库 `morrishk_admin_test`：
   - 当前仅 `snsii_manage`（InnoDB，5 行，5 个合成账号）；无产品表。
   - 应用账号仅被授予 `SELECT ON morrishk_admin_test.snsii_manage`。
   - Stage 1 F-03 已把 `tools/admin-api/setup-test-db.php` 限制为仅允许本机 `127.0.0.1`/`localhost`/`::1`、端口 1..65535，并在执行前打印目标库/Host/Port、连接后校验 `SELECT DATABASE()`。

## 2. 数据库影响分析

### 2.1 对 `morris`（只读来源）的影响

| 对象 | 当前状态 | Stage 2-A 操作 | Stage 2-C 计划 | 生产影响 |
| --- | --- | --- | --- | --- |
| `morris.snsii_product` | 10,093,684 行，MyISAM，20 列 | 只读查询/抽样 | **禁止写入**；写入服务必须拒绝非测试库 | 无变更；未授权迁移/写入 |
| `morris.snsii_product_search` | 本地缺失；历史记录为生产 MyISAM 约 10.09M 行 | 只读元数据核查（确认本地缺失） | 不在 `morris` 创建或写入 | 无变更；本地缺失需披露 |
| `morris.snsii_product_category` | 本地缺失 | 只读元数据核查（确认本地缺失） | 不在 `morris` 创建或写入 | 无变更；生产表结构需另行确认 |
| `morris.snsii_manage` | 180 行 MyISAM | 只读核查 | 不修改 | 无变更 |

- 不执行任何 `ALTER TABLE`、`CREATE TABLE`、`INSERT`、`UPDATE`、`DELETE`、`TRUNCATE` 于 `morris`。
- 不连接生产数据库。

### 2.2 对隔离测试库 `morrishk_admin_test` 的计划影响（Stage 2-B/C 前待确认）

仅在 Owner 确认 S2A-D03 后，由独立的测试库 setup 脚本在 `morrishk_admin_test` 创建合成 fixture；不复用生产数据，不包含真实产品信息。

#### 2.2.1 `snsii_product` 合成镜像表（InnoDB）

- 结构按本地 `morris.snsii_product` 的 20 列与类型/可空性/默认值同构：
  - `id` int(8) NOT NULL AUTO_INCREMENT PRIMARY KEY
  - `PartNumber` varchar(50) NOT NULL, UNIQUE KEY
  - `PartUrl` varchar(50) NOT NULL, KEY（保持非唯一以复现碰撞风险）
  - `BigCat` smallint(2) NOT NULL, KEY
  - `SmallCat` smallint(3) NOT NULL, KEY
  - `Mid` int(5) NOT NULL, KEY
  - `Description` varchar(100) NOT NULL
  - `Quantity` int(8) NOT NULL
  - `InStock` int(8) NOT NULL
  - `UnitPrice` decimal(10,5) NOT NULL
  - `ImgId` int(6) NOT NULL, KEY
  - `PdfId` int(6) NOT NULL DEFAULT 0, KEY
  - `DataAttr` text NULL
  - `PriceNew` text NULL
  - `Md5` char(32) NOT NULL, UNIQUE KEY
  - `Image` varchar(200) NULL
  - `Pdf` varchar(200) NULL
  - `IsPut` tinyint(1) NOT NULL, KEY
  - `Lifecycle` tinyint(2) NOT NULL DEFAULT 1
  - `RoHS` tinyint(2) NOT NULL DEFAULT 1
- 引擎：`InnoDB`；字符集 `utf8mb4` 或与 Stage 1 测试库一致（建议 `utf8mb4_unicode_ci` 以正确覆盖中文/边界字符；与生产 `utf8_general_ci` 的 collation 差异需在 fixture 文档披露）。
- 不新增真实业务字段、不修改生产表结构。

#### 2.2.2 `snsii_product_search` 合成表（InnoDB）

按旧代码实际使用的列建立最小合成表：

- `id` int(8) NOT NULL PRIMARY KEY（对应产品 id，不自动递增）
- `PartNumber` varchar(50) NOT NULL, KEY
- `BigCat` smallint(2) NOT NULL, KEY
- `SmallCat` smallint(3) NOT NULL, KEY
- `Mid` int(5) NOT NULL, KEY
- 引擎 `InnoDB`。
- 不添加额外业务列；若未来生产 DDL 有更多列，需要单独核对。

#### 2.2.3 `snsii_product_category` 合成表（InnoDB）

最小合成分类夹具：

- `id` smallint(3) NOT NULL PRIMARY KEY（SmallCat）
- `Pid` smallint(2) NOT NULL（对应 BigCat）
- `Name` varchar(100) NOT NULL（仅测试展示/夹具可读）
- 引擎 `InnoDB`。
- 夹具数据：至少 3 条合成分类，例如 `(1, 1, '合成大类一')`、`(5, 1, '合成小类一')`、`(6, 12, '合成小类二')`；测试中验证 SmallCat 切换会重算 BigCat。

#### 2.2.4 测试账号授权（最小权限）

- 仅对 `morrishk_admin_test`：
  - `snsii_product`: SELECT, INSERT, UPDATE（**无 DELETE**）
  - `snsii_product_search`: SELECT, INSERT, UPDATE（无 DELETE）
  - `snsii_product_category`: SELECT
  - `snsii_manage`: SELECT（Stage 1 已有）
- 不授予 `morris` 任何权限；不授予 DDL 权限给应用账号（setup 使用受限本地管理路径，且仍需 F-03 本机 Host 限制）。
- 需要确认/更新 `config/admin-db.php` 或 setup 脚本的授权清单；Stage 2-A 未执行。

### 2.3 生产环境与迁移影响结论

- 生产写入 **NOT_GRANTED / BLOCKED**：现有生产 `snsii_product` 仍为 MyISAM，无法用事务同时提交主档与搜索表；且 `snsii_product_search`/`snsii_product_category` 在本地证据不完整。
- 如果未来要开放对生产/共享 `morris` 的写入，必须另行取得 Owner 决策与独立迁移方案，至少包括：
  1. `snsii_product` 与 `snsii_product_search` 的引擎/事务能力确认或切换方案；
  2. 生产 `snsii_product_search`、`snsii_product_category` 的真实 DDL 与数据量核验；
  3. 历史不一致数据盘点与修复/对账方案；
  4. `PartUrl` 唯一性或串行化方案；
  5. 回滚、备份、审计、灰度/停写窗口与独立 Reviewer 复核。
- 以上均不属于当前 Stage 2 本地开发授权，Stage 2-A 不执行。

## 3. 一致性设计（Stage 2-C 实现规范草案）

### 3.1 写前保护检查（fail-closed）

任何产品写操作（新增/编辑）在开启业务事务前必须执行：

1. 读取并断言当前连接 `SELECT DATABASE()` 为隔离测试库（如严格匹配 `morrishk_admin_test` 或配置的 `*_test` 白名单；默认拒绝其他库）。
2. 断言 `snsii_product`、`snsii_product_search` 所在 schema 等于当前测试库，且 `ENGINE=InnoDB`。
3. 断言 `snsii_product_category` 存在且可读（BigCat 派生）。
4. 任一断言失败：返回 409/40902，不执行任何写 SQL。
5. 该保护也覆盖测试：构造一个只读/非测试连接或关闭 InnoDB fixture 的场景，确保服务拒绝写入而非偷偷写入 `morris`。

### 3.2 新增事务流程

建议伪代码顺序（实现时使用参数化 SQL/Prepared Statement）：

```text
validatePayload(input)  // 白名单、类型、长度、拒绝派生/只读字段
BEGIN TRANSACTION

// 1) 分类校验与 BigCat 派生
SELECT id, Pid FROM snsii_product_category WHERE id = :SmallCat FOR UPDATE
// 不存在 → rollback, 42201；BigCat = Pid

// 2) 派生
PartUrl = Str::getLinks(PartNumber)
Md5 = md5(PartNumber)

// 3) 唯一性预检（可读一致性提示；数据库唯一键为最终防线）
SELECT id FROM snsii_product WHERE PartNumber = :PartNumber LIMIT 1
SELECT id FROM snsii_product WHERE Md5 = :Md5 LIMIT 1

// 4) PartUrl 串行化检查（PartUrl 无唯一索引）
GET_LOCK('morrishk_admin_product_parturl_' + sha1(PartUrl), 5)
SELECT id FROM snsii_product WHERE PartUrl = :PartUrl LIMIT 1
// 冲突 → rollback, 40901

// 5) 插入主档（服务端回填 id）
INSERT INTO snsii_product (PartNumber, PartUrl, BigCat, SmallCat, Mid, Description,
  Quantity, InStock, UnitPrice, ImgId, PdfId, DataAttr, PriceNew, Md5,
  Image, Pdf, IsPut, Lifecycle, RoHS)
VALUES (...)

// 6) 插入搜索索引（同一事务）
INSERT INTO snsii_product_search (id, PartNumber, BigCat, SmallCat, Mid)
VALUES (:id, :PartNumber, :BigCat, :SmallCat, :Mid)

COMMIT
RELEASE_LOCK(...)
```

- 异常处理：
  - MySQL 1062 duplicate key（`PartNumber`/`Md5`/可能新增唯一索引）→ `ROLLBACK`，返回 409/40901；如已持锁在 finally 释放 `GET_LOCK`。
  - 其他异常 → `ROLLBACK`，释放锁，返回脱敏 500/50000 或 409/40902（视类型）；不留下半条产品/搜索记录。
  - `GET_LOCK` 超时（返回 0/NULL）→ `ROLLBACK`，返回 409/40901 或 409/40902（建议 409/40901 并提示 `PartUrl` 冲突/忙）。
- 顺序规定：**先主档、后搜索表**，利用主档插入产生 `id` 再写搜索表；搜索表失败则主档回滚。InnoDB fixture 是必要条件。
- `InStock`/`IsPut` 等默认值：由服务端固定写入，不取自请求；默认值待 Owner 确认 S2A-D01。

### 3.3 编辑事务流程

```text
validatePayload(input)  // SmallCat/Mid/Description/Quantity/UnitPrice/revision；拒绝 PartNumber/派生/只读/未知字段
BEGIN TRANSACTION

// 1) 行锁 + 当前值读取
SELECT * FROM snsii_product WHERE id = :id FOR UPDATE
// 不存在 → rollback, 40401

// 2) 乐观并发校验
currentRevision = revisionHash(row)
IF input.revision != currentRevision -> rollback, 409/40903

// 3) 若 SmallCat 变化，重新校验分类并计算新 BigCat
IF SmallCat present:
  SELECT Pid FROM snsii_product_category WHERE id = :SmallCat FOR UPDATE
  // 不存在 → rollback 42201

// 4) 仅更新白名单列（不触碰 PartNumber/PartUrl/Md5/InStock/IsPut/Image/Pdf/DataAttr/PriceNew/Lifecycle/RoHS）
UPDATE snsii_product SET SmallCat=?, BigCat=?, Mid=?, Description=?, Quantity=?, UnitPrice=?
WHERE id = :id

// 5) 同步搜索索引（同一事务）
UPDATE snsii_product_search SET PartNumber=?, BigCat=?, SmallCat=?, Mid=? WHERE id = :id
IF affectedRows == 0:
  // 旧行缺失时修复：确认产品存在后 INSERT 搜索行；主键冲突视作异常回滚
  INSERT INTO snsii_product_search (id, PartNumber, BigCat, SmallCat, Mid) VALUES (...)
  // 若需求要求严格一致，也可在此返回 409/40902；建议 fixture 测试覆盖两种策略并冻结其一

COMMIT
```

- 更新前数据库行锁 `FOR UPDATE` 串行化同一 product 的并发修改；`revision` 防止两个读取旧值的请求发生丢失更新。
- `revisionHash(row)` 草案：对 `id`、`PartNumber`、`PartUrl`、`BigCat`、`SmallCat`、`Mid`、`Description`、`Quantity`、`InStock`、`UnitPrice`、`ImgId`、`PdfId`、`DataAttr`、`PriceNew`、`Md5`、`Image`、`Pdf`、`IsPut`、`Lifecycle`、`RoHS` 按固定 JSON 字段顺序规范化（NULL 与空串区分、十进制按字符串）后计算 `sha256`，以 `sha256-<hex>` 返回。该方式不新增数据库列，且详情/编辑返回同一算法。
- 若客户端提交的编辑值与当前值完全相同，`revision` 仍匹配，更新可视为幂等成功（`affectedRows` 可能为 0，仍返回当前详情）；重复提交不制造脏数据。
- 搜索行缺失时修复策略需在 Stage 2-C 冻结前由测试固定；建议优先“同事务 upsert 修复”，并在数据一致性测试中验证 `search` 行始终与主档关键字段一致。

### 3.4 并发冲突与重复提交

| 场景 | 处理 |
| --- | --- |
| 两个新增请求相同 `PartNumber` | 唯一键 + 预检；一个成功 201，另一个 409/40901 |
| 两个新增请求转换后相同 `PartUrl`（不同 `PartNumber`） | `GET_LOCK(sha1(PartUrl))` 串行化 + 预检；后者 409/40901 |
| 两个编辑读取同一旧 `revision` | 行锁 + revision 校验；先提交者成功，后者 409/40903 |
| 编辑重复提交相同请求 | 第一次成功后 revision 改变；若第二次带旧 revision 返回 409/40903；若前端刷新后同值提交则幂等成功 |
| 新增请求网络超时重试 | 第二次命中 `PartNumber`/`Md5` 唯一冲突返回 409/40901；不新增重复记录 |
| 搜索表写入失败 | 同一 InnoDB 事务回滚主档；无半提交 |
| 测试库保护失败 | 409/40902，不写任何表 |

### 3.5 操作审计基础（Stage 2-C 规划）

- 工单禁止在无单独 Owner 决策下新增/修改数据库业务字段或表结构；因此 Stage 2-C 第一阶段建议使用**本地运行时 JSONL 审计文件**（例如 `runtime/admin-api/audit.log`，位于 Web 根目录之外、仅运行服务账号可读写，不入 Git），无需改表结构。
- 事件字段：`timestamp`、`operation_id`（每次写操作唯一 ID，用于关联预写/提交确认记录）、`request_id`、`admin_id`（服务端 Session 身份，不接受客户端伪造）、`action`（`product.create` / `product.update`）、`product_id`、`changed_fields`（仅字段名列表）、`result`（`pending_commit` / `committed` / `failed`）、`error_code`（失败时）。不得记录密码、Cookie、Session ID、CSRF Token、数据库凭据、完整文件路径或敏感字段值。
- 追加与并发：使用独占文件锁（如 `flock(LOCK_EX)`）追加单行 JSON + `fflush`/`fsync`，防止并发写交错；JSON 编码使用 `JSON_UNESCAPED_UNICODE | JSON_UNESCAPED_SLASHES`。
- 轮转：建议按日轮转（如 `audit-YYYYMMDD.log`），保留期至少 30 天（本地测试环境可配置），轮转文件权限保持仅服务账号可读写；不删除当前未确认审计线索。具体保留期与路径可由 Owner 在 D2A-06 确认时固定。
- **审计失败策略（按 Owner 建议补充的 fail-closed 边界）**：
  1. **提交前预写**：在业务事务内完成主档/搜索索引写入后、执行 `COMMIT` 之前，先向审计文件追加并同步一条 `result=pending_commit` 记录（含 `operation_id`、`admin_id`、`action`、`product_id`、`changed_fields`）。若审计文件打开/加锁/写入/同步失败：立即 `ROLLBACK` 业务事务，返回 409/40902 或 500/50000（脱敏），**不向调用方报告成功，也不留下数据修改**。
  2. **提交后确认**：`COMMIT` 成功后，再追加一条 `result=committed` 记录（同一 `operation_id`）。若该确认记录追加失败：不得回滚已提交事务，但必须写入应用错误日志并触发可观测告警；由于提交前的 `pending_commit` 记录已成功持久化，数据修改仍可追踪，不满足“写入失败却无可追踪修改”的风险条件。若 `COMMIT` 失败，则尝试追加 `result=failed`，业务回滚。
  3. 审计写入失败不得改变或掩盖业务失败的真实结果；成功/失败响应均按实际事务结果返回。
  4. Stage 2-C/D 测试必须覆盖：审计预写失败 → 业务回滚且无数据残留；提交后确认追加失败 → 已提交数据仍有 `pending_commit` 可追溯记录并产生告警；审计记录中不出现密码、Cookie、Session ID、CSRF Token、数据库凭据。
- 如果 Owner 希望数据库审计表，需另行决策，因为会新增数据库对象/权限（当前不建议在本阶段引入）；在 JSONL 方案下，上述预写+确认两阶段策略是本设计对“审计失败不影响业务安全”的回应。

## 4. 测试与验证要求（Stage 2-C/D 前置，当前未执行）

1. 隔离测试库集成测试使用真实 HTTP API + Cookie Jar + CSRF，不用纯 Mock 替代核心写入。
2. 必测项（对应工单第 8 条）：
   - 列表分页、参数白名单、搜索条件校验、未知参数拒绝；
   - 详情与敏感字段脱敏；
   - 新增成功、字段校验失败、重复 `PartNumber` 拒绝、`PartUrl` 碰撞拒绝；
   - 编辑成功、不可变字段/派生字段提交拒绝、`revision` 冲突 409；
   - 未登录 401、无权限 403、CSRF 缺失/错误 403/40302；
   - SQL 注入与非法字段测试；
   - 事务回滚：强制搜索表插入失败，断言行数不增加、主档不残留；
   - 数据一致性：写后 `snsii_product` 与 `snsii_product_search` 关键字段一致；更新 `SmallCat`/`Mid` 后索引同步；
   - 测试库保护：非 `morrishk_admin_test` 连接必须拒绝写入；
   - 审计事件：成功/失败均写入且不含敏感值。
3. 测试后清理/隔离由 fixture 管理，应用账号无 DELETE 权限的设计需与测试清理策略协调：可用独立测试 fixture 重建脚本（仅测试环境）或在 setup 阶段清空/重建合成表；不得使用生产库，也不得给应用账号开放生产权限。

## 5. 未决与边界

- **未执行**：任何 `snsii_product`/`snsii_product_search`/`snsii_product_category` 测试表创建、应用账号授权扩展、Stage 2-B/C 业务代码编写、生产连接。
- **待 Owner 确认**：S2A-D01～D06（见字段规则报告第 5.2 节）。
- **始终禁止**：产品删除；生产数据库连接/写入/迁移；生产部署；真实生产数据导入；品牌/SEO/Datasheet 新字段；图片/PDF 上传替换/文件系统写入；修改 Business API 合同或 Ds Bit/OAuth；未经额外授权的源码远程推送/合并；Stage 3 模块。