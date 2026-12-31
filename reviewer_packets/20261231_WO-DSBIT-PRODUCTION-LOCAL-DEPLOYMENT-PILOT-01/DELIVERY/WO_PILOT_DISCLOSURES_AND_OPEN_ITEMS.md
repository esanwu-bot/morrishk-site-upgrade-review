# WO-DSBIT-PRODUCTION-LOCAL-DEPLOYMENT-PILOT-01 披露与未完成事项

最终建议结论：**`LOCAL_PILOT_COMPLETED_WITH_DISCLOSURE`**（待 Owner/独立复核确认；本审核包不自动登记 Owner 验收）。

## 1. 工单要求与实际实现差异

1. **Admin 前端技术形态**：工单 L3 写明“继续使用独立 React + Vite SPA”。实际已接受基线仓库不存在 `package.json`、`vite.config.*` 或 React 源码，实际为 FastAPI 同源原生 HTML/CSS/JS SPA（`static/index.html`、`app.js`、`styles.css`），且不是 Morrishk Next.js。本轮按“先检查现有结构和运行状态，再决定复用”复用了已接受 SPA，仅做运行期环境标签透明化，未新建 React/Vite 工程。
2. **Admin 环境标签**：保留 `index.html` 旧静态文字 `本地隔离环境` 以兼容已接受 UI 测试，同时运行期通过 `/api/meta.environment_label` 将徽标替换为 `本地生产试点环境 · 本地合成测试数据（非生产）`；页面登录说明已改为不连接真实生产业务数据库的准确表述。

## 2. 认证与身份

1. **Business API 本地合成认证**：`LocalSyntheticTokenVerifier` 与 opaque synthetic token map，明确标记 `LOCAL_SYNTHETIC_AUTH_ONLY`；不是 Keycloak/OAuth/OIDC 接入，不构成真实生产认证已验证。
2. **Admin 本地测试身份模拟**：种子用户登录模拟，明确标记 `LOCAL_TEST_IDENTITY_SIMULATION_ONLY`；非真实 OIDC/Keycloak。
3. **本地 PostgreSQL 认证**：本地回环 127.0.0.1 免密 trust 连接，仅限本机试点，不得复制到生产；生产须配置密码/TLS/pg_hba 最小认证与凭据管理。

## 3. 数据库角色与 ACL 边界

1. 复用 `dsbit_admin_owner`（owner，NOLOGIN）与 `dsbit_admin_app`（Admin 本地应用）；新建 `dsbit_business_read`（LOGIN NOSUPERUSER NOCREATEDB NOCREATEROLE NOINHERIT，仅 CONNECT/USAGE + 显式列级 SELECT，无表级授权）与 `dsbit_parser_local`（同类属性，必要 DML/查询）。
2. 试点库已撤销 PUBLIC CONNECT；核验 `dsbit_business_read`/`dsbit_parser_local` 在 `dsbit_admin_local`、`dsbit_wo03_s1b1_test` 无 `dsbit_admin` schema USAGE，未对历史库执行写操作；既有 `dsbit_admin_app` 原在 `dsbit_admin_local` 有 USAGE，本轮未修改该库。
3. **本地试点 ACL 补充披露**：为使已接受本地测试登录 `save_user()` 工作，`dsbit_parser_local` 被授予 `users` 列级 UPDATE（含 `roles`、`active`、`display_name`、`failed_login_count`、`locked_until`、`created_at`、`username`；无 INSERT/DELETE）；因解析任务查询授予 `product_identities` 列级 SELECT。这属于本地试点最小补丁，**不构成生产 ACL 设计**，生产不得直接复用。

## 4. Parser 与 Artifact 限制

1. **真实 PDF 兼容性有限**：Owner 指定目录中探测到 `BT-MSPAUDSINK__Bluetooth_20_26_20MSP430_QSG.pdf` 失败（`PARSER_RUN_UNEXPECTED_PDF` / PARSE_EMPTY 0 候选），`32F8104-CNR__32F8104.pdf` 在 DuckDB 校验失败（`parameter_run_identity: result 0 != expected 1`）；最终选用同目录可成功的 `74FCT16244CTPVCTG4__cy74fct16244t.pdf` 完成端到端。不得将本轮成功外推为所有生产 PDF 可解析。
2. **DERIVED_PDF 未产出**：已接受 Stage B-1 不执行 PDF 转换，登记 1 条 `DERIVED_PDF`/`NOT_PRODUCED` 占位并关联 `source_artifact_id=ART-EE16E0441AF7`，不伪造文件。
3. **正式参数与 QC warning**：Stage B-1 正式参数固定 0，QC 为 `PASS_WITH_WARNINGS`（2 条 warning，9 partial tables），未改写为无警告通过。
4. **可选元数据为空**：`record_count` 在已接受 Stage B-1 登记中均为 null；部分内部 manifest/Parquet 的 `schema_version` 为 null；未伪造行数或版本。
5. **重复/并发解析未实测**：已执行篡改 SOURCE_PDF 失败路径（409 `SOURCE_PDF_INTEGRITY_ERROR`，无 Run/Artifact，当前指针保持 null/NOT_RUN）和已接受单活动 Run/重试自动化测试；未对真实 PDF 执行第二次完整重复解析与并发双启动压测。生产前应补充真实重复解析、并发拒绝与超时/中断恢复演练。

## 5. Admin UI 与性能

1. **UI 自动化覆盖范围**：Playwright 实测登录、环境标签、产品过滤/详情、文档 v1/v2、六类 Artifact/校验、解析任务页、刷新持久化、viewer 只读；分页按钮（上一页/下一页）未在浏览器逐点点击（分页与非法参数已由 HTTP/API 自动化验证）；未做跨浏览器/移动端。
2. **Admin `/results` 延迟**：`GET /api/parser-runs/{id}/results` 对 426 Evidence/候选返回 259,321 bytes、耗时约 12.5 秒；Playwright 等待阈值延至 60 秒后通过。已接受服务层实现，未改；生产前需性能剖析/优化（不改变合同）。
3. **查询评审**：Business API 使用固定 SQL/显式列投影/分页；未观察到异常，但生产前仍需查询计划与 N+1 评审（含已接受服务层对 Run 产物逐条读取的潜在 N+1）。
4. **Windows 日志解码告警**：Business API 启动时 `icacls` 本地化中文输出被 Python `subprocess` 以 UTF-8 读取导致 reader thread `UnicodeDecodeError`（`live_logs_restart/business.err.log`）；不影响服务启动与功能，属非阻断已知问题，需后续修正。

## 6. 数据与验证痕迹

- 试点库 `dsbit_production_pilot_local` 保留多轮测试/探测生成的 `LOCAL-PILOT-*` 测试夹具；最终表行数：products 22、product_identities 22、documents 15、document_versions 19、parser_runs 10、document_artifacts 203、artifact_reviews 0、evidence_manifests 9；全部为本地试点测试数据，非正式业务数据，未清理也未导入其他库/生产。
- 本地存储根 `E:\workspace\.scratch\dsbit-admin-03-dev\public\pdf\wo_dsbit_local_pilot_20261231` 含多轮测试产物（402 文件 / 44.77 MB），未提交 Git。

## 7. 未授权/未执行事项

- 云服务器登录后的任何写操作、资源清理；生产数据库创建/连接/迁移/导入；云端 PostgreSQL 安装；DNS/防火墙/安全组/网络配置修改；OAuth/Keycloak 生产配置；Morrishk 真实 Provider 启用；生产 PDF 解析或 Artifact 上传；生产部署；业务源码仓库 Push/Merge；任何未经 Owner 确认的生产数据访问。
- 审核仓库推送仅属于本轮 Owner 明确要求的审核材料交付（`推送审核仓库`），不构成业务源仓库或生产授权。

## 8. 生产部署前仍需完成

1. 真实 Keycloak/OAuth + Admin BFF 接入、凭据管理与模拟身份移除。
2. 生产 ACL/角色/认证策略评审、独立数据库/对象存储、备份恢复与故障演练。
3. 真实 PDF 语料兼容性评估、DERIVED_PDF 与正式参数流程决策。
4. Admin `/results` 延迟与 N+1/查询计划优化与受控压力测试。
5. Windows `icacls` 日志解码问题修复。
6. 确认 Admin 是否继续采用现有 SPA 或另建 React+Vite；补全 UI 分页/跨浏览器自动化。
