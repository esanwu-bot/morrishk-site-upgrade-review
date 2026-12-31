# Ds Bit 服务器资源盘点执行日志

| 字段 | 内容 |
|---|---|
| 工单 | `WO-DSBIT-PRODUCTION-P0-SERVER-RESOURCE-AND-PROJECT-INVENTORY-01` v1.0 |
| 授权依据 | Owner 于 2026-12-31 明确回复“批准”，授权执行本工单限定的只读调查 |
| 执行时间 | 2026-12-31 15:27–15:45（Asia/Shanghai）；服务器 UTC 07:27–07:45 |
| 执行环境 | Windows 本地终端 + 已授权云服务器只读 SSH 会话 |
| 目标服务器 | `ubuntu-s-8vcpu-16gb-480gb-intel-nyc3-01`（`159.89.190.225`，Ubuntu 24.10） |
| 最终状态 | `INVENTORY_COMPLETED`（已覆盖工单要求的主要资源、项目、实例和依赖；未确认项如下披露） |
| 变更声明 | 全程只读；未删除/清理/停止/重启/安装/更新任何资源；未修改配置、计划任务、Nginx、防火墙；未连接数据库、未执行 SQL；未复制真实客户文件/业务数据；未读取密码、Token、私钥、完整连接串或完整环境变量值 |

## 1. 访问方式与授权边界

1. 通过 IcPdfParser 既有服务器访问方式登录：既有 root SSH 密钥（`BatchMode=yes`，禁止交互密码提示；`StrictHostKeyChecking=yes`），目标 `root@159.89.190.225`。未创建新密钥、账号或权限，未猜测登录信息。
2. 仅使用 `ssh` 只读命令执行检查；未进行公网端口扫描、未探测无关主机、未访问云厂商控制台或账单系统。
3. 未读取实际 `.env` 文件内容、未读取 Docker 容器 `Config.Env` 完整值；仅在 Ds Bit G0 检查中读取了两个明确的非秘密开关 `ICEX_WORKBENCH_ALLOW_PARSE=0`、`ICEX_CLASSIFY_ONLY=0` 及其控制文件 `ALLOW_PARSE=0`。
4. 未连接 MySQL/PostgreSQL/Redis，未执行任何 SQL 或数据库命令；数据库名称仅来自 `/www/server/data` 目录元数据与非敏感配置/README 证据。
5. 未打开或复制 `icpdfparser/data`、`tqx_2026/public/pdf*` 等目录内的真实 PDF/业务文件；仅做目录大小与元数据统计。

## 2. 检查范围

### 2.1 服务器整体资源

- 主机名、OS、内核、运行时间、CPU 型号/核数、内存/Swap；
- 根盘与 `/mnt/volume_nyc3_05` 分区、容量、使用率、inode；
- 网络接口累计计数与错误计数；
- `docker system df`、`docker system df -v`、运行中容器 `docker stats --no-stream`；
- 短时低开销采样：`vmstat 1 3`（仅一次）及 `uptime`、`free -b`、`ps` 快照。

### 2.2 项目与实例

- `/www/wwwroot/*` 全部项目/占位目录与占用大小；大项目按一级/关键子目录拆分；
- `/opt/icpdf-extractor`、`/opt/icpdf-extractor/deploy/dsb` 及 Ds Bit G0 compose/容器运行状态；
- Docker 容器（运行/停止）、镜像、Volume、挂载关系、compose 项目标签；
- 主机 MySQL 5.7.44、Docker MySQL 8.0、Redis 实例（进程/端口/目录/Volume 大小；不连接）；
- Nginx 运行状态、虚拟主机反向代理与文档根、证书有效期元数据；
- systemd 运行服务/计时器、root crontab、`/etc/cron.d`、宝塔计划任务脚本摘要（秘密值已脱敏）；
- 备份目录及最近文件时间；
- PM2 / Node 进程检查（未发现 PM2；发现 `dsh` Node 进程 127.0.0.1:3082）。

### 2.3 本地辅助范围（只读）

- 检查 `E:\workspace\IcPdfParser`、`E:\workspace\icpdf-extractor`、`E:\workspace\.scratch\dsbit-admin-wo03-s2-api01-04` 的项目说明与依赖声明（用于评估 Ds Bit 最小栈资源量级，未修改任何文件）。
- 读取经验记录 `dsbit-production-minimal-reuse-architecture.md` 作为架构评估参考。

## 3. 主要只读命令清单（类别）

| 类别 | 命令示例（均只读） |
|---|---|
| 基础信息 | `hostname`、`cat /etc/os-release`、`uname -r`、`uptime`、`nproc`、`lscpu`、`free -b`、`vmstat 1 3` |
| 磁盘/目录 | `df -hT`、`df -ihT`、`findmnt -T /mnt/volume_nyc3_05`、`du -sh /www/wwwroot/*`、`ls -la`、`find ... -printf` |
| 网络 | `ip -s -h link`、`cat /proc/net/dev`、`ss -lntp` |
| Docker | `docker --version`、`docker compose version`、`docker info --format`、`docker ps -a`、`docker images`、`docker system df`、`docker system df -v`、`docker stats --no-stream`、`docker inspect --format`（限定字段，不输出完整 Env）、`docker logs --tail`（脱敏） |
| 数据库/服务 | `systemctl is-active/is-enabled`、`systemctl list-units`、`mysqld --version`、`ps`、`ls /www/server/data`、无数据库连接 |
| Nginx/TLS | `nginx -v`、读取 `/www/server/panel/vhost/nginx/*.conf` 非秘密指令、`openssl x509 -in ... -noout -dates -subject`（不读取私钥）、`certbot certificates` |
| 计划任务/备份 | `crontab -l`、`/etc/cron.d/*`、`/www/server/cron/*`（脱敏摘要）、`ls /www/backup`、`find /www/icpdf-backup` |
| 本地 | `Get-ChildItem`、`Read`（README、pyproject、`.env.example` 模板，不读取实际 `.env`） |

## 4. 采样方式与时间窗口

- 资源读数来自 2026-12-31 07:27–07:45 UTC 的离散只读快照；`vmstat 1 3` 仅采样 3 秒，`docker stats --no-stream` 仅采样瞬间，不代表长期峰值。
- `du -sh` 为目录实际块占用统计；部分超大目录通过 `timeout` 限定时间，未完成的项未填入报告。
- 网络仅读取累计计数，未做持续带宽采样。
- 日志活跃判断依据 Nginx 日志文件最后修改时间与大小，不等于业务成功率或真实用户行为分析。

## 5. 未检查事项与披露

1. 未读取实际 `.env`/凭据文件，未验证各站点与数据库的精确配置绑定（如 `fashionClothes` 数据源、`morrishk.net` 是否严格绑定 `morris`）；相关字段标为 `PARTIALLY_VERIFIED/UNKNOWN`。
2. 未连接任何数据库，数据库内部表结构、账号权限、数据量、备份可恢复性未验证。
3. 未进入容器内部检查文件系统（除 compose/inspect 与宿主机 bind mount 元数据外）；容器内运行版本与依赖以镜像标签/标签信息为限。
4. 未逐项读取所有项目源码/日志全文；采用目录、配置、容器、日志元数据与少量 README 进行识别。
5. 未直接完成 `/var/lib/docker` 目录 `du`（大目录压力）；Docker 磁盘空间采用 `docker system df` 汇总。根盘已用总量与已列目录之和存在未逐项拆分差额。
6. 未完整检查 `/root`、`/home` 个人目录、Database 内部、`/var/log` 全部日志与其他潜在数据目录；如 Owner 需要更完整的数据资产审计，应另立项。
7. 未检查云服务商控制台、账单、快照、安全组、防火墙规则和 DNS 配置；成本估算仅为规划数量级参考。
8. `certbot certificates` 发现 `dsb.0668xgwl.com` 证书续期配置报错；`emo.zokoko.cn` 证书已过期。本轮仅记录，未修改。
9. 未清理或验证 `icpdfparser` 历史数据的内容重复性；所有清理建议均已标注 `PENDING_OWNER_DECISION` 且未执行。
10. 未执行任何变更命令，未对现有业务服务产生写操作；容器状态与日志采样为只读读取。

## 6. 停止/异常情况记录

- 未出现磁盘空间严重不足或服务异常导致的中止；服务器 CPU 采样时处于高负载状态，已在报告与容量评估中披露。
- 个别早期探测脚本仅用于本地/远程只读命令组合验证，未产生服务器写入或变更；正式采集均使用上述只读命令。
- 未发生需停止调查的访问失败；所有关键只读检查通过既有 SSH 访问方式完成。

## 7. 结论

本工单在只读边界内完成，交付：
1. `WO_DSBIT_SERVER_RESOURCE_OVERVIEW.md`
2. `WO_DSBIT_SERVER_PROJECT_INVENTORY.md`
3. `WO_DSBIT_SERVER_CLEANUP_CANDIDATES.md`
4. `WO_DSBIT_SERVER_CAPACITY_FOR_DSBIT.md`
5. `WO_DSBIT_SERVER_RESOURCE_INVENTORY_EXECUTION_LOG.md`
6. `WO_DSBIT_SERVER_RESOURCE_INVENTORY_SHA256SUMS.txt`

所有保留、归档、删除、停止服务、清理镜像/Volume/数据库以及后续 Ds Bit 建设动作均未执行，等待 Owner 逐项决策与单独授权。
