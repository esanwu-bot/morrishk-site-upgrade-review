# 01 — 数据所有权与权威数据源设计

| 字段 | 内容 |
|---|---|
| 工单 | `WO-MORRISHK-DSBIT-INTEGRATION-CONTRACT-SECURITY-01` |
| 文件 | `01-data-ownership-and-authority.md` |
| 日期 | 2026-12-30（Asia/Shanghai） |
| 性质 | API 合同 / 数据模型 / 安全语义设计；**设计材料，不冻结合同、不修改任何系统** |
| 当前工单状态 | `PROPOSED_NOT_APPROVED`；实施授权 `NOT_GRANTED` |
| 待审结论 | 建议 `PASS_WITH_DISCLOSURE`（取决于 Owner 审议与未决决策，不由交付方自行宣布通过） |

## 0. 固定引用基线

| 对象 | 仓库 / 路径 | 分支与提交 | 用途 |
|---|---|---|---|
| Handoff-01 输入基线 | 审核仓库 `reviewer_packets/20261230_WO-MORRISHK-DSBIT-INTEGRATION-HANDOFF-01/` | 分支 `review/20261230-wo-morrishk-dsbit-integration-handoff-01`；提交 `2cda0c6f7b4307488c0cc4e486e29b5881f19694`；Owner `OWNER_ACCEPTED_WITH_DISCLOSURE`（2026-12-30） | 既有只读核查与设计输入；本报告不重复全量盘点 |
| Ds Bit Admin / API | `E:\workspace\.scratch\dsbit-admin-03-dev` | 分支 `feat/wo-admin-parser-run-review-01`；HEAD `a97fda181a38a502976a3ec544e56c78bbaff1d2`；clean | 数据模型、管理API、Business API v4、六类产物与审核实现 |
| Parser Stage B-1 | `E:\workspace\icpdf-extractor-stage-b1` | 分支 `feat/wo-stage-b1-single-pdf-e2e-20261227`；HEAD `55852f126d50971c67c42f0c2613ae585217adfd`；clean | 解析产物格式与固定基线 |
| Morrishk 主工作树 | `E:\workspace\独立站\morrishk-site-foundation-wt` | 分支 `feat/20261229-wo-morrishk-admin-02-stage2c-product-write`；HEAD `058d4c3111a7a7820ddec56d02197d5f1cdfab78`；非干净（既有 UI 修复/交付未提交） | Morrishk Admin Stage 2-C 产品字段与写接口 |
| Morrishk 产品查询前台 | `E:\workspace\.scratch\morrishk-site-wo-product-query-rev1` | 分支 `feat/wo-web-product-query-local-01-rev1`；HEAD `0146cee49adb88cf6cff203b5e8629358ea079a5`；clean | 本地合成 `product-finder` 与产品 BFF 现状；与主工作树在 `fd25ab5` 分叉 |
| 历史契约参考 | `WO-INT-01` 审核包；`src/icpdf/api/models.py` 引用 v3/v4 冻结说明 | `WO-INT-01` 固定提交 `66af832453322776ae1002ac3cce59980a175c6a`；`CONTRACT_PROPOSED`；D-INT-01～12 `NOT_DECIDED` | 不作为已批准方案；仅作约束与历史语义参考 |

## 1. 证据等级声明

- `VERIFIED_FACT`：本轮/Handoff-01 直接读取固定提交源码或样本文件可确认。
- `DOCUMENTED_FACT`：来自已接受的交付文档/历史验收记录，未在本轮重新独立复核。
- `DESIGN_PROPOSAL`：本报告提出的建议模型/合同/规则，不是已实现能力。
- `OWNER_DECISION_REQUIRED`：须 Owner 明确裁定的业务/授权选择。
- `NOT_VERIFIED`：未连接运行态/数据库/真实 OAuth 环境确认。
- `BLOCKED`：依赖未满足或被工单禁止，当前不能执行/验证。

## 2. 核心结论

1. **当前不存在单一“全产品数据权威源”**：Morrishk Admin 管理其本地商业/店铺产品字段；Ds Bit Admin 管理产品身份、文档、文档版本、Parser Run、六类 Artifact、Candidate/Evidence/QC/Review；两者无共享主键、无数据桥接（`VERIFIED_FACT`，见 01/02/06 Handoff-01 报告）。
2. **Business API `product.read` 的数据域也不是 Ds Bit Admin**：它只读取隔离测试库 `icpdf_wp02_test` 的 `product_read.product_identities/product_documents/pending_product_records`（`VERIFIED_FACT`：`src/icpdf/api/migrations/001_product_read_schema.sql`、`postgres_repository.py`）。
3. **推荐的数据所有权原则（`DESIGN_PROPOSAL`）**：
   - Morrishk 拥有本地店铺/交易/营销字段：分类、库存、价格、可售状态、本地图片/PDF 媒体标记、展示文案、本地发布控制等。
   - Ds Bit 拥有跨系统共享的规范产品身份、产品-文档关系、文档版本、解析运行、六类产物、候选/证据/QC/审核及未来正式参数。
   - 共享/重叠字段（MPN、品牌、描述、分类等）不得自动双向覆盖；必须经显式映射与 Owner 决策确定权威源和投影方向。
4. **Morrishk 的 `pdfId/hasPdf` 不是 Ds Bit Document/Artifact 标识**；现有本地产品媒体字段不能作为跨系统关联键（`VERIFIED_FACT`：`models/SnsiiProduct.php` 第 11–30 行；Handoff-01 05）。
5. **正式参数目前不存在模型/发布主体**：`formal_parameter_set.parameters=[]` 且计数强制为 0；不存在正式参数发布表/API（`VERIFIED_FACT`：样本 `domain_result.json`、`service.py`、Admin 路由）。其产生/发布主体只能作为未来独立设计（`OWNER_DECISION_REQUIRED`）。

## 3. 数据对象所有权与写入主体矩阵

| 数据对象 | 建议权威源 / 写入主体 | 当前写入主体事实 | Business API 读取目标 | 关键边界 / 证据 |
|---|---|---|---|---|
| **Product（产品主档与身份）** | **Ds Bit 作为跨系统产品身份与文档关联权威源**；Morrishk 保留本地商业产品记录，通过显式外部引用关联（`DESIGN_PROPOSAL`） | Ds Bit Admin `products`/`product_identities` 可写；Morrishk Admin 也可写本地产品（无关联约束） | 产品列表/详情（新合同建议） | 双写/无共享键是当前主要缺口（`VERIFIED_FACT`：`admin/src/dsbit_admin/models.py`、`service.py`；`morrishk` Admin `products.ts`） |
| **Product 商业/店铺字段** | **Morrishk Admin**（分类、库存、价格、可售/上架、本地媒体等）（`DESIGN_PROPOSAL`） | Morrishk `SnSiiProduct` 本地表字段可写（`VERIFIED_FACT`：`models/SnsiiProduct.php`） | 首期不要求从 Ds Bit 返回这些字段 | 不得由 Ds Bit 解析结果自动覆盖价格/库存；不进入 Ds Bit Business API 响应（`DESIGN_PROPOSAL`） |
| **Product identity（MPN/品牌/身份状态）** | **Ds Bit** 作为跨系统规范身份；Morrishk 本地 `PartNumber` 仅作为本地/历史字段，不自动等于规范 MPN（`DESIGN_PROPOSAL`，`OWNER_DECISION_REQUIRED` D-01） | Ds Bit Admin `product_identities` 可写；Morrishk `PartNumber` 独立可写 | v4 8 字段及新合同产品摘要中的 `mpn/brand/identity_status` | 必须解决同值不同源、归一化冲突、历史脏数据；不得用 `PartNumber` 自动绑定（`VERIFIED_FACT` 两表结构 + `DESIGN_PROPOSAL`） |
| **Document** | **Ds Bit Admin** 独占写入与权威源（`DESIGN_PROPOSAL`） | 当前 `POST /api/documents` 由调用方提供 `document_id`、标题、`source_type`、`data_origin` 等；仅 Admin 权限可写（`VERIFIED_FACT`：`models.py:DocumentRegisterRequest`、`app.py`） | 产品关联文档列表/文档摘要（新合同建议） | Morrishk 只能读；不得直连 Admin DB/文件；Document 不是 Product，`document_id` 不能与 `product_id` 混用（`VERIFIED_FACT`） |
| **Document Version** | **Ds Bit Admin** 独占写入与权威源（`DESIGN_PROPOSAL`） | 当前由 Admin 创建 `VER-…` 版本并记录 `document_version` 标签、文件哈希、版本状态；版本不可变（`VERIFIED_FACT`：`service.py`、`models.py:DocumentVersion`） | 文档版本列表/当前版本摘要（新合同建议） | 版本状态与 `parse_status`/`qc_status` 分离；替换/失效不得删除历史版本（`DESIGN_PROPOSAL`） |
| **Parser Run** | **Ds Bit Admin / 内部调度器** 独占创建与状态写入（`DESIGN_PROPOSAL`） | 当前仅 R1/R2 可启动 `parser.run.start`；生成 `ar-YYYYMMDDTHHMMSS-8hex`，子进程执行 Parser；无取消接口（`VERIFIED_FACT`：`service.py`、`permissions.py`） | 解析运行摘要（新合同建议，阶段归 WO-04） | Morrishk 首期不得触发解析；运行记录/输入版本/失败阶段/计数为权威，不得由调用方自报（`VERIFIED_FACT` + `DESIGN_PROPOSAL`） |
| **Artifact** | **Ds Bit Admin / 存储层** 独占登记与验证（`DESIGN_PROPOSAL`） | 当前自动登记 6 类，含 `DERIVED_PDF NOT_PRODUCED` 占位；`storage_relpath/source_origin_path` 仅内部（`VERIFIED_FACT`：`models.py:DocumentArtifact`、`service.py`、样本 manifest） | 六类元数据只读（新合同建议；内容另议） | 元数据 ≠ 文件存在 ≠ 哈希校验通过；外部不得见内部路径；`NOT_PRODUCED` 合法（`VERIFIED_FACT` + `DESIGN_PROPOSAL`） |
| **Candidate** | **Ds Bit**（Parser/Domain 产生，Admin/未来接口只读）（`DESIGN_PROPOSAL`） | 当前 `parse/candidates.json` 原始字段候选（16）与 Domain `quarantined_parameters`（3）是 JSON 产物、非独立 DB 表；无对外接口（`VERIFIED_FACT`：样本、`service.py`） | 首期不对外；未来候选摘要另行授权 | Candidate ≠ Formal Parameter；原始 candidate 与 quarantine parameter 命名/关联必须区分（`VERIFIED_FACT` + `DESIGN_PROPOSAL`） |
| **Evidence** | **Ds Bit**（Parser 产生，Admin 内部读取）（`DESIGN_PROPOSAL`） | 当前来自 `evidence.json` 现场构造；仅有 `evidence_manifests` 清单记录，无逐条 Evidence 表；无对外接口（`VERIFIED_FACT`：样本、`service.py`） | 不属首期；`evidence.read` 独立 Scope/权限，未授权 | 不得直连 DB/文件；不得因 `product.read` 或 `product.document.read` 自动获得 Evidence 权限（`VERIFIED_FACT` + 工单边界） |
| **QC** | **Ds Bit**（Parser 产生、Admin 展示）（`DESIGN_PROPOSAL`） | 当前 `eval/qc_report.json` 为权威文件，Run/Version 摘要保存 `qc_status`；`PASS_WITH_WARNINGS` 原样保留（`VERIFIED_FACT`：样本、`models.py:DocumentVersion/ParserRun`） | QC 摘要可随解析摘要只读；详细报告属 Artifact content 另行决定 | QC PASS 不等于发布；warnings 不能改写（`VERIFIED_FACT` + `DESIGN_PROPOSAL`） |
| **Review** | **Ds Bit Admin R3** 独占写入，append-only（`DESIGN_PROPOSAL`；当前 R3 权限/记录模型已实现，`VERIFIED_FACT`） | 当前 `artifact_reviews` 仅 `CANDIDATE_PARAMETER`/`EVIDENCE`，`revision` 乐观锁，R3 专用，`auto_published=false`（`VERIFIED_FACT`：`models.py`、`service.py`、`permissions.py`） | 首期不对外；未来只读审核摘要另行授权 | Review CONFIRMED ≠ FORMAL；不得删除/覆盖历史决定；不得因审核自动发布（`VERIFIED_FACT` + `DESIGN_PROPOSAL`） |
| **Formal Parameter** | **Ds Bit 未来独立正式参数模型 + R4 发布职责（须独立 Owner 决策/工单）**（`OWNER_DECISION_REQUIRED`） | **当前不存在表/模型/API**；`formal_parameter_set.parameters=[]`、`formal_parameter_count=0` 强制（`VERIFIED_FACT`：样本 `domain_result.json`、`service.py`） | 仅返回已正式发布数据（未来合同提案；首期不开放） | 正式参数发布不随本工单/审核自动发生；须独立模型、权限、审计、独立授权（`OWNER_DECISION_REQUIRED`） |

## 4. 共享/冲突字段的所有权与处理原则（建议）

| 字段类别 | Morrishk 本地字段（事实） | Ds Bit 对应字段（事实） | 建议权威源/处理原则 | 证据等级 |
|---|---|---|---|---|
| 产品标识 | `id`（本地整数）、`PartNumber`、`PartUrl`、`Md5` | `products.product_id`（`PRD-` 前缀）、`product_identities.identity_id`、`product_business_key`（当前 NULL/未冻结）、`uid/pbk1`（v4） | 不共享主键；Morrishk 本地 `id` 仅本地；跨系统用 Ds Bit 显式外部键 `product_business_key`（待冻结）；不得用 `PartNumber` 自动关联，必须显式映射表/人工确认 | `VERIFIED_FACT`（字段存在/当前值）+ `OWNER_DECISION_REQUIRED`（外部键格式/映射） |
| 型号/MPN | `PartNumber`（本地可编辑业务字段） | `mpn_raw`、`mpn_norm`、v4 `mpn`、`identity_status.mpn_status` | Ds Bit 负责规范身份；Morrishk 保留本地采购/展示型号但不得自动覆盖 Ds Bit 身份；冲突时显示“待确认/不一致”，不静默合并 | `VERIFIED_FACT`（字段）+ `DESIGN_PROPOSAL` |
| 品牌 | Morrishk 当前产品表无独立 `brand` 字段（按分类/描述维护） | `brand_raw`、`brand_norm`、v4 `brand`、`brand_status` | 品牌规范字段权威在 Ds Bit；Morrishk 要展示品牌应读 Ds Bit 或显式映射；不从描述猜品牌 | `VERIFIED_FACT`（`SnSiiProduct` 无 brand 列）+ `DESIGN_PROPOSAL` |
| 描述/标题 | `Description` | `product_label`、`description`（Admin）；`product_read` v4 不包含 | 分开：Morrishk 营销描述本地权威；Ds Bit `product_label/description` 为受控产品元数据；跨系统展示若合并需标签区分来源，不能静默覆盖 | `VERIFIED_FACT`（字段）+ `DESIGN_PROPOSAL` |
| 分类 | `BigCat`、`SmallCat`、`Mid` | 当前 Admin Product/Identity 无分类字段；候选 v1 有 taxonomy/category 端点但未冻结/未实现 | 首期分类继续由 Morrishk 维护；Ds Bit 分类若未来启用须独立合同/Scope（候选 `product.category.read` 未授权），不与 Morrishk 分类自动合并 | `VERIFIED_FACT`（Admin 无分类实现；Morrishk 有字段）+ `DESIGN_PROPOSAL` |
| 价格/库存/数量/可售 | `UnitPrice`、`PriceNew`、`Quantity`、`InStock`、`IsPut`、`Lifecycle`（本地）、`RoHS` | 当前 Admin Product 无价格/库存字段；v4 无 | 全部由 Morrishk 本地管理；Ds Bit 不返回、不覆盖、不伪造 | `VERIFIED_FACT`（两端字段结构）+ `DESIGN_PROPOSAL` |
| 图片/PDF 媒体 | `ImgId`、`Image`、`PdfId`、`Pdf`、`hasImage`、`hasPdf` | Ds Bit `documents`/`document_artifacts` 是独立模型 | `ImgId/Image` 留 Morrishk；`PdfId/hasPdf` 是本地媒体标记，禁止映射为 Ds Bit Document/Artifact；真实文档通过 Ds Bit 关联查询 | `VERIFIED_FACT`（`SnSiiProduct.php` / `ProductDetail` 模型）+ 工单硬约束 |
| 文档/版本/解析/QC | Morrishk 无 | Ds Bit Admin 有完整内部模型 | Ds Bit 独占权威；Morrishk 只读投影；所有跨系统读写经 Business API | `VERIFIED_FACT` + `DESIGN_PROPOSAL` |
| 候选/证据/审核/正式参数 | Morrishk 无 | Ds Bit 内部部分存在（正式参数无） | Ds Bit 独占；Evidence 首期不开放；正式参数未来独立授权 | `VERIFIED_FACT` + `OWNER_DECISION_REQUIRED` |

**字段所有权关键建议（D-01 候选推荐）**：

- 把“**产品身份与资料解析**”与“**店铺商业信息**”分层：Ds Bit 负责前者，Morrishk 负责后者；两边通过显式映射/外部引用连接。
- Morrishk 的 `PartNumber` 继续保留为本地业务字段以兼容 Stage 2-C UI，但跨系统关联必须使用显式映射（`Morrishk product_id ↔ Ds Bit product_business_key`），不得以字符串相等自动绑定。
- 冲突字段（MPN/品牌/描述）如未来要展示于同一前台页面，应显示来源/确认状态，必要时以 Ds Bit 规范身份为主、Morrishk 本地描述为辅；最终由 Owner D-01 裁定。

## 5. 目标数据流（设计提案）

```text
[Morrishk Admin / 本地业务]}
  └─ 本地产品 id、PartNumber、分类、库存、价格、本地媒体等（Morrishk 权威）
          │ 显式映射（Owner 决策 / 后续实现；不在本工单）
          ▼
[Ds Bit Admin 内部权威域 dsbit_admin]
  Product/Identity ── product_documents ── Document ── DocumentVersion
                                                │
                                                └─ ParserRun ── Artifacts (六类)
                                                              ├─ Candidate/Evidence/QC
                                                              └─ Review (R3) ──X─> FormalParameter (未来独立)

[受控投影/只读桥接（WO-03 实现，本工单仅设计）]
  dsbit_admin → 受控只读投影/查询 → Business API v1（新合同）
                                          │
                                          ▼
[Morrishk 服务端 BFF（按需短缓存/鉴权）]
  ├─ 公开前台：产品摘要、文档/版本摘要、解析/QC 摘要（只读）
  └─ Morrishk Admin：只读关联资料与解析面板（只读）

禁止路径：Morrishk → Ds Bit PostgreSQL；Morrishk → Ds Bit Admin 文件/对象存储；
          Morrishk → Ds Bit Admin 内部 API；Mock/Synthetic → 冒充真实数据。
```

**桥接边界（`DESIGN_PROPOSAL`，D-03）**：

- 不在本工单修改同步/投影；后续 WO-03 才可设计/实现受控只读投影（可能为只读视图、物化投影、受控服务层查询或内部 event 投影），并须独立授权数据库变更。
- Business API 不应直接跨 Schema 读取 Admin 表（尤其不能在 `product_read` 与 `dsbit_admin` 之间建立隐式跨 schema 依赖）；推荐由 Ds Bit 内部定义明确只读投影模型，拥有自己的字段白名单、刷新/一致性策略与审计。
- 所有权分层不改变现有 `product.read` v4 的隔离测试库实现；v4 保持现状，新增读取模型属于 v1 候选合同。

## 6. 关键未决问题与建议摘要

| 编号（详见 09） | 问题 | 是否阻断后续实施 | 当前建议 |
|---|---|---|---|
| D-01 | 产品字段所有权与共享字段权威源 | 是 | 分层；Ds Bit 规范身份/资料，Morrishk 商业/店铺字段；显式映射 |
| D-02 | `product_business_key` 格式/生命周期 | 是 | Ds Bit 生成不可变外部 opaque key（不派生 MPN/不暴露内部 `product_id`） |
| D-03 | `dsbit_admin` → Business API 数据桥接方式 | 是 | Ds Bit 内部受控只读投影；禁止 Morrishk 直连/跨 schema 裸露 |
| D-04 | Document/Version 标识生成主体 | 是 | 新文档由 Ds Bit Admin 生成不可变 ID；旧 ID 兼容映射 |
| D-05 | 产品-文档关联权威与多重性 | 是 | Ds Bit Admin 独占 link/unlink；明确 PRIMARY/SUPPORTING 与审计历史 |

## 7. 参考证据索引

- `E:\workspace\.scratch\dsbit-admin-03-dev\admin\src\dsbit_admin\models.py`（`Product`, `ProductIdentity`, `DocumentRecord`, `DocumentVersion`, `ParserRunRecord`, `DocumentArtifact`, `ArtifactReviewRecord`）@ `a97fda1`
- `E:\workspace\.scratch\dsbit-admin-03-dev\admin\src\dsbit_admin\service.py`（`_uid`, `product_business_key=None`/未冻结、文档/版本/run/artifact 流程、审核 `auto_published=False`）@ `a97fda1`
- `E:\workspace\.scratch\dsbit-admin-03-dev\admin\src\dsbit_admin\permissions.py`（R1–R5、`review.act`/`lifecycle.publish_act`/`parser.run.start`）@ `a97fda1`
- `E:\workspace\.scratch\dsbit-admin-03-dev\src\icpdf\api\models.py`、`handlers.py`、`postgres_repository.py`、`migrations\001_product_read_schema.sql`（v4 冻结 8 字段、隔离 `product_read` Schema）@ `a97fda1`
- `E:\workspace\独立站\morrishk-site-foundation-wt\models\SnsiiProduct.php`（本地字段，第 11–30 行）、`controllers\admin\ProductController.php`、`admin\src\api\products.ts` @ `058d4c3`
- `E:\workspace\.scratch\morrishk-site-wo-product-query-rev1\frontend\src\lib\api\client.ts`、`actions.ts`、`controllers\api\v1\ProductQueryController.php` @ `0146cee`
- Handoff-01 `01-current-baseline-inventory.md`、`02-product-document-data-model.md`、`04-candidate-evidence-review-flow.md`、`06-business-api-gap-matrix.md` @ `2cda0c6`
- 样本 `public\pdf\runs\ar-20261228T065201-18149555\output\ar-20261228T065201-18149555\domain\domain_result.json`（`formal_parameter_set.parameters=[]`、3 个 quarantined）@ `a97fda1` 工作树；manifest 23/23 哈希已在 Handoff-01 03 核验

> 本报告为设计建议，不构成任何数据库/API/OAuth/Keycloak/合同冻结或实施授权。所有 `OWNER_DECISION_REQUIRED` 项见 `09-owner-decisions-and-followup-workorders.md`。