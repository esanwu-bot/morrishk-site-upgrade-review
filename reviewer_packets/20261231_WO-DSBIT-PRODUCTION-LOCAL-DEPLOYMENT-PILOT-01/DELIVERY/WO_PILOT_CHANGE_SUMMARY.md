# WO-DSBIT-PRODUCTION-LOCAL-DEPLOYMENT-PILOT-01 变更摘要

## 1. 基线与提交

| 项目 | 值 |
|---|---|
| 业务源代码仓库（origin） | `https://codeup.aliyun.com/5f0af04d5fd102f22f6b747c/icpdf-extractor` |
| 实施 worktree | `E:\workspace\.scratch\dsbit-production-pilot-local` |
| 实现分支 | `feat/wo-dsbit-production-local-deployment-pilot-01` |
| 基线提交 | `fb95a1a1e0b1846f8a9911855812146ce4d6fafe` |
| 实现提交 | `f9bce6c441eca15ff4f361c5c4df682691fe320b` |
| 变更规模 | 16 个文件：14 个新增（A），2 个修改（M）；+3068 / -3 |
| 业务源仓库远端 Push/Merge/部署 | 未执行（仅本地 commit） |
| 审核仓库 | `git@github.com:esanwu-bot/morrishk-site-upgrade-review.git` |
| 审核分支 | `review/20261231-wo-dsbit-production-local-deployment-pilot-01` |
| 审核包基分支 | `review/20261231-wo-morrishk-dsbit-wo04-stage-b-delivery-01-rev1` @ `3616333` |

## 2. 文件变更清单

### 新增（14）

- `admin/migrations/0001_dsbit_admin_schema.sql`：从已接受 Layer1 审核包原样复制的 0001 基础迁移，SHA-256 `4ef9f76d9bd67d9c630e139723e9362426bf8022b7d82a091b3fe434dcbeb126`（不写 ledger 行，按已接受 Layer1 设计）。
- `admin/pilot/bootstrap_local_pilot.py`：本地试点库初始化/迁移/角色创建脚本（仅允许本地回环试点目标）。
- `admin/pilot/verify_pilot_database.py`：试点库结构、约束、PBK、Artifact、`data_version` 验证脚本。
- `admin/pilot/live_service_smoke.py`：三个本地服务的 HTTP 冒烟脚本。
- `admin/pilot/ui_pilot_smoke.py`：Admin 浏览器 UI 自动化脚本（Playwright Chromium）。
- `admin/pilot/sql/pilot_grants_business_read.sql`：`dsbit_business_read` 列级只读授权 SQL（仅试点库）。
- `admin/pilot/sql/pilot_grants_parser_local.sql`：`dsbit_parser_local` 本地 Parser DML/查询授权 SQL（仅试点库）。
- `admin/run_pilot_admin.py`：Admin 本地试点服务入口，仅 127.0.0.1:8092。
- `admin/run_pilot_business_api.py`：Business API 本地试点服务入口，仅 127.0.0.1:8091。
- `admin/run_pilot_parser_worker.py`：Parser Worker 本地试点入口，仅 127.0.0.1:8093。
- `admin/src/dsbit_admin/pilot_db.py`：试点配置、URL 约束与数据库身份校验。
- `admin/src/dsbit_admin/pilot_postgres.py`：真实 PostgreSQL 只读 Reader/连接提供器/确定性 Parser Run 外部 ID 映射。
- `admin/src/dsbit_admin/pilot_runtime.py`：Business API 试点装配、`LOCAL_SYNTHETIC_AUTH_ONLY` 标记、Admin BFF allowlist。
- `admin/tests/test_local_pilot_postgres_e2e.py`：本地真实 PostgreSQL 接入、边界、端到端与失败路径测试（`DS_PILOT_E2E=1` 门控）。

### 修改（2）

- `admin/src/dsbit_admin/static/index.html`：仅增加环境徽标 id 与登录说明透明化，保留旧静态文字兼容已接受测试；不新增功能/权限。
- `admin/src/dsbit_admin/static/app.js`：运行期将徽标替换为试点环境标签 `本地生产试点环境 · 本地合成测试数据（非生产）`。

## 3. 主要实现内容

1. **数据库**：新建 `dsbit_production_pilot_local`（owner `dsbit_admin_owner`），执行 0001 与已接受 0002/0003/0004A/0004B/0005，新建仅本地使用的 `dsbit_business_read`（只读、列级 SELECT、无表级授权）和 `dsbit_parser_local`（必要 DML/查询）；撤销试点库 PUBLIC CONNECT；历史库无变化。
2. **Business API**：以真实 PostgreSQL Reader 替换内存 Store 进行试点读取，保持 R03/WO-04 冻结字段/错误/权限/分页/可见性语义；认证明确使用 `LOCAL_SYNTHETIC_AUTH_ONLY` 本地合成 TokenVerifier。
3. **Admin**：复用已接受 FastAPI 同源原生 SPA 连接试点库；仅运行期环境标签适配；浏览器自动化验证产品/文档/版本/Artifact/Parser Run/刷新/只读角色。
4. **Parser/Artifact**：使用 Owner 指定本地 PDF 目录中的 `74FCT16244CTPVCTG4__cy74fct16244t.pdf` 完成真实 Stage B-1 解析、六类 Artifact 登记与文件哈希校验、篡改 SOURCE_PDF 失败路径 409 保护。
5. **测试与证据**：全量 `178 passed / 10 skipped / 0 failed`；数据库验证 `passed=true`；两轮真实服务启动/HTTP/Playwright/停止，端口最终清零。

## 4. 未修改边界

- 未修改 R03 合同、WO-04 v1.0-rc2-REV1 冻结补充合同；未修改 API 字段/接口范围/权限语义/分页/错误结构。
- 未修改 Morrishk 业务源码；未修改云服务器部署文件或配置；未触碰共享主仓库 `E:\workspace\icpdf-extractor` 与 Parser 基线 worktree `E:\workspace\icpdf-extractor-stage-b1`。
- 未将本地合成 token、真实文件、密钥或数据库数据提交 Git；`pilot_tokens.local.json`、原始审计日志、解析产物、测试 PDF 不在审核包与 Git 中。
