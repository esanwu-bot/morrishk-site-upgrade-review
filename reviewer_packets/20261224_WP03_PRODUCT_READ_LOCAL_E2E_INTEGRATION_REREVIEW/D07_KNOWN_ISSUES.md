# D07 已知问题清单（WP-03 修正包）

## 本轮修正状态

上一独立 Reviewer 复核（审核包 `75fceff`）提出的唯一阻塞项：D-15 审计缺少请求参数元数据。

**已关闭**：
- 审计事件新增固定白名单元数据字段 `request_parameter_names`，当前唯一允许值为 `["document_id"]`；
- `AuditEvent.__post_init__` / `make_event` 对参数名称实施固定白名单校验，白名单之外名称抛出 `ValueError`，不会写入审计；
- 审计仅记录参数名称元数据，不记录 `document_id` 实际值、查询串、完整 URL、请求头、Token 或其他未批准参数；
- 成功、缺少 Authorization、请求格式错误、错误 Token、scope 不足、资源不存在、数据库失败、JWKS 不可用等路径均已产生带 `request_parameter_names: ["document_id"]` 的审计记录并验证无敏感值泄露；
- `tools/wp03_local_e2e.py` 在全部 16 个 HTTP/边界场景与 12+3+1 条审计记录上校验该固定元数据。

## 阻塞项

WP-03 本地合成实施范围内未发现阻塞项；本轮修正后的状态等待独立 Reviewer 复核确认。

## 非阻塞披露

| 编号 | 类别 | 披露内容 | 当前处置 |
|---|---|---|---|
| D07-01 | PostgreSQL 角色权限 | `icpdf_wp02_test_role` 是测试库和三张表的 owner，具备 INSERT/UPDATE/DELETE/TRUNCATE 等 owner 权限；只读事务约束阻止 Repository 事务内写操作，但非角色级最小权限。 | 如实记录；未建立生产最小权限角色（WP-03 未授权）。 |
| D07-02 | 生产数据库准备 | 生产最小权限数据库角色、生产数据库连接与迁移尚未建立/未授权。 | 后续生产准备阶段单独授权。 |
| D07-03 | Keycloak / 真实身份 | Keycloak 未部署；生产 issuer、JWKS、Token Endpoint 未开展真实联调；所有 Token 与 JWKS 均为合成材料。 | 保持未授权边界。 |
| D07-04 | JWKS 故障外部形态 | JWKS 不可用时实测返回空体 500（fail-closed，无产品数据），但外部 HTTP 状态码/响应体仍属 Owner 未决项，本次仅记录实际行为，未冻结为新契约。 | 提交 Owner 决定，不在 WP-03 自行定契约。 |
| D07-05 | 非成功路径审计故障 | 审计 Sink 写入失败时：成功读取 fail-closed（500 空体、无产品数据）；400/401/403 等非成功路径仍保留原契约响应并输出固定字段脱敏运维日志，不宣称所有路径均审计失败阻断。 | 按 WP-02 已披露行为验证并记录。 |
| D07-06 | 可选审计 Sink | `create_app()` 在 `audit_sink=None` 时不产生审计（既有契约测试默认）；真实本地入口 `server.py` 始终注入 `JsonLineAuditSink`。 | 后续如新增真实启动入口须强制注入审计 Sink。 |
| D07-07 | D-15 请求参数元数据 | 已记录固定白名单参数名称 `request_parameter_names: ["document_id"]`；按 D-15 最小化与隐私要求**不记录参数值**（包括 `document_id` 值、查询串、完整 URL、请求头）。若后续需要更多非敏感参数名称或值，应另行由 Owner 决定扩展白名单。 | 原 Reviewer 阻塞项已关闭；参数值不记录保留为最小化设计说明。 |
| D07-08 | pipeline.py 既有失败 | 完整套件唯一失败为既有 Windows CRLF 工作树哈希测试：`test_a1_10_pipeline_py_is_byte_identical_to_the_authorised_snapshot`；本次修正提交仍未修改 `pipeline.py`。 | 单独归因，不修改 `pipeline.py`、不降低测试标准。 |
| D07-09 | Reviewer 环境边界 | 应用提交 `f85ec7a` 与修正提交 `27e7227` 均尚未推送到应用仓库远端；Reviewer 无法直接访问本地应用仓库与本地 PostgreSQL/测试密钥。 | 复核包提供累计与修正差异、文件 SHA-256、脚本源码、干净 worktree 测试输出和脱敏运行证据；如 Reviewer 需重跑，另行授权推送或取得代码。 |
| D07-10 | D-15 留存/全量字段 | 当前实现是 WP-02 授权的 D-15 最小审计子集（JSONL 本地文件，现已包含固定请求参数名称元数据），不代表原始 D-15 全部字段及长期留存要求已完成。 | 保留为后续生产准备/合规决定。 |
| D07-11 | 临时合成密钥 | 脚本每次运行在内存中生成合成 RSA 密钥/JWT，不保存；因此运行证据中的 Token 无法在交付包外复现，只能通过 runner 重跑复现。 | 有意设计，避免私钥进入交付包。 |