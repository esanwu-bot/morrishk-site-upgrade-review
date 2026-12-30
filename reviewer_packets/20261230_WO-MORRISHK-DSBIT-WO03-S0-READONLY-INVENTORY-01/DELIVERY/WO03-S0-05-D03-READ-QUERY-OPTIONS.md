# WO03-S0-05 — D-03 内部只读查询方案比较

| 字段 | 内容 |
|---|---|
| 文档编号 | `WO03-S0-05-D03-READ-QUERY-OPTIONS.md` |
| 执行工单 | `WO-MORRISHK-DSBIT-WO03-S0`（只读技术盘点） |
| 授权状态 | `OWNER_AUTHORIZED_LIMITED_SCOPE`（仅比较与建议；D-03 仍 `OWNER_DECISION_REQUIRED`，不选择、不实施） |
| 判断基准 | Business API v1 R03 @ `e84940b0b5b98c395b1302c3e30cc76e0cfc9c39`（D-01～D-08、D-13、D-14） |
| 检查日期 | 2026-12-30（Asia/Shanghai） |
| 输入事实 | `WO03-S0-01`（Admin 数据模型）、`WO03-S0-02`（API 差距）、`WO03-S0-03`（OAuth/Keycloak） |
| 结论性质 | 方案比较 + 推荐/备选；不构成 Owner 决策、DDL 授权或实施授权 |

## 1. 评估前提（来自实测与 R03 不变量）

1. 现有 `dsbit_admin` 核心表：`products`、`product_identities`、`documents`、`document_versions`、`product_documents`、`audit_events`；当前合成数据 `products=0`、`product_identities=0`、`product_documents=0`、`documents=2`、`document_versions=2`。
2. `product_business_key` 列与部分唯一索引已存在，但源码不生成、实值全空；D-02 要求产品级永久不可变、128-bit CSPRNG Crockford 编码、不可从 MPN/PartNumber/内部 ID 派生。
3. 版本模型现状与 R03 不一致：`version_state` 含 `ARCHIVED` 六值、无 `is_archived` 独立列；`current_version_id` 实测存在指向 `REGISTERED` 版本；PRIMARY 无每产品唯一约束。
4. R03 要求所有方案都必须保证：字段白名单、对象级可见性、403(a)/403(b) 区分、`correlation_id` 统一错误、失败关闭（503/504，不降级 Mock/空列表）、`Cache-Control: private, no-store` 默认 Mode R、合成来源语义保留、历史版本仅 Admin BFF 独立 Client 可读。
5. Morrishk 永不直连 Ds Bit PostgreSQL/对象存储/Admin 文件；只经 Ds Bit 服务端 API，BFF 持服务端 OAuth Client 凭据（S3/S4 另行授权）。
6. 无论选哪种方案，**产品业务键生成/不可变绑定与历史回填、当前版本一致性修复、归档模型对齐、PRIMARY 唯一性治理**都是 D-02/D-05/D-13 的领域前置，不能仅靠读取投影绕过。

## 2. 方案逐项分析

### 方案 A：独立只读 Schema / View（受控只读数据投影）

**形态**：在 Ds Bit 内部新建受控只读 schema（如 `dsbit_product_api`）及视图，对 `dsbit_admin` 表做字段白名单 join/转换；Business API v1 只从该 schema 读取；专用只读 DB 角色仅授予该 schema 的 SELECT，不授予基表写权限。

| 评估维度 | 分析 |
|---|---|
| 权限隔离 | 高：API 服务可使用独立 DB 角色，仅 USAGE + SELECT 受控 view；业务表写权限不授予；仍由 Ds Bit 服务端持有 DB 连接，Morrishk 无 DB 凭据。但视图默认以 view owner 权限读取基表，需确保 search_path/security_invoker 或 owner 权限受控，避免权限提升与基表泄露。 |
| 数据一致性 | 视图是查询时展开，基表事务提交后立即可见；单条查询内 MVCC 快照一致；跨 API 多次请求非全局快照，需由响应 `data_version`/`updated_at` 解释。 |
| 维护成本 | 中：视图 SQL 与表结构耦合，后续 schema 变更需同步迁移；字段白名单集中在 SQL 视图，但仍需 API DTO 第二层白名单。 |
| DDL 需求 | **需要**：新建 schema、若干 view、可能索引、GRANT 角色权限；需迁移/回滚脚本，当前 `NOT_GRANTED`。 |
| 新建表/View/Schema/索引 | 新建 schema + view 必需；若产品查询过滤/排序性能不足需新增索引；不需要新建物化表。 |
| 历史 PBK 回填 | 视图不能生成/回填 PBK；仍需在 Admin 领域先完成产品级生成与受控回填；视图仅暴露回填后的非空值。 |
| DocumentVersion 历史完整 | 视图可包含全部版本行（含历史/归档），不删除/不覆盖；但版本状态映射（`ARCHIVED`→五值+`is_archived`）和 `current_version_id` 一致性校验需在视图或服务层处理。 |
| 防 Morrishk 直连 DB | 架构上 BFF 只走 API；DB 账号、网络与 Secret 仅由 Ds Bit 服务端持有；需在部署/网络层禁止 Morrishk 网络直连（`NOT_GRANTED` 实施项）。 |
| 字段白名单/对象可见性 | 视图列裁剪可做第一层白名单；对象级可见性（产品存在但不可见统一 403(b)）、Scope/Client 历史判定、审计仍必须在服务层实现；不能只靠 view。 |
| Admin BFF 历史版本查询 | 视图保留全部版本，服务层按验签 Client 用途 allowlist 对 `include_history=true` 放行或 403(b)；可行。 |
| 影响现有 Admin/Parser/v4 | Admin/Parser 写基表不受视图影响；v4 使用独立 `product_read` 数据域，保持只隔离；需避免 v1 查询影响写事务性能。 |
| 性能 | 视查询计划而定；当前数据量近零，风险不在当前性能；精确 mpn/brand、关联 join、cursor 排序在数据增长后可能需要复合索引。 |
| 故障模式 | 视图/依赖索引缺失、schema 迁移不一致、权限配置错误；失败应 503，不可回退原表直读。 |
| 回滚复杂度 | 中：回滚需撤销 v1 路由后 drop view/schema/权限；DDL 回滚需与已部署 API 版本协调。 |
| 测试/运维成本 | 中高：新增 DDL 迁移、DB 角色/ACL/视图与集成/负向权限测试；需运维双份 schema 变更。 |

### 方案 B：物化投影（专用只读查询模型）

**形态**：建立独立物化表/物化视图（如 `product_read_projection`、`document_version_projection`），由触发器、领域事件/outbox 或定时刷新把 `dsbit_admin` 收敛为面向 API 的查询模型。

| 评估维度 | 分析 |
|---|---|
| 权限隔离 | 高：投影 schema/表只读授予 API 服务；与基表分离；仍须防止直接查询基表。 |
| 数据一致性 | 最终一致：刷新延迟内可能陈旧；R03 明确不得返回部分陈旧/不一致关联，投影未就绪应 503 而非空列表。需要版本号、刷新水位、失效策略与失败告警。 |
| 维护成本 | 高：需设计刷新（同步/异步/增量）、回填、重建、监控、归档；每次模型变更改投影管道。 |
| DDL 需求 | **需要**：新建 schema、投影表/物化视图、索引、刷新函数/触发器/作业，可能需迁移回填脚本；`NOT_GRANTED`。 |
| 新建表/View/Schema/索引 | 需要新建投影表（或物化视图）及查询索引；是否用物化视图需刷新并发/锁评估。 |
| 历史 PBK 回填 | 投影不能定义 PBK；仍需先完成产品级 PBK 生成与不可变回填，再把结果投影；回填期间需失败关闭/版本标记。 |
| DocumentVersion 历史完整 | 可保留全部版本用于 Admin 历史，但必须在刷新逻辑中保留 WITHDRAWN/INVALIDATED/ARCHIVED/SUPERSEDED；映射 and 当前有效判定需在投影构建时校验，不能丢历史。 |
| 防 Morrishk 直连 DB | 同 A：只经 API；投影库账号不交给 Morrishk；网络隔离需部署配置。 |
| 字段白名单/对象可见性 | 投影列即白名单第一层；对象可见性/Client 用途/Scope/审计仍由服务层判定；不能把授权逻辑放进表。 |
| Admin BFF 历史版本查询 | 投影保留全部版本 + 服务层 allowlist 判定可行；但需确保投影历史未被裁剪。 |
| 影响现有 Admin/Parser/v4 | 写路径需同步/异步触发投影刷新，增加 Admin/Parser 写入延迟或故障耦合风险；v4 独立 `product_read` 不受影响，但需防止投影刷新误用 v4 数据域。 |
| 性能 | 查询最快、可针对排序/过滤建索引；代价是写入放大/刷新资源与运维复杂度。 |
| 故障模式 | 刷新失败导致陈旧/缺失、投影滞后、重建锁表、双写不一致；必须 fail-closed 503 与可观测告警。 |
| 回滚复杂度 | 高：需停刷新、切回服务层/旧投影、清理表/作业、回滚迁移，可能涉及历史回填数据。 |
| 测试/运维成本 | 高：需一致性/延迟/故障注入/重建/容量测试与作业运维。 |

### 方案 C：服务层受控查询

**形态**：在 Ds Bit 服务端新增只读查询应用服务/Repository，直接以只读事务读取现有 `dsbit_admin` 领域表（或既有 store），在内存完成白名单 DTO 投影、状态一致性校验、分页排序与对象可见性判定；不新建独立投影数据库对象。

| 评估维度 | 分析 |
|---|---|
| 权限隔离 | 服务端进程使用现有 DB 连接（仅执行 SELECT 查询与只读事务）；不向 Morrishk 发放 DB 凭据；需要在代码层强制只读查询路径、不暴露通用 SQL/ORM。若现有 DB 角色权限较宽，应用层隔离不等于 DB 最小权限，建议配置独立只读连接或只读事务（但无需新授权即可先做代码层边界评估）。 |
| 数据一致性 | 最好：同一领域表、同一事务快照读取产品/关联/版本，可在读取时校验 `current_version_id` 必须指向 `VALID` 且非归档，否则抛 503；不会有投影刷新延迟。 |
| 维护成本 | 低到中：主要维护应用服务与 DTO；与现有 `dsbit_admin` 模型/测试耦合，但无需维护第二份 schema/刷新管道。 |
| DDL 需求 | **原则上不需要为读取投影新增 DDL**；但 D-02 PBK 生成/不可变绑定/回填、PRIMARY 唯一约束、归档模型对齐仍有独立领域 DDL/数据治理需求（属 S1/S2 业务模型，不是“投影表”）。 |
| 新建表/View/Schema/索引 | 投影本身无需新表/view/schema；若精确筛选/排序性能不足可后续加索引（需独立 DDL 授权）；PBK/唯一性/版本模型缺口另案。 |
| 历史 PBK 回填 | 仍需在 Admin 领域生成并回填 `product_business_key`；服务层只读不负责生成；回填未完成的产品在 API-01 列表/详情按可见性规则处理（不能伪造）。 |
| DocumentVersion 历史完整 | 直接读现有版本表，保留全部历史行；服务层映射 R03 五值 + `is_archived` 并校验当前有效；无物理删除/覆盖。 |
| 防 Morrishk 直连 DB | 只经 API；Morrishk 不持 DB URL/密码；需网络/防火墙/凭据不发放的运维约束（独立授权项）。 |
| 字段白名单/对象可见性 | 服务层 DTO 白名单最直接；对象级可见性在查询前/后校验，404/不存在统一 403(b)；Scope 与 F-03 Client allowlist 在同一鉴权层完成，易写负向测试。 |
| Admin BFF 历史版本查询 | 服务层可显式按 `include_history` 与验签 Client 用途查询全部/仅当前版本；最易实现与管理。 |
| 影响现有 Admin/Parser/v4 | 代码新增为主，不改写路径/不建触发器；对 Admin/Parser 写入无结构耦合；v4 `product_read` 完全隔离。需控制只读查询对数据库的连接/超时/慢查询影响。 |
| 性能 | 当前数据量近零无压力；数据增长后 join + filter + cursor 排序可依赖现有索引并后续加索引；比物化投影慢但可通过分页/索引/连接池缓存优化，且 R03 默认 no-store。 |
| 故障模式 | DB/连接失败→503、查询超时→504/503；应用 bug 风险由白名单 DTO/契约测试/输出边界重校验降低；无投影滞后故障。 |
| 回滚复杂度 | 低：路由/功能开关回退即恢复；无 schema 变更回滚；若后续加索引/DDL则单独回滚。 |
| 测试/运维成本 | 低到中：复用现有测试基础设施（DB 只读集成、API 合同测试、错误/权限负向测试）；运维无需新刷新作业。 |

## 3. 对比摘要

| 维度 | A 独立只读 Schema/View | B 物化投影 | C 服务层受控查询 |
|---|---|---|---|
| 投影 DDL/迁移 | 需要（schema/view/权限/可能索引） | 需要（表/索引/刷新作业/回填） | 投影不需要（PBK/唯一性/归档领域治理另需） |
| 新表/View/Schema | Schema+View | 物化表/物化视图+索引 | 无 |
| 历史 PBK 回填 | 需要（领域前置） | 需要（领域前置+投影回填） | 需要（领域前置） |
| 版本历史完整 | 视图保留全量，服务层校验 | 刷新逻辑必须保留全量 | 直接读全量 |
| 防直连 DB | API + 独立只读角色 | API + 投影只读角色 | API + 服务端只读查询边界 |
| 白名单/对象可见性 | SQL 列裁剪 + 服务层授权 | 投影列 + 服务层授权 | DTO 白名单 + 服务层授权（最直接） |
| Admin 历史查询 | 可行（服务层判定） | 可行（需保留历史） | 可行（最直接） |
| 对 Admin/Parser/v4 | 低（只读视图，注意性能） | 中高（写路径/刷新耦合） | 低（新增只读服务，不改写入） |
| 数据新鲜度/一致性 | 查询时一致 | 有刷新延迟/需失效控制 | 事务内一致 |
| 性能上限 | 中（可加索引） | 高 | 中（当前规模足够） |
| 维护/测试/运维成本 | 中高 | 高 | 低到中 |
| 故障模式 | 视图/权限/迁移不一致 | 滞后、刷新失败、重建 | DB/查询异常，边界清晰 |
| 回滚复杂度 | 中 | 高 | 低 |

## 4. 推荐方案与备选

### 推荐：方案 C（服务层受控查询）作为首期实现方向

**推荐理由**：
1. 当前数据规模极小（products/identities/links 均 0，documents/versions 各 2），性能不是瓶颈；R03 首期默认 Mode R/no-store，不需要物化加速。
2. 无需为只读投影新增表/View/Schema/刷新作业，能最小化 DDL 与回滚面，最符合当前“先冻结契约、分阶段授权”的边界。
3. 事务内直接读取 `products/product_identities/documents/document_versions/product_documents`，最容易保证 `current_version_id` 一致性校验、PRIMARY 唯一性校验、版本历史完整性及失败关闭，不会引入投影陈旧问题。
4. 对象可见性、Scope、F-03 Client allowlist、错误 envelope 与 DTO 白名单集中在服务层，便于合同测试和负向测试。

**代价/前置条件**：
- 仍需完成独立领域治理：D-02 PBK 生成/产品级不可变绑定/历史回填，D-13 版本状态/归档字段对齐与 `current_version_id` 清理，D-05 PRIMARY 唯一性约束；这些不是方案 C 自动解决，必须在 S1/S2 授权后另行实施。
- 需明确只读 DB 连接/只读事务与查询超时、连接池保护；禁止把 Repository/ORM 或内部字段直接暴露给 API。
- 若未来数据量/查询 QPS 导致性能问题，再评估加索引或方案 A 的独立只读 schema/view；以实测指标触发，不预先引入方案 B 复杂度。

### 备选：方案 A（独立只读 Schema/View）

适用于：Owner 希望数据库层强制最小权限/字段白名单，且愿意承担 DDL 迁移与视图维护；或后续需要把读取投影与 Admin 基表进一步解耦。前置条件：完成 PBK/版本/PRIMARY 领域治理；设计 security_invoker/owner 权限、搜索路径与只读角色；提供可回滚迁移与权限负向测试。

### 不推荐首期：方案 B（物化投影）

仅在后续出现明确的查询性能/隔离需求且证明服务层/视图无法满足时考虑；否则刷新机制、延迟一致性、故障模式、存储与运维成本相对于 R03 首期规模过高。

## 5. 明确声明

- 本报告仅完成比较与推荐；**D-03 仍为 `OWNER_DECISION_REQUIRED`**，不构成方案选择或实施授权。
- 本报告不批准任何 DDL、视图、表、索引、角色权限、迁移、回填或投影代码；S1 内部只读查询实施仍 `NOT_GRANTED`。
- 方案推荐不改变 R03 `OWNER_FROZEN`、WO-03 整体 `PROPOSED_NOT_APPROVED`、D-15/D-16 `OWNER_DECISION_REQUIRED`。
