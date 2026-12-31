# LOCAL_PILOT_BUSINESS_API_VALIDATION

- 工单：WO-DSBIT-PRODUCTION-LOCAL-DEPLOYMENT-PILOT-01 v1.0
- 阶段：L2 Business API PostgreSQL 接入验证
- 证据：`pilot_e2e_summary.json`、`pilot_live_service_smoke.json`、`pytest_full.log`
- 结论：通过（API-01～API-06 + Parser Run History 在真实试点 PostgreSQL 上只读运行通过；认证为显式本地合成 TokenVerifier，**非真实 OAuth/Keycloak**）

## 1. 接入实现

- 新增 `admin/src/dsbit_admin/pilot_postgres.py`（位于 pilot 包而非 `business_read/`，保持已接受 `business_read` 边界扫描规则；初始放在 `business_read/` 触发边界测试失败后已移出并移出后全量测试通过）：
  - `PilotReadOnlyConnectionProvider`：只接受 `dsbit_business_read` 与 `dsbit_production_pilot_local` 回环 URL；使用短生命周期连接，READ ONLY 事务，不提供任何写方法。
  - `PostgresWo04Reader`：继承已接受 `PostgresCatalogReader`，补充 `list_documents`、`get_parser_run`、`list_parser_runs`、`list_artifacts`，全部固定 SQL + 显式列投影 + 参数绑定，不读取合同白名单外字段（如 `storage_relpath`、`file_sha256`、`run_metadata`、内部原始目录）。
  - `DeterministicParserRunIdMapping`：使用命名空间 `LOCAL_PILOT_SYNTHETIC_PARSER_RUN_ID_V1:` + SHA-256 将内部 `ar-*` 映射为不可逆外部 `pr_<32hex>`；反查只接受数据库真实存在的 Run。
- `admin/src/dsbit_admin/pilot_runtime.py`：组装 `BusinessReadSettings` + `ParserRunArtifactReadService` + `LocalSyntheticTokenVerifier`，并显式标记：
  - `LOCAL_PILOT_SYNTHETIC_AUTH_ONLY = "LOCAL_SYNTHETIC_AUTH_ONLY"`
  - app.state `pilot_auth_mode = LOCAL_SYNTHETIC_AUTH_ONLY`
  - app.state `pilot_database_name = dsbit_production_pilot_local`
- Business API 服务仅绑定 `127.0.0.1:8091`；无业务写接口；DB 读取异常不回退 Mock；合成 token 仅来自本地未提交的临时 JSON（不入 Git）。
- 已接受合同与错误结构、权限语义、分页规则、可见性规则未修改。

## 2. 运行配置与边界

| 项目 | 值 |
|---|---|
| 监听地址 | `127.0.0.1:8091`（仅回环，真实 uvicorn 进程已验证） |
| 数据库 URL 角色 | `dsbit_business_read` @ `127.0.0.1:5432/dsbit_production_pilot_local` |
| 认证验证器 | `LocalSyntheticTokenVerifier`（opaque synthetic token map） |
| Admin BFF 允许列表 | `pilot-admin-bff`（服务端 allowlist，精确匹配 `azp`） |
| 普通 BFF 允许列表 | `pilot-front-bff`（与 Admin BFF 分离，配置校验禁止共享） |
| 审计日志目录 | 本地证据目录 `live_audit_log` / 测试临时目录（require_audit=true） |
| 敏感配置 | cursor_secret / audit_hmac_key 高熵临时值，不落仓库；日志不输出 |

## 3. API 端到端实测结果（真实 PostgreSQL）

规范数据集（`pilot_e2e_summary.json`）：产品 PBK `prd_2C0JC0WRWAYVQCDT1N00F9NKCS`，文档 `DOC-LOCAL-PILOT-4a4ffb3b8b`，当前有效版本 v1 `VER-AB0B6466016E`，内部 Run `ar-20261231T095042-fb9cf4ce`，外部 RunID `pr_53e27cabc12d05a4d4bb4fdf1f904e85`。

| 端点/能力 | 验证结果 |
|---|---|
| API-01 产品目录列表/分页 | 通过；返回 9 个可见产品；字段严格为 10 个合同字段（含 PBK、brand、mpn、normalizer_version、identity_status、document_count、current_primary_document_id、updated_at、data_version） |
| API-02 产品详情 | 通过；PBK 匹配，document_count≥1，current_primary_document_id=规范文档 |
| API-03 产品关联文档 | 通过；返回 PRIMARY 关联文档元数据 |
| API-04 文档版本 | 通过；普通 BFF 仅返回当前有效版本 v1；新增 v2 后普通 BFF 仅返回 v2 |
| API-05 Parser Run 详情 | 通过；外部 `pr_*` 映射正确；返回字段严格匹配冻结合同；内部 `ar-*` 不在响应中；`qc_summary.warning_count=null`、`warnings=[]` |
| API-06 Parser Run 产物 | 通过；仅返回该 Run 且非空 `parser_run_id` 的产物；返回 21 项（15 PARSE_JSON + 2 PARSE_PARQUET + 1 QC_REPORT + 2 RUN_MANIFEST + 1 DERIVED_PDF NOT_PRODUCED），不含 SOURCE_PDF；响应中无 `storage_relpath`/`file_sha256`/内部 Run ID；`limit=50` 过滤 PARSE_JSON 返回 15 项；`limit=5` 游标分页两页不重叠，`has_more=true` |
| Parser Run History（`/document-versions/{version_id}/parser-runs`） | 通过；仅验证过的 Admin BFF（`azp=pilot-admin-bff`）200；普通前端 BFF、带伪造 `admin`/`isolation`/`is_admin_client_verified` claims 的普通 BFF、非 allowlist Admin 客户端均 403 |

## 4. 可见性、权限与 fail-closed 实测

| 场景 | 实测结果 |
|---|---|
| 无凭据访问 `/products` | 401 `MISSING_CREDENTIALS`，无 `WWW-Authenticate` |
| 未知 token / 过期 token / 缺 `azp` | 401 `INVALID_TOKEN` |
| 缺少 `product.catalog.read` scope（仅 `product.read`） | 403 `FORBIDDEN`，带 `WWW-Authenticate` insufficient scope challenge（含 `product.catalog.read`） |
| 隐藏产品 PBK（已确认身份但未发布 L1） | 403 `FORBIDDEN`，无 challenge，消息 `Forbidden` |
| 不存在的 PBK | 同样 403 `FORBIDDEN`，与隐藏对象完全不可区分（防止枚举） |
| 普通 BFF 请求 `include_history=true` | 403 `FORBIDDEN`，无 challenge |
| 普通 BFF 读取历史 v1 的 Parser Run / Artifacts | 403 `FORBIDDEN`（隐藏不可见，与不存在不可区分） |
| Admin BFF 读取历史 v1 的版本、Run、Artifacts | 通过（已验证 `azp` 在服务端 allowlist；不依赖前端参数） |
| 伪造 Admin 身份头/claims | 普通客户端即使带伪造 admin 类 claims 仍 403；服务端仅信由 token verifier 验证的 claims 与服务端 allowlist |
| Admin BFF 缺 `product.catalog.read` | 403 + 正确 scope challenge；带所需 scope 的端点 200 |
| 数据库连接失败（合法试点 URL 形状但不可达回环端口 59999） | 503 `DEPENDENCY_UNAVAILABLE`，响应无 `items`，**未回退 Mock 数据** |
| `documents.current_version_id` 指向非 VALID 版本（本地模拟不一致指针） | API-04 版本列表 503 `DEPENDENCY_UNAVAILABLE`；Parser Run History 同样 503；恢复正确指针后恢复 200 |
| 服务重建（新 reader/mapping/service/app 实例，无内存缓存） | 同一 PBK、版本、历史 Run 外部 ID 仍可读取；归一化 PBK/HTTP 响应一致 |

所有错误响应均返回 `{"error": ...}` 统一结构、`Cache-Control: private, no-store`；无内部字段或堆栈泄露。认证/权限/错误相关性/fail-closed 全部通过。

## 5. 只读角色与查询检查

- `dsbit_business_read` 在试点库仅列级 SELECT、无表级授权；在 `dsbit_admin_local`、`dsbit_wo03_s1b1_test` 无 schema USAGE。
- 数据库访问使用固定 SQL 与参数绑定，无动态拼接用户输入；连接为 READ ONLY 事务，代码无写接口。
- 查询模式：产品、身份、文档、版本、关联、Parser Run、Artifact 均按合同白名单显式列读取；未发现 Business API 读取时的无界全表扫描（列表有 limit/cursor，按可见产品/文档范围查询）。`ParserRunArtifactReadService` 内部对每个 Run 的产物逐条读取的 N+1 风险属于已接受服务层；在本地数据集未观察到异常，但生产前应做查询计划/批量加载评估。
- 真实运行方式：`python admin/run_pilot_business_api.py`，仅回环 8091；实际 HTTP 冒烟成功（11 个可见产品，API-01/02/03/04/05/06、History、401 均通过）。

## 6. L2 披露与结论

- **认证为本地合成 TokenVerifier**，状态显式标记 `LOCAL_SYNTHETIC_AUTH_ONLY`；未接入真实 Keycloak/OAuth，不构成 OAuth/OIDC 已接通证明。
- Admin BFF 允许列表与普通前端 BFF 仅用于本地隔离功能验证；真实生产必须由真实身份服务签发、服务器端受控 BFF 实现与独立密钥管理。
- 结论：`LOCAL_PILOT_BUSINESS_API_VALIDATION` 通过（L2 核心链路完成，附上述披露）。
