# Stage 2-A R1 字段规则与合同边界修订

- 日期：2026-12-29
- 基线：Stage 2-A 原审核包 `bda7870e49c866115dfc346eaae87971c4ebf09d`
- 性质：原字段规则与 API 合同草案的修订，不冻结合同；API 合同仍为 `PROPOSED_NOT_FROZEN`

## 1. 字段规则不变部分

原 `STAGE2A_DATA_MODEL_AND_FIELD_RULES.md` 第 4 节中下列规则保持不变，待 Owner 最终裁定 D2A-02/03/04：

- `PartNumber`：创建必填，创建后不可变；更新请求出现即 422/42201 拒绝。
- `PartUrl`：服务端派生（`Str::getLinks(PartNumber)`），拒绝客户端提交；新增时需做碰撞预检与串行化（锁名按 R1 §2）。
- `Md5`：服务端 `md5(PartNumber)`，拒绝客户端提交。
- `BigCat`：根据 `SmallCat` 查 `snsii_product_category.Pid` 派生，拒绝客户端提交。
- 编辑可写字段建议维持：`SmallCat`、`Mid`、`Description`、`Quantity`、`UnitPrice`；`DataAttr`、`PriceNew` 只读；`PartNumber` 不可变。
- `DataAttr`、`PriceNew`、`Image`、`Pdf`、`InStock`、`IsPut`、`ImgId`、`PdfId`、`Lifecycle`、`RoHS` 不接收客户端写入；详情不返回 `Image`/`Pdf` 原始路径。
- 不提供产品删除、图片/PDF 上传替换/路径写入接口；不新增品牌/SEO/Datasheet 字段。
- 所有写接口继续要求 Session + `product.read/create/update` 权限 + CSRF + 白名单校验，默认拒绝。

## 2. D2A-01 修订：撤回 `InStock=0` / `IsPut=0` 暂定默认值

1. 原 Stage 2-A 文档中的“新增暂定服务端默认 `InStock=0`、`IsPut=0`”**自本 R1 起撤回，不再作为默认值冻结候选**。
2. 事实依据：
   - `IsPut` 本地全表分布：`0→57`、`1→1`、`4→2,757,419`、`6→7,336,207`；`0` 存在不能证明其是新产品的正确初始状态；
   - `InStock` 本地样本为 `999, 0, 1380, 2500...` 等数值库存量，`0` 是否代表新产品初始库存为零尚未确认业务语义。
3. Reviewer 对 D2A-01 的建议是**暂不批准新增默认值**；当前 Owner 状态为 `PENDING_OWNER_DECISION`。在 Owner 明确裁定前：
   - Stage 2-C **`POST /api/admin/products` 不实现、不冻结、不宣称可用**；
   - 字段规则文档中不得将 `InStock=0`/`IsPut=0` 写成已批准默认值；
   - 若 Owner 后续给出默认值或业务派生规则，需补充书面决定并冻结 API 合同后再编码。
4. 读取/详情/列表展示 `InStock`、`IsPut` 原值不受影响；本修订不改变只读展示规则。

## 3. Collation 与测试边界修订（F-05）

1. Stage 2-C fixture 三张表（`snsii_product`、`snsii_product_search`、`snsii_product_category`）使用与本地 `morris` 观察一致的：
   - `CHARACTER SET utf8`
   - `COLLATE utf8_general_ci`
   不再使用原文档建议的 `utf8mb4_unicode_ci`，以降低测试库与现库的大小写/排序/尾随空格行为差异。
2. 若后续生产 DDL 核实结果与本地观察不一致，属于新的 Owner 决策事项，不在 Stage 2-B/C 自行调整。
3. Stage 2-B/C 必须覆盖测试（仅隔离 `morrishk_admin_test`）：
   - `PartNumber` 大小写差异唯一性：`SYN-ABC` 与 `syn-abc` 不得共存；
   - 尾随空格在 MySQL 5.7 `utf8_general_ci` 的实际唯一性/LIKE 行为记录并断言；
   - `PartNumber` 前缀查询大小写不敏感（如 `LIKE 'syn-%'` 匹配 `SYN-0001`）的预期记录；
   - 中文 `Description` 存取与长度校验；
   - `ORDER BY id ASC` 不受 collation 影响；若未来改变排序字段，单独评估。
4. Stage 2-B 仍需保留分页上限（`pageSize` 1..100、偏移上限 100,000），并记录隔离测试库上 `id`、`PartNumber` 前缀、`BigCat`/`SmallCat`/`Mid` 及 `COUNT(*)` 查询的 `EXPLAIN` 与响应时间；不得据此声称已完成千万级生产表性能优化。

## 4. API 合同相关修订摘要

在原 `STAGE2A_PRODUCT_API_CONTRACT_DRAFT.md` 基础上：

1. `PATCH /api/admin/products/{id}` 搜索索引处理按 R1 §4 冻结：
   - 搜索行缺失：同事务补建成功并记录异常/告警；
   - 搜索行关键字段与旧产品不一致/重复/异常：回滚并返回 409/`40902`；
   - 不允许自动覆盖未知状态。
2. `POST /api/admin/products` 在 D2A-01 未由 Owner 最终裁定前保持未实现/不可用，合同相应部分不得冻结。
3. `GET /api/admin/products` 分页/搜索规则保持，新增 Stage 2-B 查询计划证据要求（见 R1 技术修订 §6）。
4. 错误响应的 409/`40903` 为 revision 冲突；409/`40902` 为一致性/保护/搜索索引状态/锁超时等一致性错误；具体阶段 2-C 实现需用测试固定映射。
5. 合同状态保持 `PROPOSED_NOT_FROZEN`，不因本 R1 自动冻结。

## 5. F-06/F-07 披露保留

- F-06：Stage 1 F-01～F-04 修正仍在本地工作区，未进入 Stage 1 固定源码提交 `5631c95` 或审核包 `887e4cb`；后续应在 Stage 2 源码提交中显式纳入或单独形成安全修正提交并附文件差异。F-02 PID 查询失败场景仍仅为静态检查，非实际 Windows 运行态模拟测试。
- F-07：原 Stage 2-A 审核包与 R1 审核包的 SHA-256 清单均为实施方自校验产物，不冒称 Reviewer 已独立复算；本 R1 未重新连接本地 MySQL 复跑数据库查询或测试。