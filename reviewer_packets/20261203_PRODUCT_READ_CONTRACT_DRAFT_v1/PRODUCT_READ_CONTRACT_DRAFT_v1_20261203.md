# product.read 最小读取契约草案 v1

| 字段 | 内容 |
|---|---|
| 文档性质 | **契约草案**——逐字段核对依据来源，列出一致性检查结果和待裁定缺口；不是裁定记录，不构成Contract Freeze，不构成API实现授权 |
| 依据 | `MORRISHK_DSBIT_MIN_INTEGRATION_SCOPE_v2`（commit `e399950`）§2；D-01/D-05/D-08/D-11/D-12/D-20/D-21/D-22；`PRODUCT_READ_API_IMPLEMENTATION`路径规划（commit `2276eab`） |
| 状态 | `DRAFT — AWAITING_OWNER_REVIEW` |
| 创建时间 | 2026-12-03 |

---

## 一、接口范围

仅`product.read`——单个产品身份查询。本草案不涉及`evidence.read`、批量/列表查询或任何写操作（依据：Scope v2 §2）。

## 二、返回字段逐项核对

| 字段分类 | 具体字段（草案） | 依据来源 | 一致性检查 |
|---|---|---|---|
| 身份标识 | `uid`（主标识，稳定不变）、`pbk1`（业务自然键，兼容字段） | Scope v2 §2；D-08（API双字段暴露=uid主pbk1兼容） | 一致。D-08明确"uid保持稳定，不随业务自然键纠错或变更而改变；pbk1不替代uid的资源标识职责" |
| 基本身份 | `brand`（规范化后的Brand名称）、`mpn`（规范化后的MPN） | Scope v2 §2；D-01（Brand权威来源）、D-03（MPN归一化） | 一致 |
| 身份状态 | `identity_status`（枚举：`CONFIRMED`/`PENDING`/`PENDING_BRAND`/其他待确认状态） | Scope v2 §2；D-12（PENDING_BRAND）、D-20（低置信度MPN=PENDING）、D-21（仅CONFIRMED+ACTIVE参与唯一性）、D-22（独立待确认队列） | **需要澄清**：`identity_status`需要能同时表达D-12的`PENDING_BRAND`和D-20的MPN层面`PENDING`两种独立维度的待确认状态（D-12裁定明确"PENDING_BRAND与MPN的PENDING分别表达Brand和MPN的待确认状态，不得相互替代"）。草案字段设计必须能区分这两种状态，不能用单一枚举值笼统表示"未确认" |
| 版本信息 | `document_id`（文档处理标识）、`document_version`（文档版本，若有可靠依据）、`normalizer_version`（身份归一化规则版本） | Scope v2 §2；D-11（产品多文档+版本关系，document_id≠产品身份） | **需要澄清**：D-11裁定"document_id不代表产品身份，也不得作为正式产品身份的替代键"，且"版本信息缺失或冲突时，不自动推断版本顺序"。草案中`document_version`字段必须允许为空/未知状态，不能假设每次查询都有明确版本关系 |
| 证据摘要 | 本轮暂不包含（属于`evidence.read`范围） | Scope v2 §2明确product.read与evidence.read是两个独立scope | 一致，不在本契约范围内 |

## 三、关键一致性检查结果

### 3.1 低置信度/未确认身份不得伪装为CONFIRMED

**依据**：Scope v2 §2"特别注意"条款、D-20第1条、D-21、D-22第2条。

**契约要求**：当查询对象的`identity_status`不是`CONFIRMED+ACTIVE`时（包括`PENDING`、`PENDING_BRAND`、候选、冲突等任何未确认状态），响应必须明确标注该状态，**不得返回看起来像正式身份的`uid`/`pbk1`值**。D-20第4条、D-22第2条均明确"审核通过前不生成正式UID/PBK1"——这意味着对于PENDING状态的记录，草案中`uid`/`pbk1`字段应为空或不返回，而不是返回一个临时值。

### 3.2 D-28（404/403策略）的适用性

**依据**：D-28（一律403，阶段性简化）。

**契约要求**：当查询条件（如MPN+Brand组合）未命中任何记录时，无论是"从未存在"还是"存在但无权限/未确认"，均应返回403，不使用404，以防止枚举探测。

### 3.3 document_id与产品身份的字段分离

**依据**：D-11第2条。

**契约要求**：响应体中`document_id`字段（若包含）必须明确标注为"文档处理标识，非产品身份标识"，避免调用方误用。

## 四、待Owner确认的具体问题

1. **`identity_status`的具体枚举值设计**：需要区分Brand维度的`PENDING_BRAND`和MPN维度的`PENDING`，以及`CONFIRMED+ACTIVE`——是设计为两个独立字段（如`brand_status`+`mpn_status`+综合`overall_status`），还是单一枚举但包含复合状态值？这是本契约草案唯一需要新设计决策的部分，其余字段均可从已有裁定直接推导。
2. **`document_version`的呈现方式**：当没有可靠版本依据时，返回`null`还是省略该字段？
3. **403响应体的内容**：是否需要包含错误类别信息（如区分"未找到"和"未确认"），还是统一的空响应体？

## 五、不变事项（效力边界重申）

本契约草案**不构成**：

1. Contract Freeze（`CONTRACT_FROZEN`仍为`NO`）；
2. API实现、部署或生产接入授权；
3. `PRODUCT_READ_API_IMPLEMENTATION`的授权——仍为`NOT_AUTHORIZED`；
4. S2/B-1/`STORAGE_AUTHORIZATION`/五道Gate现状的改变。

## 六、治理边界（重申）

| 项目 | 状态 |
|---|---|
| S2 | `NOT_ISSUED` |
| B-1 | `NOT_GRANTED` |
| `STORAGE_AUTHORIZATION` | `NOT_GRANTED` |
| 五道Gate | 全部`NO` |
| `PRODUCT_READ_API_IMPLEMENTATION` | `NOT_AUTHORIZED` |
| OWNER_DECIDED | 26（D-01~D-23、D-28、D-29、D-41） |
| OPEN | 23 |

## 七、文件性质说明

本文件由执行方（AWS Quick）整理，综合既有Owner裁定与Scope v2条款起草。本文件是契约草案，不构成裁定；§四列出的具体问题需Owner明确回答后才能进入下一步（契约冻结确认或继续修订）。
