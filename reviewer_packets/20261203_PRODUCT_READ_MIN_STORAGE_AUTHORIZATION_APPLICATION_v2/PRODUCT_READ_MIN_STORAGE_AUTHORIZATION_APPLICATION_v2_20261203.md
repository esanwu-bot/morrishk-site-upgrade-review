# product.read 最小持久化存储授权申请（v2，修正措辞+拆分B-1）

| 字段 | 内容 |
|---|---|
| 文档性质 | **授权申请草案v2**——修正v1（commit `c9b6840`）的三处措辞问题并拆分B-1/STORAGE_AUTHORIZATION的打包申请；不是裁定记录，不构成任何授权 |
| 申请对象 | `STORAGE_AUTHORIZATION`（范围严格限定于支撑`product.read`契约的最小持久化需求）；**本次不申请B-1**（见§六说明） |
| 依据 | v1（commit `c9b6840`，保留不覆盖）；Owner独立核验意见（2026-12-03对话记录，三处措辞问题+B-1拆分提醒） |
| 状态 | `DRAFT_v2 — AWAITING_OWNER_REVIEW` |
| 创建时间 | 2026-12-03 |

---

## 一、本轮修正内容

针对Owner对v1的独立核验意见，修正以下三处：

### 1.1 文件路径修正

v1省略了包前缀，实际路径（相对仓库根目录`icpdf-extractor/`）为：
- `src/icpdf/storage/run_store.py`（非`storage/run_store.py`）；
- `src/icpdf/domain/product.py`（非`domain/product.py`）。

### 1.2 "没有Brand字段"措辞修正

**v1错误表述**："没有Brand字段"。

**v2准确表述**：`Product`模型**已有**`manufacturer: str | None`字段，但该字段是自由文本，不受Brand权威注册表约束，也不参与别名归一化。本次申请要解决的不是"从零新增Brand字段"，而是"现有自由文本`manufacturer`字段需要被规范化Brand体系替代/补充，并建立权威注册表"。

### 1.3 补充`Product.product_id`已存在的事实

**遗漏说明**：`Product.product_id`（`NonEmptyStr`类型）**已经存在**于当前模型中，这正是D-07"旧`product_id=prod-doc`兼容"裁定所指的对象。

**本次申请明确声明**：`Product.product_id`已存在于代码模型中，但**未持久化**（`Product`是单次解析的临时对象，不跨请求存储）。该字段与新`uid`/`product_uid`之间的映射表DDL，依据D-07补充裁定"映射唯一性及历史治理另行定义，不由本决策自动推定"，**不在本次申请范围内**。

## 二、为什么现有`run_store`无法承担产品身份查询

`icpdf-extractor`仓库核验结果（2026-12-03，路径已修正）：

1. 无数据库——`src/`下未发现sqlalchemy/psycopg/sqlite3/pymysql/create_engine等数据库相关代码（Owner已独立核验grep结果，确认无匹配）；
2. `src/icpdf/storage/run_store.py`是"按次解析的文件系统归档"机制：每次运行生成一个带哈希校验的独立run目录（`RunStore.create`），方法包括`copy_source`/`write_json`/`write_bytes`/`artifact_entries`/`write_manifest`，结构上是"不可变、按运行次隔离"，**不是跨文档、跨运行的身份主表**；
3. `src/icpdf/domain/product.py`的`Product`模型（`frozen=True`的Pydantic BaseModel）字段包括`product_id`/`document_id`/`requested_mpn`/`normalized_mpn`/`identity_scope`/`product_type`/`manufacturer`/`package`/`identity_evidence`——**该模型存在，但是单次解析的临时对象，不持久化到任何跨请求可查询的存储**，也没有规范化Brand字段、没有`uid`/`pbk1`、没有`identity_status`。

**结论**：`product.read`契约v3定义的每个字段（`uid`/`pbk1`/`identity_status`/`document_version`等）背后都需要一个真实的查询对象，但该对象目前完全不存在（持久化层面）。

## 三、product.read必需的最小持久化对象

| 存储对象 | 最小目的 | 对应已批准决策 |
|---|---|---|
| 产品身份注册表 | 保存正式UID、PBK1、规范化Brand、MPN和身份状态 | D-05（全局ID=注册表surrogate+自然键）、D-08（uid主pbk1兼容） |
| Brand权威数据及别名关联 | 支撑Brand确认规则，替代/补充现有自由文本`manufacturer`字段 | D-01（Brand权威来源）、D-02（Brand规范化） |
| 待确认记录（独立队列） | 支撑PENDING_BRAND和MPN待确认机制 | D-12（PENDING_BRAND）、D-20（低置信度MPN=PENDING）、D-22（独立待确认队列） |
| 文档关联 | 一个产品身份关联多份文档，document_id不作身份替代 | D-11（产品多文档+版本关系） |
| 必要的身份变更记录 | 支撑身份谱系和审计要求 | D-06（合并/拆分/冲突=人工裁决+谱系+审计）、D-15（审计方案） |

## 四、唯一性约束边界（严格遵循D-21）

> 仅`CONFIRMED+ACTIVE`参与正式业务自然键唯一性约束。候选、待确认、冲突及非ACTIVE状态不得提前占用正式业务自然键。产品内部Surrogate ID（uid/product_uid）的唯一性独立于业务状态，持续保持唯一。

**明确声明**：不得为了实现方便，把所有待确认记录也放入正式身份唯一索引——待确认记录必须存储在独立于正式身份主表的位置（依据D-22第1条）。

## 五、尚未明确的字段和规则

1. `lifecycle_status`的完整枚举值——D-21原文只明确"CONFIRMED+ACTIVE"这一条组合规则，未给出完整生命周期状态表，本次申请**不包含**该字段的DDL设计；
2. **旧`product_id`与新`uid`/`product_uid`的映射唯一性细节**——`Product.product_id`字段已存在于代码模型中（见§一.3），但其与新`uid`的映射表设计，依据D-07补充裁定"另行定义，不由本决策自动推定"，本次申请**不包含**该映射表的具体DDL；
3. 具体的数据库引擎、部署位置、隔离环境——本次申请**不预设**技术选型，留待Owner/Reviewer在批准范围后确认。

## 六、B-1与STORAGE_AUTHORIZATION的拆分说明（本轮新增）

**v1的问题**：v1在§六.3将`STORAGE_AUTHORIZATION`与B-1打包申请，未区分两者性质。

**v2的澄清**：

| 授权类别 | 性质 | 本次是否申请 |
|---|---|---|
| `STORAGE_AUTHORIZATION` | 存储权限——是否可以建立新的数据库/表 | **申请**（范围限定于§三列出的5项最小对象） |
| B-1 | 执行授权——针对受字节快照约束的文件（如`pipeline.py`）的修改权限 | **本次不申请**。§三列出的5项最小存储对象均为**新建**的数据库表/模式，不需要修改`pipeline.py`等受B-1约束的既有文件。若后续发现确实需要修改某个受B-1约束的具体文件，将说明具体文件名、修改原因，并另行单独申请B-1，不在本次打包 |

## 七、明确排除项

本次申请**不包含**：

1. 生产数据迁移；
2. 部署到任何环境（含测试/隔离环境）——即使获批，仍需另行确认具体隔离环境细节；
3. 向Morrishk开放实际调用或发放凭证；
4. 完整Ds Bit数据平台建设——仅限支撑`product.read`这一个只读契约的最小对象；
5. `evidence.read`或任何写操作相关的存储设计；
6. Tenant/ACL/OAuth相关的存储设计（D-24~D-49体系，按既定"最小对接需求反推"方法论处理，不在本次申请范围）；
7. **B-1执行授权**（本轮新增排除项，见§六）；
8. 旧`product_id`与新`uid`的映射表DDL（见§五.2，依据D-07"另行定义"）。

## 八、建议的审批流程

1. **第一步（v1+v2，已完成）**：形成最小存储设计申请，经Owner独立核验后修正措辞问题并拆分B-1；
2. **第二步**：提交独立Reviewer核对v2申请范围是否准确、是否存在遗漏或扩大；
3. **第三步**：Owner基于Reviewer复核结果，决定是否授予`STORAGE_AUTHORIZATION`（范围限定）；
4. **若批准**：进入最小DDL设计与存储实现阶段，范围严格限定于§三列出的对象；
5. **若未批准**：继续停留在接口契约与测试模型层（FastAPI骨架+fixture测试数据），不绕过授权直接建表。

## 九、当前状态（本申请不改变）

| 项目 | 状态 |
|---|---|
| `PRODUCT_READ_API_IMPLEMENTATION` | `AUTHORIZED`（编写代码，不含本申请涉及的存储） |
| `STORAGE_AUTHORIZATION` | `NOT_GRANTED`（本申请未授予，仅提出申请） |
| B-1 | `NOT_GRANTED`（本次不申请，见§六） |
| S2 | `NOT_ISSUED` |
| 五道Gate | 全部`NO` |

**明确声明**：`product.read`编写授权没有自动包含建表授权。本文件的提交本身**不构成**任何存储授权的授予，仅是申请材料。

## 十、文件性质说明

本文件由执行方（AWS Quick）根据Owner对v1的独立核验意见整理修订。v1（commit `c9b6840`）保留不覆盖。本文件是授权申请草案v2，不是裁定记录；Owner是否批准、以何种范围批准，需另行明确裁定并存档。
