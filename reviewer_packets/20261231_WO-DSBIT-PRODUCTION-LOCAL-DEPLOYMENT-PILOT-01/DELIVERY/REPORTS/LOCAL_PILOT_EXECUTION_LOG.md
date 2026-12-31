# LOCAL_PILOT_EXECUTION_LOG

- 工单：WO-DSBIT-PRODUCTION-LOCAL-DEPLOYMENT-PILOT-01 v1.0（Owner 已批准）
- 执行日期：2026-12-31（Asia/Shanghai）
- 执行环境：Owner 本地 Windows 工作站；PostgreSQL 16.10 本地实例；无云服务器/生产环境操作
- 实现分支/提交：`feat/wo-dsbit-production-local-deployment-pilot-01` @ `f9bce6c441eca15ff4f361c5c4df682691fe320b`（基线 `fb95a1a1e0b1846f8a9911855812146ce4d6fafe`；本地 worktree `E:\workspace\.scratch\dsbit-production-pilot-local`，未推送远程）
- 证据目录：`E:\workspace\.scratch\wo-dsbit-production-local-deployment-pilot-01\`
- 最终结论：`LOCAL_PILOT_COMPLETED_WITH_DISCLOSURE`

## 1. 阶段执行时间线（摘要）

| 阶段 | 主要动作 | 结果 |
|---|---|---|
| L0 基线 | 检查本地 PG16、已接受 Admin/API 基线、Parser 基线、端口与存储目录、Owner 测试 PDF 目录；确认 `dsbit_production_pilot_local` 不存在、8091/8092/8093 空闲、基线 `pytest admin/tests` 退出码 0 | 完成，记录于 `LOCAL_PILOT_BASELINE.md` |
| 分支准备 | 从共享仓库基于 `fb95a1a...` 创建独立 worktree 与分支；原共享主仓库 `E:\workspace\icpdf-extractor` 未触碰 | 完成 |
| L1 数据库 | 本地创建 `dsbit_production_pilot_local`（owner `dsbit_admin_owner`）；复制已接受 Layer1 的 `0001`（SHA-256 `4ef9f76d...`）；执行 `0002`/`0003`/`0004A`/`0005`/`0004B` 并登记 ledger；创建最小权限角色 `dsbit_business_read`/`dsbit_parser_local` 并只对试点库授权 | 完成；`verify_pilot_database.py` 最终 `passed=true`，与已接受 S1-B1 基线结构完全一致（columns 290 / constraints 127 / indexes 61 / triggers 3 / views 3，diffs={}） |
| L2 Business API | 新增 `pilot_db.py`/`pilot_postgres.py`/`pilot_runtime.py`/`run_pilot_business_api.py`；真实 PG 只读 Reader 替换内存 Store；本地合成 TokenVerifier 与 Admin BFF allowlist；API-01～06 + History 验证 | 完成，全部合同/可见性/fail-closed 验证通过；`LOCAL_PILOT_BUSINESS_API_VALIDATION.md` |
| L3 Admin | `build_pilot_admin_app`/`run_pilot_admin.py` 接入试点库；SPA 环境标识运行期适配；真实 PG 功能验证 + Playwright 浏览器验证 | 完成，`LOCAL_PILOT_ADMIN_VALIDATION.md` |
| L4 Parser/Artifact | Owner 目录 PDF 本地探测；选用可成功 PDF 完成真实 Parser Run；六类 Artifact 元数据/文件/哈希校验；篡改 SOURCE_PDF 失败路径验证 | 完成，`LOCAL_PILOT_PARSER_ARTIFACT_VALIDATION.md`；附兼容性与 NOT_PRODUCED 披露 |
| L5 E2E | PDF→Run→Artifact→PG→Business API→Admin 全链路；v2 历史隔离；指针不一致 fail-closed；DB 故障 503 不回退；重建实例/重启持久化；真实三服务两轮启动/停止 + HTTP + Playwright | 完成，`LOCAL_PILOT_END_TO_END_VALIDATION.md` |
| 自动化测试 | 最终完整 `pytest admin/tests -q`（`DS_PILOT_E2E=1`） | `178 passed, 10 skipped, 0 failed`；日志 `pytest_full.log` |
| 报告与提交 | 生成 7 份 `LOCAL_PILOT_*.md`、SHA-256 清单；本地 git commit；未推送、未建 PR/Merge/部署 | 完成 |

## 2. 发现的问题、修复与处理

1. **`bootstrap_local_pilot.py` 首次 psql 参数错误**：`_psql_file` 将带空格 keyword conninfo 作为 `psql` 第一个位置参数，导致 `-v ON_ERROR_STOP=1` 等未按预期解析、`0001` 未执行，随后 `0004A` 登记 ledger 因 `schema_migrations` 不存在失败。已将调用修正为 `psql -w -d <conninfo> -v ON_ERROR_STOP=1 -X -q ...`，以 `SET ROLE dsbit_admin_owner` 在试点库手动执行 `0001`，再 `--allow-existing` 完成后续迁移与 ledger 登记；未触碰其他数据库。
2. **边界测试失败**：新增 `pilot_postgres.py` 初始位于 `business_read/`，被已接受 `business_read` 边界静态测试扫描到 `psycopg.connect`。已移至 `admin/src/dsbit_admin/pilot_postgres.py` 并同步 `pilot_runtime.py`/测试导入；移动后边界测试与全量测试均通过。未修改已接受边界测试来绕过。
3. **并发 audit 测试偶发失败**：某次全量运行 `test_jsonl_concurrent_writers_do_not_interleave` 报 `AUDIT_LOCK_TIMEOUT`（负载时序），定向单跑通过，最终全量通过；属已接受并发审计测试的偶发时序问题，最终结果 0 failed。
4. **Owner 测试 PDF 兼容性**：本地探测中 `BT-MSPAUDSINK__Bluetooth_20_26_20MSP430_QSG.pdf` 失败（`PARSER_RUN_UNEXPECTED_PDF`/PARSE_EMPTY 0 候选），`32F8104-CNR__32F8104.pdf` 在 DuckDB 校验失败（`parameter_run_identity: result 0 != expected 1`）。最终选用 Owner 指定目录内可成功的 `74FCT16244CTPVCTG4__cy74fct16244t.pdf` 完成端到端；未修改 Parser 基线来绕过失败。
5. **Admin `/api/parser-runs/{id}/results` 延迟**：规范 Run 的 426 条 Evidence/候选返回 259,321 bytes，耗时约 12.5 秒；Playwright 解析任务页等待阈值延长至 60 秒并通过。已作为性能/评审发现披露，未修改已接受 API 合同或分页语义。
6. **Business API 启动 `icacls` 日志解码告警**：中文 Windows 下 Python `subprocess` 以 UTF-8 读取 `icacls` 本地化 stdout 触发 reader thread `UnicodeDecodeError`；服务启动和全部请求正常。作为非阻断已知问题披露，未在本轮修改已接受 `business_read/audit.py`。
7. **Admin 前端形态差异**：工单文字要求 React + Vite SPA，但已接受基线实际为 FastAPI 同源原生 SPA（无 `package.json`/Vite/React）。本轮复用已接受 SPA，未新建 React 工程；对 SPA 仅做运行期环境徽标透明化，保留旧静态文案兼容已接受 UI 测试。
8. **Parser 角色最小补充**：因已接受本地测试登录 `save_user()` 需要，`dsbit_parser_local` 获得 `users` 列级 UPDATE；因 Admin 解析任务查询需要，补充 `product_identities` 列级 SELECT。已核验不影响历史库（无历史库 schema USAGE），并在报告中明确不代表生产 ACL 设计。

## 3. 关键命令（可重复）

- 迁移初始化与验证：
  - `python admin/pilot/bootstrap_local_pilot.py --confirm-local-pilot --database-name dsbit_production_pilot_local --admin-url ...`（本地连接参数，不记录密钥）
  - `PYTHONPATH=<repo>/admin/src python admin/pilot/verify_pilot_database.py --database dsbit_production_pilot_local` → `passed=true`
- 自动化测试：
  - `PYTHONPATH=<repo>/admin/src;<repo>/admin/tests DS_PILOT_E2E=1 python -m pytest admin/tests -q` → `178 passed, 10 skipped, 0 failed`（日志 `pytest_full.log`）
- 真实服务启动（三次脚本均绑定 127.0.0.1；环境变量由本地未提交配置注入）：
  - `python admin/run_pilot_admin.py`（:8092）
  - `python admin/run_pilot_business_api.py`（:8091；`DSBIT_V1_*`、`DS_PILOT_TOKENS_JSON` 指向本地临时文件，该文件不入 Git）
  - `python admin/run_pilot_parser_worker.py`（:8093）
- 服务 HTTP 冒烟与 Browser UI：
  - `python admin/pilot/live_service_smoke.py` → `pilot_live_service_smoke.json`
  - `python admin/pilot/ui_pilot_smoke.py` → `pilot_ui_smoke.json` + `ui_screenshots/*.png`
- 最终结构校验：`verify_pilot_database.py` → `pilot_database_verification.json` (`passed=true`, `failures=[]`)

## 4. 最终数据库与运行状态快照

- 试点库：`dsbit_production_pilot_local`（PG 16.10，UTF8/C/C，owner `dsbit_admin_owner`），大小 10,703,331 bytes；ledger 记录 `0002`、`0003`、`0004A`、`0004B`、`0005` 共 5 行（applied_by=`dsbit_admin_owner`）；`0001` 按已接受 Layer1 设计不入 ledger。
- 表行数：products 22、product_identities 22、documents 15、document_versions 19、parser_runs 10、document_artifacts 203、artifact_reviews 0、evidence_manifests 9；全部为本地试点/合成测试数据，非生产数据。
- 试点存储：`E:\workspace\.scratch\dsbit-admin-03-dev\public\pdf\wo_dsbit_local_pilot_20261231`；资源快照时 402 文件 / 44.77 MB。
- 服务最终状态：8091/8092/8093 均无监听（两轮停止记录 `clean_stop=true`）；本地临时 token 文件保留在证据目录且明确不提交 Git。

## 5. Git 与交付记录

- 已提交文件（16 个，均在本工单 worktree，未触碰 Morrishk/共享主仓库/生产部署文件）：
  - `admin/migrations/0001_dsbit_admin_schema.sql`
  - `admin/pilot/bootstrap_local_pilot.py`、`verify_pilot_database.py`、`live_service_smoke.py`、`ui_pilot_smoke.py`
  - `admin/pilot/sql/pilot_grants_business_read.sql`、`pilot_grants_parser_local.sql`
  - `admin/run_pilot_admin.py`、`run_pilot_business_api.py`、`run_pilot_parser_worker.py`
  - `admin/src/dsbit_admin/pilot_db.py`、`pilot_postgres.py`、`pilot_runtime.py`
  - `admin/src/dsbit_admin/static/app.js`、`index.html`
  - `admin/tests/test_local_pilot_postgres_e2e.py`
- 本地 commit：`f9bce6c441eca15ff4f361c5c4df682691fe320b`（分支 `feat/wo-dsbit-production-local-deployment-pilot-01`）。
- 未提交/明确排除：`pilot_tokens.local.json`、本地数据库数据、本地解析产物文件、测试 PDF、临时日志。
- 未执行：远程推送、PR、合并、部署、云服务器登录/清理、生产数据库创建/迁移/导入、生产 OAuth/Keycloak、Morrishk Provider 启用；以上均保持未授权。

## 6. 报告清单（见同目录及 `LOCAL_PILOT_SHA256SUMS.txt`）

- `LOCAL_PILOT_BASELINE.md`
- `LOCAL_PILOT_DATABASE_VALIDATION.md`
- `LOCAL_PILOT_BUSINESS_API_VALIDATION.md`
- `LOCAL_PILOT_ADMIN_VALIDATION.md`
- `LOCAL_PILOT_PARSER_ARTIFACT_VALIDATION.md`
- `LOCAL_PILOT_END_TO_END_VALIDATION.md`
- `LOCAL_PILOT_EXECUTION_LOG.md`
- `LOCAL_PILOT_SHA256SUMS.txt`

最终结论：`LOCAL_PILOT_COMPLETED_WITH_DISCLOSURE`
