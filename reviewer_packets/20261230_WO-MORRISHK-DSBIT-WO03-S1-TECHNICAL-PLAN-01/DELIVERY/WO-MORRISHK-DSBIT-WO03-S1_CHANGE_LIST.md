# WO-MORRISHK-DSBIT-WO03-S1 变更清单

| 字段 | 内容 |
|---|---|
| 文档编号 | `WO-MORRISHK-DSBIT-WO03-S1-CHANGE-LIST` |
| 编制日期 | 2026-12-30（Asia/Shanghai） |
| 合同基线 | Business API v1 R03 @ `e84940b0b5b98c395b1302c3e30cc76e0cfc9c39`（`OWNER_FROZEN`） |
| Owner 决策 | D-03=C（服务层受控查询）；D-15=foundation（规范基线）；2026-12-30 `OWNER_DECIDED` |
| 授权状态 | 全部变更 `NOT_GRANTED` / `PROPOSED_NOT_APPROVED`；WO-03 整体 `PROPOSED_NOT_APPROVED`；S1～S5 `NOT_GRANTED` |
| 性质 | 变更设计清单，未执行；不构成实施、DDL、回填或配置授权 |

## 1. 变更分级与依赖

- **A 类（必须受控授权）**：数据库 DDL、数据回填/修复、数据库角色/ACL、真实 Keycloak/OAuth 配置、生产部署、业务源仓库 Push。
- **B 类（S1 源码实施需授权）**：Ds Bit Admin 源码/测试修改（仅领域基线与服务层只读查询，不含 v4 与 Morrishk）。
- **C 类（测试/文档准备）**：隔离测试 fixture、迁移/回滚 dry-run 记录、方案文档；仍需在授权范围内执行。
- 依赖顺序：`S1-DB-01/02/03/04` preflight → DDL 迁移 → `S1-DATA-01/02`（合成/隔离测试）→ `S1-SRC-*` 服务层与领域代码 → 测试 → 独立复核。
- **明确不包含**：修改 `src/icpdf/api/*` v4、Morrishk foundation 源码、Keycloak/Realm/Client/Scope/ACL/allowlist 实际配置、生产/预发部署、真实业务数据启用、业务源仓库 Push/Merge/Rebase。

## 2. 数据库变更清单（全部 `NOT_GRANTED`）

| 变更 ID | 对象 | 建议 DDL/变更 | 原因/合同依据 | 回滚/失败处理 |
|---|---|---|---|---|
| `S1-DB-01` | `dsbit_admin.products` | 新增 `product_business_key text NULL`；`CHECK (product_business_key IS NULL OR product_business_key ~ '^prd_[0-7][0-9A-HJKMNP-TV-Z]{25}$')`；部分唯一索引 `products_product_business_key_uq (product_business_key) WHERE product_business_key IS NOT NULL`；回填验收后 `SET NOT NULL` | D-02/F-04：产品级不可变 PBK；现有值在 identity 且全空 | 先备份/快照；未回填前可回滚 DDL；一旦分配并对外暴露，禁止清空/复用，仅回滚代码；详见 §7 |
| `S1-DB-02` | `dsbit_admin.products` | 新增 `data_version bigint NOT NULL DEFAULT 1`，`CHECK (data_version >= 1)` | API-01/02 响应 `data_version` 随身份/关联变化；现有 `row_version` 不等价 | 新增列对旧代码向后兼容；未对外暴露前可回滚 DROP COLUMN；已对外暴露不回退版本号 |
| `S1-DB-03` | `dsbit_admin.document_versions` | 新增 `is_archived boolean NOT NULL DEFAULT false`；删除原允许六值（含 `ARCHIVED`）的 CHECK，新增 `version_state IN ('REGISTERED','VALID','SUPERSEDED','WITHDRAWN','INVALIDATED')`；preflight 将现有 `ARCHIVED` 行按审计恢复原状态并置 `is_archived=true`，无法恢复则停止 | D-13：五值状态 + 独立归档属性；禁止 `version_state='ARCHIVED'` | 迁移事务化；失败回滚 CHECK/列变更；已迁移归档状态保留，禁止还原为 `version_state='ARCHIVED'` |
| `S1-DB-04` | `dsbit_admin.product_documents` | 新增 `unlinked_at timestamptz NULL`、`unlinked_by text NULL`、`unlink_reason text NULL`；删除旧 `product_documents_unique(product_id,document_id,relation_role)`；新增部分唯一 `product_documents_active_unique(product_id,document_id,relation_role) WHERE unlinked_at IS NULL`；新增部分唯一 `product_documents_active_primary_uq(product_id) WHERE relation_role='PRIMARY' AND unlinked_at IS NULL`；建议增加 active 排序索引 `(product_id, relation_role, linked_at DESC, document_id) WHERE unlinked_at IS NULL` | D-05：每产品最多一个 active PRIMARY；unlink 保留历史；允许重新关联新行 | 旧代码插入默认 NULL 仍可运行；回滚前必须确认无物理删除逻辑回归；历史 unlinked 行不得删除；失败先停写/回滚迁移 |
| `S1-DB-05` | 数据库角色/ACL（可选但建议） | 新建只读角色（建议名 `dsbit_business_read`）仅授予 `dsbit_admin` schema `USAGE` + 必要 5 表 `SELECT`（products/product_identities/documents/document_versions/product_documents）；不授予写权限；迁移/回填使用独立受控角色 | C 方案最小权限；Morrishk 无 DB 凭据；读取服务只读连接 | 撤销角色/GRANT 即回滚；不影响现有 owner/app/ro 角色；**账号/ACL 变更单独授权** |
| `S1-DB-06` | 迁移脚本 | 新增 `admin/migrations/0004_wo03_s1_domain_foundation.sql` 与 `0004_wo03_s1_domain_foundation.rollback.sql`；不得修改已验收 `0002/0003` | 迁移可审计、可回滚 | 参见各变更；迁移前只读 preflight；禁止半套 DDL 隐式提交风险（PostgreSQL 事务内执行 DDL/preflight） |

## 3. 数据回填/修复变更清单（全部 `NOT_GRANTED`）

| 变更 ID | 名称 | 范围/逻辑 | 幂等与安全 | 验收 |
|---|---|---|---|---|
| `S1-DATA-01` | PBK 历史回填工具 | preflight null/重复/旧 identity 值；按 `product_id` 分批锁行；仅对 `products.product_business_key IS NULL` 生成并更新；逐条写审计/批次摘要；不得复制 identity 旧值；完成后验证 0 null/0 duplicate/格式 | 幂等跳过非空；CSPRNG；无客户端输入；本地隔离库当前 0 products 为空操作 | 合成产品集合回填后全部合规；重复执行无变更；审计完整 |
| `S1-DATA-02` | 当前版本指针修复工具 | 只读 preflight 列出 `current_version_id` 非空但指向非 VALID/已归档的记录；经 Owner/Admin 明确批准后执行：置 `current_version_id=NULL` 或显式指定有效版本；写审计，不自动提升旧版本 | 先 dry-run；每行版本条件/锁；幂等；本 S1 不执行真实修复，仅在隔离合成数据测试 | 修复后当前指针 100% 满足 null 或 VALID 且非归档；本地样本 `DOC-V101-STAGEB1` 仅作为待审批数据不在本次修改 |
| `S1-DATA-03` | ARCHIVED 历史恢复迁移数据 | 对 `document_versions.version_state='ARCHIVED'` 行从审计前后值恢复原非归档状态并置 `is_archived=true`；不能唯一恢复时停止并输出冲突清单 | 与 `S1-DB-03` 同一迁移事务/preflight；当前本地 ARCHIVED=0 | 迁移后无 `version_state='ARCHIVED'`；归档行 `is_archived=true` 且原状态可追溯 |
| `S1-DATA-04` | `product_documents` 冲突 preflight | 检测每产品多 active PRIMARY、重复 active 三元组；发现即停止，不静默选主/删除 | 只读 preflight；当前 links=0 | 合成冲突数据触发失败关闭；无冲突数据迁移成功 |

## 4. 源码变更清单（B 类，全部未实施）

### 4.1 新增文件/模块

| 变更 ID | 文件（建议路径，实施前确认命名） | 内容 | 依赖 |
|---|---|---|---|
| `S1-SRC-01` | `admin/src/dsbit_admin/product_key.py` | 128-bit CSPRNG PBK 生成、固定 26 位 Crockford 编码、正则校验、禁别名/小写/越界；纯函数可单测 | D-02/F-04 |
| `S1-SRC-02` | `admin/src/dsbit_admin/business_read/__init__.py` | 公开内部服务导出（仅 S1 内部接口，不对外 HTTP） | C 方案 |
| `S1-SRC-03` | `admin/src/dsbit_admin/business_read/models.py` | `CallerPurpose`、`CallerContext`、`RequestContext`、`ProductFilters`、冻结 DTO（ProductView/DocumentView/VersionView/Page） | R03 §3/§6 |
| `S1-SRC-04` | `admin/src/dsbit_admin/business_read/errors.py` | 领域错误层级与状态/业务码/内部原因映射（400/401/403a/403b/404/500/503/504） | D-14 |
| `S1-SRC-05` | `admin/src/dsbit_admin/business_read/allowlist.py` | 服务端 allowlist 解析/校验、重复/未知/共享 Client fail-closed、`FRONTEND_BFF/ADMIN_BFF` 用途判定、历史权限判定 | F-03/D-08 |
| `S1-SRC-06` | `admin/src/dsbit_admin/business_read/cursor.py` | opaque cursor 编码/解码/完整性签名、kind/filter/sort 绑定、非法/篡改 400 | R03 §6.1 |
| `S1-SRC-07` | `admin/src/dsbit_admin/business_read/repository.py` | 只读事务、显式列 SELECT、四类查询、active 关联过滤、分页/排序、对象可见性 join、当前版本不变量校验、失败关闭 503 | C/D-13/D-05 |
| `S1-SRC-08` | `admin/src/dsbit_admin/business_read/service.py` | `ProductCatalogReadService` 四个接口、业务规则、DTO 白名单映射、审计调用、无缓存 Mode R | C/R03 |
| `S1-SRC-09` | `admin/src/dsbit_admin/business_read/policy.py` | 对象可见性策略（建议 L6+SYNCED+CONFIRMED active）、文档/版本可见性关联解析、403(b) 内部原因分类 | C-01 待确认 |
| `S1-SRC-10` | `admin/src/dsbit_admin/business_read/audit.py` | ReadAuditSink 端口 + append-only JSONL/受控 sink 实现；白名单字段、fail-closed；不写业务表 | R03 §6.2/6.3 |
| `S1-SRC-11` | `admin/src/dsbit_admin/business_read/config.py` | v1 只读服务配置加载/校验（独立 DB URL、allowlist、cursor secret、audit、超时），缺失/冲突 fail-closed | D-08/C 方案 |
| `S1-SRC-12` | `admin/src/dsbit_admin/business_read/auth_context.py` | 受信任认证适配接口（S2 将 verify 后 `VerifiedCaller` 转 `CallerContext`）；S1 只做接口/夹具，不新增 OAuth 客户端/不改 Keycloak | D-07/F-03 |
| `S1-SRC-13` | `admin/src/dsbit_admin/tools/wo03_s1_preflight.py` | 只读 preflight：产品/版本/关联/PBK/权限/冲突报告 | S1-DB/DATA |
| `S1-SRC-14` | `admin/src/dsbit_admin/tools/wo03_s1_backfill_pbk.py` | 幂等 PBK 回填命令行（显式执行/事务/审计；默认 dry-run） | S1-DATA-01 |
| `S1-SRC-15` | `admin/src/dsbit_admin/tools/wo03_s1_reconcile_versions.py` | 版本当前指针/ARCHIVED 恢复工具（默认 dry-run，需显式确认参数和审计） | S1-DATA-02/03 |

### 4.2 修改现有文件

| 变更 ID | 文件 | 修改内容 | 风险/兼容 |
|---|---|---|---|
| `S1-SRC-20` | `admin/src/dsbit_admin/models.py` | `Product` 增加 `product_business_key`、`data_version`；`DocumentVersion` 增加 `is_archived`；`ProductDocumentLink` 增加 `unlinked_at/by/reason`；移除 `DocumentVersionState.ARCHIVED` | 旧数据/旧序列化测试需更新；不得删除历史字段/让 identity PBK 再作为规范 |
| `S1-SRC-21` | `admin/src/dsbit_admin/enums.py` | `DocumentVersionState` 五值；状态转换表移除 `ARCHIVED` 状态转换，独立归档动作；按需新增/复用审计事件码 | 必须提供旧 `ARCHIVED` 数据迁移路径，禁止静默丢状态 |
| `S1-SRC-22` | `admin/src/dsbit_admin/service.py` | `create_product` 生成 PBK/初始 data_version 并审计；禁止更新 PBK/接受外部 PBK；identity 路径不再写 `product_business_key=None`（旧列保持不动或停止写入）；关联/解除/版本/身份变更事务内递增 `data_version`；`change_document_version_state` 当前版本离开 VALID 时置 `current_version_id=NULL` 不自动提升；新增归档独立方法（归档当前版本先拒绝/要求显式处理）；`link_document` active 预检+唯一冲突；`unlink_document` 改软删除+审计；读辅助方法仅返回 active 关联 | 高影响写路径：必须全量回归现有 Admin 测试；回滚代码需兼容新列/软删除历史 |
| `S1-SRC-23` | `admin/src/dsbit_admin/postgres_store.py` | 支持新列映射/更新；`unlink_document` 从 DELETE 改 UPDATE；唯一冲突映射；产品/版本/关联查询增加 active 过滤/锁读取；保持现有 0002/0003 行为不变 | SQL 注入/参数化保持；需隔离库集成测试 |
| `S1-SRC-24` | `admin/src/dsbit_admin/config.py` | 如需暴露迁移/回填管理开关仅做显式配置项，默认关闭；不得默认启用新执行路径 | 不改变现有配置默认行为 |
| `S1-SRC-25` | `admin/README.md` 或 `docs/`（只新增 S1 运行/回滚手册） | 记录 S1 迁移/回填/测试/回滚步骤与授权声明 | 文档变更不等同授权 |

### 4.3 明确不修改

- `src/icpdf/api/{app.py,handlers.py,models.py,jwt_verifier.py,config.py,server.py,postgres_repository.py}` 等 v4 代码：S1 不改、不复用 v4 `product_read` 数据域。
- Morrishk foundation/rev1 源码与分支：D-15 已定 foundation 规范基线，S1 不合并/不切换/不修改。
- 现有 `0002/0003` 迁移与已验收基线；不重写历史已验收产物。

## 5. 配置/环境项清单（仅设计，未写入）

| 变更 ID | 配置项（建议名） | 默认/约束 | 授权属性 |
|---|---|---|---|
| `S1-CFG-01` | `DSBIT_V1_READ_DATABASE_URL` | 独立只读连接，指向 `dsbit_admin`（禁止指向 `product_read`/v4 库）；无默认真实值；缺失启动失败 | 环境配置变更，按 S1/S3 分授权 |
| `S1-CFG-02` | `DSBIT_V1_CLIENT_ALLOWLIST` | 服务端 JSON/文件；client_id 唯一、purpose ∈ {FRONTEND_BFF, ADMIN_BFF}；不可由请求提供；缺失/冲突 fail-closed | 测试 fixture 由 S1；真实值由 S3 |
| `S1-CFG-03` | `DSBIT_V1_CURSOR_SECRET` | 高熵密钥（≥32 bytes），仅服务端；无默认硬编码；缺失/弱值启动失败 | S1 测试临时；生产配置另行授权 |
| `S1-CFG-04` | `DSBIT_V1_READ_AUDIT_LOG` | 只读审计输出位置；append-only；不可写时 fail-closed | S1 测试临时文件；生产 sink 另行授权 |
| `S1-CFG-05` | `DSBIT_V1_JWT_ISSUER` / JWKS 派生配置 | 精确 issuer、`aud=dsbit-business-api`；S1 使用测试 fixture 密钥/JWKS，不配置真实 Keycloak | S3 才配置真实值 |
| `S1-CFG-06` | `DSBIT_V1_QUERY_TIMEOUT_SECONDS` | 查询超时映射 504/503；默认安全小值；不返回内部异常 | 测试可调，生产另行确认 |

## 6. 测试与验收变更清单

| 变更 ID | 文件/用例组（建议） | 覆盖 |
|---|---|---|
| `S1-TEST-01` | `admin/tests/test_wo03_s1_product_key.py` | 编码边界向量 0/2^128-1/随机、规范校验、非法别名/小写/长度/首字符、禁派生、唯一约束、update 不可改 |
| `S1-TEST-02` | `admin/tests/test_wo03_s1_version_model.py` | 五值状态、独立 `is_archived`、归档不改状态、当前指针 WITHDRAWN/INVALIDATED 置 null 不提升、非 VALID/归档 503、`ARCHIVED` 数据恢复 |
| `S1-TEST-03` | `admin/tests/test_wo03_s1_product_documents.py` | active PRIMARY 唯一并发/服务预检、多 PRIMARY preflight 停止、unlink 保留行/审计、重链新行、active 过滤、document_count/current_primary |
| `S1-TEST-04` | `admin/tests/business_read/test_service.py` | 四接口分页/排序/cursor 绑定、白名单排除字段、UTC/null、data_version、Mode R 无缓存、失败关闭 |
| `S1-TEST-05` | `admin/tests/business_read/test_auth_policy.py` | Scope 映射、403(a) challenge、前台历史 403(b)、Admin allowlist 历史、共享/缺失 Client fail-closed、请求参数伪造无效 |
| `S1-TEST-06` | `admin/tests/business_read/test_visibility.py` | L6+SYNCED+CONFIRMED active 可见、隐藏/跨产品/未知统一 403(b)、文档/版本继承关联、不泄露计数/存在性 |
| `S1-TEST-07` | `admin/tests/business_read/test_errors_audit.py` | 400/401/403a/403b/404/500/503/504 映射、500 非空脱敏、审计字段白名单/失败关闭、correlation_id |
| `S1-TEST-08` | `admin/tests/test_wo03_s1_migration.py` | `0004` forward/rollback、重复执行幂等、preflight 冲突停止、只读角色权限负向、隔离测试库迁移前后核对 |
| `S1-TEST-09` | `tests/` 或 `admin/tests/` 回归 | v4 `src/icpdf/api` 全套既有测试不变通过（T-GEN-05）；Admin 既有行为回归；无 Morrishk 改动 |
| `S1-TEST-10` | `S1_EVIDENCE` | 测试日志、命令、提交哈希、迁移/回滚 dry-run 输出、SHA-256 清单、未验证项披露（真实 Keycloak / 生产迁移 / 真实数据） |

### 6.1 运维/证据项

| 变更 ID | 项目 | 内容 | 边界 |
|---|---|---|---|
| `S1-OPS-01` | S1 运行与回滚手册 | 新增只读查询/隔离迁移/回填 dry-run/显式执行/回滚步骤、权限与非生产声明、失败停止条件 | 不构成部署/生产授权 |
| `S1-OPS-02` | 隔离测试库生命周期 | 隔离库/schema 建立、迁移、合成 fixture、测试后清理记录；不触碰已验收基线数据与生产实例 | 仅获授权的隔离环境 |

## 7. 回滚方案（按变更组）

| 组 | 回滚步骤 | 不可逆/限制 |
|---|---|---|
| PBK (`S1-DB-01/02`,`S1-DATA-01`) | 关闭未上线代码/回滚 commit；保留 `products.product_business_key` 与新列不清空；若仅在未对外暴露前需撤销 DDL，使用已核实备份快照恢复并记录授权；回填脚本可重新执行（跳过已赋值） | **PBK 一旦分配并对外暴露永久不可变**：不得清空、重生成、复用或回到 identity 旧值；旧 identity 列不清理 |
| 版本 (`S1-DB-03`,`S1-DATA-03`) | 停用归档/状态写入路径；回滚代码到兼容版本；保留 `is_archived` 与五值状态；不把 `version_state` 写回 `ARCHIVED`；若 DDL 未上线可按迁移 rollback 恢复列/CHECK | 已迁移归档历史不得丢失；当前指针修复需备份/审计；API 读取不变量失败 503 优先于错误放行 |
| 关联 (`S1-DB-04`,`S1-DATA-04`) | 停用写路径/回滚代码，但新代码必须继续使用软 unlink；不得回滚到物理 DELETE 版本在含历史生产数据上运行；若需撤销索引，先确认无多 active PRIMARY；历史 unlinked 行保留 | 物理删除不可恢复：回滚操作前必须做受控备份，且禁止重新启用物理删除；迁移冲突清单需人工处理，不自动选主 |
| 服务层 (`S1-SRC-01..25`) | 功能开关/代码回退即可，v4 独立不受影响；移除 v1 配置/角色授权（按授权）；不修改 Morshikk/v4 | 若已创建审计日志，保留不复用；服务层不得回退成直连 Admin ORM/绕过白名单 |
| 配置/角色 (`S1-DB-05`,`S1-CFG-*`) | 撤销新角色 GRANT/删除新配置项；回滚测试 fixture；清除测试临时 Secret | 生产密钥不得写入仓库/日志；Keycloak 真实变更不在 S1，S3 另行回滚设计 |

## 8. 建议的 S1 实施授权拆分（尚未提交、尚未授权）

为保持分阶段授权，建议 S1 实施授权包按以下最小权限组分别申请；本清单不自动生效：

| 授权组 | 范围 | 仍禁止 |
|---|---|---|
| `S1-A` 领域代码+隔离测试 | Ds Bit Admin `product_key.py`、`business_read/*`、models/enums/service/postgres_store 修改、测试；仅隔离本地测试库/合成数据；不执行真实 DDL/回填 | v4/Morrishk 源码；真实 Keycloak；生产/预发；源仓库 push/merge/deploy |
| `S1-B` 隔离库 DDL/回填演练 | 仅隔离测试库执行 `0004` 迁移、preflight、PBK 回填/版本修复 dry-run 与合成数据；不接触真实业务数据/生产 | 生产/真实数据启用；生产 DDL；角色 ACL 扩张（如未列入） |
| `S1-C` 只读角色/ACL（如批准） | 测试/隔离环境创建 `dsbit_business_read` 仅 SELECT 必需表；验证负向写权限 | 生产角色/ACL；现有 owner/app/ro 变更 |
| `S1-D` 文档/证据 | 提交 S1 技术方案、变更清单、测试报告、回滚演练证据、SHA256 | 任何未列明的实施/配置/部署/推送 |

## 9. 变更前必须确认项（阻塞实现）

1. `C-01` 可见性三闸门是否作为 API-01～04 唯一产品可见性规则；Admin BFF 历史视图是否仅扩展版本历史、不扩展隐藏产品/文档可见性。
2. `C-02` 非 CONFIRMED `identity_status` 的完整映射；R03 只明确 CONFIRMED 示例与无身份 null。
3. `C-03` 是否接受新增 `products.data_version` 及事务递增路径。
4. `C-04` 当前指针不一致数据（含本地样本 `DOC-V101-STAGEB1`）的正式修复策略。
5. 真实 Keycloak 恢复/测试环境与 Admin/前台独立 Client 配置需 S3 独立授权；S1 仅用测试夹具，不宣称真实认证链路通过。

以上确认不影响本变更清单作为技术方案输入；未确认前不得进入源码/DDL 实施。WO-03 整体仍 `PROPOSED_NOT_APPROVED`，S1～S5 仍 `NOT_GRANTED`。
