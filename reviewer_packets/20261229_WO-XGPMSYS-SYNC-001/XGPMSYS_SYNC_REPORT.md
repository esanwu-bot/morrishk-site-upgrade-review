# WO-XGPMSYS-SYNC-001 完成报告

| 项 | 嵌入值 |
|---|---|
| 任务 | `WO-XGPMSYS-SYNC-001` 现状同步 |
| 执行方 | ZCode Handler（通过 xgPmSys 本地 API） |
| Owner 最终确认 | `PENDING` |
| Gemini 独立复核 | `PENDING`（本会话无 Gemini 通道，已备复核包） |
| 导入历史工单 | 38 条（识别 52 个编号/编号组，排除 14 个） |
| 功能点 | 128 / 128 条纳入本次同步规则评估 |

## 1. 128 个功能点的最新状态及变化

### 1.1 状态分布（同步前 → 同步后）

| 模块 | 未实现 | 开发中 | 待测试 | 已实现 | 已验收 | 暂停 | 合计 |
|---|---|---|---|---|---|---|---|
| Morrishk 独立站 | 21 → 6 | 2 → 8 | 6 → 6 | 4 → 13 | 0 → 0 | 1 → 1 | 34 |
| Ds Bit | 25 → 8 | 8 → 11 | 7 → 17 | 3 → 7 | 0 → 0 | 3 → 3 | 46 |
| Morrishk-Ds Bit 对接 | 35 → 17 | 0 → 13 | 4 → 6 | 0 → 3 | 0 → 0 | 9 → 9 | 48 |
| **合计** | **81 → 31** | **10 → 32** | **17 → 29** | **7 → 23** | **0 → 0** | **13 → 13** | **128** |

状态发生变化的功能点：**58** 条；未变化：**70** 条。

### 1.2 状态变化明细

| 功能码 | 功能 | 原始状态（source_status，未改动） | 同步前 | 同步后 | 关联工单 | 变化依据 |
|---|---|---|---|---|---|---|
| M-001 | 首页 | 待现场核验 | 待测试 | 已实现 | WO-MORRISHK-SITE-FOUNDATION-01 | WO-XGPMSYS-SYNC-001（2026-12-29）。实现评估：IMPLEMENTED_TESTED。关联工单：WO-MORRISHK-SITE-FOUNDATION-01。证据：frontend/src/app/[locale]/page.tsx（首页，Mock Recommended parts/LM358DR）@ fd25ab5 与 main 测试：NOT_RERUN：FOUNDATION-01 AC-01 记录 E2E mock 4/4 含首页断言；本地合成。未复跑（本轮未复跑（NOT_RERUN）） 基线描述核对：一致（“待现场核验”）：NO_ONSITE_VERIFICATION_RECORD_IN_SEARCHED_SCOPE |
| M-003 | 响应式布局 | 待现场核验 | 待测试 | 已实现 | WO-MORRISHK-SITE-FOUNDATION-01 | WO-XGPMSYS-SYNC-001（2026-12-29）。实现评估：IMPLEMENTED_TESTED。关联工单：WO-MORRISHK-SITE-FOUNDATION-01。证据：响应式布局实现于 frontend/src/app 全局样式；无独立文件级证据 测试：NOT_RERUN：FOUNDATION-01 AC-20 记录 CDP 设备仿真 360/768/1280 共 12 张截图（evidence/screenshots，随审核包提交），scrollWidth===innerWidth 无横向溢出（本轮未复跑（NOT_RERUN）） 基线描述核对：一致（“待现场核验”）：NO_ONSITE_VERIFICATION_RECORD_IN_SEARCHED_SCOPE 备注：截图为本地合成数据页面。 |
| M-004 | SEO基础 | 待核验 | 未实现 | 已实现 | WO-MORRISHK-SITE-FOUNDATION-01 | WO-XGPMSYS-SYNC-001（2026-12-29）。实现评估：IMPLEMENTED_TESTED。关联工单：WO-MORRISHK-SITE-FOUNDATION-01。证据：d80491b canonical/OG/Product JSON-LD、25afffb robots meta/noindex（in main via a403d7e）；frontend/src/app/robots.ts、sitemap.ts、sitemap.test.ts @ main；d740112 sitemap.xml .html 后缀路由修复（仅在 fix/morrishk-v1-runtime-defects，NOT in main） 测试：NOT_RERUN：sitemap.test.ts 在库；FOUNDATION-01 AC-06 记录 sitemap/JSON-LD 公开过滤断言（本轮未复跑（NOT_RERUN）） 基线描述核对：一致（“待核验”）：NO_ONSITE_VERIFICATION_RECORD_IN_SEARCHED_SCOPE；17_morrishk_seo_solution_design 为 SEO 方案设计轮 备注：d740112 修复未并入 main。 |
| M-005 | 404/错误页 | 待核验 | 未实现 | 已实现 | WO-MORRISHK-SITE-FOUNDATION-01 | WO-XGPMSYS-SYNC-001（2026-12-29）。实现评估：IMPLEMENTED_TESTED。关联工单：WO-MORRISHK-SITE-FOUNDATION-01。证据：frontend/src/app/[locale]/not-found.tsx @ fd25ab5/main；旧站 404.html @ 0146cee/main；Next loading 边界修复保证未批准详情返回真实 404（ACCEPTANCE_REPORT §3.3） 测试：NOT_RERUN：FOUNDATION-01 E2E 记录 5 个未批准 MPN 全部 HTTP 404（本轮未复跑（NOT_RERUN）） 基线描述核对：一致（“待核验”）：NO_ONSITE_VERIFICATION_RECORD_IN_SEARCHED_SCOPE |
| M-006 | 缓存与性能 | 有短缓存架构决策 | 未实现 | 待测试 | WO-MORRISHK-SITE-FOUNDATION-04, WO-MORRISHK-SITE-FOUNDATION-01 | WO-XGPMSYS-SYNC-001（2026-12-29）。实现评估：IMPLEMENTED_TESTED。关联工单：WO-MORRISHK-SITE-FOUNDATION-01, WO-MORRISHK-SITE-FOUNDATION-04。证据：service/products/FileProductCache.php（TTL、single-flight、持有式 flock）@ fd25ab5；Owner 决策 OD-WPA-02 Mode R（实时拉取+短期缓存）OWNER_SIGNED @ 1630379/2c59ddb 测试：NOT_RERUN：FOUNDATION-01 AC-16 记录缓存安全测试（异常/未批准不缓存、TTL 到期物理删除、无 stale-if-error、cache_status hit/miss/bypass）（本轮未复跑（NOT_RERUN）） 基线描述核对：一致（“有短缓存架构决策”）：Mode R 决策与短缓存实现均有记录 状态口径：短缓存（TTL、失效、单飞互斥）已实现并有测试记录；页面性能与撤回传播 SLA 未见验证记录（OD-WPA-12 待签） 备注：F-02 修正后锁语义为执行生命周期持有式 flock；单机限定披露。 |
| M-101 | 产品列表 | 有既定开发方向，现场待核验 | 未实现 | 已实现 | WO-WEB-PRODUCT-QUERY-LOCAL-01, WO-MORRISHK-SITE-FOUNDATION-01 | WO-XGPMSYS-SYNC-001（2026-12-29）。实现评估：IMPLEMENTED_TESTED。关联工单：WO-MORRISHK-SITE-FOUNDATION-01, WO-WEB-PRODUCT-QUERY-LOCAL-01。证据：frontend/src/app/[locale]/products/(catalog)/page.tsx @ fd25ab5；controllers/api/v1/ProductQueryController.php actionIndex @ 3283f66；ModelController/SearchController @ fd25ab5 测试：NOT_RERUN：Codeception mockapi OK（FOUNDATION-01 57/1323；local01 R1 69/1850）+ E2E real 50 passed 记录（本轮未复跑（NOT_RERUN）） 基线描述核对：一致（“有既定开发方向，现场待核验”）：NO_ONSITE_VERIFICATION_RECORD_IN_SEARCHED_SCOPE |
| M-102 | 产品详情 | 有既定开发方向，现场待核验 | 未实现 | 已实现 | WO-WEB-PRODUCT-QUERY-LOCAL-01, WO-MORRISHK-SITE-FOUNDATION-01 | WO-XGPMSYS-SYNC-001（2026-12-29）。实现评估：IMPLEMENTED_TESTED。关联工单：WO-MORRISHK-SITE-FOUNDATION-01, WO-WEB-PRODUCT-QUERY-LOCAL-01。证据：frontend/src/app/[locale]/products/[mpn]/page.tsx @ fd25ab5；ProductQueryController actionDetail(key) @ 3283f66；ModelController 详情 @ fd25ab5 测试：NOT_RERUN：AC-05/07/08/09 详情断言（rev-synth-1.0、JSON-LD、404、可选字段）记录在案（本轮未复跑（NOT_RERUN）） 基线描述核对：一致（“有既定开发方向，现场待核验”）：NO_ONSITE_VERIFICATION_RECORD_IN_SEARCHED_SCOPE |
| M-103 | 关键词搜索 | 待现场核验 | 待测试 | 已实现 | WO-WEB-PRODUCT-QUERY-LOCAL-01, WO-MORRISHK-SITE-FOUNDATION-01 | WO-XGPMSYS-SYNC-001（2026-12-29）。实现评估：IMPLEMENTED_TESTED。关联工单：WO-MORRISHK-SITE-FOUNDATION-01, WO-WEB-PRODUCT-QUERY-LOCAL-01。证据：frontend/src/app/[locale]/search/page.tsx @ fd25ab5；ProductQueryService/ProductQueryProvider @ 3283f66 测试：NOT_RERUN：AC-10 空结果 200 空态、AC-11 Provider 异常 503 记录在案（本轮未复跑（NOT_RERUN）） 基线描述核对：一致（“待现场核验”）：NO_ONSITE_VERIFICATION_RECORD_IN_SEARCHED_SCOPE |
| M-104 | 分类/筛选 | 分类 API 首版曾整体下线 | 未实现 | 开发中 | WO-MORRISHK-SITE-FOUNDATION-03, WO-MORRISHK-SITE-FOUNDATION-04, WO-MORRISHK-ADMIN-02 | WO-XGPMSYS-SYNC-001（2026-12-29）。实现评估：PARTIAL。关联工单：WO-MORRISHK-ADMIN-02, WO-MORRISHK-SITE-FOUNDATION-03, WO-MORRISHK-SITE-FOUNDATION-04。证据：OD-WPA-04 方案 B“首版整体下线分类维度”OWNER_SIGNED @ 2c59ddb；旧 mock 分类页 categories/[slug]/page.tsx（session-c 演示）@ main；admin 只读筛选 BigCat/SmallCat @ 88ca9ef（STAGE2B UI 截图） 测试：NOT_RERUN：Stage 2-B 集成测试 64 passed 含筛选（STAGE2B_TEST_stage2b_readonly_integration.log 记录）（本轮未复跑（NOT_RERUN）） 基线描述核对：一致（“分类 API 首版曾整体下线”）：与 OD-WPA-04 签署记录一致 备注：真实分类 API 未实现属决策下线而非缺陷；EC-DSB-13 外部确认未发送。 |
| M-105 | 产品排序 | 待核验 | 未实现 | 开发中 | WO-MORRISHK-SITE-FOUNDATION-04 | WO-XGPMSYS-SYNC-001（2026-12-29）。实现评估：PARTIAL。关联工单：WO-MORRISHK-SITE-FOUNDATION-04。证据：OD-WPA-04 Owner 指令“上游默认排序…对外 limit 最大 50、不透明 cursor 安全透传”OWNER_SIGNED @ 2c59ddb；排序实现代码未在检索范围单独定位 测试：NOT_FOUND_IN_SEARCHED_SCOPE（本轮未复跑（NOT_RERUN）） 基线描述核对：无法核实（“待核验”）：决策记录在案，实现证据未定位 |
| M-106 | 图片展示 | 待核验 | 未实现 | 待测试 | WO-WEB-PRODUCT-QUERY-LOCAL-01, WO-MORRISHK-SITE-FOUNDATION-01 | WO-XGPMSYS-SYNC-001（2026-12-29）。实现评估：IMPLEMENTED_UNVERIFIED。关联工单：WO-MORRISHK-SITE-FOUNDATION-01, WO-WEB-PRODUCT-QUERY-LOCAL-01。证据：Mock 图片链路与占位（AC-09：“No image available”）；MockProductQueryFixtures/ModelSummary @ 3283f66、fd25ab5 测试：NOT_RERUN：AC-09 记录 SYN-005 document_version=null 占位断言（本轮未复跑（NOT_RERUN）） 基线描述核对：一致（“待核验”）：NO_ONSITE_VERIFICATION_RECORD_IN_SEARCHED_SCOPE |
| M-107 | PDF/资料展示 | 待核验 | 未实现 | 开发中 | WO-MORRISHK-SITE-FOUNDATION-03, WO-MORRISHK-SITE-FOUNDATION-01 | WO-XGPMSYS-SYNC-001（2026-12-29）。实现评估：PARTIAL。关联工单：WO-MORRISHK-SITE-FOUNDATION-01, WO-MORRISHK-SITE-FOUNDATION-03。证据：docs/implementation/WO-MORRISHK-SITE-FOUNDATION-01/SYNTHETIC_PUBLICATION_POLICY.md @ fd25ab5；MockProductQueryFixtures documents/datasheet 合成条目 @ 3283f66；公开出口不含 document_id（AC-06/AC-13） 测试：NOT_RERUN：AC-06 记录 DOM/raw 不含 document_id 断言（本轮未复跑（NOT_RERUN）） 基线描述核对：一致（“待核验”）：仅合成资料展示；真实获准资料发布规则未定（OD-WPA-09 待签） |
| M-108 | 产品状态展示 | 受 Ds Bit 发布状态约束 | 未实现 | 已实现 | WO-MORRISHK-SITE-FOUNDATION-04, WO-MORRISHK-SITE-FOUNDATION-01 | WO-XGPMSYS-SYNC-001（2026-12-29）。实现评估：IMPLEMENTED_TESTED。关联工单：WO-MORRISHK-SITE-FOUNDATION-01, WO-MORRISHK-SITE-FOUNDATION-04。证据：service/products/IdentityAdmissibilityPolicy.php、DsBitIdentitySnapshot.php（严格校验、拒绝 lifecycle_status）@ fd25ab5；发布过滤（SYN-002/003/004/011/012 不可见） 测试：NOT_RERUN：AC-06/AC-07/AC-08 记录在案（本轮未复跑（NOT_RERUN）） 基线描述核对：一致（“受 Ds Bit 发布状态约束”）：合成层已实现 CONFIRMED/uid/pbk1 双确认过滤；真实上游约束未联验 |
| M-201 | 询价/联系表单 | 待确认 | 未实现 | 开发中 | WO-MORRISHK-SITE-FOUNDATION-01 | WO-XGPMSYS-SYNC-001（2026-12-29）。实现评估：IMPLEMENTED_TESTED。关联工单：WO-MORRISHK-SITE-FOUNDATION-01。证据：frontend/src/app/[locale]/rfq/page.tsx（多行 RFQ，7cbe382a）@ main；controllers/api/v1/InquiryController.php + MockInquiryService/CacheInquiryStore（201/200/409 幂等合同）@ fd25ab5 测试：NOT_RERUN：AC-19 记录 201/200/409 合同、5 进程并发测试；本地合成，不发邮件、不落真实商机（本轮未复跑（NOT_RERUN）） 基线描述核对：一致（“待确认”）：实现存在于本地合成闭环；是否纳入合同范围未见 Owner 确认记录 状态口径：询价 API 与页面仅存在于本地合成闭环（不发邮件、不落真实商机），且是否纳入合同待确认 |
| M-204 | 多语言 | 范围待确认 | 未实现 | 已实现 | WO-MORRISHK-SITE-FOUNDATION-01 | WO-XGPMSYS-SYNC-001（2026-12-29）。实现评估：IMPLEMENTED_TESTED。关联工单：WO-MORRISHK-SITE-FOUNDATION-01。证据：frontend/src/messages/{de,en,es,id,ja}.json 五语种 @ main；frontend/src/i18n/locales 测试：NOT_RERUN：AC-19 记录 locales.test.ts 19 tests 通过、德语详情页 E2E 200（本轮未复跑（NOT_RERUN）） 基线描述核对：一致（“范围待确认”）：五语种已实现；最终语言范围待 Owner 确认（总规划 R4.1 仅更新 P5 语言状态为已确定） |
| M-205 | 内容管理 | 待确认 | 未实现 | 开发中 | WO-MORRISHK-ADMIN-02 | WO-XGPMSYS-SYNC-001（2026-12-29）。实现评估：PARTIAL。关联工单：WO-MORRISHK-ADMIN-02。证据：旧站内容管理存在（main modules/ejadmin News/Info/Help/Ad controllers）；新 admin/ SPA 仅 Dashboard+Product 页（058d4c3），无首页/公司介绍/新闻内容维护 测试：NOT_FOUND_IN_SEARCHED_SCOPE（新平台范围）（本轮未复跑（NOT_RERUN）） 基线描述核对：一致（“待确认”） |
| M-306 | 操作记录 | 编辑接入 R4；新增仍为 legacy JSONL | 未实现 | 待测试 | WO-MORRISHK-ADMIN-02 | WO-XGPMSYS-SYNC-001（2026-12-29）。实现评估：IMPLEMENTED_UNVERIFIED。关联工单：WO-MORRISHK-ADMIN-02。证据：ab7acbc components/admin/ProductWriteService.php docblock“编辑路径接入 R4 审计协调机制（F-01）：…提交前写入 pending_commit，提交后写入 committed”；AdminAuditLogger.php 仍写 runtime/product_operations.jsonl（legacy，create 路径 recordProductOperation）；readiness PersistenceHelper/AuditGate/AuditRecovery @ 12d82c7/19d9b86 测试：NOT_RERUN：readiness R01–R10 审计/恢复测试 PASS（READINESS_AND_TEST_REPORT logs）；stage2c 写入审计结果成文记录未找到（本轮未复跑（NOT_RERUN）） 基线描述核对：一致（“编辑接入 R4；新增仍为 legacy JSONL”）：与 ab7acbc 代码结构一致 |
| M-403 | 日志与告警 | 待核验 | 未实现 | 开发中 | WO-MORRISHK-ADMIN-02, WO-MORRISHK-SITE-FOUNDATION-01 | WO-XGPMSYS-SYNC-001（2026-12-29）。实现评估：PARTIAL。关联工单：WO-MORRISHK-ADMIN-02, WO-MORRISHK-SITE-FOUNDATION-01。证据：request_id/correlation_id 日志关联与白名单字段 @ fd25ab5（AC-17）；audit.jsonl 审计 @ 12d82c7；告警机制未发现 测试：NOT_RERUN：AC-17 记录日志断言（不含敏感值）（本轮未复跑（NOT_RERUN）） 基线描述核对：一致（“待核验”） |
| D-004 | PDF 元数据/页数读取 | 部分解析流程已实现 | 开发中 | 待测试 | WO-DSB-ADMIN-PARSER-RUN-AND-REVIEW-01, WO-DSB-PDF-STAGE-B1-SINGLE-PDF-E2E-VALIDATION-01 | WO-XGPMSYS-SYNC-001（2026-12-29）。实现评估：IMPLEMENTED_TESTED（本地真实解析，单 PDF）。关联工单：WO-DSB-ADMIN-PARSER-RUN-AND-REVIEW-01, WO-DSB-PDF-STAGE-B1-SINGLE-PDF-E2E-VALIDATION-01。证据：icpdf.parser.pipeline.parse_pdf 真实调用（V101：21 页、14 表、1448 candidates；a97fda1 admin parser_runner 集成）；admin validate_pdf_bytes 文件头尾校验 测试：Stage B-1 Run 证据（b1-20261227T014629-048ccb）与 PARSER-RUN ar-20261228T065201-18149555；stage_b1 测试 15 passed。NOT_RERUN（本轮未复跑（NOT_RERUN）） 基线描述核对：一致（"部分解析流程已实现"） 状态口径：解析真实调用有测试记录；交付工单 Stage B-1 的 Owner 验收原文未找到、PARSER-RUN 待复核 备注：元数据含页数/大小/哈希；类型校验仅 PDF 头尾字节 |
| D-005 | 重复文件识别 | 待核验 | 未实现 | 开发中 | WO-DSB-ADMIN-03, WO-DSB-ADMIN-PDF-INGESTION-T2-IMPLEMENTATION-01 | WO-XGPMSYS-SYNC-001（2026-12-29）。实现评估：PARTIAL（指纹告警/相似阻断有；专用 SHA-256 去重拒绝语义待核验）。关联工单：WO-DSB-ADMIN-03, WO-DSB-ADMIN-PDF-INGESTION-T2-IMPLEMENTATION-01。证据：service.py 文件指纹重复告警（file_sha256 跨文档比对）与相似 MPN 重复阻断（allow_similar_duplicate 开关）；同哈希重复 PDF 明确未纳入六类产物（T2-R1 排除项） 测试：无专门重复识别测试记录在已读证据中。NOT_RERUN（本轮未复跑（NOT_RERUN）） 基线描述核对：一致（"待核验"） 备注：不误覆盖：hard-link 原子写不覆盖既有文件 |
| D-006 | 导入失败/隔离 | 已有隔离候选机制 | 待测试 | 已实现 | WO-DSB-ADMIN-PDF-INGESTION-T2-IMPLEMENTATION-01, WO-DSB-PDF-STAGE-B1-SINGLE-PDF-E2E-VALIDATION-01 | WO-XGPMSYS-SYNC-001（2026-12-29）。实现评估：IMPLEMENTED_TESTED（本地合成）。关联工单：WO-DSB-ADMIN-PDF-INGESTION-T2-IMPLEMENTATION-01, WO-DSB-PDF-STAGE-B1-SINGLE-PDF-E2E-VALIDATION-01。证据：Stage B-1 失败路径（raw/parse/eval/parquet/duckdb FAIL→Manifest FAILED）；admin 失败导入回滚并仅清理本次创建文件（.staging）；隔离候选（quarantined）与人工处理状态（REJECTED/DEFERRED） 测试：9 类失败路径测试通过（VALIDATION_REPORT §2）；T2-R1 失败补偿 PG 用例。NOT_RERUN（本轮未复跑（NOT_RERUN）） 基线描述核对：一致（"已有隔离候选机制"） 备注：重试语义在 PARSER-RUN-AND-REVIEW-01 审核重点中出现（重试与人工处理状态语义） |
| D-104 | PARSE_JSON | 纳入 R1 六类追溯范围 | 未实现 | 待测试 | WO-DSB-ADMIN-PDF-INGESTION-T2-IMPLEMENTATION-01, WO-DSB-PDF-STAGE-B1-SINGLE-PDF-E2E-VALIDATION-01 | WO-XGPMSYS-SYNC-001（2026-12-29）。实现评估：IMPLEMENTED_UNVERIFIED（登记/校验本地实测；schema 版本字段为 Run 级）。关联工单：WO-DSB-ADMIN-PDF-INGESTION-T2-IMPLEMENTATION-01, WO-DSB-PDF-STAGE-B1-SINGLE-PDF-E2E-VALIDATION-01。证据：PARSE_JSON 产物类型登记（enums.py + 0002 迁移 + v_artifact_trace）；Stage B-1 产出 document/tables/candidates/product JSON 测试：V101 产物校验（artifact_verification.json 22 行）。NOT_RERUN（本轮未复跑（NOT_RERUN）） 基线描述核对：一致（"纳入 R1 六类追溯范围"） |
| D-105 | PARSE_PARQUET | 纳入 R1 六类追溯范围 | 未实现 | 已实现 | WO-DSB-ADMIN-PDF-INGESTION-T2-IMPLEMENTATION-01, WO-DSB-PDF-STAGE-B1-SINGLE-PDF-E2E-VALIDATION-01 | WO-XGPMSYS-SYNC-001（2026-12-29）。实现评估：IMPLEMENTED_TESTED（本地单 run）。关联工单：WO-DSB-ADMIN-PDF-INGESTION-T2-IMPLEMENTATION-01, WO-DSB-PDF-STAGE-B1-SINGLE-PDF-E2E-VALIDATION-01。证据：PARSE_PARQUET 登记 + Parquet footer 行数读取（read_parquet_num_rows）；Stage B-1 lake/parameters.parquet、candidates.parquet 测试：Stage B-1 E2E 测试覆盖 Parquet 写入与 DuckDB 读取；footer 校验测试。NOT_RERUN（本轮未复跑（NOT_RERUN）） 基线描述核对：一致 |
| D-106 | PARSE_REPORT | 纳入 R1 六类追溯范围 | 未实现 | 待测试 | WO-DSB-ADMIN-PDF-INGESTION-T2-IMPLEMENTATION-01, WO-DSB-PDF-STAGE-B1-SINGLE-PDF-E2E-VALIDATION-01 | WO-XGPMSYS-SYNC-001（2026-12-29）。实现评估：IMPLEMENTED_UNVERIFIED（口径注意：清单称 PARSE_REPORT，实现为 QC_REPORT）。关联工单：WO-DSB-ADMIN-PDF-INGESTION-T2-IMPLEMENTATION-01, WO-DSB-PDF-STAGE-B1-SINGLE-PDF-E2E-VALIDATION-01。证据：实现侧对应产物类型为 QC_REPORT（enums.py 六类之一）；Stage B-1 eval/qc_report.json（PASS_WITH_WARNINGS 保留原值） 测试：QC 状态在失败路径测试中验证（QC FAIL→Manifest FAILED）。NOT_RERUN（本轮未复跑（NOT_RERUN）） 基线描述核对：基本一致（名称口径差异：清单 PARSE_REPORT vs 实现 QC_REPORT） |
| D-107 | EVIDENCE_JSON | 纳入 R1 六类追溯范围 | 未实现 | 已实现 | WO-DSB-ADMIN-PDF-INGESTION-T2-IMPLEMENTATION-01, WO-DSB-PDF-STAGE-B1-SINGLE-PDF-E2E-VALIDATION-01 | WO-XGPMSYS-SYNC-001（2026-12-29）。实现评估：IMPLEMENTED_TESTED（单 PDF 本地）；六类产物枚举中无独立 EVIDENCE_JSON 类型，追溯经 evidence_manifests 实现。关联工单：WO-DSB-ADMIN-PDF-INGESTION-T2-IMPLEMENTATION-01, WO-DSB-PDF-STAGE-B1-SINGLE-PDF-E2E-VALIDATION-01。证据：Stage B-1 evidence/evidence.json（1448 条，页码/bbox/table/row/cell ID/document_sha256/截图引用）；admin 侧 evidence_manifests 表 + v_parser_run_evidence 视图 测试：missing_evidence=0、candidate_evidence_links=1448（Run 证据）；tools/validate_evidence.py。NOT_RERUN（本轮未复跑（NOT_RERUN）） 基线描述核对：一致（追溯范围已覆盖；注意枚举口径） |
| D-108 | 六类产物登记/存储/读取/校验/追溯 | 已有 R1/T2 阶段性交付，完整生命周期待逐项验收 | 开发中 | 待测试 | WO-DSB-ADMIN-PDF-INGESTION-T2-IMPLEMENTATION-01 | WO-XGPMSYS-SYNC-001（2026-12-29）。实现评估：IMPLEMENTED_UNVERIFIED（R1 阶段交付；完整生命周期——更新/删除/重解析场景未验收）。关联工单：WO-DSB-ADMIN-PDF-INGESTION-T2-IMPLEMENTATION-01。证据：六类产物登记/存储/读取/校验/trace（POST /api/admin/stage-b1/import、artifact_verification、v_artifact_trace） 测试：97 passed（T2-R1）；22 行 VERIFIED。NOT_RERUN（本轮未复跑（NOT_RERUN）） 基线描述核对：一致（边界声明 3：阶段性交付，不代表全生命周期验收） 备注：document_artifacts app 仍保留 UPDATE 权限（披露 2） |
| D-109 | run_id / manifest | 部分已有 | 开发中 | 已实现 | WO-DSB-ADMIN-PDF-INGESTION-T2-IMPLEMENTATION-01, WO-DSB-ADMIN-PARSER-RUN-AND-REVIEW-01, WO-DSB-PDF-STAGE-B1-SINGLE-PDF-E2E-VALIDATION-01 | WO-XGPMSYS-SYNC-001（2026-12-29）。实现评估：IMPLEMENTED_TESTED（本地）。关联工单：WO-DSB-ADMIN-PARSER-RUN-AND-REVIEW-01, WO-DSB-ADMIN-PDF-INGESTION-T2-IMPLEMENTATION-01, WO-DSB-PDF-STAGE-B1-SINGLE-PDF-E2E-VALIDATION-01。证据：run_manifest.json（Stage B-1）+ parser_runs 表 + RUN_MANIFEST 产物类型；同 Run ID 拒绝覆盖 测试：Stage B-1 测试断言输入未变与 Run ID 唯一。NOT_RERUN（本轮未复跑（NOT_RERUN）） 基线描述核对：一致（"部分已有"——输入输出清单以 Manifest 形式存在） |
| D-110 | 断点恢复/重试 | 有设计方向，实际覆盖待核验 | 未实现 | 开发中 | WO-DSB-PDF-STAGE-B1-SINGLE-PDF-E2E-VALIDATION-01 | WO-XGPMSYS-SYNC-001（2026-12-29）。实现评估：PARTIAL（失败安全与防污染有；断点恢复未实现）。关联工单：WO-DSB-PDF-STAGE-B1-SINGLE-PDF-E2E-VALIDATION-01。证据：失败路径可识别可定位（9 类失败测试）；同 Run ID 拒绝覆盖防污染；未见断点续跑/检查点恢复实现 测试：失败路径测试通过；无恢复续跑测试。NOT_RERUN（本轮未复跑（NOT_RERUN）） 基线描述核对：一致（"有设计方向，实际覆盖待核验"） |
| D-201 | 产品身份归一化 | 有既定方向 | 未实现 | 开发中 | WO-DSB-ADMIN-01, WO-WP-04-PRODUCT-READ-FUNCTIONAL-INTEGRATION | WO-XGPMSYS-SYNC-001（2026-12-29）。实现评估：PARTIAL（规则存在且 tested 于本地；跨源归一一致性/normalizer 版本治理未完整验收）。关联工单：WO-DSB-ADMIN-01, WO-WP-04-PRODUCT-READ-FUNCTIONAL-INTEGRATION。证据：解析域模型 requested vs normalized MPN 分离（src/icpdf/domain）；admin identity 工作流（CONFIRMED/PENDING、不自动合并，OD-DSB-ADMIN-03 决策：不引入自动低置信度判定）；Layer1 product_identities 表 测试：域模型测试（Phase 0/1 系列）；WP-04 identity_status 矩阵测试（brand/mpn 独立状态）。NOT_RERUN（本轮未复跑（NOT_RERUN）） 基线描述核对：一致（"有既定方向"） 备注：normalizer_version 字段存在于 v3 响应 |
| D-203 | Evidence/BBox 定位 | 有单 PDF 追溯方向 | 未实现 | 待测试 | WO-DSB-PDF-STAGE-B1-SINGLE-PDF-E2E-VALIDATION-01 | WO-XGPMSYS-SYNC-001（2026-12-29）。实现评估：IMPLEMENTED_TESTED（单 PDF 本地）。关联工单：WO-DSB-PDF-STAGE-B1-SINGLE-PDF-E2E-VALIDATION-01。证据：Evidence JSON：页码/bbox/table/row/cell/document_sha256/截图引用；1448/1448 有效链接；admin v_parser_run_evidence 视图 测试：Run 证据 missing_evidence=0；validate_evidence.py 校验。NOT_RERUN（本轮未复跑（NOT_RERUN）） 基线描述核对：一致（"有单 PDF 追溯方向"——已超出方向，有实测） 状态口径：Evidence JSON 1448/1448 可追溯有实测；仅 Stage B-1 交付，Owner 验收原文未找到 |
| D-206 | 人工复核/纠错 | 实际 Admin 能力待核验 | 未实现 | 待测试 | WO-DSB-ADMIN-PARSER-RUN-AND-REVIEW-01 | WO-XGPMSYS-SYNC-001（2026-12-29）。实现评估：IMPLEMENTED_UNVERIFIED（工单审核中）。关联工单：WO-DSB-ADMIN-PARSER-RUN-AND-REVIEW-01。证据：admin 候选人工审核（CONFIRMED/REJECTED/DEFERRED）+ 审计；修订不覆盖原始证据（evidence 不可变链接；原始解析产物只读校验） 测试：test_parser_run_review*.py（包内自述，待独立复核）。NOT_RERUN（本轮未复跑（NOT_RERUN）） 基线描述核对：一致（"实际 Admin 能力待核验"——能力已实现但未验收） |
| D-207 | 版本管理 | 有版本化方向 | 未实现 | 开发中 | WO-DSB-ADMIN-03, WO-DSB-ADMIN-PDF-10-DOCUMENTS-INGESTION-01 | WO-XGPMSYS-SYNC-001（2026-12-29）。实现评估：PARTIAL（版本化方向已落地数据模型；变更历史完整性待核验）。关联工单：WO-DSB-ADMIN-03, WO-DSB-ADMIN-PDF-10-DOCUMENTS-INGESTION-01。证据：document_versions（version_state）+ normalizer_version + 解析产物版本（parser_version 0.1.0-phase1、Run Manifest） 测试：WP-04/R1 测试覆盖版本字段；无专门变更历史审计验收。NOT_RERUN（本轮未复跑（NOT_RERUN）） 基线描述核对：一致（"有版本化方向"） |
| D-303 | PDF 导入管理 | 有 T2/R1 相关交付 | 未实现 | 待测试 | WO-DSB-ADMIN-03, WO-DSB-ADMIN-PDF-INGESTION-T2-IMPLEMENTATION-01, WO-DSB-ADMIN-PARSER-RUN-AND-REVIEW-01 | WO-XGPMSYS-SYNC-001（2026-12-29）。实现评估：IMPLEMENTED_UNVERIFIED（PARSER-RUN 工单尚在审核）。关联工单：WO-DSB-ADMIN-03, WO-DSB-ADMIN-PARSER-RUN-AND-REVIEW-01, WO-DSB-ADMIN-PDF-INGESTION-T2-IMPLEMENTATION-01。证据：SOURCE_PDF 上传表单 + Stage B-1 固定包导入表单 + parser run 触发（89259ba、a97fda1） 测试：T2-R1/PARSER-RUN 测试与真实 Run 证据。NOT_RERUN（本轮未复跑（NOT_RERUN）） 基线描述核对：一致（"有 T2/R1 相关交付"） |
| D-304 | 解析运行记录 | 部分实现 | 开发中 | 待测试 | WO-DSB-ADMIN-PARSER-RUN-AND-REVIEW-01 | WO-XGPMSYS-SYNC-001（2026-12-29）。实现评估：IMPLEMENTED_UNVERIFIED。关联工单：WO-DSB-ADMIN-PARSER-RUN-AND-REVIEW-01。证据：parser_runs 表 + Admin 解析运行页面（a97fda1：run_id、状态、耗时、错误） 测试：test_parser_run_review*.py（待独立复核）。NOT_RERUN（本轮未复跑（NOT_RERUN）） 基线描述核对：一致（"部分实现"） |
| D-308 | 审计/操作记录 | 完整度待核验 | 未实现 | 开发中 | WO-DSB-ADMIN-03, WO-DSB-ADMIN-PDF-10-DOCUMENTS-INGESTION-01, WP-06-01, WO-WP-06-01-IMPLEMENTATION-01, WP-06-02, WO_OD_Q3A_04 | WO-XGPMSYS-SYNC-001（2026-12-29）。实现评估：PARTIAL（本地审计存储可用性经隔离验证但 1 项 FAIL；完整度待核验）。关联工单：WO-DSB-ADMIN-03, WO-DSB-ADMIN-PDF-10-DOCUMENTS-INGESTION-01, WO-WP-06-01-IMPLEMENTATION-01, WO_OD_Q3A_04, WP-06-01, WP-06-02。证据：admin audit_events（app 仅 SELECT/INSERT）+ AUD-ADM 事件；独立审计存储线（WP-06-01 本地实现 a250c59 + WP-06-02 隔离验证 26/27 PASS）；Q3A-04 Admin API 审计与责任控制（隔离环境，未整体验收） 测试：e93cf7a 无列级 UPDATE 权限测试；WP-06-02 27 项验证（CF-02 FAIL 保留）。NOT_RERUN（本轮未复跑（NOT_RERUN）） 基线描述核对：一致（"完整度待核验"） 备注：D-15 Owner 决定：12 个月保留、不记录 client_secret/Token/完整 Evidence |
| D-401 | Business API v1 | `product.read` v3/v4 契约有冻结基线，真实服务待核验 | 未实现 | 待测试 | WO-PRODUCT-READ-REMEDIATION-01, WP-02, WP-03, WO-WP-04-PRODUCT-READ-FUNCTIONAL-INTEGRATION, Q8-AUTH-FRAMEWORK | WO-XGPMSYS-SYNC-001（2026-12-29）。实现评估：IMPLEMENTED_TESTED（本地 loopback；非生产、无 Keycloak 真实联调）。关联工单：Q8-AUTH-FRAMEWORK, WO-PRODUCT-READ-REMEDIATION-01, WO-WP-04-PRODUCT-READ-FUNCTIONAL-INTEGRATION, WP-02, WP-03。证据：src/icpdf/api：product.read v3 模型 + v4 错误形态（400/401/403/500），契约 v4 = CONTRACT_FROZEN（7d23704，Owner 2026-12-12）；实现 fae09686→96ec641 测试：WP-03 16 场景 E2E + WP-04 15/15 业务场景（均 loopback/合成/隔离库）。NOT_RERUN（本轮未复跑（NOT_RERUN）） 基线描述核对：一致（"契约有冻结基线，真实服务待核验"） 状态口径：本地 loopback 实现并有测试记录（323 passed），但复审结论与 Owner 验收未找到，真实服务待核验 备注：契约冻结 ≠ 真实服务就绪（边界声明 4） |
| D-402 | OAuth2 Client Credentials | Keycloak 本地测试基线 | 未实现 | 开发中 | WO-PRODUCT-READ-REMEDIATION-01, WP-02, WO-DSBIT-KEYCLOAK-LOCAL-DEPLOY-01 | WO-XGPMSYS-SYNC-001（2026-12-29）。实现评估：PARTIAL（两端各自本地可用；真实 Client Credentials 端到端未打通）。关联工单：WO-DSBIT-KEYCLOAK-LOCAL-DEPLOY-01, WO-PRODUCT-READ-REMEDIATION-01, WP-02。证据：Keycloak 本地部署（26.8.4，127.0.0.1:8081，合成 Client，token/audience/scope/过期实测 14 PASS）；API 侧真实 JWT 验证已实现但测试用合成密钥/本地 JWKS，未与该 Keycloak 实例联调 测试：KC-01～KC-14 = 14 PASS（整改后实施方本机复跑）；WP-03 JWKS 策略 11 项检查（合成）。NOT_RERUN（本轮未复跑（NOT_RERUN）） 基线描述核对：一致（"Keycloak 本地测试基线"） 备注：本地 Issuer 与 Q10c dev Issuer 偏差待确认 |
| D-403 | JWKS/RS256 | Q10d 已冻结相关规则 | 未实现 | 待测试 | WO-PRODUCT-READ-REMEDIATION-01, WP-02, WP-03 | WO-XGPMSYS-SYNC-001（2026-12-29）。实现评估：IMPLEMENTED_TESTED（本地合成 JWKS；未知 kid 冷却逻辑在策略检查覆盖）。关联工单：WO-PRODUCT-READ-REMEDIATION-01, WP-02, WP-03。证据：Q10d 已决（8884202 决策包）+ WP-02 实现：kid 必填、RSA>=2048、TTL 60s、刷新冷却 30s（进程级）、3s deadline、issuer/aud 精确、exp-iat<=300、CLOCK_SKEW=0、fail-closed；无 S4 撤销名单 测试：WP-03 JWT/JWKS 策略检查（错误私钥、过期零 leeway、kid 匹配、<2048 排除、503/慢响应 fail-closed）。NOT_RERUN（本轮未复跑（NOT_RERUN）） 基线描述核对：一致（"Q10d 已冻结相关规则"） 状态口径：JWKS/RS256 校验已实现并有策略检查记录；WP-02/03 复审结论未找到 |
| D-404 | `product.read` 单产品读取 | 契约已冻结；WP-A/Level A 曾标记 NOT_READY | 未实现 | 待测试 | WO-PRODUCT-READ-VERIFICATION-01, WO-PRODUCT-READ-REMEDIATION-01, WP-02, WP-03, WO-WP-04-PRODUCT-READ-FUNCTIONAL-INTEGRATION, Q8-AUTH-FRAMEWORK | WO-XGPMSYS-SYNC-001（2026-12-29）。实现评估：IMPLEMENTED_TESTED（本地 loopback + 合成数据 + 隔离测试库；真实端到端未做）。关联工单：Q8-AUTH-FRAMEWORK, WO-PRODUCT-READ-REMEDIATION-01, WO-PRODUCT-READ-VERIFICATION-01, WO-WP-04-PRODUCT-READ-FUNCTIONAL-INTEGRATION, WP-02, WP-03。证据：product.read 单产品读取：GET /product/read/{document_id}，真实 PG 读取 + 审计 + fail-closed；多文档同身份按 document_id 精确返回（WP04-02-02） 测试：WP-04 15/15 PASS；WP-03 16 场景。NOT_RERUN（本轮未复跑（NOT_RERUN）） 基线描述核对：一致（"契约已冻结；WP-A/Level A 曾标记 NOT_READY"——NOT_READY 出处：DSBIT_ADMIN_01/02 Owner 验收记录"product.read = NOT_READY"、WP02 复审索引"PRODUCT_READ = NOT_READY"、WO-PRODUCT-READ-VERIFICATION-01 PARTIAL 结论） 状态口径：product.read 本地实现并有 15/15 场景记录；独立 Reviewer 复核与 Owner 验收未找到 备注：NOT_READY 为时点状态（818bcad 基线核实 + ADMIN-01/02 时点）；其后本地实现已落地但真实服务仍待核验 |
| D-501 | DuckDB + Parquet 分析 | 分阶段方向 | 未实现 | 开发中 | WO-DSB-PDF-STAGE-B-IMPLEMENTATION-INVENTORY-01, WO-DSB-PDF-STAGE-B1-SINGLE-PDF-E2E-VALIDATION-01 | WO-XGPMSYS-SYNC-001（2026-12-29）。实现评估：PARTIAL（Demo/单 run 级；分析平台未建成）。关联工单：WO-DSB-PDF-STAGE-B-IMPLEMENTATION-INVENTORY-01, WO-DSB-PDF-STAGE-B1-SINGLE-PDF-E2E-VALIDATION-01。证据：lake/ 血缘 Demo（raw/parse/eval 三层）+ Stage B-1 per-run Parquet/DuckDB；duckdb/pyarrow 未进 pyproject 依赖声明（盘点工单核实）；无生产数据模型/导入管道 测试：lake 只读校验 2 run 0 失败、DuckDB 查询 Q1-Q4 成功；Stage B-1 duckdb_verification.json。NOT_RERUN（本轮未复跑（NOT_RERUN）） 基线描述核对：一致（"分阶段方向"） 备注：13_dsbit_duckdb_s3_pipeline 设计包存在（review 仓库，规划） |
| I-101 | 单产品身份查询 | 首期 `product.read` 范围 | 未实现 | 待测试 | WO-PRODUCT-READ-VERIFICATION-01, WO-PRODUCT-READ-REMEDIATION-01, WP-02, WO-INT-01 | WO-XGPMSYS-SYNC-001（2026-12-29）。实现评估：IMPLEMENTED_TESTED。关联工单：WO-INT-01, WO-PRODUCT-READ-REMEDIATION-01, WO-PRODUCT-READ-VERIFICATION-01, WP-02。证据：96ec641 handlers.py 路由+models.py；document_id 唯一查询、多行抛 ProductReadAmbiguityError→500 测试：WP04 映射 8/8、15/15 场景；WO-PRODUCT-READ-VERIFICATION-01 逐项 PASS（NOT_RERUN）（本轮未复跑（NOT_RERUN）） 基线描述核对：一致 状态口径：Ds Bit 侧单产品读取已实现并有测试；跨系统消费端未实现 备注：仅本地合成环境（隔离合成库，products 数据为合成）；真实数据 products=0 |
| I-102 | 标准产品字段读取 | 契约有冻结基线 | 未实现 | 待测试 | WO-PRODUCT-READ-VERIFICATION-01, WP-02, WO-INT-01 | WO-XGPMSYS-SYNC-001（2026-12-29）。实现评估：IMPLEMENTED_TESTED。关联工单：WO-INT-01, WO-PRODUCT-READ-VERIFICATION-01, WP-02。证据：v4 八字段 uid/pbk1/brand/mpn/identity_status/document_id/document_version/normalizer_version；extra=forbid；uid/pbk1 仅双 CONFIRMED 非 null 测试：WP04 字段/类型/null 语义测试通过（NOT_RERUN）（本轮未复跑（NOT_RERUN）） 基线描述核对：一致 状态口径：v4 八字段已实现并有测试；D-INT-03 逐字段确认待决 备注：契约字段白名单已实现并测试；正式外暴露边界仍待 D-INT-03 Owner 确认 |
| I-104 | 产品版本读取 | 有既定方向 | 未实现 | 开发中 | WP-02, WO-INT-01 | WO-XGPMSYS-SYNC-001（2026-12-29）。实现评估：PARTIAL。关联工单：WO-INT-01, WP-02。证据：document_version 字段 v4 冻结并实现（str\|null，不可省略） 测试：WP04 null 语义测试（NOT_RERUN）（本轮未复跑（NOT_RERUN）） 基线描述核对：一致 状态口径：document_version 字段已随 v4 冻结并实现；版本兼容规则未定 备注：版本标识有；版本兼容规则/多版本选择未裁定（OI-09/D-11 关联） |
| I-201 | Yii2 `/api/v1` BFF | 既定过渡架构 | 未实现 | 开发中 | WO-WEB-PRODUCT-QUERY-LOCAL-01, WO-MORRISHK-SITE-FOUNDATION-01 | WO-XGPMSYS-SYNC-001（2026-12-29）。实现评估：PARTIAL。关联工单：WO-MORRISHK-SITE-FOUNDATION-01, WO-WEB-PRODUCT-QUERY-LOCAL-01。证据：morrishk fd25ab5：Yii2 /api/v1（controllers/api/v1/*）+0146cee：product-finder Next.js 前端闭环；浏览器只访问 Morrishk 测试：foundation-01 Codeception 57 tests/1323 assertions×10 OK；product-finder vitest（NOT_RERUN）（本轮未复跑（NOT_RERUN）） 基线描述核对：一致 备注：BFF 架构已实现；数据全部 Mock/合成，Ds Bit 密钥不在浏览器侧（无密钥可泄） |
| I-202 | Ds Bit Provider | 真实 Provider 就绪度待核验 | 未实现 | 开发中 | WO-MORRISHK-DSBIT-END-TO-END-INTEGRATION-ASSESSMENT-01, WO-MORRISHK-SITE-FOUNDATION-03 | WO-XGPMSYS-SYNC-001（2026-12-29）。实现评估：PARTIAL。关联工单：WO-MORRISHK-DSBIT-END-TO-END-INTEGRATION-ASSESSMENT-01, WO-MORRISHK-SITE-FOUNDATION-03。证据：fd25ab5 service/dsbit/DsBitProductProvider.php（接口）+DisabledDsBitProductProvider.php（禁用兜底 fail-closed）；无真实 HTTP Provider 实现 测试：ProviderSafetyAndBudgetTest 等（mock 语境，NOT_RERUN）（本轮未复跑（NOT_RERUN）） 基线描述核对：不一致（清单偏乐观） 备注：清单称“真实 Provider 就绪度待核验”；证据显示真实 Provider 完全未实现，仅有禁用兜底；FOUNDATION-03 缺失条件表亦列 MISSING |
| I-203 | 短时缓存 | 既定方向 | 未实现 | 已实现 | WO-MORRISHK-SITE-FOUNDATION-04, WO-MORRISHK-SITE-FOUNDATION-01 | WO-XGPMSYS-SYNC-001（2026-12-29）。实现评估：IMPLEMENTED_TESTED。关联工单：WO-MORRISHK-SITE-FOUNDATION-01, WO-MORRISHK-SITE-FOUNDATION-04。证据：fd25ab5 service/products/FileProductCache.php：OS flock 持有式单飞互斥（R4，跨进程验证）、等待者 5000ms 超时 fail-closed 测试：foundation-01 测试（NOT_RERUN）（本轮未复跑（NOT_RERUN）） 基线描述核对：一致 备注：缓存 TTL/失效语义与真实上游联动仍未定（WPA 要求文档） |
| I-207 | Fail-closed | 已明确原则 | 未实现 | 已实现 | WP-02, WO-MORRISHK-SITE-FOUNDATION-01 | WO-XGPMSYS-SYNC-001（2026-12-29）。实现评估：IMPLEMENTED_TESTED。关联工单：WO-MORRISHK-SITE-FOUNDATION-01, WP-02。证据：fd25ab5：非 mock 配置在缓存读取前即 fail-closed；上游故障统一 503 50301 不伪装空列表/404、不回退 Mock（tools/e2e-verify.php:220 断言）；Ds Bit 侧验证不可用为空体 500 测试：foundation-01 四模式 E2E+e2e-verify（NOT_RERUN）（本轮未复跑（NOT_RERUN）） 基线描述核对：一致 备注：原则已明确且 mock 语境下已实现并验证 |
| I-208 | 错误与关联 ID | 待核验 | 未实现 | 开发中 | WP-02, WO-INT-01, WO-MORRISHK-SITE-FOUNDATION-01 | WO-XGPMSYS-SYNC-001（2026-12-29）。实现评估：PARTIAL。关联工单：WO-INT-01, WO-MORRISHK-SITE-FOUNDATION-01, WP-02。证据：fd25ab5：9 字段白名单日志、request_id/correlation_id 分离；96ec641：correlation_id 响应字段+D-15 最小 JSONL 审计 测试：WP04 审计测试（NOT_RERUN）（本轮未复跑（NOT_RERUN）） 基线描述核对：一致 备注：用户提示安全性与服务端定位部分就绪；审计失败 fail-closed vs D-15 v1.1 fail-open 分歧未决 |
| I-210 | Feature Flag | 既定方向 | 未实现 | 已实现 | WO-MORRISHK-SITE-FOUNDATION-01 | WO-XGPMSYS-SYNC-001（2026-12-29）。实现评估：IMPLEMENTED_TESTED。关联工单：WO-MORRISHK-SITE-FOUNDATION-01。证据：fd25ab5 config/api.php:99-101：PRODUCT_DATA_PROVIDER（默认 mock）/DSBIT_PRODUCT_READ_ENABLED 服务端开关 测试：e2e-verify 四模式断言（NOT_RERUN）（本轮未复跑（NOT_RERUN）） 基线描述核对：一致 备注：可关闭 Ds Bit 入口并回退 mock（mock 语境验证） |
| I-211 | 回滚 | 既定方向 | 未实现 | 开发中 | WO-MORRISHK-SITE-FOUNDATION-01 | WO-XGPMSYS-SYNC-001（2026-12-29）。实现评估：PARTIAL。关联工单：WO-MORRISHK-SITE-FOUNDATION-01。证据：同一开关可切回 mock；无专门回滚机制/缓存 purge 工具证据 测试：无（本轮未复跑（NOT_RERUN）） 基线描述核对：一致 备注：快速回退=flag 切换（已实现）；Provider/缓存异常专项回滚未建 |
| I-303 | 仅展示 `RELEASE_APPROVED` | 设计门槛已明确 | 未实现 | 开发中 | WO-MORRISHK-SITE-FOUNDATION-01 | WO-XGPMSYS-SYNC-001（2026-12-29）。实现评估：PARTIAL。关联工单：WO-MORRISHK-SITE-FOUNDATION-01。证据：SyntheticPublicationPolicy（fd25ab5）：PENDING/低置信度不作为正式数据展示（mock 语境） 测试：foundation-01 测试（NOT_RERUN）（本轮未复跑（NOT_RERUN）） 基线描述核对：一致 备注：设计门槛明确；真实数据下的门槛需联调 |
| I-304 | 数据更新时间/版本提示 | 待实现/核验 | 未实现 | 开发中 | WO-WEB-PRODUCT-QUERY-LOCAL-01 | WO-XGPMSYS-SYNC-001（2026-12-29）。实现评估：PARTIAL。关联工单：WO-WEB-PRODUCT-QUERY-LOCAL-01。证据：0146cee BaseApiController.php:65 data_source 标注；DsBitIdentitySnapshot 携带 document_version 测试：product-finder 测试（NOT_RERUN）（本轮未复跑（NOT_RERUN）） 基线描述核对：一致（偏乐观：清单“待实现/核验”，实际部分已实现） 备注：版本/更新时间完整 UI 提示未核实到 |
| I-305 | Ds Bit 不可用时页面行为 | 待核验 | 未实现 | 开发中 | WO-MORRISHK-SITE-FOUNDATION-01 | WO-XGPMSYS-SYNC-001（2026-12-29）。实现评估：PARTIAL。关联工单：WO-MORRISHK-SITE-FOUNDATION-01。证据：fd25ab5：上游故障 503 50301、不回退 Mock、不把过期数据标为最新（缓存语义） 测试：e2e-verify.php:220 断言（NOT_RERUN）（本轮未复跑（NOT_RERUN）） 基线描述核对：一致 备注：API 层已验证；前端错误态展示细节未逐项核实 |
| I-402 | 无效/过期 Token | 待核验 | 未实现 | 开发中 | WO-PRODUCT-READ-VERIFICATION-01, WP-02 | WO-XGPMSYS-SYNC-001（2026-12-29）。实现评估：PARTIAL。关联工单：WO-PRODUCT-READ-VERIFICATION-01, WP-02。证据：Ds Bit 组件级：401 MISSING_CREDENTIALS/INVALID_TOKEN 已实现；Morrishk 无真实 Token 链路 测试：WP04 15/15 场景+test_ac1/ac2（替身级，NOT_RERUN）（本轮未复跑（NOT_RERUN）） 基线描述核对：一致 备注：合成 Token 替身测试通过；真实 Keycloak Token 拒绝路径未验证 |
| I-403 | 缺少 scope/audience | 待核验 | 未实现 | 开发中 | WO-PRODUCT-READ-VERIFICATION-01, WP-02, WO-DSBIT-KEYCLOAK-LOCAL-DEPLOY-01 | WO-XGPMSYS-SYNC-001（2026-12-29）。实现评估：PARTIAL。关联工单：WO-DSBIT-KEYCLOAK-LOCAL-DEPLOY-01, WO-PRODUCT-READ-VERIFICATION-01, WP-02。证据：Ds Bit 组件级 403(a) insufficient_scope；aud 校验按 R2 设计+Keycloak mapper 自测 测试：WP04 test_ac3/ac5i（NOT_RERUN）；KC 自测（NOT_RERUN）（本轮未复跑（NOT_RERUN）） 基线描述核对：一致 备注：组件级有测试；跨系统负向未验证 |
| I-404 | 未发布产品 | 待核验 | 未实现 | 开发中 | WO-MORRISHK-SITE-FOUNDATION-01 | WO-XGPMSYS-SYNC-001（2026-12-29）。实现评估：PARTIAL。关联工单：WO-MORRISHK-SITE-FOUNDATION-01。证据：Morrishk SyntheticPublicationPolicy mock 门槛 测试：foundation-01 测试（NOT_RERUN）（本轮未复跑（NOT_RERUN）） 基线描述核对：一致 备注：真实未发布产品场景未验证 |
| I-405 | Ds Bit 超时/5xx | 待核验 | 未实现 | 开发中 | WP-02, WO-MORRISHK-SITE-FOUNDATION-01 | WO-XGPMSYS-SYNC-001（2026-12-29）。实现评估：PARTIAL。关联工单：WO-MORRISHK-SITE-FOUNDATION-01, WP-02。证据：Morrishk 503 50301 fail-closed（mock 语境）；Ds Bit 500 空体 fail-closed+审计写失败 500（WP02 修正） 测试：e2e-verify 断言+WP04 500 路径+ProviderSafetyAndBudgetTest（NOT_RERUN）（本轮未复跑（NOT_RERUN）） 基线描述核对：一致 备注：超时预算/重试策略本身未实现（D-INT-11 待决） |
| I-406 | JWKS 轮换/未知 kid | 待核验 | 未实现 | 开发中 | WO-PRODUCT-READ-REMEDIATION-01, WP-02, WO-Q10CD-K1-PARAM-DECISION-20261223-01 | WO-XGPMSYS-SYNC-001（2026-12-29）。实现评估：PARTIAL。关联工单：WO-PRODUCT-READ-REMEDIATION-01, WO-Q10CD-K1-PARAM-DECISION-20261223-01, WP-02。证据：jwt_verifier.py @96ec641：60s 缓存/30s 冷却/3s deadline/0 skew 单飞刷新；与 Q10d R2 参数一致 测试：WP04 定向测试（合成 JWKS，NOT_RERUN）；Keycloak 本地 Secret 轮换 401 自测（NOT_RERUN）（本轮未复跑（NOT_RERUN）） 基线描述核对：一致 备注：真实 Keycloak JWKS 轮换联验未做（FOUNDATION-03：只验证了 AS，未验证 RS 用 Keycloak JWT 验签） |

### 1.3 全部 128 个功能点现状

| 功能码 | 模块 | 功能 | 原始状态（未改动） | 当前 status | 关联工单数 | 有 Owner 明确接受证据的交付 |
|---|---|---|---|---|---|---|
| M-001 | Morrishk 独立站 | 首页 | 待现场核验 | 已实现 | 1 | WO-MORRISHK-SITE-FOUNDATION-01 |
| M-002 | Morrishk 独立站 | 导航/页脚 | 待现场核验 | 待测试 | 0 | — |
| M-003 | Morrishk 独立站 | 响应式布局 | 待现场核验 | 已实现 | 1 | WO-MORRISHK-SITE-FOUNDATION-01 |
| M-004 | Morrishk 独立站 | SEO基础 | 待核验 | 已实现 | 1 | WO-MORRISHK-SITE-FOUNDATION-01 |
| M-005 | Morrishk 独立站 | 404/错误页 | 待核验 | 已实现 | 1 | WO-MORRISHK-SITE-FOUNDATION-01 |
| M-006 | Morrishk 独立站 | 缓存与性能 | 有短缓存架构决策 | 待测试 | 2 | WO-MORRISHK-SITE-FOUNDATION-04, WO-MORRISHK-SITE-FOUNDATION-01 |
| M-101 | Morrishk 独立站 | 产品列表 | 有既定开发方向，现场待核验 | 已实现 | 2 | WO-MORRISHK-SITE-FOUNDATION-01 |
| M-102 | Morrishk 独立站 | 产品详情 | 有既定开发方向，现场待核验 | 已实现 | 2 | WO-MORRISHK-SITE-FOUNDATION-01 |
| M-103 | Morrishk 独立站 | 关键词搜索 | 待现场核验 | 已实现 | 2 | WO-MORRISHK-SITE-FOUNDATION-01 |
| M-104 | Morrishk 独立站 | 分类/筛选 | 分类 API 首版曾整体下线 | 开发中 | 3 | WO-MORRISHK-SITE-FOUNDATION-03, WO-MORRISHK-SITE-FOUNDATION-04 |
| M-105 | Morrishk 独立站 | 产品排序 | 待核验 | 开发中 | 1 | WO-MORRISHK-SITE-FOUNDATION-04 |
| M-106 | Morrishk 独立站 | 图片展示 | 待核验 | 待测试 | 2 | WO-MORRISHK-SITE-FOUNDATION-01 |
| M-107 | Morrishk 独立站 | PDF/资料展示 | 待核验 | 开发中 | 2 | WO-MORRISHK-SITE-FOUNDATION-03, WO-MORRISHK-SITE-FOUNDATION-01 |
| M-108 | Morrishk 独立站 | 产品状态展示 | 受 Ds Bit 发布状态约束 | 已实现 | 2 | WO-MORRISHK-SITE-FOUNDATION-04, WO-MORRISHK-SITE-FOUNDATION-01 |
| M-201 | Morrishk 独立站 | 询价/联系表单 | 待确认 | 开发中 | 1 | WO-MORRISHK-SITE-FOUNDATION-01 |
| M-202 | Morrishk 独立站 | 客户注册/登录 | 待确认 | 未实现 | 0 | — |
| M-203 | Morrishk 独立站 | 收藏/询价历史 | 待确认 | 未实现 | 0 | — |
| M-204 | Morrishk 独立站 | 多语言 | 范围待确认 | 已实现 | 1 | WO-MORRISHK-SITE-FOUNDATION-01 |
| M-205 | Morrishk 独立站 | 内容管理 | 待确认 | 开发中 | 1 | — |
| M-301 | Morrishk 独立站 | 管理员登录/会话 | Stage 1 已有交付，整体待现场验收 | 待测试 | 3 | — |
| M-302 | Morrishk 独立站 | 产品列表/详情/筛选/分页 | Stage 2-B 已由 Owner 接受 | 已实现 | 1 | — |
| M-303 | Morrishk 独立站 | 产品新增 | Stage 2-C R5 已接受；当前 UI 入口待启用验收 | 已实现 | 1 | — |
| M-304 | Morrishk 独立站 | 产品编辑 | Stage 2-C R5 已接受；当前 UI 入口待启用验收 | 已实现 | 1 | — |
| M-305 | Morrishk 独立站 | 产品权限 | 后端写权限已实现；截图账号显示只读 | 已实现 | 2 | — |
| M-306 | Morrishk 独立站 | 操作记录 | 编辑接入 R4；新增仍为 legacy JSONL | 待测试 | 1 | — |
| M-307 | Morrishk 独立站 | 图片/PDF 上传 | 本阶段只读，未实现上传 | 未实现 | 1 | — |
| M-308 | Morrishk 独立站 | 批量导入/导出 | 待确认/未验收 | 未实现 | 0 | — |
| M-309 | Morrishk 独立站 | 账号/角色管理 | 部分权限机制已实现，完整管理待核验 | 开发中 | 2 | — |
| M-310 | Morrishk 独立站 | 审计查询界面 | 待确认/未验收 | 未实现 | 1 | — |
| M-401 | Morrishk 独立站 | 本地环境启动 | 已有本地环境，待现场核验 | 待测试 | 4 | WO-MORRISHK-SITE-FOUNDATION-01 |
| M-402 | Morrishk 独立站 | 测试/生产部署 | 未授权/未验收 | 暂停 | 0 | — |
| M-403 | Morrishk 独立站 | 日志与告警 | 待核验 | 开发中 | 2 | WO-MORRISHK-SITE-FOUNDATION-01 |
| M-404 | Morrishk 独立站 | 备份与恢复 | 需按 DR 约定单独核验 | 未实现 | 0 | — |
| M-405 | Morrishk 独立站 | 安全检查 | 持续工作 | 开发中 | 2 | — |
| D-001 | Ds Bit | PDF 导入登记 | Admin PDF 导入阶段已有交付 | 已实现 | 2 | WO-DSB-ADMIN-PDF-INGESTION-T2-IMPLEMENTATION-01 |
| D-002 | Ds Bit | SOURCE_PDF 原件保存 | T2/R1 已有追溯工作 | 待测试 | 1 | WO-DSB-ADMIN-PDF-INGESTION-T2-IMPLEMENTATION-01 |
| D-003 | Ds Bit | DERIVED_PDF 派生产物 | 已有登记能力，实际生成待核验 | 待测试 | 1 | WO-DSB-ADMIN-PDF-INGESTION-T2-IMPLEMENTATION-01 |
| D-004 | Ds Bit | PDF 元数据/页数读取 | 部分解析流程已实现 | 待测试 | 2 | — |
| D-005 | Ds Bit | 重复文件识别 | 待核验 | 开发中 | 2 | WO-DSB-ADMIN-03, WO-DSB-ADMIN-PDF-INGESTION-T2-IMPLEMENTATION-01 |
| D-006 | Ds Bit | 导入失败/隔离 | 已有隔离候选机制 | 已实现 | 2 | WO-DSB-ADMIN-PDF-INGESTION-T2-IMPLEMENTATION-01 |
| D-101 | Ds Bit | PDF 文本/表格提取 | Stage B-1 单 PDF E2E 已接受（PASS_WITH_DISCLOSURE） | 已实现 | 2 | — |
| D-102 | Ds Bit | SOURCE_PDF | 已有 T2/R1 产物登记工作 | 待测试 | 1 | WO-DSB-ADMIN-PDF-INGESTION-T2-IMPLEMENTATION-01 |
| D-103 | Ds Bit | DERIVED_PDF | 已有登记工作，产物生成待核验 | 待测试 | 1 | WO-DSB-ADMIN-PDF-INGESTION-T2-IMPLEMENTATION-01 |
| D-104 | Ds Bit | PARSE_JSON | 纳入 R1 六类追溯范围 | 待测试 | 2 | WO-DSB-ADMIN-PDF-INGESTION-T2-IMPLEMENTATION-01 |
| D-105 | Ds Bit | PARSE_PARQUET | 纳入 R1 六类追溯范围 | 已实现 | 2 | WO-DSB-ADMIN-PDF-INGESTION-T2-IMPLEMENTATION-01 |
| D-106 | Ds Bit | PARSE_REPORT | 纳入 R1 六类追溯范围 | 待测试 | 2 | WO-DSB-ADMIN-PDF-INGESTION-T2-IMPLEMENTATION-01 |
| D-107 | Ds Bit | EVIDENCE_JSON | 纳入 R1 六类追溯范围 | 已实现 | 2 | WO-DSB-ADMIN-PDF-INGESTION-T2-IMPLEMENTATION-01 |
| D-108 | Ds Bit | 六类产物登记/存储/读取/校验/追溯 | 已有 R1/T2 阶段性交付，完整生命周期待逐项验收 | 待测试 | 1 | WO-DSB-ADMIN-PDF-INGESTION-T2-IMPLEMENTATION-01 |
| D-109 | Ds Bit | run_id / manifest | 部分已有 | 已实现 | 3 | WO-DSB-ADMIN-PDF-INGESTION-T2-IMPLEMENTATION-01 |
| D-110 | Ds Bit | 断点恢复/重试 | 有设计方向，实际覆盖待核验 | 开发中 | 1 | — |
| D-111 | Ds Bit | 批量解析 | 规模化交付状态待确认 | 未实现 | 0 | — |
| D-201 | Ds Bit | 产品身份归一化 | 有既定方向 | 开发中 | 2 | WO-DSB-ADMIN-01 |
| D-202 | Ds Bit | 标准参数/属性提取 | 部分实现，需按字段验收 | 开发中 | 1 | — |
| D-203 | Ds Bit | Evidence/BBox 定位 | 有单 PDF 追溯方向 | 待测试 | 1 | — |
| D-204 | Ds Bit | 候选数据管理 | T2/R1 有候选及隔离记录 | 待测试 | 1 | — |
| D-205 | Ds Bit | QC 质量检查 | 阶段性实现，整体门禁待核验 | 开发中 | 1 | — |
| D-206 | Ds Bit | 人工复核/纠错 | 实际 Admin 能力待核验 | 待测试 | 1 | — |
| D-207 | Ds Bit | 版本管理 | 有版本化方向 | 开发中 | 2 | WO-DSB-ADMIN-03 |
| D-208 | Ds Bit | 发布状态/审批 | `RELEASE_APPROVED` 是对外展示门槛 | 未实现 | 1 | WO-DSB-ADMIN-01 |
| D-301 | Ds Bit | Admin 登录/权限 | WO-DSB-ADMIN-03 已接受部分本地交付 | 开发中 | 2 | WO-DSB-ADMIN-01, WO-DSB-ADMIN-03 |
| D-302 | Ds Bit | 产品列表/详情 | 已有本地 Admin 交付 | 已实现 | 4 | WO-DSB-ADMIN-01, WO-DSB-ADMIN-03, WO-DSB-ADMIN-PDF-INGESTION-T2-IMPLEMENTATION-01 |
| D-303 | Ds Bit | PDF 导入管理 | 有 T2/R1 相关交付 | 待测试 | 3 | WO-DSB-ADMIN-03, WO-DSB-ADMIN-PDF-INGESTION-T2-IMPLEMENTATION-01 |
| D-304 | Ds Bit | 解析运行记录 | 部分实现 | 待测试 | 1 | — |
| D-305 | Ds Bit | 候选/隔离管理 | 有候选与隔离数据 | 待测试 | 3 | WO-DSB-ADMIN-03, WO-DSB-ADMIN-PDF-INGESTION-T2-IMPLEMENTATION-01 |
| D-306 | Ds Bit | 产品正式数据管理 | 阶段性能力，完整生命周期待核验 | 开发中 | 2 | WO-DSB-ADMIN-03 |
| D-307 | Ds Bit | QC/发布状态管理 | 待核验 | 未实现 | 0 | — |
| D-308 | Ds Bit | 审计/操作记录 | 完整度待核验 | 开发中 | 6 | WO-DSB-ADMIN-03, WP-06-01, WP-06-02 |
| D-401 | Ds Bit | Business API v1 | `product.read` v3/v4 契约有冻结基线，真实服务待核验 | 待测试 | 5 | — |
| D-402 | Ds Bit | OAuth2 Client Credentials | Keycloak 本地测试基线 | 开发中 | 3 | — |
| D-403 | Ds Bit | JWKS/RS256 | Q10d 已冻结相关规则 | 待测试 | 3 | — |
| D-404 | Ds Bit | `product.read` 单产品读取 | 契约已冻结；WP-A/Level A 曾标记 NOT_READY | 待测试 | 6 | — |
| D-405 | Ds Bit | `evidence.read` | 首期排除/需单独授权 | 暂停 | 1 | — |
| D-406 | Ds Bit | 产品搜索/列表 API | 首期候选或延后 | 暂停 | 0 | — |
| D-407 | Ds Bit | 解析任务 API | 未授权/未冻结 | 暂停 | 0 | — |
| D-408 | Ds Bit | 发布状态/版本 API | 实际服务待核验 | 未实现 | 0 | — |
| D-501 | Ds Bit | DuckDB + Parquet 分析 | 分阶段方向 | 开发中 | 2 | — |
| D-502 | Ds Bit | S3 对象存储 | 分阶段方向 | 未实现 | 1 | — |
| D-503 | Ds Bit | 1000 份 PDF 验证 | 规划阶段 | 未实现 | 0 | — |
| D-504 | Ds Bit | 3--5 万份规模验证 | 规划阶段 | 未实现 | 0 | — |
| D-505 | Ds Bit | 56.8 万份规模评估 | 规划阶段 | 未实现 | 0 | — |
| I-001 | Morrishk-Ds Bit 对接 | Ds Bit Business API 契约 | `product.read` v3/v4 已冻结 | 未实现 | 4 | WO-INT-01, WO-MORRISHK-SITE-FOUNDATION-04 |
| I-002 | Morrishk-Ds Bit 对接 | 本地 Keycloak Realm/Client | 有本地测试基线 | 待测试 | 3 | — |
| I-003 | Morrishk-Ds Bit 对接 | Client Credentials Token | 本地配置/测试方向已有 | 未实现 | 1 | — |
| I-004 | Morrishk-Ds Bit 对接 | `client_secret_basic` | 已冻结 | 未实现 | 2 | WO-INT-01 |
| I-005 | Morrishk-Ds Bit 对接 | `dsbit-business-api` audience | 已冻结 | 未实现 | 2 | WO-INT-01 |
| I-006 | Morrishk-Ds Bit 对接 | `product.read` scope | 已冻结；真实就绪度曾为 NOT_READY | 未实现 | 3 | WO-INT-01 |
| I-007 | Morrishk-Ds Bit 对接 | `evidence.read` scope | 首期排除 | 暂停 | 2 | WO-INT-01 |
| I-008 | Morrishk-Ds Bit 对接 | issuer/JWKS/RS256 | Q10d 已冻结 | 未实现 | 4 | WO-INT-01 |
| I-009 | Morrishk-Ds Bit 对接 | 环境隔离 | 本地与生产边界明确 | 未实现 | 5 | WO-INT-01, WO-MORRISHK-SITE-FOUNDATION-04 |
| I-101 | Morrishk-Ds Bit 对接 | 单产品身份查询 | 首期 `product.read` 范围 | 待测试 | 4 | WO-INT-01 |
| I-102 | Morrishk-Ds Bit 对接 | 标准产品字段读取 | 契约有冻结基线 | 待测试 | 3 | WO-INT-01 |
| I-103 | Morrishk-Ds Bit 对接 | 发布状态读取 | 设计要求已明确 | 未实现 | 1 | WO-MORRISHK-SITE-FOUNDATION-01 |
| I-104 | Morrishk-Ds Bit 对接 | 产品版本读取 | 有既定方向 | 开发中 | 2 | WO-INT-01 |
| I-105 | Morrishk-Ds Bit 对接 | 产品列表/搜索 API | 首期未确认/不默认包含 | 暂停 | 2 | WO-INT-01, WO-MORRISHK-SITE-FOUNDATION-04 |
| I-106 | Morrishk-Ds Bit 对接 | 分类 API | 首版分类整体下线的既定决策 | 未实现 | 1 | WO-MORRISHK-SITE-FOUNDATION-04 |
| I-107 | Morrishk-Ds Bit 对接 | Evidence/BBox 读取 | `evidence.read` 不在首期 | 未实现 | 1 | — |
| I-108 | Morrishk-Ds Bit 对接 | 原始 PDF 获取 | 未纳入首期 | 暂停 | 0 | — |
| I-201 | Morrishk-Ds Bit 对接 | Yii2 `/api/v1` BFF | 既定过渡架构 | 开发中 | 2 | WO-MORRISHK-SITE-FOUNDATION-01 |
| I-202 | Morrishk-Ds Bit 对接 | Ds Bit Provider | 真实 Provider 就绪度待核验 | 开发中 | 2 | WO-MORRISHK-DSBIT-END-TO-END-INTEGRATION-ASSESSMENT-01, WO-MORRISHK-SITE-FOUNDATION-03 |
| I-203 | Morrishk-Ds Bit 对接 | 短时缓存 | 既定方向 | 已实现 | 2 | WO-MORRISHK-SITE-FOUNDATION-04, WO-MORRISHK-SITE-FOUNDATION-01 |
| I-204 | Morrishk-Ds Bit 对接 | 异步同步 | 既定方向 | 未实现 | 0 | — |
| I-205 | Morrishk-Ds Bit 对接 | 重试/退避 | 既定方向 | 未实现 | 1 | WO-INT-01 |
| I-206 | Morrishk-Ds Bit 对接 | Circuit Breaker | 既定方向，实际实现待核验 | 未实现 | 0 | — |
| I-207 | Morrishk-Ds Bit 对接 | Fail-closed | 已明确原则 | 已实现 | 2 | WO-MORRISHK-SITE-FOUNDATION-01 |
| I-208 | Morrishk-Ds Bit 对接 | 错误与关联 ID | 待核验 | 开发中 | 3 | WO-INT-01, WO-MORRISHK-SITE-FOUNDATION-01 |
| I-209 | Morrishk-Ds Bit 对接 | 版本映射/兼容 | 既定方向 | 未实现 | 2 | WO-INT-01, WO-MORRISHK-DSBIT-END-TO-END-INTEGRATION-ASSESSMENT-01 |
| I-210 | Morrishk-Ds Bit 对接 | Feature Flag | 既定方向 | 已实现 | 1 | WO-MORRISHK-SITE-FOUNDATION-01 |
| I-211 | Morrishk-Ds Bit 对接 | 回滚 | 既定方向 | 开发中 | 1 | WO-MORRISHK-SITE-FOUNDATION-01 |
| I-301 | Morrishk-Ds Bit 对接 | Morrishk 与 Ds Bit 产品身份映射 | 待现场核验 | 待测试 | 3 | WO-INT-01, WO-MORRISHK-DSBIT-END-TO-END-INTEGRATION-ASSESSMENT-01 |
| I-302 | Morrishk-Ds Bit 对接 | 详情展示 Ds Bit 标准数据 | 待真实联调 | 待测试 | 1 | — |
| I-303 | Morrishk-Ds Bit 对接 | 仅展示 `RELEASE_APPROVED` | 设计门槛已明确 | 开发中 | 1 | WO-MORRISHK-SITE-FOUNDATION-01 |
| I-304 | Morrishk-Ds Bit 对接 | 数据更新时间/版本提示 | 待实现/核验 | 开发中 | 1 | — |
| I-305 | Morrishk-Ds Bit 对接 | Ds Bit 不可用时页面行为 | 待核验 | 开发中 | 1 | WO-MORRISHK-SITE-FOUNDATION-01 |
| I-306 | Morrishk-Ds Bit 对接 | 列表/详情一致性 | 待真实联调 | 待测试 | 1 | — |
| I-401 | Morrishk-Ds Bit 对接 | Morrishk→Keycloak→Ds Bit 成功读取 | 未证明真实 E2E | 未实现 | 2 | WO-MORRISHK-DSBIT-END-TO-END-INTEGRATION-ASSESSMENT-01, WO-MORRISHK-SITE-FOUNDATION-03 |
| I-402 | Morrishk-Ds Bit 对接 | 无效/过期 Token | 待核验 | 开发中 | 2 | — |
| I-403 | Morrishk-Ds Bit 对接 | 缺少 scope/audience | 待核验 | 开发中 | 3 | — |
| I-404 | Morrishk-Ds Bit 对接 | 未发布产品 | 待核验 | 开发中 | 1 | WO-MORRISHK-SITE-FOUNDATION-01 |
| I-405 | Morrishk-Ds Bit 对接 | Ds Bit 超时/5xx | 待核验 | 开发中 | 2 | WO-MORRISHK-SITE-FOUNDATION-01 |
| I-406 | Morrishk-Ds Bit 对接 | JWKS 轮换/未知 kid | 待核验 | 开发中 | 3 | — |
| I-407 | Morrishk-Ds Bit 对接 | 产品版本更新 | 待核验 | 未实现 | 1 | WO-MORRISHK-SITE-FOUNDATION-04 |
| I-408 | Morrishk-Ds Bit 对接 | 浏览器真实验收 | 未验证 | 未实现 | 1 | — |
| I-501 | Morrishk-Ds Bit 对接 | 批量/列表 API | 延后/待确认 | 暂停 | 1 | WO-INT-01 |
| I-502 | Morrishk-Ds Bit 对接 | Evidence API | 首期排除 | 暂停 | 2 | WO-INT-01 |
| I-503 | Morrishk-Ds Bit 对接 | PDF 下载/资料服务 | 未纳入首期 | 暂停 | 0 | — |
| I-504 | Morrishk-Ds Bit 对接 | Morrishk 发起解析任务 | 未授权/未冻结 | 暂停 | 2 | WO-INT-01, WO-MORRISHK-DSBIT-END-TO-END-INTEGRATION-ASSESSMENT-01 |
| I-505 | Morrishk-Ds Bit 对接 | Morrishk 修改 Ds Bit 正式数据 | 非默认能力 | 暂停 | 1 | WO-INT-01 |
| I-506 | Morrishk-Ds Bit 对接 | 生产环境真实调用 | 未授权 | 暂停 | 3 | WO-MORRISHK-SITE-FOUNDATION-03, WO-MORRISHK-SITE-FOUNDATION-04 |

**功能级「已验收」候选（本轮未标记，待 Owner 确认）**：18 个 — D-001, D-006, D-105, D-107, D-109, D-302, I-203, I-207, I-210, M-001, M-003, M-004, M-005, M-101, M-102, M-103, M-108, M-204

## 2. 历史工单：识别数量与导入数量

- 本次导入 **38** 条历史工单（新建 38，更新 0，无变化 0）。
- 仅在规划中出现、未见启动/交付证据而**未导入**的编号：14 个（见 2.2）。
- xgPmSys 当前工单总数：38。

### 2.1 已导入工单

| xgPmSys 单号 | 原始编号 | 标题 | 类型 | 执行状态 | Reviewer | Owner 验收 | 固定提交 | 功能点 |
|---|---|---|---|---|---|---|---|---|
| WO-20261229-0001 | `WO-DSB-ADMIN-01` | WO-DSB-ADMIN-01 Ds Bit 产品管理后台规划工单（D01～D12 规划交付物，含 WP-ADMIN-01～08 规划工作包） | 开发 | 已完成 | PASS_WITH_DISCLOSURE｜R2（1d1fea8=RETURN_FOR_REVISION → a088e28=RETURN_FOR_REVISION → cc9fd93=PASS_WITH_DISCLOSURE）｜目标 cc9fd935dc39176fe3c79d484f9eb78bbcd84251｜出处 reviewer_packets/20261226_DSBIT_ADMIN_01_OWNER_ACCEPTANCE.md @ review/20261226-dsbit-admin-planning-01（morrishk-site-upgrade-review） | OWNER_ACCEPTED | `cc9fd935dc…` | D-201, D-208, D-301, D-302 |
| WO-20261229-0002 | `WO-DSB-ADMIN-02` | WO-DSB-ADMIN-02 Ds Bit Admin 实施准备（readiness：R01～R07 + OD-DSB-ADMIN-01～04 决策） | 开发 | 已完成 | PASS_WITH_DISCLOSURE｜d0b690f 推送状态问题闭合后 a0daa31 复核通过｜目标 a0daa31e7ecaeb54733a5c1048ba6cf1f81fc7bd｜出处 reviewer_packets/20261226_DSBIT_ADMIN_02_OWNER_ACCEPTANCE.md @ review/20261226-dsbit-admin-02-readiness | OWNER_ACCEPTED | `a0daa31e7e…` | — |
| WO-20261229-0003 | `WO-DSB-ADMIN-03` | WO-DSB-ADMIN-03 Ds Bit Admin 本地应用开发（本地、合成数据、内存存储、模拟 OIDC） | 开发 | 已完成 | PASS_WITH_DISCLOSURE｜初审 → R1（F-01～F-05 修复）→ R2/F-03｜目标 6372f4817140ed958125af7fc9a45e711b9179ea｜出处 reviewer_packets/20261226_DSBIT_ADMIN_03_CLOSURE/OWNER_ACCEPTANCE_RECORD.md @ review/20261226-dsbit-admin-02-readiness | OWNER_ACCEPTED | `2b4ae719bf…` | D-005, D-207, D-301, D-302, D-303, D-305, D-306, D-308 |
| WO-20261229-0004 | `WO-DSB-ADMIN-PDF-INGESTION-T2-IMPLEMENTATION-01` | WO-DSB-ADMIN-PDF-INGESTION-T2-IMPLEMENTATION-01 Admin PDF 导入 T2 实施 R1：六类 PDF 产物登记/存储/读取/校验/追溯 + 本地 PostgreSQL 有限迁移 | 开发 | 已完成 | PASS_WITH_DISCLOSURE｜R1（静态独立审查）｜目标 89259ba9388998f1360ad30240694439966dfea4｜出处 UNTRACKED: reviewer_packets/20261228_WO-DSB-ADMIN-PDF-INGESTION-T2-IMPLEMENTATION-01-R1_OWNER_ACCEPTANCE_DECISION.md（E:\workspace\独立站\morrishk-site-upgrade-review 工作区） | OWNER_ACCEPTED_WITH_DISCLOSURE | `89259ba938…` | D-001, D-002, D-003, D-005, D-006, D-102, D-103, D-104, D-105, D-106, D-107, D-108, D-109, D-302, D-303, D-305 |
| WO-20261229-0005 | `WO-DSB-ADMIN-PDF-10-DOCUMENTS-INGESTION-01` | WO-DSB-ADMIN-PDF-10-DOCUMENTS-INGESTION-01 10 份 PDF 摄入工单：T1 只读审计与 PG16 设计、Layer1 数据库基础设施、只读 ACL 复核 | 开发 | 进行中 | NOT_FOUND_IN_SEARCHED_SCOPE｜T1 复核提出 R9（NOLOGIN owner 不可直接登录）及默认权限一致性问题；对 Layer1 实施包、ACL v3/v5 的独立复核结论未在搜索范围内找到｜目标 797fc2a22f397457f42d7cfcefbfe825eba531cc｜出处 reviewer_packets/20261228_WO-DSB-ADMIN-PDF-10-DOCUMENTS-INGESTION-01-T1-REVIEW-FIX-01_REVIEW_REQUEST.md @ review/20261228-...-t1-review-fix-01 | PENDING | `5b67ffbcfa…` | D-001, D-207, D-306, D-308 |
| WO-20261229-0006 | `WO-DSB-ADMIN-PARSER-RUN-AND-REVIEW-01` | WO-DSB-ADMIN-PARSER-RUN-AND-REVIEW-01 Admin 真实单 PDF 解析运行与候选人工审核闭环（0003 迁移 + 真实 Run 证据） | 开发 | 待审核 | NOT_FOUND_IN_SEARCHED_SCOPE｜已提交独立审核（REVIEW_REQUEST 列明请 Reviewer 独立核查的 5 类重点），复核结论未在搜索范围内找到｜目标 a97fda181a38a502976a3ec544e56c78bbaff1d2｜出处 UNTRACKED: reviewer_packets/20261228_WO-DSB-ADMIN-PARSER-RUN-AND-REVIEW-01/REVIEW_REQUEST.md（E:\workspace\独立站\morrishk-site-upgrade-review 工作区） | PENDING | `a97fda181a…` | D-004, D-101, D-109, D-204, D-206, D-303, D-304, D-305 |
| WO-20261229-0007 | `WO-DSB-PDF-STAGE-B-IMPLEMENTATION-INVENTORY-01` | WO-DSB-PDF-STAGE-B-IMPLEMENTATION-INVENTORY-01 Stage B 当前实现盘点（只读代码/测试/证据盘点） | 开发 | 待审核 | NOT_FOUND_IN_SEARCHED_SCOPE｜包已提交送审（9884b2b 为唯一提交）｜目标 9884b2bde9d921915a12f5b19586b0ac72b3b176｜出处 review/20261226-dsb-pdf-stage-b-implementation-inventory-01 分支提交与包内文件 | PENDING | `9884b2bde9…` | D-501, D-502 |
| WO-20261229-0008 | `WO-DSB-PDF-STAGE-B1-SINGLE-PDF-E2E-VALIDATION-01` | WO-DSB-PDF-STAGE-B1-SINGLE-PDF-E2E-VALIDATION-01 Stage B-1 单 PDF 端到端验证路径（真实 parse_pdf 调用、七阶段、Run Manifest、失败路径、测试） | 开发 | 待验收 | NOT_FOUND_IN_SEARCHED_SCOPE｜交付含 REVIEW_AND_RERUN_GUIDE.md 供复核；独立 Reviewer 结论未在搜索范围内找到（固定包 ZIP 之后的验收记录可能仅存于会话）｜目标 55852f126d50971c67c42f0c2613ae585217adfd｜出处 NON_GIT: C:\Users\Administrator\Doubao\chats\2026-12-22\new-chat\20261227_WO-DSB-PDF-STAGE-B1-SINGLE-PDF-E2E-VALIDATION-01.zip（VALIDATION_REPORT.md） | PENDING | `55852f126d…` | D-004, D-006, D-101, D-104, D-105, D-106, D-107, D-109, D-110, D-202, D-203, D-205, D-501 |
| WO-20261229-0009 | `WO-DSB-MORRISHK-LOCAL-STARTUP-GUIDE-01` | WO-DSB-MORRISHK-LOCAL-STARTUP-GUIDE-01 Ds Bit + Morrishk 本地启动手册交付（5 份文档 + 证据 01～05） | 开发 | 待审核 | NOT_FOUND_IN_SEARCHED_SCOPE｜提交时 Reviewer 复核尚未进行｜目标 00620d2e3a1eb97d5a981b0d45c09a508c1b1798｜出处 reviewer_packets/20261226_WO_DSB_MORRISHK_LOCAL_STARTUP_GUIDE_01/REVIEW_HANDOFF.md @ review/20261226-dsb-morrishk-local-startup-guide-01 | NOT_SUBMITTED | `00620d2e3a…` | M-401 |
| WO-20261229-0010 | `WO-DSB-ADMIN-PG-STARTUP-AND-PRODUCT-MASTER-VERIFY-01` | WO-DSB-ADMIN-PG-STARTUP-AND-PRODUCT-MASTER-VERIFY-01 Admin PostgreSQL 启动与产品主档核验（上一轮已验证交付） | 测试 | 待审核 | NOT_FOUND_IN_SEARCHED_SCOPE｜｜目标 ｜出处 reviewer_packets/20261228_WO-MORRISHK-DSBIT-END-TO-END-INTEGRATION-ASSESSMENT-01/DELIVERY/MORRISHK_FRONTEND_PRODUCT_AUDIT.md @ review/20261229-wo-morrishk-admin-02-stage2c-readiness（工作区 tracked） | PENDING | `a97fda181a…` | D-302 |
| WO-20261229-0011 | `WP-06-01` | WP-06-01 独立审计存储（WP-06-01）：v1.3 技术方案、Owner 文档验收、审批准备（DEFER）、本地第一版实施及 FIX1/FIX2 | 开发 | 已完成 | PASS_WITH_DISCLOSURE｜v1.3 文档复核（d5347d3）；实施线首轮 5ab983d=NEEDS_CHANGES、FIX1 24a43cb=确认两项修复+新缺口、FIX2 a250c59 修复｜目标 d5347d331ade79a0b28475ba07edf1b57a43b35a｜出处 OWNER_DECISION_WO-WP-06-01-DOC-ACCEPTANCE_20261224.md（NON_GIT: C:\Users\Administrator\Doubao\chats\2026-12-22\new-chat\）；docs/wp-06-01-implementation-20261224/TEST_AND_INTEGRITY_REPORT.md @ a250c59（icpdf-extractor） | OWNER_ACCEPTED_WITH_DISCLOSURE | `d5347d331a…` | D-308 |
| WO-20261229-0012 | `WO-WP-06-01-IMPLEMENTATION-01` | WO-WP-06-01-IMPLEMENTATION-01 独立审计存储本地第一版实施（WP-06-01 实施线：首版→FIX1→FIX2） | 开发 | 进行中 | NEEDS_CHANGES｜首轮 5ab983d 两项阻塞；FIX1 24a43cb 确认两项修复并提出元数据/Manifest 一致性新缺口；FIX2 a250c59 已修复并有测试，FIX2 后独立复核结论未找到 | PENDING | `a250c59662…` | D-308 |
| WO-20261229-0013 | `WP-06-02` | WP-06-02 独立审计存储本地隔离非生产环境验证（VG-0 准入 + 27 项用例执行） | 测试 | 已完成 | NOT_FOUND_IN_SEARCHED_SCOPE｜VG-0 与 27 项执行为 Owner 授权窗口内执行；对执行结果的独立 Reviewer 复核结论未在搜索范围内单独定位（Owner 验收记录引用了执行报告与证据）｜目标 f72828ac031e68550d13963b4a86ef087e6ca61e｜出处 WP-06-02_OWNER_DELIVERY_ACCEPTANCE_20261225.md（NON_GIT: C:\Users\Administrator\Doubao\chats\2026-12-22\new-chat\） | OWNER_ACCEPTED | `f72828ac03…` | D-308 |
| WO-20261229-0014 | `WO-PRODUCT-READ-VERIFICATION-01` | WO-PRODUCT-READ-VERIFICATION-01 product.read 实现核实（静态+本地合成测试） | 测试 | 待审核 | NOT_FOUND_IN_SEARCHED_SCOPE｜核实报告为执行方产出，总体判断 PARTIAL（针对基线 818bcad） | PENDING | `516f99dba8…` | D-404, I-101, I-102, I-402, I-403 |
| WO-20261229-0015 | `WO-PRODUCT-READ-REMEDIATION-01` | WO-PRODUCT-READ-REMEDIATION-01 product.read 补救工单（WP-00~WP-05） | 修复 | 进行中 | NOT_FOUND_IN_SEARCHED_SCOPE｜WP-00 为执行方自检停止报告；WP-02 实施独立复核见 WP02 条目｜目标 55ee25143ea58c5e0bbf9fcc0c341e7166ce6279｜出处 WP00_BASELINE_AUTHORIZATION_CHECK.md @55ee251 | NOT_SUBMITTED | `55ee25143e…` | D-401, D-402, D-403, D-404, I-006, I-101, I-406 |
| WO-20261229-0016 | `WP-02` | WP-02 WP-02 product.read 真实可运行实现（RS256 JWT/JWKS、PostgreSQL Repository、D-15 审计） | 开发 | 待审核 | CHANGES_REQUIRED｜第 1 轮（dc50a74 包）；修正后复审 PENDING｜目标 fae096862f8e0a9a7fa10eafff41de5ece72e31e｜出处 reviewer_packets/20261224_WP02_PRODUCT_READ_IMPLEMENTATION_REREVIEW/WP02_REVIEW_INDEX_20261224.md @8f5a84b | PENDING | `1bdefc67e7…` | D-401, D-402, D-403, D-404, I-001, I-006, I-101, I-102, I-104, I-207, I-208, I-402, I-403, I-405, I-406 |
| WO-20261229-0017 | `WP-03` | WP-03 WP-03 product.read 本地端到端集成验证（16 场景 + JWT/JWKS 策略 + PG 只读边界） | 测试 | 待审核 | CHANGES_REQUIRED｜75fceff（f85ec7a）→ CHANGES_REQUIRED；27e7227 修正后结论未在搜索范围内找到｜目标 f85ec7a54a294a6de08e8af6c23a0665c579aaaf｜出处 reviewer_packets/20261224_WP03_PRODUCT_READ_LOCAL_E2E_INTEGRATION_REREVIEW/WP03_REVIEWER_CHANGES_REQUIRED_RESPONSE_20261224.md @ origin/review/20261224-wp03-product-read-local-e2e-rereview | PENDING | `27e7227ac6…` | D-401, D-403, D-404 |
| WO-20261229-0018 | `WO-WP-04-PRODUCT-READ-FUNCTIONAL-INTEGRATION` | WO-WP-04-PRODUCT-READ-FUNCTIONAL-INTEGRATION WP-04 product.read 业务集成验证（业务场景/边界/客户端/只读证据） | 测试 | 待审核 | NOT_FOUND_IN_SEARCHED_SCOPE｜授权记录明确"不代替独立 Reviewer 复核结论"；独立复核结论未在搜索范围内找到｜目标 96ec641547880910ec3989c3f797d666291e0067｜出处 reviewer_packets/20261224_WP04_PRODUCT_READ_FUNCTIONAL_INTEGRATION/WP04_OWNER_AUTHORIZATION_RECORD.md @ origin/review/20261224-wp04-product-read-functional-integration | PENDING | `96ec641547…` | D-201, D-401, D-404, I-001 |
| WO-20261229-0019 | `Q8-AUTH-FRAMEWORK` | Q8-AUTH-FRAMEWORK Q8 RS 侧认证框架实现（P1-2 Q8=A：400/401/403 + WWW-Authenticate，按契约 v4） | 开发 | 待验收 | PASS_WITH_DISCLOSURE｜第四阶段复核（M1′/M2′ + 改名 + 65 处核对），M2′ 附范围说明｜目标 818bcadfbf056337df2c2c598c24ac6689415c46｜出处 reviewer_packets/20261212_Q8_AUTH_FRAMEWORK_818bcad_FOLLOWUP/OWNER_DECISION_Q8_PUSH_20261212.md @ review/20261212-q8-auth-framework（18afee9） | PENDING | `818bcadfbf…` | D-401, D-404 |
| WO-20261229-0020 | `WO-WP-05-EVIDENCE-READ-CONTRACT-AND-DATA-MAPPING` | WO-WP-05-EVIDENCE-READ-CONTRACT-AND-DATA-MAPPING evidence.read 契约与数据映射设计（只读调查+契约草案） | 开发 | 待审核 | NOT_FOUND_IN_SEARCHED_SCOPE｜未见复核结论｜目标 8a5928d8dbbb87979c46a885d545c5a53a06df15｜出处 README_WP05_DELIVERY.md @8a5928d | PENDING | `8a5928d8db…` | D-405, I-007, I-107, I-502 |
| WO-20261229-0021 | `WO-DSBIT-KEYCLOAK-LOCAL-DEPLOY-01` | WO-DSBIT-KEYCLOAK-LOCAL-DEPLOY-01 Keycloak 本地部署（127.0.0.1:8081，Realm dsbit-business-api，合成 Client，KC-01～KC-14 验收） | 部署 | 进行中 | CHANGES_REQUIRED｜首版 6721ff73 复核 → CHANGES_REQUIRED（KCF-01～KCF-04）；R1 整改（abae218）后结论未在搜索范围内找到｜目标 abae2188601660bea2aa4eb02db6931755f76ee1｜出处 WO-DSBIT-KEYCLOAK-LOCAL-DEPLOY-01_REMEDIATION_DELIVERY_20261225.md（NON_GIT: C:\Users\Administrator\Doubao\chats\2026-12-22\new-chat\） | PENDING | `abae218860…` | D-402, I-002, I-403 |
| WO-20261229-0022 | `WO-NEXT-FUNCTION-FLOW-01` | WO-NEXT-FUNCTION-FLOW-01 下一功能流程状态核对（READY_TASK_COUNT: 0；WP-06-02 选为下一候选） | 开发 | 待审核 | NOT_FOUND_IN_SEARCHED_SCOPE｜提交 Owner/独立 Reviewer；复核结论未在搜索范围内找到｜目标 ef0aedac6ecd36cef4184a6ebc7b2af432ec53de｜出处 reviewer_packets/20261224_WO-NEXT-FUNCTION-FLOW-01/NEXT_FUNCTION_FLOW_EXECUTION_REPORT.md @ origin/review/20261224-wo-next-function-flow-01 | NOT_SUBMITTED | `ef0aedac6e…` | — |
| WO-20261229-0023 | `WO-INT-01` | WO-INT-01 Morrishk ↔ Ds Bit Business API 契约与安全语义决策工单 | 开发 | 已完成 | PASS_WITH_DISCLOSURE｜Gemini 独立代审（方式披露 R-01/F-01/F-02）｜目标 66af832453322776ae1002ac3cce59980a175c6a｜出处 reviewer_packets/WO-INT-01_POST_REVIEW/WO-INT-01_OWNER_ACCEPTANCE_RECORD.md（UNTRACKED_LOCAL_FILE，2026-12-28） | OWNER_ACCEPTED_WITH_DISCLOSURE | `66af832453…` | I-001, I-004, I-005, I-006, I-007, I-008, I-009, I-101, I-102, I-104, I-105, I-205, I-208, I-209, I-301, I-501, I-502, I-504, I-505 |
| WO-20261229-0024 | `WO-MORRISHK-DSBIT-END-TO-END-INTEGRATION-ASSESSMENT-01` | WO-MORRISHK-DSBIT-END-TO-END-INTEGRATION-ASSESSMENT-01 Morrishk–Ds Bit 端到端集成只读跨项目盘点（9 份报告） | 开发 | 已完成 | NOT_FOUND_IN_SEARCHED_SCOPE｜｜目标 2fcb41cc8b2129d0243836f6333079bc12e72114｜出处 reviewer_packets/WO-INT-01/WORK_ORDER.md @66af832 前置评审结果栏 | OWNER_ACCEPTED_WITH_DISCLOSURE | `2fcb41cc8b…` | I-202, I-209, I-301, I-401, I-504 |
| WO-20261229-0025 | `WO-MORRISHK-SITE-FOUNDATION-03` | WO-MORRISHK-SITE-FOUNDATION-03 真实 Ds Bit Provider 接入准备与联调方案设计（9 份文档） | 开发 | 已完成 | NOT_FOUND_IN_SEARCHED_SCOPE｜须独立 Reviewer 复核+Owner 验收后才完成 §8 闭环；Owner 侧已 OWNER_ACCEPTED（材料交付）｜目标 c672dbe002a1a215cc0c7c1e12a4b75c47fc6ef2｜出处 NEXT_PHASE_READINESS_SUMMARY.md @c672dbe | OWNER_ACCEPTED | `c672dbe002…` | I-202, I-401, I-506, M-104, M-107 |
| WO-20261229-0026 | `WO-MORRISHK-SITE-FOUNDATION-04` | WO-MORRISHK-SITE-FOUNDATION-04 WP-A：真实 Ds Bit Provider 接入前置条件收敛（15 份 OD 决策简报+21 份 EC 确认函） | 开发 | 已完成 | PASS_WITH_DISCLOSURE｜第 1 轮 @075c17f=CHANGES_REQUIRED；修订链 922a8f1→5f1988e→6602de0 复审=PASS_WITH_DISCLOSURE（披露：提交 unsigned、哈希复算边界）｜目标 6602de003ab739ef100e1eb20b6016478d859ab1｜出处 NEXT_PHASE_IMPLEMENTATION_RECOMMENDATION.md §0 时点3/5 @2c59ddb | OWNER_ACCEPTED | `6602de003a…` | I-001, I-009, I-105, I-106, I-203, I-407, I-506, M-006, M-104, M-105, M-108 |
| WO-20261229-0027 | `WO-WPA-EC-PRIORITY3-REPAIR-01` | WO-WPA-EC-PRIORITY3-REPAIR-01 WP-A Priority-3 三份 EC 确认函结构修复与送批 | 修复 | 进行中 | NOT_FOUND_IN_SEARCHED_SCOPE｜待 Owner 审批；独立复核未见于检索范围｜目标 e796ada4342ba860ea397ab679f9d613e4f20912｜出处 20261226_WPA_PRIORITY3_EC_FINALIZATION_FOR_APPROVAL.md @e796ada | PENDING | `e796ada434…` | I-009, I-506 |
| WO-20261229-0028 | `WO-Q10CD-K1-PARAM-DECISION-20261223-01` | WO-Q10CD-K1-PARAM-DECISION-20261223-01 Q10c/Q10d/K1 参数决策简报（含 JWT 签名密钥责任） | 开发 | 待验收 | PASS_WITH_DISCLOSURE｜R1 按 fb312ce CHANGES_REQUIRED 修订；R2 按 cc43878 意见修订；R2(8918984) 复核 PASS_WITH_DISCLOSURE｜目标 8918984995ebb032f27b41480bd702130475c5e3｜出处 OWNER_DECISION_Q3A_Q10C_Q10D_20261224.md @8884202 | PENDING | `88842022f6…` | I-004, I-005, I-008, I-406 |
| WO-20261229-0029 | `WO-Q3A-REASSESS-001` | WO-Q3A-REASSESS-001 WO-Q3A-REASSESS-001 Ory Hydra 非生产受控 PoC 评估与 Q3A 授权服务器重评估 | 测试 | 待审核 | PASS_WITH_DISCLOSURE｜第三轮定点复核（内容 PASS、哈希核验 PENDING）｜目标 ab79fba3ac7d0cf93ea8e5b8a409043155bf037a｜出处 ORY_HYDRA_POC_EVAL_REPORT_20261223.md @ab79fba | PENDING | `ab79fba3ac…` | I-003, I-008 |
| WO-20261229-0030 | `WO-IQ10-IQ22-RQ-COLLECTION` | WO-IQ10-IQ22-RQ-COLLECTION IQ-10/IQ-22 运维与安全书面确认收集 | 开发 | 进行中 | NOT_FOUND_IN_SEARCHED_SCOPE｜验收条件要求独立 Reviewer 复核（尚未见复核结论）｜目标 2f0d348fa35f1ce03170355803c2ddd3e21a10b5｜出处 OWNER_DECISION_WO_IQ10_IQ22_RQ_COLLECTION_20261224.md @2f0d348 | NOT_SUBMITTED | `2f0d348fa3…` | I-002, I-008, I-009 |
| WO-20261229-0031 | `WO-IQ10-IQ22-SELF-VERIFICATION-T02` | WO-IQ10-IQ22-SELF-VERIFICATION-T02 IQ-10/IQ-22 自核子工单（Owner 单人角色组合） | 开发 | 进行中 | NOT_FOUND_IN_SEARCHED_SCOPE｜要求独立 Reviewer 只读复核（结论未在检索范围内见到）｜目标 c3b53b02ded005f439819f1620fa4c6dc9fa5e1d｜出处 OWNER_DECISION_WO_IQ10_IQ22_SELF_VERIFICATION_T02_20261224.md @e414aeb | NOT_SUBMITTED | `e414aeba7e…` | I-002, I-009 |
| WO-20261229-0032 | `WO_OD_Q3A_04` | WO_OD_Q3A_04 Admin API 安全加固（隔离非生产环境 ENV-Q3A-04-ISOLATED-01：网络隔离、mTLS 代理与 RBAC、私钥响应清洗、审计与责任控制、G1～G4） | 开发 | 进行中 | NOT_FOUND_IN_SEARCHED_SCOPE｜R1 材料已上传（reviewer_uploads/20261223_OD_Q3A_04_R1）；独立整体验收结论未在搜索范围内找到｜目标 2a249906ae9da06db70b67fe512ea5082c97b320｜出处 reviewer_packets/20261224_WO-NEXT-FUNCTION-FLOW-01/NEXT_FUNCTION_FLOW_STATUS.md @ origin/review/20261224-wo-next-function-flow-01 | PENDING | `2a249906ae…` | D-308 |
| WO-20261229-0033 | `WO-MORRISHK-ADMIN-01` | WO-MORRISHK-ADMIN-01 Morrishk 旧站后台管理系统第一期建设（Stage 0 基线/差距包 + Stage 1 管理员认证 API 与独立 SPA） | 开发 | 进行中 | Stage 0：PASS_WITH_DISCLOSURE（执行方登记，报告原件未找到）；Stage 1：Reviewer 提出 F-01～F-06（原件未找到），F-01～F-04 修正至今未进入任何固定提交 | PENDING | `5631c958bc…` | M-301, M-305, M-307, M-309, M-401, M-405 |
| WO-20261229-0034 | `WO-MORRISHK-ADMIN-02` | WO-MORRISHK-ADMIN-02 Morrishk Admin 产品管理功能开发（Stage 2-A 设计 R0–R3 / Stage 2-B 只读 / Stage 2-C readiness R1–R4 / Stage 2-C 写入 R5 / UI 启用） | 开发 | 进行中 | NOT_FOUND_IN_SEARCHED_SCOPE｜Stage 2-A R2 = PASS_WITH_DISCLOSURE、Stage 2-C readiness 得 F-R01 等结论均为执行方登记（原件未找到）；R4-01(19d9b86)/e37fd99/ab7acbc/058d4c3 无送审包 | PENDING | `ab7acbc728…` | M-104, M-205, M-301, M-302, M-303, M-304, M-305, M-306, M-309, M-310, M-403 |
| WO-20261229-0035 | `WO-WEB-PRODUCT-QUERY-LOCAL-01` | WO-WEB-PRODUCT-QUERY-LOCAL-01 本地合成产品查询闭环（Yii2 ProductQueryController + Next.js 前端接入 + E2E，原始交付 3283f66 与修订 R1 0146cee） | 开发 | 待验收 | PASS_WITH_DISCLOSURE｜首轮复审（Rev1 维持）；P2-01/P3-01/P3-02 已由 R1 修复闭环，R1-P3-01 登记为 BACKLOG｜目标 3283f66（原始）→ 0146cee（R1）｜出处 E:\workspace\.scratch\wo-local01-r1-owner-decision-review-push.md（Owner 决定登记，执行方记录）；reviewer_packets/20261226_WO_WEB_PRODUCT_QUERY_LOCAL_01_R1/REVIEW_HANDOFF.md @ 560eda2（Reviewer 报告原件 NOT_FOUND_IN_SEARCHED_SCOPE） | PENDING | `0146cee49a…` | I-201, I-301, I-302, I-304, I-306, I-408, M-101, M-102, M-103, M-106, M-401 |
| WO-20261229-0036 | `WO-MORRISHK-SITE-FOUNDATION-01` | WO-MORRISHK-SITE-FOUNDATION-01 Morrishk 站点第一阶段基座：Mock-first 双闭环（Next.js 前端 Mock + Yii2 合成 Mock Provider、发布过滤、缓存单飞、询价幂等） | 开发 | 已完成 | PASS_WITH_DISCLOSURE｜工单规划 R2（389d16b，状态块原文见 quote）；实施轮 F-01/F-02/F-03 经 R1–R4 修正，最终 fd25ab5 为 Reviewer PASS_WITH_DISCLOSURE（F-01/F-02/F-03 CLOSED，执行方登记）｜目标 389d16b87c6b7f5440e76ec190ace58f8c2956dc｜出处 app repo @ fd25ab5 docs/implementation/WO-MORRISHK-SITE-FOUNDATION-01/OWNER_AUTHORIZATION_AND_REVIEW.md §2（执行方按 Owner 要求保存的审计记录，内含 Reviewer R2 状态块原文）；实施轮结论引用于审核包 20261225_MORRISHK_SITE_FOUNDATION_03_PREP/NEXT_PHASE_READINESS_SUMMARY.md @ c672dbe（Reviewer 报告原件 NOT_FOUND_IN_SEARCHED_SCOPE） | OWNER_ACCEPTED | `fd25ab5811…` | I-103, I-201, I-203, I-207, I-208, I-210, I-211, I-303, I-305, I-404, I-405, M-001, M-003, M-004, M-005, M-006, M-101, M-102, M-103, M-106, M-107, M-108, M-201, M-204, M-401, M-403 |
| WO-20261229-0037 | `WO-MORRISHK-SITE-PLANNING-01` | WO-MORRISHK-SITE-PLANNING-01 Morrishk 站点第一阶段规划工单（现状盘点 + WO-MORRISHK-SITE-FOUNDATION-01 工单编制，v0.1/R1/R2 三轮） | 开发 | 已完成 | PASS_WITH_DISCLOSURE｜R2_TARGETED_REREVIEW（R2=389d16b）；v0.1 早期 PASS_WITH_DISCLOSURE 被 CHANGES_REQUIRED(F-01～F-05) 取代；R1=bf0cf95 CHANGES_REQUIRED（F-01～F-04 CLOSED、F-05 PARTIALLY_CLOSED）｜目标 0435cd3 → bf0cf95 → 389d16b｜出处 app repo @ fd25ab5 docs/implementation/WO-MORRISHK-SITE-FOUNDATION-01/OWNER_AUTHORIZATION_AND_REVIEW.md §2 复核历史表与 R2 状态块（执行方保存的审计记录；Reviewer 报告原件 NOT_FOUND_IN_SEARCHED_SCOPE） | OWNER_ACCEPTED | `389d16b87c…` | — |
| WO-20261229-0038 | `WP-SEC-01A` | WP-SEC-01A 旧站后台 admin auth/CSRF 安全加固（统一仓库基线上进行中） | 修复 | 进行中 | NOT_FOUND_IN_SEARCHED_SCOPE｜｜目标 ｜出处 审核仓库与 .scratch 无 WP-SEC-01A 送审包或复核记录 | NOT_SUBMITTED | `—` | M-301, M-405 |

### 2.2 识别但未导入的编号

| 编号 | 名称 | 未导入原因 |
|---|---|---|
| `WO-INT-02 ～ WO-INT-10` | 端到端评估路线图中的 9 个提案工单 | 全部 PROPOSED_NOT_APPROVED、未启动；按“不自动创建下一批业务开发工单”不导入 |
| `WP-ADMIN-01 ～ WP-ADMIN-08` | WO-DSB-ADMIN-01 D11 中的规划工作包 | 仅为计划（阶段 A～F），未执行；已作为 WO-DSB-ADMIN-01 的别名记录 |
| `WP-06-03 ～ WP-06-06` | 审计存储技术方案后续工作包 | 仅规划，无实施授权与交付 |
| `WO_OD_Q3A_06 / Q3A-05` | Q3A 补救工单与草案 | 仅内容评审，实施 NOT_GRANTED，未启动 |
| `P1-2 契约 v4 冻结决定包` | product.read 契约 v4 CONTRACT_FROZEN（7d23704） | Owner 决定包，不是工单；作为 I-001、D-401 等功能点的证据引用 |
| `P1-2-IQ 签署归档（20261222）` | IQ-10/11/21/12 责任方确认稿归档 | 治理归档包，无工单编号；作为 I-004、I-009 的证据引用 |
| `OD-Q3A 设计线` | OD-Q3A-03 设计评审、Q3A 选项重评估材料 | 设计/复评材料，无独立工单编号；相关 PoC 已并入 WO-Q3A-REASSESS-001 |
| `WO-DSH-BOOTSTRAP-01` | DSH 调度工具能力盘点与治理文档 | 属调度工具治理，不是 Morrishk/Ds Bit 业务工单；R1 修订待第二轮独立复核 |
| `WO-WP-06-01-* / WP-06-02-* 子步骤` | DOC-ACCEPTANCE、OWNER-APPROVAL-01、APPROVAL-READINESS、VG-0、FULL-27 等 | WP-06-01 / WP-06-02 的过程步骤，已作为别名记录 |
| `P0-2 / Session B / Gate 6A / S2B` | Ds Bit 早期设计、安全合并与解析器主线 | 设计/治理包或解析器主线提交，无工单编号 |
| `Morrishk 旧站 Round 32–44 / fix/morrishk-v1-runtime-defects` | v1 验收期缺陷修复（95fa092、d740112、af4765f、23f9986）与 R38/R39/R43 兼容安全轮次 | 版本评审轮次，无工单编号；修复分支均不在 main；仅在功能点备注中引用为证据 |
| `Session-C 合仓 / feat/morrishk-website-implementation` | Next.js 与 Yii2 合仓（main 963c276）及早期 SEO 实现分支 | 仓库集成与早期实现提交，无工单编号；已并入 main，仅在功能点备注中引用 |
| `V1.1 客户文件修订 R1–R4.2 / 客户商务包` | 客户商务文档修订与签署包 | 客户文档轮次，非编码工单；签署/接受状态未找到 |
| `WO-MORRISHK-SITE-FOUNDATION-02` | 按编号序列应存在的工单 | 两仓库与全分支检索均无命中（编号跳过），待 Owner 确认 |

## 3. 功能点与工单映射

| 工单 | 关联功能点（） |
|---|---|
| `WO-DSB-ADMIN-01` | 4：D-201, D-208, D-301, D-302 |
| `WO-DSB-ADMIN-02` | 0：— |
| `WO-DSB-ADMIN-03` | 8：D-005, D-207, D-301, D-302, D-303, D-305, D-306, D-308 |
| `WO-DSB-ADMIN-PDF-INGESTION-T2-IMPLEMENTATION-01` | 16：D-001, D-002, D-003, D-005, D-006, D-102, D-103, D-104, D-105, D-106, D-107, D-108, D-109, D-302, D-303, D-305 |
| `WO-DSB-ADMIN-PDF-10-DOCUMENTS-INGESTION-01` | 4：D-001, D-207, D-306, D-308 |
| `WO-DSB-ADMIN-PARSER-RUN-AND-REVIEW-01` | 8：D-004, D-101, D-109, D-204, D-206, D-303, D-304, D-305 |
| `WO-DSB-PDF-STAGE-B-IMPLEMENTATION-INVENTORY-01` | 2：D-501, D-502 |
| `WO-DSB-PDF-STAGE-B1-SINGLE-PDF-E2E-VALIDATION-01` | 13：D-004, D-006, D-101, D-104, D-105, D-106, D-107, D-109, D-110, D-202, D-203, D-205, D-501 |
| `WO-DSB-MORRISHK-LOCAL-STARTUP-GUIDE-01` | 1：M-401 |
| `WO-DSB-ADMIN-PG-STARTUP-AND-PRODUCT-MASTER-VERIFY-01` | 1：D-302 |
| `WP-06-01` | 1：D-308 |
| `WO-WP-06-01-IMPLEMENTATION-01` | 1：D-308 |
| `WP-06-02` | 1：D-308 |
| `WO-PRODUCT-READ-VERIFICATION-01` | 5：D-404, I-101, I-102, I-402, I-403 |
| `WO-PRODUCT-READ-REMEDIATION-01` | 7：D-401, D-402, D-403, D-404, I-006, I-101, I-406 |
| `WP-02` | 15：D-401, D-402, D-403, D-404, I-001, I-006, I-101, I-102, I-104, I-207, I-208, I-402, I-403, I-405, I-406 |
| `WP-03` | 3：D-401, D-403, D-404 |
| `WO-WP-04-PRODUCT-READ-FUNCTIONAL-INTEGRATION` | 4：D-201, D-401, D-404, I-001 |
| `Q8-AUTH-FRAMEWORK` | 2：D-401, D-404 |
| `WO-WP-05-EVIDENCE-READ-CONTRACT-AND-DATA-MAPPING` | 4：D-405, I-007, I-107, I-502 |
| `WO-DSBIT-KEYCLOAK-LOCAL-DEPLOY-01` | 3：D-402, I-002, I-403 |
| `WO-NEXT-FUNCTION-FLOW-01` | 0：— |
| `WO-INT-01` | 19：I-001, I-004, I-005, I-006, I-007, I-008, I-009, I-101, I-102, I-104, I-105, I-205, I-208, I-209, I-301, I-501, I-502, I-504, I-505 |
| `WO-MORRISHK-DSBIT-END-TO-END-INTEGRATION-ASSESSMENT-01` | 5：I-202, I-209, I-301, I-401, I-504 |
| `WO-MORRISHK-SITE-FOUNDATION-03` | 5：I-202, I-401, I-506, M-104, M-107 |
| `WO-MORRISHK-SITE-FOUNDATION-04` | 11：I-001, I-009, I-105, I-106, I-203, I-407, I-506, M-006, M-104, M-105, M-108 |
| `WO-WPA-EC-PRIORITY3-REPAIR-01` | 2：I-009, I-506 |
| `WO-Q10CD-K1-PARAM-DECISION-20261223-01` | 4：I-004, I-005, I-008, I-406 |
| `WO-Q3A-REASSESS-001` | 2：I-003, I-008 |
| `WO-IQ10-IQ22-RQ-COLLECTION` | 3：I-002, I-008, I-009 |
| `WO-IQ10-IQ22-SELF-VERIFICATION-T02` | 2：I-002, I-009 |
| `WO_OD_Q3A_04` | 1：D-308 |
| `WO-MORRISHK-ADMIN-01` | 6：M-301, M-305, M-307, M-309, M-401, M-405 |
| `WO-MORRISHK-ADMIN-02` | 11：M-104, M-205, M-301, M-302, M-303, M-304, M-305, M-306, M-309, M-310, M-403 |
| `WO-WEB-PRODUCT-QUERY-LOCAL-01` | 11：I-201, I-301, I-302, I-304, I-306, I-408, M-101, M-102, M-103, M-106, M-401 |
| `WO-MORRISHK-SITE-FOUNDATION-01` | 26：I-103, I-201, I-203, I-207, I-208, I-210, I-211, I-303, I-305, I-404, I-405, M-001, M-003, M-004, M-005, M-006, M-101, M-102, M-103, M-106, M-107, M-108, M-201, M-204, M-401, M-403 |
| `WO-MORRISHK-SITE-PLANNING-01` | 0：— |
| `WP-SEC-01A` | 2：M-301, M-405 |

- 已关联工单的功能点：**110 / 128**；未关联：**18**（主要是尚无实现证据的规划功能）。
- 关联到多个工单的功能点：64 个 — M-006←WO-MORRISHK-SITE-FOUNDATION-04, WO-MORRISHK-SITE-FOUNDATION-01; M-101←WO-WEB-PRODUCT-QUERY-LOCAL-01, WO-MORRISHK-SITE-FOUNDATION-01; M-102←WO-WEB-PRODUCT-QUERY-LOCAL-01, WO-MORRISHK-SITE-FOUNDATION-01; M-103←WO-WEB-PRODUCT-QUERY-LOCAL-01, WO-MORRISHK-SITE-FOUNDATION-01; M-104←WO-MORRISHK-SITE-FOUNDATION-03, WO-MORRISHK-SITE-FOUNDATION-04, WO-MORRISHK-ADMIN-02; M-106←WO-WEB-PRODUCT-QUERY-LOCAL-01, WO-MORRISHK-SITE-FOUNDATION-01; M-107←WO-MORRISHK-SITE-FOUNDATION-03, WO-MORRISHK-SITE-FOUNDATION-01; M-108←WO-MORRISHK-SITE-FOUNDATION-04, WO-MORRISHK-SITE-FOUNDATION-01; M-301←WO-MORRISHK-ADMIN-01, WO-MORRISHK-ADMIN-02, WP-SEC-01A; M-305←WO-MORRISHK-ADMIN-01, WO-MORRISHK-ADMIN-02; M-309←WO-MORRISHK-ADMIN-01, WO-MORRISHK-ADMIN-02; M-401←WO-DSB-MORRISHK-LOCAL-STARTUP-GUIDE-01, WO-MORRISHK-ADMIN-01, WO-WEB-PRODUCT-QUERY-LOCAL-01, WO-MORRISHK-SITE-FOUNDATION-01; M-403←WO-MORRISHK-ADMIN-02, WO-MORRISHK-SITE-FOUNDATION-01; M-405←WO-MORRISHK-ADMIN-01, WP-SEC-01A; D-001←WO-DSB-ADMIN-PDF-INGESTION-T2-IMPLEMENTATION-01, WO-DSB-ADMIN-PDF-10-DOCUMENTS-INGESTION-01; D-004←WO-DSB-ADMIN-PARSER-RUN-AND-REVIEW-01, WO-DSB-PDF-STAGE-B1-SINGLE-PDF-E2E-VALIDATION-01; D-005←WO-DSB-ADMIN-03, WO-DSB-ADMIN-PDF-INGESTION-T2-IMPLEMENTATION-01; D-006←WO-DSB-ADMIN-PDF-INGESTION-T2-IMPLEMENTATION-01, WO-DSB-PDF-STAGE-B1-SINGLE-PDF-E2E-VALIDATION-01; D-101←WO-DSB-ADMIN-PARSER-RUN-AND-REVIEW-01, WO-DSB-PDF-STAGE-B1-SINGLE-PDF-E2E-VALIDATION-01; D-104←WO-DSB-ADMIN-PDF-INGESTION-T2-IMPLEMENTATION-01, WO-DSB-PDF-STAGE-B1-SINGLE-PDF-E2E-VALIDATION-01; D-105←WO-DSB-ADMIN-PDF-INGESTION-T2-IMPLEMENTATION-01, WO-DSB-PDF-STAGE-B1-SINGLE-PDF-E2E-VALIDATION-01; D-106←WO-DSB-ADMIN-PDF-INGESTION-T2-IMPLEMENTATION-01, WO-DSB-PDF-STAGE-B1-SINGLE-PDF-E2E-VALIDATION-01; D-107←WO-DSB-ADMIN-PDF-INGESTION-T2-IMPLEMENTATION-01, WO-DSB-PDF-STAGE-B1-SINGLE-PDF-E2E-VALIDATION-01; D-109←WO-DSB-ADMIN-PDF-INGESTION-T2-IMPLEMENTATION-01, WO-DSB-ADMIN-PARSER-RUN-AND-REVIEW-01, WO-DSB-PDF-STAGE-B1-SINGLE-PDF-E2E-VALIDATION-01; D-201←WO-DSB-ADMIN-01, WO-WP-04-PRODUCT-READ-FUNCTIONAL-INTEGRATION; D-207←WO-DSB-ADMIN-03, WO-DSB-ADMIN-PDF-10-DOCUMENTS-INGESTION-01; D-301←WO-DSB-ADMIN-01, WO-DSB-ADMIN-03; D-302←WO-DSB-ADMIN-01, WO-DSB-ADMIN-03, WO-DSB-ADMIN-PDF-INGESTION-T2-IMPLEMENTATION-01, WO-DSB-ADMIN-PG-STARTUP-AND-PRODUCT-MASTER-VERIFY-01; D-303←WO-DSB-ADMIN-03, WO-DSB-ADMIN-PDF-INGESTION-T2-IMPLEMENTATION-01, WO-DSB-ADMIN-PARSER-RUN-AND-REVIEW-01; D-305←WO-DSB-ADMIN-03, WO-DSB-ADMIN-PDF-INGESTION-T2-IMPLEMENTATION-01, WO-DSB-ADMIN-PARSER-RUN-AND-REVIEW-01; D-306←WO-DSB-ADMIN-03, WO-DSB-ADMIN-PDF-10-DOCUMENTS-INGESTION-01; D-308←WO-DSB-ADMIN-03, WO-DSB-ADMIN-PDF-10-DOCUMENTS-INGESTION-01, WP-06-01, WO-WP-06-01-IMPLEMENTATION-01, WP-06-02, WO_OD_Q3A_04; D-401←WO-PRODUCT-READ-REMEDIATION-01, WP-02, WP-03, WO-WP-04-PRODUCT-READ-FUNCTIONAL-INTEGRATION, Q8-AUTH-FRAMEWORK; D-402←WO-PRODUCT-READ-REMEDIATION-01, WP-02, WO-DSBIT-KEYCLOAK-LOCAL-DEPLOY-01; D-403←WO-PRODUCT-READ-REMEDIATION-01, WP-02, WP-03; D-404←WO-PRODUCT-READ-VERIFICATION-01, WO-PRODUCT-READ-REMEDIATION-01, WP-02, WP-03, WO-WP-04-PRODUCT-READ-FUNCTIONAL-INTEGRATION, Q8-AUTH-FRAMEWORK; D-501←WO-DSB-PDF-STAGE-B-IMPLEMENTATION-INVENTORY-01, WO-DSB-PDF-STAGE-B1-SINGLE-PDF-E2E-VALIDATION-01; I-001←WP-02, WO-WP-04-PRODUCT-READ-FUNCTIONAL-INTEGRATION, WO-INT-01, WO-MORRISHK-SITE-FOUNDATION-04; I-002←WO-DSBIT-KEYCLOAK-LOCAL-DEPLOY-01, WO-IQ10-IQ22-RQ-COLLECTION, WO-IQ10-IQ22-SELF-VERIFICATION-T02; I-004←WO-INT-01, WO-Q10CD-K1-PARAM-DECISION-20261223-01; I-005←WO-INT-01, WO-Q10CD-K1-PARAM-DECISION-20261223-01; I-006←WO-PRODUCT-READ-REMEDIATION-01, WP-02, WO-INT-01; I-007←WO-WP-05-EVIDENCE-READ-CONTRACT-AND-DATA-MAPPING, WO-INT-01; I-008←WO-INT-01, WO-Q10CD-K1-PARAM-DECISION-20261223-01, WO-Q3A-REASSESS-001, WO-IQ10-IQ22-RQ-COLLECTION; I-009←WO-INT-01, WO-MORRISHK-SITE-FOUNDATION-04, WO-WPA-EC-PRIORITY3-REPAIR-01, WO-IQ10-IQ22-RQ-COLLECTION, WO-IQ10-IQ22-SELF-VERIFICATION-T02; I-101←WO-PRODUCT-READ-VERIFICATION-01, WO-PRODUCT-READ-REMEDIATION-01, WP-02, WO-INT-01; I-102←WO-PRODUCT-READ-VERIFICATION-01, WP-02, WO-INT-01; I-104←WP-02, WO-INT-01; I-105←WO-INT-01, WO-MORRISHK-SITE-FOUNDATION-04; I-201←WO-WEB-PRODUCT-QUERY-LOCAL-01, WO-MORRISHK-SITE-FOUNDATION-01; I-202←WO-MORRISHK-DSBIT-END-TO-END-INTEGRATION-ASSESSMENT-01, WO-MORRISHK-SITE-FOUNDATION-03; I-203←WO-MORRISHK-SITE-FOUNDATION-04, WO-MORRISHK-SITE-FOUNDATION-01; I-207←WP-02, WO-MORRISHK-SITE-FOUNDATION-01; I-208←WP-02, WO-INT-01, WO-MORRISHK-SITE-FOUNDATION-01; I-209←WO-INT-01, WO-MORRISHK-DSBIT-END-TO-END-INTEGRATION-ASSESSMENT-01; I-301←WO-INT-01, WO-MORRISHK-DSBIT-END-TO-END-INTEGRATION-ASSESSMENT-01, WO-WEB-PRODUCT-QUERY-LOCAL-01; I-401←WO-MORRISHK-DSBIT-END-TO-END-INTEGRATION-ASSESSMENT-01, WO-MORRISHK-SITE-FOUNDATION-03; I-402←WO-PRODUCT-READ-VERIFICATION-01, WP-02; I-403←WO-PRODUCT-READ-VERIFICATION-01, WP-02, WO-DSBIT-KEYCLOAK-LOCAL-DEPLOY-01; I-405←WP-02, WO-MORRISHK-SITE-FOUNDATION-01; I-406←WO-PRODUCT-READ-REMEDIATION-01, WP-02, WO-Q10CD-K1-PARAM-DECISION-20261223-01; I-502←WO-WP-05-EVIDENCE-READ-CONTRACT-AND-DATA-MAPPING, WO-INT-01; I-504←WO-INT-01, WO-MORRISHK-DSBIT-END-TO-END-INTEGRATION-ASSESSMENT-01; I-506←WO-MORRISHK-SITE-FOUNDATION-03, WO-MORRISHK-SITE-FOUNDATION-04, WO-WPA-EC-PRIORITY3-REPAIR-01

## 4. Git 提交与测试证据完整性

| 工单 | 提交（已核验/已列） | 测试证据 | Reviewer 原文出处 | Owner 决定原文出处 | 置信度 |
|---|---|---|---|---|---|
| `WO-DSB-ADMIN-01` | 0/0 | 有 | reviewer_packets/20261226_DSBIT_ADMIN_01_OWNER_ACCEPTANCE.md @ review/20261226-dsbit-admin-planning-01（morrishk-site-upgrade-review） | reviewer_packets/20261226_DSBIT_ADMIN_01_OWNER_ACCEPTANCE.md @ review/20261226-dsbit-admin-planning-01 | high |
| `WO-DSB-ADMIN-02` | 0/0 | 有 | reviewer_packets/20261226_DSBIT_ADMIN_02_OWNER_ACCEPTANCE.md @ review/20261226-dsbit-admin-02-readiness | reviewer_packets/20261226_DSBIT_ADMIN_02_OWNER_ACCEPTANCE.md @ review/20261226-dsbit-admin-02-readiness | high |
| `WO-DSB-ADMIN-03` | 6/6 | 有 | reviewer_packets/20261226_DSBIT_ADMIN_03_CLOSURE/OWNER_ACCEPTANCE_RECORD.md @ review/20261226-dsbit-admin-02-readiness | reviewer_packets/20261226_DSBIT_ADMIN_03_CLOSURE/OWNER_ACCEPTANCE_RECORD.md @ review/20261226-dsbit-admin-02-readiness | high |
| `WO-DSB-ADMIN-PDF-INGESTION-T2-IMPLEMENTATION-01` | 5/5 | 有 | UNTRACKED: reviewer_packets/20261228_WO-DSB-ADMIN-PDF-INGESTION-T2-IMPLEMENTATION-01-R1_OWNER_ACCEPTANCE_DECISION.md（E:\workspace\独立站\morrishk-site-upgrade-review 工作区） | UNTRACKED: reviewer_packets/20261228_WO-DSB-ADMIN-PDF-INGESTION-T2-IMPLEMENTATION-01-R1_OWNER_ACCEPTANCE_DECISION.md | high |
| `WO-DSB-ADMIN-PDF-10-DOCUMENTS-INGESTION-01` | 0/0 | 有 | reviewer_packets/20261228_WO-DSB-ADMIN-PDF-10-DOCUMENTS-INGESTION-01-T1-REVIEW-FIX-01_REVIEW_REQUEST.md @ review/20261228-...-t1-review-fix-01 | reviewer_packets/20261228_WO-DSB-ADMIN-PDF-10-DOCUMENTS-INGESTION-01-LAYER1-DB-INFRASTRUCTURE/LAYER1_IMPLEMENTATION_REPORT.md @ review/20261228-...-layer1-db-infrastructure（5f6f609） | medium |
| `WO-DSB-ADMIN-PARSER-RUN-AND-REVIEW-01` | 1/1 | 有 | UNTRACKED: reviewer_packets/20261228_WO-DSB-ADMIN-PARSER-RUN-AND-REVIEW-01/REVIEW_REQUEST.md（E:\workspace\独立站\morrishk-site-upgrade-review 工作区） | UNTRACKED: reviewer_packets/20261228_WO-DSB-ADMIN-PARSER-RUN-AND-REVIEW-01/REVIEW_REQUEST.md | medium |
| `WO-DSB-PDF-STAGE-B-IMPLEMENTATION-INVENTORY-01` | 1/1 | 有 | review/20261226-dsb-pdf-stage-b-implementation-inventory-01 分支提交与包内文件 | review/20261226-dsb-pdf-stage-b-implementation-inventory-01 @ 9884b2b 及后续分支检索 | high |
| `WO-DSB-PDF-STAGE-B1-SINGLE-PDF-E2E-VALIDATION-01` | 1/1 | 有 | NON_GIT: C:\Users\Administrator\Doubao\chats\2026-12-22\new-chat\20261227_WO-DSB-PDF-STAGE-B1-SINGLE-PDF-E2E-VALIDATION-01.zip（VALIDATION_REPORT.md） | UNTRACKED: reviewer_packets/20261228_WO-DSB-ADMIN-PDF-INGESTION-T2-IMPLEMENTATION-01-R1_OWNER_ACCEPTANCE_DECISION.md | medium |
| `WO-DSB-MORRISHK-LOCAL-STARTUP-GUIDE-01` | 0/0 | 有 | reviewer_packets/20261226_WO_DSB_MORRISHK_LOCAL_STARTUP_GUIDE_01/REVIEW_HANDOFF.md @ review/20261226-dsb-morrishk-local-startup-guide-01 | reviewer_packets/20261226_WO_DSB_MORRISHK_LOCAL_STARTUP_GUIDE_01/REVIEW_HANDOFF.md @ review/20261226-dsb-morrishk-local-startup-guide-01 | high |
| `WO-DSB-ADMIN-PG-STARTUP-AND-PRODUCT-MASTER-VERIFY-01` | 0/0 | 有 | reviewer_packets/20261228_WO-MORRISHK-DSBIT-END-TO-END-INTEGRATION-ASSESSMENT-01/DELIVERY/MORRISHK_FRONTEND_PRODUCT_AUDIT.md @ review/20261229-wo-morrishk-admin-02-stage2c-readiness（工作区 tracked） | 同上（引用行之外未找到本工单 Owner 决定） | low |
| `WP-06-01` | 3/3 | 有 | OWNER_DECISION_WO-WP-06-01-DOC-ACCEPTANCE_20261224.md（NON_GIT: C:\Users\Administrator\Doubao\chats\2026-12-22\new-chat\）；docs/wp-06-01-implementation-20261224/TEST_AND_INTEGRITY_REPORT.md @ a250c59（icpdf-extractor） | OWNER_DECISION_WO-WP-06-01-DOC-ACCEPTANCE_20261224.md（NON_GIT）；owner-approval 包 WP06_01_OWNER_APPROVAL_DELIVERY_NOTE.md @ origin/review/20261224-wp-06-01-owner-approval | high |
| `WO-WP-06-01-IMPLEMENTATION-01` | 3/3 | 有 | OWNER_DECISION_WO-WP-06-01-DOC-ACCEPTANCE_20261224.md（NON_GIT: C:\Users\Administrator\Doubao\chats\2026-12-22\new-chat\）；docs/wp-06-01-implementation-20261224/TEST_AND_INTEGRITY_REPORT.md @ a250c59（icpdf-extractor） | OWNER_DECISION_WO-WP-06-01-DOC-ACCEPTANCE_20261224.md（NON_GIT）；owner-approval 包 WP06_01_OWNER_APPROVAL_DELIVERY_NOTE.md @ origin/review/20261224-wp-06-01-owner-approval | high |
| `WP-06-02` | 1/1 | 有 | WP-06-02_OWNER_DELIVERY_ACCEPTANCE_20261225.md（NON_GIT: C:\Users\Administrator\Doubao\chats\2026-12-22\new-chat\） | WP-06-02_OWNER_DELIVERY_ACCEPTANCE_20261225.md（NON_GIT） | high |
| `WO-PRODUCT-READ-VERIFICATION-01` | 1/1 | 有 | PRODUCT_READ_IMPLEMENTATION_VERIFICATION.md @516f99d | @516f99d 包内 5 份文件 | high |
| `WO-PRODUCT-READ-REMEDIATION-01` | 2/2 | 有 | WP00_BASELINE_AUTHORIZATION_CHECK.md @55ee251 | OWNER_IMPLEMENTATION_AUTHORIZATION_WP02_PRODUCT_READ_20261224.md @dd2366f | high |
| `WP-02` | 2/2 | 有 | reviewer_packets/20261224_WP02_PRODUCT_READ_IMPLEMENTATION_REREVIEW/WP02_REVIEW_INDEX_20261224.md @8f5a84b | OWNER_IMPLEMENTATION_AUTHORIZATION_WP02 @dd2366f | high |
| `WP-03` | 2/2 | 有 | reviewer_packets/20261224_WP03_PRODUCT_READ_LOCAL_E2E_INTEGRATION_REREVIEW/WP03_REVIEWER_CHANGES_REQUIRED_RESPONSE_20261224.md @ origin/review/20261224-wp03-product-read-local-e2e-rereview | reviewer_packets/20261224_WP03_PRODUCT_READ_LOCAL_E2E_INTEGRATION_REREVIEW/OWNER_WP03_TASKBOOK_AND_AUTHORIZATION_RECORD.md | medium |
| `WO-WP-04-PRODUCT-READ-FUNCTIONAL-INTEGRATION` | 1/1 | 有 | reviewer_packets/20261224_WP04_PRODUCT_READ_FUNCTIONAL_INTEGRATION/WP04_OWNER_AUTHORIZATION_RECORD.md @ origin/review/20261224-wp04-product-read-functional-integration | reviewer_packets/20261224_WP04_PRODUCT_READ_FUNCTIONAL_INTEGRATION/WP04_OWNER_AUTHORIZATION_RECORD.md | medium |
| `Q8-AUTH-FRAMEWORK` | 4/4 | 有 | reviewer_packets/20261212_Q8_AUTH_FRAMEWORK_818bcad_FOLLOWUP/OWNER_DECISION_Q8_PUSH_20261212.md @ review/20261212-q8-auth-framework（18afee9） | reviewer_packets/20261212_Q8_AUTH_FRAMEWORK_818bcad_FOLLOWUP/OWNER_DECISION_Q8_PUSH_20261212.md | high |
| `WO-WP-05-EVIDENCE-READ-CONTRACT-AND-DATA-MAPPING` | 0/0 | 有 | README_WP05_DELIVERY.md @8a5928d | README_WP05_DELIVERY.md @8a5928d | high |
| `WO-DSBIT-KEYCLOAK-LOCAL-DEPLOY-01` | 0/0 | 有 | WO-DSBIT-KEYCLOAK-LOCAL-DEPLOY-01_REMEDIATION_DELIVERY_20261225.md（NON_GIT: C:\Users\Administrator\Doubao\chats\2026-12-22\new-chat\） | WO-DSBIT-KEYCLOAK-LOCAL-DEPLOY-01_DELIVERY_20261225.md（NON_GIT） | medium |
| `WO-NEXT-FUNCTION-FLOW-01` | 0/0 | 有 | reviewer_packets/20261224_WO-NEXT-FUNCTION-FLOW-01/NEXT_FUNCTION_FLOW_EXECUTION_REPORT.md @ origin/review/20261224-wo-next-function-flow-01 | origin/review/20261224-wo-next-function-flow-01 检索 | high |
| `WO-INT-01` | 0/0 | 有 | reviewer_packets/WO-INT-01_POST_REVIEW/WO-INT-01_OWNER_ACCEPTANCE_RECORD.md（UNTRACKED_LOCAL_FILE，2026-12-28） | reviewer_packets/WO-INT-01_POST_REVIEW/WO-INT-01_OWNER_ACCEPTANCE_RECORD.md + WO-INT-01_OWNER_DECISION_REGISTER.md（UNTRACKED_LOCAL_FILE） | high |
| `WO-MORRISHK-DSBIT-END-TO-END-INTEGRATION-ASSESSMENT-01` | 0/0 | 有 | reviewer_packets/WO-INT-01/WORK_ORDER.md @66af832 前置评审结果栏 | reviewer_packets/WO-INT-01/WORK_ORDER.md @66af832 | high |
| `WO-MORRISHK-SITE-FOUNDATION-03` | 0/0 | 有 | NEXT_PHASE_READINESS_SUMMARY.md @c672dbe | FOUNDATION-04 NEXT_PHASE_IMPLEMENTATION_RECOMMENDATION §0 时点1 @2c59ddb | high |
| `WO-MORRISHK-SITE-FOUNDATION-04` | 0/0 | 有 | NEXT_PHASE_IMPLEMENTATION_RECOMMENDATION.md §0 时点3/5 @2c59ddb | NEXT_PHASE_IMPLEMENTATION_RECOMMENDATION.md §0 @2c59ddb | high |
| `WO-WPA-EC-PRIORITY3-REPAIR-01` | 0/0 | 有 | 20261226_WPA_PRIORITY3_EC_FINALIZATION_FOR_APPROVAL.md @e796ada | 同上 | medium |
| `WO-Q10CD-K1-PARAM-DECISION-20261223-01` | 0/0 | 有 | OWNER_DECISION_Q3A_Q10C_Q10D_20261224.md @8884202 | OWNER_DECISION_Q3A_Q10C_Q10D_20261224.md @8884202 | high |
| `WO-Q3A-REASSESS-001` | 0/0 | 有 | ORY_HYDRA_POC_EVAL_REPORT_20261223.md @ab79fba | ORY_HYDRA_POC_EVAL_REPORT_20261223.md @ab79fba | medium |
| `WO-IQ10-IQ22-RQ-COLLECTION` | 0/0 | 有 | OWNER_DECISION_WO_IQ10_IQ22_RQ_COLLECTION_20261224.md @2f0d348 | OWNER_DECISION_WO_IQ10_IQ22_RQ_COLLECTION_20261224.md @2f0d348 | high |
| `WO-IQ10-IQ22-SELF-VERIFICATION-T02` | 0/0 | 有 | OWNER_DECISION_WO_IQ10_IQ22_SELF_VERIFICATION_T02_20261224.md @e414aeb | 同上 @e414aeb | high |
| `WO_OD_Q3A_04` | 0/0 | 有 | reviewer_packets/20261224_WO-NEXT-FUNCTION-FLOW-01/NEXT_FUNCTION_FLOW_STATUS.md @ origin/review/20261224-wo-next-function-flow-01 | OWNER_IMPLEMENTATION_AUTHORIZATION_OD_Q3A_04_20261223.md（NON_GIT: C:\Users\Administrator\Doubao\chats\2026-12-22\new-chat\） | medium |
| `WO-MORRISHK-ADMIN-01` | 2/2 | 有 | 执行方登记：morrishk-site-upgrade-review reviewer_packets/WO-MORRISHK-ADMIN-01_STAGE1/REVIEW_REQUEST.md @ 887e4cb（Reviewer 报告原件 NOT_FOUND_IN_SEARCHED_SCOPE） | 执行方登记：reviewer_packets/WO-MORRISHK-ADMIN-01_STAGE1/STAGE1_DECISION_AND_BOUNDARY.md @ 887e4cb；REVIEW_REQUEST.md 头部 | medium |
| `WO-MORRISHK-ADMIN-02` | 6/6 | 缺 | 执行方登记引用：reviewer_packets/WO-MORRISHK-ADMIN-02_STAGE2A_R1/REVIEW_REQUEST.md @ 39441be、STAGE2A_R3_REVISION_REPORT.md @ ddab468（Reviewer 报告原件均 NOT_FOUND_IN_SEARCHED_SCOPE；19d9b86 提交信息 'fix(readiness): coordinate product writes and audit recovery (R4 F-R01)'） | reviewer_packets/WO-MORRISHK-ADMIN-02_STAGE2C_READINESS_01/WORK_ORDER_v1.1_精简版.md §10 @ ca9a777；同包 READINESS_AND_TEST_REPORT.md；Owner 功能清单（E:\workspace\xgPmSys\docs\seed\Morrishk独立站功能清单.md §F） | medium |
| `WO-WEB-PRODUCT-QUERY-LOCAL-01` | 2/2 | 有 | E:\workspace\.scratch\wo-local01-r1-owner-decision-review-push.md（Owner 决定登记，执行方记录）；reviewer_packets/20261226_WO_WEB_PRODUCT_QUERY_LOCAL_01_R1/REVIEW_HANDOFF.md @ 560eda2（Reviewer 报告原件 NOT_FOUND_IN_SEARCHED_SCOPE） | E:\workspace\.scratch\wo-local01-r1-owner-decision-review-push.md（2026-12-26，执行方登记的 Owner 会话裁定） | high |
| `WO-MORRISHK-SITE-FOUNDATION-01` | 5/5 | 有 | app repo @ fd25ab5 docs/implementation/WO-MORRISHK-SITE-FOUNDATION-01/OWNER_AUTHORIZATION_AND_REVIEW.md §2（执行方按 Owner 要求保存的审计记录，内含 Reviewer R2 状态块原文）；实施轮结论引用于审核包 20261225_MORRISHK_SITE_FOUNDATION_03_PREP/NEXT_PHASE_READINESS_SUMMARY.md @ c672dbe（Reviewer 报告原件 NOT_FOUND_IN_SEARCHED_SCOPE） | app repo @ fd25ab5 docs/implementation/WO-MORRISHK-SITE-FOUNDATION-01/OWNER_AUTHORIZATION_AND_REVIEW.md §3（执行方登记的 2026-12-25 Owner 会话决定，含 Owner 原话引用） | high |
| `WO-MORRISHK-SITE-PLANNING-01` | 0/0 | 有 | app repo @ fd25ab5 docs/implementation/WO-MORRISHK-SITE-FOUNDATION-01/OWNER_AUTHORIZATION_AND_REVIEW.md §2 复核历史表与 R2 状态块（执行方保存的审计记录；Reviewer 报告原件 NOT_FOUND_IN_SEARCHED_SCOPE） | app repo @ fd25ab5 docs/implementation/WO-MORRISHK-SITE-FOUNDATION-01/OWNER_AUTHORIZATION_AND_REVIEW.md §3（执行方登记的 2026-12-25 Owner 会话决定） | high |
| `WP-SEC-01A` | 0/0 | 缺 | 审核仓库与 .scratch 无 WP-SEC-01A 送审包或复核记录 | 缺 | medium |

- 提交 SHA：列出 48 个，其中 `git cat-file` 核验存在 48 个。
- 有测试证据记录的工单：36 / 38（均为文档/日志记录，本轮未复跑）。
- 有 Reviewer 独立结论原文的工单：18 / 38。
- 有 Owner 明确决定原文的工单：28 / 38。

## 5. Gemini 独立复核结论

`GEMINI_INDEPENDENT_REVIEW: PENDING`

本会话没有可调用的 Gemini 通道，未获得、也不会代写 Gemini 结论。复核包见 `gemini_review/` 目录（含数据集、变更前后导出、执行结果、回读校验、本报告与 SHA256SUMS）。

## 6. 需要核实或 Owner 决定的事项

1. **Stage 2-C R5（ab7acbc7282c4c1a6411aa341e05b3e80fe1a116）的 Owner 接受** — 清单称已以 OWNER_ACCEPTED_WITH_DISCLOSURE 接受，但未找到 Owner 决定文件，且该提交及之后的 058d4c3（UI 入口启用）都没有送审包、不在 main。请指认决定记录或确认；本系统该工单验收字段记为 PENDING。M-303/M-304 的现场启用验收如何安排也请明确。
2. **Stage B-1（55852f1）的 Owner 验收原文** — 清单称“已接受（PASS_WITH_DISCLOSURE）”，但交付包与审核包副本均在非 Git 目录，未找到决定记录；只见 T2-R1 Owner 决定把它作为已接受固定基线引用。请确认或提供出处。
3. **未归档证据的处置** — 以下 Owner 决定或审核包只存在于未跟踪文件或非 Git 目录：T2-R1 验收决定、WO-INT-01_POST_REVIEW 接受记录、PARSER-RUN 审核包、WP-06-01 与 WP-06-02 决定、Q3A-04 授权、Keycloak 本地部署交付、Stage B-1 固定包、PG 启动核验交付。本系统按其原文录入并标注“证据未归档”；是否归档进审核仓库请决定。
4. **Reviewer 结论原件缺失** — Morrishk 线（ADMIN-01/02、WEB-PRODUCT-QUERY、FOUNDATION-01/03/04、PLANNING-01）的独立复核报告原件多未归档，现有结论来自已入库的执行方登记或审计记录；product.read 线 WP-02/03 修正后的复审结论、WP-04 的独立复核也未找到。是否要求补归档或补复核请决定。
5. **规划工单 R2 状态更正** — ZCode 此前通报“R2 待复核、实施授权 NOT_GRANTED”为过时信息。应用仓库 fd25ab5 的审计记录显示：R2（389d16b）PASS_WITH_DISCLOSURE、F-01～F-05 全部 CLOSED，Owner 已接受工单并签发实施授权（限本地合成 Mock）。请确认以该记录为准。
6. **Keycloak 本地实例偏差** — 整改后 14 项通过为实施方自测，未见独立复测与 Owner 验收；Token 有效期 270s 与 Q2a 决定的 300s 不一致，本地 Issuer 与 Q10c dev Issuer 不一致。是否整改并复测请决定。
7. **WP-06-02 遗留失败项** — 27 项验证中 CF-02 FAIL、关口 VG-2 FAIL，Owner 接受的是执行报告交付；AP-04（保留期政策）OPEN/DEFERRED、AP-05 待决。是否立项修复请决定。
8. **WO-DSB-ADMIN-PDF-10-DOCUMENTS-INGESTION-01 的后续** — 整体工单仍 PROPOSED_NOT_APPROVED；T1 与 Layer1 已获接受/执行，T2～T6 未授权；schema_migrations 账本为 0 行、app/ro 角色无密码。是否继续请决定。
9. **分支与接受基线不一致** — feat/dsbit-admin-local-dev-wo03 分支头 89259ba 超出 WO-DSB-ADMIN-03 接受基线 2b4ae71 四个提交；Morrishk 的 R39/R43 与 runtime-defects 修复分支、phase2 分支、FOUNDATION-01 与 product-query 分支均不在 main；Stage 1 F-01～F-04 修正仍是未提交内容。合入或重做口径请决定。
10. **对接前置决策仍未收敛** — WO-INT-01 的 D-INT-01～12 全部 NOT_DECIDED；OD-WPA 11 项待签、EC 确认函 0/21 外发；IQ-10/IQ-22 14 项确认 0/14。真实 Ds Bit Provider 的实施准入仍为 BLOCKED。
11. **WO_OD_Q3A_04 的模块归属** — Admin API 安全加固工单已录入为“跨模块”：实施代码不在本地两个应用仓库中，授权仅覆盖 2026-12-23 的隔离环境窗口，独立整体验收 NOT_ACCEPTED。归属与后续请确认。
12. **WO-MORRISHK-SITE-FOUNDATION-02 编号缺失** — 两仓库与全分支检索均无命中（编号跳过），请确认是有意跳过还是遗漏。
13. **功能点状态口径** — 本轮未把任何功能点标为“已验收”，状态只凭正向证据上调；D-001、D-302、M-303、M-304、M-305 的基线为“已实现”而评估为“未验证”，均未下调，差异写在备注中。是否认可这两条规则请确认。

## 7. 建议的下一批开发工单（仅建议，未创建）

1. **Morrishk Admin Stage 2-C 收口** — 为 e37fd99 / ab7acbc / 058d4c3 补送审包与成文测试结果 → 独立复核 → UI 入口现场启用验收 → 决定是否合并 main 前置：Owner 先确认 R5 的接受范围
2. **Stage 1 安全修正入固定提交** — 把 F-01～F-04 修正（stage1_hardening.php、LoginPage.tsx）纳入固定提交并复测 前置：Owner 指示纳入时机
3. **product.read 线复核与验收** — WP-02、WP-03 修正后的复审，WP-04 的独立复核，以及 Q8、WP-02～04 的 Owner 交付验收 前置：Owner 决定是否补做
4. **Keycloak 本地实例整改与复测** — Token 有效期对齐 300s、登记 Issuer 偏差、独立复测 KC-01～14 前置：Owner 确认偏差处理方式
5. **证据归档** — 把未跟踪的 Owner 决定、审核包与非 Git 交付目录归档进审核仓库，补齐 Reviewer 报告原件 前置：Owner 确认归档位置与方式
6. **真实 Ds Bit Provider 最小实现** — Morrishk 侧 Client Credentials Token 获取、HTTP Client、JWKS 校验与真实 Provider 接入 前置：D-INT-01～12 决策、OD-WPA 签署、EC 确认、Keycloak 复测通过；需另行授权
7. **Ds Bit Admin 10 份 PDF 摄入 T2** — Admin 持久化改造接入与 10 份 PDF 批次摄入 前置：整体工单批准、Layer1 遗留项（schema_migrations 账本、角色口令）处理
8. **候选到正式数据路径与 QC/发布管理** — D-306（候选→正式数据）与 D-307（QC/发布状态管理）的设计与实现 前置：需先完成设计并获授权
9. **WP-06-02 遗留修复** — CF-02 可用性达标与 VG-2 关口转 PASS 前置：Owner 决定是否立项
10. **product-finder（WEB-PRODUCT-QUERY）验收** — 本地合成闭环的 Owner 验收与 R1-P3-01 竞态问题处理 前置：Owner 作出验收决定

---

本轮只做现状同步，到此停止，等待 Owner 确认下一步。未修改业务源码/数据库、未修改账号权限、未推送、未部署、未改变已有 Owner 验收状态、未创建新开发工单。
