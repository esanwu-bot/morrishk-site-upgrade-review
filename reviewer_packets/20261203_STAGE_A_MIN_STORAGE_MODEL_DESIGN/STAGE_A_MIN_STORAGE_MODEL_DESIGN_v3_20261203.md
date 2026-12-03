# 阶段A — `product.read` 最小存储模型设计（引擎无关，v3）

| 字段 | 内容 |
|---|---|
| 文档性质 | **阶段A设计产物v3**——按独立Reviewer对v2的最终定点意见完成2处语义修正（正式注册表`variant_key`非空、待确认队列`evidence_ref`允许为空）；**仍不含SQL DDL**；不是裁定记录，不构成阶段B实施授权 |
| 授权依据 | `STORAGE_AUTHORIZATION = AUTHORIZED（仅阶段A）`，Owner 2026-12-03 裁定（commit `1b1a7aa`）；申请依据 v6（commit `fec49ec`） |
| 修订依据 | v1（`8590e2e`）、v2（`60d9f51`）保留不覆盖；独立Reviewer对v2的复核意见（"两处小修订后通过"，2026-12-03对话记录，经Owner转发） |
| 设计输入 | `product.read` 契约 v3 冻结版（commit `f1626dc`，正文 `cd120ef`）；D-01、D-02、D-04、D-05、D-08、D-11、D-12、D-16、D-20、D-21、D-22、D-29 |
| 状态 | `STAGE_A_DESIGN_v3 — AWAITING_FINAL_TARGETED_REVIEW` |
| 创建时间 | 2026-12-03 |

---

## 零、本轮修订摘要

Reviewer对v2的六项检查（D-29边界、`pbk1`与`variant_key`、待确认原因并存、证据核查、引擎无关、阶段A/B隔离）**全部通过**，仅保留两处语义修正：

| # | Reviewer意见 | v3处理 |
|---|---|---|
| 1 | 正式身份注册表中`variant_key`不应允许空值（§2.1"可空"与§2.3"不可靠不得进表"存在语义冲突） | §2.1空值列改为**否**；明确"可空"仅适用于解析层模型与待确认队列（§2.4） |
| 2 | `evidence_ref`在待确认队列中不宜无条件非空（与§4.2核查结论不一致） | §3.1改为**允许为空**；§4.2补充"缺失状态保留、不得伪造引用、填充属B-1" |

同时按Reviewer建议记录一项**非阻断**事项：`pbk1`不保证variant级唯一，调用方须区分`uid`与`pbk1`（§2.5，仅记录，不改契约字段结构、不改D-08）。

## 一、范围与边界

覆盖 v6（`fec49ec`）§三四项对象：正式产品身份注册表、独立待确认队列、Brand权威数据及别名关联、文档关联。

**不在范围**：身份谱系（D-06）、API审计存储（D-15）、旧`product_id`映射表（D-07）、lifecycle状态与任何业务自然键唯一约束、Tenant/ACL/OAuth存储（D-24~D-49）、`evidence.read`相关存储。

**本文档不含**：SQL语句、迁移脚本、索引创建语句、数据库连接配置。

## 二、对象1：正式产品身份注册表

### 2.1 字段设计

| 字段（语义名） | 语义 | 空值 | 依据 |
|---|---|---|---|
| `product_uid` | 注册表surrogate主标识，稳定不变；**必须唯一** | 否 | D-05、D-08 |
| `pbk1` | 业务自然键`pbk1_<sha256>`，由`(mpn_norm, brand_norm)`确定性派生，**不含`variant_key`** | 否 | D-08；集成设计术语表 |
| `brand_norm` | 规范化Brand（经Brand注册表确认后的规范形式） | 否 | D-01、D-02 |
| `mpn_norm` | 规范化MPN | 否 | D-03 |
| `variant_key` | 变体键；**本表内必须非空**（本轮修正） | **否** | D-04 |
| `brand_status` | Brand维度确认状态；本表仅允许`CONFIRMED` | 否 | D-12 |
| `mpn_status` | MPN维度确认状态；本表仅允许`CONFIRMED` | 否 | D-20 |
| `identity_created_at` / `identity_updated_at` | 建立/最后变更时间 | 否 | 审计最小要求 |
| `normalizer_version_at_creation` | 建立身份时的归一化规则版本 | 否 | 契约v3版本语义、D-11 |

**明确不设**：`lifecycle_status`及任何ACTIVE/INACTIVE表达；证据全文；`document_id`（见§五）；旧`product_id`（映射表另行）；任何作用域/租户字段。

### 2.2 三个层次的区分

| 层次 | 内容 | 是否包含`variant_key` | 依据 |
|---|---|---|---|
| 业务自然键（`pbk1_`） | 由`(mpn_norm, brand_norm)`确定性派生，供API兼容与查询 | **否** | D-08、集成设计术语表 |
| 身份确认条件（D-04） | `MPN + Brand + variant_key`三元组须满足已批准条件 | **是** | D-04 |
| 进入本表的条件 | 三者**均**满足后，才生成`product_uid`/`pbk1`并写入 | 是（作为准入条件，且落库时必须非空） | D-04、v6 §2.1/§四、本文档§2.1 |

**后果说明**：`pbk1`仅由`(mpn_norm, brand_norm)`派生，同一MPN+Brand下的不同variant会得到相同`pbk1`，因此`pbk1`**不得承担variant级唯一性**，也不得作为业务自然键唯一约束的载体；`product_uid`才是variant级唯一标识。

### 2.3 进入条件

| 状态 | 是否允许写入本表 |
|---|---|
| Brand、MPN任一未确认 | 否（应在§三队列） |
| Brand、MPN已确认，但`variant_key`不能可靠确定 | **否**（保留为§三队列的待处理记录） |
| Brand、MPN、`variant_key`均已满足已批准条件 | 是 |

### 2.4 "可空"的适用范围（本轮澄清）

- **解析层模型**：`variant_key`在上游解析模型中仍可保持可空设计，不受本文档约束；
- **待确认队列**：`variant_key_candidate`允许为空（记录尚不能确定变体）；
- **正式身份注册表**：`variant_key`**必须非空**——本表只存已满足D-04三元条件的身份，空值记录不得入表。

三者不矛盾：同一语义字段在不同层次承担不同约束，可空性仅在"尚未满足条件"的层次成立。

### 2.5 `uid`与`pbk1`的区分（非阻断记录）

按Reviewer建议记录：调用方须明确区分——

- `product_uid`：正式身份的主标识，variant级唯一；
- `pbk1`：兼容性业务键，**不保证variant级唯一**（同一MPN+Brand的多个variant可能共享同一`pbk1`）。

本节仅作说明记录，**不改变已冻结契约的字段结构，也不改变D-08**；后续应在API调用方说明或契约说明中补充该区分。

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
| `variant_key_candidate` | 变体键候选（未确定阶段可空） | 是 | D-04 |
| `pending_reasons`（语义占位，非最终字段名） | 待处理原因集合，**须能同时表达多个原因** | 否 | 见§3.2 |
| `evidence_ref` | 证据引用（见§4.2）；**允许为空**（本轮修正） | **是** | D-01 |
| `created_at` / `updated_at` | 入队/最后更新时间 | 否 | 审计最小要求 |

**明确不设字段**：`product_uid`、`pbk1`（不论是否为空都不得出现，避免被误用为正式标识）。

### 3.2 待处理原因的表达能力

**能力要求**：必须支持**同时**表达多个待处理原因，而非单值枚举。至少需能同时覆盖：

1. Brand未确认（D-12的`PENDING_BRAND`语义）；
2. MPN待确认（D-20的MPN`PENDING`语义）；
3. Brand、MPN已确认但`variant_key`不能可靠确定（D-04三元组不完整）。

**本设计不作定义**：具体结构（多值字段、独立关联表、多列布尔标记等）与任何取值名称均不在本文档定义，留待Owner确认（§七.3）。理由：D-12明确Brand与MPN两个维度相互独立、可同时待确认，单值枚举无法表达并存情形；取值命名涉及跨裁定一致性，不得由设计稿自行创造。

**附注**：既有测试向量`07_TEST_VECTORS.md` V-21中出现过`PENDING_VARIANT`字样，但那是测试向量标签，**不是经Owner裁定的枚举值**，本设计不将其作为字段取值依据。

## 四、对象3：Brand权威数据及别名关联

### 4.1 设计要素

| 要素 | 语义 | 依据 | 边界 |
|---|---|---|---|
| Brand注册记录 | 规范化Brand的权威条目（规范名、显示名） | D-01、D-02 | 仅权威条目，不含产品身份 |
| 别名关联 | 别名（规范化后）→Brand注册记录的关联 | D-02 | **不设GLOBAL/TENANT作用域字段**（见下） |
| 证据引用 | 注册记录的确认依据引用（见§4.2） | D-01 | 不复制证据全文，不扩大到`evidence.read` |
| 历史与变更 | 保留历史别名与变更记录（谁/何时/依据） | D-17 | 处理流程不属本设计 |
| 冲突挂起能力 | 须能表达"冲突挂起、待人工裁决、不自动覆盖" | D-17 | 状态命名与有效期语义不定义（D-44未裁定） |

**作用域字段的处理**：v1保留的`GLOBAL/TENANT`作用域字段与D-29「明确单租户，不预留多租户/Site及相关扩展模型」冲突，v2起**已移除**，不预留TENANT位。D-16的方向性裁定（GLOBAL+TENANT并存、有条件）不被推翻，但其TENANT维度以Tenant模型建立为前提，而D-29已明确当前阶段不建立Tenant模型；未来若启用，须先完成D-24~D-49相关裁定并另行变更存储设计。

### 4.2 证据引用（含缺失状态规则，本轮修正）

- **引用形态**（有可用证据时）：`source_run_id` + 归档产物名（`product.json`）+ 产物`sha256` + JSON路径定位；
- **允许为空**：`evidence_ref`与Brand注册记录的证据引用均**允许为空**（与§六核查结论一致）；
- **缺失状态规则**：无可用证据时，保留"证据缺失"状态，**不得伪造引用、不得以空字符串冒充有效引用**；
- **当前限制**：`pipeline.py`构造`Product`时未填充`identity_evidence`（默认空列表），现有运行产物中证据内容为空（§六.1）；
- **填充归属**：证据内容填充需改`pipeline.py`，属B-1约束范围，本阶段**不得**修改；本设计只定义引用字段与锚点语义，不假定证据已可用，也不建立独立证据存储。

## 五、对象4：文档关联

| 要素 | 语义 | 依据 | 边界 |
|---|---|---|---|
| 关联主体 | `product_uid`（§二）与`document_id` | D-11 | `document_id`须显式标注"文档处理标识，非产品身份标识" |
| 版本信息 | `document_version`可空；`normalizer_version`与文档版本分别记录 | D-11 | 版本缺失或冲突时不自动推断先后 |
| 建立时机 | 仅当记录已进入对象1后建立 | D-11、v6 §2.4 | 待确认阶段的文档关联留在对象2 |

## 六、只读核查结果（沿用v2，v3未变更）

### 6.1 证据持久化路径

| 核查项 | 结果 | 证据位置 |
|---|---|---|
| `Product`是否落盘 | **是**：`run.write_json("product.json", product.model_dump(mode="json"))` | `src/icpdf/parser/pipeline.py:159` |
| `identity_evidence`是否随`Product`落盘 | 字段随`model_dump`序列化；但`pipeline.py:151-158`构造`Product`时未传入该参数，实际为空列表 | `pipeline.py:151-159`；`domain/product.py:54` |
| 运行级锚点 | `run_manifest.json`含`run_id`、`document_id`、`document_sha256`、`artifacts[]`（`name`+`sha256`+`bytes`） | `pipeline.py:163-188`；`storage/run_store.py:59-62` |
| 运行目录不可变 | `RunStore.create`拒绝覆盖已存在`run_id`目录 | `storage/run_store.py:20-30` |
| 是否存在数据库 | `src/`下未发现sqlalchemy/psycopg/sqlite3/pymysql/create_engine（2026-12-03 grep） | — |

**结论**：稳定引用锚点可成立（`run_id`+产物名+`sha256`+JSON路径），但**当前无可引用的证据内容**；填充需改动`pipeline.py`（B-1范围），本阶段不做。

### 6.2 `pbk1`定义

| 核查项 | 结果 | 证据位置 |
|---|---|---|
| 派生输入 | `(mpn_norm, brand_norm)`确定性派生，`pbk1_<sha256>` | `12_dsbit_business_api_integration_design` 术语表"Product Business Key"行 |
| 是否含`variant_key` | **不含** | 同上；D-08裁定理由中`pbk1`表述为"业务自然键" |
| 与D-04的关系 | D-04定义**身份确认条件**（含`variant_key`），`pbk1`是**派生键**，不同层次 | §2.2 |

### 6.3 现有模型与旧ID

| 项 | 结果 |
|---|---|
| `Product.product_id` | 已存在（`NonEmptyStr`），`pipeline.py:152`按`prod-{document_id}`赋值；未持久化为可查询表，映射表不在本轮 |
| `manufacturer` | 自由文本、可空，不受Brand注册表约束；本设计不直接复用为`brand_norm`来源 |

## 七、Owner确认事项（六项，状态不变）

| # | 事项 | 建议处理 |
|---|---|---|
| 1 | 数据库引擎 | 暂不决定；不因Morrishk现网MySQL而默认选型 |
| 2 | `product_uid`唯一性 | 确认允许surrogate主键唯一；**不等于**批准业务自然键或条件唯一约束 |
| 3 | 待处理原因结构 | 支持并存；具体结构与命名暂缓 |
| 4 | Brand别名有效期 | 遵守D-44未裁定边界，不定义约束与时间语义 |
| 5 | variant算法版本 | 暂不假定与`normalizer_version`相同 |
| 6 | 证据内容填充 | 等待B-1授权 |

## 八、兼容性记录

| 项 | 现状 | 关系 |
|---|---|---|
| `RunStore` | 按次运行的文件系统归档，运行目录不可变 | 作为证据/文档锚点来源；不替换 |
| `Product`/`IdentityEvidence` | 单次解析临时对象；`product.json`落盘但证据为空 | §4.2/§6.1已记录 |
| 无数据库依赖 | 新增持久化层为全新引入 | 无既有迁移可复用 |
| `pipeline.py`（B-1） | 未修改 | 本设计及阶段B不得修改；B-1仍`NOT_GRANTED` |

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

本文档由执行方（AWS Quick）在阶段A授权范围内（commit `1b1a7aa`）编制，v1（`8590e2e`）、v2（`60d9f51`）保留不覆盖。本文档是**待审阅的设计产物**，不是可执行指令，不构成阶段B授权。本次未创建任何数据库、表、索引或迁移脚本，未修改任何业务代码，未访问真实客户数据或原始PDF；§六核查均为只读。
