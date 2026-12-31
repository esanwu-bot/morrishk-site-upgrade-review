# WO-04 阶段 B 实施摘要

## 1. 实施记录

| 字段 | 内容 |
|---|---|
| 工单 | `WO-MORRISHK-DSBIT-WO03-WO04-LOCAL-IMPLEMENTATION-01` v1.0 |
| 阶段 | WO-04 阶段 B 最小本地只读实现（API-05、API-06、Parser Run 历史列表） |
| 当前状态 | `COMPLETED_PENDING_OWNER_REVIEW`（未自行登记 Owner 验收） |
| 合同基准 | `WO04_CONTRACT_SUPPLEMENT_v1.0-rc2-REV1_OWNER_QC_WARNING_DECIDED.md`，`v1.0-rc2-REV1`，`OWNER_FROZEN`（2026-12-31），SHA-256 `048CBA3D3BFE84B2AB945304CB5E620E56FD914DE6254BC239744FC44860CB45` |
| S2 父基线 | 提交 `5d7444646ca5a8b0efdbf0f9560aa6e4b0552117`（`feat/wo-morrishk-dsbit-wo03-s2-api01-04`，`OWNER_ACCEPTED_WITH_DISCLOSURE`） |
| 本地实施分支 | `feat/wo-morrishk-dsbit-wo04-stage-b-local` |
| 本地提交 | `5cd3ed71db34ebcc17698bf24b361baff313acdf`（父提交即 `5d7444646ca5a8b0efdbf0f9560aa6e4b0552117`） |
| 日期 | 2026-12-31（Asia/Shanghai） |
| 实施范围 | 仅新增 6 个文件；未修改任何已验收 S2 既有文件 |
| 远端状态 | 未 Push、未 Merge、未部署；仅本地分支提交 |

## 2. 新增文件（6 个，均为 `A`）

| 文件 | 职责 |
|---|---|
| `admin/src/dsbit_admin/business_read/wo04_models.py` | API-05 摘要、历史列表项、API-06 Artifact 元数据的严格 DTO；固定枚举、字段白名单、`warnings` 只能为空列表；复用 S2 `StrictDTO`。 |
| `admin/src/dsbit_admin/business_read/wo04_reader.py` | 只读适配层 `StoreWo04Reader`，只暴露产品/身份/关联/文档/ Run/Artifact 读取方法；`ParserRunIdMapping` 提供本地合成 `pr_` 到内部 Run ID 的双向校验映射。 |
| `admin/src/dsbit_admin/business_read/wo04_service.py` | `ParserRunArtifactReadService` 继承 S2 `ProductCatalogReadService`，复用 Scope、审计、cursor、可见性和当前版本指针原语；实现 API-05、API-06、历史列表投影、过滤、排序、分页、错误映射和关联一致性检查。 |
| `admin/src/dsbit_admin/business_api_v1_local_wo04.py` | `create_wo04_local_app` 复用 S2 本地 app 工厂、合成认证、query 校验、错误 envelope 和缓存头中间件，在本地 app 上追加 3 个 GET 路由；不修改 S2 适配器，不挂载生产 `app.py`。 |
| `admin/tests/wo04_helpers.py` | 本地合成 fixture：可见/隐藏/解绑文档、当前/历史/归档版本、多状态 Run、六类 Artifact、三值状态、内部敏感字段、合成 token 与映射。 |
| `admin/tests/business_read/test_wo04_local_api.py` | 20 个本地 HTTP/服务合同测试：字段白名单、排除字段、QC Warning 方案 A、六类/三状态、分页/排序/过滤/cursor、权限/可见性/版本限制、错误映射、审计、只读快照、API-01～04 回归 smoke。 |

## 3. 实现要点

1. **API-05**：`GET /parser-runs/{parser_run_id}`，`product.document.read`；仅返回 8 个冻结字段；不直接序列化内部模型；`parser_run_id` 输出外部 `pr_` ID。
2. **API-06**：`GET /parser-runs/{parser_run_id}/artifacts`，`product.artifact.read`；仅返回 11 个字段；固定排序 `created_at ASC, artifact_type ASC, artifact_id ASC`；每个返回项的 `parser_run_id` 非空且等于路径外部 Run ID；版本级 `parser_run_id=null` Artifact 与其他 Run 的 Artifact 均排除；匹配 Run 但 document/version 不一致时 503。
3. **历史列表**：`GET /document-versions/{version_id}/parser-runs`，`product.document.read`，仅已验证且在服务端 allowlist 内的 Admin BFF；普通 BFF 返回 403(b) 无 challenge；固定排序 `started_at DESC NULLS LAST, parser_run_id DESC`；支持 `limit`/`cursor`/`run_status` 精确过滤。
4. **QC Warning 方案 A**：`warnings` 恒为 `[]`，不透传原始 warning；`warning_count` 仅在本地可信完整判定通过时返回统计值，否则 `null`；不新增字段；详细判定与披露见 `WO04_STAGE_B_DISCLOSURES_AND_OPEN_ITEMS.md`。
5. **外部 ID 与隐私**：`pr_` + 32 位小写十六进制；非法格式 400；未知/不可见/历史版本普通 BFF 统一 403(b)；响应、错误、cursor、审计不泄露内部 `ar-...`、原始 warning、内部路径或敏感元数据。
6. **只读与隔离**：不连接数据库、不读取 Artifact 文件内容、不访问网络、不调用真实认证服务；测试前后 `InMemoryAdminStore` 快照一致；S2 API-01～04 路由在同一本地 app 上回归 smoke 通过。

## 4. 验证结果摘要

| 验证 | 结果 | 原始日志 |
|---|---|---|
| WO-04 定向测试 | `20 passed, 1 warning`，退出码 0 | `RAW_LOGS/WO04_STAGE_B_TARGETED_TEST.log` |
| `tests/business_read` | `48 passed, 1 warning`，退出码 0 | `RAW_LOGS/WO04_STAGE_B_BUSINESS_READ_TEST.log` |
| 非 PostgreSQL 全量套件 | `173 passed, 11 deselected, 1 warning`，退出码 0 | `RAW_LOGS/WO04_STAGE_B_NON_DB_TEST.log` |
| `compileall` | `COMPILEALL_EXIT=0` | `RAW_LOGS/WO04_STAGE_B_COMPILEALL.log` |

唯一 warning 为既有 FastAPI TestClient 的 `StarletteDeprecationWarning`，不是测试失败；11 个 PostgreSQL 测试因未授权真实数据库而显式 deselect，未执行。

## 5. 状态边界

- 阶段 B 交付状态：`COMPLETED_PENDING_OWNER_REVIEW`，未自行登记 Owner 验收。
- 阶段 A：`OWNER_ACCEPTED_WITH_DISCLOSURE`（不变）。
- WO-04 合同：`OWNER_FROZEN`；QC Warning 方案 A：`OWNER_DECIDED`。
- 真实 PostgreSQL/ACL/Role、OAuth/Keycloak、真实 API 联调、业务源仓库 Push/Merge、部署：仍 `NOT_GRANTED`。
- S1、S2 既有验收结果不变。
