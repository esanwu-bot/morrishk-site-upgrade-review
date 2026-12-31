# WO-04 阶段 B 只读与认证边界报告

## 1. 只读边界

| 边界 | 证据/实现 |
|---|---|
| 仅本地分支提交，无远程操作 | 本地分支 `feat/wo-morrishk-dsbit-wo04-stage-b-local`，提交 `5cd3ed71db34ebcc17698bf24b361baff313acdf`，父基线 `5d744464...`；未执行 Push/Merge/部署 |
| 仅新增 6 个文件，无既有文件修改 | `git diff --name-status 5d74446 HEAD` 输出 6 个 `A`；工作树干净 |
| 无写方法/无数据库连接 | 新模块仅用内存 `InMemoryAdminStore` 与注入 reader；`wo04_reader.StoreWo04Reader` 只暴露读取方法；无数据库驱动、无 SQL DML/DDL、无连接创建 |
| 无文件存储/内容访问 | 只读取 store 中的 `DocumentArtifact` 元数据模型；不读取 `storage_relpath` 指向文件、不计算哈希、不提供下载/verify |
| 无请求写入副作用 | `test_read_only_store_snapshot_unchanged_after_requests` 对比混合成功/拒绝请求前后 store 快照完全一致；历史查询未改当前版本指针 |
| 无生产入口挂载 | `create_wo04_local_app` 只包装 S2 本地 app；不导入或挂载生产 `app.py`；不修改 S2 适配器 |
| 依赖边界 | `business_read/wo04_*.py` 保持纯领域模块（无 HTTP 框架导入），并通过既有 S1 回归边界测试 |

## 2. 认证与授权边界

| 项目 | 实现/结果 |
|---|---|
| 认证信任边界 | 复用 S2 `TokenVerifier` + `LocalSyntheticTokenVerifier` 测试替身；无 JWT/JWKS/Keycloak/网络调用；`azp` 必填，缺 azp 401 `INVALID_TOKEN` |
| 服务端 allowlist | Admin BFF 身份由 `settings.admin_bff_client_ids` 推断；前台 client 不可共享（S2 配置校验）；伪造 token 中的 `role`/`purpose`/`isolation` 不生效 |
| API-05 Scope | `product.document.read`；缺失/通配/仅 v4/仅 artifact scope 返回 403(a) `FORBIDDEN` + `WWW-Authenticate: Bearer error="insufficient_scope", scope="product.document.read"` |
| API-06 Scope | `product.artifact.read`；缺失返回 403(a) challenge `product.artifact.read`；不要求 `product.document.read`（按合同仅需 artifact scope） |
| 历史列表 Scope | `product.document.read`；Scope 缺失先返回 403(a) challenge；Scope 满足但非已验证 allowlist Admin BFF 返回 403(b) 无 challenge |
| 403(a) vs 403(b) | Scope 不足为 403(a) 带 challenge；目录/对象不存在、隐藏/解绑文档、普通 BFF 访问历史列表或历史/归档版本 Run 均为 403(b) 无 challenge；测试对 `WWW-Authenticate` 存在性逐一断言 |
| 401 错误 | 缺少 Authorization 头 401 `MISSING_CREDENTIALS`；未知/过期/缺 azp token 401 `INVALID_TOKEN` |
| 错误 envelope | 所有错误为 `{"error":{"code","message","correlation_id"}}`；响应含 `Cache-Control: private, no-store` 与 `X-Correlation-ID`；不返回异常文本/路径/内部 ID |
| 审计 | 复用 S2 `MemoryReadAuditSink` 测试；记录事件类型、API、调用方 client/subject/isolation、外部资源 ID（`pr_...` 或 `version_id`）、结果数量、limit/has_more、correlation ID；测试断言不含 token/原始 warning/内部 Run ID/敏感字段/内部路径 |
| 未改变 S2 审计策略 | 沿用 `ProductCatalogReadService._audit` 与事件风格；新增成功事件字段仅限必要访问信息 |

## 3. 可见性与版本边界

1. **产品三闸门**：文档必须经 active 产品-文档关联（`unlinked_at is None`）连接到满足 `L6 + last_publication_sync=SYNCED + active CONFIRMED identity` 的可见产品；由 `ProductCatalogReadService._visible_product_and_identity` 复用判定。
2. **隐藏/解绑文档**：隐藏产品（L5）关联文档、仅有历史解绑关联的文档，普通 BFF 与 Admin BFF 均返回 403(b)，不泄露存在性。
3. **普通 BFF**：API-05/API-06 仅可读取当前有效版本 Run；要求 `run.version_id == doc.current_version_id`、该版本 `VALID`、`is_archived=False`；历史/归档版本普通 BFF 403(b)。
4. **Admin BFF**：在已验证 allowlist 且文档可见的前提下可读取保留历史/归档版本 Run/Artifact/历史列表；仍执行当前版本指针完整性检查（C-04 解释，见披露 D-04）。
5. **关联派生**：Run 无 `document_id` 字段，服务按 `version_id` 在 `DocumentRecord.versions` 中查找唯一归属文档；找不到/多条/同一文档重复 version 均 503 fail-closed。
6. **API-06 关联**：只返回 `parser_run_id` 非空且匹配请求内部 Run 的 Artifact；版本级 null 与他 Run 排除；匹配 Run 但 `document_id`/`version_id` 与归属不一致立即 503，不静默丢弃。
7. **内部 ID 隔离**：响应字段、错误消息、cursor 可读载荷、审计事件均只使用外部 `pr_...`/`version_id`；内部 `ar-...` 仅存在于服务端映射与内存查询参数中。

## 4. 只读/认证未验证边界

- 未验证真实 PostgreSQL 连接、真实行级权限、ACL/Role、`pg_hba`、真实表结构；
- 未验证真实 OAuth/Keycloak/JWKS/Issuer/Audience/真实 Scope 生产配置；
- 未验证真实 Artifact 文件存在性、哈希、内容下载、存储路径访问；
- 未验证网络故障、真实依赖超时 504 或生产 app 挂载；
- 以上均保持 `NOT_GRANTED`，不在本次本地合成实现结论内。
