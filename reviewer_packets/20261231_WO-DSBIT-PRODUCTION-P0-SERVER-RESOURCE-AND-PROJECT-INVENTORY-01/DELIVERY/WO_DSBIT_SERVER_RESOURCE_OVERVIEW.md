# Ds Bit 服务器资源总览

| 字段 | 内容 |
|---|---|
| 工单 | `WO-DSBIT-PRODUCTION-P0-SERVER-RESOURCE-AND-PROJECT-INVENTORY-01` v1.0 |
| 关联工单 | `WO-DSBIT-PRODUCTION-ENVIRONMENT-P0-ARCHITECTURE-AND-RESOURCE-PLAN-01` |
| 检查时间 | 2026-12-31 15:27–15:42（Asia/Shanghai）；服务器 UTC 07:27–07:42 |
| 访问方式 | 通过 IcPdfParser 既有服务器访问方式（既有 root SSH 密钥，`root@159.89.190.225`）只读检查 |
| 最终状态 | `INVENTORY_COMPLETED`（限制与未确认项见执行日志） |
| 变更情况 | 未删除、清理、停止、重启、安装、修改任何服务器资源；未连接数据库或执行 SQL；未读取秘密值 |

## 1. 结论摘要

1. 云服务器可通过现有 SSH 访问方式正常登录，主机名 `ubuntu-s-8vcpu-16gb-480gb-intel-nyc3-01`，公网地址 `159.89.190.225`，Ubuntu 24.10，内核 `6.11.0-29-generic`，已连续运行约 338 天。
2. 规格为 **8 vCPU / 16 GB 内存 / 465 GB 根盘 + 100 GB 独立数据卷**，无 Swap。
3. 采样时 **CPU 已处于高负载状态**：load average 约 13.4–18.9，`vmstat` 采样显示 25–36 个可运行/等待进程，CPU 约 84%–85% user + 12% sys、idle 约 1%；这是现有项目（tqx/Next.js、MySQL、PHP、其他容器与宿主机进程）共同占用的结果，不能视为 Ds Bit 可用的空闲 CPU。
4. 内存约 15.6 GiB 总量，已用约 7.2 GiB，可用约 8.5 GiB；无 Swap，突发内存压力下存在 OOM 风险。
5. 根盘 465 GB 中已用 269 GB、可用 **196 GB（58% used）**；独立数据卷 `/mnt/volume_nyc3_05` 100 GB，仅使用 2.1 MB，**可用约 95 GB**。inode 使用率根盘约 5%，不构成瓶颈。
6. Docker 28.4.0 / Compose v2.39.2 运行正常；`docker system df` 汇总：镜像 16.26 GB（可回收 3.007 GB / 18%），容器 30 个（14 运行、16 停止），容器可写层 3.497 GB（可回收 12.81 MB），Volume 10 个共 6.837 GB（可回收 9.082 MB），Build Cache 0 B。
7. 服务器当前 **没有 PostgreSQL 服务、PostgreSQL 客户端/服务端二进制、PostgreSQL 端口或 PostgreSQL 镜像**；已有数据库为主机 MySQL 5.7.44 及两个 Docker MySQL 8.0 容器。
8. 已存在独立的 `/mnt/volume_nyc3_05` 数据卷（ext4，挂载可读写、当前为空），可作为后续 Ds Bit 生产 Artifact/PDF 存储的候选资源；本工单未写入该卷。

## 2. 服务器规格

| 项目 | 观测值 | 证据 |
|---|---|---|
| 主机名 | `ubuntu-s-8vcpu-16gb-480gb-intel-nyc3-01` | `hostname` |
| 公网地址 | `159.89.190.225`（Nginx/TLS 域名解析 Host） | 既有服务器访问配置与 `known_hosts` |
| 操作系统 | Ubuntu 24.10（`PRETTY_NAME="Ubuntu 24.10"`, `VERSION_ID="24.10"`） | `/etc/os-release` |
| 内核 | `6.11.0-29-generic` | `uname -r` |
| CPU | 8 vCPU，`DO-Premium-Intel`，8 cores（每核 1 thread，1 socket） | `nproc`, `lscpu` |
| 内存 | 16,767,930,368 B（约 15.6 GiB），Swap 0 B | `free -b` |
| 根盘 | `/dev/vda1` ext4，465 GB，挂载 `/` | `df -hT` |
| 数据卷 | `/dev/sda` ext4，100 GB，挂载 `/mnt/volume_nyc3_05` | `df -hT`, `findmnt` |
| 运行时长 | `up 338 days, 20:19` | `uptime` |
| 云平台辅助服务 | `do-agent.service`、`droplet-agent.service` 运行 | systemd |

## 3. 实时资源使用

### 3.1 CPU 与负载

| 采样 | 结果 |
|---|---|
| `uptime`（07:29 UTC） | `load average: 13.39, 16.81, 17.28` |
| `uptime`（07:33 UTC） | `load average: 18.87, 21.47, 19.34` |
| `vmstat 1 3`（07:40 UTC 左右） | `r=25/26/36`，`us=84/85/85`，`sy=12/12/12`，`id=1/1/1`，`wa=0/0/0` |
| 逻辑 CPU | 8 |

**判断**：CPU 资源在采样窗口内被现有负载高度占用，空闲容量约 0–1%。即使内存和磁盘尚有空间，当前主机也不适合在不做资源隔离/扩容的情况下直接承载额外的生产解析负载。

### 3.2 内存

| 指标 | 值 |
|---|---|
| 总量 | 16,767,930,368 B（约 15.6 GiB） |
| `free -b` used | 7,696,703,488 B（约 7.2 GiB） |
| `free -b` free | 1,131,798,528 B（约 1.05 GiB） |
| `free -b` buff/cache | 8,552,783,872 B（约 7.97 GiB） |
| `free -b` available | 9,071,226,880 B（约 8.45 GiB） |
| Swap | 0 B |

### 3.3 磁盘容量与 inode

| 挂载点 | 文件系统 | 总容量 | 已用 | 可用 | 使用率 | inode 使用率 |
|---|---|---|---|---|---|---|
| `/` | `/dev/vda1` ext4 | 465G | 269G | 196G | 58% | 5%（2.7M/58M） |
| `/boot` | `/dev/vda13` ext4 | 989M | 114M | 808M | 13% | 1% |
| `/boot/efi` | `/dev/vda15` vfat | 105M | 6.1M | 99M | 6% | N/A |
| `/mnt/volume_nyc3_05` | `/dev/sda` ext4 | 100G | 2.1M | 95G | 1% | 1%（13/3.2M） |

数据卷挂载参数为 `rw,noatime,discard`，目录仅包含 `.Recycle_bin` 与 `lost+found`，当前无业务数据。

### 3.4 网络概况

| 接口 | 累计 RX | 累计 TX | errors/dropped | 说明 |
|---|---|---|---|---|
| `eth0` | 1.02 TB（5.79G packets） | 7.57 TB（5.07G packets） | 0 / 0 | 主网络接口 |
| `eth1` | 567 kB | 668 kB | 0 / 0 | 第二接口，流量极低 |
| `lo` | 537 GB | 537 GB | 0 / 0 | 回环 |
| Docker 网桥/veth | 多个网桥有流量 | — | 少量 dropped | 主要用于 tqx/deploy 网络（`br-bdf6710efcab` RX 约 445G、TX 约 57.4G） |

本轮仅读取累计计数和接口状态，未做持续速率采样，也未访问外部网络做测速或探测；不能据此计算瞬时吞吐或峰值带宽。

## 4. 主要目录占用

### 4.1 `/www/wwwroot` 项目目录

| 目录 | 占用 | 备注 |
|---|---:|---|
| `/www/wwwroot/tqx_2026` | 88G | 其中 `tianqixin-frontend/.next` 66G、`public` 19G |
| `/www/wwwroot/icpdfparser` | 80G | 其中 `data` 80G（`pdfs` 24G、`qc` 23G、`exports` 23G 等） |
| `/www/wwwroot/fashionClothes` | 1.3G | 其中 `vendor` 1.1G |
| `/www/wwwroot/morrishk.net` | 736M | `web` 151M、`vendor` 244M、`runtime` 107M |
| `/www/wwwroot/xgwlWebsite` | 717M | `frontend` 490M、`admin` 186M、`backend` 13M |
| `/www/wwwroot/yxFactories` | 533M | `backend` 501M |
| `/www/wwwroot/echo5` | 64M | `siteBase` 42M、`hutian-seo-geo-agent` 2.9M |
| `/www/wwwroot/emo` | 3.0M | 静态站点文件 |
| `/www/wwwroot/*` 其余占位/小目录 | 4K–36K 每个 | 多个域名文档根、ACME `.well-known` 占位目录 |

其余小目录：`admin.0668xgwl.com` 32K、`admin.tikchip.cn` 4K、`default` 4K、`dsb.0668xgwl.com` 32K、`dsh.0668xgwl.com` 12K、`echo5.0668xgwl.com` 32K、`icpdfparse` 12K、`icpg.0668xgwl.com` 32K、`maison.0668xgwl.com` 32K、`tikchip.cn` 4K、`www.0668sources.cn` 36K、`www.0668xgwl.com` 32K。

### 4.2 日志、备份和数据库目录

| 目录/文件 | 占用或大小 | 备注 |
|---|---:|---|
| `/www/wwwlogs` | 879M | Nginx 访问/错误日志；`morrishk.net.log` 约 59M 且 07:36 仍在更新 |
| `/www/server/data` | 43G | 主机 MySQL 5.7.44 数据目录 |
| `/www/server/data/morris` | 41G | 主机 MySQL 数据目录之一（仅目录元数据观测） |
| `/www/server/data/semiconductor_db` | 7.2M | 主机 MySQL 数据目录之一 |
| `/www/backup` | 5.5G | 宝塔面板每日备份等（`/www/backup/panel/2026-12-31.zip` 约 16.4MB 等） |
| `/www/icpdf-backup` | 1.1G | IcPdfParser 历史部署备份（2026-10-27～2026-11-01） |
| `/opt/icpdf-extractor` | 1.9M | Ds Bit G0 历史部署目录，含 `deploy/dsb` |

说明：`/var/lib/docker` 目录的直接 `du` 未纳入本轮结果（大目录遍历开销高且中途未完成），Docker 磁盘占用以 `docker system df` 的镜像/容器/Volume/Build Cache 汇总为准；根盘已用总量高于上述目录简单相加，差额包含 Docker overlay、系统文件、其他日志/缓存等未逐项拆分内容。

## 5. Docker 资源汇总

| 指标 | 值 |
|---|---|
| Docker 版本 | 28.4.0 |
| Docker Compose | v2.39.2 |
| 存储驱动 / cgroup | overlay2 / systemd |
| 镜像 | 26 个，21 个有容器引用，总 16.26 GB，可回收 3.007 GB（18%） |
| 容器 | 30 个（14 运行，16 停止），可写层 3.497 GB，可回收 12.81 MB |
| Volume | 10 个（8 个有引用），总 6.837 GB，可回收 9.082 MB |
| Build Cache | 0 B |

运行中容器资源采样（`docker stats --no-stream`）：

| 容器 | CPU% | 内存使用 | 内存上限 |
|---|---:|---:|---:|
| `dsb-workbench` | 0.24% | 44.8 MiB | 4 GiB |
| `tqx-frontend` | 0.00% | 451.3 MiB | 15.62 GiB |
| `tqx-php` | 0.02% | 451 MiB | 15.62 GiB |
| `xgwl_mysql` | 0.96% | 428.3 MiB | 15.62 GiB |
| `tqx-mysql` | 7.89% | 711.9 MiB | 15.62 GiB |
| `maison-frontend` | 0.00% | 167.9 MiB | 15.62 GiB |
| `xgwl_frontend` | 0.00% | 121.6 MiB | 15.62 GiB |
| `xgwl_nginx` | 0.00% | 112.8 MiB | 15.62 GiB |
| `yx-frontend` | 0.00% | 98.96 MiB | 15.62 GiB |
| `tqx-admin` | 0.00% | 74.37 MiB | 15.62 GiB |
| `maison-php` | 0.02% | 65.93 MiB | 15.62 GiB |
| `tqx-queue` | 0.02% | 47.41 MiB | 15.62 GiB |
| `xgwl_php` | 0.00% | 19.07 MiB | 15.62 GiB |
| `tqx-redis` | 0.98% | 4.586 MiB | 15.62 GiB |

宿主机主要进程（RSS 排序，采样时）：主机 `mysqld` 约 941 MB；宝塔 `BT-Task` 约 915 MB；Docker MySQL 容器 `mysqld` 约 726 MB 与 449 MB；`dsh` Node 进程约 587 MB；`dockerd` 约 455 MB；多个 `next-server` 进程约 100–385 MB；`nginx` 多个 worker 约 70–96 MB。详细项目归属见 `WO_DSBIT_SERVER_PROJECT_INVENTORY.md`。

## 6. 证书与入口概况

- Nginx 运行中，监听 `80/443`（IPv4 与 IPv6）及 `888` 宝塔管理入口；反向代理包括 `dsb.0668xgwl.com -> 127.0.0.1:8000`、`icpg.0668xgwl.com -> 127.0.0.1:8300`、`tikchip.cn -> 127.0.0.1:3016`、`admin.tikchip.cn -> 127.0.0.1:3001`、`www.0668sources.cn -> 127.0.0.1:3017`、`maison.0668xgwl.com -> 127.0.0.1:3018/8002`、`www.0668xgwl.com -> 127.0.0.1:8088`、`admin.0668xgwl.com -> 127.0.0.1:9106`、`dsh.0668xgwl.com -> 127.0.0.1:3082`。
- `dsb.0668xgwl.com` 证书有效期至 2027-02-10；`morrishk.net` 至 2027-03-10；`icpg.0668xgwl.com` 至 2027-03-23；`emo.zokoko.cn` 已于 2026-11-27 过期；`echo5.0668xgwl.com` 至 2027-01-12；`dsh.0668xgwl.com` 至 2027-01-30。
- `certbot certificates` 对 `dsb.0668xgwl.com` 报错：`/etc/letsencrypt/live/dsb.0668xgwl.com/cert.pem` 需为 symlink，续期配置无效；同时存在 `/etc/cron.d/certbot-dsb` 每日续期任务。该问题未修改，供 Owner 后续单独授权处理。

## 7. 资源风险摘要

1. **CPU 风险高**：采样时 load 13–19，8 vCPU 接近满载；新增 Ds Bit 应用/解析 worker 前需要资源隔离、限并发或拆分主机。
2. **内存无 Swap**：可用约 8.5 GiB，短期可容纳轻量应用与 PostgreSQL，但突发 PDF 解析或 Next.js 构建/其他负载可能触发 OOM。
3. **磁盘总量尚有余量**：根盘 196 GB 可用、额外数据卷 95 GB 可用；Artifact/PDF 不应再写入根盘或现有 `icpdfparser` 目录，优先评估独立数据卷。
4. **数据库分离**：当前没有 PostgreSQL；主机 MySQL 3306 监听 `*` 且数据目录 43G；不得把现有 MySQL 或本地 PostgreSQL 当作 Ds Bit 生产数据库。
5. **未确认项**：容器内部完整版本/依赖、部分站点数据库绑定、Docker/系统日志细项、瞬时网络吞吐与峰值、云厂商账单/控制台资源标签均未在本轮读取或确认。
