# P7 读取行为影响分析 — pending/confirmed 并存与生命周期策略

> 性质：设计层影响分析，不构成实施或授权。当前实现未做任何修改。

## 1. 当前读取行为（基线，已由源码与 P5/P6 证实）

### 1.1 查询与异常路径

- `src/icpdf/api/postgres_repository.py` L27-L54 `_READ_QUERY`：
  - confirmed 分支：`product_documents d JOIN product_identities i ON i.product_uid = d.product_uid WHERE d.document_id = %s`
  - pending 分支：`pending_product_records p WHERE p.source_document_id = %s`
  - 两分支 `UNION ALL ... LIMIT 2`
- `postgres_repository.py` L111-L129：`SET TRANSACTION READ ONLY`；`fetchall()`；0 行 → `ProductNotFoundError`；>1 行 → `ProductReadAmbiguityError`；1 行 → 200 映射。
- `handlers.py` L707-L730：`ProductNotFoundError` → 403(b) `FORBIDDEN`（无挑战头）。
- `handlers.py` L756-L772：`ProductReadAmbiguityError` 落入 `except Exception` → `_internal_error_response()`（L300-L316）→ HTTP 500 空 body。
- P5 结论：403(b) 符合 v4 契约 §2.3(b)/AC-4；空 500 是契约外内部错误最小安全措施，非契约响应；U-1 Option A 已接受现状。
- P4 结论：Morrishk BFF 将上游空 5xx 映射为 502 `BFF_UPSTREAM_INTERNAL_ERROR`。

### 1.2 当前行为矩阵（单文档读取 `GET /product/read/{document_id}`）

| 数据状态 | 查询结果 | HTTP 行为 | 契约/说明 |
|---|---|---|---|
| 两表均未命中 | 0 行 | 403(b) `FORBIDDEN`，无 `WWW-Authenticate` | v4 §2.3(b)/AC-4 契约定义 |
| 仅 `product_documents` 命中 | 1 行 | 200 产品数据 | v4 成功响应 |
| 仅 `pending_product_records` 命中 | 1 行 | 200 产品数据（pending 映射） | v4 成功响应 |
| **两表同时命中同一 `document_id`** | **2 行** | **500 空 body**（BFF 502） | **非契约响应；P5 Option A / P6 方案 D 现状** |

## 2. 三种生命周期策略对读取行为的影响

| 策略 | 转正完成后同一文档的读取结果 | 是否需改读取代码 | 是否需改 Schema | 是否需改契约 | 风险/说明 |
|---|---|---|---|---|---|
| **A：删除旧 pending** | 仅 confirmed 命中 → 200 | 否（前提：删除成功且无其他冲突） | 原则上否（删除为 DML，需写授权与治理规范；若新增归档表另议） | 否 | 删除失败/部分失败会残留并存 → 仍 500；历史线索需外部留存；不可逆需回滚方案 |
| **B：保留历史（无状态标记）** | 仍 2 行 → 空 500（BFF 502） | 若维持现状则否；若要恢复 200 则**必须改读取逻辑**（如按规则忽略某行） | 否（现状） | 若改变冲突/成功行为，可能需契约评估 | 现有模型无法区分历史与当前有效 pending；持续 500 影响可用性；改读取可能掩盖真实冲突 |
| **C：保留 + 终结/取代状态** | 视过滤规则：若历史行被过滤且无有效 pending 冲突 → confirmed 单命中 200；若仍有有效 pending 并存 → 仍冲突 | **是**（查询需按状态过滤/排序） | **是**（新增状态字段/索引，需迁移与回填） | 若仅过滤内部历史行且不新增对外错误码，可能不需改契约；但成功/失败边界变化需评估 | 状态语义/枚举须 Owner 裁定；存量回填、迁移、兼容性成本最高 |

## 3. 两表并存时的语义选项

| 选项 | 描述 | 当前状态 | 所需决策/授权 |
|---|---|---|---|
| **S1：始终 fail-closed（现状）** | 同一 `document_id` 同时在两表 → `ProductReadAmbiguityError` → 空 500；不返回 200/403 | **当前生效**（P5 Option A / P6 方案 D） | 维持现状无需新授权；继续沿用 |
| **S2：Owner 批准的例外** | 例如 confirmed 存在时忽略历史/特定 pending，或按状态过滤后返回 confirmed | **未批准、未实现、未定义** | 需 Owner 明确业务规则（何种条件可忽略、依据字段）、契约影响评估（含 AC-5 防枚举与冲突响应语义）、代码/测试/Schema 修改授权；不得由设计稿或实现自行推断 |

> 说明：S2 不等于“选择 B”。即使选 B（保留历史），在没有状态标记或可靠业务规则前，读取侧无法安全识别“历史 pending”；若仅凭时间戳或“confirmed 存在即忽略 pending”推断，属于新增业务语义，必须由 Owner 明确批准并另行评估。

## 4. 受影响与不受影响的路径

- 受影响：仅 `PostgresProductReadRepository.get_by_document_id` → `GET /product/read/{document_id}` 的单文档读取；冲突时审计记录 `server_error/internal_error/500`；Morrishk BFF 502 映射。
- 不受影响：不存在文档的 403(b)、认证 400/401/403(a) 流程、200 响应字段结构、`evidence.read`（不存在）、批量/列表/写入接口（不存在）。
- P5 新增的 DB-free 冲突安全属性测试（`test_product_read_p5_ambiguity_semantics.py`）与 WP04 合成冲突夹具（`doc-wp04-conflict-001`）代表当前 fail-closed 行为；P7 不建议修改或清理，任何生命周期实现若改变该行为，需同步评估测试与夹具（另行授权）。

## 5. 结论

1. 在不改代码/Schema/契约的前提下，只有方案 A 能在正常转正后消除两表并存并恢复 200；B 会持续 500；C 必须配套改读取与 Schema。
2. 两表并存默认语义应继续维持 S1（fail-closed），与 P5/P6 已验收边界一致；S2 例外需 Owner 单独批准并另立授权。
3. 本文件仅作设计影响分析，未修改任何读取逻辑、测试或契约。
