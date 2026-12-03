# 阶段A — `product.read` 最小存储模型设计（引擎无关，v2）

| 字段 | 内容 |
|---|---|
| 文档性质 | **阶段A设计产物v2**——按独立Reviewer「有条件退回修订」意见完成4项定点修订+完成证据引用只读核查；**仍不含SQL DDL**（引擎未定）；不是裁定记录，不构成阶段B实施授权 |
| 授权依据 | `STORAGE_AUTHORIZATION = AUTHORIZED（仅阶段A）`，Owner 2026-12-03 裁定（commit `1b1a7aa`）；申请依据 v6（commit `fec49ec`） |
| 修订依据 | v1（commit `8590e2e`，保留不覆盖）；独立Reviewer对v1的复核意见（`有条件退回修订`，2026-12-03对话记录，经Owner转发） |
| 设计输入 | `product.read` 契约 v3 冻结版（commit `f1626dc`，正文 `cd120ef`）；D-01、D-02、D-04、D-05、D-08、D-11、D-12、D-16、D-20、D-21、D-22、D-29 |
| 状态 | `STAGE_A_DESIGN_v2 — AWAITING_SHORT_TARGETED_REVIEW` |
| 创建时间 | 2026-12-03 |

---

## 零、本轮修订摘要

| # | Reviewer意见 | v2处理 |
|---|---|---|
| 1 | Brand别名保留`GLOBAL/TENANT`作用域与D-29单租户冲突 | **移除**作用域字段，不预留TENANT位（§4.1）；D-16方向性裁定不变，但不据其预留字段 |
| 2 | `pbk1`与`variant_key`关系需核对，不能直接并入 | 核对既有定义：`pbk1_<sha256>`由`(mpn_norm, brand_norm)`确定性派生，**不含variant_key**（§2.1、§6.2）；两者分层表述 |
| 3 | 待确认原因不能单值枚举，需支持并存 | 改为"须支持同时表达多个待处理原因"，字段结构与命名暂缓（§3.2） |
| 4 | 证据引用需先只读核查 | 已完成核查并记录产物路径、锚点与限制（§6.1），结论写入§4.2 |
| 建议1 | 引擎暂不决定 | 维持引擎无关，不写SQL（§7.1） |
| 建议2 | surrogate主键唯一性应允许 | 采纳：设计确认`product_uid`必须唯一；排除项仅指业务自然键与条件唯一约束（§2.2、§7.2，待Owner最终确认） |
| 建议3 | 待处理原因支持并存 | 同#3 |
| 建议4 | 别名有效期遵守D-17、D-44未裁定前不定义 | 采纳（§4.1） |
| 建议5 | 证据引用先核查再定构成 | 同#4 |
| 建议6 | `normalizer_version_at_creation`是否覆盖未来variant算法版本 | 不再默认一致，列为待确认（§7.5） |

## 一、范围与边界

覆盖 v6（`fec49ec`）§三四项对象：正式产品身份注册表、独立待确认队列、Brand权威数据及别名关联、文档关联。

**不在范围**：身份谱系（D-06）、API审计存储（D-15）、旧`product_id`映射表（D-07）、lifecycle状态与任何业务自然键唯一约束、Tenant/ACL/OAuth存储（D-24~D-49）、`evidence.read`相关存储。

**本文档不含**：SQL语句、迁移脚本、索引创建语句、数据库连接配置。

## 二、对象1：正式产品身份注册表

### 2.1 字段设计

| 字段（语义名） | 语义 | 空值 | 依据 |
|---|---|---|---|
| `product_uid` | 注册表surrogate主标识，稳定不变；**必须唯一** | 否 | D-05、D-08 |
| `pbk1` | 业务自然键字符串`pbk1_<sha256>`，**由`(mpn_norm, brand_norm)`确定性派生，不含`variant_key`** | 否 | D-08；`12_dsbit_business_api_integration_design` 术语表（"由`(mpn_norm, brand_norm)`确定性派生的业务键`pbk1_<sha256>`"） |
| `brand_norm` | 规范化Brand（经Brand注册表确认后的规范形式） | 否 | D-01、D-02 |
| `mpn_norm` | 规范化MPN | 否 | D-03 |
| `variant_key` | 变体键；字段可空，**但空值记录不得据此获得正式身份** | 是（设计上） | D-04 |
| `brand_status` | Brand维度确认状态；本表仅允许`CONFIRMED` | 否 | D-12 |
| `mpn_status` | MPN维度确认状态；本表仅允许`CONFIRMED` | 否 | D-20 |
| `identity_created_at` / `identity_updated_at` | 建立/最后变更时间 | 否 | 审计最小要求 |
| `normalizer_version_at_creation` | 建立身份时的归一化规则版本 | 否 | 契约v3版本语义、D-11 |

**明确不设**：`lifecycle_status`及任何ACTIVE/INACTIVE表达；证据全文；`document_id`（见§五）；旧`product_id`（映射表另行）；**任何作用域/租户字段**。

### 2.2 三个层次的区分（修订重点）

Reviewer指出`pbk1`定义与D-04三元身份条件属不同层次，v2按如下分层表述，不再混写：

| 层次 | 内容 | 是否包含`variant_key` | 依据 |
|---|---|---|---|
| 业务自然键（`pbk1_`） | 由`(mpn_norm, brand_norm)`确定性派生，供API兼容与查询 | **否** | D-08、集成设计术语表 |
| 身份确认条件（D-04） | `MPN + Brand + variant_key`三元组须满足已批准条件 | **是** | D-04 |
| 进入本表的条件 | 三者**均**满足后，才生成`product_uid`/`pbk1`并写入 | 是（作为准入条件） | D-04、v6 §2.1/§四 |

**需一并注意的后果**：由于`pbk1`仅由`(mpn_norm, brand_norm)`派生，**同一MPN+Brand下的不同variant会得到相同`pbk1`**。因此`pbk1`**不得承担variant级唯一性**，也不得作为业务自然键唯一约束的载体；`product_uid`才是variant级唯一标识（见§7.2）。这一结论与"本轮不建立任何业务自然键唯一约束"一致。

### 2.3 进入条件

| 状态 | 是否允许写入本表 |
|---|---|
| Brand、MPN任一未确认 | 否（应在§三队列） |
| Brand、MPN已确认，但`variant_key`不能可靠确定 | **否**（保留为§三队列的待处理记录） |
| Brand、MPN、`variant_key`均已满足已批准条件 | 是 |

## 三、对象2：独立待确认队列

**语义**：正式身份之外的待处理记录集合，与对象1逻辑独立（不同表、不同主键空间）。

### 3.1 字段设计

| 字段（语义名） | 语义 | 空值 | 依据 |
|---|---|---|---|
| `pending_id` | 队列自有标识（与`product_uid`不同命名空间） | 否 | D-22 |
| `source_run_id` | 来源解析运行标识 | 否 | D-01、`RunStore`机制 |
| `source_document_id` | 来源文档标识（文档处理标识，非产品身份） | 否 | D-11 |
| `requested_mpn_raw` | 请求中的原始MPN文本 | 是 | D-03 |
| `normalized_mpn` | 已归一化MPN（可能缺失） | 是 | D-03 |
| `brand_raw` | 解析得到的原始Brand文本（可能缺失或不可确认） | 是 | D-01、D-12 |
| `brand_candidate_ref` | 候选Brand引用（若可指向§四记录） | 是 | D-01、D-12 |
| `variant_key_candidate` | 变体键候选（未定阶段可空） | 是 | D-04 |
| `pending_reasons`（语义占位，非最终字段名） | **待处理原因集合，须能同时表达多个原因** | 否 | 见§3.2 |
| `evidence_ref` | 证据引用（见§4.2），不复制证据全文 | 否 | D-01 |
| `created_at` / `updated_at` | 入队/最后更新时间 | 否 | 审计最小要求 |

**明确不设字段**：`product_uid`、`pbk1`（不论是否为空都不得出现，避免被误用为正式标识）。

### 3.2 待处理原因的表达能力（修订重点）

**能力要求**：必须支持**同时**表达多个待处理原因，而非单值枚举。至少需能同时覆盖：

1. Brand未确认（D-12的`PENDING_BRAND`语义）；
2. MPN待确认（D-20的MPN`PENDING`语义）；
3. Brand、MPN已确认但`variant_key`不能可靠确定（D-04三元组不完整）。

**本设计不作定义**：具体结构（多值字段、独立关联表、多列布尔标记等）与任何取值名称均**不在本文档定义**，留待Owner确认（§7.3）。理由：D-12明确Brand与MPN两个维度相互独立、可同时待确认，单值枚举无法表达并存情形；而取值命名涉及跨裁定的一致性，不得由设计稿自行创造。

**附注**：既有测试向量`07_TEST_VECTORS.md` V-21中出现过`PENDING_VARIANT`字样，但那是测试向量标签，**不是经Owner裁定的枚举值**，本设计不将其作为字段取值依据。

## 四、对象3：Brand权威数据及别名关联

### 4.1 设计要素（本轮移除作用域字段）

| 要素 | 语义 | 依据 | 边界 |
|---|---|---|---|
| Brand注册记录 | 规范化Brand的权威条目（规范名、显示名） | D-01、D-02 | 仅权威条目，不含产品身份 |
| 别名关联 | 别名（规范化后）→Brand注册记录的关联 | D-02 | **不设GLOBAL/TENANT作用域字段**（见下） |
| 证据引用 | 注册记录的确认依据引用（见§4.2） | D-01 | 不复制证据全文，不扩大到`evidence.read` |
| 历史与变更 | 保留历史别名与变更记录（谁/何时/依据） | D-17 | 处理流程不属本设计 |
| 冲突挂起能力 | 须能表达"冲突挂起、待人工裁决、不自动覆盖" | D-17 | 状态命名与有效期语义不定义（D-44未裁定） |

**作用域字段的处理（修订重点）**：v1保留了`GLOBAL/TENANT`作用域字段位，与D-29「明确单租户，不预留多租户/Site及相关扩展模型」直接冲突。v2**移除该字段**，不预留TENANT位。

说明：D-16对Brand Alias作用域的方向性裁定（GLOBAL+TENANT并存、有条件）**不被推翻**，但其TENANT维度以"Tenant模型建立"为前提；D-29已明确当前阶段不建立Tenant模型、不预留扩展。因此当前设计只按单一作用域实现，未来若启用TENANT维度，须先完成D-24~D-49相关裁定并另行变更存储设计。

### 4.2 证据引用（已核查，见§6.1）

- 引用形态：`source_run_id` + 归档产物名（`product.json`）+ 产物`sha256` + JSON路径定位；
- **限制**：当前`pipeline.py`构造`Product`时未填充`identity_evidence`（默认空列表），故**现有运行产物中证据内容为空**，引用机制存在但暂无可引用内容；
- 生效前提：需由解析侧实际填充证据内容（涉及`pipeline.py`，属B-1约束范围，本阶段**不得**修改）；
- 因此本设计只定义"引用字段与锚点语义"，不假定证据已可用，也不建立独立证据存储。

## 五、对象4：文档关联

| 要素 | 语义 | 依据 | 边界 |
|---|---|---|---|
| 关联主体 | `product_uid`（§二）与`document_id` | D-11 | `document_id`须显式标注"文档处理标识，非产品身份标识" |
| 版本信息 | `document_version`可空；`normalizer_version`与文档版本分别记录 | D-11 | 版本缺失或冲突时不自动推断先后 |
| 建立时机 | 仅当记录已进入对象1后建立 | D-11、v6 §2.4 | 待确认阶段的文档关联留在对象2 |

## 六、只读核查结果（本轮新增）

### 6.1 证据持久化路径核查

| 核查项 | 结果 | 证据位置 |
|---|---|---|
| `Product`是否落盘 | **是**：`run.write_json("product.json", product.model_dump(mode="json"))` | `src/icpdf/parser/pipeline.py:159` |
| `identity_evidence`是否随`Product`落盘 | 字段属于`Product`，随`model_dump`一并序列化；但`pipeline.py:151-158`构造`Product`时**未传入**该参数，实际为空列表 | `src/icpdf/parser/pipeline.py:151-159`；`src/icpdf/domain/product.py:54` |
| 运行级锚点 | `run_manifest.json`包含`run_id`、`document_id`、`document_sha256`、`artifacts[]`（`name`+`sha256`+`bytes`） | `src/icpdf/parser/pipeline.py:163-188`；`src/icpdf/storage/run_store.py:59-62` |
| 运行目录不可变 | `RunStore.create`拒绝覆盖已存在`run_id`目录 | `src/icpdf/storage/run_store.py:20-30` |
| 是否存在数据库 | `src/`下未发现sqlalchemy/psycopg/sqlite3/pymysql/create_engine（2026-12-03 grep） | — |

**结论**：稳定引用锚点可成立（`run_id` + 产物名 + `sha256` + JSON路径），但**当前无可引用的证据内容**；填充证据需改动`pipeline.py`，属B-1范围，本阶段不做。

### 6.2 `pbk1`定义核查

| 核查项 | 结果 | 证据位置 |
|---|---|---|
| `pbk1`派生输入 | `(mpn_norm, brand_norm)`确定性派生，`pbk1_<sha256>` | `12_dsbit_business_api_integration_design/Ds Bit ↔ Morrishk Business API Integration Design v1.md` 术语表（"Product Business Key"行） |
| `pbk1`是否含`variant_key` | **不含** | 同上；D-08裁定理由中`pbk1`表述为"业务自然键" |
| D-04与`pbk1`的关系 | D-04定义**身份确认条件**（含`variant_key`），`pbk1`是**派生键**，二者不同层次 | 本设计§2.2 |

### 6.3 现有模型与旧ID

| 项 | 结果 |
|---|---|
| `Product.product_id` | 已存在（`NonEmptyStr`），`pipeline.py:152`按`prod-{document_id}`赋值；未持久化为可查询表，映射表不在本轮 |
| `manufacturer` | 自由文本、可空，不受Brand注册表约束；本设计不直接复用该字段作为`brand_norm`来源 |

## 七、待Owner确认事项（影响阶段B）

1. **数据库引擎**：维持未定，本设计不写SQL；不因Morrishk现网使用MySQL而默认选择MySQL。
2. **`product_uid`唯一性是否属排除范围**：按Reviewer建议，设计确认surrogate主键必须唯一，排除项仅指**业务自然键唯一**与**条件唯一**约束；仍需Owner最终确认后方可写入阶段B DDL。
3. **待处理原因的字段结构与命名**：需支持并存（§3.2），结构与取值集合待定。
4. **Brand别名有效期**：D-44未裁定前不定义有效期字段的约束与时间语义。
5. **`normalizer_version_at_creation`是否覆盖variant算法版本**：不再默认两者一致；若未来variant算法独立版本化，需新增版本字段或扩展该字段语义，须另行确认。
6. **证据内容填充路径**：需在B-1授权下（或不触及`pipeline.py`的替代路径）决定证据如何写入，本阶段不实施。

## 八、兼容性记录

| 项 | 现状 | 关系 |
|---|---|---|
| `RunStore` | 按次运行的文件系统归档，运行目录不可变 | 作为证据/文档锚点来源；不替换 |
| `Product`/`IdentityEvidence` | 单次解析临时对象；`product.json`落盘但证据为空 | §2/§4.2/§6.1已记录 |
| 无数据库依赖 | 新增持久化层为全新引入 | 无既有迁移可复用 |
| `pipeline.py`（B-1） | 未查看全文、未修改 | 本设计及阶段B不得修改；B-1仍`NOT_GRANTED` |

## 九、状态与边界

| 项目 | 状态 |
|---|---|
| `STORAGE_AUTHORIZATION` | `AUTHORIZED（仅阶段A）` |
| 本文档产出的DDL | 未编写（引擎未定） |
| DDL执行 / 部署 | `NOT_AUTHORIZED` |
| B-1 | `NOT_GRANTED` |
| `PRODUCT_READ_API_IMPLEMENTATION` | `AUTHORIZED`（仅编写，不含存储） |
| S2 | `NOT_ISSUED` |
| 五道Gate | 全部`NO` |

## 十、文件性质说明

本文档由执行方（AWS Quick）在阶段A授权范围内（commit `1b1a7aa`）编制，v1（commit `8590e2e`）保留不覆盖。本文档是**待审阅的设计产物**，不是可执行指令，不构成阶段B授权。本次未创建任何数据库、表、索引或迁移脚本，未修改任何业务代码，未访问真实客户数据或原始PDF；§六核查均为只读。
