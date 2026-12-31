# WO-DSBIT-PRODUCTION-LOCAL-DEPLOYMENT-PILOT-01 v1.0（Owner 已批准）

状态：DRAFT_PENDING_OWNER_REVIEW（原工单）→ Owner 回复「批准」后授权执行
项目：Ds Bit 真实生产环境建设
阶段：Local Deployment Pilot
执行范围：Owner 本地 Windows 开发环境
执行对象：本地执行 Agent
决策人：Owner
Owner 追加输入：测试 PDF 目录 `E:\workspace\IcPdfParser\data\pdfs`

## 1. 工单目标

在 Owner 现有 Windows 开发环境中建立 Ds Bit 本地真实运行试点，验证核心服务能否使用真实 PostgreSQL 和本地文件存储协同工作。

本阶段目标：

- 建立独立的本地 Ds Bit 运行数据库。
- 验证数据库迁移和现有数据模型。
- 将已接受的 Business API v1 本地实现接入 PostgreSQL。
- 将 Ds Bit Admin 接入本地真实数据库。
- 验证 PDF Parser 的真实本地解析流程。
- 验证 Artifact 元数据和文件存储之间的对应关系。
- 验证 Parser Run 与 Document Version 的追溯关系。
- 形成可重复启动、停止和验证的本地运行方式。

本阶段不建立云端生产环境，不接收真实生产流量，不修改服务器。

## 2. 已有基础与复用要求

优先复用以下已完成工作，不重新设计或重复实现：

- Ds Bit Admin：本地 PostgreSQL 16、`dsbit_admin_local`、`dsbit_admin_app`、`dsbit_admin_owner`，已有迁移、本地集成测试、PDF 导入和 Parser 相关实现；先检查现有结构和运行状态，再决定复用或隔离。
- Business API：复用 WO-03 S2（API-01～API-04）、WO-04 Stage B（API-05、API-06、Parser Run History）、R03 Business API v1 冻结合同、WO-04 v1.0-rc2-REV1 冻结补充合同；不得改变已冻结的 API 字段、权限语义、错误结构、分页规则和可见性规则。
- 既有数据与工单材料：复用 WO-03 S1-A / S1-B1 / S1-B2 本地迁移验证结果、S1-B2 Ledger Registration、WO-03 S2、WO-04 Stage B、Stage A 和生产环境只读发现报告；历史隔离测试数据库中的合成数据不能自动作为本地运行数据库的真实业务数据。

## 3. 本地环境与数据库隔离

### 3.1 环境要求

所有实施限定在 `E:\workspace\icpdf-extractor` 及明确指定的本地 Ds Bit Admin 工作目录和本地存储目录。不得访问云服务器执行写操作；不得使用生产数据库、真实生产凭据或生产环境变量。

### 3.2 数据库要求

建立明确标识为本地试点用途的独立数据库，建议名称 `dsbit_production_pilot_local`。必须与 `dsbit_admin_local`、`dsbit_wo03_s1b1_test`、其他历史隔离测试数据库、任何生产数据库明确隔离。不得直接把历史隔离数据库改名为试点数据库。优先使用现有 PostgreSQL 16 实例，不重复安装 PostgreSQL。

### 3.3 角色和权限

先检查已有角色和数据库授权；不得因本工单自行扩展生产 ACL 设计。本阶段只允许建立本地试点所需的最小数据库身份和权限：迁移和初始化使用独立管理身份；Business API 使用独立只读运行身份；Admin 使用与实际业务需求匹配的本地身份；Parser 使用必要的本地数据写入身份。所有身份仅限本地试点数据库。禁止将数据库超级用户直接配置给长期运行的 Business API 或 Parser 服务。如果已有本地角色或权限足够，不重复创建。

## 4. 实施阶段

### L0：本地环境检查

只读检查 PostgreSQL 16 运行状态、本地 Ds Bit Admin 项目状态、Business API 源码和测试状态、PDF Parser 入口和依赖、当前数据库迁移文件和注册记录、已有本地文件存储目录、当前监听端口和服务进程。确认本地试点数据库不存在或状态明确后再继续。输出：`LOCAL_PILOT_BASELINE.md`。

### L1：数据库初始化与迁移

在独立本地试点数据库中确认基础 Schema 和迁移基线；确认 0001 等基础迁移的来源和完整性；按依赖顺序执行已批准迁移；验证 WO-03 / WO-04 所需表、列、索引、约束；验证 PBK 唯一性、格式和非空约束；验证 Document Version 与 Parser Run 的关系；验证 Artifact 六类元数据结构；验证 `is_archived`、current version 指针及历史版本关系；验证 `data_version` 更新规则。迁移必须在独立试点数据库内执行，不得修改 `dsbit_admin_local`、历史隔离数据库或其他现有数据库。如果基础迁移缺失、结构来源不明或需要修改已冻结合同，立即停止并报告，不得自行补造生产基线。输出：`LOCAL_PILOT_DATABASE_VALIDATION.md`。

### L2：Business API PostgreSQL 接入

将已接受的 API-01～API-06 和 Parser Run History 本地实现接入独立试点数据库。以 PostgreSQL Reader 替换或补充原有 Store in-memory Adapter；严格遵守 R03 与 WO-04 冻结补充合同；使用数据库实际数据，不通过合成内存对象伪造读取结果；保留 Mock/Synthetic 测试能力但不得混入真实数据库运行模式；所有数据库访问使用参数化查询；不读取合同白名单之外字段；不因数据库读取失败回退 Mock；继续执行隐藏资源不可见、权限不足、错误相关性和 fail-closed 规则；保持 API 只读，不新增业务写接口。特别验证普通 BFF 仅能读取当前有效版本、Admin 历史访问必须经过已验证 Admin BFF 身份和服务器端 allowlist、不得用前端参数伪造 Admin 身份、当前版本指针不一致时 fail-closed、Parser Run 和 Artifact 查询不能绕过产品及版本可见性约束。本地认证可使用明确标记的 Synthetic TokenVerifier 进行隔离功能测试，但必须标注 `LOCAL_SYNTHETIC_AUTH_ONLY`，不得作为真实 OAuth/Keycloak 已接入证明。输出：`LOCAL_PILOT_BUSINESS_API_VALIDATION.md`。

### L3：Ds Bit Admin 接入

将 Admin 本地应用连接到试点数据库，验证产品列表和详情、Document 与 Product 关联查询、Document Version 历史、Parser Run 历史、Artifact 元数据查询、权限和错误处理、页面刷新、分页、过滤和异常状态。Admin 继续使用独立 React + Vite SPA，不复用 Morrishk 现有 Next.js 前端。本阶段不新增未授权的业务功能，不扩展管理权限。输出：`LOCAL_PILOT_ADMIN_VALIDATION.md`。

### L4：PDF Parser 与 Artifact 本地运行

在本地试点数据库和本地文件存储上验证解析流程。仅使用 Owner 提供或明确指定的测试 PDF；不访问云端客户文件；不下载真实生产文件；不启用云服务器上的 `ALLOW_PARSE` 开关。Parser 低并发运行，默认单任务串行；明确记录 Parser Run；验证 SOURCE_PDF 和派生产物的关系；验证六类 Artifact 元数据和文件实际存在性；验证文件大小、media type、schema version、record count 等适用元数据；验证文件哈希和产物追溯关系；验证失败、重试和重复执行不会产生错误的当前版本关系；不将测试产物标记为正式业务数据；如需要真实测试 PDF 但本地没有明确授权测试文件，停止该项并报告，不自行选用客户文件。输出：`LOCAL_PILOT_PARSER_ARTIFACT_VALIDATION.md`。

### L5：端到端本地试点验证

使用本地测试数据完成 PDF → Parser Run → Artifact → PostgreSQL → Business API → Admin。至少验证：PDF 导入和来源记录、Parser Run 创建及状态记录、六类 Artifact 适用元数据登记、Document Version 和 Parser Run 关联、API-01～API-06 数据读取、Parser Run History 查询、Admin 历史页面查询、无效身份/无权限/隐藏资源/数据库故障场景、真实数据库读取失败时不回退 Mock、服务重启后数据和关联关系仍然存在。所有测试数据必须明确标识为本地试点数据。输出：`LOCAL_PILOT_END_TO_END_VALIDATION.md`。

## 5. 性能和资源限制

本阶段使用 Owner 本地工作站，不使用云服务器运行试点任务。PDF Parser 默认单任务串行；避免无界并发和批量解析；避免不必要的全表读取；检查数据库查询是否存在明显 N+1 问题；记录 CPU、内存和磁盘占用；记录单份测试 PDF 处理耗时和产物容量；不开展大规模压力测试；本地资源不足时先缩小测试数据规模，不通过提高并发强行完成。

## 6. 测试与交付标准

### 6.1 自动化测试

至少执行数据库迁移与结构验证、PostgreSQL 集成测试、API-01～API-06 契约测试、Parser Run History 测试、Admin UI 自动化测试、PDF Parser 本地测试、Artifact 文件与元数据一致性测试、端到端本地试点测试。已有测试必须复用；新增测试只覆盖真实 PostgreSQL 接入和端到端链路中的必要差异，不重复构造大规模测试框架。

### 6.2 交付报告

最终提供：`LOCAL_PILOT_BASELINE.md`、`LOCAL_PILOT_DATABASE_VALIDATION.md`、`LOCAL_PILOT_BUSINESS_API_VALIDATION.md`、`LOCAL_PILOT_ADMIN_VALIDATION.md`、`LOCAL_PILOT_PARSER_ARTIFACT_VALIDATION.md`、`LOCAL_PILOT_END_TO_END_VALIDATION.md`、`LOCAL_PILOT_EXECUTION_LOG.md`、`LOCAL_PILOT_SHA256SUMS.txt`。报告应包含实际数据库名称和迁移状态、服务运行方式和监听地址、自动化测试结果、真实 PostgreSQL 集成测试结果、Parser 和 Artifact 测试结果、关键问题和未完成事项、本地与生产环境差异、生产部署前仍需完成的事项。

## 7. 代码和交付边界

本地试点可以修改必要的业务源码，但必须限定在 Ds Bit 项目工作区；不修改已冻结合同；不修改 Morrishk 业务源码；不修改云服务器部署文件或配置；不将本地试点凭据提交 Git；不将真实文件、密钥或数据库数据提交 Git；保留已接受的 WO-03 / WO-04 实现和历史提交；不擅自扩大 API 字段或接口范围。交付完成后可在本地创建独立实现分支和提交、生成独立审核包、推送到指定的独立审核仓库分支（仅在本地交付记录和仓库目标确认无误后进行）；不创建 PR、不合并、不部署。

## 8. 明确禁止事项

本工单不授权：云服务器登录后的任何写操作；云服务器资源清理；生产数据库创建或连接；生产数据库迁移或数据导入；云端 PostgreSQL 安装；DNS、防火墙、安全组或网络配置修改；OAuth / Keycloak 生产配置；Morrishk 真实 Provider 启用；生产 PDF 解析或 Artifact 上传；生产部署、业务源码仓库 Push 或 Merge；任何未经 Owner 确认的生产数据访问。

## 9. 完成状态

最终结论选择：`LOCAL_PILOT_COMPLETED` / `LOCAL_PILOT_COMPLETED_WITH_DISCLOSURE` / `BLOCKED_DATABASE_BASELINE` / `BLOCKED_INTEGRATION` / `PARTIALLY_COMPLETED`。不得把仅启动了 API 或 Admin 描述为本地试点完成。

## 10. Owner 授权状态

Owner 已于本轮明确回复「批准」，并指定测试 PDF 目录 `E:\workspace\IcPdfParser\data\pdfs`；授权范围为本地独立试点数据库中的数据库初始化/迁移、应用接入和测试，不授权触碰云服务器和真实生产环境。
