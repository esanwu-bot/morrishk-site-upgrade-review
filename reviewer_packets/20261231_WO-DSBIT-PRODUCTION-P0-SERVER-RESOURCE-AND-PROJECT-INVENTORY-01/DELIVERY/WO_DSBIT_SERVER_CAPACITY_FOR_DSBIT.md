# Ds Bit 服务器资源容量评估

| 字段 | 内容 |
|---|---|
| 工单 | `WO-DSBIT-PRODUCTION-P0-SERVER-RESOURCE-AND-PROJECT-INVENTORY-01` v1.0 |
| 关联规划 | `WO-DSBIT-PRODUCTION-ENVIRONMENT-P0-ARCHITECTURE-AND-RESOURCE-PLAN-01`（P0） |
| 评估时间 | 2026-12-31（Asia/Shanghai） |
| 服务器 | `ubuntu-s-8vcpu-16gb-480gb-intel-nyc3-01`（`159.89.190.225`） |
| 评估边界 | 仅容量与架构可行性规划；不创建资源、不采购、不修改配置、不连接数据库 |

## 1. 现有可用资源基线

| 资源 | 总量 | 当前已用/状态 | 可用余量 | 判断 |
|---|---:|---|---:|---|
| CPU | 8 vCPU | 采样 load 13.4–18.9；`vmstat` r=25–36，us 84–85%，sy 12%，idle 1% | 约 0–1% CPU 时间未被现有负载占用（瞬时） | **紧张**；新增生产解析负载会加剧竞争 |
| 内存 | 15.6 GiB，无 Swap | used 约 7.2 GiB，available 约 8.45 GiB | 约 8.4 GiB available | 可容纳轻量栈，但无 Swap，需设限和监控 |
| 根盘 `/` | 465 GB | 269 GB used（58%） | 196 GB | 充足；但不应继续放大 PDF/Artifact 于根盘 |
| 数据卷 `/mnt/volume_nyc3_05` | 100 GB ext4 | 2.1 MB used（1%） | 95 GB | **最适合作为 Ds Bit Artifact/PDF 独立存储候选** |
| inode | 根盘 58M，已用 5% | — | 充足 | 无瓶颈 |
| Docker | 28.4.0 / Compose 2.39.2 | 14 运行 / 16 停止容器；镜像 16.26 GB，Volume 6.837 GB | 可复用 Docker 运行时，但需控制新容器资源 | 可直接部署容器化 Ds Bit；不得使用 `prune` 影响现有项目 |
| 数据库 | 主机 MySQL 5.7.44 + Docker MySQL 8.0 两实例 | 无 PostgreSQL | 无现成 PostgreSQL 可用 | 需新建独立 PostgreSQL（P3） |
| 备份 | `/www/backup` 5.5G、`/www/icpdf-backup` 1.1G、tqx/yx 自动 MySQL 备份 | 无 Ds Bit PostgreSQL 备份 | 需设计新增备份 | 必须纳入 P3/P2 |

## 2. Ds Bit 最小生产栈资源预估

> 以下为规划估算（非实测压测结果），用于判断资源量级；需在 P1/P3 实施前用实际镜像、压测和 Owner 容量目标校准。所有数值尚未创建或部署。

| 组件 | 建议最小配置 | 存储估算 | 说明 |
|---|---|---:|---|
| Ds Bit 应用（Admin + Business API + 解析调度） | 1–2 vCPU，1–2 GiB RAM，容器 CPU limit 1.0 / mem limit 1–2G（P1 细化） | 镜像/代码/日志 2–5 GB | 当前仓库为 Python/FastAPI + 既有 Admin/API 模块；无生产入口，需要 P2 建立受控入口与健康检查 |
| 生产 PostgreSQL | 1 vCPU，1–2 GiB RAM，`shared_buffers` 256–512 MB；独立数据目录与 Volume | 初始 10–20 GB，按 6 类产物元数据/产品数据增长 | 当前服务器无 PostgreSQL；建议独立容器/实例，库名（如 `dsbit_production`）与角色须 P3 方案审批后创建；不与本地 `dsbit_admin_local` 或测试库混用 |
| PDF Parser Worker | 1–2 vCPU，1–2 GiB RAM；初期并发 1（必要时 2），独立 queue/worker 容器 | 镜像/临时文件 2–5 GB | 真实 PDF 解析是 CPU/内存峰值来源；现有主机 CPU 已饱和，必须设 cgroup 限额或拆分主机 |
| Artifact/PDF 存储（六类产物） | 无需新增 CPU；使用 `/mnt/volume_nyc3_05` 95 GB 可用容量（后续单独授权挂载/目录/权限） | 初始 20–50 GB，按业务量增长；95 GB 可覆盖首期与相当一段增长 | 存储 SOURCE_PDF、DERIVED_PDF、PARSE_JSON、PARSE_PARQUET、QC_REPORT、其他结构化产物；元数据存 PostgreSQL、文件内容按 SHA-256 追溯；禁止写入现有 `icpdfparser/data` 或与真实历史数据混放 |
| 日志/健康检查/备份 | 复用 Docker logging + Nginx 反代；健康端点；PostgreSQL 每日备份 + Artifact 清单备份 | 预留 10–20 GB（日志轮转 + 备份） | 日志需设置 rotation；备份放独立位置并校验恢复；当前 `/www/backup` 5.5G 不可假定包含 Ds Bit 备份 |
| Nginx/HTTPS 入口 | 可复用现有 Nginx（新增独立 vhost/upstream，或按 Owner 安全边界另定） | 证书/配置 KB 级 | 需新增独立域名或子域；证书/ACME 自动续期；不修改现有 vhost |
| 身份认证（Keycloak/OAuth，P4） | 规划为独立服务/容器；首期最小 1 vCPU / 1–2 GiB RAM，后续按实际 | 2–5 GB | 本阶段不部署；需 Owner P4 授权；若与主栈同机，需进一步压缩资源或拆分主机 |

**最小栈合计（不含 Keycloak 时）**：约 2–4 vCPU、2.5–5 GiB RAM、30–80 GB 新增磁盘；含独立 Keycloak 时建议约 4–6 vCPU、4–8 GiB RAM、40–100 GB 新增磁盘。以上为规划上限区间，实际以 P1 镜像与压测结果收敛。

## 3. 资源缺口判断

| 资源 | 现有余量 | 最小栈预估 | 结论 |
|---|---|---|---|
| CPU | 实际可用约 0–1%（采样时饱和） | 2–6 vCPU（含 Parser/Keycloak 视方案） | **存在明显 CPU 缺口/竞争风险**：不能在不做限额、限并发或扩容的前提下保证生产稳定性 |
| 内存 | available 约 8.4 GiB，无 Swap | 2.5–5 GiB（不含 Keycloak）或 4–8 GiB（含 Keycloak） | 首期可容纳，但没有余量缓冲；需 mem limit 与 OOM 监控；若内存峰值高则不足 |
| 根盘 | 196 GB | 除 Artifact 外约 10–20 GB | 满足；但不要把 PDF/Artifact 写入根盘 |
| Artifact 存储 | 独立卷 95 GB 可用 | 首期 20–50 GB | 满足首期；增长超出 95 GB 时需扩容/外置对象存储 |
| PostgreSQL | 无实例 | 独立部署 | 需在 P3 新增（容器或云数据库）；P0 不创建 |
| 备份 | 无 Ds Bit 专属备份 | 每日全量/增量 + 保留 | 需在 P1/P3 设计并验证恢复 |

## 4. 三种资源方案

### 方案 A：不清理，直接复用现有空闲资源

**做法**：保留所有现有项目与数据；在现有服务器新增 Ds Bit 独立 Docker Compose（应用 + 独立 PostgreSQL + Parser Worker），复用本机 Nginx 新增独立 vhost；Artifact 写入 `/mnt/volume_nyc3_05`（需后续授权初始化存储目录/权限）；设置容器 CPU/内存上限、Parser 并发 1–2、日志轮转、每日 PostgreSQL 备份；不修改现有业务容器/配置。

**可行性**：
- 磁盘：196 GB 根盘 + 95 GB 独立卷，足以覆盖首期（相对需求余量约 100 GB+）。
- 内存：8.4 GiB available 可支撑最小栈（约 2.5–5 GiB 预留），但需严格限制，无 Swap 条件下需监控。
- CPU：当前 load 13–19 / 8 vCPU，**没有可靠空闲余量**；必须给新容器设置严格 CPU limit（如应用 1.0、Parser 1.0、PostgreSQL 1.0，合计不超过 3–4 vCPU 配额）且接受与现有高负载共享导致延迟抖动；若生产要求稳定（例如解析任务 SLA、并发访问），方案 A 风险偏高。

**结论**：可作为“最小可用试点/内部验证环境”，不建议未做限额与容量验证就当作高可靠生产环境；无需先清理任何项目。

### 方案 B：清理 Owner 选择的项目后部署

**做法**：在方案 A 基础上，由 Owner 从 `WO_DSBIT_SERVER_CLEANUP_CANDIDATES.md` 逐项勾选低/中风险候选并走独立授权工单；清理前完成备份/归档与复核；清理后再部署 Ds Bit 最小栈。

**可释放资源（按清单估算，均未执行）**：
- 低争议项（`deploy_php_uploads` 9.1MB、`icpdfparse` 12KB、`emo` 3MB）：约 12MB 量级，对容量几乎无影响。
- Docker 未引用镜像（C-01）：约 3.0GB（系统 reclaimable 口径）。
- Echo5 停止演示栈（C-02/C-03，需先归档）：Volume 约 343MB + 独立镜像层约 1.2GB + 目录 64MB（共享镜像层另计）。
- 历史备份归档（C-06/C-10，需先验证/异地归档）：约 2–4GB。
- **上述保守可选总和约 6–10GB**，且多为磁盘释放；不会释放 CPU，也不会释放大量内存（这些容器均已停止/无进程占用 CPU）。清理不会解决当前 CPU 核心瓶颈。
- 大数据项（`icpdfparser/data` 80G、tqx `.next` 66G、morris DB 41G）风险极高且含真实数据/运行依赖，**不建议纳入常规清理**；即便 Owner 选择归档 80G 历史数据，解决的是根盘空间而非 CPU/生产可靠性。

**结论**：若仅为“腾空间”，当前并不需要；若 Owner 希望降低历史包袱，可按清单逐项授权。清理后仍建议配合 CPU 限额/限并发，不能替代扩容或拆分。

### 方案 C：现有服务器资源不足，增加资源或拆分服务

**做法**：保留现有服务器承载当前活跃网站；为 Ds Bit 新建独立生产主机/实例（推荐与现有业务隔离）：应用 + 独立 PostgreSQL + Parser Worker + Keycloak（按阶段）；或在不拆分应用的前提下新增专用 CPU/内存实例，仅将 Parser Worker/Keycloak 放到第二实例。使用现有 `/mnt/volume_nyc3_05` 或新建独立数据卷（需评估挂载归属与跨主机可访问性），并配置独立备份/监控/日志。

**资源建议（规划）**：
- 最小拆分：新增 4 vCPU / 8 GB 主机（应用 + PostgreSQL + Parser 首期，Keycloak 另评估）或现有主机仅保留应用/DB + 独立 Parser 主机（2 vCPU / 4 GB）。
- 稳健生产：8 vCPU / 16 GB 独立主机（或等价云实例）+ 100GB 独立卷；按实际增长扩容。
- 成本估算（仅规划参考，非供应商报价，未查询云控制台/账单，购买前需 Owner 核实现价）：按同区域/同规格按需实例粗估，4 vCPU/8 GB 约 60–120 美元/月，8 vCPU/16 GB 约 120–220 美元/月；独立 100GB 块存储约 10–20 美元/月；备份/对象存储按实际另计。以上为数量级估算，不含带宽/快照/税费/预付折扣，不能作为采购依据。

**结论**：若 Owner 将 Ds Bit 定位为长期真实生产服务，建议方案 C 的独立主机或至少拆分 Parser/Keycloak；方案 A 仅适合先做受控试点；方案 B 非必要且不能解决 CPU 瓶颈。

## 5. 建议与前置条件

1. **立即可行且不产生变更**：P0/P1 可以先批准方案设计与资源配置方案；建议初版限定 Parser 并发 1、容器 CPU/内存配额、Artifact 使用 `/mnt/volume_nyc3_05`（另开工单初始化），不把 PDF 写入根盘或现有 icpdf 数据目录。
2. **P1 前需 Owner 决策**：选择方案 A（同机受控试点）或方案 C（独立主机/拆分）；确认预算与资源归属；确认是否允许复用现有 Nginx 与数据卷（涉及后续配置/挂载授权）。
3. **P2/P3 前需独立授权**：创建生产数据库、角色/ACL、迁移基线、备份策略、域名/DNS/证书、Keycloak/OAuth、Parser 生产解析启用、Morrishk Provider 切换；当前均未授权、未执行。
4. **安全边界**：不得启用 `ICEX_WORKBENCH_ALLOW_PARSE`，不得修改现有 `runs/.control/ALLOW_PARSE=0`，不得把现有 `dsb-workbench` G0 环境直接当作新生产 API 使用，不得混用本地/测试库名与生产库。

## 6. 结论

`INVENTORY_COMPLETED`。现有服务器磁盘与内存可支持 Ds Bit 最小栈的首期部署，且已有 100GB 独立数据卷可用；但 **CPU 在采样时已高度饱和**，不清理不能解决 CPU 瓶颈。推荐：
- 若 Owner 只做受控试点：采用 **方案 A**（严格 CPU/内存限额、Parser 并发 1–2、Artifact 放独立卷）；
- 若定位真实长期生产：优先 **方案 C**（独立主机或 Parser/Keycloak 拆分），避免与现有高负载站点争抢 CPU；
- **方案 B** 仅作为可选的磁盘/历史清理，不是 Ds Bit 部署的前置条件，且须逐项 Owner 批准。
