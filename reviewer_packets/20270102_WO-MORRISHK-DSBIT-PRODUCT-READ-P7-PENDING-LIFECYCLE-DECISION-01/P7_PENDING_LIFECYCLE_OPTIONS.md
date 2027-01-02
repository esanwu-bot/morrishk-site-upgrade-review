# P7 Pending → Confirmed 生命周期方案比较

> 性质：设计分析与决策支持。**不构成 Owner 已批准的业务规则**；所有方案均未获实施授权。

## 1. 依据复核

### 1.1 Stage A v3 设计要点（审核仓 commit `120349c`，SHA-256 `1e12d950...`）

| 位置 | 设计内容 | 对生命周期的含义 |
|---|---|---|
| §一 L29 | 不在范围：身份谱系、API 审计存储、旧 `product_id` 映射表、**lifecycle 状态与任何业务自然键唯一约束**、Tenant/ACL/OAuth 存储 | 设计阶段明确未定义 lifecycle 状态与业务自然键唯一约束 |
| §2.1 L39-L49 | `product_uid` 必须唯一；明确不设 `lifecycle_status` 及任何 ACTIVE/INACTIVE 表达；`variant_key` 本表内必须非空 | confirmed 侧无“有效/失效/历史”状态 |
| §2.3 L61-L67 | 进入对象1条件：Brand、MPN、`variant_key` 均满足已批准条件（D-04）；未确认或 variant 不确定留在队列 | 转正有准入条件，但未规定旧队列行如何处置 |
| §2.5 L77-L84 | `pbk1` 由 `(mpn_norm, brand_norm)` 派生，不保证 variant 级唯一；`product_uid` 才是 variant 级唯一标识 | `pbk1` 唯一性不能作为生命周期依据 |
| §三 L86-L106 | 对象2 独立待确认队列：“正式身份之外的待处理记录集合，与对象1逻辑独立（不同表、不同主键空间）”；`source_document_id` 为来源文档标识；明确不设 `product_uid`/`pbk1` | pending 表与 confirmed 表无 DB 级关联；独立主键空间 |
| §五 L142-L148 | 对象4 文档关联：`product_uid` + `document_id`；**建立时机：仅当记录已进入对象1后建立；待确认阶段的文档关联留在对象2** | 同一文档可能先有对象2关联、后进入对象1/对象4；但未规定旧对象2行删除/保留/标记 |
| §4.1 L130 | “冲突挂起能力：须能表达‘冲突挂起、待人工裁决、不自动覆盖’（D-17）”，位于对象3 Brand 权威数据设计 | 该能力描述属于 Brand 注册表设计，**不能直接推定为 pending 队列的状态语义** |

### 1.2 `product.read v4` 契约（commit `7d237049...`，SHA-256 `ac075060...`）

- 契约只定义对外 HTTP 响应语义（200/400/401/403；第 26 行明确“500 空体 / 422 / `lifecycle_status` 仍不在契约内”）。
- 契约**不定义**存储层 pending/confirmed 生命周期，也不定义冲突响应；P5 已按 Option A 接受现状，P6 已确认方案 D。
- 因此生命周期规则属于**存储/业务规则层**设计，但若改变读取结果或冲突响应，仍可能触及契约与测试边界，需另行评估。

### 1.3 现有存储模型与 P6 事实

- `product_documents(document_id PK, product_uid FK, document_version, normalizer_version, created_at)`
- `pending_product_records(pending_id PK, source_run_id, source_document_id UNIQUE, brand, mpn, brand_status, mpn_status, requested_mpn_raw, normalized_mpn, brand_raw, brand_candidate_ref, variant_key_candidate, pending_reasons, evidence_ref, document_version, normalizer_version, created_at, updated_at)`
- `product_identities(product_uid PK, pbk1, brand_norm, mpn_norm, variant_key, brand_status, mpn_status, ...)`
- 无 lifecycle/取代状态列；无跨表约束、触发器、视图、函数；`pending_product_records` 与 `product_documents` 仅靠文档标识值匹配（`source_document_id` vs `document_id`）。
- 读取查询 `_READ_QUERY` 为两分支 `UNION ALL ... LIMIT 2`；两表同时命中同一 `document_id` 即抛 `ProductReadAmbiguityError` → 空 500（P6 已证实）。
- 当前隔离测试库唯一重叠记录为 WP04 合成夹具刻意构造；真实业务数据重复 `NOT_VERIFIED`。

## 2. Pending → Confirmed 转换过程与记录关联关系（设计层梳理，`DESIGN_ONLY`）

### 2.1 依据设计可确认的关系

```
文档处理标识 document_id（非产品身份，D-11）
   │
   ├─ 待确认阶段：pending_product_records
   │    · pending_id（队列自有主键，与 product_uid 不同命名空间，D-22）
   │    · source_run_id（来源解析运行）
   │    · source_document_id = 文档处理标识
   │    · brand/mpn + brand_status/mpn_status + pending_reasons + evidence_ref 等
   │    · 无 product_uid / pbk1 字段（设计明确不设）
   │
   └─ 转正条件满足后（Brand、MPN、variant_key 均满足已批准条件，D-04）：
        · product_identities：生成/复用 product_uid、pbk1（variant 级唯一为 product_uid）
        · product_documents：建立 document_id → product_uid 关联（对象4，仅进入对象1后建立）
```

### 2.2 设计未定义、无法验证的环节（`NOT_VERIFIED` / 缺口）

| 缺口 | 说明 |
|---|---|
| 转正操作是否原子 | 是否在同一事务内完成“插入对象1 + 插入对象4 + 处理旧 pending 行”，设计未规定 |
| 旧 pending 行处置 | 删除、保留、还是增加状态标记，设计未规定（`NOT_DECIDED`） |
| 文档标识关联 | 两表无外键/触发器；`source_document_id` 与 `document_id` 仅值匹配，若文档标识变更或复用无约束保护 |
| 存量数据 | 真实数据是否存在历史遗留 pending 行 `NOT_VERIFIED`（未授权访问真实数据） |
| 实现代码 | 仓库内未发现生产写入/转正实现（P6 记录），现有实现仅测试夹具 INSERT；真实转换流程 `NOT_VERIFIED` |

## 3. 三种生命周期策略比较

| 维度 | 方案 A：删除旧 pending 记录 | 方案 B：保留历史记录（无状态标记） | 方案 C：保留并增加明确的终结/取代状态 |
|---|---|---|---|
| 转正后 `pending_product_records` | 删除对应 `source_document_id` 行 | 原行保留，字段不变 | 原行保留，增加状态字段（取值/状态机待 Owner 定义） |
| 两表并存（同一 `document_id`） | 正常转正后不再并存 | 持续并存 | 持续并存（历史行仍在，但可被状态区分） |
| 对当前读取行为（`_READ_QUERY`） | 删除成功且无其他冲突时，confirmed 单命中 → 200；无需改读取代码 | 现状查询仍返回 2 行 → 空 500；除非改读取逻辑/契约/加例外 | 需读取查询按状态过滤或排序（改代码）；否则仍 2 行 → 空 500 |
| 审计与可追溯性 | 旧 pending 的 `pending_reasons`、`evidence_ref`、`source_run_id`、`document_version`、`created_at/updated_at` 等从 `product_read` 表消失；是否可从 RunStore/审计日志追溯需另行确认 | 线索完整保留在表内，但无法区分“历史”与“仍有效待确认” | 线索完整保留且可区分有效/历史；需定义哪些字段保留、状态变更时间/操作者等（若需要） |
| 重复检测 | 并存消失，重叠检查归零 | 重叠检查长期命中；需人工解释为“历史”而非异常 | 重叠检查可结合状态区分“历史并存”与“有效冲突”；检测规则需重定义 |
| 数据一致性/回滚 | 删除不可逆风险；需明确同事务或可重试清理、失败回滚、审计留存 | 无删除风险，但读取持续失败（500）影响可用性 | 无删除风险；需存量回填与状态迁移一致性保障 |
| 对 Schema/迁移影响 | 原则上无需 Schema 变更（删除为 DML，但需写授权与操作规范）；若需保留审计可能新增归档表（另行设计） | 无需 Schema 变更，但无法在现有模型内解决区分问题 | 需 Schema 变更（状态字段/索引/约束/迁移脚本），并评估存量数据回填与兼容性 |
| 对 `product.read v4` 契约影响 | 不改契约；不存在的文档仍 403(b)，confirmed 200 | 若不改读取逻辑，持续 500（非契约内部错误）；若加“confirmed 优先”例外，涉及行为变更，需契约/防枚举评估 | 过滤历史行后，同一文档转正后读取稳定 200；但冲突响应仍未在 v4 定义，需单独决策 |
| 适用条件 | 业务确认历史 pending 细节无需保留在 `product_read` 表；有可靠外部审计/归档；允许 DB 写 | 仅在同时明确“如何识别历史记录”的读取规则（实际等价于需改读取逻辑或 C 的状态）时才有意义 | 业务要求完整保留历史并可区分有效/历史；接受 Schema 迁移与读取代码变更成本 |
| 主要风险 | 历史线索丢失、误删、删除失败留下并存冲突 | 不单独可行：现有模型无法区分历史/有效，且持续触发空 500；若靠时间戳推断不可靠 | 状态语义/命名需 Owner 裁定（不得设计稿自创）；迁移复杂、存量回填风险、读取行为变化需契约/测试评估 |

> 方案 C 的“状态字段/取值/状态机”仅为设计维度描述，**不构成任何已批准枚举或字段命名**；不得据此实施。

## 4. 影响分析要点

1. **审计**：方案 A 会移除表内 pending 细节，必须明确是否依赖 RunStore/审计日志满足追溯；B/C 保留表内线索，但 B 无法区分历史，C 需定义状态变更审计。
2. **重复检测**：当前 P6 的跨表重叠检查在 B/C 下仍会命中，需要按状态或业务规则重新定义“有效冲突”；在 A 下正常转正后归零。
3. **读取行为**：详见 `P7_READ_BEHAVIOR_IMPACT.md`；A 无需改读取；B 默认持续 500；C 需过滤状态（代码/Schema 变更）。
4. **数据一致性**：A 需事务/回滚与审计方案；C 需存量回填与状态迁移一致性；B 不解决不一致，仅保留。
5. **迁移与兼容**：A 为 DML 治理（仍需授权与备份/回滚）；C 为 Schema 迁移（需迁移设计、回填、兼容与回滚演练）；B 不涉及迁移但需读取规则配套。

## 5. 推荐方案（有条件，非 Owner 决定）

- **短期推荐**：维持 P6 方案 D（暂不决定生命周期策略），当前 fail-closed 行为不变，不影响已验收系统；等待 Owner 明确业务对“历史 pending 审计线索是否必须保留在 `product_read` 表内”和“是否允许后续改读取逻辑/Schema”的取舍。
- **若 Owner 决定必须定规则**：
  - 若历史 pending 细节无需留在 `product_read`（可由 RunStore/归档/审计日志承担追溯），且允许后续 DB 写治理 → **倾向 A**，但需先明确删除时机、事务边界、失败回滚与审计留存条件。
  - 若历史 pending 必须保留且必须与“当前有效待确认记录”区分 → **倾向 C**，但需先定义状态语义/状态机（Owner 裁定，设计稿不代定）、存量回填与迁移方案。
  - **B 不建议单独采用**：在现有模型下无法区分历史与有效记录，且同一文档两表并存会持续触发空 500；若选 B，必须同时明确读取侧识别历史记录的规则（等价于需要改读取逻辑或引入 C 的状态标记）。
- **两表并存语义**：默认继续保持 fail-closed（P5 Option A）；任何例外（例如 confirmed 存在时忽略特定 pending）都必须由 Owner 明确批准，并另行评估契约影响（含防枚举 AC-5）、代码与测试授权；本设计不建议、也未设定任何例外。

## 6. NOT_VERIFIED / DESIGN_ONLY 清单

- `DESIGN_ONLY`：转换过程、记录关联图、生命周期策略与影响分析均基于 Stage A v3 设计文本与现有 Schema/查询实现，不代表真实系统已实现转正流程。
- `NOT_VERIFIED`：真实业务数据是否存在历史遗留 pending、真实转正实现及事务边界、`D-04/D-11/D-17/D-22/D-44` 原始裁定全文逐字核对。
- `NOT_DECIDED`：转正后旧 pending 处理策略（A/B/C/暂不决定）、并存例外、审计留存要求、是否允许后续改读取逻辑/契约/Schema。
