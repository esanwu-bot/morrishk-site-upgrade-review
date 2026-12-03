# 阶段A — `product.read` 最小存储模型设计（引擎无关，v1）

| 字段 | 内容 |
|---|---|
| 文档性质 | **阶段A设计产物**——最小存储模型的语义设计（表/字段/关系/约束语义）与现有代码兼容性记录；**不含SQL DDL**（引擎未定，见§六.1）；不是裁定记录，不构成阶段B实施授权 |
| 授权依据 | `STORAGE_AUTHORIZATION = AUTHORIZED（仅阶段A）`，Owner 2026-12-03 裁定（commit `1b1a7aa`）；申请依据 v6（commit `fec49ec`） |
| 设计输入 | `product.read` 契约 v3 冻结版（commit `f1626dc` / 正文 `cd120ef`）；D-01、D-02、D-04、D-05、D-08、D-11、D-12、D-15、D-20、D-21、D-22 |
| 状态 | `STAGE_A_DESIGN — AWAITING_OWNER_REVIEW` |
| 创建时间 | 2026-12-03 |

---

## 一、范围与边界

本文档仅覆盖 v6（`fec49ec`）§三列出的四项最小存储对象：

| # | 对象 | 设计章节 |
|---|---|---|
| 1 | 正式产品身份注册表 | §二 |
| 2 | 独立待确认队列 | §三 |
| 3 | Brand 权威数据及别名关联 | §四 |
| 4 | 文档关联 | §五 |

**不在本文档范围**：身份谱系记录（D-06）、API 调用审计存储（D-15）、旧 `product_id` 映射表（D-07）、lifecycle 状态与任何正式唯一性约束、Tenant/ACL/OAuth 存储（D-24~D-49）、`evidence.read` 相关存储。

**本文档不含**：SQL 语句、迁移脚本、执行计划、索引创建语句、任何数据库连接配置。

## 二、对象1：正式产品身份注册表

**语义**：仅承载已满足完整正式身份条件的记录。

### 2.1 字段设计

| 字段（语义名） | 语义 | 空值 | 依据 |
|---|---|---|---|
| `product_uid` | 注册表 surrogate 主标识，稳定不变 | 否 | D-05、D-08 |
| `pbk1` | 业务自然键字符串（由规范化 Brand + 规范化 MPN + variant_key 组合派生） | 否 | D-05、D-08、D-04 |
| `brand_norm` | 规范化 Brand（经 Brand 注册表确认后的规范形式） | 否 | D-01、D-02 |
| `mpn_norm` | 规范化 MPN | 否 | D-03 |
| `variant_key` | 变体键；**字段在设计中可空，但空值记录不得据此获得正式身份**（见2.2） | 是（设计上） | D-04 |
| `brand_status` | Brand 维度确认状态；在正式注册表中仅允许 `CONFIRMED` | 否 | D-12 |
| `mpn_status` | MPN 维度确认状态；在正式注册表中仅允许 `CONFIRMED` | 否 | D-20 |
| `identity_created_at` | 正式身份建立时间 | 否 | 审计最小要求 |
| `identity_updated_at` | 最后变更时间 | 否 | 审计最小要求 |
| `normalizer_version_at_creation` | 建立身份时所用归一化规则版本（供 `product.read` 的 `normalizer_version` 字段取值/追溯） | 否 | 契约 v3 版本语义、D-11 |

**明确不设字段**：`lifecycle_status` 及任何 ACTIVE/INACTIVE 表达（lifecycle 枚举未裁定）；证据全文；`document_id`（文档关系见§五）；旧 `product_id`（映射表另行）。

### 2.2 进入条件（设计层面的硬约束）

| 状态 | 是否允许写入本表 |
|---|---|
| Brand、MPN 任一未确认 | 否（应在§三队列） |
| Brand、MPN 已确认，但 `variant_key` 不能可靠确定 | **否**（保留为§三队列的待处理记录） |
| Brand、MPN、`variant_key` 均已满足已批准条件 | 是 |

## 三、对象2：独立待确认队列

**语义**：正式身份之外的待处理记录集合，与对象1逻辑独立（不同表、不同主键空间）。

### 3.1 字段设计

| 字段（语义名） | 语义 | 空值 | 依据 |
|---|---|---|---|
| `pending_id` | 队列自有标识（与 `product_uid` 不同命名空间，不得复用） | 否 | D-22 |
| `source_run_id` | 来源解析运行标识（证据定位锚点之一） | 否 | D-01 证据、现有 `RunStore` 机制 |
| `source_document_id` | 来源文档标识（文档处理标识，非产品身份） | 否 | D-11 |
| `requested_mpn_raw` | 请求中的原始 MPN 文本 | 是 | D-03、现有 `Product.requested_mpn` |
| `normalized_mpn` | 已归一化的 MPN（可能缺失） | 是 | D-03 |
| `brand_raw` | 解析得到的原始 Brand 文本（可能缺失或不可确认） | 是 | D-01、D-12 |
| `brand_candidate_ref` | 候选 Brand 的引用（若可指向§四注册表记录） | 是 | D-01、D-12 |
| `variant_key_candidate` | 变体键候选（variant_key 未定阶段可为空） | 是 | D-04 |
| `pending_reason` | 记录处于待处理的原因（**取值集合不在本文档定义**，见§六.3） | 否 | D-12、D-20、D-04 |
| `evidence_ref` | 证据引用（文档标识 + 页码 + 字段定位），**不复制证据全文** | 否 | D-01 |
| `created_at` / `updated_at` | 入队与最后更新时间 | 否 | 审计最小要求 |

**明确不设字段**：`product_uid`、`pbk1`（不论是否为空都不得出现，避免误用为正式标识）。

### 3.2 必须能区分的三种待处理情形（能力要求，非枚举定义）

1. Brand 未确认（D-12 的 `PENDING_BRAND` 语义）；
2. MPN 待确认（D-20 的 MPN `PENDING` 语义）；
3. Brand、MPN 已确认但 `variant_key` 不能可靠确定（D-04 三元组不完整）。

**本文档仅要求"可区分"，不定义任何状态值名称**；具体命名与取值集合留待 Owner 确认（见§六.3）。

## 四、对象3：Brand 权威数据及别名关联

**语义**：Brand 权威来源（注册表 + 别名 + 证据引用），支撑 Brand 确认。

### 4.1 设计要素

| 要素 | 语义 | 依据 | 边界 |
|---|---|---|---|
| Brand 注册记录 | 规范化 Brand 的权威条目（规范名、显示名） | D-01、D-02 | 仅权威条目，不含产品身份 |
| 别名关联 | 别名（规范化后）→ Brand 注册记录的关联 | D-02、D-16 | 作用域字段需能区分 GLOBAL / TENANT；TENANT 维度**仅保留字段位置，不启用**（D-16 有条件） |
| 证据引用 | Brand 注册记录的确认依据引用（文档标识 + 页码 + 字段定位） | D-01 | 不复制证据全文；不扩大到 `evidence.read` |
| 历史与变更 | 保留历史别名与变更记录（谁、何时、依据） | D-17 | 冲突/历史名的**处理流程**不属本设计 |
| 冲突/待裁决能力 | 需能表达"冲突挂起、待人工裁决"，不自动覆盖 | D-17 | 具体状态命名与有效期字段语义**不定义**（D-44 未裁定，见§六.4） |

### 4.2 与现有代码的关系

`src/icpdf/domain/product.py` 中的 `IdentityEvidence` 是 `Product` 的子字段，**随 `Product` 在单次解析中生成、不持久化**。因此：

- 本文档的"证据引用"**不能假定**可由 `IdentityEvidence` 直接提供；
- 必须先核实：证据内容是否有稳定可引用标识（如 `run_id + document_id + 字段路径`），以及该标识在现有 `RunStore` 产物中是否可稳定重建；
- 该核实属阶段A任务，**尚未完成**（见§六.5）。

## 五、对象4：文档关联

**语义**：已确认产品身份与其来源文档之间的关联关系。

### 5.1 设计要素

| 要素 | 语义 | 依据 | 边界 |
|---|---|---|---|
| 关联主体 | `product_uid`（对象1）与 `document_id`（文档处理标识） | D-11 | `document_id` 不得作为身份替代键，须在字段说明与接口注释中显式标注 |
| 版本信息 | 文档版本（`document_version`）可为空；解析版本（`normalizer_version`）与文档版本分别记录 | D-11 | 版本缺失或冲突时不自动推断先后 |
| 关联建立时机 | 仅当记录已进入对象1（正式身份）后建立 | D-11、v6 §2.4 | 待确认阶段的文档关联留在对象2，不写入本表 |

## 六、待 Owner 确认事项（阶段A未决，影响阶段B DDL）

1. **数据库引擎**：本次按"引擎无关设计"交付，未编写 SQL；DDL 方言待引擎确定后补充（PostgreSQL 与 MySQL 在部分唯一约束、生成列、CHECK 语义上差异明显）。
2. **`product_uid` 的 surrogate 唯一性是否属于"正式唯一性索引"排除范围**：v6 §四要求 surrogate 唯一性"独立于业务状态、持续保持唯一"，但 v6 排除项第 11 条写"任何正式唯一性索引/约束的 DDL"。两者是否冲突需明确。**设计方理解**：排除项指**业务自然键**唯一性（`pbk1` 组合、CONFIRMED+ACTIVE 部分唯一），surrogate 主键唯一性应允许；但此理解需 Owner 确认后才可写入阶段B DDL。
3. **待处理原因/状态命名**：本文档只要求"可区分三种情形"，未定义任何枚举值名称（避免重犯 v2 `CONFIRMED_ACTIVE` 的错误）；命名与取值集合需 Owner 确认。
4. **Brand 别名有效期字段**：D-17 要求保留有效期与变更记录，但 D-44（唯一约束与有效期）尚未裁定。建议本阶段**仅保留语义位置**，不定义有效期字段的约束与时间语义。
5. **证据引用标识构成**：`run_id + document_id + 字段路径` 是否可作为稳定引用，需先核实 `IdentityEvidence` 的实际持久化路径（v6 §2.3 要求，尚未执行）。
6. **是否预留给 `variant_key` 算法演进的结构余量**：例如是否需要记录 `variant_key` 的派生版本，以便算法确定后回溯。建议仅在 `normalizer_version_at_creation` 中体现，不新增专门字段。

## 七、兼容性记录（只读核对，未修改任何代码）

| 项 | 现状 | 与本设计的关系 |
|---|---|---|
| `src/icpdf/storage/run_store.py` | 按次运行的文件系统归档（`create`/`copy_source`/`write_json`/`write_bytes`/`artifact_entries`/`write_manifest`） | 可作为证据引用的锚点来源，但**不是**身份主表；本设计为新增持久化层，不替换 RunStore |
| `src/icpdf/domain/product.py` | `Product(BaseModel, frozen=True)`，字段含 `product_id`/`document_id`/`requested_mpn`/`normalized_mpn`/`identity_scope`/`product_type`/`manufacturer`/`package`/`identity_evidence` | 现有模型为单次解析临时对象；`manufacturer` 为自由文本、不受 Brand 注册表约束；`product_id` 存在但未持久化（映射表不在本轮） |
| `src/` 数据库依赖 | 未发现 sqlalchemy/psycopg/sqlite3/pymysql/create_engine 等（2026-12-03 执行方 grep 核验） | 新增持久化层为全新引入，无既有迁移历史可复用 |
| `pipeline.py`（B-1 约束） | 未查看、未修改 | 本设计与阶段B均**不得**修改受 B-1 约束文件；B-1 仍 `NOT_GRANTED` |

## 八、状态与边界（重申）

| 项目 | 状态 |
|---|---|
| `STORAGE_AUTHORIZATION` | `AUTHORIZED（仅阶段A）` |
| 本文档产出的 DDL | **未编写**（引擎未定） |
| DDL 执行 | `NOT_AUTHORIZED` |
| 部署 | `NOT_AUTHORIZED` |
| B-1 | `NOT_GRANTED` |
| `PRODUCT_READ_API_IMPLEMENTATION` | `AUTHORIZED`（仅编写，不含存储） |
| S2 | `NOT_ISSUED` |
| 五道Gate | 全部 `NO` |

## 九、文件性质说明

本文档由执行方（AWS Quick）在阶段A授权范围内（commit `1b1a7aa`）编制，是**待 Owner 审阅的设计产物**，不是可执行指令，不构成阶段B授权。本文档未创建任何数据库、表、索引或迁移脚本，未修改任何业务代码，未访问任何真实客户数据或原始 PDF。
