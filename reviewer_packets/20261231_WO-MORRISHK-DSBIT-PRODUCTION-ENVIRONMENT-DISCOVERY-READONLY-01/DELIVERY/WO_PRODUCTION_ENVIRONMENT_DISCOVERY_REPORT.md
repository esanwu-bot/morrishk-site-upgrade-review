# WO_PRODUCTION_ENVIRONMENT_DISCOVERY_REPORT.md

| 字段 | 内容 |
|---|---|
| 工单 | `WO-MORRISHK-DSBIT-PRODUCTION-ENVIRONMENT-DISCOVERY-READONLY-01` v1.0 |
| 类型 | Ds Bit 生产环境只读发现 |
| 执行日期（Asia/Shanghai） | 2026-12-31 |
| 授权依据 | Owner 对本工单 v1.0 明确回复“批准” |
| 实际检查范围 | 本地 Windows 主机只读检查 + 现有已授权 Linux 云主机沙箱环境只读检查 + 工作区既有源码/部署文档/配置模板/交付材料只读检查 |
| 生产数据库连接 | 未连接，未执行 SQL |
| 是否执行远程登录/SSH | 否（仅使用已有环境，不尝试新的 SSH 登录或远程访问） |
| 生产数据库目标身份 | `PRODUCTION_DB_TARGET_UNCONFIRMED` |
| 最终结论 | **`NOT_FOUND_IN_INSPECTED_SCOPE`** |
| 结论限定 | 仅表示“在本次实际检查范围内未发现”，不表示整个组织或所有服务器不存在该环境 |

## 1. 执行范围及授权依据

Owner 已批准本工单，允许使用 Agent 当前已经拥有的文件和环境只读访问权限，调查现有 Ds Bit 真实生产运行环境，识别生产部署、运行主机/服务、部署方式、配置注入、生产数据库非敏感身份标识以及 Morrishk → Ds Bit 生产调用关系。工单明确：

- 不连接生产数据库，不执行 SQL；
- 不尝试猜测账号、密码或连接地址登录，不新增 SSH Key 或凭据；
- 不读取/输出密码、Token、私钥、证书私密部分、完整连接串、完整进程环境变量或实际 `.env` 秘密值；
- 不修改任何服务器、配置、代码、数据库或服务，不部署、不创建环境、不 Push/Merge；
- 如需新的远程访问权限才能继续，停止并报告，不自行申请或创建访问权限。

本次实际检查以 **非敏感文件、文件名、模板、运行文档、服务/进程/监听端口名称、SSH 主机别名、环境变量名称和既有交付材料** 为限。未读取实际 `.env` 文件（检查的目标仓库均不存在 `.env` 文件，仅存在 `.env.example` 模板），未读取任何私钥内容，未连接任何数据库，未执行任何远程登录或网络探测。

## 2. Ds Bit 生产部署是否存在

**结论：`NOT_FOUND_IN_INSPECTED_SCOPE`。**

| 检查方向 | 实际观察 | 判断 |
|---|---|---|
| Ds Bit 源码部署材料 | Ds Bit 最新基线仓库 `E:\workspace\.scratch\dsbit-admin-wo03-s2-api01-04` 与本地开发工作树 `E:\workspace\.scratch\dsbit-admin-03-dev` 中，部署/启动相关文件仅有 `.env.example`、`admin/run_local.py`；未发现 Dockerfile、docker-compose、systemd `.service`、Nginx、Gunicorn/Uvicorn 部署配置、PM2、K8s/Helm、部署/回滚脚本 | 未发现生产部署材料 |
| Ds Bit 运行入口 | `admin/run_local.py` 明确为本地开发启动器：仅绑定回环 `127.0.0.1:8090`（可通过 `DS_ADMIN_PORT` 改端口），数据库仅允许回环 `dsbit_admin_local`，否则回退内存存储；文件说明“Never connects to a real OIDC provider, Keycloak, external Business API or production DB” | 只有本地开发入口，无生产入口 |
| Business API 生产挂载 | `create_business_read_app` / `create_wo04_local_app` 仅被测试或本地适配器引用；`admin/README.md` 记载业务只读服务层“仅内部服务模块、未挂 HTTP 路由”；阶段 A 报告 D-17 亦记载生产入口未挂载 | 未发现生产 HTTP 服务挂载 |
| 本地运行环境 | 本地 Windows 服务中无 Ds Bit 服务；进程无 uvicorn/gunicorn/Ds Bit 应用进程；监听端口无 `8000`/`8090`；仅存在本地 PostgreSQL 16（`127.0.0.1:5432`）、本地 MySQL 服务和 `IcPdfParser-Daemon` 计划任务（`E:\workspace\IcPdfParser`） | 本地无 Ds Bit 生产服务 |
| 现有云主机环境 | 已授权的 Linux 云主机环境主机名为平台沙箱（`vefaas-...-sandbox`），无项目部署目录（`/srv` 为空；`/var/www` 仅平台模板），无 Ds Bit systemd unit/进程/端口；Nginx 为平台运行配置（`/opt/gem/nginx.conf`） | 是 Agent 沙箱环境，非 Ds Bit 生产环境 |
| 主机/SSH 登记 | 本机 `~/.ssh/config` 仅有 `Host github.com`；无生产 SSH 主机别名；`~/.kube/config` 不存在；本机无 docker/podman/kubectl/nginx/pm2 命令；环境变量名称无 DsBit/生产数据库相关匹配 | 无现成 Ds Bit 生产访问入口 |
| 既有部署文档 | 集成交接部署基准、阶段 A 报告及前序 PREPROD 报告均未给出 Ds Bit 生产环境/生产数据库证据；明确生产/预发真实环境未连接、未验证 | 无 Ds Bit 生产证据 |

> 说明：`E:\workspace\DsBit` 仅有 `prototype.html`；`E:\workspace\dsenv` 为 Python 虚拟环境目录，不是部署配置；未将其作为生产环境证据。

## 3. 运行主机和服务登记信息

### 3.1 本机（PC-20260409SKMJ，Windows）

| 对象 | 观察结果 | 与 Ds Bit 关系 |
|---|---|---|
| Windows 服务 | 运行中：`postgresql-x64-16`（本地 PostgreSQL 16）、`MySQL84LTS`（本地 MySQL 8.4）、`phpStudySrv` 等；`MySQL84Test3308` 停止；未发现 Ds Bit/uvicorn/gunicorn/nginx/docker/k8s 服务 | 无 Ds Bit 服务登记 |
| 进程 | `postgres.exe`（本地 PostgreSQL 16）、`mysqld.exe`（本地 MySQL）、`pythonw.exe`（IcPdfParser 计划任务相关）；未发现 uvicorn/gunicorn/Ds Bit 应用进程 | 无 Ds Bit 运行进程 |
| 监听端口 | `127.0.0.1:5432`（PostgreSQL）；`3306`/`3307`（MySQL）；`8000`、`8090` 未监听；未发现生产业务端口登记 | 仅本地数据库服务 |
| 计划任务 | 仅匹配到 `IcPdfParser-Daemon`（Running），执行路径 `D:\Program Files (x86)\python\pythonw.exe`，工作目录 `E:\workspace\IcPdfParser` | 属于 IcPdfParser 本地本地服务/任务，不是 Ds Bit |
| SSH 配置 | `~/.ssh/config` 仅有 Host 别名 `github.com`；未发现生产服务器别名；目录中存在 SSH Key 文件但**未读取任何私钥内容** | 无现成 Ds Bit 生产 SSH 入口 |
| 主机/K8s/容器 | 无 `~/.kube/config`；无 docker、podman、kubectl、nginx、pm2 命令 | 无本地容器/集群生产登记 |
| hosts 文件 | 无 `dsbit`、`morrishk`、`0668xgwl`、`preprod`、`staging`、`prod` 匹配行 | 无本地生产域名映射证据 |

### 3.2 现有已授权 Linux 云主机环境

- 主机名：`vefaas-ly2odq4c-...-sandbox`（平台沙箱命名）；
- `/home/user` 仅见平台运行目录；`/srv` 为空；`/var/www` 仅平台模板；
- 无 Ds Bit/Morrishk/uvicorn/gunicorn/postgres/mysql 相关 systemd unit、进程或端口；
- Nginx 仅作为平台沙箱运行（`/opt/gem/nginx.conf`）；
- 无 docker、kubectl 命令。

**判断**：该环境是 Agent 已有访问权限的平台沙箱，不是 Ds Bit 生产运行环境。

### 3.3 文档中登记的相邻项目生产主机/服务（非 Ds Bit）

| 来源 | 记录内容 | 与 Ds Bit 的关系 |
|---|---|---|
| `E:\workspace\xgwl\阿里云ECS部署方案.md` | 记录 ECS 公网地址 `8.152.97.191`、域名 `www.0668xgwl.com`、Docker/Next.js 9112 端口、宿主机共享 nginx 分流；文档含手动 SSH 部署命令示例 | 文档未提及 Ds Bit、PostgreSQL 或 Ds Bit 数据库；本次未尝试 SSH 登录 |
| `E:\workspace\IcPageGenWebSite\deploy\部署说明.md` | 记录 ECS 后端部署路径 `/www/wwwroot/icpdfparser`、容器 `icpg_nginx`/`icpg_php`/`icpg_mysql`、域名 `api.icpagegen.0668xgwl.com`/`admin.icpg.0668xgwl.com` 等 | 属于 IC PageGen/IcPdfParser 相关部署，文档未提及 Ds Bit；本次未连接 ECS |
| `E:\workspace\IcPdfParser\deploy\docker-compose.yml` | 定义 `icpdf-server`、`icpdf-redis`、`icpdf-fetch`、`icpdf-llm`、`icpdf-render`、`icpdf-preprocess`、`icpdf-audit`、`icpdf-beat` 等服务 | 属于 IcPdfParser 栈；未发现 Ds Bit/PostgreSQL 服务定义 |
| `E:\workspace\独立站\morrishk-site-r43-wt\docs\deployment\README.md` 与 `docs\database\README.md` | Morrishk 站点：nginx + PHP-FPM（宝塔）、MySQL 5.6.50 库 `morris`；生产存在（据既有文档），未连接；预发布 `UNVERIFIED`；无部署/回滚脚本 | Morrishk 自身站点，不是 Ds Bit PostgreSQL 生产环境 |
| `E:\workspace\.scratch\morrishk-dsbit-integration-handoff-01-review\10_project_baseline\MORRISHK_P0_01_REPOSITORY_AND_DEPLOYMENT_BASELINE.md` | 生产站点 `https://www.morrishk.net/` 于 2026-11-17 记录为 HTTP 200；生产代码目录、PHP/MySQL 运行时、环境变量注入方式、vhost/日志备份均 `UNVERIFIED`；部署/回滚脚本不存在 | 仅证明 Morrishk 站点生产存在，不能证明 Ds Bit 生产环境存在 |
| `E:\workspace\独立站\morrishk-site-r43-wt\deploy\nginx\morrishk.conf` | 记录 `server_name www.morrishk.net`、`root /var/www/morrishk/web`、`fastcgi_pass 127.0.0.1:9000` | 属 Morrishk PHP 站点配置；非 Ds Bit |

## 4. 部署目录、运行方式和配置注入机制

### 4.1 Ds Bit Admin / Business API

| 项目 | 已查事实 | 证据等级 |
|---|---|---|
| 运行方式 | `admin/run_local.py` 用 Uvicorn 绑定 `127.0.0.1`（默认 8090）；无生产入口配置 | `VERIFIED`（本地代码） |
| 数据库配置注入 | 仅通过环境变量 `DS_ADMIN_DATABASE_URL` 读取；`db.py` 强制要求回环主机（`127.0.0.1`/`localhost`/`::1`）与数据库名 `dsbit_admin_local`，拒绝 `service` 参数；未设置时使用内存存储 | `VERIFIED`（本地代码） |
| 配置模板 | `.env.example` 中 `DS_ADMIN_DATABASE_URL=` 为空；仅示例本地 `dsbit_admin_local`；`ICPDF_PRODUCT_READ_DATABASE_URL=` 仅示例本地 `icpdf_wp02_test`；注释明确“never put real credentials, production DB URLs” | `VERIFIED`（模板内容） |
| 生产入口 | 未发现生产 app 入口挂载 `create_business_read_app`/`create_wo04_local_app`；`DSBIT_V1_*` 环境变量仅由 `business_read/config.py` 及本地适配器/测试读取，`.env.example` 未列出 | `VERIFIED`（本地代码/文档） |
| 部署文件 | 未发现 Dockerfile、docker-compose、systemd service、Nginx/Gunicorn/PM2/K8s/Helm 配置或部署/启动脚本（仅 `run_local.py` 本地启动器） | `NOT_FOUND_IN_INSPECTED_SCOPE` |
| 实际 `.env` | `dsbit-admin-03-dev`、`dsbit-admin-wo03-s2-api01-04`、`icpdf-extractor`、Morrishk 相关检查目录均不存在 `.env` 文件（仅 `.env.example` 模板） | `VERIFIED`（仅路径存在性检查） |

### 4.2 Morrishk 侧配置注入

| 项目 | 已查事实 | 证据等级 |
|---|---|---|
| 数据源配置 | `config/api.php` 仅从服务端环境变量读取 `PRODUCT_DATA_PROVIDER`（默认 `mock`）、`MOCK_SCENARIO`（默认 `normal`）、`DSBIT_PRODUCT_READ_ENABLED`（默认 false）；不读取浏览器请求参数切换数据源 | `VERIFIED`（本地代码） |
| 真实 Provider 实现 | `ProductServiceFactory` 始终实例化 `DisabledDsBitProductProvider`（零 I/O，抛出禁用异常）；当 provider 非 `mock` 或 flag 为 true 时，服务标记 blocked 并 fail-closed，不回退 Mock；生产代码仅 `DsBitProductProvider` 接口与 `DisabledDsBitProductProvider` 两个文件，无 `DsBitProductApiClient`/`TokenProvider`/`ClientCredentialsTokenProvider` | `VERIFIED`（本地代码/测试断言） |
| 配置模板 | `.env.example` 仅包含 Morrishk MySQL `morris`、Cookie、SMTP、Cloudflare 变量名，不含真实 Ds Bit/OAuth 配置 | `VERIFIED`（模板内容） |
| 文档口径 | RUNBOOK 明确范围仅本地 Synthetic/Mock，`MORRISHK_DSBIT_*`、真实凭证、真实数据库配置不读取/不配置/不使用；`DSBIT_LIVE_INTEGRATION: NOT_AUTHORIZED` | `VERIFIED`（本地文档） |
| 生产实际注入 | 生产服务器未访问；生产侧环境变量注入方式/实际值无法确认 | `UNVERIFIED` / `UNCONFIRMED` |

## 5. 数据库类型及非敏感目标身份信息

| 核验项 | 结果 |
|---|---|
| Ds Bit 生产数据库是否存在 | `NOT_FOUND_IN_INSPECTED_SCOPE` |
| 数据库类型 | 代码与模板仅显示本地/测试 PostgreSQL 16 使用痕迹；无生产数据库类型证据 |
| 数据库名称（生产） | `UNCONFIRMED`；已见 `dsbit_admin_local`、`icpdf_wp02_test`、`dsbit_wo03_s1b1_test` 均为本地/隔离测试库，不能作为生产目标 |
| 实例标识 / 主机别名 / 端口 / schema | `UNCONFIRMED`；本机 PostgreSQL 16 仅监听 `127.0.0.1:5432`，为本地服务，不能据此认定生产目标 |
| 生产数据库 | `PRODUCTION_DB_TARGET_UNCONFIRMED` |

> 本地 PostgreSQL 16 服务与 MySQL 服务存在，只能证明本机运行了数据库软件；未连接、未读取任何库内数据，也不将其表述为生产环境。

## 6. 生产数据库连接配置标识

| 配置变量/标识 | 已查用途 | 能否作为生产数据库配置证据 |
|---|---|---|
| `DS_ADMIN_DATABASE_URL` | Ds Bit Admin 数据库连接环境变量；代码强制回环 + `dsbit_admin_local` | 否（本地隔离库限定） |
| `ICPDF_PRODUCT_READ_DATABASE_URL` | WP-02 product.read 本地专用测试库配置；模板注释和代码限定 `icpdf_wp02_test`、回环 | 否（本地测试限定） |
| `DSBIT_V1_READ_DATABASE_URL` | Business API v1 只读配置变量名；`WO03_S1_RUNBOOK.md` 要求角色 `dsbit_business_read`；仅本地适配器/测试引用，未挂生产入口 | 否（未见生产注入和部署证据） |
| `PRODUCT_DATA_PROVIDER` / `DSBIT_PRODUCT_READ_ENABLED` | Morrishk Yii2 服务端数据源/禁用开关；默认 `mock` / false | 否（生产实际值未确认；代码为 Mock/禁用基线） |
| `MORRISHK_DB_DSN` / `MORRISHK_DB_USERNAME` / `MORRISHK_DB_PASSWORD` | Morrishk 自身 MySQL `morris` 配置变量名（文档与模板仅列名） | 否（Morrishk MySQL，不是 Ds Bit PostgreSQL 生产库） |

**生产数据库连接入口发现结论：** 在本次检查范围内未发现可建立的“Ds Bit 生产服务 → 生产配置注入 → 数据库连接配置标识 → 目标数据库身份”链路；目标数据库身份标记 `PRODUCTION_DB_TARGET_UNCONFIRMED`。

## 7. Morrishk → Ds Bit 生产调用关系核验

| 核验项 | 发现 | 证据等级 |
|---|---|---|
| Morrishk 是否仍使用 Mock/Synthetic Provider | 集成工作树代码默认 `PRODUCT_DATA_PROVIDER=mock`；ProductServiceFactory 仅支持 Mock 闭环，生产代码 Provider 固定为 Disabled 实现并 fail-closed | `VERIFIED`（本地代码基线） |
| `DSBIT_PRODUCT_READ_ENABLED` 状态证据 | 代码默认 false；文档/测试以禁用为基线；生产实际运行环境变量未验证 | 代码基线 `VERIFIED`；生产实际 `UNCONFIRMED` |
| 生产 OAuth Client 配置登记 | 未发现真实 Ds Bit/Keycloak OAuth Client 注册配置、真实 `MORRISHK_DSBIT_*` 配置或凭据；文档明确该阶段不配置 | `NOT_FOUND_IN_INSPECTED_SCOPE`（已查材料） |
| 实际 Ds Bit Business API 调用部署记录 | 未发现 Ds Bit 生产服务入口或部署记录；未发现 Morrishk 生产调用 Ds Bit 的部署记录 | `NOT_FOUND_IN_INSPECTED_SCOPE` |
| 真实生产调用关系 | 已查代码基线和文档均无真实调用实现/证据；生产服务器未访问，无法排除外部署未入库版本 | `NOT_FOUND_IN_INSPECTED_SCOPE`（运行态 `UNCONFIRMED`） |

**结论：** 在已检查的代码基线与材料中，Morrishk 侧仅存在 Mock/Disabled 产品查询实现和 fail-closed 开关，没有真实 Ds Bit API Client、Token 实现或生产部署/调用记录；未发现 Morrishk 与 Ds Bit 的生产真实调用关系。

## 8. 已确认事实、部分确认事实及未知事项

### 8.1 已确认事实（VERIFIED）

1. 本地 Ds Bit 代码基线是本地开发/合成数据定位：`run_local.py` 仅绑定 `127.0.0.1:8090`；数据库边界仅允许回环 `dsbit_admin_local` 或内存存储。
2. Ds Bit 仓库未发现生产部署配置/脚本/生产 HTTP 入口挂载；Business API 本地适配器仅被测试/本地模块使用。
3. 本机无 Ds Bit 服务/进程/监听端口；仅有本地 PostgreSQL 16、MySQL 和 IcPdfParser 计划任务。
4. `~/.ssh/config` 仅有 `github.com`；无生产 SSH 别名，无 kubeconfig，无 docker/kubectl/nginx/pm2 本地命令，无 DsBit/生产数据库相关环境变量名称。
5. 现有云主机环境是平台沙箱，无 Ds Bit 项目部署、服务或端口。
6. 已查 Morrishk 集成代码为 Mock 默认 + Disabled Provider fail-closed；无真实 HTTP/Token Provider 实现；配置模板/文档明确真实 Ds Bit/Keycloak/数据库/联调未授权。
7. 已查目标仓库均无实际 `.env` 文件，仅有 `.env.example`。

### 8.2 部分确认事实（PARTIALLY_VERIFIED）

1. Morrishk 站点生产存在记录：基线文档记录 `https://www.morrishk.net/` 于 2026-11-17 返回 HTTP 200，部署形态为宝塔 + nginx + PHP-FPM；但本轮未联网复核，生产代码目录/运行时/环境注入/部署对应关系均 `UNVERIFIED`。该事实只能证明 Morrishk 站点，不是 Ds Bit 生产环境。
2. 文档中存在相邻项目生产主机/部署材料（xgwl 的 ECS `8.152.97.191`、IC PageGen 的 ECS `/www/wwwroot/icpdfparser`、IcPdfParser 的 Docker Compose 服务栈）；这些材料未提及 Ds Bit，本轮未访问服务器，不能据此推断 Ds Bit 生产存在。

### 8.3 未知/未发现事项

| 编号 | 项目 | 状态 | 原因 |
|---|---|---|---|
| U-01 | Ds Bit 生产部署位置、运行主机、生产入口 | `NOT_FOUND_IN_INSPECTED_SCOPE` | 本地及现有环境均无 Ds Bit 部署；文档无记录 |
| U-02 | Ds Bit 生产数据库类型、名称、实例/主机别名、端口、schema | `PRODUCTION_DB_TARGET_UNCONFIRMED` | 无生产连接配置/注入证据；本地库不能替代 |
| U-03 | 生产配置注入机制与实际环境变量值 | `UNCONFIRMED` | 不能读取秘密值；无生产主机访问权限；代码仅见本地/模板 |
| U-04 | Ds Bit 生产 OAuth/Keycloak Client 配置 | `NOT_FOUND_IN_INSPECTED_SCOPE` | 未发现真实 Client 注册/配置登记 |
| U-05 | Morrishk 生产服务器实际运行代码及调用 Ds Bit 的真实状态 | `UNCONFIRMED` | 未登录生产服务器，无生产代码/配置证据；当前代码基线为 Mock/Disabled |
| U-06 | 是否存在未纳入本工作区的生产部署或外部运维平台记录 | `UNCONFIRMED` | 本次仅检查已有本地/云主机访问范围和现有文档，不进行新的远程访问 |

## 9. 证据来源和证据等级

完整逐项证据见同目录 `WO_PRODUCTION_ENVIRONMENT_EVIDENCE.md`。主要来源：

- Ds Bit 仓库/配置：`dsbit-admin-wo03-s2-api01-04`（`.env.example`、`admin/README.md`、`admin/run_local.py`、`admin/src/dsbit_admin/db.py`、`admin/docs/WO03_S1_RUNBOOK.md`、`docs/WP02_PRODUCT_READ_LOCAL_IMPLEMENTATION.md`、`docs/WP03_PRODUCT_READ_LOCAL_E2E.md`、`docs/WP04_PRODUCT_READ_FUNCTIONAL_INTEGRATION.md`）；`dsbit-admin-03-dev`（`.env.example`、`admin/run_local.py`）；`icpdf-extractor`（`.env.example`、`docs/`）。
- 集成交接/前序核验：`morrishk-dsbit-integration-handoff-01-review` 的 P0-01 部署基线；`wo-morrishk-dsbit-wo03-wo04-real-data-readiness-01` 阶段 A 报告；`wo-morrishk-dsbit-wo03-db-schema-migration-readonly-01` 报告；`wo-dsb-morrishk-local-startup-guide-01-delivery` 本地环境盘点。
- Morrishk 侧：`morrishk-site-wo-product-query-rev1`（`config/api.php`、`service/products/ProductServiceFactory.php`、`service/dsbit/*`、`.env.example`、`docs/implementation/.../RUNBOOK.md`、`OWNER_AUTHORIZATION_AND_REVIEW.md`、`ACCEPTANCE_REPORT.md`）；`morrishk-site-r43-wt`（`docs/deployment/README.md`、`docs/database/README.md`、`deploy/nginx/morrishk.conf`、`docker-compose.yml`、`.env.example`）。
- 相邻项目部署文档：`xgwl/阿里云ECS部署方案.md`、`xgwl/deploy/nginx-0668xgwl.conf`；`IcPageGenWebSite/deploy/部署说明.md`；`IcPdfParser/deploy/docker-compose.yml`。
- 本机只读运行现状：Windows 服务/进程/监听端口/计划任务/SSH config Host 别名/env 变量名（未读取值）；已有 Linux 云主机沙箱环境只读检查结果。

## 10. 对真实数据接入的影响

- 阶段 A 报告中的 **B-01 尚未解除**：未找到 Ds Bit 真实生产运行环境、生产数据库连接入口或生产调用关系，因此无法进入生产数据库只读结构核验或真实 API 联调。
- 本报告结论 `NOT_FOUND_IN_INSPECTED_SCOPE` 仅说明本次检查范围内未发现，不能表述为整个组织不存在 Ds Bit 生产环境；但当前可用证据不足以建立任何生产目标身份。
- 本地/隔离测试库（`dsbit_admin_local`、`dsbit_wo03_s1b1_test`、`icpdf_wp02_test`）仍不能作为真实生产目标使用。
- 未修改任何代码、配置或环境；未读取秘密值；未连接生产数据库；未执行部署或真实联调。

## 11. 建议的最小下一步工作

1. 如果 Owner 知道实际 Ds Bit 生产主机/运维平台/服务注册位置：提供非敏感主标识（主机别名或服务名称、部署目录、非敏感配置名）；由 Owner 对**下一阶段远程只读检查**单独授权后，再核对其上的 Ds Bit 进程、服务配置注入和数据库目标标识。
2. 如果生产环境不存在或未部署：将本报告作为事实基线，由 Owner 决定是否另行立项设计并部署 Ds Bit 生产/预生产环境；部署、数据库创建/迁移、OAuth/Keycloak、真实 API 联调均需另行授权，本工单不自动进入实施阶段。
3. 在获得生产服务→配置注入→数据库连接标识→目标库身份的完整可追溯链路前，不启动生产数据库只读核验、迁移、PBK 回填或 Morrishk 真实 Provider 启用。

## 12. 边界遵守声明

- 未连接任何数据库，未执行 SQL；
- 未读取或输出密码、Token、私钥、证书私密部分、完整连接串或完整环境变量值；未读取实际 `.env` 文件；
- 未尝试使用猜测账号/地址登录，未新增 SSH Key/账号/凭据，未进行新的 SSH 或远程登录；仅使用已有本地 Windows 与已授权 Linux 云主机环境只读信息；
- 未修改服务器、防火墙、DNS、反向代理、服务配置、业务源码、配置或部署脚本；
- 未重启/停止/启动生产服务；未访问或下载真实 PDF、Artifact、客户文件或业务数据；
- 未创建预生产环境或新数据库；未 Push、Merge、Deploy；
- 未访问生产数据库，未执行真实 API 联调。

## 13. 最终结论

**`NOT_FOUND_IN_INSPECTED_SCOPE`**

在本次实际检查的本地文件、已有主机的只读运行环境、现有部署/服务登记材料、配置模板及相关运行文档范围内，未发现 Ds Bit 生产部署、生产运行主机/服务入口、生产数据库连接配置或 Morrishk → Ds Bit 真实生产调用关系。生产数据库目标身份为 **`PRODUCTION_DB_TARGET_UNCONFIRMED`**。该结论不对外推为整个组织或未检查服务器不存在 Ds Bit 生产环境；如需继续，须由 Owner 提供可核验的生产入口信息并另行授权相应只读检查或部署阶段。
