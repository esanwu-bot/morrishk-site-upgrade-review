# WO-04 阶段 B 合同映射

合同基准：`WO04_CONTRACT_SUPPLEMENT_v1.0-rc2-REV1_OWNER_QC_WARNING_DECIDED.md`（`v1.0-rc2-REV1`，Owner 正式冻结 `OWNER_FROZEN`，2026-12-31，SHA-256 `048CBA3D3BFE84B2AB945304CB5E620E56FD914DE6254BC239744FC44860CB45`）。  
实施提交：`5cd3ed71db34ebcc17698bf24b361baff313acdf`（父基线 `5d7444646ca5a8b0efdbf0f9560aa6e4b0552117`）。

## 1. 通用与 Artifact 合同（§3、§4、§8、§9、§10）

| 合同要求 | 实现位置/行为 | 验证 |
|---|---|---|
| §3.1 公开 11 字段白名单；可选值缺失返回 `null`，不伪造/推导/用 0 替代 | `wo04_models.ArtifactMetadataDTO` 仅声明 11 字段；`wo04_service._build_artifact_dto` 直接取模型值，缺失保留 `None` | `test_api06_projection_all_six_types_order_exclusions_and_sensitive_fields` 校验字段集合及 `ART-2` 可空字段为 `null` |
| §3.2 六类封闭枚举 | `wo04_models.ARTIFACT_TYPES` 与 DTO Literal；Query 过滤校验；存储值异常返回 503 | `test_api06_projection...`、`test_api06_type_filter_validation_page_and_cursor` |
| §3.3 三种状态原值映射 | `ARTIFACT_STATUSES` 与 DTO Literal；直接返回模型状态，不推导 | `ART-2=NOT_PRODUCED_BY_STAGE_B1`、`ART-ARCH-1=NOT_PRODUCED`、target 六类 `REGISTERED` |
| §3.4 排除字段/能力 | DTO 不声明 `file_sha256`、`manifest_role`、`file_id`、`original_filename`、`source_relpath`、`source_origin_path`、`storage_relpath`、`source_artifact_id`、`created_by`、内部主键、错误/存储细节、下载/内容；无 `verify`/`integrity` 参数 | 测试断言响应无敏感标记、未知 `verify` Query 400、无内部路径/ID |
| §3.5 版本级 Artifact 与关联一致性 | API-06 只取 `parser_run_id == 请求内部 Run` 且非空项；`null` 或他 Run 跳过；匹配 Run 但 document/version 不一致返回 503 `DEPENDENCY_UNAVAILABLE` | `test_api06_projection...`、`test_api06_visibility_scope_history_archived_and_association_failure`、`test_api06_service_excludes_null_and_other_run_even_with_sloppy_reader` |
| Owner 附加约束：API-06 返回 `parser_run_id` 非空且等于请求外部 Run ID | `_build_artifact_dto(parser_run_id=external_parser_run_id)`，所有返回项固定为路径外部 ID；内部 Run 在筛选阶段使用 | 同上测试逐项断言；`sloppy reader` 测试断言 null/他 Run 不混入 |
| §4 `pr_` + 32 位小写十六进制，唯一不可变，不接受归一化/别名；不暴露内部 `ar-...` | `EXTERNAL_PARSER_RUN_ID_RE`；`ParserRunIdMapping` 校验格式、非空内部值、重复内部值；映射只注入合成表；响应/错误/cursor/审计均不写内部 ID | `test_parser_run_id_mapping_validation`、API-05/06 非法 ID 400、cursor/审计敏感断言 |
| §8 `items + page` envelope；默认 limit 20、1–50；无 total；cursor 不透明且绑定端点/资源/过滤/排序；非法/不匹配 400 | DTO 复用 `list_envelope`；`_validate_limit`；`CursorCodec` HMAC；API-06 绑定外部 Run ID + `artifact_type` + 排序版本；历史列表绑定 `version_id` + `run_status` + 排序版本；cursor payload 不含内部 Run ID | API-06 三页分页、过滤/跨 Run/篡改/空 cursor 400；历史列表分页、状态/版本/排序/篡改 cursor 400；cursor 不含内部 ID 断言 |
| §9 错误映射：400/401/403(a)/403(b)/503/404/500；统一 envelope 含 correlation_id；`Cache-Control: private, no-store`；不通过错误或空数组泄露存在性 | 复用 S2 错误类型与 app 异常处理；服务校验顺序：Scope→参数→资源解析；不可见资源统一 403(b)；`BusinessReadError` 映射 403/503 等；未知路由 404 `ROUTE_NOT_FOUND`；未捕获异常 500 `INTERNAL_ERROR`；所有响应中间件设置缓存头与 correlation ID | API-05/06/历史列表认证、Scope、隐藏/解绑/未知资源、坏关联、未知路由测试；响应头与 envelope 断言 |
| §10 仅必要访问审计，不记录文件内容/Token/Client Secret/内部路径/不必要元数据 | 复用 S2 `_audit`；成功事件记录 API/operation、外部目标、结果数量、has_more、limit 等；拒绝/依赖事件记录 reason；不写内部 Run ID、原始 warning、内部路径、token | `test_audit_events_are_minimal_and_never_contain_internal_ids` |

## 2. API-05（§5）

| 合同要求 | 实现 | 验证 |
|---|---|---|
| §5.1 `GET /parser-runs/{parser_run_id}`，Scope `product.document.read`，无请求体，无未定义 Query | `business_api_v1_local_wo04.get_parser_run` 注册路由；`_query_params(request, allowed=set())` 拒绝任意 Query；service `_require_scope(..., SCOPE_DOCUMENT_READ)` | `test_api05_projection...`、`test_api05_authentication_scope_and_query_validation`（含重复/未知 query 400） |
| §5.2 8 字段响应；排除 `requested_mpn`、`failed_stage`、`counts`、`run_dir`、`run_metadata`、原始 `error_message`、内部路径/主键/commit/指纹、`updated_at`、`data_version`；不直接序列化内部模型 | `ParserRunSummaryDTO` 仅 8 字段；`_build_run_summary` 逐字段显式构造；`document_id` 由 `DocumentRecord` 经 `version_id` 派生 | `test_api05_projection_field_whitelist_and_qc_fail_closed`、`test_api05_qc_and_nullable_fields`、敏感标记断言 |
| §5.3 `qc_summary.warnings` 固定 `[]`，不透传原始 warning；不建白名单 | `QcSummaryDTO` 校验 `warnings` 必须空；service 构造时固定 `warnings=[]` | API-05/06/历史列表测试断言 `warnings == []` 且响应无原始 warning |
| §5.3 `status` 仅允许有来源的 `PASS/PASS_WITH_WARNINGS/FAIL`，无值返回 null | `_validate_stored_run_fields` 校验枚举；`qc_status is None` 时整个 `qc_summary` 为 `null`（实现解释已披露） | `current_failed`/`current_running`/`current_no_qc` 返回 `qc_summary=null`；历史/归档有值返回对象 |
| §5.3 `warning_count` 仅来源可信且列表确认完整时返回统计值，否则 null，不伪造 0 | `_trusted_warning_count`：仅 `run_status=COMPLETED` 且显式合法 `qc_status`、`run_manifest_sha256` 为 64 位十六进制、`warnings` 为 list 时计数；`PASS_WITH_WARNINGS` 空列表返回 null；`PASS` 非空列表返回 null；其余 null（详见披露 D-02） | `current_pass_warn` → 1；`current_pass` → 0；`hist_1`（无 manifest 原始 warning）→ null；`hist_emptywarn`（PASS_WITH_WARNINGS 空列表）→ null |
| 历史/归档版本：普通 BFF 403(b)；Admin BFF 可见历史/归档 | `_resolve_visible_run` 对普通 BFF 调用 `_is_current_valid_version`（指针必须指向 VALID 且非归档的当前版本），否则 403(b)；Admin BFF 校验文档可见性与当前指针完整性后允许读取保留版本 | `test_api05_admin_history_and_archived_visibility_vs_normal_bff`、`test_admin_history_reads_fail_closed_on_broken_current_pointer` |

## 3. API-06（§6）

| 合同要求 | 实现 | 验证 |
|---|---|---|
| §6.1 `GET /parser-runs/{parser_run_id}/artifacts`，Scope `product.artifact.read` | 适配器注册路由；service `_require_scope(..., SCOPE_ARTIFACT_READ)` | `test_api06_visibility_scope...`（缺 Scope 403(a) challenge `product.artifact.read`） |
| §6.2 Query 仅 `artifact_type`（六类精确）、`limit`（默认 20，1–50）、`cursor`；拒绝 `verify`、自定义排序、未定义/重复参数 400 | 适配器 `_query_params(allowed={"artifact_type","limit","cursor"})`；`_parse_limit`；service `_validate_artifact_type`、`_validate_limit`、`_decode_cursor` | `test_api06_type_filter_validation_page_and_cursor`（非法枚举/空值/verify/sort/重复/limit 0/51） |
| §6.3 返回 Artifact 必须属于指定 Run；Document/Version 一致；不混入版本级 Artifact；不一致不静默 | `list_artifacts(parser_run_id=internal_id)` 后再显式过滤 `artifact.parser_run_id == internal_id`；匹配项发现 `document_id != doc.document_id` 或 `version_id != run.version_id` 立即 503；版本级 null 被跳过 | `test_api06_projection...`、`test_api06_visibility_scope...`（bad_assoc 503）、`test_api06_service...`（sloppy reader） |
| §6.3 返回 `parser_run_id` 用路径外部 Run ID | 统一传 `external_parser_run_id` | 所有 API-06 测试逐项断言 |
| §6.4 固定排序 `created_at ASC, artifact_type ASC, artifact_id ASC` | `_sort_timestamp` 规范化 UTC 微秒键；按 `(created_key, artifact_type, artifact_id)` 升序；cursor `last` 为该三元组 | `test_api06_projection...` 断言 `ART-2` 与 `ART-1` 同时间按类型排序；分页测试保持顺序 |

## 4. Parser Run 历史列表（§7）

| 合同要求 | 实现 | 验证 |
|---|---|---|
| §7.1 `GET /document-versions/{version_id}/parser-runs`，Scope `product.document.read`；仅已验证 + allowlist Admin BFF；普通 BFF 403(b) 无 challenge；身份不能证明时 fail-closed | 适配器注册路由；service Scope 后 `_is_admin_bff(caller)` 检查（isolation=ADMIN_BFF、verified=True、client_id in allowlist），否则 `NotVisibleError` 无 challenge；token 映射复用 S2 认证边界 | `test_history_list_admin_only_visibility...`（front/伪造 admin/非 allowlist admin 403(b)；admin-v4/front-v4 403(a)；缺/坏/过期 token 401） |
| §7.2 Query 仅 `limit`、`cursor`、`run_status` 精确枚举；无其他过滤/排序 | 适配器 `_query_params(allowed={"limit","cursor","run_status"})`；service `_validate_run_status`、`_validate_limit`、`_decode_cursor` | `test_history_list_admin_projection_order_and_filters`（非法 run_status 400）、`test_history_list_pagination...`（sort/artifact_type 等 400） |
| §7.3 列表项 7 字段；完整摘要使用 API-05 | `ParserRunListItemDTO` 仅 7 字段；`_build_run_list_item` 显式构造 | `test_history_list_admin_projection_order_and_filters` 字段集合与值断言 |
| §7.4 固定排序 `started_at DESC NULLS LAST, parser_run_id DESC`；cursor 绑定排序版本与查询条件 | `_history_sort_cmp` 比较 UTC ISO 键；外部 `parser_run_id` 降序；null 最后；cursor 绑定 `version_id` + `run_status` + sort | 历史列表顺序 `[ext7, ext6, extd, extc]`；tie `ext7` 在 `ext6` 前；null 在后；分页与状态/版本/篡改 cursor 400 |
| §7.5 普通 BFF 只能读当前有效版本 Run；Admin BFF 可读有权查看的保留历史（含 ARCHIVED）；Admin 不扩大可见性；历史查询不改指针 | 普通 BFF API-05/06 强制当前指针==请求版本且 VALID 非归档；Admin API-05/06/历史列表均要求文档 active link 到三闸门可见产品；隐藏/解绑文档即使 Admin 也 403(b)；服务无写方法，快照测试证明未改变指针 | `test_api05_admin_history...`、`test_api06_visibility...`、`test_history_list_admin_only_visibility...`（隐藏/解绑/不存在版本 403(b)）、`test_read_only_store_snapshot_unchanged_after_requests` |
| Admin BFF 历史读取仍受当前版本指针一致性约束（C-04 披露解释） | `_resolve_visible_run` 与历史列表在 Admin 路径调用 `_resolve_current_version(doc)` 校验指针；损坏指针返回 503；`current_version_id=None` 不阻止 Admin 历史读取 | `test_admin_history_reads_fail_closed_on_broken_current_pointer` |

## 5. 明确未纳入本阶段

- 真实数据库/ACL/Role/迁移/只读角色（`NOT_GRANTED`）；
- OAuth/Keycloak/JWKS/真实 Scope/生产 Allowlist（`NOT_GRANTED`）；
- 真实 Business API 联调、真实 Artifact 存储访问/内容下载/完整性校验（`NOT_GRANTED`）；
- 业务源仓库 Push/Merge、部署（`NOT_GRANTED`）；
- 第 7 个文件或修改任一已验收 S2 文件（未发生；如需将另行申请）。
