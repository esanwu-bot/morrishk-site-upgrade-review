# WO_PRODUCTION_ENVIRONMENT_EVIDENCE.md

| 字段 | 内容 |
|---|---|
| 工单 | `WO-MORRISHK-DSBIT-PRODUCTION-ENVIRONMENT-DISCOVERY-READONLY-01` v1.0 |
| 检查日期（Asia/Shanghai） | 2026-12-31 |
| 授权依据 | Owner 明确回复“批准” |
| 证据范围 | 只读文件/配置模板/运行文档/服务与进程名称/端口/SSH Host 别名/环境变量名称；不含任何凭据、秘密值或完整连接串 |
| 总体结论 | `NOT_FOUND_IN_INSPECTED_SCOPE`（生产数据库目标 `PRODUCTION_DB_TARGET_UNCONFIRMED`） |

## 证据等级说明

- `VERIFIED`：有明确、可追溯的现有证据。
- `PARTIALLY_VERIFIED`：存在部分证据，但无法完整建立运行服务与数据库目标关系。
- `UNCONFIRMED`：没有足够证据确认。
- `NOT_FOUND_IN_INSPECTED_SCOPE`：在本次实际检查范围内未发现；不等于整个组织不存在。

## 证据清单

| 证据编号 | 来源文件或已有资源 | 核验对象 | 观察结果 | 可信度 / 证据等级 | 对应结论 |
|---|---|---|---|---|---|
| E-01 | `E:\workspace\.scratch\dsbit-admin-wo03-s2-api01-04\admin\run_local.py` | Ds Bit Admin 本地启动入口 | 启动器固定 `bind_host="127.0.0.1"`，默认端口 8090（`DS_ADMIN_PORT` 可覆盖）；设置 `DS_ADMIN_DATABASE_URL` 时连接本地 `dsbit_admin_local`，否则回退内存存储；文件说明不连接真实 OIDC/Keycloak/外部 Business API/生产数据库 | VERIFIED | Ds Bit 已查入口仅本地开发，无生产入口 |
| E-02 | `E:\workspace\.scratch\dsbit-admin-wo03-s2-api01-04\admin\src\dsbit_admin\db.py` | Ds Bit Admin 数据库连接边界 | 环境变量仅 `DS_ADMIN_DATABASE_URL`；`validate_admin_database_url` 强制只允许回环主机、拒绝 `service` 参数、数据库名必须为 `dsbit_admin_local` | VERIFIED | 代码层面的数据库配置为本地隔离限界，非生产配置 |
| E-03 | `E:\workspace\.scratch\dsbit-admin-wo03-s2-api01-04\.env.example`、`dsbit-admin-03-dev\.env.example`、`icpdf-extractor\.env.example` | 环境配置模板 | 模板仅列出本地 `DS_ADMIN_DATABASE_URL=`（注释限定 `127.0.0.1:5432/dsbit_admin_local`）与本地测试 `ICPDF_PRODUCT_READ_DATABASE_URL=`（注释限定 `icpdf_wp02_test`）；注释明确不得放真实凭据/生产数据库 URL；无生产主机/库名/连接配置 | VERIFIED | 未发现生产数据库配置标识 |
| E-04 | `E:\workspace\.scratch\dsbit-admin-wo03-s2-api01-04\admin\README.md` | Ds Bit Admin 运行状态与部署说明 | 文档标注“仅限本地开发”“本地隔离环境 · 合成数据（非生产）”；连接串仅回环 + `dsbit_admin_local`；生产/预发数据库接入、真实 OIDC 仍为未授权/未验证；业务只读服务“未挂 HTTP 路由” | VERIFIED | 未发现生产部署或挂载 |
| E-05 | `E:\workspace\.scratch\dsbit-admin-wo03-s2-api01-04` 仓库内文件名扫描（排除 `.git`/`.venv` 等） | 部署/启动/服务配置 | 仅发现 `.env.example` 与 `admin/run_local.py`；未发现 Dockerfile、docker-compose、systemd `.service`、Nginx/Gunicorn/PM2/K8s/Helm 或部署/回滚脚本 | NOT_FOUND_IN_INSPECTED_SCOPE | 未发现 Ds Bit 生产部署材料 |
| E-06 | `E:\workspace\.scratch\dsbit-admin-wo03-s2-api01-04\admin\docs\WO03_S1_RUNBOOK.md`、`admin\src\dsbit_admin\business_read\config.py` | Business API 配置变量与生产挂载 | `DSBIT_V1_READ_DATABASE_URL` 等 `DSBIT_V1_*` 仅由 `business_read/config.py` 及本地适配器/测试读取；`create_business_read_app`/`create_wo04_local_app` 仅在测试/本地模块引用，未见生产 app 入口挂载；Runbook 要求只读角色为 `dsbit_business_read` | VERIFIED（本地代码/文档） | 无生产 Business API 运行证据；`dsbit_business_read` 生产连接未确认 |
| E-07 | `E:\workspace\.scratch\dsbit-admin-03-dev\.env` 等仓库路径存在性检查 | 实际 `.env` 文件 | `dsbit-admin-03-dev`、`dsbit-admin-wo03-s2-api01-04`、`icpdf-extractor`、`morrishk-site-r43-wt`、`morrishk-site-wo-product-query-rev1` 下均不存在 `.env`（仅 `.env.example`） | VERIFIED | 未读取实际凭据；当前本地无生产环境文件 |
| E-08 | 本机 Windows 服务/进程/监听端口只读检查 | 本机 Ds Bit 运行环境 | 服务可见 `postgresql-x64-16`、`MySQL84LTS`、`phpStudySrv` 等，无 Ds Bit/uvicorn/gunicorn/nginx/docker/k8s 服务；进程无 Ds Bit Web 服务；端口 8000/8090 未监听；本地 PostgreSQL 仅 `127.0.0.1:5432` | VERIFIED | 本地无 Ds Bit 生产服务；本地 PostgreSQL 不能当作生产目标 |
| E-09 | 本机 `Get-ScheduledTask` 与任务动作检查 | 本地计划任务登记 | 仅匹配到 `IcPdfParser-Daemon`（Running），执行 `pythonw.exe`，工作目录 `E:\workspace\IcPdfParser`；无 Ds Bit 计划任务 | VERIFIED | 无 Ds Bit 服务注册；IcPdfParser 任务与本工单目标无关 |
| E-10 | 本机 `~/.ssh/config` Host 别名、`~/.kube/config` 存在性检查 | 已有 SSH/集群连接入口 | `~/.ssh/config` 仅有 `Host github.com`；`~/.kube/config` 不存在；SSH 目录仅见 Key 文件名，未读取私钥内容 | VERIFIED | 未发现生产 SSH 主机别名/K8s 配置；无现成 Ds Bit 生产入口 |
| E-11 | 本机环境变量**名称**筛选与命令可用性检查 | 生产配置注入与部署工具 | 未发现 `DSBIT`/`DS_ADMIN`/`PRODUCT_READ`/`PREPROD`/`STAGING`/`PROD`/`APP_ENV`/`ENVIRONMENT`/`DATABASE_URL`/`MORRISHK` 名称环境变量；`docker`、`podman`、`kubectl`、`nginx`、`pm2` 命令均未安装 | VERIFIED | 本地无生产配置注入/容器编排工具证据 |
| E-12 | 本机 hosts 文件匹配行检查 | 本地域名映射 | 无 `dsbit`/`morrishk`/`0668xgwl`/`preprod`/`staging`/`prod` 匹配行 | VERIFIED | 无本地生产域名映射证据 |
| E-13 | 已授权 Linux 云主机环境只读检查（`hostname`、目录、systemd、进程、端口） | 云主机运行环境 | 主机名为 `vefaas-...-sandbox`；`/srv` 为空；`/var/www` 仅平台模板；无 Ds Bit 项目/服务/进程/端口/systemd unit；仅平台 Nginx（`/opt/gem/nginx.conf`）；无 docker/kubectl | VERIFIED | 该环境为 Agent 平台沙箱，非 Ds Bit 生产环境 |
| E-14 | `E:\workspace\xgwl\阿里云ECS部署方案.md`、`xgwl\deploy\nginx-0668xgwl.conf` | 相邻项目生产部署记录 | 文档记录 ECS `8.152.97.191`、域名 `www.0668xgwl.com`、Docker 端口 9112、Nginx 分流；含手动 SSH 部署命令示例；全文未提及 Ds Bit/PostgreSQL/Ds Bit 数据库 | PARTIALLY_VERIFIED（仅文档记录，未联网复核） | 存在相邻项目生产主机材料，但不能证明 Ds Bit 生产存在；不进行 SSH 尝试 |
| E-15 | `E:\workspace\IcPageGenWebSite\deploy\部署说明.md` | 相邻项目 ECS 部署记录 | 记录 ECS 后端 `/www/wwwroot/icpdfparser`、容器 `icpg_nginx`/`icpg_php`/`icpg_mysql`、域名 `api.icpagegen.0668xgwl.com`/`admin.icpg.0668xgwl.com`；未提及 Ds Bit/PostgreSQL 生产数据库 | PARTIALLY_VERIFIED（仅文档记录，未联网复核） | 属于 IC PageGen/IcPdfParser 部署，非 Ds Bit 生产证据 |
| E-16 | `E:\workspace\IcPdfParser\deploy\docker-compose.yml` | 相邻项目容器服务定义 | 服务名包含 `icpdf-server`、`icpdf-redis`、`icpdf-fetch`、`icpdf-llm`、`icpdf-render`、`icpdf-preprocess`、`icpdf-audit`、`icpdf-beat`；未发现 Ds Bit/PostgreSQL 服务 | VERIFIED（文件结构） | 属于 IcPdfParser 栈，不是 Ds Bit 生产部署 |
| E-17 | `E:\workspace\独立站\morrishk-site-r43-wt\docs\deployment\README.md`、`docs\database\README.md` | Morrishk 部署/数据库现状 | 记录 Morrishk 为 nginx+PHP-FPM（宝塔）、MySQL 5.6.50 库 `morris`、前缀 `snsii_`；预发布 `UNVERIFIED`，生产“存在（据既有文档）、本轮未连接”；部署/回滚/数据库备份脚本不存在；数据源为 Morrishk MySQL，不是 Ds Bit PostgreSQL | VERIFIED（文档事实） | Morrishk 自身生产站点记录，不是 Ds Bit 生产数据库证据 |
| E-18 | `E:\workspace\.scratch\morrishk-dsbit-integration-handoff-01-review\10_project_baseline\MORRISHK_P0_01_REPOSITORY_AND_DEPLOYMENT_BASELINE.md` | Morrishk 生产部署基线 | 记录 `https://www.morrishk.net/` 于 2026-11-17 返回 HTTP 200、nginx、宝塔+nginx+PHP-FPM；生产代码目录、PHP/MySQL 运行时、环境变量注入方式、vhost/计划任务/日志备份、生产代码与基线提交对应关系均 `UNVERIFIED`；部署与回滚脚本不存在；本轮未登录生产服务器 | PARTIALLY_VERIFIED（历史记录，未实时复核） | 仅证明 Morrishk 站点存在，不证明 Ds Bit 生产环境或数据库 |
| E-19 | `E:\workspace\独立站\morrishk-site-r43-wt\deploy\nginx\morrishk.conf`、`docker-compose.yml` | Morrishk nginx/容器配置 | Nginx 配置为 `server_name www.morrishk.net`、`root /var/www/morrishk/web`、`fastcgi_pass 127.0.0.1:9000`；compose 仅见 `php` 服务（`yiisoftware/yii2-php:7.4-apache`），未发现 Ds Bit 上游配置 | VERIFIED（文件内容） | 属 Morrishk PHP 站点，非 Ds Bit 部署 |
| E-20 | `E:\workspace\.scratch\morrishk-site-wo-product-query-rev1\config\api.php` | Morrishk 数据源配置默认值 | 仅从服务端环境变量读取 `PRODUCT_DATA_PROVIDER`（默认 `mock`）、`MOCK_SCENARIO`（默认 `normal`）、`DSBIT_PRODUCT_READ_ENABLED`（默认 false）；不注册 db/mailer 等组件 | VERIFIED | Morrishk 集成基线为 Mock/禁用；生产实际注入未验证 |
| E-21 | `E:\workspace\.scratch\morrishk-site-wo-product-query-rev1\service\products\ProductServiceFactory.php`、`service\dsbit\*` | Morrishk Provider 实现 | 固定实例化 `DisabledDsBitProductProvider`；非 mock 或 `dsbitReadEnabledFlag=true` 时 fail-closed 且不回退 Mock；`DsBitProductProvider` 注释说明生产代码仅提供禁用实现，真实网络实现属后续授权；无 HTTP/Token/Client 实现 | VERIFIED | 现有代码无真实 Ds Bit 调用能力 |
| E-22 | `E:\workspace\.scratch\morrishk-site-wo-product-query-rev1\docs\implementation\WO-MORRISHK-SITE-FOUNDATION-01\RUNBOOK.md`、`OWNER_AUTHORIZATION_AND_REVIEW.md`、`ACCEPTANCE_REPORT.md`、`.env.example` | Morrishk 真实联调/OAuth/配置边界 | 文档明确仅本地 synthetic/Mock 验收，不含真实 Ds Bit/Keycloak/数据库/凭证/生产部署；`DSBIT_LIVE_INTEGRATION: NOT_AUTHORIZED`；`MORRISHK_DSBIT_*` 不读取/不配置；`.env.example` 仅含 Morrishk MySQL/Cookie/SMTP/Cloudflare，无 Ds Bit OAuth/生产 DB 配置 | VERIFIED | 未发现真实 OAuth Client 配置或生产调用证据 |
| E-23 | `E:\workspace\.scratch\wo-morrishk-dsbit-wo03-wo04-real-data-readiness-01\..._STAGE_A_READONLY_REPORT.md` | 前置真实数据接入准备结论 | D-17 记录真实运行环境挂载/配置/密钥审计为 GAP/NOT_VERIFIED：`create_business_read_app`/`create_wo04_local_app` 仅被本地适配器/测试引用，未在 `app.py` 或生产入口挂载；`DSBIT_V1_*` 仅由 `config.py` 读取，`.env.example` 未列出；真实审计仍为本地 JSONL | VERIFIED（前序报告记录） | 无已确认的生产入口/配置注入证据 |
| E-24 | `E:\workspace\.scratch\wo-morrishk-dsbit-wo03-db-schema-migration-readonly-01\WO03_DB_SCHEMA_MIGRATION_READONLY_REPORT.md` | 前序 PREPROD 识别结果 | 第二轮 PREPROD 只读识别未发现真实 PREPROD Ds Bit 数据库/部署/连接入口；未连接数据库、未创建 `dsbit_business_read`；结论 `BLOCKED_TARGET_IDENTITY_UNCONFIRMED` | VERIFIED（前序报告） | PREPROD 未发现；本工单转向现有生产材料后仍未发现 Ds Bit 生产入口 |
| E-25 | `E:\workspace\.scratch\wo-morrishk-dsbit-wo03-s0-readonly-inventory-01-delivery\WO03-S0-01-DSBIT-ADMIN-DATA-MODEL.md`、`wo-dsb-morrishk-local-startup-guide-01-delivery\LOCAL_ENVIRONMENT_INVENTORY.md` | Ds Bit 环境盘点 | S0 仅检查本地隔离测试库 `dsbit_admin_local`，生产/预发未连接核验；本地启动盘点记录 `local-synthetic`、绑定 127.0.0.1、无真实 Keycloak/Ds Bit 业务凭证 | VERIFIED（前序报告） | 现有 Ds Bit 证据仍限于本地隔离/合成环境 |
| E-26 | 本次扫描 `E:\workspace\DsBit`、`E:\workspace\dsenv` | 其他可能部署目录 | `E:\workspace\DsBit` 仅 `prototype.html`；`E:\workspace\dsenv` 为 Python 虚拟环境（`Include/Lib/Scripts/share` 等） | VERIFIED | 非 Ds Bit 生产部署目录 |

## 证据到结论映射

- **生产部署不存在（检查范围内）**：E-01～E-13、E-23～E-26。
- **生产数据库目标未确认**：E-02～E-04、E-06、E-10、E-11、E-23～E-25。
- **相邻生产记录存在但非 Ds Bit**：E-14～E-19。
- **Morrishk → Ds Bit 无真实生产调用证据**：E-20～E-22。
- **最终结论**：`NOT_FOUND_IN_INSPECTED_SCOPE`；生产数据库目标：`PRODUCTION_DB_TARGET_UNCONFIRMED`。
