# Ds Bit 服务器清理候选清单

| 字段 | 内容 |
|---|---|
| 工单 | `WO-DSBIT-PRODUCTION-P0-SERVER-RESOURCE-AND-PROJECT-INVENTORY-01` v1.0 |
| 检查时间 | 2026-12-31 15:27–15:42（Asia/Shanghai） |
| 目标服务器 | `ubuntu-s-8vcpu-16gb-480gb-intel-nyc3-01`（`159.89.190.225`） |
| Owner 决策状态 | **所有条目统一为 `PENDING_OWNER_DECISION`** |
| 执行限制 | 本清单仅为只读调查后的建议；本轮未删除、清理、停止、重启、卸载、裁减任何资源，未执行 `docker prune`、未清理日志/数据库/备份 |

## 1. 使用说明

- “预计可回收”是依据目录/镜像/Volume 占用作出的数量级估算；Docker 镜像层存在共享，不能把单个镜像大小简单相加。
- 分类含义：`ACTIVE`、`POTENTIALLY_IDLE`、`HISTORICAL`、`TEST_OR_SANDBOX`、`DUPLICATE_CANDIDATE`、`UNKNOWN`；建议含义：`KEEP`、`REVIEW_WITH_OWNER`、`ARCHIVE_CANDIDATE`、`CLEANUP_CANDIDATE`、`DO_NOT_TOUCH`。
- 任何清理动作都必须由 Owner 逐项批准并通过后续独立工单执行；清理前须再次核对当前状态、依赖与备份。

## 2. 候选条目

### C-01 Docker 未被引用的镜像与悬空镜像

| 字段 | 内容 |
|---|---|
| 项目/资源 | 未运行容器引用的镜像、`<none>` 悬空镜像、历史 `icpdf` 旧版本镜像、`certbot/certbot`、`node:16-bullseye`、`wordpress:cli-php8.2` 等 |
| 部署路径/范围 | Docker 镜像存储（`docker images` / `docker system df`）；未直接遍历 `/var/lib/docker` |
| 当前状态 | 无运行容器引用；`docker system df` 汇总镜像总 16.26 GB，其中 `reclaimable` 3.007 GB（18%） |
| 用途证据 | `icpdf/test:latest`、`icpdf/app:pre-v8`、多个 `<none>` 镜像历史构建；`certbot/certbot:latest` 无容器；`node:16-bullseye` 与 `wordpress:cli-php8.2` 无运行容器 |
| 依赖关系 | `icpdf` 相关镜像与其停止容器/历史回滚可能相关；`dsb-workbench:g0`、`mqsql:8.0`、`redis:7-alpine`、`nginx:*`、`node:20-alpine` 等被运行容器使用，**不得**列入清理；`icpdf/app:pre-v8` 可能是回滚版本；已有周常 cron `docker image prune -f` 不会删除带 tag 的未引用镜像 |
| 预计回收资源 | 约 3.0 GB（`docker system df` reclaimable；共享层影响下以实际 prune/删除评估为准） |
| 清理风险 | 中：可能影响历史回滚、旧版本对照与重现；删除后需重新拉取/构建 |
| 建议操作 | `REVIEW_WITH_OWNER` / `CLEANUP_CANDIDATE`；仅由 Owner 确认保留的旧镜像列表后，由后续工单单独执行；不得用 `docker system prune` 一把梭 |
| 是否需要备份/归档 | 如 Owner 需要保留历史版本，可先记录镜像 ID/标签或保存镜像归档；否则无需 |
| Owner 决策状态 | `PENDING_OWNER_DECISION` |

### C-02 Echo5 停止的演示容器、Volume 与关联镜像

| 字段 | 内容 |
|---|---|
| 项目/路径 | `/www/wwwroot/echo5`；容器 `echo5-web`、`echo5-agent-bridge`、`echo5-demo-wp`、`echo5-demo-mysql`；Volumes `echo5_demo_wp_data`、`echo5_demo_mysql_data`；镜像 `echo5/web:latest`、`echo5/agent-bridge:latest`、`wordpress:php8.2-apache`、`wordpress:cli-php8.2` |
| 当前状态 | 4 个容器均 Exited（2 个月）；`echo5.0668xgwl.com` 后端 13000 无监听，日志 0B 且停留在 2026-11-14；目录 64M |
| 用途证据 | README 表明为“壶天 SEO/GEO Agent”演示/工作台；容器与 compose 保存在 `echo5/hutian-seo-geo-agent/deploy`；无近期容器运行或站点访问 |
| 依赖关系 | 演示 WordPress/MySQL 数据在 2 个 Volume 中；`echo5` 目录与站点配置仍保留；无其他运行容器引用其 Volume；镜像 `mysql:8.0` 同时被运行中的 tqx/xgwl 使用，**不能**按 Echo5 清理而删除共享镜像 |
| 预计回收资源 | Volume 约 342.6 MB（`echo5_demo_wp_data` 110.1MB + `echo5_demo_mysql_data` 232.5MB）；Echo5 独立镜像层约 0.25–1.0GB 量级（与共享层不完全可加）；目录 64M（如同时归档） |
| 清理风险 | 中：演示数据/数据库可能仍有展示或归档价值；无法确认是否仍被业务引用 |
| 建议操作 | `REVIEW_WITH_OWNER` / `ARCHIVE_CANDIDATE`；先确认演示站不再需要，若 Owner 同意，先归档 Volume/数据库导出与项目代码，再另行删除容器/镜像/Volume；本轮不执行 |
| 是否需要备份/归档 | 是：建议先归档 `echo5` 代码、2 个 Volume 数据及数据库导出（如 Owner 决定下线） |
| Owner 决策状态 | `PENDING_OWNER_DECISION` |

### C-03 Echo5 项目代码目录

| 字段 | 内容 |
|---|---|
| 项目/路径 | `/www/wwwroot/echo5`（64M；含 `siteBase` 42M、`hutian-seo-geo-agent` 2.9M 等） |
| 当前状态 | 无运行容器；git index 最后修改 2026-10-14；无近期站点日志 |
| 用途证据 | 仓库 README 与演示 compose；属于已停止的演示/项目资料 |
| 依赖关系 | 与 C-02 容器/Volume 配套；站点配置仍指向该目录；删除前需确认无其他站点/脚本引用 |
| 预计回收资源 | 约 64 MB |
| 清理风险 | 中：代码与文档可能需归档；仅释放极小空间 |
| 建议操作 | `REVIEW_WITH_OWNER` / `ARCHIVE_CANDIDATE`；建议优先保留代码，不因回收空间而删除 |
| 是否需要备份/归档 | 是（如需下线，先打包归档） |
| Owner 决策状态 | `PENDING_OWNER_DECISION` |

### C-04 `icpdfparser` 历史停止容器与一次性容器

| 字段 | 内容 |
|---|---|
| 项目/路径 | `/www/wwwroot/icpdfparser` 相关 7 个停止 compose 容器及 5 个历史一次性容器（共 12 个） |
| 当前状态 | 全部 Exited；容器可写层总计约 11–12 MB；代码与数据保留 |
| 用途证据 | compose 文件、容器 inspect/labels；`/www/wwwroot/icpdfparser` 仓库 HEAD 2026-11-05；最后数据修改 2026-11-07 |
| 依赖关系 | 共享 `icpdf` 镜像层；`icpdf-redis` 引用 `icpdf_redis-data` 1.299MB；一次性容器挂载项目目录；删除容器不等于清理 80G 数据 |
| 预计回收资源 | 容器可写层约 12 MB（极小）；不要为少量空间删除历史证据 |
| 清理风险 | 高：容器元数据/日志/退出码是历史审计线索；可能需用于复现或回滚 |
| 建议操作 | `KEEP` / `DO_NOT_TOUCH`（除非 Owner 后续明确归档策略并确认不需要重建/回滚） |
| 是否需要备份/归档 | 如未来清理，先保存容器 inspect/日志与 compose 版本 |
| Owner 决策状态 | `PENDING_OWNER_DECISION` |

### C-05 `icpdfparser/data`（80G 真实数据与产物）

| 字段 | 内容 |
|---|---|
| 项目/路径 | `/www/wwwroot/icpdfparser/data`（80G）；细分 `pdfs` 24G、`qc` 23G、`exports` 23G、`txt` 1.8G、`batch100_20261104` 1.3G、`import` 1001M、`delivery-batch100-eval*` 各约 765M、`_superseded` 763M 等 |
| 当前状态 | 容器停止，数据保留；非活跃写入（最后修改 2026-11-07） |
| 用途证据 | 目录名与 compose bind mount；包含真实 PDF/解析/QC/导出/交付材料的历史数据；站点 `icpg.0668xgwl.com` 后端无监听 |
| 依赖关系 | compose 容器挂载 `data`/`uploads`；`/www/icpdf-backup` 为其历史备份；可能为历史业务交付与审计证据；不能与 Ds Bit 新生产混淆 |
| 预计回收资源 | 若全部迁出/归档可释放约 80 GB（当前根盘可用 196 GB 已足够，无需为 Ds Bit 立即清理）；不得在本阶段执行 |
| 清理风险 | 极高：真实业务数据、潜在客户 PDF/Artifact、历史交付证据；直接删除不可接受 |
| 建议操作 | `KEEP` / `DO_NOT_TOUCH`；如 Owner 要释放空间，另行授权“验证完整性 → 异地归档 → 校验 → 分阶段清理”的独立工单 |
| 是否需要备份/归档 | 是：删除前必须完成可验证归档（离线/对象存储/另一磁盘）；保留 `data` 目录完整清单与 SHA-256 |
| Owner 决策状态 | `PENDING_OWNER_DECISION` |

### C-06 `icpdfparser` 中可能的历史重复/归档文件（需 Owner 校验）

| 字段 | 内容 |
|---|---|
| 项目/路径 | `/www/wwwroot/icpdfparser/data/_superseded` 763M；`delivery-batch100-eval` 765M；`delivery-batch100-eval-V2` 765M；`staging_batch100_*` 约 821M；`icpdf-appdata.tar.gz` 100M；`icpdf-backup` 1.1G（不在 data 内） |
| 当前状态 | 历史归档/重复命名候选；无近期写入；未核验内容重复性或完整性 |
| 用途证据 | 存在 `_superseded`、V2、batch100 等命名；目录大小与时间；不能仅凭命名确认重复 |
| 依赖关系 | 属于 icpdfparser 历史数据/备份；可能用于审计与恢复；`/www/icpdf-backup` 保存历史 sqlite/代码备份 |
| 预计回收资源 | 若 Owner 核验并归档后可评估约 2–4 GB（保守口径，不含 80G 主体数据） |
| 清理风险 | 高：可能包含交付审计证据；未做内容比对，不能确认重复 |
| 建议操作 | `REVIEW_WITH_OWNER` / `ARCHIVE_CANDIDATE`；仅在独立工单中做只读清单/哈希/内容比对后再决定 |
| 是否需要备份/归档 | 是 |
| Owner 决策状态 | `PENDING_OWNER_DECISION` |

### C-07 `tqx_2026` 前端构建目录与归档文件

| 字段 | 内容 |
|---|---|
| 项目/路径 | `/www/wwwroot/tqx_2026/tianqixin-frontend/.next` 66G；`public/pdf_new_ymTHD.tar.gz` 5.3G；`public/pdf` 6.7G、`pdf_new` 6.8G；`node_modules` 1.8G |
| 当前状态 | ACTIVE：`tqx-frontend` 运行中，容器 bind mount `.next/standalone`、`.next/static`、`public`、`node_modules`（见 compose 挂载）；站点日志持续更新 |
| 用途证据 | 运行容器挂载与日志；`next-3016.log` 等文件；`public/pdf*` 为线上资料 PDF；tar.gz 可能是历史打包归档，具体内容未核对 |
| 依赖关系 | 不能删除 `.next` 中当前被容器挂载的目录；`public` 为站点资源；`pdf_new_ymTHD.tar.gz` 可能对应 `pdf_new` 内容，但未核验，不能在未确认前视为重复 |
| 预计回收资源 | 若 Owner 后续验证并执行清理/重建，名义上可达数 GB 至数十 GB（`.next` 66G 中旧构建占比需单独核查），但**不可**按当前证据直接估算可释放空间 |
| 清理风险 | 极高：生产站点运行依赖；误删会导致站点不可用；需 Owner 授权停机/重建窗口 |
| 建议操作 | `KEEP` / `DO_NOT_TOUCH`；仅可另开工单分析 `.next` 内部历史构建和 tar.gz 重复性 |
| 是否需要备份/归档 | 是：任何 `.next` 清理前需镜像/备份并验证可重建 |
| Owner 决策状态 | `PENDING_OWNER_DECISION` |

### C-08 `icpdfparse` 空残留目录

| 字段 | 内容 |
|---|---|
| 项目/路径 | `/www/wwwroot/icpdfparse`（12K） |
| 当前状态 | 无运行进程/容器/日志；只有空 `data/parsed` 目录 |
| 用途证据 | 目录结构为空；无 compose/服务配置 |
| 依赖关系 | 未发现被引用；需在删除前确认 Nginx/备份脚本无引用 |
| 预计回收资源 | 约 12 KB（可忽略） |
| 清理风险 | 低-中：可能是历史路径约定；空间收益几乎为零 |
| 建议操作 | `CLEANUP_CANDIDATE`（低优先级）；建议只在 Owner 清理批次中顺手确认，不建议专门为空间执行 |
| 是否需要备份/归档 | 否（如确认无数据） |
| Owner 决策状态 | `PENDING_OWNER_DECISION` |

### C-09 `emo` 历史静态站点

| 字段 | 内容 |
|---|---|
| 项目/路径 | `/www/wwwroot/emo`（3.0M）；Nginx `emo.zokoko.cn` |
| 当前状态 | 静态文件存在；无运行容器/后端进程；访问日志 0B；证书已于 2026-11-27 过期 |
| 用途证据 | `index.html` 标题为 `Morris Electronic - 全球电子元器件现货交易平台`；`PHASE1_4_S2B_DESIGN.md` 等历史设计文档 |
| 依赖关系 | Nginx vhost 与域名配置仍存在；可能是历史品牌页面/静态资源归档；域名与证书可能需保留 |
| 预计回收资源 | 约 3.0 MB |
| 清理风险 | 低-中：可能仍有 SEO/品牌/历史展示用途；域名配置依赖 |
| 建议操作 | `REVIEW_WITH_OWNER` / `ARCHIVE_CANDIDATE`；空间收益极小，优先保留 |
| 是否需要备份/归档 | 是（归档 HTML/资源） |
| Owner 决策状态 | `PENDING_OWNER_DECISION` |

### C-10 `/www/icpdf-backup` 历史备份

| 字段 | 内容 |
|---|---|
| 项目/路径 | `/www/icpdf-backup`（1.1G） |
| 当前状态 | 2026-10-27～2026-11-01 的历史备份文件（workbench-pre-*.sqlite3 约 93MB/个、icpdf-code-2026-11-01-1050.tar.gz 133MB） |
| 用途证据 | 文件命名与时间；无 2026-11 之后更新 |
| 依赖关系 | 与 icpdfparser 历史代码/数据库相关；可能用于回滚/取证；与现有 `data/workbench.sqlite3` 存在历史关联但未校验一致性 |
| 预计回收资源 | 约 1.1 GB |
| 清理风险 | 中-高：备份是恢复手段，删除后无法回滚历史版本 |
| 建议操作 | `KEEP` / `REVIEW_WITH_OWNER`；除非 Owner 确认已完成异地归档并接受保留期限，否则不建议删除 |
| 是否需要备份/归档 | 是（清理前须异地归档） |
| Owner 决策状态 | `PENDING_OWNER_DECISION` |

### C-11 `/www/backup` 宝塔面板备份

| 字段 | 内容 |
|---|---|
| 项目/路径 | `/www/backup`（5.5G；含 `/www/backup/panel/2026-12-31.zip` 等） |
| 当前状态 | 自动每日备份持续运行（最近 2026-12-31） |
| 用途证据 | 宝塔面板备份目录结构与时间戳 |
| 依赖关系 | 多个站点/面板恢复依赖；由现有自动计划任务维护 |
| 预计回收资源 | 5.5G 名义占用，但属于运行中备份链，不建议清理 |
| 清理风险 | 高：删备份会影响灾难恢复 |
| 建议操作 | `KEEP` / `DO_NOT_TOUCH`；如需调整保留策略，另行制定备份保留制度 |
| 是否需要备份/归档 | 不适用（本身为备份） |
| Owner 决策状态 | `PENDING_OWNER_DECISION` |

### C-12 宿主 MySQL `morris` 数据目录（41G）

| 字段 | 内容 |
|---|---|
| 项目/路径 | `/www/server/data/morris`（41G）；主机 MySQL 5.7.44 |
| 当前状态 | MySQL 服务运行中；`morrishk.net` 站点日志持续活跃 |
| 用途证据 | 数据库目录名 `morris`，站点 `morrishk.net` 活跃访问；因未连接数据库/未读配置，直接业务绑定标记为 `PARTIALLY_VERIFIED` |
| 依赖关系 | 可能是 Morrishk 主站核心数据库；表结构/历史数据未读取；数据库不能按普通目录清理 |
| 预计回收资源 | 若归档/清理可释放最多 41G 量级，但属于数据库，必须以备份、归档、 Owner 批准与数据库维护工单为准 |
| 清理风险 | 极高：直接删除目录会导致数据库损坏/数据丢失 |
| 建议操作 | `DO_NOT_TOUCH`；任何空间回收须由 Owner 单独决定数据库归档、表清理或迁移方案 |
| 是否需要备份/归档 | 必须：先做逻辑/物理备份并验证可恢复 |
| Owner 决策状态 | `PENDING_OWNER_DECISION` |

### C-13 未引用的 Docker Volume `deploy_php_uploads`

| 字段 | 内容 |
|---|---|
| 项目/路径 | Docker Volume `deploy_php_uploads`（9.082MB，当前无容器引用）；`deploy_php_storage` 0B |
| 当前状态 | `docker system df -v` 显示 Links=0；可能为 tqx 旧部署遗留 |
| 用途证据 | 名称显示属于 tqx PHP 上传持久化；当前 compose 中未见引用；但不排除历史/备份用途 |
| 依赖关系 | tqx 项目相关；需确认无数据保留需求 |
| 预计回收资源 | 约 9.1 MB |
| 清理风险 | 中：可能包含历史上传数据 |
| 建议操作 | `REVIEW_WITH_OWNER` / `CLEANUP_CANDIDATE`（低优先级）；先只读查看是否存在业务文件或备份 |
| 是否需要备份/归档 | 如确认有数据，先归档 |
| Owner 决策状态 | `PENDING_OWNER_DECISION` |

### C-14 `/mnt/volume_nyc3_05` 空数据卷

| 字段 | 内容 |
|---|---|
| 项目/路径 | `/mnt/volume_nyc3_05`（100G ext4，2.1M 已用，95G 可用） |
| 当前状态 | 已挂载、几乎空；不是清理候选 |
| 用途证据 | `findmnt`/`df`；仅 `.Recycle_bin`、`lost+found` |
| 依赖关系 | 可复用为 Ds Bit PDF/Artifact 数据卷候选（需后续单独授权格式/目录/权限设计，本轮未写入） |
| 预计回收资源 | 不适用；可作为新增存储容量约 95 GB |
| 清理风险 | 无（不应清理；保留可用容量） |
| 建议操作 | `KEEP`；在 P1/P3 方案中评估直接复用或重新规划挂载点 |
| 是否需要备份/归档 | 不适用 |
| Owner 决策状态 | `PENDING_OWNER_DECISION` |

## 3. 不建议清理的项目（明确 KEEP / DO_NOT_TOUCH）

| 项目/资源 | 原因 |
|---|---|
| `tqx_2026` 及全部运行容器/Volumes | 活跃生产站点、MySQL/Redis/PHP/Queue 依赖；`.next`/`public` 被运行容器挂载 |
| `icpdfparser/data` 80G | 真实历史 PDF/解析产物/交付数据；清理风险极高 |
| `dsb-workbench` 容器/镜像/卷 | 运行中的 Ds Bit G0 冻结预备环境，`ALLOW_PARSE=0` 控制文件保持原状 |
| `morrishk.net` 与 `/www/server/data/morris` 41G | 活跃站点与高概率数据库依赖；数据库目录不可按文件清理 |
| `xgwlWebsite`、`fashionClothes`、`yxFactories` 及运行容器 | 活跃站点、共享 PHP/MySQL 依赖 |
| `/www/backup` | 自动备份链；删除影响灾难恢复 |
| `/mnt/volume_nyc3_05` | 空数据卷可复用，不应释放 |
| 现有 Nginx vhost/证书/计划任务 | 均为现有站点/运维配置，不在清理对象内 |

## 4. 回收潜力汇总（仅供 Owner 决策，未执行）

| 批次 | 内容 | 预计可回收（数量级） | 风险 |
|---|---|---:|---|
| 低争议/需确认 | `icpdfparse` 空目录 + `emo` 静态站 + 未引用 `deploy_php_uploads` | 约 12 MB 以内 | 低-中 |
| Docker 镜像清理 | C-01（仅 Owner 选定的未引用镜像） | 约 3.0 GB（系统口径 reclaimable） | 中 |
| Echo5 演示栈 | C-02 + C-03（需先归档） | Volume 约 343 MB + 独立镜像层约 1.2 GB（共享层另计） + 目录 64 MB | 中 |
| 历史备份/归档 | C-06/C-10（需先验证并异地归档） | 约 2–4 GB | 高 |
| 大数据归档（不建议本阶段） | C-05 80G / C-07 `.next` 66G / C-12 morris 41G | 名义 187G 量级，但均涉及运行依赖、真实数据或数据库，不能在本阶段执行 | 极高 |

**结论**：在不清理任何项目的前提下，现有根盘 196 GB + 数据卷 95 GB 已能满足 Ds Bit 最小生产环境存储需求；清理不是部署前置条件。若 Owner 选择方案 B，建议只对低风险项逐项批准并保留完整备份，任何数据库/真实 PDF/运行目录清理均需独立工单。
