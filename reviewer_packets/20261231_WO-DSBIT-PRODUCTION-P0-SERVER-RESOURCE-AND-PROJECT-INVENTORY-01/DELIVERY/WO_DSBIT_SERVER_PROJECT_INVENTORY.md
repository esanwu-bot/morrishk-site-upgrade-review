# Ds Bit 服务器项目与实例清单

| 字段 | 内容 |
|---|---|
| 工单 | `WO-DSBIT-PRODUCTION-P0-SERVER-RESOURCE-AND-PROJECT-INVENTORY-01` v1.0 |
| 检查时间 | 2026-12-31 15:27–15:42（Asia/Shanghai）；服务器 UTC 07:27–07:42 |
| 检查对象 | `ubuntu-s-8vcpu-16gb-480gb-intel-nyc3-01` (`159.89.190.225`) |
| 数据来源 | 服务器只读命令：目录/`du`、`docker ps/inspect/stats/system df`、`ss`、`systemctl`、`crontab`、Nginx 配置文本、证书元数据、日志时间戳 |
| 边界 | 未连接数据库、未执行 SQL；未读取 `.env`、密码、Token、私钥、完整连接串；无任何变更 |

## 1. 项目分类与汇总

| 项目/目录 | 部署路径 | 类型 | 当前状态 | 分类 | 建议 | 主要依据 |
|---|---|---|---|---|---|---|
| 天启芯 tqx_2026 | `/www/wwwroot/tqx_2026` | 多服务站点/API/数据库/Queue | Running | ACTIVE | KEEP | 88G；6 个运行容器；多个域名日志持续更新 |
| IcPdfParser | `/www/wwwroot/icpdfparser` + `/opt/icpdf-extractor` | FastAPI 工作台 + Celery Worker + Redis + SQLite/文件数据 | Stopped | POTENTIALLY_IDLE | REVIEW_WITH_OWNER（数据 `DO_NOT_TOUCH`） | 7 个 compose 容器均 `Exited (0)` 7 周；80G 数据；历史备份 1.1G |
| Ds Bit G0 Workbench | `/opt/icpdf-extractor/deploy/dsb` + `/www/wwwroot/dsb.0668xgwl.com` | FastAPI 解析工作台（冻结态） | Running | ACTIVE | KEEP / `DO_NOT_TOUCH` | `dsb-workbench` Up 6 weeks (healthy)；`ICEX_WORKBENCH_ALLOW_PARSE=0`；控制文件 `0` |
| Morrishk 主站 | `/www/wwwroot/morrishk.net` | PHP/Yii 站点 | Running（宿主机 Nginx/PHP） | ACTIVE | KEEP / `DO_NOT_TOUCH` | 访问日志 59M 且持续更新；主机 MySQL `morris` 目录 41G |
| 粤西企业网 yxFactories | `/www/wwwroot/yxFactories` | 目录站前端 + 后端挂载 | Running（`yx-frontend`） | ACTIVE | KEEP | 533M；容器运行；`www.0668sources.cn` 日志持续更新 |
| xgwlWebsite | `/www/wwwroot/xgwlWebsite` | 企业站 + 后台 + PHP/MySQL/Nginx | Running | ACTIVE | KEEP | 717M；4 个运行容器；`www.0668xgwl.com` / `admin.0668xgwl.com` 日志活跃 |
| fashionClothes（maison） | `/www/wwwroot/fashionClothes` | CRMEB/PHP 商城 + Next 前端 | Running | ACTIVE | KEEP | 1.3G；`maison-frontend`、`maison-php` 运行；站点日志有更新 |
| Echo5（壶天 SEO/GEO Agent） | `/www/wwwroot/echo5` | 演示站点/Agent | Stopped | TEST_OR_SANDBOX / POTENTIALLY_IDLE | REVIEW_WITH_OWNER | 4 个容器均 `Exited`（2 个月）；站点日志自 2026-11-14 为 0 字节 |
| emo 静态站点 | `/www/wwwroot/emo` | 静态站 | Static（Nginx 可提供） | HISTORICAL | ARCHIVE_CANDIDATE / REVIEW_WITH_OWNER | 3.0M；证书 2026-11-27 过期；日志 0 字节；页面标题为 Morris Electronic |
| icpdfparse | `/www/wwwroot/icpdfparse` | 空数据残留目录 | Unknown/N/A | HISTORICAL | CLEANUP_CANDIDATE（仅 12K，待确认） | 仅 `data/parsed` 空目录；无进程/容器/日志 |
| dsh 站点 | `/www/wwwroot/dsh.0668xgwl.com` + `/usr/local/bin/dsh` | Node 进程 + Nginx 反代 | Running | ACTIVE | KEEP | `dsh` Node 监听 `127.0.0.1:3082`；日志少量更新 |
| 域名占位/ACME 根目录 | `/www/wwwroot/admin.0668xgwl.com`、`admin.tikchip.cn`、`default`、`echo5.0668xgwl.com`、`icpg.0668xgwl.com`、`maison.0668xgwl.com`、`tikchip.cn`、`www.0668sources.cn`、`www.0668xgwl.com` | Nginx 静态占位/证书根 | Static | ACTIVE/占位 | KEEP | 4K–36K 每个；被现有 Nginx vhost 引用 |
| 独立空数据卷 | `/mnt/volume_nyc3_05` | 100G ext4 数据卷 | Mounted（空） | RESOURCE_CANDIDATE | KEEP / 可评估复用 | 100G 总量，2.1M 已用，95G 可用；不是清理候选 |

## 2. `/www/wwwroot` 项目逐项记录

### 2.1 天启芯 `tqx_2026`（88G）

| 字段 | 记录 |
|---|---|
| 部署路径 | `/www/wwwroot/tqx_2026` |
| 类型 | Next.js 前端 + 管理后台 + ThinkPHP 后端 + MySQL + Redis + Queue |
| 运行状态 | Running |
| Compose 文件 | `/www/wwwroot/tqx_2026/deploy/docker-compose.yml` + `docker-compose.override.yml` |
| Docker 容器 | `tqx-frontend`（Up 2 months healthy）、`tqx-admin`（Up 2 months healthy）、`tqx-php`（Up 2 months healthy）、`tqx-queue`（Up 2 months）、`tqx-mysql`（Up 2 months healthy）、`tqx-redis`（Up 2 months healthy） |
| 运行端口 | 3016、3001、9000、3307（回环）、6379（容器内） |
| 镜像占用（`docker system df` 单独列示） | `deploy-frontend:latest` 5.87GB；`deploy-admin:latest` 171MB；`deploy-php:latest` 1.29GB；`deploy-queue:latest` 1.13GB；`mysql:8.0` 799MB（共享）；`redis:7-alpine` 39.1MB（共享） |
| 磁盘占用 | 88G；`tianqixin-frontend` 87G（`.next` 66G、`public` 19G、`node_modules` 1.8G）；`tianqixin-admin` 1.4G；`backend` 227M；其余合计约 15M |
| 内存占用（采样） | `tqx-frontend` 451.3MiB；`tqx-php` 451MiB；`tqx-mysql` 711.9MiB；`tqx-admin` 74.37MiB；`tqx-queue` 47.41MiB；`tqx-redis` 4.586MiB |
| CPU 使用（采样） | `tqx-mysql` 7.89%；`tqx-redis` 0.98%；其余约 0–0.02% |
| 数据依赖 | Volume `deploy_mysql_data` 5.289GB；`deploy_redis_data` 58.85MB；`deploy_php_runtime` 816.7MB；`deploy_php_uploads` 9.082MB；上传目录 `/www/wwwroot/tqx_2026/backend/ElectronicPart/public/uploads`；前端 `/public/pdf`、`/public/pdf_new` 等 bind mount |
| 最近活动证据 | `tikchip.cn.log` 1.2M、`admin.0668xgwl.com.log` 9.1M、`www.0668xgwl.com.log` 39K，均在 2026-12-31 07:26–07:36 UTC 更新；`admin.tikchip.cn.log` 04:17 UTC 更新 |
| 清理风险 | 高（生产站点、数据库 Volume、多个服务共享 PHP 挂载；不可按普通目录清理） |
| 备注 | `public/pdf_new_ymTHD.tar.gz` 5.3G 是目录内可进一步核查的归档文件；`.next` 66G 包含当前运行容器挂载的 standalone/static，不能直接视为缓存删除 |

### 2.2 IcPdfParser（80G）

| 字段 | 记录 |
|---|---|
| 部署路径 | `/www/wwwroot/icpdfparser`；服务器端历史记录与本地 `E:\workspace\IcPdfParser` 对应 |
| 类型 | FastAPI 工作台 + Celery fetch/llm/render/preprocess/audit worker + Redis + SQLite/文件系统产物 |
| 运行状态 | Stopped（compose 7 个容器全部 `Exited (0)`，约 7 周前停止） |
| Compose 文件 | `/www/wwwroot/icpdfparser/deploy/docker-compose.yml` |
| Docker 容器 | `icpdf-server`、`icpdf-fetch`、`icpdf-llm`、`icpdf-render`、`icpdf-preprocess`、`icpdf-audit`、`icpdf-redis`（全部 Exited）；历史一次性容器 `icpdf-survey` `Exited (137)`、`single_lm317`、`single_pair`、`trace_adc08_v2`、`trace_adc08`（Exited） |
| 端口 | compose 配置 `127.0.0.1:8300:8000`，当前未监听 |
| 镜像占用 | `icpdf/app:latest` 723MB（共享 533MB）；`<none>` 镜像约 700–705MB 多个；`icpdf/test:latest` 711MB；`icpdf/app:pre-v8` 691MB；`icpdf-survey` 镜像 699MB |
| 磁盘占用 | 80G：`data` 80G；`uploads` 146M；`icpdf-appdata.tar.gz` 100M；`deploy` 52M；`docs` 36M；`qc` 26M；`dist` 18M |
| `data` 细分 | `pdfs` 24G、`qc` 23G、`exports` 23G、`txt` 1.8G、`batch100_20261104` 1.3G、`import` 1001M、`delivery-batch100-eval-V2` 765M、`delivery-batch100-eval` 765M、`_superseded` 763M、其他若干目录 |
| 数据依赖 | bind mount `data`、`uploads`；Volume `icpdf_redis-data` 1.299MB；SQLite 文件 `/www/wwwroot/icpdfparser/data/workbench.sqlite3`（最后修改 2026-11-07 07:35 UTC） |
| 最近活动证据 | 代码仓库 HEAD `5c3dbd082c319a92cb84daf4c12afb3b483ca15a`（2026-11-05）；容器停止约 7 周；`icpg.0668xgwl.com.log` 最后更新 2026-12-31 03:30 UTC（965 B，不能据此认定项目活跃）；`/www/icpdf-backup` 约 1.1G 为 2026-10-27～11-01 备份 |
| 清理风险 | 高：data 目录包含真实 PDF/解析产物/导出物（80G），且为历史交付与可追溯数据；不得按缓存/临时文件处理 |
| 备注 | 该目录是本地 IcPdfParser 的服务器历史部署，不是 Ds Bit 生产 Business API 运行环境 |

### 2.3 Ds Bit G0 Workbench（运行中的历史预备环境）

| 字段 | 记录 |
|---|---|
| 部署路径 | `/opt/icpdf-extractor/deploy/dsb`（1.9M 上层目录）；Nginx 站点根 `/www/wwwroot/dsb.0668xgwl.com`（32K 占位） |
| 类型 | Ds Bit G0 预备解析工作台（FastAPI，`python workbench/serve_parser.py`） |
| 运行状态 | Running，healthy；`Up 6 weeks (healthy)`，启动于 2026-11-13 00:38 UTC |
| 容器/镜像 | `dsb-workbench`；`dsb-workbench:g0`（234MB；image ID `bd7a17bb08b6`） |
| 端口 | `127.0.0.1:8000 -> 8000/tcp`；Nginx `dsb.0668xgwl.com` 反代到 `127.0.0.1:8000` |
| 资源占用（采样） | 44.8 MiB / 4 GiB；CPU 0.24%；容器 `restart=unless-stopped`，`read_only: true`，`mem_limit 4g`，`cpus: 4.0`，`pids_limit: 256` |
| 数据依赖 | bind mount `/opt/icpdf-extractor/deploy/dsb/runs` → `/app/workbench/runs`；`/opt/icpdf-extractor/deploy/dsb/uploads` → `/app/workbench/uploads`；`dsb_default` bridge 网络 |
| 冻结/安全证据 | `docker-compose.yml` 设置 `ICEX_WORKBENCH_ALLOW_PARSE: "0"`、`ICEX_CLASSIFY_ONLY: "0"`；容器实际环境变量 `ICEX_WORKBENCH_ALLOW_PARSE=0`、`ICEX_CLASSIFY_ONLY=0`；宿主机 `/opt/icpdf-extractor/deploy/dsb/runs/.control/ALLOW_PARSE` 内容为 `0` |
| 最近活动证据 | 健康检查日志持续 exit=0（07:25–07:27 UTC）；`/www/wwwlogs/dsb.0668xgwl.com.log` 最后更新 2026-12-31 03:19 UTC，大小 2.8K |
| 清理风险 | 高：虽为 G0 预备环境且非当前 Ds Bit 业务 API 生产部署，但仍在运行并持有 Ds Bit 相关历史材料与数据；不得停止/删除/重建 |
| 与 Ds Bit 生产目标关系 | **不是** P0 所述真实生产 Business API/Admin/PostgreSQL 环境；只是 G0 冻结预备工作台；不能将其当作真实生产数据能力或生产数据库入口 |

### 2.4 Morrishk 主站 `morrishk.net`

| 字段 | 记录 |
|---|---|
| 部署路径 | `/www/wwwroot/morrishk.net`（Nginx root `/www/wwwroot/morrishk.net/web`） |
| 类型 | Yii/PHP 站点（宿主机 PHP-FPM + Nginx，非 Docker 运行） |
| 运行状态 | Running（Nginx vhost 生效，日志持续写入） |
| Docker 容器 | 无（`/www/wwwroot/morrishk.net/docker-compose.yml` 仅为本地开发 compose，未发现对应运行容器） |
| 端口/域名 | `morrishk.net www.morrishk.net`，Nginx `1443/80` 等由宝塔配置，域名证书至 2027-03-10 |
| 磁盘占用 | 736M：`web` 151M、`vendor` 244M、`runtime` 107M、其余为框架/资源文件 |
| 数据依赖 | 主机 MySQL 5.7.44 运行中；数据目录 `/www/server/data/morris` 41G；站点配置绑定关系未读取 `.env`/配置秘密，标记为 `PARTIALLY_VERIFIED/UNKNOWN` |
| 最近活动证据 | `/www/wwwlogs/morrishk.net.log` 约 59–63M，2026-12-31 07:36 UTC 持续更新；Nginx 配置存在 |
| 清理风险 | 极高（活跃站点 + 可能使用 41G 主机 MySQL `morris`；数据库不可按目录清理） |

### 2.5 粤西企业网 `yxFactories`（533M）

| 字段 | 记录 |
|---|---|
| 部署路径 | `/www/wwwroot/yxFactories` |
| 类型 | Next.js 前端（`yx-frontend`）+ ThinkPHP 后端挂载到 `tqx-php` |
| 运行状态 | Running（`yx-frontend` Up 7 weeks healthy；`yx-frontend` 127.0.0.1:3017） |
| Compose 文件 | `/www/wwwroot/yxFactories/deploy/docker-compose.yml`；另有 `/www/wwwroot/yxFactories/deploy/tqx-php/docker-compose.override.yml` |
| 磁盘占用 | 533M：`backend` 501M；`deploy` 132K |
| 数据依赖 | `tqx-php` 将 `/www/wwwroot/yxFactories/backend/ElectronicPart` 挂到 `/var/www/yx-backend`；`yxFactories/deploy/backend.env` 挂到后端 `.env`；README 记录 MySQL 5.7 库 `yxFactories`，当前未见独立 `yxFactories` MySQL 容器，实际连接目标未读取配置，标记 `PARTIALLY_VERIFIED` |
| 最近活动证据 | `www.0668sources.cn.log` 410K，2026-12-31 07:32 UTC 更新 |
| 清理风险 | 高（活跃站点、后端与 tqx 共享 PHP/数据库资源） |

### 2.6 `xgwlWebsite`（717M）

| 字段 | 记录 |
|---|---|
| 部署路径 | `/www/wwwroot/xgwlWebsite` |
| 类型 | Next.js 前端 + 管理后台 + PHP 后端 + MySQL + Nginx |
| 运行状态 | Running：`xgwl_frontend`、`xgwl_nginx`、`xgwl_php`、`xgwl_mysql` 均 Up 7 weeks |
| 端口/域名 | `xgwl_nginx` 127.0.0.1:8088/9106；`xgwl_mysql` 127.0.0.1:3308；Nginx 域名 `www.0668xgwl.com -> 8088`、`admin.0668xgwl.com -> 9106` |
| 磁盘占用 | 717M：`frontend` 490M、`admin` 186M、`backend` 13M |
| 数据依赖 | Volume `xgwl_mysql_data` 319.3MB；`xgwl_nginx_logs` 22B；`frontend/.next/standalone` 与 `.next/static` bind mount |
| 最近活动证据 | `www.0668xgwl.com.log` 39K（07:26 UTC）、`admin.0668xgwl.com.log` 9.1M（07:36 UTC） |
| 清理风险 | 高（活跃站点 + MySQL volume） |

### 2.7 `fashionClothes` / maison（1.3G）

| 字段 | 记录 |
|---|---|
| 部署路径 | `/www/wwwroot/fashionClothes` |
| 类型 | CRMEB/PHP 商城 + Next.js 前端 |
| 运行状态 | Running：`maison-frontend` Up 7 weeks healthy；`maison-php` Up 7 weeks healthy |
| Compose 文件 | `/www/wwwroot/fashionClothes/deploy/docker-compose.yml` |
| 端口/域名 | `maison-frontend` 127.0.0.1:3018；`maison-php` 127.0.0.1:8002；Nginx `maison.0668xgwl.com` 反代；`maison-php` 挂载 `vendor/CRMEB-master/crmeb`、`deploy/backend.env` |
| 磁盘占用 | 1.3G：`vendor` 1.1G、`apps` 1.7M、`deploy` 116K |
| 数据依赖 | 可见 `deploy/backend.env` 挂载但未读取秘密；未发现单独 `maison` MySQL 容器，实际数据库依赖 `UNKNOWN/PARTIALLY_VERIFIED` |
| 最近活动证据 | `maison.0668xgwl.com.log` 3.1K，2026-12-31 06:00 UTC 更新 |
| 清理风险 | 高（运行中前端/PHP 与挂载环境） |

### 2.8 Echo5（64M）

| 字段 | 记录 |
|---|---|
| 部署路径 | `/www/wwwroot/echo5`（子项目 `hutian-seo-geo-agent`、`siteBase`） |
| 类型 | 壶天 SEO/GEO Agent 展示/演示栈 + WordPress/MySQL 演示容器 |
| 运行状态 | Stopped：`echo5-web`、`echo5-agent-bridge`、`echo5-demo-wp`、`echo5-demo-mysql` 均 Exited（2 个月前）；无 `echo5` 监听端口 |
| Compose 文件 | `/www/wwwroot/echo5/hutian-seo-geo-agent/deploy/docker-compose.yml` |
| 域名 | `echo5.0668xgwl.com` Nginx 反代 `127.0.0.1:13000`；当前无 13000 监听；站点日志 0 字节且停留在 2026-11-14 |
| 磁盘占用 | 目录 64M（`siteBase` 42M、`hutian-seo-geo-agent` 2.9M 等） |
| 镜像/Volume | 镜像 `echo5/web:latest` 251MB、`echo5/agent-bridge:latest` 958MB、`wordpress:php8.2-apache` 784MB（可共享）；Volume `echo5_demo_wp_data` 110.1MB、`echo5_demo_mysql_data` 232.5MB；另有 `wordpress:cli-php8.2` 200MB 镜像 |
| 最近活动证据 | 容器 Exited 2 months；站点日志 0 字节；项目 git index 最后修改 2026-10-14 |
| 清理风险 | 中（停止的演示栈与演示数据；不能确认是否仍需演示/归档） |
| 分类建议 | `TEST_OR_SANDBOX` / `POTENTIALLY_IDLE`；`REVIEW_WITH_OWNER` |

### 2.9 emo 静态站点（3.0M）

| 字段 | 记录 |
|---|---|
| 部署路径 | `/www/wwwroot/emo`；Nginx `emo.zokoko.cn` root |
| 类型 | 静态 HTML 站点 |
| 运行状态 | 静态文件可被 Nginx 提供；无 Docker/后端进程 |
| 磁盘占用 | 3.0M |
| 最近活动证据 | `emo.zokoko.cn.log` 0 字节（2026-12-31 00:05 UTC 仅空文件时间）；证书已于 2026-11-27 过期；页面标题为 `Morris Electronic - 全球电子元器件现货交易平台` |
| 清理风险 | 低（静态文件；但域名/证书/历史页面可能仍有品牌或归档价值） |
| 分类建议 | `HISTORICAL`；`ARCHIVE_CANDIDATE`/`REVIEW_WITH_OWNER` |

### 2.10 其他目录

| 目录 | 大小 | 说明 | 分类/建议 |
|---|---:|---|---|
| `/www/wwwroot/icpdfparse` | 12K | 仅空 `data/parsed` 目录；无进程/容器/日志 | HISTORICAL；CLEANUP_CANDIDATE（待 Owner 确认） |
| `/www/wwwroot/dsh.0668xgwl.com` | 12K | 仅 `.well-known` 占位；实际服务为 `/usr/local/bin/dsh --profile superagent --no-open` 监听 127.0.0.1:3082 | ACTIVE；KEEP |
| `/www/wwwroot/admin.0668xgwl.com` | 32K | 占位/ACME 目录；Nginx 反代到 xgwl_nginx 9106 | ACTIVE/占位；KEEP |
| `/www/wwwroot/dsb.0668xgwl.com` | 32K | 占位/ACME 目录；Nginx 反代到 dsb-workbench 8000 | ACTIVE/占位；KEEP |
| `/www/wwwroot/icpg.0668xgwl.com` | 32K | 占位/ACME 目录；Nginx 反代到 8300（当前无监听） | 占位；KEEP |
| `/www/wwwroot/echo5.0668xgwl.com` | 32K | 占位/ACME 目录；Nginx 反代到 13000（当前无监听） | 占位；KEEP |
| `/www/wwwroot/maison.0668xgwl.com` | 32K | 占位/ACME 目录；Nginx 反代到 maison | 占位；KEEP |
| `/www/wwwroot/admin.tikchip.cn` | 4K | 占位/ACME 目录；Nginx 反代到 tqx-admin 3001 | 占位；KEEP |
| `/www/wwwroot/tikchip.cn` | 4K | 占位/ACME 目录；Nginx 反代到 tqx-frontend 3016 | 占位；KEEP |
| `/www/wwwroot/www.0668sources.cn` | 36K | 占位/ACME 目录；Nginx 反代到 yx-frontend 3017 | 占位；KEEP |
| `/www/wwwroot/www.0668xgwl.com` | 32K | 占位/ACME 目录；Nginx 反代到 xgwl_nginx 8088 | 占位；KEEP |
| `/www/wwwroot/default` | 4K | Nginx 默认站点根 `/www/server/nginx/html` 之外空目录 | 占位；KEEP |

## 3. Docker 容器与镜像清单

### 3.1 运行中容器（14 个）

| 容器 | Compose 项目 / 工作目录 | 镜像 | 端口 | 状态 | 采样内存 | 采样 CPU |
|---|---|---|---|---|---:|---:|
| `dsb-workbench` | dsb / `/opt/icpdf-extractor/deploy/dsb` | `dsb-workbench:g0` | 127.0.0.1:8000 | Up 6 weeks (healthy) | 44.8 MiB | 0.24% |
| `tqx-frontend` | deploy / `/www/wwwroot/tqx_2026/deploy` | `deploy-frontend:latest` | 127.0.0.1:3016 | Up 2 months (healthy) | 451.3 MiB | 0.00% |
| `tqx-admin` | deploy / `/www/wwwroot/tqx_2026/deploy` | `deploy-admin:latest` | 127.0.0.1:3001 | Up 2 months (healthy) | 74.37 MiB | 0.00% |
| `tqx-php` | deploy / `/www/wwwroot/tqx_2026/deploy` | `deploy-php:latest` | 127.0.0.1:9000 | Up 2 months (healthy) | 451 MiB | 0.02% |
| `tqx-queue` | deploy / `/www/wwwroot/tqx_2026/deploy` | `deploy-queue:latest` | 9001（容器内） | Up 2 months | 47.41 MiB | 0.02% |
| `tqx-mysql` | deploy / `/www/wwwroot/tqx_2026/deploy` | `mysql:8.0` | 127.0.0.1:3307 | Up 2 months (healthy) | 711.9 MiB | 7.89% |
| `tqx-redis` | deploy / `/www/wwwroot/tqx_2026/deploy` | `redis:7-alpine` | 6379（容器内） | Up 2 months (healthy) | 4.586 MiB | 0.98% |
| `maison-frontend` | maison / `/www/wwwroot/fashionClothes/deploy` | `maison-frontend:latest` | 127.0.0.1:3018 | Up 7 weeks (healthy) | 167.9 MiB | 0.00% |
| `maison-php` | maison / `/www/wwwroot/fashionClothes/deploy` | `maison-php:latest` | 127.0.0.1:8002 | Up 7 weeks (healthy) | 65.93 MiB | 0.02% |
| `xgwl_frontend` | xgwl / `/www/wwwroot/xgwlWebsite/deploy` | `node:20-alpine` | 3000（容器内） | Up 7 weeks | 121.6 MiB | 0.00% |
| `xgwl_nginx` | xgwl / `/www/wwwroot/xgwlWebsite/deploy` | `nginx:1.27-alpine` | 127.0.0.1:8088, 127.0.0.1:9106 | Up 7 weeks | 112.8 MiB | 0.00% |
| `xgwl_php` | xgwl / `/www/wwwroot/xgwlWebsite/deploy` | `xgwl-php-fpm:8.1` | 9000（容器内） | Up 7 weeks | 19.07 MiB | 0.00% |
| `xgwl_mysql` | xgwl / `/www/wwwroot/xgwlWebsite/deploy` | `mysql:8.0` | 127.0.0.1:3308 | Up 7 weeks (healthy) | 428.3 MiB | 0.96% |
| `yx-frontend` | yx / `/www/wwwroot/yxFactories/deploy` | `yx-frontend:latest` | 127.0.0.1:3017 | Up 7 weeks (healthy) | 98.96 MiB | 0.00% |

### 3.2 已停止容器（16 个）

| 容器 | Compose 项目/关联 | 镜像 | 状态 | 可写层大小 | 备注 |
|---|---|---|---|---:|---|
| `icpdf-server` | icpdf / `/www/wwwroot/icpdfparser/deploy` | `icpdf/app:latest` | Exited (0) 7 weeks | 2.04MB | 主工作台 |
| `icpdf-fetch` | 同上 | `<none>:d0f205ad03f1` | Exited (0) 7 weeks | 1.31MB | Worker |
| `icpdf-llm` | 同上 | 同上 | Exited (0) 7 weeks | 1.91MB | Worker |
| `icpdf-render` | 同上 | `<none>:550a7dae7145` | Exited (0) 7 weeks | 2.81MB | Worker |
| `icpdf-preprocess` | 同上 | `<none>:d0f205ad03f1` | Exited (0) 7 weeks | 1.31MB | Worker |
| `icpdf-audit` | 同上 | `<none>:d0f205ad03f1` | Exited (0) 7 weeks | 1.31MB | Worker |
| `icpdf-redis` | 同上 | `redis:7-alpine` | Exited (0) 7 weeks | 0B | Volume `icpdf_redis-data` |
| `icpdf-survey` | icpdf（历史一次性） | `<none>:4d2e9c89c8e8` | Exited (137) 8 weeks | 564kB | 挂载 `/www/wwwroot/icpdfparser` |
| `single_lm317` | icpdf（历史一次性） | `<none>:b85eff869971` | Exited (0) 8 weeks | 352kB | 灰度/测试 |
| `single_pair` | 同上 | 同上 | Exited (0) 8 weeks | 352kB | 灰度/测试 |
| `trace_adc08` | 同上 | 同上 | Exited (0) 8 weeks | 352kB | 灰度/测试 |
| `trace_adc08_v2` | 同上 | 同上 | Exited (0) 8 weeks | 352kB | 灰度/测试 |
| `echo5-web` | echo5 / `/www/wwwroot/echo5/hutian-seo-geo-agent/deploy` | `echo5/web:latest` | Exited (0) 2 months | 0B | 演示栈 |
| `echo5-agent-bridge` | 同上 | `echo5/agent-bridge:latest` | Exited (137) 2 months | 151kB | 演示栈 |
| `echo5-demo-wp` | 同上 | `wordpress:php8.2-apache` | Exited (0) 2 months | 0B | Volume `echo5_demo_wp_data` |
| `echo5-demo-mysql` | 同上 | `mysql:8.0` | Exited (0) 2 months | 0B | Volume `echo5_demo_mysql_data` |

### 3.3 Docker 镜像

| 镜像 | 大小（单镜像显示） | 关联容器/状态 | 备注 |
|---|---:|---|---|
| `dsb-workbench:g0` | 234MB | `dsb-workbench`（运行） | Ds Bit G0 冻结预备环境 |
| `icpdf/app:latest` | 723MB（共享 533MB） | icpdf 7 个 compose 容器（均停止） | IcPdfParser 历史运行镜像 |
| `<none>` | 705MB / 705MB / 700MB | icpdf 停止容器；历史一次性容器 | 多个旧构建/悬空镜像 |
| `icpdf/test:latest` | 711MB | 无容器 | 测试镜像 |
| `icpdf/app:pre-v8` | 691MB | 无容器 | 旧版本镜像 |
| `deploy-frontend:latest` | 5.87GB | `tqx-frontend`（运行） | tqx 前端 |
| `deploy-admin:latest` | 171MB | `tqx-admin`（运行） | tqx 后台 |
| `deploy-php:latest` | 1.29GB | `tqx-php`（运行） | tqx PHP |
| `deploy-queue:latest` | 1.13GB | `tqx-queue`（运行） | tqx 队列 |
| `maison-frontend:latest` | 243MB | `maison-frontend`（运行） | maison 前端 |
| `maison-php:latest` | 992MB | `maison-php`（运行） | maison PHP |
| `yx-frontend:latest` | 210MB | `yx-frontend`（运行） | yx 前端 |
| `xgwl-php-fpm:8.1` | 85.5MB | `xgwl_php`（运行） | xgwl PHP |
| `node:20-alpine` | 136MB | `xgwl_frontend`（运行） | xgwl 前端 |
| `nginx:1.27-alpine` | 48.2MB | `xgwl_nginx`（运行） | xgwl Nginx |
| `mysql:8.0` | 799MB | tqx-mysql、xgwl_mysql（运行）；echo5-demo-mysql（停止） | 多项目共用镜像 |
| `redis:7-alpine` | 39.1MB | tqx-redis（运行）；icpdf-redis（停止） | 共享镜像 |
| `certbot/certbot:latest` | 171MB | 无容器 | 证书工具镜像 |
| `echo5/web:latest` | 251MB | `echo5-web`（停止） | Echo5 演示 |
| `echo5/agent-bridge:latest` | 958MB | `echo5-agent-bridge`（停止） | Echo5 演示 |
| `wordpress:php8.2-apache` | 784MB | `echo5-demo-wp`（停止） | Echo5 WordPress |
| `wordpress:cli-php8.2` | 200MB | 无容器 | Echo5 辅助镜像 |
| `node:16-bullseye` | 940MB | 无容器 | 旧 Node 镜像 |

`docker system df` 汇总的镜像可回收空间为 **3.007 GB（18%）**；注意镜像层共享，单镜像大小不可简单相加。

### 3.4 Docker Volume

| Volume | 挂载/关联 | 大小 | 引用状态 | 备注 |
|---|---|---:|---|---|
| `deploy_mysql_data` | `tqx-mysql` → `/var/lib/mysql` | 5.289GB | 1 | tqx 生产数据库 |
| `deploy_php_runtime` | `tqx-php`、`tqx-queue` → `/var/www/backend/runtime` | 816.7MB | 2 | tqx 运行时 |
| `deploy_redis_data` | `tqx-redis` → `/data` | 58.85MB | 1 | tqx Redis |
| `deploy_php_uploads` | 无当前容器引用 | 9.082MB | 0 | 可回收候选，但需确认 |
| `deploy_php_storage` | 无当前容器引用 | 0B | 0 | 空 |
| `xgwl_mysql_data` | `xgwl_mysql` → `/var/lib/mysql` | 319.3MB | 1 | xgwl MySQL |
| `xgwl_nginx_logs` | `xgwl_nginx` → `/var/log/nginx` | 22B | 1 | xgwl 日志 |
| `icpdf_redis-data` | `icpdf-redis` → `/data` | 1.299MB | 1 | icpdf 停止容器引用 |
| `echo5_demo_wp_data` | `echo5-demo-wp` → `/var/www/html` | 110.1MB | 1 | Echo5 演示数据 |
| `echo5_demo_mysql_data` | `echo5-demo-mysql` → `/var/lib/mysql` | 232.5MB | 1 | Echo5 演示数据库 |

## 4. 数据库实例

| 实例 | 类型/版本 | 运行状态 | 监听/端口 | 数据目录/Volume | 磁盘占用 | 备注 |
|---|---|---|---|---|---|---|
| 主机 MySQL | MySQL 5.7.44（`/www/server/mysql/bin/mysqld`，`--datadir=/www/server/data`） | Running（`mysqld.service active`） | `*:3306`（所有地址） | `/www/server/data`；子目录 `morris`、`semiconductor_db` 等 | 43G；`morris` 41G、`semiconductor_db` 7.2M | 未连接、未执行 SQL、未读取凭据；仅凭目录元数据记录库名 |
| `tqx-mysql` | Docker `mysql:8.0` | Running healthy | `127.0.0.1:3307` | Volume `deploy_mysql_data` | 5.289GB | tqx 生产数据库；未连接/未查询 |
| `xgwl_mysql` | Docker `mysql:8.0` | Running healthy | `127.0.0.1:3308` | Volume `xgwl_mysql_data` | 319.3MB | xgwl 数据库；未连接/未查询 |
| `echo5-demo-mysql` | Docker `mysql:8.0` | Exited (0) 2 months | 无 | Volume `echo5_demo_mysql_data` | 232.5MB | 演示库；未连接/未查询 |
| PostgreSQL | 无 | 未发现 | 未发现 5432/5433 监听 | 无 | 无 | `command -v psql/pg_lsclusters/postgres` 无结果；无 systemd 服务；无 Docker 镜像/容器 |

> 任何数据库均未被连接或执行 SQL；数据库内部表结构、用户权限、实际业务数据量未核验，标记 `UNKNOWN`。

## 5. Nginx 虚拟主机与域名

| 域名/配置 | 类型/上游 | 文档根/备注 | 最近日志（UTC） | 活跃判断 |
|---|---|---|---|---|
| `dsb.0668xgwl.com` | 反代 `127.0.0.1:8000` | `/www/wwwroot/dsb.0668xgwl.com`（占位）；证书至 2027-02-10 | 2026-12-31 03:19，2.8K | 有响应日志但量小；容器 healthy |
| `icpg.0668xgwl.com` | 反代 `127.0.0.1:8300` | `/www/wwwroot/icpg.0668xgwl.com`（占位）；证书至 2027-03-23 | 2026-12-31 03:30，965B | 后端 8300 未监听，容器停止 |
| `morrishk.net` / `www.morrishk.net` | PHP/静态 | root `/www/wwwroot/morrishk.net/web`；证书至 2027-03-10 | 2026-12-31 07:36，约 63MB | ACTIVE |
| `tikchip.cn` / `www.tikchip.cn` | 反代 `127.0.0.1:3016`（tqx-frontend） | `/www/wwwroot/tikchip.cn`（占位）；证书存在 | 2026-12-31 07:36，1.2M | ACTIVE |
| `admin.tikchip.cn` | 反代 `127.0.0.1:3001`（tqx-admin） | `/www/wwwroot/admin.tikchip.cn`（占位）；证书至 2027-03-10 | 2026-12-31 04:17，15K | ACTIVE（低频管理） |
| `www.0668sources.cn` / `0668sources.cn` | 反代 `127.0.0.1:3017`（yx-frontend） | `/www/wwwroot/www.0668sources.cn`（占位）；证书至 2027-03-08 | 2026-12-31 07:32，410K | ACTIVE |
| `www.0668xgwl.com` / `0668xgwl.com` | 反代 `127.0.0.1:8088`（xgwl_nginx） | `/www/wwwroot/www.0668xgwl.com`（占位）；证书至 2027-03-14 | 2026-12-31 07:26，39K | ACTIVE |
| `admin.0668xgwl.com` | 反代 `127.0.0.1:9106`（xgwl_nginx） | `/www/wwwroot/admin.0668xgwl.com`（占位）；证书至 2027-03-14 | 2026-12-31 07:36，9.1M | ACTIVE |
| `maison.0668xgwl.com` | 反代 `127.0.0.1:3018` / `8002` | `/www/wwwroot/maison.0668xgwl.com`（占位）；证书至 2027-03-12 | 2026-12-31 06:00，3.1K | ACTIVE（低频） |
| `dsh.0668xgwl.com` | 反代 `127.0.0.1:3082`（dsh Node） | `/www/wwwroot/dsh.0668xgwl.com`（占位）；证书至 2027-01-30 | 2026-12-31 03:44，188B | 有少量响应 |
| `echo5.0668xgwl.com` | 反代 `127.0.0.1:13000` | `/www/server/stop`；证书至 2027-01-12 | 2026-11-14，0B | 停止/无后端 |
| `emo.zokoko.cn` | 静态 `/www/wwwroot/emo` | 证书已于 2026-11-27 过期 | 日志 0B | 历史静态站 |
| 默认站点 | `/_` → `/www/server/nginx/html` | `0.default.conf` | — | 默认 |

补充：Nginx 运行中监听 `80/443`（IPv4/IPv6）、`888`（宝塔）和 `127.0.0.1/0.0.0.0` 其他管理端口；`ss -lntp` 未发现 5432/5433；`8300`、`13000` 无监听。`certbot certificates` 对 `dsb.0668xgwl.com` 报续期配置错误（`cert.pem` 不是 symlink），仅记录未修改。

## 6. 系统服务与计划任务

### 6.1 systemd 运行服务（非完整 OS 服务列表摘要）

`docker.service`、`containerd.service`、`nginx.service`、`mysqld.service`、`bt.service`、`ssh.service`、`cron.service`、`do-agent.service`、`droplet-agent.service`、`postfix@-.service`、`systemd-journald`、`rsyslog`、`unattended-upgrades`、`fwupd` 等；未发现自定义 PostgreSQL、PM2、Kubernetes 或 Ds Bit 专用 systemd 单元。`systemctl --user` 仅 `dbus.service`。

### 6.2 计划任务

根 crontab 中 13 个宝塔任务 + acme.sh 任务，另 `/etc/cron.d` 4 个文件。主要任务摘要：

| 调度（UTC） | 任务 | 作用/路径 |
|---|---|---|
| 每日 01:04 | `b3230d7f...` | `build-geo.sh && nginx -s reload`（yxFactories 地理数据/重载） |
| 每日 01:30 | `506b978b...` | `bash /www/wwwroot/tqx_2026/deploy/refresh-sitemap.sh` |
| 每日 01:30 | `1a23a4d1...` / `6bfe8ed5...` / `4532d177...` / `b21310da...` | 宝塔文件备份：tqx frontend dist、tqx admin、www.0668sources.cn、echo5.0668xgwl.com |
| 每日 01:36 | `aee149c9...` | 宝塔文件备份：maison.0668xgwl.com |
| 每周一 01:30 | `7572d9d3...` | `docker builder prune -a -f && docker image prune -f`（已有清理计划；本轮未执行） |
| 每日 02:00 | `d9cb9e3b...` | `curl ... https://tikchip.cn/api/v1/cron/refresh-spec-summary`（查询参数已脱敏） |
| 每日 02:30 | `b79d94d5...` | `/www/wwwroot/tqx_2026/deploy/mysql/backup.sh` |
| 每日 02:40 | `9cde7c04...` | `/www/wwwroot/yxFactories/deploy/mysql/backup.sh` |
| 每日 03:30 | `e6b678eb...` | `bash /www/wwwroot/tqx_2026/.trae/skills/i18n-pipeline/i18n-pipeline-cron.sh` |
| 每日 06:03 | `3ab48c27...` | `/www/server/panel/pyenv/bin/python3 -u /www/server/panel/class/acme_v2.py --renew_v2=1` |
| 每日 03:16/09:16/15:16/21:16 | root crontab 末行 | `"/root/.acme.sh"/acme.sh --cron --home "/root/.acme.sh" > /dev/null` |
| 每日 03:17（cron.d） | `certbot-dsb` | `certbot renew --quiet --deploy-hook "... nginx -s reload"` |
| 每小时 05 分（cron.d） | `nginx-wwwlogs-hourly-guard` | `/usr/sbin/logrotate /etc/logrotate.d/nginx-wwwlogs` |
| 每 10 分钟 / 每日 23:59（cron.d） | `sysstat` | `debian-sa1` 系统性能统计 |

> 上表调度以 `crontab -l` 与 `/etc/cron.d/*` 原文为准；宝塔脚本日志均存在且近期有执行记录；未修改任何计划任务。

### 6.3 备份现状摘要

- 宝塔面板自动备份位于 `/www/backup/panel/`，最近文件 `2026-12-31.zip`（约 16.4MB），按日滚动；整个 `/www/backup` 约 5.5G。
- `/www/icpdf-backup` 约 1.1G：`icpdf-code-2026-11-01-1050.tar.gz` 133MB、多个 `workbench-pre-*.sqlite3` 约 93MB/个（2026-10-27～10-28）；无 2026-11 之后的更新证据。
- tqx、yxFactories 有每日 MySQL 备份脚本（见计划任务）；`morris` 41G 主机 MySQL 未发现明确独立备份任务的直接证据（仅见宝塔面板通用备份，不能等同于数据库备份），需 Owner 后续确认。
- 没有发现 Ds Bit 独立 PostgreSQL 备份任务（因为当前无 PostgreSQL 实例）。

## 7. 依赖关系摘要

- `tqx_2026` ↔ `tqx-mysql`、`tqx-redis`、`deploy_*` Volumes；`tqx-php` 同时挂载 `tqx_2026` 与 `yxFactories` 后端目录，因此 tqx 与 yxFactories 存在共享 PHP/环境路径依赖，不能单独停止 tqx-php 而不影响 yx 后端。
- `xgwlWebsite` ↔ `xgwl_frontend`/`xgwl_nginx`/`xgwl_php`/`xgwl_mysql`；域名 `www.0668xgwl.com` 与 `admin.0668xgwl.com` 反代到 `xgwl_nginx`。
- `fashionClothes` ↔ `maison-frontend`/`maison-php` 及 `deploy/backend.env`；数据依赖未完全确认。
- `morrishk.net` ↔ 宿主机 MySQL `morris`（41G）为高概率依赖，因未读取配置，标记为 PARTIALLY_VERIFIED；禁止清理该数据库目录。
- `icpdfparser` ↔ 80G data 目录、`icpdf_redis-data`、历史备份目录；目前容器停止，但代码/数据属于历史交付，不能按普通闲置目录清理。
- `dsb-workbench` ↔ `/opt/icpdf-extractor/deploy/dsb` runs/uploads 与 8000 端口；为运行中的 G0 冻结预备环境，不得停止/重建。
- `echo5` ↔ Echo5 演示容器/Volume，当前全部停止；无活跃后端端口 13000。
