# WO-DSBIT-PRODUCTION-LOCAL-DEPLOYMENT-PILOT-01 — L0 本地环境基线报告

- 工单：WO-DSBIT-PRODUCTION-LOCAL-DEPLOYMENT-PILOT-01 v1.0
- 阶段：L0 Local Environment Baseline
- 执行日期：2026-12-31（Asia/Shanghai）
- 执行范围：Owner 本地 Windows 开发工作站；未登录、未访问、未修改任何云服务器或生产环境
- 结论：本地基线可用；隔离试点数据库在实施前不存在，满足独立创建前置条件

## 1. 本地工作站与环境

| 项目 | 基线事实 |
|---|---|
| 操作系统/Shell | Windows，PowerShell 7.6.4 |
| Python 解释器 | `D:\Program Files (x86)\python\python.exe` |
| PostgreSQL | 本地 PostgreSQL 16.10，服务运行中，仅回环 `127.0.0.1:5432` 免密（本地 trust）连接 |
| psql | `D:\Program Files (x86)\PostgreSQL\16\bin\psql.exe` |
| Ds Bit Admin 已接受基线工作区 | `E:\workspace\.scratch\dsbit-admin-wo03-s2-api01-04`，分支 `feat/wo-morrishk-dsbit-wo04-stage-b-local`，HEAD `fb95a1a1e0b1846f8a9911855812146ce4d6fafe`，初始工作区干净 |
| 共享主仓库 | `E:\workspace\icpdf-extractor` 存在未提交改动，本轮未触碰 |
| 本工单独立 worktree/分支 | `E:\workspace\.scratch\dsbit-production-pilot-local`，分支 `feat/wo-dsbit-production-local-deployment-pilot-01`，基于 `fb95a1a1e0b1846f8a9911855812146ce4d6fafe` |
| PDF Parser 基线 | `E:\workspace\icpdf-extractor-stage-b1`，HEAD `55852f126d50971c67c42f0c2613ae585217adfd`，与 Settings 期望提交一致，工作区干净 |
| Parser 依赖/夹具 | 解释器存在；`tests\fixtures\synthetic.py` 存在 |
| 既有 Admin 自动化基线 | 初始执行 `pytest admin/tests` 退出码 0（无失败） |

## 2. 数据库基线

- 本地存在既有 `dsbit_admin_local`、`dsbit_wo03_s1b1_test` 等历史库；本工单实施前检查确认 `dsbit_production_pilot_local` **不存在**。
- 试点库因此是新建的独立数据库，不是将历史隔离库改名。
- 既有本地角色：`dsbit_admin_owner`（数据库所有者，NOLOGIN）、`dsbit_admin_app`（Admin 本地应用身份）。
- 本工单只创建本地试点专用角色 `dsbit_business_read`、`dsbit_parser_local`；未触碰任何既有角色属性或历史库 ACL。
- 本地 PostgreSQL 使用免密 trust 仅适用于本机回环试点，不作为生产认证配置，也不得复制到生产。

## 3. 本地文件存储与端口基线

| 项目 | 基线事实 |
|---|---|
| 已批准本地存储根 | `E:\workspace\.scratch\dsbit-admin-03-dev\public\pdf`（由 accepted `artifact_storage._assert_under_approved` 约束） |
| 本工单本地试点存储子目录 | `E:\workspace\.scratch\dsbit-admin-03-dev\public\pdf\wo_dsbit_local_pilot_20261231`（新建，初始为空） |
| 本地约定端口 | Business API 8091、Admin 8092、Parser Worker 8093；启动前均未被占用 |
| 云服务器/生产操作 | 无登录、无写操作、无数据库连接、无部署配置修改 |

## 4. 测试 PDF 来源基线

- Owner 明确指定本地测试 PDF 目录：`E:\workspace\IcPdfParser\data\pdfs`。
- 仅在本地读取 Owner 指定目录；未访问云端客户文件或生产文件。
- 目录中大量 `.pdf.part` 为 0 字节；初始最小非空 PDF 为 `BT-MSPAUDSINK__Bluetooth_20_26_20MSP430_QSG.pdf`（21,947 字节）。
- 后续 L4 解析探测发现部分真实 PDF 与 Stage B-1 参数抽取条件不兼容（详见 Parser/Artifact 报告），最终端到端验证采用同目录下可成功完成 Stage B-1 的 `74FCT16244CTPVCTG4__cy74fct16244t.pdf`（63,694 字节，SHA-256 `718c5ef091ce8b60c83da6cbf13bb3ebaea1d41af0a891f831aa553f3924c4bc`）。

## 5. 复用与不重做边界

- 复用已接受的 Ds Bit Admin 本地实现（WO-03 S2、WO-04 Stage B、S1 迁移/ledger、R03 与 WO-04 v1.0-rc2-REV1 合同）；未修改冻结合同、权限语义、错误结构、分页和可见性规则。
- 复用已接受 0001 Layer1 审核包中的基础迁移 DDL，逐字节复制到本分支 `admin/migrations/0001_dsbit_admin_schema.sql`，SHA-256 `4ef9f76d9bd67d9c630e139723e9362426bf8022b7d82a091b3fe434dcbeb126`。
- 未修改 Morrishk 业务源码；未修改云服务器部署文件或配置。
- 未将本地试点凭据、真实文件、密钥或数据库数据提交 Git。

## 6. 基线差异与 L0 披露

1. 工单文字描述 Admin 继续使用「独立 React + Vite SPA」；实际已接受基线仓库内不存在 `package.json` / `vite.config.*` / React 源码，实际为 FastAPI 同源原生 HTML/CSS/JS SPA（`admin/src/dsbit_admin/static/index.html`、`styles.css`、`app.js`），且不是 Morrishk Next.js。本轮复用已接受 SPA，并在 Admin 报告中披露该差异。
2. 本地 PostgreSQL 免密回环连接仅为本地试点条件；生产必须配置真实身份认证、TLS 与独立凭据管理。
3. 基线工作区 `/api/meta` 仍带历史 `WO-DSB-ADMIN-03` 静态提示文字；试点运行后在徽标处运行期显示 `本地生产试点环境 · 本地合成测试数据（非生产）`，并保留静态文字兼容已接受 UI 测试（详见 Admin 报告）。
