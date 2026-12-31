# 独立复核请求：Ds Bit 服务器资源与项目盘点

| 字段 | 内容 |
|---|---|
| 工单 | `WO-DSBIT-PRODUCTION-P0-SERVER-RESOURCE-AND-PROJECT-INVENTORY-01` v1.0 |
| 请求日期 | 2026-12-31（Asia/Shanghai） |
| 审核包路径 | `reviewer_packets/20261231_WO-DSBIT-PRODUCTION-P0-SERVER-RESOURCE-AND-PROJECT-INVENTORY-01/` |
| 审核分支 | `review/20261231-wo-dsbit-production-p0-server-resource-and-project-inventory-01`（独立审核分支，不修改既有审核分支/审核包） |
| 授权依据 | Owner 于本对话明确回复“批准”，授权执行服务器资源与项目只读盘点 |
| 执行对象 | `ubuntu-s-8vcpu-16gb-480gb-intel-nyc3-01`（`159.89.190.225`，Ubuntu 24.10），经 IcPdfParser 既有 root SSH 访问方式只读检查 |
| 最终状态 | `INVENTORY_COMPLETED` |
| 清理执行状态 | **未执行任何清理**；所有候选条目 Owner 决策状态统一为 `PENDING_OWNER_DECISION` |
| 本包性质 | 服务器资源/项目盘点报告与清理候选建议；不代表任何清理、停止、配置修改、资源创建或购买授权 |
| 审核方式 | 仅只读复核本审核包及所列证据来源；不得修改审核包、服务器、业务源码、数据库或配置 |

## 1. 审核包结构

```text
20261231_WO-DSBIT-PRODUCTION-P0-SERVER-RESOURCE-AND-PROJECT-INVENTORY-01/
├── .gitattributes                    # ** -text
├── REVIEW_REQUEST.md
├── SHA256SUMS.txt                    # 根清单（本请求 + DELIVERY 6 文件，共 7 项）
├── SHA256SUMS_VERIFICATION.txt       # 根清单复算记录
└── DELIVERY/
    ├── WO_DSBIT_SERVER_RESOURCE_OVERVIEW.md
    ├── WO_DSBIT_SERVER_PROJECT_INVENTORY.md
    ├── WO_DSBIT_SERVER_CLEANUP_CANDIDATES.md
    ├── WO_DSBIT_SERVER_CAPACITY_FOR_DSBIT.md
    ├── WO_DSBIT_SERVER_RESOURCE_INVENTORY_EXECUTION_LOG.md
    └── WO_DSBIT_SERVER_RESOURCE_INVENTORY_SHA256SUMS.txt
```

## 2. 核心结论摘要

1. **服务器可达**：主机名 `ubuntu-s-8vcpu-16gb-480gb-intel-nyc3-01`，8 vCPU / 16 GB 内存（无 Swap）/ 465 GB 根盘 + 100 GB 独立数据卷，Ubuntu 24.10，运行约 338 天。
2. **资源现状**：采样时 load average 13.4–18.9，`vmstat` r=25–36、CPU us 84–85% / sy 12% / idle 约 1%，**CPU 已高度饱和**；内存 available 约 8.45 GiB；根盘可用 196 GB（58% used）；独立卷 `/mnt/volume_nyc3_05` 可用约 95 GB（仅 2.1 MB 已用）；inode 约 5%。
3. **Docker 现状**：Docker 28.4.0 / Compose 2.39.2；30 个容器（14 运行、16 停止）；`docker system df` 镜像 16.26 GB（可回收 3.007 GB / 18%）、容器可写层 3.497 GB、Volume 6.837 GB、Build Cache 0 B。
4. **主要项目**：
   - `tqx_2026` 88G（6 个运行容器 + MySQL/Redis；活跃，KEEP；`.next` 66G、`public` 19G）；
   - `icpdfparser` 80G（7 个 compose 容器与 5 个历史容器停止约 7 周；数据含 `pdfs` 24G、`qc` 23G、`exports` 23G；POTENTIALLY_IDLE，数据 DO_NOT_TOUCH）；
   - `dsb-workbench`（`/opt/icpdf-extractor/deploy/dsb`，`dsb-workbench:g0`，Up 6 weeks healthy，127.0.0.1:8000；`ICEX_WORKBENCH_ALLOW_PARSE=0`、控制文件 `ALLOW_PARSE=0`；为 G0 冻结预备环境，**不是** Ds Bit 真实生产 API/PostgreSQL 环境；KEEP/DO_NOT_TOUCH）；
   - `morrishk.net` 736M 活跃，主机 MySQL 目录 `/www/server/data/morris` 41G（高概率依赖，DO_NOT_TOUCH）；
   - `xgwlWebsite` 717M、`yxFactories` 533M、`fashionClothes` 1.3G 均运行中（ACTIVE，KEEP）；
   - `echo5` 64M 演示栈容器/ Volume 全部停止约 2 个月，站点日志为 0（TEST_OR_SANDBOX/POTENTIALLY_IDLE，REVIEW_WITH_OWNER）；
   - `emo` 3.0M 静态历史站（证书 2026-11-27 已过期，日志 0B，ARCHIVE_CANDIDATE/REVIEW_WITH_OWNER）；
   - `icpdfparse` 12K 空残留（CLEANUP_CANDIDATE，待 Owner 确认）。
5. **数据库现状**：主机 MySQL 5.7.44（`*:3306`，`/www/server/data` 43G，含 `morris` 41G、`semiconductor_db` 7.2M）；Docker MySQL 8.0 `tqx-mysql`（127.0.0.1:3307，Volume 5.289GB）与 `xgwl_mysql`（127.0.0.1:3308，319.3MB）；`echo5-demo-mysql` 停止（232.5MB）。**未发现 PostgreSQL 服务、二进制、端口或镜像**；未连接任何数据库、未执行 SQL。
6. **Nginx/证书**：`dsb.0668xgwl.com -> 127.0.0.1:8000`、`icpg.0668xgwl.com -> 127.0.0.1:8300`（8300 无监听）、`tikchip.cn -> 3016`、`admin.tikchip.cn -> 3001`、`www.0668sources.cn -> 3017`、`maison.0668xgwl.com -> 3018/8002`、`www.0668xgwl.com -> 8088`、`admin.0668xgwl.com -> 9106`、`dsh.0668xgwl.com -> 3082`、`echo5.0668xgwl.com -> 13000`（无监听）。`dsb` 证书续期配置报错、`emo` 证书已过期；均未修改。
7. **容量评估**：不清理现有项目时，磁盘/内存可支撑 Ds Bit 最小栈首期，但 CPU 无可靠余量；方案 A（不清理，严格 CPU/内存限额 + Parser 低并发 + Artifact 用独立 100GB 卷）可作为受控试点；方案 C（独立主机或拆分 Parser/Keycloak）建议作为长期真实生产首选；方案 B（清理）并非部署前置，保守可回收约 6–10GB 且不解决 CPU 瓶颈，任何清理均须 Owner 逐项批准、备份归档后单独执行。

## 3. 请重点复核

1. 授权与只读边界：是否仅通过既有 root SSH 方式做只读检查；是否未连接数据库/执行 SQL、未读取秘密值（密码/Token/私钥/完整连接串/完整环境变量）、未修改服务器/配置/计划任务/密码/Nginx、未复制真实 PDF 或业务数据。
2. 资源数据与采样口径：CPU 高负载、内存 available、根盘与独立卷容量、inode、Docker 汇总数据、网络累计计数是否一致，是否明确采样为短时快照而非长期峰值。
3. 项目分类与依赖：`tqx_2026`、`icpdfparser`、`dsb-workbench`、`morrishk.net`、`xgwlWebsite`、`yxFactories`、`fashionClothes`、`echo5`、`emo`、`icpdfparse` 的状态、证据和分类是否合理；是否存在遗漏的运行中项目。
4. 清理候选风险：是否所有候选项均标记 `PENDING_OWNER_DECISION`；是否未对真实 PDF/数据库/运行目录提出直接删除建议；预计回收量是否避免重复计算共享镜像层。
5. 容量结论：方案 A/B/C 是否与现有资源证据一致，是否明确“CPU 紧张、清理不解决 CPU 瓶颈、方案 C 更适合长期生产”。
6. 哈希完整性：`DELIVERY/` 六文件与本地交付一致，根 `SHA256SUMS.txt` 七项与 `SHA256SUMS_VERIFICATION.txt` 复算通过。

## 4. 已披露限制

- 未读取 `.env`/凭据，未验证 `fashionClothes` 与 `morrishk.net` 的精确数据库绑定（标记 `PARTIALLY_VERIFIED/UNKNOWN`）；
- 未连接数据库，数据库表结构/权限/实际数据量未核验；
- 未逐项读取所有项目源码与日志全文，未直接 `du` `/var/lib/docker`（采用 `docker system df`）；
- 未做持续网络吞吐/压力测试；成本估算仅为非报价数量级参考；
- `dsb.0668xgwl.com` 的 certbot 续期配置错误与 `emo.zokoko.cn` 证书过期仅记录未修复；
- 未做任何清理或 Ds Bit 资源创建。

## 5. 请求结论

请独立复核人 / Owner 审阅本审核包，确认服务器资源与项目盘点是否按授权边界完成、证据与结论是否可接受，并对 Ds Bit 资源方案选择（A 受控试点 / C 独立主机或拆分）及清理候选逐项决策给出意见。本请求不构成任何清理、资源创建/购买、配置修改、数据库、部署或真实 API 联调授权。
