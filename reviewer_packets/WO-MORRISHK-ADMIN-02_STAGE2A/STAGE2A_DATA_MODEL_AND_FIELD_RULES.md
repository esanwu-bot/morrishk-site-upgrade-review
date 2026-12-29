# Stage 2-A 数据模型核查与产品字段规则清单

- 工单：WO-MORRISHK-ADMIN-02（Morrishk Admin 产品管理功能开发，Stage 2-A）
- 日期：2026-12-29（Asia/Shanghai）
- 基线：Stage 1 源码固定提交 `5631c958bcb8467c4ccdeb7e4db99d76f7f446f5`；本报告仅做只读核查与设计，不包含 Stage 2-B/C 产品读写代码。
- 状态：Stage 2-A 草案，待 Owner 确认字段规则与一致性前提后再进入 Stage 2-C 写操作编码。

## 1. 核查方法与证据边界

1. 只读查询本机 MySQL 5.7.26 的 `information_schema`、`SHOW FULL COLUMNS`、`SHOW INDEX`、`SHOW CREATE TABLE` 与 `morris.snsii_product` 抽样数据。
2. 阅读旧管理端 `modules/ejadmin/controllers/ProductController.php`、`modules/ejadmin/models/SnSiiProduct.php`、`modules/ejadmin/models/SnSiiProductSearch.php`、`snsii/Str.php` 与公开 `controllers/ProController.php` 相关查询。
3. 所有 `morris` 查询均为只读；未创建/修改/删除 `morris` 任何表、字段、行或索引；未连接生产数据库。
4. 本地 `morris` 是当前可核查实例；它与生产库可能存在的差异已单独标注，不把本地缺失表当作生产事实。

## 2. 数据库现状核查

### 2.1 `morris` 相关表

| 表 | 本地行数（information_schema 估算） | 引擎 | 结论 |
| --- | ---: | --- | --- |
| `morris.snsii_product` | 10,093,684 | MyISAM | 现有产品主档，20 个字段 |
| `morris.snsii_product_cache` | 0 | MyISAM | 缓存表，不是 `snsii_product_search` |
| `morris.snsii_product_search` | **本地不存在** | - | 旧代码与文档均依赖；本地 `morris` 缺失 |
| `morris.snsii_product_category` | **本地不存在** | - | 旧新增逻辑依赖它推导 `BigCat`；本地缺失 |
| `morris.snsii_manage` | 180 | MyISAM | 管理员账号表，Stage 1 已只读核查 |

本地 `morris` 中所有 `snsii_product%` 表只有 `snsii_product` 与 `snsii_product_cache`；`snsii_product_search`、`snsii_product_category` 均未查到。阶段 `docs/phase2/08_DATABASE_MIGRATION_RISK_REGISTER.md` 记录的 `snsii_product_search`（生产约 10,093,684 行、0.90 GB、MyISAM）属于历史/生产元数据，不能与当前本地实例混同，也不能据此声称本地已复现该表。

### 2.2 `morris.snsii_product` 字段与约束

`SHOW CREATE TABLE morris.snsii_product` 关键信息：

- 引擎：**MyISAM**（不支持事务、回滚、行锁、外键）。
- 字符集：`utf8_general_ci`（MySQL 5.7 的 utf8，非 utf8mb4）。
- 主键：`id`（int(8) AUTO_INCREMENT）。
- 唯一约束：`PartNumber`（unique）、`Md5`（unique）。
- 普通索引：`BigCat`、`SmallCat`、`Mid`、`ImgId`、`PartUrl`、`IsPut`、`PdfId`。
- 无外键约束；无 `updated_at`/版本列。
- 全部 20 个字段：`id`、`PartNumber`、`PartUrl`、`BigCat`、`SmallCat`、`Mid`、`Description`、`Quantity`、`InStock`、`UnitPrice`、`ImgId`、`PdfId`、`DataAttr`、`PriceNew`、`Md5`、`Image`、`Pdf`、`IsPut`、`Lifecycle`、`RoHS`。

### 2.3 `morris.snsii_product` 抽样值

- `IsPut` 分布（全表只读聚合，使用 `IsPut` 索引）：
  - `0`: 57 行
  - `1`: 1 行
  - `4`: 2,757,419 行
  - `6`: 7,336,207 行
  - 合计 10,093,684 行。
- `InStock` 样本（`SELECT DISTINCT ... LIMIT 20`）：`999, 0, 1380, 2500, 2100, 1200, 10, 2000, 2650, 252, 120, 5200, 1120, 2120, 1080, 260, 3000, 1100, 860, 870`。看到的是数值型库存量，不是已确认的枚举字典。
- `PartNumber` 与 `PartUrl` 存在差异，符合旧 `snsii\Str::getLinks()` 的转换规律：
  - `Str::getLinks()` 逻辑：`preg_replace('/([^0-9a-zA-Z\-]+)/', '-', ...)` → 连续 `-` 压缩 → 去首尾 `-` → 转小写。
  - 样例：`53 0100` → `53-0100`；`DS9034PCX+` → `DS9034PCX`；`#252MXPR-2535A` → `252MXPR-2535A`；`477MS-1035A=P3` → `477MS-1035A-P3`。
  - 重要风险：该转换会丢失 `+`、`=`、`#` 等字符，`DS9034PCX+` 与 `DS9034PCX` 会得到同一个 `PartUrl`；而 `PartUrl` 只有普通索引、没有唯一约束。因此服务端新增时必须额外拒绝 `PartUrl` 冲突，不能只依赖数据库约束。
- `Md5` 抽样与 `MD5(PartNumber)` 一致（如 `M4T28-BR12SH1` → `c4a922d02c7d932934c621d639f35546`）；未对 1009 万行做全表 `MD5(PartNumber)` 复算。
- `DataAttr`、`PriceNew` 为 text，样例包含 JSON 字符串或历史 `^` 分隔格式；业务含义和历史格式兼容规则未完全确认，Stage 2 第一阶段建议只读展示，不开放编辑。
- 样例 `Image`/`Pdf` 多为 NULL，`ImgId`/`PdfId` 为整数资源编号；不得把 `Image`/`Pdf` 任意字符串当作路径写入或返回。

### 2.4 现有索引和唯一性结论

| 字段 | 约束/索引 | 对 Stage 2 的含义 |
| --- | --- | --- |
| `id` | PRIMARY | 详情与分页主键；服务端生成 |
| `PartNumber` | UNIQUE | 新增唯一性由服务端预检 + 数据库唯一键双保险 |
| `Md5` | UNIQUE | 派生自 `PartNumber`，数据库唯一键兜底 |
| `PartUrl` | 普通 KEY，非唯一 | 必须由服务端拒绝转换后重复；不能依赖数据库唯一约束 |
| `BigCat`/`SmallCat`/`Mid`/`ImgId`/`IsPut`/`PdfId` | 普通 KEY | 列表可做精确过滤；旧库 MyISAM 无行锁 |

### 2.5 隔离测试库现状

- `morrishk_admin_test` 当前只有 `snsii_manage`（InnoDB，5 个合成账号，5 行），无任何产品表。
- 应用账号 `morrishk_admin_test` 当前仅被授予 `SELECT ON morrishk_admin_test.snsii_manage`，无写权限。
- Stage 2-A 未创建产品测试表；建议的合成 fixture 设计见 `STAGE2A_DATA_CONSISTENCY_AND_DB_IMPACT.md`，须在进入 Stage 2-B/C 前确认。

## 3. 旧产品新增/编辑/搜索逻辑核查

### 3.1 旧管理端新增（`modules/ejadmin/controllers/ProductController.php`）

旧代码流程：

1. `$model->load(Yii::$app->request->post())` 直接批量赋值（没有字段白名单）。
2. 从 `snsii_product_category` 按 `SmallCat` 查 `Pid` 赋给 `BigCat`：
   `SELECT Pid FROM snsii_product_category WHERE id = $model->SmallCat`。
3. `PartUrl = Str::getLinks(PartNumber)`。
4. `Md5 = md5(PartNumber)`。
5. `$model->save()` 保存主档。
6. 再单独执行 `Db::insert('snsii_product_search', ...)`，插入 `id`、`PartNumber`、`BigCat`、`SmallCat`、`Mid`。

问题：主档与搜索表之间没有事务；`snsii_product` 是 MyISAM，即使包事务也不能回滚；搜索表写入失败时主档已经保存，必然产生不一致。

### 3.2 旧管理端编辑

旧 `actionEdit($id)` 仅执行：

```php
$model = SnSiiProduct::findOne($id);
if ($model->load(Yii::$app->request->post()) && $model->save()) { ... }
```

问题：

- 未限制字段，理论上可改 `PartNumber`、`PartUrl`、`Md5`、`BigCat`、`InStock`、`IsPut`、`Image`、`Pdf` 等所有字段。
- 没有同步 `snsii_product_search`；即使只改 `SmallCat`/`BigCat`/`Mid`，搜索索引也会变旧。
- 没有事务、并发控制、审计或失败回滚。
- 旧 `actionIndex` 的 quick edit 同样直接 `$model->load()`，不可复用。

### 3.3 `snsii_product_search` 更新机制

- 旧管理端只在新增时 `Db::insert` 一次；编辑时不更新。
- 旧控制器/命令查询搜索表主要使用 `id`、`PartNumber`、`BigCat`、`SmallCat`、`Mid`（例如 `controllers/ProController.php` 从 `snsii_product_search` 分页/过滤/取 `id`）。
- 本地 `morris` 缺该表，无法在当前本地库验证其真实 DDL；因此不能在 Stage 2-C 直接对 `morris` 开放写入，必须先冻结隔离测试 fixture 和生产 DDL 决策。

## 4. 字段与业务规则清单（Stage 2 保守边界）

符号：`R` 读取；`C` 新增可提交；`U` 编辑可提交；`S` 服务端派生/生成；`-` 拒绝客户端提交。

| # | 字段 | 类型 | Stage 2 规则 | 校验/派生 | 备注 |
| ---: | --- | --- | --- | --- | --- |
| 1 | `id` | int(8) PK | 只读 | 服务端自增；拒绝客户端提交 | 路径/请求参数中的 id 为正整数 |
| 2 | `PartNumber` | varchar(50) | C 必填；U **不可变** | trim；非空；长度 1..50；可打印 ASCII（含内部空格，排除控制字符）；唯一性检查（大小写按数据库 collation 规则） | 更新请求中出现 `PartNumber` 一律 422/400 拒绝；不静默忽略 |
| 3 | `PartUrl` | varchar(50) | S 只读 | `Str::getLinks(PartNumber)`；非空；长度 <=50；检查重复（应用层）；拒绝客户端提交 | 旧库无唯一索引；不能作为前端可提交字段 |
| 4 | `BigCat` | smallint(2) | S 只读 | 根据 `SmallCat` 查 `snsii_product_category.Pid`；类别不存在时拒绝；拒绝客户端提交 | 本地 `morris` 无分类表，测试库计划建立合成分类 fixture |
| 5 | `SmallCat` | smallint(3) | C 必填；U 可改 | 整数；范围按 smallint；必须存在于分类表；拒绝未知类别 | 修改时重算 `BigCat` 并同步搜索表 |
| 6 | `Mid` | int(5) | C 必填；U 可改 | 整数；范围 1..2147483647；拒绝非正整数 | 商家 ID 语义未完全盘点，先按正整数约束 |
| 7 | `Description` | varchar(100) | C 必填；U 可改 | trim 后长度 1..100 字符；拒绝控制字符（允许中英文与常用标点） | 不做 HTML 白名单渲染，依赖 JSON/前端文本转义 |
| 8 | `Quantity` | int(8) | C 必填；U 可改 | 整数；范围 0..2147483647 | 数量不允许负值 |
| 9 | `InStock` | int(8) | 只读；不开放编辑 | 新增暂定服务端默认 `0`；更新保持原值 | `InStock` 样本为数值；真实枚举/语义未确认（不可由前端提交） |
| 10 | `UnitPrice` | decimal(10,5) | C 必填；U 可改 | 非负十进制数，最多 5 位小数，最大值 99999.99999；使用字符串/精确十进制校验，禁止浮点误差 | 0 是否允许需 Owner 确认；暂按非负 |
| 11 | `ImgId` | int(6) | 只读 | 新增默认 `0`；更新保持原值；拒绝客户端提交 | 图片只读展示 |
| 12 | `PdfId` | int(6) | 只读 | 新增默认 `0`；更新保持原值；拒绝客户端提交 | PDF 只读展示 |
| 13 | `DataAttr` | text | 只读（本阶段） | 新增 NULL；更新保持原值；拒绝客户端提交 | 旧格式含 `^` 文本/JSON，先展示不编辑 |
| 14 | `PriceNew` | text | 只读（本阶段） | 新增 NULL；更新保持原值；拒绝客户端提交 | 阶梯价格 JSON/旧格式，先展示不编辑 |
| 15 | `Md5` | char(32) UNIQUE | S 只读 | `md5(PartNumber)`；32 位小写 hex；唯一性检查；拒绝客户端提交 | 与 `PartNumber` 一起校验，数据库唯一键兜底 |
| 16 | `Image` | varchar(200) | 只读 | 新增 NULL；更新保持原值；禁止提交任意路径；详情只返回只读资源标记，不返回原始值 | F-04 路径安全边界 |
| 17 | `Pdf` | varchar(200) | 只读 | 新增 NULL；更新保持原值；禁止提交任意路径；详情只返回只读资源标记，不返回原始值 | F-04 路径安全边界 |
| 18 | `IsPut` | tinyint(1) | 只读；不开放编辑 | 观察值 `{0,1,4,6}`；语义未确认；新增暂定服务端默认 `0`；更新保持原值 | 需 Owner 明确枚举后才可开放编辑 |
| 19 | `Lifecycle` | tinyint(2) | 只读 | 新增服务端默认 `1`；更新保持原值 | 数据库默认 1；旧逻辑未明确枚举 |
| 20 | `RoHS` | tinyint(2) | 只读 | 新增服务端默认 `1`；更新保持原值 | 数据库默认 1；旧逻辑未明确枚举 |

### 4.1 新增允许提交的精确字段集合

- `PartNumber`、`SmallCat`、`Mid`、`Description`、`Quantity`、`UnitPrice`
- 任何其他字段（包括派生字段、只读字段、未知字段）均为非法字段，返回 422/400 错误，不静默忽略。
- 服务端派生/默认：`PartUrl`、`Md5`、`BigCat`；`InStock=0`、`IsPut=0`、`ImgId=0`、`PdfId=0`、`Image=NULL`、`Pdf=NULL`、`DataAttr=NULL`、`PriceNew=NULL`、`Lifecycle=1`、`RoHS=1`（其中 `InStock=0`、`IsPut=0` 为待 Owner 确认的暂定默认值）。

### 4.2 编辑允许提交的精确字段集合

- `SmallCat`、`Mid`、`Description`、`Quantity`、`UnitPrice`，以及用于并发控制的 `revision`（详见 API 合同草案）。
- 禁止提交：`id`、`PartNumber`、`PartUrl`、`BigCat`、`Md5`、`InStock`、`IsPut`、`ImgId`、`PdfId`、`Image`、`Pdf`、`DataAttr`、`PriceNew`、`Lifecycle`、`RoHS` 及任何未知字段。
- `PartNumber` 不可编辑；没有产品删除接口。

### 4.3 搜索与展示字段规则

- 列表搜索只支持已建索引或主键字段：`id` 精确、`PartNumber` 前缀、`PartUrl` 前缀、`BigCat`/`SmallCat`/`Mid` 精确。
- 不提供 `Description` 全表模糊搜索（1009 万级无索引扫描风险）；如未来需要，须单独索引/检索引擎设计。
- 列表每页 1..100 条，默认 20；强制分页，禁止无分页全量返回；最大偏移量上限 100,000（草案，可调但必须显式配置）。
- 详情响应不返回服务器绝对路径、数据库凭据、内部配置；`Image`/`Pdf` 只返回 `ImgId`/`PdfId` 和 `hasImage`/`hasPdf` 等只读标记，不返回原始路径字符串。

## 5. Stage 2-A 结论与需 Owner 确认项

### 5.1 已确认事实

1. `morris.snsii_product` 为 MyISAM、20 字段、`PartNumber`/`Md5` 唯一、`PartUrl` 非唯一，无外键、无版本列。
2. 本地 `morris` 缺失 `snsii_product_search` 与 `snsii_product_category`；旧代码依赖两表，且旧编辑不会同步搜索表。
3. 旧新增会派生 `PartUrl`/`Md5`/`BigCat`，但没有字段白名单、事务或失败回滚；旧编辑可批量赋值并修改派生字段。
4. 本地隔离测试库 `morrishk_admin_test` 当前无产品表，应在 Stage 2-B/C 前仅在该测试库建立 InnoDB 合成 fixture，不能改动 `morris`。

### 5.2 必须由 Owner 确认后才能进入 Stage 2-C 写操作的事项

| 编号 | 待确认事项 | 建议默认 |
| --- | --- | --- |
| S2A-D01 | 新增时 `InStock`、`IsPut` 非可编辑字段的默认值 | 暂建议 `InStock=0`、`IsPut=0`；确认前不开放新增写操作 |
| S2A-D02 | 编辑范围是否仅限 `SmallCat/Mid/Description/Quantity/UnitPrice`，`DataAttr/PriceNew` 暂只读 | 建议是 |
| S2A-D03 | 隔离测试库 fixture 表结构（`snsii_product`、`snsii_product_search`、`snsii_product_category` 均 InnoDB 合成表） | 建议按本报告第 3 份文档建立，仅 `morrishk_admin_test` |
| S2A-D04 | 生产写入继续保持 NOT_GRANTED，直到完成 MyISAM→InnoDB/事务与搜索表 DDL 独立决策 | 建议是；Stage 2-C 服务必须拒绝非 `*_test` 数据库写入 |
| S2A-D05 | 并发冲突采用 `revision` 乐观校验 + 行锁，不新增数据库版本列 | 建议是 |
| S2A-D06 | 操作审计基础采用本地运行时 JSONL 文件（不改表结构） | 建议是 |

在 `S2A-D01` 至 `S2A-D03` 未确认前，Stage 2-C 产品新增/编辑不进入编码；Stage 2-B 列表/详情/搜索为只读，可在 Owner 接受本报告后进入。