# WP05 未决事项、风险与后续阶段建议

> 工单：`WO-WP-05-EVIDENCE-READ-CONTRACT-AND-DATA-MAPPING` v1
> 状态：`PROPOSED_NOT_APPROVED`
> 上游基线：`96ec641547880910ec3989c3f797d666291e0067`
> 说明：以下事项均未关闭；本文件不授权 WP-06、WP-07 或 WP-08，也不将任何设计结论表述为 Owner 已批准契约。

## 1. 阻塞性未决事项（P0，未解决前不得实施 evidence.read）

| ID | 未决事项 | 已证实事实/依据 | 影响 | 需要的 Owner 决策/后续动作 |
|---|---|---|---|---|
| OI-01 | 没有可查询的证据存储/读模型 | `product_read` 仅有 3 张表，无 evidence 表；`pending_product_records.evidence_ref` 无生产读写、仅合成占位（`001_product_read_schema.sql:41-63`）；`domain.Evidence` 未被生产实例化/持久化（全仓仅单测） | Level A 无法从现有 API 数据层返回任何权威证据记录；`evidence_id`、`evidence_status` 等直接不可用 | 决定权威证据来源（例如受控派生读模型或经批准的新存储），并单独授权 WP-06 的实施范围；不得假定现有表可直接复用 |
| OI-02 | 缺少全局稳定 `evidence_id` | `domain.Evidence.evidence_id` 仅 `NonEmptyStr`，规范唯一范围 one run（`domain/evidence.py:30`、`DATA_CONTRACT.md:83`）；无生成器；`BoundaryCandidate.evidence_id` 是整数候选序号；边界证据使用 `evidence_index`/`source_instance_id`（可空） | 入口 B 无法稳定定位单条记录；入口 A 无法返回稳定引用；不能跨 run/文档去重 | 决定证据 ID 的权威命名空间、生成规则、是否跨 run 稳定、如何与文档 SHA/租户/产品关联；不得用数组下标临时构造 |
| OI-03 | 没有证据生命周期/状态模型 | `Evidence`/`IdentityEvidence` 无状态字段；`Parameter.verification_status` 是参数级；逻辑边界 `projection_status` 是身份投影；`product_read` 状态是产品身份状态（`domain/parameter.py:22-38`、`logical_evidence.py:1036-1046`、`001_product_read_schema.sql:13-14,48-49`） | 无法识别“失效/替换/待审核”；无法证明证据可读；契约默认 fail closed，当前可能所有记录都不可返回 | 决定证据生命周期状态体系与可读状态白名单（不自行定义新枚举，需权威模型）；确认 `evidence_status=null` 是否可返回 |
| OI-04 | 缺少租户绑定与跨租户隔离实现 | `VerifiedCaller` 仅 `client_id`/`scopes`（`auth.py:94-105`）；JWT 验证器不解析租户声明（`jwt_verifier.py:376-425`）；所有 `product_read` 表无 tenant 列；D-C 要求证据查询具备 tenant scope、默认禁止跨租户（`D-C_OWNER_IDENTITY_DECISION.md:163-177`） | 无法安全判断调用方可见文档/证据；存在跨租户读取风险；Level A 也不能声称已隔离 | 决定租户来源（JWT claim/服务端映射）、存储 tenant 归属与查询过滤、跨租户/缺失租户的拒绝行为；在 WP-06 前关闭或明确阻塞 |
| OI-05 | 与 D-5 既有首期决策冲突 | D-C §3D：首期不含 B8 summary API、原始 evidence API、`/evidence` 访问能力（`OWNER_DECIDED`）；summary 白名单 OPEN/Phase 2 NOT_FROZEN（`D-C_OWNER_IDENTITY_DECISION.md:181-196`）；D-5 表明确原始 evidence 不对外、raw_text/截图排除（`P0_2_OWNER_FINAL_DECISION_GUIDE.md:148-185`） | WP-05 的 evidence.read 草案可能被误解为已改变首期范围；不能直接进入实现 | Owner 明确 WP-05 是 (a) 仅 Phase 2 前置设计储备、不改 D-5，还是 (b) 变更/限定 D-5 首期范围并授权后续 WP-06；在决策前保持 `PROPOSED_NOT_APPROVED` |

## 2. 高风险未决事项（P1，影响契约与实现边界）

| ID | 未决事项 | 事实/依据 | 影响与建议 |
|---|---|---|---|
| OI-06 | evidence 与 document/product 的权威关联未定义 | Evidence 只有 `document_sha256`，无 `document_id`/`product_uid`（`domain/evidence.py:31`）；`product_documents` 才关联 `product_uid`（`schema:25-34`）；parser `Product.product_id` 是 `prod-{document_id}`，不是 `product_uid`（`pipeline.py:151-158`、`repository.py:10-19`） | 入口 A/B 的 `document_id`/`product_uid` 只能 `CONDITIONAL`；必须决定通过 run 文档身份还是 product_documents 关联，并处理同文档待确认+正式并存/多产品冲突 |
| OI-07 | `document_id` 稳定性与跨系统一致性未证实 | `load_pdf` 默认 `doc-{sha[:12]}`（`pdf_loader.py:58-61`），仅 48 bit 前缀；`product_read` 合成夹具使用 `doc-wp04-...` 形式（`tests/wp04_product_read_fixtures.py:15-22`） | 不能仅凭截断前缀做权威关联；需要决定是否使用完整 `sha256` 作为跨系统主锚，以及解析器 `document_id` 与 product_documents.document_id 的关系；冲突必须 fail closed |
| OI-08 | 无安全受控 `content_reference`；Level B 无安全读取能力结论 | `screenshot_reference` 仅模型字段、无生成器，且历史决策排除 Phase 2（`P0_2_OWNER_FINAL_DECISION_GUIDE.md:170`）；`source.pdf`/页 PNG 是本地路径，页 PNG 与 source.pdf 不在 manifest artifacts；无对象存储客户端/预签名；无逐证据哈希/MIME/大小 | Level A 首版 `content_reference` 只能 `null`；Level B 需独立评估存储授权、文件隔离、范围/大小/类型限制、内容完整性、租户隔离、审计、泄密风险，不得默认开放 |
| OI-09 | 证据链运行时校验/审计缺失 | `Parameter.evidence_ids` 只是字符串列表；`docs/DATA_CONTRACT.md:173-190` 要求未来 Audit 检查 SHA 归属、table/row/cell 归属、raw_text 值一致、unit/MPN、恰好解析一次；`src/icpdf/audit/__init__.py:1-6` 是 placeholder；`tools/validate_evidence.py` 不解析 evidence IDs | 孤立/重复/错误归属证据无法在运行时发现；需决定哪些校验必须在 WP-06 读取路径前完成，哪些延后但必须披露 |
| OI-10 | 多套 evidence 概念/类型/Source 未统一 | `EvidenceType`（domain）、逻辑边界 `kind`、`IdentityEvidence.kind`、分类 `EvidenceSource` 各不相同（`domain/evidence.py:12-17`、`logical_boundary.py:37-39`、`domain/product.py:31`、`classification/models.py:141`） | `evidence_type`/`source` 映射不得跨体系自动转换；需 Owner 决定权威分类体系及是否只服务 domain.Evidence 子集 |
| OI-11 | D-15 审计 operation/白名单/helper 边界不足 | 当前 `make_event` 硬编码 `product.read`（`audit.py:26,78-79`）；`ALLOWED_REQUEST_PARAMETER_NAMES={"document_id"}`（`audit.py:26-29`）；`handlers.py:383-419` 固定传入 `_AUDIT_REQUEST_PARAMETER_NAMES=("document_id",)`，不按路由区分；入口 B 参数为 `evidence_id` | WP-05 不扩展白名单；WP-06 需决定是否新增 `evidence.read` operation、是否允许记录 `evidence_id` 参数名称（不含值）；必须避免复用现有 helper 时把入口 B 错记为 `document_id`；并保持成功先审计、失败不返回数据；任何扩展需单独授权/敏感性评审 |
| OI-12 | 入口 A 结果数量/响应大小无上限 | 当前文档可包含大量表格/候选（`docs/PHASE1_3_EVIDENCE.md:43-47` 记录单 PDF 最多 301 表、9,328 候选）；本阶段禁止分页/任意过滤 | 需要 Owner 决定 Entry A 上限或后续分页策略；本草案要求超限 fail closed，不静默截断；不能为了性能只返回第一条/部分结果 |
| OI-13 | `pending_product_records.evidence_ref` 所有权与 schema 未定义 | nullable jsonb、无 CHECK/索引、无生产读写、仅合成夹具（`schema:56`、`tests/wp04_product_read_fixtures.py:93,111,147`）；product.read 明确不输出 | 不得用作 evidence.read 存储；若未来要定义其结构，须单独建立 schema/所有权/校验/安全评估，不能默认继承 |

## 3. 中低风险与治理事项

| ID | 事项 | 事实/依据 | 建议 |
|---|---|---|---|
| OI-14 | WP-04 既有披露继续有效 | 跨表同 `document_id` 冲突走空体 500；JWKS 不可用空体 500 外部形态未定；非成功路径审计 Sink 失败保留契约响应；测试 DB 角色为 owner；D-15 为本地最小审计（`docs/WP04_PRODUCT_READ_FUNCTIONAL_INTEGRATION.md:48-50`） | 不在 WP-05 修改 product.read；evidence.read 设计需明确复用或另行决定这些边界，不能静默掩盖 |
| OI-15 | 草案路径/错误码/空值语义需 Owner 确认 | 入口 A/B 路径为草案；`409 CONFLICT` 为新增错误码草案；`evidence_status=null` 是否允许返回、缺失字段是否以 `null` 保留均需批准 | WP-06 前以 Owner 决策冻结；本文件不改 `product.read` 封闭错误码 |
| OI-16 | 文档与代码状态不一致 | `docs/ARCHITECTURE.md:3` 仍写 Phase 0/无解析；实际 `src/icpdf/parser` 已有解析实现；历史决策文档分散在 `reviewer/p0_2...`、`docs/` | 以固定提交代码/schema 为准；Reviewer 复核时优先查代码；后续可另行整理文档，不在 WP-05 修改应用代码/文档 |
| OI-17 | run 目录保留期/删除/权限未定义 | `RunStore` 仅应用层拒绝覆盖，无 GC/保留期/ACL/加密；文件可被外部进程修改或删除；引用可能悬空 | WP-06 前明确数据保留、失效检测、租户隔离与存储权限；不能假设文件永久存在或天然安全 |
| OI-18 | 无真实证据数据验证；只有合成数据库夹具 | 本工单禁止读取真实证据/使用真实数据；`product_read` 仅隔离合成 PostgreSQL 测试库（`001_product_read_schema.sql:1-2`、`docs/WP04...:5`） | 后续 WP-06/08 也须使用合成数据验证；真实环境接入需另行授权，不得把合成测试通过当作生产就绪 |

## 4. Owner 决策清单（建议按顺序）

| 决策项 | 建议 | 说明 |
|---|---|---|
| D1：WP-05 与 D-5 的关系 | 将 WP-05 作为 Phase 2 前置设计储备，不改变首期“无 `/evidence` API”决定；若要在首期引入，须另行明确范围变更 | 当前 D-5 仍为 `OWNER_DECIDED`；避免设计稿被误读为已批准 |
| D2：是否批准 Level A 设计方向 | 仅在 D1 明确且满足下列技术前置后批准 WP-06；Level B 另行评估 | 本工单不请求实现授权 |
| D3：权威证据来源 | 先选择并授权证据源/读模型（复用现有 run artifacts 的受控派生读模型，或经评估的新存储）；不得假定 `evidence_ref` 可用 | 对应 OI-01、OI-13 |
| D4：稳定 `evidence_id` 方案 | 要求跨 run/文档/租户可稳定定位，禁止数组下标/逻辑边界 ID 冒充；具体编码另行设计/评审 | OI-02 |
| D5：证据状态体系 | 定义权威生命周期状态及可读集合；当前无状态时默认 fail closed，或明确接受 `null` 状态元数据的风险边界 | OI-03 |
| D6：租户模型 | 明确租户声明/服务端映射、存储归属与跨租户拒绝；在关闭前不实施 evidence.read | OI-04 |
| D7：文档/产品关联权威 | 明确使用完整 `document_sha256` 还是 `document_id` 作为主锚、parser 与 product_read 的映射规则、冲突处理 | OI-06、OI-07 |
| D8：审计边界 | 决定是否新增 evidence.read operation；是否申请将 `evidence_id` 加入参数名白名单（不含值）；保持 D-15 最小字段 | OI-11 |
| D9：错误契约/路径 | 确认入口 A/B 路径、是否引入 `409 CONFLICT`，以及成功空集合/不可读状态/超限行为 | OI-12、OI-15 |
| D10：Level B 评估 | 仅在 Level A 验收后，另行授权 WP-07；不得默认开放正文/截图/bbox/路径 | OI-08、D-C §3D |

## 5. 后续阶段建议（均未批准）

### WP-06：evidence.read Level A 元数据查询基础实现（未授权）

前置门槛：

1. Owner 明确 D1–D9（至少 D1/D3/D4/D5/D6/D7/D8 关闭）；
2. 已确定权威证据来源/读模型，并证明只读、租户隔离、无冲突；
3. 已冻结 evidence.read Level A 响应字段、错误契约、路径、审计 operation/参数名决策；
4. 所有测试仅使用合成数据；不得连接真实证据存储/生产库，不得读取真实证据文件正文。

建议范围（若获单独授权）：

- 新增独立 evidence.read 路由/仓储接口，不修改 `product.read` 响应/错误/路由；
- 强制独立 `evidence.read` scope，认证/scope 先于仓储，输出边界再校验；
- 实现 Level A 元数据字段映射（仅按 `WP05_EVIDENCE_DATA_MAPPING.md` 的可证实字段，缺失返回 `null`）；
- 对不存在/不可见、零条、多条、冲突、版本/状态不可读、引用失效、审计失败等场景建立测试矩阵；
- 审计复用 D-15 最小字段与 JSONL sink，成功先审计后返回。

### WP-07：证据内容读取能力评估与独立授权（未授权）

仅在 Level A 验证并取得 Owner 决策后评估；需单独评估：

- 存储访问授权与文件隔离（对象存储/本地文件/数据库各自边界）；
- 内容完整性（逐内容哈希/签名/来源追溯）、大小上限、MIME/类型校验；
- 租户隔离与跨租户/路径遍历/SSRF/预签名 URL 泄露防护；
- 审计（不记录正文/路径/凭据）与数据泄露/版权/截图风险；
- D-C §3D 与 D-5 对原始 evidence/summary/截图的 Phase 2 限制。

本工单 Level B 结论：**不具备已证实的安全读取条件，不开放**。

### WP-08：HTTP 集成、调用方联调及合成数据验证（未授权）

- 使用合成数据/隔离测试库验证协议、错误码、审计、只读、租户隔离与输出边界；
- 不接入生产/staging，不创建/分发真实凭据，不部署 Keycloak，不推送应用远端；
- 独立 Reviewer 复核通过后再另行请求发布/环境授权。

## 6. 主要风险汇总

| 风险 | 等级 | 说明 | 缓解建议 |
|---|---|---|---|
| 跨租户读取/存在性泄露 | 高 | 当前无 tenant 列/claims；请求 ID 可能被用于试探资源存在性 | 先关闭 OI-04；资源不存在/不可见统一 403；禁止返回路径/内部 ID 值到审计/响应 |
| 证据正文/敏感信息泄露 | 高 | `raw_text`、`bbox`、截图、源 PDF 可能含原文/版面/版权信息；`source_uri` 可能含内部路径 | Level A 不返回正文/路径；`content_reference=null`；Level B 独立授权 |
| 任意选择记录导致错误证据 | 高 | 同 evidence_id/多产品/版本冲突无 DB 唯一约束 | fail closed；不得去重/取首条；补冲突检测与测试 |
| 证据标识不稳定/碰撞 | 高 | evidence_id 仅模型/one-run；document_id 仅 SHA 前 12 位 | 采用完整 SHA/稳定命名空间；跨系统映射验证；冲突拒绝 |
| 审计绕过或泄露 | 中高 | operation/白名单未扩展；成功路径审计失败需拒绝数据 | 复用 D-15 最小字段；成功先审计；不扩白名单除非单独授权 |
| 悬空/过期引用与完整性不足 | 中高 | run 文件可被删除/修改；source.pdf/页 PNG 未入 manifest artifacts；无逐证据哈希 | 存储保留/权限方案；校验存在与哈希；Level A 不返回路径；Level B 前补齐完整性设计 |
| 范围蔓延（把 WP-05 当实施批准） | 中高 | D-5 明确首期无 `/evidence`；草案新增 409/路径 | 保持 `PROPOSED_NOT_APPROVED`；WP-06/07/08 分别授权 |
| 响应过大/服务退化 | 中 | Entry A 可能返回大量记录，本阶段无分页 | 设上限并 fail closed，不截断；后续另行设计分页 |
| 文档漂移 | 低 | ARCHITECTURE 状态过时、文档分散 | 以固定提交代码/schema 为准；Reviewer 核查关键结论定位 |

## 7. 范围合规声明（A09）

本阶段仅执行以下操作：

- 在固定提交 `96ec641547880910ec3989c3f797d666291e0067` 的 detached worktree `C:\Users\Administrator\AppData\Local\Temp\wp05-inspect-96ec641` 中只读检查源码、schema、迁移脚本和文档；
- 在项目目录与评审仓库中生成 5 份 Markdown 交付物、1 份 SHA-256 清单及交付说明/基线证据文件；
- 未修改应用业务代码或现有接口行为；未运行 DDL/迁移/数据库写入；未连接数据库或对象存储；未读取、下载、复制或展示真实证据文件正文；未使用真实用户数据、真实业务证据或生产凭据；未部署 Keycloak/Realm/Client/签名密钥；未创建/分发/使用 API 凭据；未接入 staging/生产；未修改 `product.read` 冻结契约；未把本阶段设计结论表述为 Owner 已批准契约。

## 8. 验收标准 A01–A10 对应

| 编号 | 验收项 | 对应交付物/章节 | 结论 |
|---|---|---|---|
| A01 | 数据模型完整性 | `WP05_EVIDENCE_DATA_MODEL_INVENTORY.md` 第 1–9 节 | 已调查五类 evidence 概念、字段/标识/关联/约束；未知项第 8 节列出 |
| A02 | 存储边界 | `WP05_EVIDENCE_STORAGE_BOUNDARY.md` 第 0–9 节 | 区分元数据/内容引用/正文；无独立证据存储/对象存储；UNKNOWN 已标注 |
| A03 | 复用判断 | `WP05_EVIDENCE_DATA_MAPPING.md` 第 3–4 节 | 说明可复用/不可复用对象；不预设新增表；结论为当前不足以直接支撑 API |
| A04 | 契约完整性 | `WP05_EVIDENCE_READ_CONTRACT_DRAFT.md` 第 3–7 节 | 入口 A/B 请求、响应、认证、错误与异常场景均定义 |
| A05 | 权限隔离 | 契约草案第 1、5、6 节 | 独立 `evidence.read`；`product.read` 不自动授予；不改变冻结契约 |
| A06 | 歧义处理 | 契约草案第 7 节、数据映射第 5 节 | 多条/冲突/多产品/版本/状态/引用失效均 fail closed，不取首条 |
| A07 | 审计设计 | 契约草案第 6 节 | 复用 D-15 最小字段/JSONL；参数名仅白名单；不扩白名单；不记录敏感值 |
| A08 | 证据可追溯 | 全部交付物引用 `path:line`/schema/文档；数据映射第 1–3 节 | 关键结论可定位；缺失项标 `NOT_AVAILABLE`/`UNKNOWN` |
| A09 | 范围合规 | 本文件第 7 节 | 无代码/DB 变更、无正文读取、无部署/凭据操作 |
| A10 | 完整交付 | `WP05_SHA256SUMS.txt` + 固定 Git 提交与交付包 | 六份指定文件齐全，SHA-256 清单可核验（由交付包生成/复核） |

## 9. Reviewer 只读复核建议清单

1. 核对固定提交：应用基线 `96ec641547880910ec3989c3f797d666291e0067`；确认交付包中文件与 `WP05_SHA256SUMS.txt` 一致。
2. 抽查关键数据模型结论是否能在源码/schema 对应行定位（重点：`domain/evidence.py`、`domain/product.py`、`domain/parameter.py`、`logical_evidence.py`、`001_product_read_schema.sql`）。
3. 核对 API 字段映射是否无无依据推导（尤其 `evidence_id`、`evidence_type`、`document_id`、`product_uid`、`content_reference`）。
4. 核对 `product.read`/`evidence.read` scope 隔离是否明确，未把 `product.read` 当授权或返回字段。
5. 核对 Level A 与 Level B 是否严格分开，未默认开放正文/截图/路径/URL。
6. 核对是否出现超出授权范围的操作（代码修改、DDL、真实正文读取、凭据/部署）。
7. 核对未决事项（尤其 D-5 冲突、无证据存储、无稳定 ID、无租户、无状态）是否如实披露，未被设计结论掩盖。