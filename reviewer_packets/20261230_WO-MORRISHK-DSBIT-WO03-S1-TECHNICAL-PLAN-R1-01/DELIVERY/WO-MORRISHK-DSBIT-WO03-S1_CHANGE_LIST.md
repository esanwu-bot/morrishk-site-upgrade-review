# WO-MORRISHK-DSBIT-WO03-S1 变更清单（R1）

| 字段 | 内容 |
|---|---|
| 文档编号 | `WO-MORRISHK-DSBIT-WO03-S1-CHANGE-LIST`（R1 修订） |
| 修订日期 | 2026-12-30（Asia/Shanghai） |
| 修订依据 | 对提交 `a58925651f4053ffa5ceccdfd9347cf127a0400d` 的 `NEEDS_REVISION`；F-01～F-12 与 PBK 编码表述 |
| 合同基线 | Business API v1 R03 @ `e84940b0b5b98c395b1302c3e30cc76e0cfc9c39`（`OWNER_FROZEN`） |
| 授权状态 | 全部变更 `NOT_GRANTED` / `PROPOSED_NOT_APPROVED`；WO-03 整体 `PROPOSED_NOT_APPROVED`；S1～S5 `NOT_GRANTED` |
| 性质 | 变更设计清单，未执行；不构成实施、DDL、回填或配置授权；R1 待复核 |

## 1. 变更分级、依赖与迁移顺序

- **A 类（必须受控授权）**：DDL、回填/修复、数据库角色/ACL、真实 Keycloak/OAuth 配置、生产部署、业务源仓库 Push。
- **B 类（S1 源码实施需授权）**：Ds Bit Admin 源码/测试修改（仅领域基线与服务层只读查询，不含 v4 与 Morrishk）。
- **C 类（测试/文档准备）**：隔离 fixture、迁移/回滚 dry-run、方案文档；仍需授权范围内执行。
- **强制顺序（F-02）**：
  1. 只读 preflight（`S1-SRC-13`/`S1-DATA-04/05`）全部通过。
  2. 停 Admin 写（维护只读窗口），执行 **`0004-A`**（PBK nullable/CHECK/部分唯一/UPDATE 不可变触发器/INSERT 必填触发器）及 **`0005`**（版本五值/`is_archived`/现有复合 FK 断言或补建/软 unlink 约束与触发器/**同一事务内按 §3 DATA-03 规则恢复 ARCHIVED 历史**）。
  3. 部署唯一新版 Admin（写 PBK、软 unlink、无 `ARCHIVED` 写入），禁止旧版 Admin 并发写；旧版无 PBK 的 INSERT 被触发器 fail-closed 拒绝。
  4. 执行 **`S1-DATA-01`**（PBK 幂等回填，仅 NULL→合法、正常写权限、不绕过触发器）；复核 0 NULL/0 重复/全格式/无 `ARCHIVED`/指针一致。
  5. 复核通过后执行 **`0004-B`**：`products.product_business_key SET NOT NULL`。
  6. 恢复 S1 隔离测试/验证；S1-C 正式只读角色未完成前不进入 S2 对外暴露。
- **明确不包含**：修改 `src/icpdf/api/*` v4、Morrishk foundation 源码、真实 Keycloak/Realm/Client/Scope/ACL/allowlist 配置、生产/预发部署、真实业务数据启用、业务源仓库 Push/Merge/Rebase。

## 2. 数据库变更清单（全部 `NOT_GRANTED`）

| 变更 ID | 对象 | 建议 DDL/变更 | 原因/依据 | 回滚/失败处理 |
|---|---|---|---|---|
| `S1-DB-01A` | `dsbit_admin.products`（PBK 扩展阶段） | 新增 `product_business_key text NULL`；`CHECK (product_business_key IS NULL OR product_business_key ~ '^prd_[0-7][0-9A-HJKMNP-TV-Z]{25}$')`；部分唯一索引 `(product_business_key) WHERE product_business_key IS NOT NULL`；函数/触发器 `BEFORE UPDATE`：非空 PBK 禁止修改/清空，仅允许 `NULL → 合法 PBK`；`BEFORE INSERT`：新插入必须非空 PBK（阻断旧创建路径） | D-02/F-01/F-02；编码：128-bit 无符号整数，MSB-first 固定宽度 26 位 Crockford Base32，高位补 2 个零位 | 仅未对外暴露且经批准时按快照回滚；一旦分配永久保留；禁止清空/复用；保留 `product_identities` 旧列不动 |
| `S1-DB-01B` | `dsbit_admin.products`（PBK 收紧阶段） | 仅在 `S1-DATA-01` 验证通过后，事务内 `ALTER COLUMN product_business_key SET NOT NULL`；前置断言 `NULL=0/duplicate=0/非法格式=0/触发器有效` | F-02 两阶段迁移 | `NOT NULL` 在 PBK 已分配/可能暴露后不回退为可空；失败停止不提交 |
| `S1-DB-02` | `dsbit_admin.products` | 新增 `data_version bigint NOT NULL DEFAULT 1 CHECK (data_version >= 1)` | §3.4 F-06 | 未对外暴露前可按审批 DROP；已暴露不回退版本号 |
| `S1-DB-03` | `dsbit_admin.document_versions`、`documents` | 新增 `is_archived boolean NOT NULL DEFAULT false`；删除旧六值 CHECK，新增五值 CHECK（`REGISTERED/VALID/SUPERSEDED/WITHDRAWN/INVALIDATED`）；preflight 断言 `documents(document_id,current_version_id) → document_versions(document_id,version_id) ON DELETE RESTRICT` 存在有效（S0 本地实库已确认）；缺失则先补建复合 FK/唯一约束；`ARCHIVED` 数据按 `S1-DATA-03` 在 `0005` 事务恢复 | D-13/F-03/F-08 | 已迁移归档历史保留；禁止写回 `ARCHIVED`；跨文档外键不可删除；失败回滚 CHECK/列变更 |
| `S1-DB-04` | `dsbit_admin.product_documents` | 新增 `unlinked_at timestamptz NULL`、`unlinked_by text NULL`、`unlink_reason text NULL`；CHECK：三字段全 NULL 或全非 NULL 且 `unlinked_by/unlink_reason` 去空白非空；`BEFORE UPDATE` 触发器禁止修改已解除行的 unlink 字段及历史关联键；删除旧三元组唯一约束，新增 active 三元组部分唯一、每产品单 active PRIMARY 部分唯一 `(product_id) WHERE relation_role='PRIMARY' AND unlinked_at IS NULL`、active 排序索引；preflight 断言对 `products/documents` 外键均 RESTRICT/NO ACTION | D-05/F-07/F-12 | 历史 unlinked 行不得删除；父行 DELETE 被 RESTRICT 拦截；禁止回滚到物理 DELETE；迁移失败停止 |
| `S1-DB-05` | 数据库角色/ACL（**必选，F-05**） | 新建独立 `dsbit_business_read`（非 owner/非 app）：`dsbit_admin` schema `USAGE` + 仅五表 `SELECT`；撤销写/DDL/TRIGGER/REFERENCES/CREATE；不得访问 `product_read` 或其他 schema；`DSBIT_V1_READ_DATABASE_URL` 仅用该角色 | C 方案最小权限；`S1-C` 单独授权但为 S2 对外暴露前置门禁，不是长期可选项 | 撤销新角色/GRANT 回滚；不影响现有 owner/app/ro；正式角色未完成前 S2 不得对外暴露 |
| `S1-DB-06` | 迁移脚本（拆分） | `0004A_s1_pbk_expand.sql` + rollback；`0005_s1_version_link_foundation.sql` + rollback；`0004B_s1_pbk_enforce.sql` + rollback；不得修改已验收 `0002/0003`；每个脚本事务内 preflight/DDL，失败不提交半套 | F-01/F-02/F-03/F-07/F-12 | 按阶段独立回滚；`0004-B` 在已暴露后不回退；回滚脚本同样禁止绕过触发器/删除历史 |

## 3. 数据回填/修复变更清单（全部 `NOT_GRANTED`）

| 变更 ID | 名称 | 范围/逻辑 | 幂等与安全 | 验收 |
|---|---|---|---|---|
| `S1-DATA-01` | PBK 历史回填工具（`0004-A` 后、`0004-B` 前） | preflight 统计 NULL/重复/非法/旧 identity PBK 非空与不一致；仅对 `products.product_business_key IS NULL` 行按 `product_id` 排序分批 `FOR UPDATE`；正常写权限执行 `UPDATE` 由触发器允许 NULL→合法；不得复制 identity 旧值；逐条/批次写审计并与业务更新同事务；完成后验证 0 NULL/0 duplicate/格式全通过 | 幂等跳过非空；CSPRNG；不设置 `session_replication_role`/不禁用触发器/不使用 owner 绕过；本地 products=0 为空操作 | 合成产品集合全部合规；重复执行无变化；审计完整；旧 identity 值不一致不影响新值；未触发触发器异常 |
| `S1-DATA-02` | 当前版本指针修复工具 | 只读 preflight 检查：跨文档归属、非 VALID、已归档、当前指针指向 `ARCHIVED`；经 Owner/Admin 显式批准后，在锁 `documents→versions→active linked products` 事务中置 NULL 或显式选有效版本；写审计并同事务递增受影响 active 关联产品 `data_version` | 默认 dry-run；幂等；不自动提升旧版；仅隔离合成数据演练；本地 `DOC-V101-STAGEB1` 仅列为待审批数据，不执行修复 | 修复后所有非空指针同文档/VALID/非归档；active 关联产品版本号各 +1 一次；无跨文档/归档指针 |
| `S1-DATA-03` | ARCHIVED 历史恢复 | 对 `version_state='ARCHIVED'` 行：候选事件 `audit_events(event_code='AUD-ADM-004', object_type='document', object_id=document_id, before_values->>'document_version'=document_version, after_values->>'version_state'='ARCHIVED', before_values->>'version_state' IN 五值)`；按 `occurred_at DESC, audit_id DESC`；要求唯一候选且前态 ∈ `{WITHDRAWN,INVALIDATED}`，否则停止并输出冲突清单；置 `is_archived=true, version_state=前态` | 与 `0005` 同事务/preflight；缺失/重复不同前态/不匹配/审计读失败均 fail-closed；当前本地 ARCHIVED=0 | 迁移后无 `version_state='ARCHIVED'`；归档行有确定证据；冲突样本全部触发停止而非猜测 |
| `S1-DATA-04` | `product_documents` 冲突与 FK 规则 preflight | 检查每产品多 active PRIMARY、重复 active 三元组、对 `products/documents` 外键 delete 规则非 RESTRICT/NO ACTION；发现即停止 | 只读 preflight；当前 links=0 | 冲突/级联样本触发失败关闭；无冲突样本迁移成功 |
| `S1-DATA-05` | 文档指针/版本组合 preflight | 检查所有非空 `current_version_id` 同文档（复合 FK）、版本存在、状态 VALID、`is_archived=false`；检查非空指针指向待迁移 ARCHIVED 行；输出逐行清单，异常停止 | 只读；不修复、不选版本 | 跨文档/非 VALID/归档指针清单完整；无异常才允许 `0005` |

## 4. 源码变更清单（B 类，全部未实施）

### 4.1 新增文件/模块

| 变更 ID | 文件（建议路径） | 内容 | 依赖 |
|---|---|---|---|
| `S1-SRC-01` | `admin/src/dsbit_admin/product_key.py` | 128-bit CSPRNG PBK 生成、MSB-first 固定 26 位 Crockford（高位补 2 个零位）、严格校验；禁派生/别名；纯函数 | D-02/F-01/F-02 |
| `S1-SRC-02` | `admin/src/dsbit_admin/business_read/__init__.py` | 内部服务导出（不对外路由） | C 方案 |
| `S1-SRC-03` | `admin/src/dsbit_admin/business_read/models.py` | `CallerPurpose`/`CallerContext`/`RequestContext`/`ProductFilters`/冻结 DTO | R03 §3/§6 |
| `S1-SRC-04` | `admin/src/dsbit_admin/business_read/errors.py` | 领域错误与状态/业务码/内部原因映射 | D-14 |
| `S1-SRC-05` | `admin/src/dsbit_admin/business_read/allowlist.py` | allowlist 解析/重复/冲突/共享 Client fail-closed、purpose/历史权限 | F-03/D-08 |
| `S1-SRC-06` | `admin/src/dsbit_admin/business_read/cursor.py` | opaque cursor 签名/kind/filter/sort 绑定/篡改 400 | R03 §6.1 |
| `S1-SRC-07` | `admin/src/dsbit_admin/business_read/repository.py` | READ ONLY、显式列 SELECT、四类查询、active 过滤/分页/排序、当前指针不变量与 503 | C/D-05/D-13 |
| `S1-SRC-08` | `admin/src/dsbit_admin/business_read/service.py` | `ProductCatalogReadService` 四接口、白名单 DTO、审计、无缓存 | C/R03 |
| `S1-SRC-09` | `admin/src/dsbit_admin/business_read/policy.py` | C-01 待确认的三闸门策略、文档/版本可见性、403(b) 内部原因 | C-01 |
| `S1-SRC-10` | `admin/src/dsbit_admin/business_read/audit.py` | `ReadAuditSink` + JSONL：文件 ACL、锁、append、fsync、seq/hash chain/HMAC、轮转、fail-closed；生产 sink 留待 S2/S3 | F-09 |
| `S1-SRC-11` | `admin/src/dsbit_admin/business_read/config.py` | 只读 URL（必须只读角色）、allowlist、cursor secret、audit 路径/HMAC、issuer/JWKS、超时；缺失/弱值 fail-closed | D-08/F-05 |
| `S1-SRC-12` | `admin/src/dsbit_admin/business_read/auth_context.py` | 受信任认证适配接口（S2 验签后转 CallerContext）；S1 仅接口/夹具 | D-07/F-03 |
| `S1-SRC-13` | `admin/src/dsbit_admin/tools/wo03_s1_preflight.py` | 只读 preflight：PBK/版本/当前指针/归档/关联/FK 规则/旧 identity 差异/权限 | 全部 A 类前置 |
| `S1-SRC-14` | `admin/src/dsbit_admin/tools/wo03_s1_backfill_pbk.py` | PBK 回填 CLI：默认 dry-run；显式执行时正常写权限/事务/审计，不绕过触发器 | S1-DATA-01 |
| `S1-SRC-15` | `admin/src/dsbit_admin/tools/wo03_s1_reconcile_versions.py` | 当前指针/ARCHIVED 恢复 CLI：默认 dry-run、显式确认/审计/锁顺序 | S1-DATA-02/03 |
| `S1-SRC-16` | `admin/src/dsbit_admin/data_version.py` | `AggregateVersionTracker`：事务内受影响产品去重、按 product_id 排序、提交前每产品原子 `+1` 一次；防重复/防绕过 | F-06 |
| `S1-SRC-17` | `admin/src/dsbit_admin/tools/wo03_s1_audit_verify.py` | JSONL 审计链/序号/HMAC 校验工具（只读，输出断链/缺口报告） | F-09 |
| `S1-SRC-18` | `admin/src/dsbit_admin/tools/wo03_s1_migration_gate.py` | 迁移阶段门禁检查：确认 `0004-A`→回填验证→`0004-B` 顺序、条件与哈希，不满足即拒绝 | F-02 |
| `S1-SRC-19` | `admin/src/dsbit_admin/business_read/identity_status.py` | identity_status 安全映射：仅 CONFIRMED→双 CONFIRMED；其他状态不输出（不可见）；C-02 未确认不得新增映射 | F-04 |
| `S1-SRC-20` | `admin/src/dsbit_admin/models.py` | Product 增 PBK/data_version；DocumentVersion 增 is_archived；Link 增 unlink 字段；移除 `DocumentVersionState.ARCHIVED`；**不将旧 identity PBK 作为规范字段读取** | 兼容旧序列化测试；旧字段仅保留历史 |
| `S1-SRC-21` | `admin/src/dsbit_admin/enums.py` | `DocumentVersionState` 五值；独立归档动作/审计；IdentityState 六值不变（不新增猜测映射） | 兼容迁移 |
| `S1-SRC-22` | `admin/src/dsbit_admin/service.py` | 见 §4.2 详细修改；统一锁顺序、data_version tracker、PBK 旧字段停用、软 unlink、归档独立方法、当前指针清空、三闸门/映射安全 | 高影响，全量回归 |
| `S1-SRC-23` | `admin/src/dsbit_admin/postgres_store.py` | 新列映射/更新；`unlink_document` UPDATE；唯一冲突映射；`get_document_for_update`/产品锁/`bump_product_data_versions` 辅助；不隐式递增以免重复；保持 0002/0003 兼容 | SQL 参数化；集成测试 |
| `S1-SRC-24` | `admin/src/dsbit_admin/config.py` | 迁移/回填/审计配置仅显式开关，默认关闭；不改变旧默认行为 | 不自动启用 |
| `S1-SRC-25` | `admin/README.md` 或 `docs/` | 新增 S1 R1 运行/迁移/回滚/审计验证手册（不构成部署授权） | 文档 |
| `S1-SRC-26` | `admin/migrations/0004A_s1_pbk_expand.sql` / `.rollback.sql`、`0005_s1_version_link_foundation.sql` / `.rollback.sql`、`0004B_s1_pbk_enforce.sql` / `.rollback.sql` | 分阶段 DDL/约束/触发器/回滚；不改 0002/0003 | F-01/F-02/F-03/F-07/F-12 |

### 4.2 `service.py` 详细修改点

- `create_product`：在同一事务生成/写入 `products.product_business_key` 和 `data_version=1`，写审计；旧 identity PBK 不再写入非空值；测试注入审计失败时全部回滚。
- `update_product`：保存后通过 tracker 对产品递增一次 `data_version/updated_at`。
- 身份路径：`submit_identity`、`supplement_brand`、`confirm_identity`、`reject_identity`、`flag_identity_conflict`、`adjudicate_identity` 均不写入旧 identity PBK；凡身份状态/字段/当前身份变化，tracker 递增产品一次；不得新建 `PENDING_BRAND/PENDING` 合并映射。
- `execute_action`：`reconfirm_identity`（CONFIRMED→PENDING_REVIEW）和生命周期/发布同步/可见性变化保存后递增一次；发布失败 `MISMATCH` 路径同样递增。
- `register_document`：无既有 active link 时不递增产品；`add_document_version`：保存文档后锁 active 关联产品并同事务各递增一次；`_update_version_terminal` 若改变版本对外 `updated_at`/摘要，同事务递增 active 关联产品一次，纯审计元数据不递增。
- `change_document_version_state`：锁文档→版本→active 关联产品；目标 `WITHDRAWN/INVALIDATED`（或当前版本变成非 VALID）时同事务将 `current_version_id=NULL`，不自动提升；所有 active 关联产品同事务各递增一次；审计与保存同事务。
- 新增 `archive_document_version`：锁顺序同上；归档当前版本时先置空指针或拒绝需显式处理；仅置 `is_archived=true`，不改 `version_state`；递增 active 关联产品一次并审计。
- `link_document`/`unlink_document`：统一锁顺序 `documents → products → product_documents`；active 预检与唯一冲突；unlink 软更新三字段（非空原因/操作者/时间）并写审计；不物理 DELETE；递增对应产品一次。
- `_reevaluate_products_for_document`：锁 active 关联产品按 product_id 升序；在调用方同一事务递增一次（tracker 去重），不得单独重复递增。
- 所有写路径通过 `AggregateVersionTracker`；禁止在 `postgres_store.py` 内自动递增导致重复计数。

### 4.3 明确不修改

- `src/icpdf/api/{app.py,handlers.py,models.py,jwt_verifier.py,config.py,server.py,postgres_repository.py}` 等 v4：S1 不改、不复用 v4 `product_read`。
- Morrishk foundation/rev1 源码与分支：不合并/不切换/不修改。
- 现有 `0002/0003` 迁移与已验收基线；不重写历史。

## 5. 配置/环境项清单（仅设计，未写入）

| 变更 ID | 配置项（建议名） | 默认/约束 | 授权属性 |
|---|---|---|---|
| `S1-CFG-01` | `DSBIT_V1_READ_DATABASE_URL` | 必须使用独立只读角色 `dsbit_business_read`（非 owner/app），指向 `dsbit_admin`，禁 `product_read`/v4；缺失或角色非只读启动失败 | S1-C 单独授权；S2 前置 |
| `S1-CFG-02` | `DSBIT_V1_CLIENT_ALLOWLIST` | 服务端 JSON/文件；client 唯一、purpose 限定；不可由请求提供；重复/冲突 fail-closed | S1 fixture；真实值 S3 |
| `S1-CFG-03` | `DSBIT_V1_CURSOR_SECRET` | ≥32 bytes 高熵，仅服务端；无默认硬编码；缺失/弱值失败 | S1 测试临时；生产另授权 |
| `S1-CFG-04` | `DSBIT_V1_READ_AUDIT_LOG` | 专用目录/文件 ACL、锁、fsync、hash chain/HMAC、轮转；不可写/IO 失败 fail-closed；S1 仅测试/证据，生产 WORM/SIEM 另行授权 | S1 测试临时；生产 S2/S3 |
| `S1-CFG-05` | `DSBIT_V1_JWT_ISSUER` / JWKS 派生 | 精确 issuer、`aud=dsbit-business-api`；S1 fixture；真实值 S3 | S3 |
| `S1-CFG-06` | `DSBIT_V1_QUERY_TIMEOUT_SECONDS` | 查询超时映射 503/504；不返回内部异常 | 测试可调；生产另确认 |
| `S1-CFG-07` | `DSBIT_V1_AUDIT_HMAC_KEY` | ≥32 bytes 独立密钥，不入库/日志/仓库；缺失/弱值启动失败；生产密钥管理 | S1 测试临时；生产 S2/S3 |

## 6. 测试与验收变更清单

| 变更 ID | 文件/用例组（建议） | 覆盖 |
|---|---|---|
| `S1-TEST-01` | `admin/tests/test_wo03_s1_product_key.py` | 编码 0/2^128-1/随机、非法输入；DB 触发器拒改/清空非空 PBK、仅 NULL→合法；INSERT 触发器拒旧路径 NULL；创建+审计同事务回滚；回填幂等/不绕过触发器/不复制旧值；旧 identity PBK 非空/不一致时只读新列；`0004-A/0004-B` 顺序 |
| `S1-TEST-02` | `admin/tests/test_wo03_s1_version_model.py` | 五值/`is_archived`；ARCHIVED 恢复唯一/缺失/重复/多前态/不匹配停止；复合 FK 存在/跨文档拒绝；指针 NULL 默认空集合/Admin 历史可读；非 VALID/归档/非法 503；WITHDRAWN/INVALIDATED/归档清指针不提升；锁顺序与并发冲突 |
| `S1-TEST-03` | `admin/tests/test_wo03_s1_product_documents.py` | active PRIMARY 唯一并发/预检；多 PRIMARY preflight；三字段 CHECK 全合法/非法组合；已解除行不可修改/清空；重链新行；父产品/文档 DELETE 被 RESTRICT 拒绝；FK 非 CASCADE 预检；document_count/current_primary 仅 active |
| `S1-TEST-04` | `admin/tests/business_read/test_service.py` | 四接口分页/排序/cursor、白名单、UTC/null、data_version、Mode R、不变量失败 503、403(b) 不泄露、CONFIRMED 映射；C-01/C-02 待确认标注 |
| `S1-TEST-05` | `admin/tests/business_read/test_auth_policy.py` | Scope、403(a) challenge、前台历史 403(b)、Admin allowlist 历史、共享/缺失 Client fail-closed、请求伪造无效、非 CONFIRMED 不可见且不输出 identity_status |
| `S1-TEST-06` | `admin/tests/business_read/test_visibility.py` | 三闸门可见性、隐藏/跨产品/未知统一 403(b)、文档/版本继承关联、不泄露总数/存在性、Admin 历史不扩展隐藏对象 |
| `S1-TEST-07` | `admin/tests/business_read/test_errors_audit.py` | 400/401/403a/403b/404/500/503/504、500 非空脱敏、correlation_id；JSONL 权限/并发不交错/fsync/磁盘满失败关闭/轮转链完整/篡改与 seq 缺口检测/HMAC 校验 |
| `S1-TEST-08` | `admin/tests/test_wo03_s1_migration.py` | `0004-A`/`0005`/`0004-B` forward/rollback、重复幂等、preflight 冲突停止、旧版插入失败、旧写/新写共存窗口拒绝、复合 FK/事务原子性、只读角色负向权限、隔离库迁移前后核对 |
| `S1-TEST-09` | `admin/tests/test_wo03_s1_data_version.py` | §3.4 所有写路径（create/update/identity/lifecycle/link/unlink/doc add/state/archive/parser/repair）每产品每事务恰好 +1；并发无丢失；多原因一次；回滚撤销；文档版本变化同事务递增全部 active 关联产品；纯审计/读/无关元数据不增；绕过检测 |
| `S1-TEST-10` | `tests/` 或 `admin/tests/` 回归 | v4 `src/icpdf/api` 全套既有测试不变通过；Admin 既有行为回归；无 Morrishk 改动；无 `product_read` 读取 |
| `S1-TEST-11` | `S1_EVIDENCE` | 测试日志/命令/提交哈希/迁移回滚 dry-run/A-B 门禁输出/审计校验报告/SHA-256 清单/未验证项披露（真实 Keycloak/生产/真实数据） |

### 6.1 运维/证据项

| 变更 ID | 项目 | 内容 | 边界 |
|---|---|---|---|
| `S1-OPS-01` | S1 运行与回滚手册 | 停写窗口/0004-A+0005→新版 Admin 部署→DATA-01 回填→0004-B 顺序、锁顺序、审计验证、回滚限制、失败停止 | 不构成生产部署授权 |
| `S1-OPS-02` | 隔离测试库生命周期 | 隔离库/schema/角色建立、迁移、合成 fixture、测试后清理；不触碰基线/生产 | 仅授权隔离环境 |
| `S1-OPS-03` | 只读角色验收记录 | `dsbit_business_read` 授权、负向权限、URL 角色断言、S2 前置门禁证据；`S1-C` 单独授权 | 正式配置另授权 |

## 7. 回滚方案（按变更组）

| 组 | 回滚步骤 | 不可逆/限制 |
|---|---|---|
| PBK (`0004-A/0004-B`,`S1-DATA-01`) | 未对外暴露且经批准可恢复迁移前备份；否则保留 `products.product_business_key`、触发器和 `NOT NULL`，仅回滚代码；PBK 回填可幂等重跑 | **一旦分配/对外暴露永久不可变**：不得清空、重生成、复用、回到 identity 旧值；不得回滚到允许无 PBK 插入的旧写路径；不得禁用触发器绕过回填；旧 identity 列保留历史不清理 |
| 版本 (`0005`,`S1-DATA-02/03`) | 停用新状态/归档写路径；保留五值/`is_archived`/复合 FK/恢复审计；不得写回 `ARCHIVED`；DDL 未上线前按脚本回滚 | 已迁移归档历史不得丢；当前指针修复需备份/审计；跨文档复合 FK 不可移除；读取不变量失败 503 优先 |
| 关联 (`0005`) | 停用写路径/回滚代码但不回滚到物理 DELETE；保留历史 unlinked 行与不可变触发器；迁移冲突需人工处理不自动选主 | 物理删除不可恢复；父记录 DELETE 必须继续 RESTRICT；禁止级联删除历史关联 |
| 数据版本 (`S1-DB-02`,`S1-TEST-09`) | 代码回滚不降低已提交版本号；若列未对外暴露可按审批 DROP | 已对外暴露版本号不回退；回滚不得产生漏增/重复增路径 |
| 服务层 (`S1-SRC-01..26`) | 功能开关/代码回退；v4 独立不受影响；按授权收回配置/角色；不清除已写审计 | 不得回退为直连 Admin ORM/绕过白名单；审计日志保留不复用；不得重新启用 `product_read` |
| 角色/配置 (`S1-DB-05`,`S1-CFG-*`) | 撤销 `dsbit_business_read` GRANT/移出新配置/清理临时 fixture/密钥；重新验证旧角色未受影响 | 正式角色未完成前 S2 不得对外暴露；生产密钥不得入库/日志；Keycloak 不在 S1 |

## 8. 建议的 S1 实施授权拆分（尚未提交、尚未授权）

| 授权组 | 范围 | 仍禁止 |
|---|---|---|
| `S1-A` 领域代码+隔离测试 | Ds Bit Admin `product_key.py`、`data_version.py`、`business_read/*`、models/enums/service/postgres_store/tools/测试；仅隔离本地测试库/合成数据；不执行正式 DDL/回填 | v4/Morrishk 源码；真实 Keycloak；生产/预发；源仓库 push/merge/deploy |
| `S1-B1` 隔离库扩展阶段 | 隔离测试库执行 `0004-A`+`0005`、preflight、PBK 回填/ARCHIVED 恢复/指针修复 dry-run 与合成数据；不接触真实业务数据/生产 | 不执行 `0004-B` 直到回填验证；生产/真实数据启用；生产 DDL；未授权角色 ACL |
| `S1-B2` 隔离库收紧阶段 | 隔离测试库复核后执行 `0004-B` `SET NOT NULL` 与最终验证；不接触生产/真实数据 | 生产 DDL；回退已分配 PBK；清空/重生成 PBK |
| `S1-C` 只读角色/ACL（**必选，S2 前置**） | 隔离/测试环境创建 `dsbit_business_read` 仅五表 SELECT，验证负向写/DDL/越权；正式实施另行授权并作为 S2 门禁 | 生产角色/ACL 未单独授权不得实施；不得复用 owner/app；不得访问 `product_read` |
| `S1-D` 文档/证据 | 提交 R1 方案/变更清单/测试报告/迁移回滚证据/SHA256/审计验证 | 任何未列明实施/配置/部署/推送 |

## 9. 变更前必须确认项（阻塞实现）

1. `C-01` 可见性三闸门是否作为 API-01～04 唯一产品可见性规则；Admin BFF 历史视图是否仅扩展版本历史、不扩展隐藏产品/文档可见性。
2. `C-02` 非 CONFIRMED 身份到 R03 `identity_status` 的映射；**R1 不提供合并默认值**；三闸门下公开读取不输出非 CONFIRMED，若需输出须逐项映射/合同澄清后 Owner 确认。
3. `C-03` 是否接受新增 `products.data_version` 及 §3.4 精确递增规则。
4. `C-04` 当前指针不一致数据（含本地样本 `DOC-V101-STAGEB1`）的正式修复策略。
5. `C-05` 档案/未链接历史是否仅 Admin 内部可查、不进入 WO-03 API。
6. 真实 Keycloak 与正式 `dsbit_business_read` 角色/ACL 需 S3/S1-C 独立授权；S1 仅测试夹具/隔离角色，不宣称真实认证链路或正式只读角色已通过。

以上确认不影响本 R1 变更清单作为技术方案输入；未确认前不得进入源码/DDL 实施。WO-03 整体仍 `PROPOSED_NOT_APPROVED`，S1～S5 仍 `NOT_GRANTED`。
